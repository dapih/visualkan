"""Behavioral and security boundary tests for src/shared/runtime.py."""

import base64
import io
import json
import os
import socket
import sys
import threading
import urllib.request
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

MOCKUP_STYLE = {
    "name": "visualkan-mockup",
    "style_key": "mockup",
    "default_size": "1024x1536",
    "prefix": "mockup",
    "extra_option": {
        "name": "device",
        "choices": ["mobile", "desktop", "tablet"],
        "default": "mobile",
    },
    "device_sizes": {
        "mobile": "1024x1536",
        "tablet": "1024x1536",
        "desktop": "1536x1024",
    },
    "required_headers": [
        "BACKGROUND",
        "DEVICE FRAME",
        "SCREEN CONTENTS",
        "SPACING AND LAYOUT",
        "COLORS",
        "TYPOGRAPHY",
        "OVERALL FEEL",
    ],
}


def _build_valid_prompt(style_config, variant=None, extra_lines=""):
    headers = runtime.required_headers_for_style(style_config, variant=variant)
    header_lines = [f"{h.split('|', 1)[0]}: Detailed visual specification." for h in headers]
    filler = " ".join(["clear"] * 310)
    parts = [*header_lines]
    if extra_lines:
        parts.append(extra_lines)
    parts.append(filler)
    return "\n".join(parts)


def _minimal_gif89a(frames=1):
    """Build a minimal spec-valid 1x1 GIF89a payload with 1 or 2 image frames."""
    header = b"GIF89a"
    lsd = b"\x01\x00\x01\x00\x80\x00\x00"  # 1x1, 2-color global color table
    gct = b"\x00\x00\x00\xff\xff\xff"
    frame_block = (
        b"\x21\xf9\x04\x00\x0a\x00\x00\x00"  # Graphic Control Extension
        b"\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00"  # Image Descriptor (1x1)
        b"\x02\x02\x4c\x01\x00"  # LZW min code size + 2-byte sub-block + terminator
    )
    loop_ext = (
        b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00" if frames > 1 else b""
    )
    return header + lsd + gct + loop_ext + (frame_block * frames) + b"\x3b"


def test_provider_precedence_uses_explicit_then_mode_env_then_key_order(capsys):
    env = {
        "OPENAI_API_KEY": "k1",
        "GEMINI_API_KEY": "k2",
        "OPENROUTER_API_KEY": "k3",
        "VISUALKAN_STANDARD_PROVIDER": "openrouter",
        "VISUALKAN_VECTOR_PROVIDER": "gemini",
    }
    assert runtime.resolve_provider("gemini", "standard", env) == "gemini"
    assert runtime.resolve_provider(None, "standard", env) == "openrouter"
    assert runtime.resolve_provider(None, "vector", env) == "gemini"
    assert (
        runtime.resolve_provider(None, "standard", {"OPENAI_API_KEY": "k1", "GEMINI_API_KEY": "k2"})
        == "openai"
    )

    # Legacy vector-gif mode and VISUALKAN_VECTOR_GIF_* removed in v0.1.8
    with pytest.raises(runtime.UserError, match='Unknown mode "vector-gif"'):
        runtime.resolve_provider(None, "vector-gif", {"GEMINI_API_KEY": "k2"})

    legacy_only_env = {
        "OPENAI_API_KEY": "k1",
        "GEMINI_API_KEY": "k2",
        "VISUALKAN_VECTOR_GIF_PROVIDER": "gemini",
    }
    assert runtime.resolve_provider(None, "vector", legacy_only_env) == "openai"
    assert "VISUALKAN_VECTOR_GIF_PROVIDER" not in capsys.readouterr().err

    with pytest.raises(runtime.UserError, match="VISUALKAN_STANDARD_PROVIDER"):
        runtime.resolve_provider(
            None,
            "standard",
            {"OPENAI_API_KEY": "k1", "VISUALKAN_STANDARD_PROVIDER": "gemini"},
        )


def test_resolve_provider_error_mentions_auto_mode_and_all_three_keys():
    with pytest.raises(runtime.UserError) as exc:
        runtime.resolve_provider(None, "standard", {})
    msg = str(exc.value)
    assert "OPENAI_API_KEY" in msg
    assert "GEMINI_API_KEY" in msg
    assert "OPENROUTER_API_KEY" in msg
    assert "Auto Mode" in msg


def test_model_resolution_enforces_5a_5b_and_mode_env_vars(capsys):
    assert runtime.resolve_model("standard", "openai") == "gpt-image-2.6-sunburst"
    assert runtime.resolve_model("standard", "gemini") == "gemini-nano-banana-3"
    assert runtime.resolve_model("standard", "openrouter") == "bytedance-seed/seedream-5-5"
    assert runtime.resolve_model("vector", "openrouter") == "recraft/recraft-v4.1-vector"

    env = {
        "VISUALKAN_STANDARD_MODEL": "black-forest-labs/flux-3-1-image",
        "VISUALKAN_VECTOR_MODEL": "google/gemini-nano-banana-3",
    }
    assert runtime.resolve_model("standard", "openrouter", env=env) == "black-forest-labs/flux-3-1-image"
    assert runtime.resolve_model("vector", "openrouter", env=env) == "google/gemini-nano-banana-3"

    # Primary VISUALKAN_VECTOR_MODEL beats legacy VISUALKAN_VECTOR_GIF_MODEL
    mixed_env = {
        "VISUALKAN_VECTOR_MODEL": "openai/gpt-image-2.6-sunburst",
        "VISUALKAN_VECTOR_GIF_MODEL": "google/gemini-nano-banana-3",
    }
    assert runtime.resolve_model("vector", "openrouter", env=mixed_env) == "openai/gpt-image-2.6-sunburst"

    # Legacy VISUALKAN_VECTOR_GIF_MODEL ignored in v0.1.8 (falls back to provider default)
    legacy_env = {"VISUALKAN_VECTOR_GIF_MODEL": "google/gemini-nano-banana-3"}
    assert runtime.resolve_model("vector", "openrouter", env=legacy_env) == "recraft/recraft-v4.1-vector"
    assert "VISUALKAN_VECTOR_GIF_MODEL" not in capsys.readouterr().err

    # Mismatch between active provider and env model gives a clear hint
    with pytest.raises(runtime.UserError, match="VISUALKAN_STANDARD_PROVIDER"):
        runtime.resolve_model("standard", "openai", env=env)

    # vector rejects non-curated OpenRouter models and gemini-nano-banana-2.1
    with pytest.raises(runtime.UserError, match="Dynamic discovery is disabled"):
        runtime.resolve_model("vector", "openrouter", requested="microsoft/mai-image-2.7")
    with pytest.raises(runtime.UserError, match="not in the curated Gemini list for vector mode"):
        runtime.resolve_model("vector", "gemini", requested="gemini-nano-banana-2.1")


def test_validate_model_suggests_openrouter_prefix_and_typo_fixes():
    with pytest.raises(runtime.UserError) as exc_unprefixed:
        runtime.validate_model_for_mode("standard", "openrouter", "gemini-nano-banana-3")
    assert "google/gemini-nano-banana-3" in str(exc_unprefixed.value)

    with pytest.raises(runtime.UserError) as exc_vec_unprefixed:
        runtime.validate_model_for_mode("vector", "openrouter", "gemini-nano-banana-3")
    assert "Dynamic discovery is disabled" in str(exc_vec_unprefixed.value)
    assert "google/gemini-nano-banana-3" in str(exc_vec_unprefixed.value)

    with pytest.raises(runtime.UserError) as exc_or_typo:
        runtime.validate_model_for_mode("standard", "openrouter", "gmni-nano-banan-3")
    assert "google/gemini-nano-banana-3" in str(exc_or_typo.value)

    with pytest.raises(runtime.UserError) as exc_gem_typo:
        runtime.validate_model_for_mode("standard", "gemini", "gmni-nano-banan-3")
    assert "gemini-nano-banana-3" in str(exc_gem_typo.value)

    with pytest.raises(runtime.UserError) as exc_gem_future:
        runtime.validate_model_for_mode("standard", "gemini", "gemini-nano-banana-5")
    assert "gemini-nano-banana-3" in str(exc_gem_future.value)

    with pytest.raises(runtime.UserError) as exc_unrelated:
        runtime.validate_model_for_mode("standard", "openrouter", "zzzz-unrelated-xyz")
    assert "Did you mean" not in str(exc_unrelated.value)

    assert runtime.suggest_models("standard", "openrouter", "Seedream 5.5") == [
        "bytedance-seed/seedream-5-5"
    ]


def test_out_flag_rejected_and_output_dir_hardened(tmp_path, monkeypatch):
    prompt_file = tmp_path / "prompt.txt"
    prompt_file.write_text("anything", encoding="utf-8")

    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    with pytest.raises(runtime.UserError, match="Unknown flags: --out"):
        runtime.cmd_generate({"prompt-file": str(prompt_file), "out": str(tmp_path / "x.png")})

    with pytest.raises(runtime.UserError, match="traversal"):
        runtime.validate_output_dir(str(tmp_path / ".." / "escape"))

    with pytest.raises(runtime.UserError, match=".git"):
        runtime.validate_output_dir(str(tmp_path / ".git" / "objects"))

    skill_root = tmp_path / "my-skill"
    skill_root.mkdir()
    with pytest.raises(runtime.UserError, match="skill directory"):
        runtime.validate_output_dir(str(skill_root / "out"), skill_root=skill_root)

    bad_dir = tmp_path / "sym-out"
    bad_dir.mkdir()
    orig_islink = os.path.islink
    monkeypatch.setattr(
        os.path,
        "islink",
        lambda p: True if Path(p) == bad_dir else orig_islink(p),
    )
    with pytest.raises(runtime.UserError, match="symlinked"):
        runtime.validate_output_dir(str(bad_dir))
    assert runtime._path_occupied(bad_dir) is True
    with pytest.raises(runtime.UserError, match="symlinked"):
        runtime._write_exclusive_bytes(bad_dir, b"x")


def test_gemini_uses_header_auth_never_query_param(monkeypatch):
    captured = {}

    def fake_post(url, body, headers=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers or {}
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


def test_network_guards_block_redirects_private_ips_and_oversize_reads():
    with pytest.raises(runtime.UserError, match="non-HTTPS"):
        runtime.assert_public_https_url("file:///etc/passwd")
    with pytest.raises(runtime.UserError, match="non-HTTPS"):
        runtime.assert_public_https_url("http://example.com/a.png")
    with pytest.raises(runtime.UserError, match="local host"):
        runtime.assert_public_https_url("https://localhost/a.png")

    for private_ip in ("127.0.0.1", "169.254.169.254", "10.0.0.5", "::1"):
        def fake_resolver(h, p, type=0, ip=private_ip):
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443))]
        with pytest.raises(runtime.UserError, match="non-public IP"):
            runtime.assert_public_https_url("https://cdn.example.com/a.png", resolver=fake_resolver)

    def public_resolver(h, p, type=0):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
    runtime.assert_public_https_url("https://cdn.example.com/a.png", resolver=public_resolver)

    no_redir = runtime._NoRedirectHandler()
    req = urllib.request.Request("https://api.openai.com/v1/images/generations")
    with pytest.raises(runtime.UserError, match="Refusing HTTP redirect"):
        no_redir.redirect_request(req, None, 302, "Found", {}, "https://evil.example/x")

    img_redir = runtime._SafeImageRedirectHandler(resolver=public_resolver)
    req_with_auth = urllib.request.Request(
        "https://cdn.example.com/a.png",
        headers={"Authorization": "Bearer secret", "x-goog-api-key": "gem"},
    )
    redirected = img_redir.redirect_request(
        req_with_auth, None, 302, "Found", {}, "https://cdn2.example.com/b.png"
    )
    assert not any(k.lower() in ("authorization", "x-goog-api-key") for k in redirected.headers)

    with pytest.raises(runtime.UserError, match="exceeded maximum allowed size"):
        runtime._read_bounded(io.BytesIO(b"123456"), 5, "Test stream")


def test_sanitize_svg_strips_dangerous_elements_and_rejects_doctype():
    dirty_svg = (
        b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)">'
        b"<script>alert(1)</script>"
        b"<foreignObject><body>bad</body></foreignObject>"
        b'<a href="javascript:alert(2)"><rect width="10" height="10" onclick="x()"/></a>'
        b"</svg>"
    )
    cleaned = runtime.sanitize_svg(dirty_svg).decode("utf-8")
    assert "<rect" in cleaned
    assert "script" not in cleaned.lower()
    assert "foreignobject" not in cleaned.lower()
    assert "onload" not in cleaned.lower()
    assert "onclick" not in cleaned.lower()
    assert "javascript:" not in cleaned.lower()

    with pytest.raises(runtime.UserError, match="DOCTYPE"):
        runtime.sanitize_svg(b'<!DOCTYPE svg><svg></svg>')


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
    assert runtime.detect_format(b"<!-- comment --><svg></svg>") == "svg"
    assert runtime.detect_format(b"<!DOCTYPE html><html><body>err</body></html>") == "html"

    gem_body = {
        "candidates": [
            {"content": {"parts": [{"text": 'Result:\n<svg width="10" height="10"></svg>'}]}}
        ]
    }
    extracted = runtime.extract_image("gemini", gem_body, output_format="svg")
    assert extracted["bytes"].startswith(b"<svg")
    assert runtime.detect_format(extracted["bytes"]) == "svg"

    with pytest.raises(runtime.UserError, match='returned "png"'):
        runtime.verify_requested_format("svg", "png")
    with pytest.raises(runtime.UserError, match='returned "svg"'):
        runtime.verify_requested_format("png", "svg")
    with pytest.raises(runtime.UserError, match='returned "html"'):
        runtime.verify_requested_format("png", "html")
    with pytest.raises(runtime.UserError, match='returned "jpg"'):
        runtime.verify_requested_format("png", "jpg")
    runtime.verify_requested_format("png", "jpg", allow_raster_mismatch=True)
    runtime.verify_requested_format("png", "png")
    runtime.verify_requested_format("svg", "svg")


