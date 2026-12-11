"""Behavioral and security boundary tests for src/shared/runtime.py."""

import base64
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "shared"))

import runtime  # noqa: E402


WHITEBOARD_STYLE = {
    "name": "visualkan-whiteboard",
    "style_key": "whiteboard",
    "default_size": "1536x1024",
    "prefix": "whiteboard",
    "required_headers": [
        "CANVAS",
        "TITLE",
        "LAYOUT",
        "SECTIONS",
        "CONNECTIONS",
        "COLORS",
        "TYPOGRAPHY",
        "OVERALL FEEL",
    ],
}

MINDMAP_STYLE = {
    "name": "visualkan-mindmap",
    "style_key": "mindmap",
    "default_size": "1536x1024",
    "prefix": "mindmap",
    "default_variant": "colorful",
    "variants": {
        "colorful": {
            "required_headers": [
                "CANVAS",
                "CENTER NODE",
                "MAIN BRANCHES",
                "COLORS",
                "TYPOGRAPHY",
                "OVERALL FEEL",
            ]
        },
        "structured": {
            "required_headers": [
                "CANVAS",
                "CENTER NODE",
                "MAIN BRANCHES",
                "COLORS",
                "LAYOUT RULES",
                "TYPOGRAPHY",
                "OVERALL FEEL",
            ]
        },
    },
}


def test_provider_precedence_uses_explicit_then_saved_then_env_order():
    env = {"OPENAI_API_KEY": "k1", "GEMINI_API_KEY": "k2", "OPENROUTER_API_KEY": "k3"}
    config = {"defaults": {"standard": {"provider": "openrouter"}}}

    assert runtime.resolve_provider("gemini", "standard", env, config) == "gemini"
    assert runtime.resolve_provider(None, "standard", env, config) == "openrouter"
    assert runtime.resolve_provider(None, "standard", env, {}) == "openai"

    # Saved provider without a key falls back to first keyed provider
    assert (
        runtime.resolve_provider(None, "standard", {"GEMINI_API_KEY": "k2"}, config)
        == "gemini"
    )


def test_resolve_provider_error_mentions_auto_mode_and_all_three_keys():
    with pytest.raises(runtime.UserError) as exc:
        runtime.resolve_provider(None, "standard", {}, {})
    msg = str(exc.value)
    assert "OPENAI_API_KEY" in msg
    assert "GEMINI_API_KEY" in msg
    assert "OPENROUTER_API_KEY" in msg
    assert "Auto Mode" in msg


def test_model_resolution_enforces_5a_and_5b_rules():
    # Built-in defaults
    assert runtime.resolve_model("standard", "openai") == "gpt-image-2.6-sunburst"
    assert runtime.resolve_model("standard", "gemini") == "gemini-nano-banana-3"
    assert runtime.resolve_model("standard", "openrouter") == "microsoft/mai-image-2.7"
    assert runtime.resolve_model("vector-gif", "openrouter") == "recraft/recraft-v4.1-vector"

    # Discovered model allowed on standard OpenRouter, rejected on vector-gif
    assert (
        runtime.resolve_model("standard", "openrouter", requested="vendor/custom-img-2")
        == "vendor/custom-img-2"
    )
    with pytest.raises(runtime.UserError, match="Dynamic discovery is disabled"):
        runtime.resolve_model("vector-gif", "openrouter", requested="microsoft/mai-image-2.7")

    # OpenAI/Gemini reject unknown models
    with pytest.raises(runtime.UserError, match="not in the curated"):
        runtime.resolve_model("standard", "openai", requested="gpt-image-1")


def test_config_save_and_load_roundtrip_and_corrupt_fallback(tmp_path):
    cfg_path = tmp_path / ".visualkan" / "config.json"
    runtime.save_default(
        "standard", "openrouter", model="black-forest-labs/flux-3-1-image", path=cfg_path
    )
    loaded = runtime.load_config(cfg_path)
    assert loaded["defaults"]["standard"]["provider"] == "openrouter"
    assert (
        loaded["defaults"]["standard"]["models"]["openrouter"]
        == "black-forest-labs/flux-3-1-image"
    )

    # Rejects saving secret-looking model string
    with pytest.raises(runtime.UserError, match="API key"):
        runtime.save_default("standard", "openrouter", model="sk-secret/123", path=cfg_path)

    # Corrupt JSON gracefully returns {}
    cfg_path.write_text("{broken json", encoding="utf-8")
    assert runtime.load_config(cfg_path) == {}


