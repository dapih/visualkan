#!/usr/bin/env python3
"""Manual opt-in contract smoke test for visualkan providers and modes.

Never collected or run by pytest. Defaults to --dry-run, which validates
endpoints, payloads, models, and environment variables without spending credits.
Pass --live to invoke runtime.cmd_generate against real API keys.
"""

import argparse
import base64
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SHARED_DIR = ROOT / "src" / "shared"
if str(SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_DIR))

import runtime  # noqa: E402

MODE_FORMATS = {
    "standard": "png",
    "vector": "svg",
}

SAMPLE_STYLE_PATH = ROOT / "src" / "styles" / "diagram" / "style.json"
FAKE_PNG_BYTES = b"\x89PNG\r\n\x1a\nvisualkan-smoke"
FAKE_SVG_TEXT = '<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10"/></svg>'


def _load_sample_style():
    return json.loads(SAMPLE_STYLE_PATH.read_text(encoding="utf-8"))


def _sample_prompt(style_config):
    headers = runtime.required_headers_for_style(style_config)
    sections = [f"{h}: Clean technical visual specification detail." for h in headers]
    filler = " ".join(["architecture"] * 310)
    return "\n".join(sections) + "\n\n" + filler


def _mock_response_for(provider, output_format):
    if output_format == "svg":
        if provider == "gemini":
            return {"candidates": [{"content": {"parts": [{"text": FAKE_SVG_TEXT}]}}]}
        b64_svg = base64.b64encode(FAKE_SVG_TEXT.encode("utf-8")).decode("ascii")
        return {"data": [{"b64_json": b64_svg, "media_type": "image/svg+xml"}]}
    b64_png = base64.b64encode(FAKE_PNG_BYTES).decode("ascii")
    if provider == "gemini":
        return {
            "candidates": [
                {"content": {"parts": [{"inlineData": {"data": b64_png, "mimeType": "image/png"}}]}}
            ]
        }
    return {"data": [{"b64_json": b64_png, "media_type": "image/png"}]}


def run_dry_run(providers, modes):
    """Validate registry, URLs, headers, request bodies, and response extraction offline."""
    cfg = runtime.get_models_config()
    style_cfg = _load_sample_style()
    prompt = _sample_prompt(style_cfg)
    gaps = runtime.prompt_gaps(prompt, style_cfg)
    if gaps:
        raise runtime.UserError(f"Sample smoke prompt failed validation: {gaps}")

    size = runtime.resolve_size(None, style_cfg)
    failures = []

    for mode in modes:
        output_format = MODE_FORMATS[mode]
        resolved_mode = runtime.format_to_mode(output_format)
        if resolved_mode != mode:
            failures.append(f"{mode}: format_to_mode({output_format}) -> {resolved_mode}")
            continue

        for provider in providers:
            prov_cfg = cfg["providers"][provider]
            env_name = prov_cfg["env"]
            key_state = "set" if (os.environ.get(env_name) or "").strip() else "unset"
            model = runtime.resolve_model(mode, provider, models_config=cfg)
            runtime.validate_model_for_mode(mode, provider, model, cfg)

            captured: dict[str, Any] = {}

            def _fake_post(
                url,
                body,
                headers=None,
                timeout=None,
                _prov=provider,
                _fmt=output_format,
                _captured=captured,
            ):
                _captured["url"] = url
                _captured["body"] = body
                _captured["headers"] = headers or {}
                _captured["timeout"] = timeout
                return _mock_response_for(_prov, _fmt)

            fake_env = {env_name: "smoke-dummy-key"}
            orig_post = runtime.post_json
            runtime.post_json = _fake_post
            try:
                response = runtime.call_provider(
                    provider,
                    model,
                    prompt,
                    size,
                    output_format,
                    fake_env,
                    models_config=cfg,
                    quality="high",
                )
            finally:
                runtime.post_json = orig_post

            runtime.assert_https_url(captured["url"])
            body = captured["body"]
            if provider == "gemini":
                if "key=" in captured["url"]:
                    failures.append(f"{provider}/{mode}: API key leaked in query string")
                if captured["headers"].get("x-goog-api-key") != "smoke-dummy-key":
                    failures.append(f"{provider}/{mode}: missing x-goog-api-key header")
                aspect = body.get("generationConfig", {}).get("imageConfig", {}).get("aspectRatio")
                if aspect != runtime.size_to_aspect(size):
                    failures.append(f"{provider}/{mode}: unexpected imageConfig.aspectRatio={aspect}")
            elif provider == "openai":
                if captured["headers"].get("Authorization") != "Bearer smoke-dummy-key":
                    failures.append(f"{provider}/{mode}: missing Bearer Authorization header")
                for key in ("model", "size", "quality", "output_format"):
                    if key not in body:
                        failures.append(f"{provider}/{mode}: missing request field {key}")
                if body.get("output_format") != output_format:
                    failures.append(f"{provider}/{mode}: unexpected output_format={body.get('output_format')}")
            else:
                if captured["headers"].get("Authorization") != "Bearer smoke-dummy-key":
                    failures.append(f"{provider}/{mode}: missing Bearer Authorization header")
                has_quality = bool((cfg.get("catalog") or {}).get(model, {}).get("quality_tiers"))
                required_fields = ("model", "aspect_ratio", "size", "output_format") + (
                    ("quality",) if has_quality else ()
                )
                for key in required_fields:
                    if key not in body:
                        failures.append(f"{provider}/{mode}: missing request field {key}")
                if body.get("output_format") != output_format:
                    failures.append(f"{provider}/{mode}: unexpected output_format={body.get('output_format')}")

            extracted = runtime.extract_image(provider, response, output_format=output_format)
            if not extracted:
                failures.append(f"{provider}/{mode}: extract_image returned None")
                continue
            raw_bytes = (
                extracted["bytes"]
                if extracted.get("bytes") is not None
                else base64.b64decode(extracted["b64"])
            )
            ext = runtime.detect_format(raw_bytes, extracted.get("mediaType"))
            runtime.verify_requested_format(output_format, ext)
            if ext == "svg":
                cleaned = runtime.sanitize_svg(raw_bytes)
                if b"<svg" not in cleaned:
                    failures.append(f"{provider}/{mode}: sanitized SVG missing <svg")

            print(
                f"[DRY-RUN OK] provider={provider} mode={mode} format={output_format} "
                f"model={model} url={captured['url']} timeout={captured['timeout']} {env_name}={key_state}"
            )

    if failures:
        for item in failures:
            print(f"[DRY-RUN FAIL] {item}", file=sys.stderr)
        return 1
    return 0