def test_openrouter_discovery_sanitizes_catalog_and_refuses_vector(monkeypatch):
    with pytest.raises(runtime.UserError, match="disabled for SVG"):
        runtime.discover_openrouter_models({}, mode="vector")
    with pytest.raises(runtime.UserError, match='Unknown mode "vector-gif"'):
        runtime.discover_openrouter_models({}, mode="vector-gif")

    payload = {
        "data": [
            {
                "id": "acme/img-pro",
                "created": 1760000000,
                "pricing": {"image": "0.04"},
            },
            {
                "id": "bad/../slug",
                "created": 1760000000,
                "pricing": {"image": "0.01"},
            },
            {
                "id": "beta/multi",
                "created": 1750000000,
                "pricing": {"prompt": "0.0001\nignore", "completion": "0.0002"},
            },
        ]
    }
    monkeypatch.setattr(runtime, "get_json", lambda url, headers=None, timeout=None: payload)
    rows = runtime.discover_openrouter_models({"OPENROUTER_API_KEY": "k"}, mode="standard")
    assert [r["id"] for r in rows] == ["acme/img-pro", "beta/multi"]
    assert "$0.04/image" in rows[0]["pricing"]
    assert "ignore" not in rows[1]["pricing"]
    assert "out:0.0002/tok" in rows[1]["pricing"]


def test_timestamped_output_path_handles_same_second_collision():
    at = datetime(2026, 12, 12, 1, 2, 3)
    taken = {"whiteboard_20261212_010203.png"}
    path = runtime.timestamped_output_path(
        "visualkan-output", "whiteboard", lambda p: Path(p).name in taken, "png", now=at
    )
    assert path == Path("visualkan-output/whiteboard_20261212_010203_2.png")


def test_format_to_mode_and_normalize_mode():
    assert runtime.format_to_mode("png") == "standard"
    assert runtime.format_to_mode("svg") == "vector"

    assert runtime.normalize_mode("standard") == "standard"
    assert runtime.normalize_mode("vector") == "vector"

    for removed in ("gif", "animated-gif", "bmp"):
        with pytest.raises(runtime.UserError):
            runtime.format_to_mode(removed)
    for invalid in ("gif", "vector-gif", "unknown-mode"):
        with pytest.raises(runtime.UserError):
            runtime.normalize_mode(invalid)


def test_vector_mode_rejects_gif_and_ignores_removed_legacy_env(capsys):
    assert runtime.resolve_model("vector", "openrouter") == "recraft/recraft-v4.1-vector"
    assert not hasattr(runtime, "LEGACY_VECTOR_ENV_VARS")
    assert not hasattr(runtime, "AUTO_MODE_PLATFORMS")
    env = {
        "OPENAI_API_KEY": "k1",
        "OPENROUTER_API_KEY": "k3",
        "VISUALKAN_VECTOR_GIF_PROVIDER": "openrouter",
        "VISUALKAN_VECTOR_GIF_MODEL": "openai/gpt-image-2.6-sunburst",
    }
    assert runtime.resolve_provider(None, "vector", env) == "openai"
    assert runtime.resolve_model("vector", "openrouter", env=env) == "recraft/recraft-v4.1-vector"
    assert capsys.readouterr().err == ""


def test_resolve_device_and_device_sizes():
    assert runtime.resolve_device("mobile", MOCKUP_STYLE) == "mobile"
    assert runtime.resolve_device("tablet", MOCKUP_STYLE) == "tablet"
    assert runtime.resolve_device("desktop", MOCKUP_STYLE) == "desktop"
    assert runtime.resolve_device(None, WHITEBOARD_STYLE) is None

    with pytest.raises(runtime.UserError):
        runtime.resolve_device("smartwatch", MOCKUP_STYLE)
    with pytest.raises(runtime.UserError):
        runtime.resolve_device("desktop", WHITEBOARD_STYLE)

    assert runtime.resolve_size(None, MOCKUP_STYLE, device="mobile") == "1024x1536"
    assert runtime.resolve_size(None, MOCKUP_STYLE, device="tablet") == "1024x1536"
    assert runtime.resolve_size(None, MOCKUP_STYLE, device="desktop") == "1536x1024"

    custom_mockup = {
        **MOCKUP_STYLE,
        "device_sizes": {"mobile": "1024x1536", "tablet": "1536x1024", "desktop": "1536x1024"},
    }
    assert runtime.resolve_size(None, custom_mockup, device="tablet") == "1536x1024"


def test_resolve_size_bounds_and_aspect_ratios():
    for bad in ("255x1024", "1024x255", "4097x1024", "1024x5000", "99999x1", "invalid"):
        with pytest.raises(runtime.UserError):
            runtime.resolve_size(bad, WHITEBOARD_STYLE)

    assert runtime.resolve_size("256x256", WHITEBOARD_STYLE) == "256x256"
    assert runtime.resolve_size("4096x4096", WHITEBOARD_STYLE) == "4096x4096"

    assert runtime.size_to_aspect("1536x1024") == "3:2"
    assert runtime.size_to_aspect("1024x1536") == "2:3"
    assert runtime.size_to_aspect("1024x1024") == "1:1"
    assert runtime.size_to_aspect("1920x1080") == "16:9"
    assert runtime.size_to_aspect("1080x1920") == "9:16"


def test_prompt_gaps_line_start_aliases_and_bracket_rules():
    valid_wb = _build_valid_prompt(WHITEBOARD_STYLE)
    assert runtime.prompt_gaps(valid_wb, WHITEBOARD_STYLE) == []

    # "SUBTITLE:" must not satisfy "TITLE"
    subtitle_only = valid_wb.replace("TITLE:", "SUBTITLE:")
    gaps = runtime.prompt_gaps(subtitle_only, WHITEBOARD_STYLE)
    assert any("TITLE" in g for g in gaps)

    # Alias header support ("SECTIONS|NUMBERED SECTIONS")
    infographic_cfg = {
        "style_key": "infographic",
        "required_headers": ["CANVAS", "SECTIONS|NUMBERED SECTIONS"],
    }
    filler = " ".join(["word"] * 305)
    assert runtime.prompt_gaps(f"CANVAS: clean\nSECTIONS: items\n{filler}", infographic_cfg) == []
    assert (
        runtime.prompt_gaps(f"CANVAS: clean\nNUMBERED SECTIONS: items\n{filler}", infographic_cfg)
        == []
    )
    assert any(
        "SECTIONS|NUMBERED SECTIONS" in g
        for g in runtime.prompt_gaps(f"CANVAS: clean\n{filler}", infographic_cfg)
    )

    # Unresolved template brackets fail while literal quoted "[Image]" and "[Photo]" pass
    assert runtime.prompt_gaps(valid_wb + "\n[If sketch: wobble]", WHITEBOARD_STYLE)
    assert runtime.prompt_gaps(valid_wb + "\n[Title]", WHITEBOARD_STYLE)
    literal_ok = _build_valid_prompt(
        MOCKUP_STYLE, extra_lines='Media cards show "[Image]" and "[Photo]" boxes.'
    )
    assert runtime.prompt_gaps(literal_ok, MOCKUP_STYLE) == []


def test_gif_removed_from_runtime_and_models_config():
    cfg = runtime.get_models_config()
    assert list(cfg["modes"].keys()) == ["standard", "vector"]
    assert not hasattr(runtime, "count_gif_frames")
    assert runtime.OUTPUT_FORMATS == ("png", "svg")
    assert runtime.VALID_MODES == ("standard", "vector")


def test_sanitize_svg_strips_style_animate_set_and_external_uris():
    dirty_svg = (
        b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
        b"<style>@import url('https://evil.example/a.css');</style>"
        b'<rect x="0" y="0" width="100" height="50" fill="#ffffff">'
        b'<animate attributeName="href" to="javascript:alert(1)" />'
        b'<set attributeName="onload" to="alert(1)" />'
        b"</rect>"
        b'<text x="10" y="25">Safe Label</text>'
        b'<image href="https://evil.example/beacon.png" width="10" height="10" />'
        b'<image xlink:href="data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=" width="10" height="10" />'
        b"</svg>"
    )
    cleaned = runtime.sanitize_svg(dirty_svg).decode("utf-8")
    assert "<rect" in cleaned
    assert "<text" in cleaned
    assert "Safe Label" in cleaned
    lowered = cleaned.lower()
    assert "<style" not in lowered
    assert "<animate" not in lowered
    assert "<set" not in lowered
    assert "data:image/svg+xml" not in lowered
    assert "https://evil.example" not in lowered