def test_gemini_uses_header_auth_never_query_param(monkeypatch):
    captured = {}

    def fake_post(url, body, headers=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers or {}
        captured["timeout"] = timeout
        return {"candidates": [{"content": {"parts": []}}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)
    runtime.call_provider(
        "gemini",
        "gemini-nano-banana-3",
        "Explain DNS",
        "1536x1024",
        "png",
        {"GEMINI_API_KEY": "gem-secret-key"},
    )

    assert "key=" not in captured["url"]
    assert captured["headers"].get("x-goog-api-key") == "gem-secret-key"


def test_download_image_rejects_non_https_urls_and_passes_timeout(monkeypatch):
    with pytest.raises(runtime.UserError, match="non-HTTPS"):
        runtime.download_image("file:///etc/passwd")
    with pytest.raises(runtime.UserError, match="non-HTTPS"):
        runtime.download_image("http://example.com/image.png")

    seen = {}

    class FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b"\x89PNGdata"

    def fake_urlopen(url, timeout=None):
        seen["url"] = url
        seen["timeout"] = timeout
        return FakeResp()

    monkeypatch.setattr(runtime.urllib.request, "urlopen", fake_urlopen)
    data = runtime.download_image("https://cdn.example.com/a.png")
    assert data.startswith(b"\x89PNG")
    assert seen["timeout"] == runtime.GENERATE_TIMEOUT_SECONDS


def test_sanitize_prefix_blocks_path_traversal():
    assert runtime.sanitize_prefix("whiteboard-v2") == "whiteboard-v2"
    for bad in ("", ".", "..", "../evil", "a/b", "a\\b", "foo..bar"):
        with pytest.raises(runtime.UserError):
            runtime.sanitize_prefix(bad)


def test_prompt_gaps_checks_word_floor_and_variant_headers():
    assert any("at least 300" in g for g in runtime.prompt_gaps("too short", WHITEBOARD_STYLE))

    colorful_body = "\n".join(
        f"{h}: detail" for h in MINDMAP_STYLE["variants"]["colorful"]["required_headers"]
    )
    prompt = colorful_body + "\n" + ("word " * 310)
    assert runtime.prompt_gaps(prompt, MINDMAP_STYLE, variant="colorful") == []
    assert any(
        "LAYOUT RULES" in g
        for g in runtime.prompt_gaps(prompt, MINDMAP_STYLE, variant="structured")
    )
    with pytest.raises(runtime.UserError, match="Unknown variant"):
        runtime.prompt_gaps(prompt, MINDMAP_STYLE, variant="unknown")


def test_format_detection_svg_extraction_and_mismatch_guard():
    assert runtime.detect_format(b"\x89PNG\r\n") == "png"
    assert runtime.detect_format(b"GIF89a...") == "gif"
    assert runtime.detect_format(b"RIFF\x00\x00\x00\x00WEBPVP8 ") == "webp"
    assert runtime.detect_format(b'<?xml version="1.0"?><svg></svg>') == "svg"

    # Gemini inline SVG text extraction
    gem_body = {
        "candidates": [
            {"content": {"parts": [{"text": 'Here is your graphic:\n<svg width="10" height="10"></svg>'}]}}
        ]
    }
    extracted = runtime.extract_image("gemini", gem_body, output_format="svg")
    assert extracted["bytes"].startswith(b"<svg")
    assert runtime.detect_format(extracted["bytes"]) == "svg"

    # Mismatch guard prevents writing PNG bytes as .svg or .gif
    with pytest.raises(runtime.UserError, match='returned "png"'):
        runtime.verify_requested_format("svg", "png")
    with pytest.raises(runtime.UserError, match='returned "png"'):
        runtime.verify_requested_format("animated-gif", "png")
    runtime.verify_requested_format("gif", "gif")
    runtime.verify_requested_format("animated-gif", "gif")


def test_openrouter_discovery_formatting_and_vector_gif_refusal(monkeypatch):
    with pytest.raises(runtime.UserError, match="disabled for SVG and GIF"):
        runtime.discover_openrouter_models({}, mode="vector-gif")

    payload = {
        "data": [
            {
                "id": "acme/img-pro",
                "name": "Acme Img Pro",
                "created": 1760000000,
                "pricing": {"image": "0.04"},
            },
            {
                "id": "beta/multi",
                "created": 1750000000,
                "pricing": {"prompt": "0.000001", "completion": "0.000002"},
            },
        ]
    }
    monkeypatch.setattr(runtime, "get_json", lambda url, headers=None, timeout=None: payload)
    rows = runtime.discover_openrouter_models({"OPENROUTER_API_KEY": "k"}, mode="standard")
    assert len(rows) == 2
    assert rows[0]["provider"] == "acme"
    assert rows[0]["release_date"] == "2025-10-09"
    assert "$0.04/image" in rows[0]["pricing"]
    assert "in:0.000001" in rows[1]["pricing"]


def test_timestamped_output_path_handles_same_second_collision():
    at = datetime(2026, 12, 12, 1, 2, 3)
    taken = {"whiteboard_20261212_010203.png"}
    path = runtime.timestamped_output_path(
        "visualkan-output", "whiteboard", lambda p: Path(p).name in taken, "png", now=at
    )
    assert path == Path("visualkan-output/whiteboard_20261212_010203_2.png")