def run_live(providers, modes, output_dir=None):
    """Run cmd_generate against live provider keys present in os.environ."""
    cfg = runtime.get_models_config()
    style_cfg = _load_sample_style()
    prompt = _sample_prompt(style_cfg)
    active_secrets = [
        (os.environ.get(cfg["providers"][p]["env"]) or "").strip()
        for p in cfg["providers_order"]
    ]

    orig_style = runtime.STYLE_CONFIG
    runtime.STYLE_CONFIG = style_cfg
    ran = 0
    failures = 0

    try:
        with tempfile.TemporaryDirectory(prefix="visualkan-smoke-") as tmp_dir:
            target_out = output_dir or str(Path(tmp_dir) / "out")
            for mode in modes:
                output_format = MODE_FORMATS[mode]
                for provider in providers:
                    env_name = cfg["providers"][provider]["env"]
                    if not (os.environ.get(env_name) or "").strip():
                        print(f"[LIVE SKIP] provider={provider} mode={mode} ({env_name} not set)")
                        continue
                    ran += 1
                    prompt_path = Path(tmp_dir) / f"prompt_{provider}_{mode}.txt"
                    prompt_path.write_text(prompt, encoding="utf-8")
                    flags = {
                        "prompt-file": str(prompt_path),
                        "output-format": output_format,
                        "provider": provider,
                        "output": target_out,
                        "prefix": f"smoke-{provider}-{mode}",
                        "delete-prompt-file": True,
                    }
                    stdout_buf = io.StringIO()
                    try:
                        with redirect_stdout(stdout_buf):
                            runtime.cmd_generate(flags, env=os.environ)
                        out_lines = stdout_buf.getvalue().strip().splitlines()
                        out_path = Path(out_lines[-1]) if out_lines else None
                        if out_path is None or not out_path.is_file() or out_path.stat().st_size == 0:
                            raise runtime.UserError("Live smoke produced no non-empty output file.")
                        print(
                            f"[LIVE OK] provider={provider} mode={mode} format={output_format} "
                            f"bytes={out_path.stat().st_size}"
                        )
                    except runtime.UserError as err:
                        failures += 1
                        safe_err = runtime._redact_secrets(err, active_secrets)
                        print(f"[LIVE FAIL] provider={provider} mode={mode}: {safe_err}", file=sys.stderr)
    finally:
        runtime.STYLE_CONFIG = orig_style

    if ran == 0:
        print("No live checks ran because no matching provider API keys are set.", file=sys.stderr)
        return 1
    return 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Opt-in contract smoke test for visualkan.")
    parser.add_argument(
        "--provider",
        choices=("openai", "gemini", "openrouter"),
        help="Target a single provider (default: all).",
    )
    parser.add_argument(
        "--mode",
        choices=("standard", "vector"),
        help="Target a single mode (default: all).",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate endpoints, payloads, and env vars without network calls (default).",
    )
    mode_group.add_argument(
        "--live",
        action="store_true",
        help="Call cmd_generate against live provider keys present in environment.",
    )
    parser.add_argument(
        "--output",
        help="Output directory for --live generated artifacts.",
    )
    args = parser.parse_args(argv)

    providers = [args.provider] if args.provider else ["openai", "gemini", "openrouter"]
    modes = [args.mode] if args.mode else ["standard", "vector"]

    if args.live:
        return run_live(providers, modes, output_dir=args.output)
    try:
        return run_dry_run(providers, modes)
    except runtime.UserError as err:
        print(f"[DRY-RUN FAIL] {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