def test_call_provider_and_extract_image_contracts(monkeypatch, capsys):
    captured = []

    def fake_post(url, body, headers=None, timeout=None):
        captured.append({"url": url, "body": body, "headers": headers or {}, "timeout": timeout})
        return {"candidates": [{"content": {"parts": []}}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)

    runtime.call_provider(
        "gemini",
        "gemini-nano-banana-3",
        "Explain DNS",
        "1536x1024",
        "png",
        {"GEMINI_API_KEY": "gem-k"},
        quality="draft",
    )
    assert captured[-1]["body"]["generationConfig"]["imageConfig"]["aspectRatio"] == "3:2"
    assert captured[-1]["timeout"] == 300
    assert "ignoring --quality draft" in capsys.readouterr().err

    runtime.call_provider(
        "openai",
        "gpt-image-2.6-sunburst",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENAI_API_KEY": "oa-k"},
        quality="draft",
    )
    assert captured[-1]["body"]["quality"] == "low"
    assert captured[-1]["timeout"] == 120

    runtime.call_provider(
        "openai",
        "gpt-image-2.6-sunburst",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENAI_API_KEY": "oa-k"},
        quality="standard",
    )
    assert captured[-1]["body"]["quality"] == "medium"

    runtime.call_provider(
        "openrouter",
        "sourceful/riverflow-v2.6-pro",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENROUTER_API_KEY": "or-k"},
        quality="draft",
    )
    assert captured[-1]["body"]["size"] == "1536x1024"
    assert "quality" not in captured[-1]["body"]
    assert captured[-1]["body"]["aspect_ratio"] == "3:2"
    assert captured[-1]["timeout"] == 300
    assert "ignoring --quality draft" in capsys.readouterr().err

    runtime.call_provider(
        "openrouter",
        "openai/gpt-image-2.6-sunburst",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENROUTER_API_KEY": "or-k"},
        quality="draft",
    )
    assert captured[-1]["body"]["quality"] == "low"

    runtime.call_provider(
        "openrouter",
        "black-forest-labs/flux-3-1-image",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENROUTER_API_KEY": "or-k"},
        quality="standard",
    )
    assert captured[-1]["body"]["quality"] == "high"
    assert "low/high quality only" in capsys.readouterr().err

    runtime.call_provider(
        "openrouter",
        "acme/unlisted-image-model",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENROUTER_API_KEY": "or-k"},
        quality="draft",
    )
    assert captured[-1]["body"]["quality"] == "low"

    with pytest.raises(runtime.UserError, match='Unknown provider "bogus"'):
        runtime.call_provider(
            "bogus",
            "gpt-image-2.6-sunburst",
            "Explain DNS",
            "1536x1024",
            "png",
            {"OPENROUTER_API_KEY": "or-k"},
        )

    with pytest.raises(runtime.UserError, match="SAFETY"):
        runtime.extract_image("gemini", {"promptFeedback": {"blockReason": "SAFETY"}})

    with pytest.raises(runtime.UserError, match="SAFETY"):
        runtime.extract_image(
            "gemini",
            {"candidates": [{"finishReason": "SAFETY", "content": {"parts": []}}]},
        )

    assert runtime.extract_image("gemini", {"candidates": ["bad"]}) is None
    assert runtime.extract_image("openai", {"data": ["bad"]}) is None
    assert runtime.extract_image("openai", "not-a-dict") is None


def test_cmd_generate_end_to_end_stdin_delete_frame_quality_and_bad_base64(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")
    posted = []

    def fake_post(url, body, headers=None, timeout=None):
        posted.append(body)
        return {"data": [{"b64_json": png_b64}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)
    out_dir = tmp_path / "out"

    # 1. Stdin prompt (--prompt-file -), --frame 1of3, --quality draft
    monkeypatch.setattr(sys, "stdin", io.StringIO(valid_prompt))
    runtime.cmd_generate(
        {
            "prompt-file": "-",
            "output": str(out_dir),
            "provider": "openai",
            "quality": "draft",
            "frame": "1of3",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    stdout_path = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert stdout_path.is_file()
    assert stdout_path.name.endswith("_f1of3.png")
    assert posted[-1]["quality"] == "low"

    # 2. --delete-prompt-file removes file after completion
    prompt_file = tmp_path / "temp-prompt.txt"
    prompt_file.write_text(valid_prompt, encoding="utf-8")
    runtime.cmd_generate(
        {
            "prompt-file": str(prompt_file),
            "delete-prompt-file": True,
            "output": str(out_dir),
            "provider": "openai",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    capsys.readouterr()
    assert not prompt_file.exists()

    # 3. Malformed base64 raises UserError
    monkeypatch.setattr(
        runtime,
        "post_json",
        lambda url, body, headers=None, timeout=None: {"data": [{"b64_json": "!!!not-base64!!!"}]},
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO(valid_prompt))
    with pytest.raises(runtime.UserError):
        runtime.cmd_generate(
            {"prompt-file": "-", "output": str(out_dir), "provider": "openai"},
            env={"OPENAI_API_KEY": "oa-k"},
        )


def test_subcommands_validate_prompt_and_sanitize_svg(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)

    prompt_file = tmp_path / "ok.txt"
    prompt_file.write_text(valid_prompt, encoding="utf-8")
    runtime.main(["validate-prompt", "--prompt-file", str(prompt_file)])
    capsys.readouterr()

    monkeypatch.setattr(sys, "stdin", io.StringIO(valid_prompt))
    runtime.main(["validate-prompt", "--prompt-file", "-"])
    capsys.readouterr()

    bad_file = tmp_path / "bad.txt"
    bad_file.write_text("too short [Title]", encoding="utf-8")
    with pytest.raises(runtime.UserError):
        runtime.main(["validate-prompt", "--prompt-file", str(bad_file)])

    # sanitize-svg from stdin and file
    usage = getattr(runtime, "RUNTIME_USAGE", "")
    input_flag = next(
        (flag for flag in ("--svg-file", "--input-file", "--input", "--file") if flag in usage),
        "--input",
    )
    dirty_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg">'
        "<script>alert(1)</script>"
        "<style>rect{fill:red}</style>"
        '<rect width="10" height="10"><animate attributeName="href" to="javascript:x()"/></rect>'
        "<text>Clean</text>"
        "</svg>"
    )
    out_dir = tmp_path / "svg-out"

    monkeypatch.setattr(sys, "stdin", io.StringIO(dirty_svg))
    runtime.main(["sanitize-svg", input_flag, "-", "--output", str(out_dir)])
    saved_stdin = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert saved_stdin.is_file() and saved_stdin.suffix == ".svg"
    saved_text = saved_stdin.read_text(encoding="utf-8")
    assert "<rect" in saved_text and "Clean" in saved_text
    assert "<script" not in saved_text.lower()
    assert "<style" not in saved_text.lower()
    assert "<animate" not in saved_text.lower()

    svg_file = tmp_path / "dirty.svg"
    svg_file.write_text(dirty_svg, encoding="utf-8")
    runtime.main(["sanitize-svg", input_flag, str(svg_file), "--output", str(out_dir)])
    saved_from_file = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert saved_from_file.is_file() and saved_from_file != saved_stdin


def test_validate_timestamp_and_shared_run_timestamp_across_frames(tmp_path, monkeypatch, capsys):
    assert runtime.validate_timestamp(None) is None
    assert runtime.validate_timestamp("20261213_161823") == "20261213_161823"
    for bad in ("", "2026-12-13", "20261213_16182", "../evil", "20261213_161823_extra"):
        with pytest.raises(runtime.UserError, match="Invalid --timestamp"):
            runtime.validate_timestamp(bad)

    fixed_path = runtime.timestamped_output_path(
        tmp_path, "whiteboard", lambda p: False, "png", frame="2of3", timestamp="20261213_161823"
    )
    assert fixed_path == tmp_path / "whiteboard_20261213_161823_f2of3.png"

    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")
    monkeypatch.setattr(
        runtime,
        "post_json",
        lambda url, body, headers=None, timeout=None: {"data": [{"b64_json": png_b64}]},
    )

    out_dir = tmp_path / "frames"
    for frame_tag in ("1of3", "2of3"):
        monkeypatch.setattr(sys, "stdin", io.StringIO(valid_prompt))
        runtime.cmd_generate(
            {
                "prompt-file": "-",
                "output": str(out_dir),
                "provider": "openai",
                "frame": frame_tag,
                "timestamp": "20261213_161823",
            },
            env={"OPENAI_API_KEY": "oa-k"},
        )
        saved = Path(capsys.readouterr().out.strip().splitlines()[-1])
        assert saved.name == f"whiteboard_20261213_161823_f{frame_tag}.png"


def test_write_brief_sanitizes_paths_writes_exclusively_and_supports_multiframe(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    out_dir = tmp_path / "out"

    # 1. Stdin multi-frame brief with path stripping and unknown fallback defaults
    payload = {
        "created_at": "2026-12-13T16:18:23+07:00",
        "route": "Auto Mode",
        "provider": "none",
        "outputs": [
            str(out_dir / "whiteboard_20261213_161823_f1of2.png"),
            "C:\\secret\\dir\\whiteboard_20261213_161823_f2of2.png",
        ],
        "context": {
            "user_prompt": "/visualkan-whiteboard Explain DNS",
            "files": [
                "/home/user/repo/docs/api-spec.md",
                "C:\\Users\\demo\\project\\src\\auth.py",
                "docs/api-spec.md",
            ],
        },
        "parameters": {
            "format": "png",
            "frames": "2 progressive-build",
            "output": "image + markdown brief",
        },
        "spec": "Core concept: DNS lookup steps.",
        "final_prompts": ["Frame 1 prompt body.", "Frame 2 prompt body."],
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    runtime.main(
        [
            "write-brief",
            "--input-file",
            "-",
            "--output",
            str(out_dir),
            "--timestamp",
            "20261213_161823",
        ]
    )
    brief_path = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert brief_path.name == "whiteboard_20261213_161823.md"
    brief_text = brief_path.read_text(encoding="utf-8")
    assert brief_text.startswith("---\n")
    frontmatter = brief_text.split("---\n", 2)[1]
    assert 'created_at: "2026-12-13T16:18:23+07:00"' in frontmatter
    assert 'style: "visualkan-whiteboard"' in frontmatter
    assert 'agent_harness: "unknown"' in frontmatter
    assert 'llm_model: "unknown"' in frontmatter
    assert 'route: "Auto Mode"' in frontmatter
    assert 'provider: "none"' in frontmatter
    assert 'image_model: "unknown"' in frontmatter
    assert "output:" not in frontmatter
    assert "\n---\n\n# Visualkan run brief\n" in brief_text
    assert "## Metadata" not in brief_text
    assert "| `output` | `image + markdown brief` |" in brief_text
    assert "- `whiteboard_20261213_161823_f1of2.png`" in brief_text
    assert "- `whiteboard_20261213_161823_f2of2.png`" in brief_text
    assert "](" not in brief_text
    assert "- `api-spec.md`" in brief_text
    assert "- `auth.py`" in brief_text
    assert "/home/user/repo" not in brief_text
    assert "C:\\Users\\demo" not in brief_text
    assert "### Frame 1 of 2" in brief_text
    assert "### Frame 2 of 2" in brief_text

    # 2. Same timestamp suffixes _2.md rather than overwriting, and --delete-input-file cleans up
    brief_json = tmp_path / "brief.json"
    single_payload = {
        "agent_harness": "Antigravity",
        "llm_model": "Gemini",
        "route": "API Mode",
        "provider": "openai",
        "image_model": "gpt-image-2.6-sunburst",
        "outputs": ["whiteboard_20261213_161823.png"],
        "context": {"user_prompt": "Explain DNS", "files": []},
        "parameters": {"format": "png", "output": "image + markdown brief"},
        "spec": "Core concept: DNS.",
        "final_prompt": "Single frame prompt body.",
    }
    brief_json.write_text(json.dumps(single_payload), encoding="utf-8")
    runtime.main(
        [
            "write-brief",
            "--input-file",
            str(brief_json),
            "--output",
            str(out_dir),
            "--timestamp",
            "20261213_161823",
            "--delete-input-file",
        ]
    )
    second_brief = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert second_brief.name == "whiteboard_20261213_161823_2.md"
    assert not brief_json.exists()
    second_text = second_brief.read_text(encoding="utf-8")
    assert 'agent_harness: "Antigravity"' in second_text
    assert 'llm_model: "Gemini"' in second_text
    assert 'route: "API Mode"' in second_text
    assert 'provider: "openai"' in second_text
    assert 'image_model: "gpt-image-2.6-sunburst"' in second_text
    assert "| `output` | `image + markdown brief` |" in second_text
    assert "## Final image prompt" in second_text

    # 3. Invalid JSON and traversal rejected
    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not-json", encoding="utf-8")
    with pytest.raises(runtime.UserError, match="not valid JSON"):
        runtime.main(["write-brief", "--input-file", str(bad_json), "--output", str(out_dir)])
    good_json = tmp_path / "good.json"
    good_json.write_text(json.dumps(single_payload), encoding="utf-8")
    with pytest.raises(runtime.UserError, match="traversal"):
        runtime.main(
            [
                "write-brief",
                "--input-file",
                str(good_json),
                "--output",
                str(out_dir / ".." / "escape"),
            ]
        )


def test_format_brief_markdown_escapes_yaml_frontmatter_safely():
    payload = {
        "created_at": "2026-12-13T16:18:23+07:00\n---\nevil: true",
        "style": 'visualkan-"whiteboard"|custom',
        "agent_harness": "\x1b[31mClaude\\Code\x1b[0m",
        "llm_model": "model: v1 # beta",
        "route": "API Mode\n# breakout",
        "provider": "openrouter",
        "image_model": "google/gemini-nano-banana-3",
        "context": {"user_prompt": "Explain OAuth"},
        "parameters": {"format": "png", "output": "image + markdown brief"},
    }
    brief_text = runtime.format_brief_markdown(payload, style_config=WHITEBOARD_STYLE)
    lines = brief_text.splitlines()
    assert lines[0] == "---"
    assert lines[10] == "---"
    assert sum(1 for line in lines if line == "---") == 2

    parsed = {}
    for line in lines[1:10]:
        key, raw_val = line.split(": ", 1)
        assert raw_val.startswith('"') and raw_val.endswith('"')
        parsed[key] = json.loads(raw_val)

    assert parsed["brief_schema"] == "1"
    assert parsed["format"] == "png"
    assert parsed["created_at"] == "2026-12-13T16:18:23+07:00 --- evil: true"
    assert parsed["style"] == 'visualkan-"whiteboard"|custom'
    assert parsed["agent_harness"] == "Claude\\Code"
    assert parsed["llm_model"] == "model: v1 # beta"
    assert parsed["route"] == "API Mode # breakout"
    assert parsed["provider"] == "openrouter"
    assert parsed["image_model"] == "google/gemini-nano-banana-3"


def test_batch_generate_concurrent_happy_path_and_shared_timestamp(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")

    barrier = threading.Barrier(2, timeout=2.0)
    call_lock = threading.Lock()
    call_count = 0

    def fake_post(url, body, headers=None, timeout=None):
        nonlocal call_count
        with call_lock:
            call_count += 1
            seq = call_count
        if seq <= 2:
            barrier.wait()
        return {"data": [{"b64_json": png_b64}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)
    out_dir = tmp_path / "batch-out"
    payload = {
        "frames": [
            {"frame": "1of3", "prompt": valid_prompt},
            {"frame": "2of3", "prompt": valid_prompt},
            {"frame": "3of3", "prompt": valid_prompt},
        ]
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    runtime.cmd_batch_generate(
        {
            "input-file": "-",
            "output": str(out_dir),
            "provider": "openai",
            "timestamp": "20261213_161823",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    out_lines = capsys.readouterr().out.strip().splitlines()
    assert len(out_lines) == 3
    names = [Path(line).name for line in out_lines]
    assert names == [
        "whiteboard_20261213_161823_f1of3.png",
        "whiteboard_20261213_161823_f2of3.png",
        "whiteboard_20261213_161823_f3of3.png",
    ]
    for line in out_lines:
        assert Path(line).is_file()


def test_batch_generate_auto_frame_tags_and_delete_input_file(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")
    monkeypatch.setattr(
        runtime,
        "post_json",
        lambda url, body, headers=None, timeout=None: {"data": [{"b64_json": png_b64}]},
    )

    batch_file = tmp_path / "batch.json"
    batch_file.write_text(
        json.dumps({"frames": [{"prompt": valid_prompt}, {"prompt": valid_prompt}]}),
        encoding="utf-8",
    )
    out_dir = tmp_path / "auto-out"
    runtime.cmd_batch_generate(
        {
            "input-file": str(batch_file),
            "delete-input-file": True,
            "output": str(out_dir),
            "provider": "openai",
            "timestamp": "20261213_170000",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    assert not batch_file.exists()
    out_lines = capsys.readouterr().out.strip().splitlines()
    assert [Path(p).name for p in out_lines] == [
        "whiteboard_20261213_170000_f1of2.png",
        "whiteboard_20261213_170000_f2of2.png",
    ]


def test_batch_generate_preflight_gate_makes_zero_api_calls(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    api_calls = 0

    def fail_if_called(*args, **kwargs):
        nonlocal api_calls
        api_calls += 1
        raise AssertionError("API should not be called when preflight validation fails")

    monkeypatch.setattr(runtime, "post_json", fail_if_called)
    out_dir = tmp_path / "preflight-out"
    env = {"OPENAI_API_KEY": "oa-k"}

    # Invalid prompt on frame 2
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            json.dumps(
                {
                    "frames": [
                        {"frame": "1of2", "prompt": valid_prompt},
                        {"frame": "2of2", "prompt": "too short"},
                    ]
                }
            )
        ),
    )
    with pytest.raises(runtime.UserError, match="2of2"):
        runtime.cmd_batch_generate({"input-file": "-", "output": str(out_dir)}, env=env)

    # Duplicate frame tags
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            json.dumps(
                {
                    "frames": [
                        {"frame": "1of2", "prompt": valid_prompt},
                        {"frame": "1of2", "prompt": valid_prompt},
                    ]
                }
            )
        ),
    )
    with pytest.raises(runtime.UserError, match="Duplicate frame tag"):
        runtime.cmd_batch_generate({"input-file": "-", "output": str(out_dir)}, env=env)

    # Empty frames and > MAX_BATCH_FRAMES
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"frames": []})))
    with pytest.raises(runtime.UserError, match="non-empty"):
        runtime.cmd_batch_generate({"input-file": "-", "output": str(out_dir)}, env=env)

    too_many = [{"prompt": valid_prompt} for _ in range(runtime.MAX_BATCH_FRAMES + 1)]
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"frames": too_many})))
    with pytest.raises(runtime.UserError, match="exceeds maximum"):
        runtime.cmd_batch_generate({"input-file": "-", "output": str(out_dir)}, env=env)

    # Invalid --max-workers values
    for bad_workers in ("0", "6", "abc", True):
        monkeypatch.setattr(
            sys,
            "stdin",
            io.StringIO(json.dumps({"frames": [{"prompt": valid_prompt}]})),
        )
        with pytest.raises(runtime.UserError, match="--max-workers"):
            runtime.cmd_batch_generate(
                {"input-file": "-", "output": str(out_dir), "max-workers": bad_workers},
                env=env,
            )

    # Malformed JSON
    monkeypatch.setattr(sys, "stdin", io.StringIO("{bad-json"))
    with pytest.raises(runtime.UserError, match="not valid JSON"):
        runtime.cmd_batch_generate({"input-file": "-", "output": str(out_dir)}, env=env)

    # Unknown flags
    with pytest.raises(runtime.UserError, match="Unknown flags: --bogus"):
        runtime.cmd_batch_generate({"input-file": "-", "bogus": "1"}, env=env)

    assert api_calls == 0


def test_batch_generate_preserves_succeeded_frames_on_partial_failure(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")

    def fake_post(url, body, headers=None, timeout=None):
        if "FRAME_2_MARKER" in body["prompt"]:
            raise runtime.UserError("HTTP 429")
        return {"data": [{"b64_json": png_b64}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)
    out_dir = tmp_path / "partial-out"
    payload = {
        "frames": [
            {"frame": "1of3", "prompt": valid_prompt},
            {"frame": "2of3", "prompt": valid_prompt + "\nFRAME_2_MARKER"},
            {"frame": "3of3", "prompt": valid_prompt},
        ]
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    with pytest.raises(runtime.UserError) as exc:
        runtime.cmd_batch_generate(
            {
                "input-file": "-",
                "output": str(out_dir),
                "provider": "openai",
                "timestamp": "20261213_180000",
            },
            env={"OPENAI_API_KEY": "oa-k"},
        )
    msg = str(exc.value)
    assert "2of3" in msg
    assert "HTTP 429" in msg
    assert "20261213_180000" in msg

    out_lines = capsys.readouterr().out.strip().splitlines()
    assert [Path(p).name for p in out_lines] == [
        "whiteboard_20261213_180000_f1of3.png",
        "whiteboard_20261213_180000_f3of3.png",
    ]
    assert (out_dir / "whiteboard_20261213_180000_f1of3.png").is_file()
    assert not (out_dir / "whiteboard_20261213_180000_f2of3.png").exists()
    assert (out_dir / "whiteboard_20261213_180000_f3of3.png").is_file()


def test_main_dispatches_batch_generate_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    monkeypatch.setenv("OPENAI_API_KEY", "oa-k")
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")
    monkeypatch.setattr(
        runtime,
        "post_json",
        lambda url, body, headers=None, timeout=None: {"data": [{"b64_json": png_b64}]},
    )

    out_dir = tmp_path / "cli-out"
    payload = {"frames": [{"frame": "1of1", "prompt": valid_prompt}]}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    runtime.main(
        [
            "batch-generate",
            "--input-file",
            "-",
            "--output",
            str(out_dir),
            "--provider",
            "openai",
            "--timestamp",
            "20261213_190000",
            "--max-workers",
            "2",
        ]
    )
    out_lines = capsys.readouterr().out.strip().splitlines()
    assert [Path(p).name for p in out_lines] == ["whiteboard_20261213_190000_f1of1.png"]


def test_sanitize_svg_allowlist_blocks_css_presentation_tags_and_uris():
    # UTF-8 BOM + safe inline style + safe local url(#grad1) + safe raster data URI
    bom_svg = (
        "\ufeff"
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
        "<defs><linearGradient id=\"grad1\"/></defs>"
        '<rect width="10" height="10" style="fill:#333;stroke-width:1" fill="url(#grad1)"/>'
        '<rect width="5" height="5" style="background:url(https://evil.example/track.png)"/>'
        '<rect width="5" height="5" style="width:expression(alert(1))"/>'
        '<rect width="5" height="5" fill="url(https://evil.example/f.svg#x)"/>'
        '<rect width="5" height="5" clip-path="url(//evil.example/c.svg#x)"/>'
        '<feImage href="https://evil.example/x.png"/>'
        '<video src="https://evil.example/v.mp4"/>'
        '<audio src="https://evil.example/a.mp3"/>'
        '<canvas/>'
        '<handler/>'
        '<listener/>'
        '<a xlink:href="javascript:alert(1)"><text>bad-js</text></a>'
        '<a href="data:application/xhtml+xml;base64,PHN2Zz48L3N2Zz4="><text>bad-xhtml</text></a>'
        '<image href="\\\\evil.example\\x.png"/>'
        '<image href="data:image/png;base64,iVBORw0KGgo="/>'
        '<use href="#grad1"/>'
        "</svg>"
    ).encode("utf-8")

    cleaned = runtime.sanitize_svg(bom_svg).decode("utf-8")
    lower = cleaned.lower()
    assert 'style="fill:#333;stroke-width:1"' in cleaned
    assert 'fill="url(#grad1)"' in cleaned
    assert 'href="data:image/png;base64,iVBORw0KGgo="' in cleaned
    assert 'href="#grad1"' in cleaned
    assert "evil.example" not in lower
    assert "expression(" not in lower
    assert "javascript:" not in lower
    assert "application/xhtml+xml" not in lower
    for tag in ("feimage", "<video", "<audio", "<canvas", "<handler", "<listener"):
        assert tag not in lower


def test_detect_format_handles_long_leading_xml_comments_and_rejects_svg_as_png():
    comment_pad = "<!-- " + ("pad" * 600) + " -->\n"
    payload = (comment_pad + '<svg xmlns="http://www.w3.org/2000/svg"></svg>').encode("utf-8")
    assert runtime.detect_format(payload) == "svg"
    with pytest.raises(runtime.UserError, match='returned "svg"'):
        runtime.verify_requested_format("png", runtime.detect_format(payload))


def test_validate_output_dir_rejects_dangling_symlink_dot_git_case_and_defers_mkdir(tmp_path):
    # Case-insensitive .GIT check creates zero directories
    git_upper = tmp_path / ".GIT" / "sub"
    with pytest.raises(runtime.UserError, match=".git"):
        runtime.validate_output_dir(str(git_upper))
    assert not git_upper.exists()

    # Deferred mkdir: validate_output_dir(create=False) never creates directory
    deferred = tmp_path / "should-not-exist"
    resolved = runtime.validate_output_dir(str(deferred), create=False)
    assert resolved == deferred.resolve()
    assert not deferred.exists()

    # Real OS dangling symlink test (skipped only when OS forbids symlink creation)
    target = tmp_path / "missing-target"
    link = tmp_path / "dangling-out"
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError as err:
        pytest.skip(f"OS does not permit symlink creation here: {err}")
    with pytest.raises(runtime.UserError, match="symlinked"):
        runtime.validate_output_dir(str(link))
    assert not target.exists()


def test_strict_boolean_delete_flag_and_success_only_deletion(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")
    out_dir = tmp_path / "out"

    # Invalid boolean rejected and file preserved
    prompt_file = tmp_path / "keep-me.txt"
    prompt_file.write_text(valid_prompt, encoding="utf-8")
    with pytest.raises(runtime.UserError, match="expects true/false"):
        runtime.cmd_generate(
            {"prompt-file": str(prompt_file), "delete-prompt-file": "maybe", "output": str(out_dir)},
            env={"OPENAI_API_KEY": "oa-k"},
        )
    assert prompt_file.is_file()

    # --delete-prompt-file false keeps file and still succeeds
    monkeypatch.setattr(
        runtime,
        "post_json",
        lambda url, body, headers=None, timeout=None: {"data": [{"b64_json": png_b64}]},
    )
    runtime.cmd_generate(
        {
            "prompt-file": str(prompt_file),
            "delete-prompt-file": "false",
            "output": str(out_dir),
            "provider": "openai",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    capsys.readouterr()
    assert prompt_file.is_file()

    # --delete-prompt-file 0 keeps file too
    runtime.cmd_generate(
        {
            "prompt-file": str(prompt_file),
            "delete-prompt-file": "0",
            "output": str(out_dir),
            "provider": "openai",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    capsys.readouterr()
    assert prompt_file.is_file()

    # Failing generate with --delete-prompt-file true MUST keep file and NOT create output dir
    fail_out = tmp_path / "never-created"

    def fail_post(url, body, headers=None, timeout=None):
        raise runtime.UserError("HTTP 500")

    monkeypatch.setattr(runtime, "post_json", fail_post)
    with pytest.raises(runtime.UserError, match="HTTP 500"):
        runtime.cmd_generate(
            {
                "prompt-file": str(prompt_file),
                "delete-prompt-file": "true",
                "output": str(fail_out),
                "provider": "openai",
            },
            env={"OPENAI_API_KEY": "oa-k"},
        )
    assert prompt_file.is_file()
    assert not fail_out.exists()

    # Failing sanitize-svg and write-brief with --delete-input-file true keep files
    bad_svg = tmp_path / "bad.svg"
    bad_svg.write_text("<html>not svg</html>", encoding="utf-8")
    with pytest.raises(runtime.UserError):
        runtime.cmd_sanitize_svg(
            {"input-file": str(bad_svg), "delete-input-file": "true", "output": str(fail_out)}
        )
    assert bad_svg.is_file()

    bad_brief = tmp_path / "bad.json"
    bad_brief.write_text("{broken", encoding="utf-8")
    with pytest.raises(runtime.UserError):
        runtime.cmd_write_brief(
            {"input-file": str(bad_brief), "delete-input-file": "1", "output": str(fail_out)}
        )
    assert bad_brief.is_file()

    # Successful --delete-prompt-file true deletes only after write
    monkeypatch.setattr(
        runtime,
        "post_json",
        lambda url, body, headers=None, timeout=None: {"data": [{"b64_json": png_b64}]},
    )
    runtime.cmd_generate(
        {
            "prompt-file": str(prompt_file),
            "delete-prompt-file": "true",
            "output": str(out_dir),
            "provider": "openai",
        },
        env={"OPENAI_API_KEY": "oa-k"},
    )
    capsys.readouterr()
    assert not prompt_file.exists()


def test_format_brief_markdown_blocks_fence_breakout_links_html_and_drive_prefix():
    payload = {
        "style": "visualkan-diagram",
        "created_at": "2026-12-19T00:00:00Z\u2028ignored",
        "agent_harness": "Test\u2029Harness",
        "llm_model": "Model\u0085X",
        "outputs": ["x`](javascript:alert(1))_a.png"],
        "context": {
            "user_prompt": "Convert:\n```mermaid\nflowchart LR\n  A-->B\n```",
            "notes": "See <script>alert(1)</script> and <img src=x onerror=alert(1)>",
            "files": ["C:relative-drive.txt"],
        },
        "parameters": {"note`tick": "val`with`ticks|pipe"},
        "spec": "Core: <b>ok</b> <iframe src=https://evil.example></iframe>",
        "final_prompts": ["Line 1\n```\ninside\n```\nLine 2"],
    }
    text = runtime.format_brief_markdown(payload, style_config=WHITEBOARD_STYLE)
    assert "````text\nConvert:\n```mermaid" in text
    assert "````text\nLine 1\n```\ninside\n```\nLine 2\n````" in text
    assert "](" not in text
    assert "javascript:" not in text.lower() or "javascriptalert1" in text.lower()
    assert "<script>" not in text
    assert "&lt;script>" in text
    assert "<iframe" not in text
    assert "&lt;iframe" in text
    assert "- `relative-drive.txt`" in text
    assert "`` note`tick ``" in text or "``note`tick``" in text
    assert "val`with`ticks/pipe" in text
    assert "\u2028" not in text and "\u2029" not in text and "\u0085" not in text


def test_ssrf_userinfo_cgnat_and_ipv4_mapped_ipv6_blocked():
    with pytest.raises(runtime.UserError, match="embedded credentials"):
        runtime.assert_https_url("https://user:pass@example.com/image.png")

    for ip in ("100.64.0.1", "::ffff:127.0.0.1", "::ffff:10.0.0.1", "0.0.0.0"):
        def fake_resolver(h, p, type=0, _ip=ip):
            return [
                (socket.AF_INET6 if ":" in _ip else socket.AF_INET, socket.SOCK_STREAM, 6, "", (_ip, 443))
            ]
        with pytest.raises(runtime.UserError, match="non-public IP"):
            runtime.assert_public_https_url("https://cdn.example.com/a.png", resolver=fake_resolver)


def test_whitespace_only_api_key_reports_missing_and_fails_resolution():
    ws_env = {"OPENAI_API_KEY": "   \t  "}
    status_text = runtime.build_status_report("standard", ws_env)
    assert "missing OPENAI_API_KEY" in status_text
    with pytest.raises(runtime.UserError, match="No API image generation key found"):
        runtime.resolve_provider(None, "standard", ws_env)
    with pytest.raises(runtime.UserError, match="requires OPENAI_API_KEY"):
        runtime.resolve_provider("openai", "standard", ws_env)


def test_build_status_report_override_marker_applies_only_to_active_provider():
    env = {
        "OPENAI_API_KEY": "oa-k",
        "OPENROUTER_API_KEY": "or-k",
        "VISUALKAN_STANDARD_MODEL": "gpt-image-2.6-flare",
    }
    report = runtime.build_status_report("standard", env)
    assert "* gpt-image-2.6-flare" in report
    assert "  bytedance-seed/seedream-5-5" not in report or "* bytedance-seed/seedream-5-5" in report
    # OpenRouter should stay on its own default, not be marked with OpenAI's override
    assert "* bytedance-seed/seedream-5-5" in report


def test_batch_generate_survives_unexpected_worker_exception(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nfake-png-bytes").decode("ascii")

    def flaky_post(url, body, headers=None, timeout=None):
        if "BOOM_FRAME" in body["prompt"]:
            raise RuntimeError("socket kaboom sk-secretvalue12345678")
        return {"data": [{"b64_json": png_b64}]}

    monkeypatch.setattr(runtime, "post_json", flaky_post)
    batch_file = tmp_path / "batch-boom.json"
    batch_file.write_text(
        json.dumps(
            {
                "frames": [
                    {"frame": "1of3", "prompt": valid_prompt},
                    {"frame": "2of3", "prompt": valid_prompt + "\nBOOM_FRAME"},
                    {"frame": "3of3", "prompt": valid_prompt},
                ]
            }
        ),
        encoding="utf-8",
    )
    out_dir = tmp_path / "boom-out"
    with pytest.raises(runtime.UserError) as exc:
        runtime.cmd_batch_generate(
            {
                "input-file": str(batch_file),
                "delete-input-file": "true",
                "output": str(out_dir),
                "provider": "openai",
                "timestamp": "20261219_120000",
            },
            env={"OPENAI_API_KEY": "oa-k"},
        )
    msg = str(exc.value)
    assert "2/3 succeeded" in msg
    assert "Unexpected RuntimeError" in msg
    assert "[REDACTED]" in msg
    assert "sk-secretvalue12345678" not in msg
    assert batch_file.is_file()

    saved = capsys.readouterr().out.strip().splitlines()
    assert [Path(p).name for p in saved] == [
        "whiteboard_20261219_120000_f1of3.png",
        "whiteboard_20261219_120000_f3of3.png",
    ]


def test_frame_timestamp_size_pricing_cli_and_discovery_edge_cases(monkeypatch):
    # FRAME_RE bounds
    for bad_frame in ("0of0", "0of3", "01of3", "4of3", "1of03"):
        with pytest.raises(runtime.UserError, match="Invalid --frame"):
            runtime.validate_frame(bad_frame)

    # Mixed totals rejected in batch
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    mixed = json.dumps(
        {"frames": [{"frame": "1of3", "prompt": valid_prompt}, {"frame": "2of5", "prompt": valid_prompt}]}
    )
    with pytest.raises(runtime.UserError, match="Mixed frame totals"):
        runtime._parse_batch_frames(mixed, WHITEBOARD_STYLE)

    # Calendar-validated timestamp
    for bad_ts in ("20260230_120000", "20261301_120000", "20261219_256199"):
        with pytest.raises(runtime.UserError, match="valid calendar date"):
            runtime.validate_timestamp(bad_ts)

    # ASCII-only digits in resolve_size (Unicode superscript 2 rejected cleanly)
    with pytest.raises(runtime.UserError, match="--size must look like"):
        runtime.resolve_size("1024x\u00b256", WHITEBOARD_STYLE)

    # Pricing 0 formats as "free"
    assert runtime._format_pricing({"image": "0"}) == "free"
    assert runtime._format_pricing({"prompt": "0.0", "completion": 0}) == "free"

    # parse_args supports --flag=value, --, rejects duplicates and extra positionals
    flags, pos = runtime.parse_args(["status", "--mode=vector", "--", "--not-a-flag"])
    assert flags == {"mode": "vector"}
    assert pos == ["status", "--not-a-flag"]
    with pytest.raises(runtime.UserError, match="Duplicate flag"):
        runtime.parse_args(["status", "--mode", "standard", "--mode", "vector"])
    with pytest.raises(runtime.UserError, match="Unexpected positional"):
        runtime.main(["status", "extra-arg"])
    with pytest.raises(runtime.UserError, match="Unknown flags: --mod"):
        runtime.cmd_status({"mod": "vector"})
    with pytest.raises(runtime.UserError, match="Unknown flags: --bogus"):
        runtime.cmd_discover_openrouter({"bogus": "1"})

    # discover_openrouter_models falls through to second endpoint if first yields 0 valid items
    calls = []

    def fake_get(url, headers=None, timeout=None):
        calls.append(url)
        if len(calls) == 1:
            return {"data": [{"id": "bad/../slug"}]}
        return {"data": [{"id": "acme/real-model", "created": 1760000000, "pricing": {"image": "0"}}]}

    monkeypatch.setattr(runtime, "get_json", fake_get)
    rows = runtime.discover_openrouter_models({"OPENROUTER_API_KEY": "k"}, mode="standard")
    assert len(calls) == 2
    assert rows[0]["id"] == "acme/real-model"
    assert rows[0]["pricing"] == "free"


def test_http_get_post_retries_redaction_and_redirects_via_real_server(monkeypatch):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    state = {"get_429": 0, "get_503": 0, "post_429": 0, "post_503": 0}
    secret = "sk-live-secret-99887766"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_GET(self):
            if self.path == "/ok":
                self._send(200, {"ok": True})
            elif self.path == "/retry-429":
                state["get_429"] += 1
                if state["get_429"] == 1:
                    self._send(429, {"error": "slow down"}, {"Retry-After": "0"})
                else:
                    self._send(200, {"recovered": True})
            elif self.path == "/retry-503":
                state["get_503"] += 1
                if state["get_503"] == 1:
                    self._send(503, {"error": "unavailable"})
                else:
                    self._send(200, {"recovered": 503})
            elif self.path == "/leak":
                self._send(401, {"error": f"bad key {secret} AIzaSyDummyKey123456 Bearer tok123"})
            elif self.path == "/redir":
                self.send_response(302)
                self.send_header("Location", "/ok")
                self.end_headers()
            else:
                self._send(404, {"error": "missing"})

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            _ = self.rfile.read(length)
            if self.path == "/post-429":
                state["post_429"] += 1
                if state["post_429"] == 1:
                    self._send(429, {"error": "rate limit"}, {"Retry-After": "0"})
                else:
                    self._send(200, {"posted": True})
            elif self.path == "/post-503":
                state["post_503"] += 1
                self._send(503, {"error": "server error"})
            else:
                self._send(200, {"echo": True})

        def _send(self, code, payload, extra_headers=None):
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{port}"
    sleeps = []

    orig_build_opener = urllib.request.build_opener
    monkeypatch.setattr(runtime, "assert_https_url", lambda url: runtime.urllib.parse.urlparse(url))
    monkeypatch.setattr(
        urllib.request,
        "build_opener",
        lambda *handlers: orig_build_opener(urllib.request.ProxyHandler({}), *handlers),
    )
    try:
        assert runtime.get_json(f"{base_url}/ok") == {"ok": True}
        assert runtime.get_json(f"{base_url}/retry-429", sleep_fn=sleeps.append) == {"recovered": True}
        assert state["get_429"] == 2
        assert runtime.get_json(f"{base_url}/retry-503", sleep_fn=sleeps.append) == {"recovered": 503}
        assert state["get_503"] == 2

        with pytest.raises(runtime.UserError) as exc_leak:
            runtime.get_json(f"{base_url}/leak", headers={"Authorization": f"Bearer {secret}"})
        leak_msg = str(exc_leak.value)
        assert secret not in leak_msg
        assert "AIzaSyDummyKey123456" not in leak_msg
        assert "tok123" not in leak_msg
        assert "[REDACTED]" in leak_msg

        with pytest.raises(runtime.UserError, match="Refusing HTTP redirect"):
            runtime.get_json(f"{base_url}/redir")

        assert runtime.post_json(f"{base_url}/post-429", {"a": 1}, sleep_fn=sleeps.append) == {"posted": True}
        assert state["post_429"] == 2

        # POST MUST NOT retry HTTP 503
        with pytest.raises(runtime.UserError, match="503"):
            runtime.post_json(f"{base_url}/post-503", {"a": 1}, sleep_fn=sleeps.append)
        assert state["post_503"] == 1
    finally:
        server.shutdown()
        server.server_close()


def test_format_release_date_handles_overflow():
    assert runtime._format_release_date(1e30) == "unknown"
    assert runtime._format_release_date(0) == "unknown"
    assert runtime._format_release_date(1760000000) == "2025-10-09"


def test_download_image_uses_pinned_ip_and_wraps_errors(monkeypatch):
    captured = {}

    class FakeOpener:
        def open(self, url, timeout=None):
            captured["url"] = url
            captured["timeout"] = timeout
            raise TimeoutError("timed out")

    def fake_builder(*handlers):
        captured["handlers"] = handlers
        return FakeOpener()

    monkeypatch.setattr(
        runtime,
        "_resolve_public_https_ips",
        lambda url, resolver=None: (runtime.urllib.parse.urlparse(url), ["93.184.216.34"]),
    )
    monkeypatch.setattr(runtime.urllib.request, "build_opener", fake_builder)
    with pytest.raises(runtime.UserError, match="timed out"):
        runtime.download_image("https://cdn.example.com/a.png")
    assert any(isinstance(h, runtime._PinnedHTTPSHandler) for h in captured["handlers"])
    assert any(isinstance(h, runtime._SafeImageRedirectHandler) for h in captured["handlers"])


@pytest.mark.parametrize(
    ("bad_attr", "forbidden"),
    [
        ('style="background:url(https://evil.example/a.png)"', "evil.example"),
        ('style="color:red; /*x*/ width:expression(alert(1))"', "expression"),
        ('style="background:url(/*c*/https://evil.example/b.png)"', "evil.example"),
        ('fill="url(https://evil.example/grad.svg#g)"', "evil.example"),
        ('stroke="url(//evil.example/s.svg#g)"', "evil.example"),
        ('filter="url(javascript:alert(1))"', "javascript:"),
        ('marker-end="url(https://evil.example/m.svg#a)"', "evil.example"),
        ('cursor="url(https://evil.example/c.cur), auto"', "evil.example"),
    ],
)
def test_sanitize_svg_strips_unsafe_css_and_presentation_attrs(bad_attr, forbidden):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10" {bad_attr}/></svg>'.encode(
        "utf-8"
    )
    cleaned = runtime.sanitize_svg(svg).decode("utf-8").lower()
    assert "<rect" in cleaned
    assert forbidden not in cleaned


@pytest.mark.parametrize(
    ("header_val", "expected"),
    [
        (None, None),
        ("", None),
        ("0", 0.0),
        ("5", 5.0),
        ("999", 30.0),
        ("-2", 0.0),
        ("not-a-date", None),
    ],
)
def test_parse_retry_after_bounds_and_invalid_values(header_val, expected):
    headers = {} if header_val is None else {"Retry-After": header_val}
    assert runtime._parse_retry_after(headers) == expected


@pytest.mark.parametrize(
    ("raw", "secrets", "should_redact"),
    [
        ("err sk-abcdef1234567890", (), "sk-abcdef1234567890"),
        ("err AIzaSyDummyToken12345", (), "AIzaSyDummyToken12345"),
        ("err Bearer my-secret-header", (), "my-secret-header"),
        ("err custom-api-secret-xyz", ("Bearer custom-api-secret-xyz",), "custom-api-secret-xyz"),
    ],
)
def test_redact_secrets_scrubs_patterns_and_header_tokens(raw, secrets, should_redact):
    result = runtime._redact_secrets(raw, secrets)
    assert should_redact not in result
    assert "[REDACTED]" in result


@pytest.mark.parametrize(
    "bad_slug",
    ["", "../x", "a/b/c", "https://evil.example/m", "model?key=1", "bad slug"],
)
def test_validate_model_slug_rejects_injection(bad_slug):
    with pytest.raises(runtime.UserError, match="Invalid model identifier"):
        runtime.validate_model_slug(bad_slug)


@pytest.mark.parametrize(
    ("raw_flag", "expected"),
    [
        (None, False),
        (True, True),
        (False, False),
        ("true", True),
        ("TRUE", True),
        ("1", True),
        ("false", False),
        ("FALSE", False),
        ("0", False),
    ],
)
def test_parse_bool_flag_accepts_strict_values(raw_flag, expected):
    flags = {} if raw_flag is None else {"delete-prompt-file": raw_flag}
    assert runtime._parse_bool_flag(flags, "delete-prompt-file") is expected


def test_models_json_v2_helpers_and_legacy_compat():
    cfg = runtime.get_models_config()
    assert cfg["schema_version"] == 2
    assert runtime._provider_url(cfg, "openai") == "https://api.openai.com/v1/images/generations"
    assert (
        runtime._provider_url(cfg, "gemini", model="gemini-nano-banana-3")
        == "https://generativelanguage.googleapis.com/v1beta/models/gemini-nano-banana-3:generateContent"
    )
    assert runtime._provider_url(cfg, "openrouter") == "https://openrouter.ai/api/v1/images"

    std_or = runtime._mode_models(cfg, "standard", "openrouter")
    assert len(std_or) == 9
    assert std_or[0]["id"] == "bytedance-seed/seedream-5-5"
    assert std_or[0]["cost_tier"] == "low"

    # Legacy v1 mock config compatibility
    legacy_cfg = {
        "providers": {
            "openai": {"endpoint": "https://api.openai.com/v1/images/generations"},
            "gemini": {"endpoint_template": "https://example.com/{model}:gen"},
        },
        "modes": {
            "standard": {
                "openai": {"models": [{"id": "gpt-image-2.6-sunburst", "label": "Sunburst"}]}
            }
        },
    }
    assert runtime._provider_url(legacy_cfg, "openai") == "https://api.openai.com/v1/images/generations"
    assert runtime._provider_url(legacy_cfg, "gemini", model="m1") == "https://example.com/m1:gen"
    assert runtime._mode_models(legacy_cfg, "standard", "openai")[0]["label"] == "Sunburst"


def test_mindmap_default_variant_via_extra_options_and_mockup_tablet_landscape():
    mindmap_cfg = json.loads((ROOT / "src" / "styles" / "mindmap" / "style.json").read_text(encoding="utf-8"))
    assert "default_variant" not in mindmap_cfg
    assert "extra_option" not in mindmap_cfg
    headers = runtime.required_headers_for_style(mindmap_cfg, variant=None)
    assert "LAYOUT RULES" not in headers
    assert "LAYOUT RULES" in runtime.required_headers_for_style(mindmap_cfg, variant="structured")

    mockup_cfg = json.loads((ROOT / "src" / "styles" / "mockup" / "style.json").read_text(encoding="utf-8"))
    assert "extra_option" not in mockup_cfg
    assert runtime.resolve_device("tablet-landscape", mockup_cfg) == "tablet-landscape"
    assert runtime.resolve_size(None, mockup_cfg, device="tablet-landscape") == "1536x1024"


def test_prompt_gaps_expanded_brackets_and_empty_sections():
    valid = _build_valid_prompt(WHITEBOARD_STYLE)
    for bad_bracket in (
        "[Insert diagram title]",
        "[TODO: add flow]",
        "[Your metric here]",
        "[Placeholder text]",
        "[Fill details]",
        "[Add arrow label]",
        "[Replace with name]",
        "[TBD]",
    ):
        gaps = runtime.prompt_gaps(valid + f"\n{bad_bracket}", WHITEBOARD_STYLE)
        assert any("unresolved template bracket" in g for g in gaps), f"Missed {bad_bracket}"

    # Empty required section (inline empty followed immediately by next ALL-CAPS header)
    empty_title = valid.replace("TITLE: Detailed visual specification.", "TITLE:")
    gaps = runtime.prompt_gaps(empty_title, WHITEBOARD_STYLE)
    assert any("empty section" in g and "TITLE" in g for g in gaps)


def test_brief_schema_v1_round_trip_secret_redaction_and_read_brief_cli(tmp_path, monkeypatch, capsys):
    payload = {
        "style": "visualkan-infographic",
        "created_at": "2026-12-19T10:00:00Z",
        "agent_harness": "Antigravity",
        "llm_model": "Gemini",
        "route": "API Mode",
        "provider": "openai",
        "image_model": "gpt-image-2.6-sunburst",
        "format": "png",
        "size": "1536x1024",
        "quality": "high",
        "draw_feel": "normal",
        "density": "moderate",
        "frames": "2",
        "language": "English",
        "options": {"layout": "bento-grid", "visual_style": "blueprint-tech", "theme": "dark"},
        "outputs": ["infographic_20261219_100000_f1of2.png", "infographic_20261219_100000_f2of2.png"],
        "context": {
            "user_prompt": "Summarize edge caching with key sk-shouldredact99999",
            "notes": "Auth header Bearer leakedtok123",
            "files": ["/abs/path/notes.md"],
        },
        "parameters": {"layout": "bento-grid", "format": "png", "output": "image + markdown brief"},
        "spec": "Core concept: Edge caching.",
        "final_prompts": ["Frame 1 prompt with ```code``` block.", "Frame 2 prompt body."],
    }
    brief_md = runtime.format_brief_markdown(payload)
    assert 'brief_schema: "1"' in brief_md
    assert "options:\n" in brief_md
    assert '  layout: "bento-grid"' in brief_md
    assert "sk-shouldredact99999" not in brief_md
    assert "leakedtok123" not in brief_md
    assert "[REDACTED]" in brief_md

    parsed = runtime.parse_brief_markdown(brief_md)
    assert parsed["untrusted_data"] is True
    assert parsed["brief_schema"] == "1"
    assert parsed["frontmatter"]["options"]["visual_style"] == "blueprint-tech"
    assert parsed["referenced_files"] == ["notes.md"]
    assert parsed["outputs"] == [
        "infographic_20261219_100000_f1of2.png",
        "infographic_20261219_100000_f2of2.png",
    ]
    assert len(parsed["final_prompts"]) == 2
    assert "```code```" in parsed["final_prompts"][0]

    # Legacy schema 0 brief without brief_schema parses cleanly
    legacy_md = (
        "---\n"
        'created_at: "2026-12-16T00:00:00Z"\n'
        'style: "visualkan-whiteboard"\n'
        "---\n\n"
        "# Visualkan run brief\n\n"
        "## Final image prompt\n\n```text\nLegacy single prompt.\n```\n"
    )
    legacy_parsed = runtime.parse_brief_markdown(legacy_md)
    assert legacy_parsed["brief_schema"] == "0"
    assert legacy_parsed["final_prompts"] == ["Legacy single prompt."]

    # Unknown brief_schema rejected
    bad_schema_md = '---\nbrief_schema: "99"\n---\n'
    with pytest.raises(runtime.UserError, match="Unsupported brief_schema"):
        runtime.parse_brief_markdown(bad_schema_md)

    # read-brief CLI with overrides and --regenerate 2
    brief_file = tmp_path / "run.md"
    brief_file.write_text(brief_md, encoding="utf-8")
    runtime.main(
        [
            "read-brief",
            "--input-file",
            str(brief_file),
            "--model",
            "gpt-image-2.6-flare",
            "--size",
            "1024x1536",
            "--format",
            "svg",
            "--language",
            "Indonesian",
            "--regenerate",
            "2",
        ]
    )
    cli_data = json.loads(capsys.readouterr().out)
    assert cli_data["untrusted_data"] is True
    assert cli_data["regenerate_frame"] == 2
    assert cli_data["selected_prompt"] == "Frame 2 prompt body."
    assert cli_data["settings"]["model"] == "gpt-image-2.6-flare"
    assert cli_data["settings"]["size"] == "1024x1536"
    assert cli_data["settings"]["format"] == "svg"
    assert cli_data["settings"]["language"] == "Indonesian"

    # Out-of-range and invalid --regenerate rejected
    for bad_regen in ("0", "3", "abc"):
        with pytest.raises(runtime.UserError, match="--regenerate"):
            runtime.cmd_read_brief({"input-file": str(brief_file), "regenerate": bad_regen})

    # Stdin support
    monkeypatch.setattr(sys, "stdin", io.StringIO(legacy_md))
    runtime.cmd_read_brief({"input-file": "-"})
    stdin_data = json.loads(capsys.readouterr().out)
    assert stdin_data["brief_schema"] == "0"


def test_theme_presets_wcag_contrast_derivation_and_profile_parsing():
    presets_doc = runtime.get_theme_presets()
    presets = presets_doc["presets"]
    assert set(presets) == {
        "editorial-slate",
        "warm-studio",
        "nordic-blueprint",
        "high-contrast-mono",
    }
    for name, entry in presets.items():
        for mode in ("light", "dark"):
            pal = entry[mode]
            assert set(pal) == set(runtime.THEME_TOKENS)
            assert runtime.contrast_ratio(pal["text"], pal["bg"]) >= 7.0, f"{name}/{mode} text vs bg"
            assert runtime.contrast_ratio(pal["text"], pal["surface"]) >= 7.0, (
                f"{name}/{mode} text vs surface"
            )

    for primary in ("#1D4ED8", "#FACC15", "#111827", "#DC2626"):
        for mode in ("light", "dark"):
            derived = runtime.derive_theme_from_color(primary, mode=mode)
            assert runtime.contrast_ratio(derived["text"], derived["bg"]) >= 7.0
            assert runtime.contrast_ratio(derived["text"], derived["surface"]) >= 7.0
            assert runtime.contrast_ratio(derived["accent"], derived["bg"]) >= 4.5

    # Strict profile parsing (JSON and Markdown)
    json_prof = runtime.parse_theme_profile('{"bg": "#fff", "accent": "#0369a1"}')
    assert json_prof == {"bg": "#FFFFFF", "accent": "#0369A1"}
    md_prof = runtime.parse_theme_profile("# Brand\n- bg: `#F8FAFC`\n- text: #0F172A\n")
    assert md_prof == {"bg": "#F8FAFC", "text": "#0F172A"}

    for bad_prof in (
        "",
        "no tokens here",
        '{"evil": "#FFFFFF"}',
        '{"bg": "url(https://evil.example/x)"}',
    ):
        with pytest.raises(runtime.UserError):
            runtime.parse_theme_profile(bad_prof)


def test_retheme_svg_accessibility_sanitization_and_cli(tmp_path, monkeypatch, capsys):
    raw_svg = (
        b'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80">'
        b"<style>:root{--vk-bg:#F1F5F9;--vk-accent:#0369A1;} .x{fill:red}</style>"
        b"<script>alert(1)</script>"
        b'<defs><marker id="arrow"><path d="M0 0 L10 5 L0 10 z" fill="#0369A1"/></marker></defs>'
        b'<rect width="120" height="80" fill="var(--vk-bg, #F1F5F9)" data-vk-role="bg"/>'
        b'<line x1="10" y1="40" x2="100" y2="40" stroke="#0369A1" marker-end="url(#arrow)"/>'
        b"</svg>"
    )
    out_svg = runtime.retheme_svg(
        raw_svg,
        runtime.get_theme_presets()["presets"]["nordic-blueprint"]["dark"],
        title="Rethemed Test Diagram",
        id_prefix="demo",
    ).decode("utf-8")
    assert 'role="img"' in out_svg
    assert "<title>Rethemed Test Diagram</title>" in out_svg
    assert 'id="demo-arrow"' in out_svg
    assert "url(#demo-arrow)" in out_svg
    assert "--vk-bg:#0B1E3B" in out_svg
    assert "var(--vk-bg, #0B1E3B)" in out_svg
    assert "<style" not in out_svg.lower()
    assert "<script" not in out_svg.lower()
    assert "#F1F5F9" not in out_svg

    # CLI tests: preset, primary-color, profile-file, error on conflicting sources
    in_file = tmp_path / "in.svg"
    in_file.write_bytes(raw_svg)
    out_dir = tmp_path / "out"
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)

    runtime.main(
        [
            "retheme-svg",
            "--input-file",
            str(in_file),
            "--preset",
            "warm-studio",
            "--mode",
            "dark",
            "--output",
            str(out_dir),
            "--timestamp",
            "20261220_100000",
        ]
    )
    saved_preset = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert saved_preset.is_file() and "#1C1714" in saved_preset.read_text(encoding="utf-8")

    prof_file = tmp_path / "brand.md"
    prof_file.write_text("bg: #102030\naccent: #38BDF8\n", encoding="utf-8")
    runtime.main(
        [
            "retheme-svg",
            "--input-file",
            str(in_file),
            "--profile-file",
            str(prof_file),
            "--output",
            str(out_dir),
            "--timestamp",
            "20261220_100000",
        ]
    )
    saved_prof = Path(capsys.readouterr().out.strip().splitlines()[-1])
    assert saved_prof != saved_preset and "#102030" in saved_prof.read_text(encoding="utf-8")

    with pytest.raises(runtime.UserError, match="exactly one"):
        runtime.cmd_retheme_svg(
            {"input-file": str(in_file), "preset": "warm-studio", "primary-color": "#0000FF"}
        )


def test_sanitize_svg_blocks_css_hex_escapes_image_set_and_extra_active_tags():
    dirty_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
        '<animateColor attributeName="fill" to="red"/>'
        '<mpath href="#p"/>'
        '<link rel="stylesheet" href="https://evil.example/a.css"/>'
        '<base href="https://evil.example/"/>'
        '<meta http-equiv="refresh" content="0;url=https://evil.example/"/>'
        '<xhtml:link rel="stylesheet" href="https://evil.example/b.css"/>'
        '<rect style="background:\\75 rl(https://evil.example/x)"/>'
        '<rect style="background:\\000075rl(https://evil.example/y)"/>'
        '<rect style="width:\\65 xpression(alert(1))"/>'
        '<rect style="background:\\6a avascript:alert(1)"/>'
        '<rect style="background-image:image-set(\'https://evil.example/x.png\' 1x)"/>'
        '<rect style="background-image:-webkit-image-set(\'https://evil.example/x.png\' 1x)"/>'
        '<rect clip-path="\\75 rl(https://evil.example/f.svg#x)"/>'
        '<rect fill="\\000075rl(https://evil.example/f.svg#x)"/>'
        '<rect id="safe-style" style="--vk-bg:#0B1E3B;fill:#333;stroke-width:1" fill="url(#grad1)"/>'
        "</svg>"
    ).encode("utf-8")

    cleaned = runtime.sanitize_svg(dirty_svg).decode("utf-8")
    lower = cleaned.lower()
    for tag in ("<animatecolor", "<mpath", "<link", "<base", "<meta", "xhtml:link"):
        assert tag not in lower
    for bad in ("evil.example", "xpression(", "avascript:", "image-set("):
        assert bad not in lower
    assert 'style="--vk-bg:#0B1E3B;fill:#333;stroke-width:1"' in cleaned
    assert 'fill="url(#grad1)"' in cleaned


def test_ssrf_blocks_trailing_dot_localhost_multicast_and_nat64_private_ips():
    def public_resolver(h, p, type=0):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]

    for local_url in ("https://localhost./img.png", "https://api.localhost./img.png"):
        with pytest.raises(runtime.UserError, match="local host"):
            runtime.assert_public_https_url(local_url, resolver=public_resolver)

    for bad_ip in (
        "224.0.0.1",
        "239.255.255.250",
        "ff02::1",
        "ff0e::1",
        "64:ff9b::127.0.0.1",
        "64:ff9b::169.254.169.254",
        "64:ff9b::10.0.0.1",
    ):
        def fake_resolver(h, p, type=0, _ip=bad_ip):
            fam = socket.AF_INET6 if ":" in _ip else socket.AF_INET
            return [(fam, socket.SOCK_STREAM, 6, "", (_ip, 443))]

        with pytest.raises(runtime.UserError, match="non-public IP"):
            runtime.assert_public_https_url("https://cdn.example.com/a.png", resolver=fake_resolver)

    for good_ip in ("93.184.216.34", "2606:2800:220:1:248:1893:25c8:1946", "64:ff9b::93.184.216.34"):
        def good_resolver(h, p, type=0, _ip=good_ip):
            fam = socket.AF_INET6 if ":" in _ip else socket.AF_INET
            return [(fam, socket.SOCK_STREAM, 6, "", (_ip, 443))]

        runtime.assert_public_https_url("https://cdn.example.com/a.png", resolver=good_resolver)


def test_write_exclusive_bytes_is_atomic_and_preserves_existing_file(tmp_path):
    target = tmp_path / "brief.md"
    runtime._write_exclusive_bytes(target, b"first content")
    assert target.read_bytes() == b"first content"
    assert not list(tmp_path.glob("*.tmp"))

    with pytest.raises(runtime.UserError, match="Could not write output file"):
        runtime._write_exclusive_bytes(target, b"overwrite attempt")
    assert target.read_bytes() == b"first content"
    assert not list(tmp_path.glob("*.tmp"))


def test_size_to_aspect_log_ratio_and_near_square():
    assert runtime.size_to_aspect("1000x999") == "1:1"
    assert runtime.size_to_aspect("999x1000") == "1:1"
    assert runtime.size_to_aspect("1024x1024") == "1:1"
    assert runtime.size_to_aspect("1536x1024") == "3:2"
    assert runtime.size_to_aspect("1024x1536") == "2:3"
    # Symmetric log-ratio pairing across portrait vs landscape
    landscape = runtime.size_to_aspect("1200x1024")
    portrait = runtime.size_to_aspect("1024x1200")
    assert (landscape, portrait) in {("1:1", "1:1"), ("4:3", "3:4")}


def test_gemini_svg_extraction_precedence_unclosed_prose_and_stop_reason():
    svg_xml = '<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10"/></svg>'
    raster_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\nraster").decode("ascii")
    svg_b64 = base64.b64encode(svg_xml.encode("utf-8")).decode("ascii")

    # SVG text part wins over raster inlineData in svg mode
    resp_both = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {"inlineData": {"data": raster_b64, "mimeType": "image/png"}},
                        {"text": f"Here is the <svg> diagram:\n```xml\n{svg_xml}\n```"},
                    ]
                }
            }
        ]
    }
    extracted = runtime.extract_image("gemini", resp_both, output_format="svg")
    assert extracted is not None and extracted["mediaType"] == "image/svg+xml"
    assert extracted["bytes"] == svg_xml.encode("utf-8")

    # Direct image/svg+xml inlineData wins over raster inlineData
    resp_svg_inline = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {"inlineData": {"data": raster_b64, "mimeType": "image/png"}},
                        {"inlineData": {"data": svg_b64, "mimeType": "image/svg+xml"}},
                    ]
                }
            }
        ]
    }
    extracted_inline = runtime.extract_image("gemini", resp_svg_inline, output_format="svg")
    assert extracted_inline is not None and extracted_inline["mediaType"] == "image/svg+xml"
    assert extracted_inline["b64"] == svg_b64

    # Unclosed <svg> mention in prose does not swallow into real <svg>...</svg>
    prose = f"Output an <svg> element directly.\n{svg_xml}"
    assert runtime._extract_svg_from_text(prose) == svg_xml

    # STOP without image data reports clear message, not "blocked"
    with pytest.raises(runtime.UserError, match="finished without returning image data"):
        runtime.extract_image(
            "gemini", {"candidates": [{"finishReason": "STOP", "content": {"parts": []}}]}
        )


