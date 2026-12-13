#!/usr/bin/env python3
"""Manual opt-in contract smoke test for visualkan providers and modes.

Never collected or run by pytest. Defaults to --dry-run, which validates
endpoints, payloads, models, and environment variables without spending credits.
Pass --live to invoke runtime.cmd_generate against real API keys.
"""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED_DIR = ROOT / "src" / "shared"
if str(SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_DIR))

import runtime  # noqa: E402

MODE_FORMATS = {
    "standard": "png",
    "vector": "svg",
    "gif": "animated-gif",
}

SAMPLE_STYLE_PATH = ROOT / "src" / "styles" / "diagram" / "style.json"


def _load_sample_style():
    return json.loads(SAMPLE_STYLE_PATH.read_text(encoding="utf-8"))


def _sample_prompt(style_config):
    headers = runtime.required_headers_for_style(style_config)
    sections = [f"{h}: Clean technical visual specification detail." for h in headers]
    filler = " ".join(["architecture"] * 310)
    return "\n".join(sections) + "\n\n" + filler


def run_dry_run(providers, modes):
    """Validate registry, URLs, headers, and provider payloads without network calls."""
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
            key_state = "set" if os.environ.get(env_name) else "unset"
            model = runtime.resolve_model(mode, provider, models_config=cfg)
            runtime.validate_model_for_mode(mode, provider, model, cfg)

            captured = {}

            def _fake_post(url, body, headers=None, timeout=None):
                captured["url"] = url
                captured["body"] = body
                captured["headers"] = headers or {}
                return {}

            fake_env = {env_name: "smoke-dummy-key"}
            orig_post = runtime.post_json
            runtime.post_json = _fake_post
            try:
                runtime.call_provider(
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
            if provider == "gemini":
                if "key=" in captured["url"]:
                    failures.append(f"{provider}/{mode}: API key leaked in query string")
                if captured["headers"].get("x-goog-api-key") != "smoke-dummy-key":
                    failures.append(f"{provider}/{mode}: missing x-goog-api-key header")
                aspect = captured["body"].get("generationConfig", {}).get("imageConfig", {}).get("aspectRatio")
                if aspect != runtime.size_to_aspect(size):
                    failures.append(f"{provider}/{mode}: unexpected imageConfig.aspectRatio={aspect}")
            else:
                if captured["headers"].get("Authorization") != "Bearer smoke-dummy-key":
                    failures.append(f"{provider}/{mode}: missing Bearer Authorization header")

            print(
                f"[DRY-RUN OK] provider={provider} mode={mode} format={output_format} "
                f"model={model} url={captured['url']} {env_name}={key_state}"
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
                    if not os.environ.get(env_name):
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
                    try:
                        runtime.cmd_generate(flags, env=os.environ)
                        print(f"[LIVE OK] provider={provider} mode={mode} format={output_format}")
                    except runtime.UserError as err:
                        failures += 1
                        print(f"[LIVE FAIL] provider={provider} mode={mode}: {err}", file=sys.stderr)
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
        choices=("standard", "vector", "gif"),
        help="Target a single mode (default: all).",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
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
    modes = [args.mode] if args.mode else ["standard", "vector", "gif"]

    if args.live:
        return run_live(providers, modes, output_dir=args.output)
    try:
        return run_dry_run(providers, modes)
    except runtime.UserError as err:
        print(f"[DRY-RUN FAIL] {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
