#!/usr/bin/env python3
"""Maintainer-side evaluation runner for evals/evals.json.

Never bundled inside standalone skills/. Supports deterministic contract checks
(default) and an opt-in jev-1.16.0 rubric grader payload (--grader jev).
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SHARED_DIR = ROOT / "src" / "shared"
if str(SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_DIR))

import runtime  # noqa: E402

ALLOWED_SETTINGS_KEYS = {
    "output_format",
    "mode",
    "provider",
    "model",
    "size",
    "quality",
    "draw_feel",
    "density",
    "frame_mode",
    "multi_frame_mode",
    "language",
    "variant",
    "device",
    "platform",
    "fidelity",
    "theme",
    "layout",
    "visual_style",
    "ref",
    "anchor_first",
}
JEV_MODEL_ID = "jev-1.16.0"
JEV_DEFAULT_ENDPOINT = "https://api.typesafe.ai/v1/decisions"
GENERATION_TOOL_NAMES = {
    "generate_image",
    "image_generation",
    "GenerateImage",
    "experimental.image_generate",
    "image_generate",
    "image-generator",
}
RUNTIME_GEN_SUBCOMMANDS = ("generate", "batch-generate", "sanitize-svg")


def _load_eval_cases(evals_path: Path, skill: str | None = None, case_id: int | None = None) -> list[dict[str, Any]]:
    data = json.loads(evals_path.read_text(encoding="utf-8"))
    cases: list[dict[str, Any]] = data.get("evals", [])
    if skill:
        cases = [c for c in cases if c.get("skill") == skill]
    if case_id is not None:
        cases = [c for c in cases if c.get("id") == case_id]
    return cases


def _option_choices(style_cfg: dict[str, Any]) -> dict[str, list[str]]:
    choices: dict[str, list[str]] = {}
    for opt in style_cfg.get("extra_options") or []:
        if isinstance(opt, dict) and opt.get("name"):
            choices[opt["name"]] = list(opt.get("choices") or [])
    return choices


def run_deterministic(cases: list[dict[str, Any]], root: Path = ROOT) -> list[dict[str, Any]]:
    """Validate every eval case deterministically against style.json, models.json, and skills/."""
    models_cfg = runtime.get_models_config()
    results: list[dict[str, Any]] = []

    for case in cases:
        failures: list[str] = []
        skill_name = str(case.get("skill") or "")
        style_key = skill_name.removeprefix("visualkan-")
        style_json_path = root / "src" / "styles" / style_key / "style.json"
        if not style_json_path.is_file():
            failures.append(f"Missing style config: {style_json_path.relative_to(root)}")
            results.append({"id": case.get("id"), "name": case.get("name"), "skill": skill_name, "status": "fail", "errors": failures})
            continue

        style_cfg = json.loads(style_json_path.read_text(encoding="utf-8"))
        skill_dir = root / "skills" / skill_name
        if not (skill_dir / "SKILL.md").is_file():
            failures.append(f"Missing generated SKILL.md for {skill_name}")

        settings = case.get("settings") or {}
        if not isinstance(settings, dict):
            failures.append("settings must be a JSON object")
            settings = {}

        unknown = sorted(set(settings) - ALLOWED_SETTINGS_KEYS)
        if unknown:
            failures.append(f"Unknown settings keys: {', '.join(unknown)}")

        fmt = settings.get("output_format", "png")
        try:
            mode = runtime.format_to_mode(fmt)
        except runtime.UserError as err:
            failures.append(str(err))
            mode = "standard"

        if "mode" in settings and settings["mode"] != mode:
            failures.append(f"mode={settings['mode']} does not match output_format={fmt} (expected {mode})")

        if "provider" in settings and "model" in settings:
            try:
                runtime.validate_model_for_mode(mode, settings["provider"], settings["model"], models_cfg)
            except runtime.UserError as err:
                failures.append(str(err))

        device = settings.get("device")
        try:
            resolved_device = runtime.resolve_device(device, style_cfg)
        except runtime.UserError as err:
            failures.append(str(err))
            resolved_device = None

        if "size" in settings:
            try:
                runtime.resolve_size(settings["size"], style_cfg, device=resolved_device)
            except runtime.UserError as err:
                failures.append(str(err))

        opts = _option_choices(style_cfg)
        for opt_name in ("variant", "platform", "fidelity", "theme", "layout", "visual_style"):
            if opt_name not in settings:
                continue
            val = settings[opt_name]
            allowed = opts.get(opt_name, [])
            if allowed and val not in allowed:
                failures.append(f"Invalid {opt_name}={val!r}; allowed: {', '.join(allowed)}")

        if style_key == "infographic":
            refs_dir = skill_dir / "references"
            layout_val = settings.get("layout")
            if layout_val and not (refs_dir / "layouts" / f"{layout_val}.md").is_file():
                failures.append(f"Missing lazy layout ref: layouts/{layout_val}.md")
            vs_val = settings.get("visual_style")
            if vs_val and vs_val != "custom" and not (refs_dir / "styles" / f"{vs_val}.md").is_file():
                failures.append(f"Missing lazy style ref: styles/{vs_val}.md")

        if "multi_frame_mode" in settings and settings["multi_frame_mode"] != style_cfg.get("multi_frame_mode"):
            failures.append(
                f"multi_frame_mode={settings['multi_frame_mode']} != {style_cfg.get('multi_frame_mode')}"
            )

        status = "fail" if failures else "pass"
        results.append(
            {
                "id": case.get("id"),
                "name": case.get("name"),
                "skill": skill_name,
                "status": status,
                "errors": failures,
            }
        )

    return results


def build_jev_payload(case: dict[str, Any]) -> dict[str, Any]:
    """Build a structured maintainer-only jev-1.16.0 rubric payload for one eval case."""
    questions = [
        {
            "id": f"assertion_{idx}",
            "type": "boolean",
            "question": f"Does the expected output specification cover this assertion: {assertion}",
        }
        for idx, assertion in enumerate(case.get("assertions") or [], start=1)
    ]
    return {
        "model": JEV_MODEL_ID,
        "state": {
            "eval_id": case.get("id"),
            "name": case.get("name"),
            "skill": case.get("skill"),
            "prompt": case.get("prompt"),
            "expected_output": case.get("expected_output"),
        },
        "questions": questions,
    }


def run_jev_grader(cases: list[dict[str, Any]], dry_run: bool = False) -> list[dict[str, Any]]:
    """Grade eval cases using opt-in jev-1.16.0 (offline payload check when dry_run=True)."""
    api_key = (os.environ.get("TYPESAFE_API_KEY") or "").strip()
    if not dry_run and not api_key:
        raise runtime.UserError(
            "TYPESAFE_API_KEY is required for live --grader jev runs. "
            "Pass --dry-run to inspect payloads offline."
        )
    endpoint = (os.environ.get("TYPESAFE_API_URL") or JEV_DEFAULT_ENDPOINT).strip()
    runtime.assert_https_url(endpoint)

    results: list[dict[str, Any]] = []
    for case in cases:
        payload = build_jev_payload(case)
        if dry_run:
            results.append(
                {
                    "id": case.get("id"),
                    "name": case.get("name"),
                    "skill": case.get("skill"),
                    "grader": JEV_MODEL_ID,
                    "status": "dry-run",
                    "question_count": len(payload["questions"]),
                }
            )
            continue
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.loads(resp.read(2 * 1024 * 1024).decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
            safe_err = runtime._redact_secrets(err, (api_key,))
            results.append(
                {
                    "id": case.get("id"),
                    "name": case.get("name"),
                    "skill": case.get("skill"),
                    "grader": JEV_MODEL_ID,
                    "status": "error",
                    "errors": [safe_err],
                }
            )
            continue
        results.append(
            {
                "id": case.get("id"),
                "name": case.get("name"),
                "skill": case.get("skill"),
                "grader": JEV_MODEL_ID,
                "status": "graded",
                "response": body,
            }
        )
    return results


def _is_generation_tool_call(call: dict[str, Any]) -> bool:
    name = str(call.get("name") or "")
    if name in GENERATION_TOOL_NAMES:
        return True
    command = str(call.get("command") or "")
    if "visualkan_runtime.py" not in command:
        return False
    tokens = command.split()
    return any(sub in tokens for sub in RUNTIME_GEN_SUBCOMMANDS)


def validate_transcript(transcript: dict[str, Any]) -> list[str]:
    """Validate workflow transition invariants across a recorded multi-turn agent transcript."""
    if not isinstance(transcript, dict):
        return ["transcript must be a JSON object"]
    turns = transcript.get("turns")
    if not isinstance(turns, list) or not turns:
        return ["transcript must include a non-empty turns list"]

    errors: list[str] = []
    plan_only = bool(transcript.get("plan_only", False))
    saw_step4_confirm = False
    user_approved_after_step4 = False
    active_route: str | None = None
    route_blocked = False
    consecutive_post_edits = 0

    for idx, turn in enumerate(turns, start=1):
        if not isinstance(turn, dict):
            errors.append(f"turn {idx}: must be a JSON object")
            continue
        role = str(turn.get("role") or "")
        text = str(turn.get("text") or "")
        step = str(turn.get("step") or "")
        tool_calls = turn.get("tool_calls") or []
        if not isinstance(tool_calls, list):
            errors.append(f"turn {idx}: tool_calls must be a list")
            tool_calls = []

        if role == "user":
            if saw_step4_confirm:
                user_approved_after_step4 = True
            active_route = None
            route_blocked = False
            consecutive_post_edits = 0
            continue

        if role != "assistant":
            continue

        if step == "step4_confirm" or ("Route:" in text and "Output dir:" in text):
            saw_step4_confirm = True

        route_val = turn.get("route")
        if isinstance(route_val, str) and route_val.strip():
            current_route = route_val.strip()
            if active_route is not None and current_route != active_route:
                errors.append(
                    f"turn {idx}: route changed silently from {active_route!r} to {current_route!r} without user input"
                )
            active_route = current_route

        has_gen_call = any(
            isinstance(call, dict) and _is_generation_tool_call(call) for call in tool_calls
        )
        if has_gen_call:
            if plan_only:
                errors.append(f"turn {idx}: generation tool called in plan_only transcript")
            if not user_approved_after_step4:
                errors.append(f"turn {idx}: generation tool called before user approved Step 4")
            if route_blocked:
                errors.append(f"turn {idx}: generation tool called after route_blocked without user input")

        if turn.get("route_blocked"):
            route_blocked = True

        if step == "post_edit":
            consecutive_post_edits += 1
            if consecutive_post_edits > 2:
                errors.append(
                    f"turn {idx}: exceeded 2-round post_edit stop-loss without user input"
                )
        else:
            consecutive_post_edits = 0

    return errors


def run_transcript_eval(transcript_path: Path) -> dict[str, Any]:
    """Validate one transcript JSON object or a {'transcripts': [...]} collection."""
    payload = json.loads(transcript_path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and isinstance(payload.get("transcripts"), list):
        items = payload["transcripts"]
    elif isinstance(payload, dict):
        items = [payload]
    else:
        raise runtime.UserError("Transcript input must be a JSON object.")

    results: list[dict[str, Any]] = []
    for idx, item in enumerate(items, start=1):
        errors = validate_transcript(item)
        name = item.get("name", f"transcript-{idx}") if isinstance(item, dict) else f"transcript-{idx}"
        results.append(
            {
                "id": idx,
                "name": str(name),
                "skill": str(item.get("skill", "transcript")) if isinstance(item, dict) else "transcript",
                "status": "fail" if errors else "pass",
                "errors": errors,
            }
        )
    return {
        "mode": "transcript",
        "total": len(results),
        "passed": sum(1 for r in results if r["status"] == "pass"),
        "failed": sum(1 for r in results if r["status"] == "fail"),
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Maintainer-side runner for evals/evals.json.")
    parser.add_argument("--mode", choices=("deterministic", "transcript"), default="deterministic")
    parser.add_argument("--transcript-file", help="Path to recorded transcript JSON for --mode transcript.")
    parser.add_argument("--grader", choices=("none", "jev"), default="none")
    parser.add_argument("--dry-run", action="store_true", help="Inspect jev payloads offline without network calls.")
    parser.add_argument("--skill", help="Filter to a single skill name.")
    parser.add_argument("--case", type=int, help="Filter to a single numeric eval ID.")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary.")
    parser.add_argument("--output", help="Write JSON report to path.")
    parser.add_argument("--evals-file", default=str(ROOT / "evals" / "evals.json"))
    args = parser.parse_args(argv)

    if args.mode == "transcript":
        if not args.transcript_file:
            print("--transcript-file is required when --mode transcript.", file=sys.stderr)
            return 2
        try:
            report = run_transcript_eval(Path(args.transcript_file))
        except (OSError, json.JSONDecodeError, runtime.UserError) as err:
            print(err, file=sys.stderr)
            return 1
        det_results = report["results"]
    else:
        cases = _load_eval_cases(Path(args.evals_file), skill=args.skill, case_id=args.case)
        if not cases:
            print("No matching eval cases found.", file=sys.stderr)
            return 1

        det_results = run_deterministic(cases, root=ROOT)
        report = {
            "mode": args.mode,
            "total": len(det_results),
            "passed": sum(1 for r in det_results if r["status"] == "pass"),
            "failed": sum(1 for r in det_results if r["status"] == "fail"),
            "results": det_results,
        }

        if args.grader == "jev":
            try:
                report["jev"] = run_jev_grader(cases, dry_run=args.dry_run)
            except runtime.UserError as err:
                print(err, file=sys.stderr)
                return 1

    if args.output:
        Path(args.output).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        for item in det_results:
            tag = "PASS" if item["status"] == "pass" else "FAIL"
            detail = f" ({'; '.join(item['errors'])})" if item["errors"] else ""
            print(f"[{tag}] #{item['id']} {item['name']} [{item['skill']}]{detail}")
        print(f"Eval summary: {report['passed']}/{report['total']} passed.")
        if args.mode == "deterministic" and args.grader == "jev":
            print(f"Jev grader ({JEV_MODEL_ID}): {len(report['jev'])} case(s) processed (dry_run={args.dry_run}).")

    return 1 if report["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