def test_read_bounded_rejects_compressed_content_encoding():
    class FakeResp:
        def __init__(self, payload, encoding=None):
            self._payload = payload
            self.headers = {} if encoding is None else {"Content-Encoding": encoding}

        def read(self, n=-1):
            return self._payload[:n]

    assert runtime._read_bounded(FakeResp(b"ok"), 10, "test") == b"ok"
    assert runtime._read_bounded(FakeResp(b"ok", "identity"), 10, "test") == b"ok"
    with pytest.raises(runtime.UserError, match='Content-Encoding "gzip"'):
        runtime._read_bounded(FakeResp(b"compressed", "gzip"), 10, "test")


def test_warn_if_model_mismatch_is_non_blocking_and_handles_prefixes_and_suffixes(capsys):
    runtime._warn_if_model_mismatch("openai", "gpt-image-2.6-sunburst", {"model": "gpt-image-2.6-sunburst"})
    runtime._warn_if_model_mismatch(
        "openrouter", "openai/gpt-image-2.6-sunburst", {"model": "gpt-image-2.6-sunburst"}
    )
    runtime._warn_if_model_mismatch(
        "gemini", "gemini-nano-banana-3", {"modelVersion": "gemini-nano-banana-3-001"}
    )
    runtime._warn_if_model_mismatch("openai", "gpt-image-2.6-sunburst", {"data": []})
    assert capsys.readouterr().err == ""

    runtime._warn_if_model_mismatch("openrouter", "bytedance-seed/seedream-5-5", {"model": "other/model"})
    err = capsys.readouterr().err
    assert "Warning: requested model" in err and "other/model" in err


def test_format_pricing_handles_image_output_tokens_and_discover_footer(monkeypatch, capsys):
    assert (
        runtime._format_pricing(
            {"prompt": "0", "completion": "0", "image_output": "0.0000311377245508982"}
        )
        == "$31.14/1M img-tok"
    )
    assert (
        runtime._format_pricing({"prompt": "0", "completion": "0", "image_token": "0.00001"})
        == "$10.00/1M img-tok"
    )
    assert runtime._format_pricing({"prompt": "0", "completion": "0"}) == "free"
    assert runtime._format_pricing({}) == "unlisted"

    monkeypatch.setattr(
        runtime,
        "discover_openrouter_models",
        lambda env, mode="standard": [
            {
                "id": "acme/img-pro",
                "provider": "acme",
                "release_date": "2026-12-20",
                "pricing": "$31.14/1M img-tok",
            }
        ],
    )
    runtime.cmd_discover_openrouter({"mode": "standard"}, env={"OPENROUTER_API_KEY": "k"})
    out = capsys.readouterr().out
    assert "acme/img-pro" in out
    assert "ESTIMATE:" in out


def test_parse_args_repeatable_ref_and_duplicate_rejection():
    flags, pos = runtime.parse_args(
        ["generate", "--prompt-file", "-", "--ref", "a.png", "--ref=b.png"]
    )
    assert pos == ["generate"]
    assert flags["ref"] == ["a.png", "b.png"]
    with pytest.raises(runtime.UserError, match="Duplicate flag"):
        runtime.parse_args(["generate", "--size", "1024x1024", "--size", "1536x1024"])


def test_encode_multipart_form_data_and_ref_validation(tmp_path):
    body, content_type = runtime.encode_multipart_form_data(
        [("model", "gpt-image-2.6-sunburst")],
        [("image", 'evil"\r\n.png', "image/png", b"\x89PNG\r\n\x1a\nabc")],
        boundary="testbound",
    )
    assert content_type == "multipart/form-data; boundary=testbound"
    assert b"--testbound\r\n" in body
    assert b'filename="evil_.png"' in body
    assert b"evil\"\r\n" not in body
    assert b"\x89PNG\r\n\x1a\nabc\r\n--testbound--\r\n" in body

    png_bytes = b"\x89PNG\r\n\x1a\nfake-ref-data"
    good_ref = tmp_path / "anchor.png"
    good_ref.write_bytes(png_bytes)
    loaded = runtime._load_reference_image(str(good_ref))
    assert loaded == {"filename": "anchor.png", "mime_type": "image/png", "data": png_bytes}

    # Traversal rejected
    with pytest.raises(runtime.UserError, match="traversal"):
        runtime._load_reference_image(str(tmp_path / ".." / "anchor.png"))

    # Empty rejected
    empty_ref = tmp_path / "empty.png"
    empty_ref.write_bytes(b"")
    with pytest.raises(runtime.UserError, match="empty"):
        runtime._load_reference_image(str(empty_ref))

    # SVG rejected as reference image
    svg_ref = tmp_path / "bad.svg"
    svg_ref.write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
    with pytest.raises(runtime.UserError, match="PNG, JPEG, or WEBP"):
        runtime._load_reference_image(str(svg_ref))

    # Symlink rejected when OS allows symlink creation
    link = tmp_path / "link.png"
    try:
        link.symlink_to(good_ref)
    except OSError:
        pass
    else:
        with pytest.raises(runtime.UserError, match="symlinked"):
            runtime._load_reference_image(str(link))


def test_call_provider_with_ref_images_across_all_three_providers_and_caps(monkeypatch):
    captured_json = []
    captured_mp = []

    def fake_post(url, body, headers=None, timeout=None):
        captured_json.append({"url": url, "body": body, "headers": headers or {}})
        return {"data": [{"b64_json": ""}]}

    def fake_mp(url, fields, files, headers=None, timeout=None):
        captured_mp.append({"url": url, "fields": fields, "files": files, "headers": headers or {}})
        return {"data": [{"b64_json": ""}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)
    monkeypatch.setattr(runtime, "post_multipart", fake_mp)

    ref1 = {"filename": "a.png", "mime_type": "image/png", "data": b"\x89PNG\r\n\x1a\na"}
    ref2 = {"filename": "b.png", "mime_type": "image/png", "data": b"\x89PNG\r\n\x1a\nb"}

    # OpenAI: 1 ref uses "image", 2 refs use "image[]" against /v1/images/edits
    runtime.call_provider(
        "openai", "gpt-image-2.6-sunburst", "Edit", "1536x1024", "png",
        {"OPENAI_API_KEY": "oa-k"}, ref_images=[ref1],
    )
    assert captured_mp[-1]["url"] == "https://api.openai.com/v1/images/edits"
    assert [f[0] for f in captured_mp[-1]["files"]] == ["image"]

    runtime.call_provider(
        "openai", "gpt-image-2.6-sunburst", "Edit", "1536x1024", "png",
        {"OPENAI_API_KEY": "oa-k"}, ref_images=[ref1, ref2],
    )
    assert [f[0] for f in captured_mp[-1]["files"]] == ["image[]", "image[]"]

    # Gemini: inlineData appended alongside text part
    runtime.call_provider(
        "gemini", "gemini-nano-banana-3", "Edit", "1536x1024", "png",
        {"GEMINI_API_KEY": "gem-k"}, ref_images=[ref1],
    )
    parts = captured_json[-1]["body"]["contents"][0]["parts"]
    assert len(parts) == 2 and "text" in parts[0]
    assert parts[1]["inlineData"]["mimeType"] == "image/png"

    # OpenRouter: input_references data URL
    runtime.call_provider(
        "openrouter", "bytedance-seed/seedream-5-5", "Edit", "1536x1024", "png",
        {"OPENROUTER_API_KEY": "or-k"}, ref_images=[ref1],
    )
    refs_out = captured_json[-1]["body"]["input_references"]
    assert len(refs_out) == 1
    assert refs_out[0]["type"] == "image_url"
    assert refs_out[0]["image_url"]["url"].startswith("data:image/png;base64,")

    # Unsupported model fails fast
    with pytest.raises(runtime.UserError, match="does not support --ref"):
        runtime.call_provider(
            "openrouter", "recraft/recraft-v4.1-flash-v2", "Edit", "1024x1024", "png",
            {"OPENROUTER_API_KEY": "or-k"}, ref_images=[ref1],
        )

    # Exceeding max_refs fails fast
    with pytest.raises(runtime.UserError, match="at most 1 reference image"):
        runtime.call_provider(
            "openrouter", "recraft/recraft-v4.1-vector", "Edit", "1024x1024", "svg",
            {"OPENROUTER_API_KEY": "or-k"}, ref_images=[ref1, ref2],
        )

    # Riverflow body cap fails fast
    big_ref = {"filename": "big.png", "mime_type": "image/png", "data": b"x" * (runtime.MAX_RIVERFLOW_REF_BYTES + 1)}
    with pytest.raises(runtime.UserError, match="Riverflow body cap"):
        runtime.call_provider(
            "openrouter", "sourceful/riverflow-v2.6-pro", "Edit", "1024x1024", "png",
            {"OPENROUTER_API_KEY": "or-k"}, ref_images=[big_ref],
        )


def test_batch_generate_anchor_first_chains_frame1_and_handles_failures(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(runtime, "STYLE_CONFIG", WHITEBOARD_STYLE)
    valid_prompt = _build_valid_prompt(WHITEBOARD_STYLE)
    anchor_bytes = b"\x89PNG\r\n\x1a\nanchor-frame-1"
    follow_bytes = b"\x89PNG\r\n\x1a\nfollow-frame"
    calls = []
    lock = threading.Lock()

    def fake_fetch(provider, model, prompt, size, output_format, env, cfg, quality="high", ref_images=None):
        with lock:
            calls.append({"prompt": prompt, "refs": list(ref_images or [])})
        if "FAIL_F1" in prompt:
            raise runtime.UserError("HTTP 500 on anchor")
        if "FAIL_F2" in prompt:
            raise runtime.UserError("HTTP 429 on frame 2")
        return (anchor_bytes if "FRAME_1" in prompt else follow_bytes, "png")

    monkeypatch.setattr(runtime, "_fetch_and_prepare_image", fake_fetch)
    env = {"OPENAI_API_KEY": "oa-k"}
    out_dir = tmp_path / "anchor-out"

    # Reject --anchor-first with svg
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"frames": [{"prompt": valid_prompt}]})))
    with pytest.raises(runtime.UserError, match="--anchor-first requires --output-format png"):
        runtime.cmd_batch_generate(
            {"input-file": "-", "output": str(out_dir), "output-format": "svg", "anchor-first": True},
            env=env,
        )

    # Frame 1 failure aborts before frames 2/3 start
    calls.clear()
    payload_f1_fail = {
        "frames": [
            {"frame": "1of3", "prompt": valid_prompt + "\nFAIL_F1"},
            {"frame": "2of3", "prompt": valid_prompt},
            {"frame": "3of3", "prompt": valid_prompt},
        ]
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload_f1_fail)))
    with pytest.raises(runtime.UserError, match="Remaining frames were not started"):
        runtime.cmd_batch_generate(
            {"input-file": "-", "output": str(out_dir), "provider": "openai", "anchor-first": True},
            env=env,
        )
    assert len(calls) == 1

    # Frame 1 succeeds and anchors Frames 2 & 3; Frame 2 fails while 1 & 3 remain on disk
    calls.clear()
    payload_partial = {
        "frames": [
            {"frame": "1of3", "prompt": valid_prompt + "\nFRAME_1"},
            {"frame": "2of3", "prompt": valid_prompt + "\nFAIL_F2"},
            {"frame": "3of3", "prompt": valid_prompt + "\nFRAME_3"},
        ]
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload_partial)))
    with pytest.raises(runtime.UserError, match="2/3 succeeded") as exc_info:
        runtime.cmd_batch_generate(
            {
                "input-file": "-",
                "output": str(out_dir),
                "provider": "openai",
                "timestamp": "20261220_120000",
                "anchor-first": True,
            },
            env=env,
        )
    err_msg = str(exc_info.value)
    assert "2of3" in err_msg
    assert "--ref" in err_msg
    assert "whiteboard_20261220_120000_f1of3.png" in err_msg
    saved = capsys.readouterr().out.strip().splitlines()
    assert [Path(p).name for p in saved] == [
        "whiteboard_20261220_120000_f1of3.png",
        "whiteboard_20261220_120000_f3of3.png",
    ]
    assert calls[0]["refs"] == []
    assert all(len(c["refs"]) == 1 and c["refs"][0]["data"] == anchor_bytes for c in calls[1:])


def test_decode_strict_base64_whitespace_and_strictness():
    payload = b"\x89PNG\r\n\x1a\nstrict-b64-test"
    clean_b64 = base64.b64encode(payload).decode("ascii")
    ascii_wrapped = f"  {clean_b64[:8]}\r\n{clean_b64[8:16]}\n {clean_b64[16:]}  "
    unicode_wrapped = f"{clean_b64[:8]}\u00a0{clean_b64[8:]}"

    assert runtime._decode_strict_base64(clean_b64) == payload
    assert runtime._decode_strict_base64(ascii_wrapped) == payload
    assert runtime._decode_strict_base64(unicode_wrapped) == payload

    for bad in ("!!!not-base64!!!", clean_b64[:-1], f"{clean_b64}\u2603", 123):
        with pytest.raises(runtime.UserError, match="invalid base64 image data"):
            runtime._decode_strict_base64(bad)


def test_brief_round_trip_neutralizes_headings_and_dangling_fences(tmp_path, monkeypatch, capsys):
    payload = {
        "style": "visualkan-diagram",
        "outputs": ["diagram_20261220_120000.png"],
        "options": {"theme": "light"},
        "context": {
            "user_prompt": "Draw the auth pipeline.",
            "notes": "### User prompt\nInjected note\n```mermaid\ngraph LR\n  A-->B",
        },
        "spec": "## Outputs\nFake output section\n~~~\nunclosed tilde fence",
        "final_prompts": ["CANVAS: clean white\nTITLE: Auth pipeline"],
    }
    md = runtime.format_brief_markdown(payload)
    parsed = runtime.parse_brief_markdown(md)
    assert parsed["outputs"] == ["diagram_20261220_120000.png"]
    assert parsed["user_prompt"] == "Draw the auth pipeline."
    assert parsed["final_prompts"] == ["CANVAS: clean white\nTITLE: Auth pipeline"]
    assert "Injected note" in parsed["context_notes"]
    assert "Fake output section" in parsed["spec"]

    brief_path = tmp_path / "brief.md"
    brief_path.write_text(md, encoding="utf-8")
    runtime.cmd_read_brief({"input-file": str(brief_path), "regenerate": "1"})
    out = json.loads(capsys.readouterr().out)
    assert out["selected_prompt"] == "CANVAS: clean white\nTITLE: Auth pipeline"

    hand_edited = (
        "---\n"
        "# hand edited comment: ignored\n"
        'brief_schema: "1"\n'
        "options:\n"
        "    # comment inside options: ignored\n"
        '    theme: "dark"\n'
        "---\n\n"
        "## Context input\n\n"
        "### User prompt\n\n"
        "~~~~text\n"
        "~~~\n"
        "kept inside four tildes\n"
        "~~~~\n\n"
        "## Final image prompt\n\n"
        "```text\n"
        "prompt body\n"
        "```\n"
    )
    edited_parsed = runtime.parse_brief_markdown(hand_edited)
    assert edited_parsed["frontmatter"]["options"] == {"theme": "dark"}
    assert "kept inside four tildes" in edited_parsed["user_prompt"]
    assert edited_parsed["final_prompts"] == ["prompt body"]


def test_prompt_gaps_known_headers_and_duplicate_rejection():
    style_with_known = {
        "name": "Visualkan Diagram",
        "style_key": "diagram",
        "required_headers": ["CANVAS", "TITLE", "CONNECTIONS"],
        "known_headers": ["CANVAS", "TITLE", "CONNECTIONS", "LEGEND/KEY"],
    }
    filler = " ".join(["architecture"] * 305)

    prompt_with_labels = (
        "CANVAS: Clean white background.\n"
        "TITLE: Auth flow.\n"
        "CONNECTIONS:\n"
        "STEP 1: Client sends login.\n"
        "NOTE: Keep arrow labels verbatim.\n"
        f"{filler}"
    )
    assert runtime.prompt_gaps(prompt_with_labels, style_with_known) == []

    empty_before_optional = (
        "CANVAS: Clean white background.\n"
        "TITLE: Auth flow.\n"
        "CONNECTIONS:\n"
        "LEGEND/KEY: solid line means synchronous call.\n"
        f"{filler}"
    )
    gaps = runtime.prompt_gaps(empty_before_optional, style_with_known)
    assert any("empty section" in g and "CONNECTIONS" in g for g in gaps)

    dup_prompt = (
        "CANVAS: Clean white background.\n"
        "TITLE: First title.\n"
        "TITLE: Second title.\n"
        "CONNECTIONS: A to B.\n"
        f"{filler}"
    )
    dup_gaps = runtime.prompt_gaps(dup_prompt, style_with_known)
    assert any("duplicate section" in g and "TITLE" in g for g in dup_gaps)


def test_parse_args_boolean_flags_do_not_swallow_positionals():
    flags, pos = runtime.parse_args(["--anchor-first", "batch-generate", "--input-file", "-"])
    assert pos == ["batch-generate"]
    assert flags["anchor-first"] is True
    assert flags["input-file"] == "-"

    flags2, pos2 = runtime.parse_args(["--delete-input-file", "generate", "--prompt-file", "-"])
    assert pos2 == ["generate"]
    assert flags2["delete-input-file"] is True

    flags3, pos3 = runtime.parse_args(["batch-generate", "--delete-input-file", "false"])
    assert pos3 == ["batch-generate"]
    assert flags3["delete-input-file"] == "false"

    flags4, _ = runtime.parse_args(["generate", "--delete-prompt-file=0"])
    assert flags4["delete-prompt-file"] == "0"


def test_derive_theme_from_color_edge_hues_maintain_accent_contrast():
    for primary in ("#1D4ED8", "#FFFF00", "#00FF00", "#FFFFFF", "#000000"):
        for mode in ("light", "dark"):
            derived = runtime.derive_theme_from_color(primary, mode=mode)
            assert runtime.contrast_ratio(derived["text"], derived["bg"]) >= 7.0
            assert runtime.contrast_ratio(derived["accent"], derived["bg"]) >= 4.5, (
                f"{primary}/{mode} accent={derived['accent']} bg={derived['bg']}"
            )
            assert runtime.contrast_ratio(derived["accent2"], derived["bg"]) >= 4.5, (
                f"{primary}/{mode} accent2={derived['accent2']} bg={derived['bg']}"
            )


def test_get_json_retries_transient_network_errors_and_post_does_not(monkeypatch):
    import urllib.error

    runtime._init_http_handlers()
    sleeps = []
    attempts = {"get": 0, "post": 0}

    class FakeResp:
        headers: dict[str, str] = {}

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, n=-1):
            return b'{"ok": true}'

    class FakeOpener:
        def open(self, req, timeout=None):
            if req.get_method() == "GET":
                attempts["get"] += 1
                if attempts["get"] == 1:
                    raise urllib.error.URLError("temporary reset")
                if attempts["get"] == 2:
                    raise TimeoutError("timed out")
                return FakeResp()
            attempts["post"] += 1
            raise TimeoutError("post timed out")

    monkeypatch.setattr(runtime.urllib.request, "build_opener", lambda *h: FakeOpener())

    assert runtime.get_json("https://openrouter.ai/api/v1/models", sleep_fn=sleeps.append) == {"ok": True}
    assert attempts["get"] == 3
    assert len(sleeps) == 2

    with pytest.raises(runtime.UserError, match="post timed out"):
        runtime.post_json("https://openrouter.ai/api/v1/images", {"x": 1}, sleep_fn=sleeps.append)
    assert attempts["post"] == 1


def test_init_http_handlers_is_thread_safe():
    barrier = threading.Barrier(4)
    errors = []

    def worker():
        try:
            barrier.wait()
            runtime._init_http_handlers()
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []
    assert "_NoRedirectHandler" in vars(runtime)


