"""Behavioral and security boundary tests for src/shared/runtime.py."""

import base64
import io
import json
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


def test_provider_precedence_uses_explicit_then_mode_env_then_key_order():
    env = {
        "OPENAI_API_KEY": "k1",
        "GEMINI_API_KEY": "k2",
        "OPENROUTER_API_KEY": "k3",
        "VISUALKAN_STANDARD_PROVIDER": "openrouter",
        "VISUALKAN_VECTOR_GIF_PROVIDER": "gemini",
    }
    assert runtime.resolve_provider("gemini", "standard", env) == "gemini"
    assert runtime.resolve_provider(None, "standard", env) == "openrouter"
    assert runtime.resolve_provider(None, "vector-gif", env) == "gemini"
    assert (
        runtime.resolve_provider(None, "standard", {"OPENAI_API_KEY": "k1", "GEMINI_API_KEY": "k2"})
        == "openai"
    )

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


def test_model_resolution_enforces_5a_5b_and_mode_env_vars():
    assert runtime.resolve_model("standard", "openai") == "gpt-image-2.6-sunburst"
    assert runtime.resolve_model("standard", "gemini") == "gemini-nano-banana-3"
    assert runtime.resolve_model("standard", "openrouter") == "bytedance-seed/seedream-5-5"
    assert runtime.resolve_model("vector-gif", "openrouter") == "recraft/recraft-v4.1-vector"

    env = {
        "VISUALKAN_STANDARD_MODEL": "black-forest-labs/flux-3-1-image",
        "VISUALKAN_VECTOR_GIF_MODEL": "google/gemini-nano-banana-3",
    }
    assert runtime.resolve_model("standard", "openrouter", env=env) == "black-forest-labs/flux-3-1-image"
    assert runtime.resolve_model("vector-gif", "openrouter", env=env) == "google/gemini-nano-banana-3"

    # Mismatch between active provider and env model gives a clear hint
    with pytest.raises(runtime.UserError, match="VISUALKAN_STANDARD_PROVIDER"):
        runtime.resolve_model("standard", "openai", env=env)

    # vector-gif rejects non-curated OpenRouter models
    with pytest.raises(runtime.UserError, match="Dynamic discovery is disabled"):
        runtime.resolve_model("vector-gif", "openrouter", requested="microsoft/mai-image-2.7")


def test_validate_model_suggests_openrouter_prefix_and_typo_fixes():
    with pytest.raises(runtime.UserError) as exc_unprefixed:
        runtime.validate_model_for_mode("standard", "openrouter", "gemini-nano-banana-3")
    assert "google/gemini-nano-banana-3" in str(exc_unprefixed.value)

    with pytest.raises(runtime.UserError) as exc_gif_unprefixed:
        runtime.validate_model_for_mode("gif", "openrouter", "gemini-nano-banana-3")
    assert "Dynamic discovery is disabled" in str(exc_gif_unprefixed.value)
    assert "google/gemini-nano-banana-3" in str(exc_gif_unprefixed.value)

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
    orig_is_symlink = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: True if self == bad_dir else orig_is_symlink(self))
    with pytest.raises(runtime.UserError, match="symlinked"):
        runtime.validate_output_dir(str(bad_dir))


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
        fake_resolver = lambda h, p, type=0, ip=private_ip: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443))
        ]
        with pytest.raises(runtime.UserError, match="non-public IP"):
            runtime.assert_public_https_url("https://cdn.example.com/a.png", resolver=fake_resolver)

    public_resolver = lambda h, p, type=0: [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
    ]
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
    with pytest.raises(runtime.UserError, match='returned "png"'):
        runtime.verify_requested_format("animated-gif", "png")
    runtime.verify_requested_format("gif", "gif")


def test_openrouter_discovery_sanitizes_catalog_and_refuses_vector_gif(monkeypatch):
    with pytest.raises(runtime.UserError, match="disabled for SVG and GIF"):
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
    assert runtime.format_to_mode("gif") == "gif"
    assert runtime.format_to_mode("animated-gif") == "gif"

    assert runtime.normalize_mode("standard") == "standard"
    assert runtime.normalize_mode("vector") == "vector"
    assert runtime.normalize_mode("gif") == "gif"
    assert runtime.normalize_mode("vector-gif") == "vector"

    with pytest.raises(runtime.UserError):
        runtime.format_to_mode("bmp")
    with pytest.raises(runtime.UserError):
        runtime.normalize_mode("unknown-mode")


def test_gif_mode_openrouter_defaults_rejection_and_env_compat():
    assert runtime.resolve_model("gif", "openrouter") == "google/gemini-nano-banana-3"

    with pytest.raises(runtime.UserError):
        runtime.resolve_model("gif", "openrouter", requested="recraft/recraft-v4.1-vector")

    env = {
        "OPENROUTER_API_KEY": "k3",
        "GEMINI_API_KEY": "k2",
        "VISUALKAN_VECTOR_GIF_PROVIDER": "openrouter",
        "VISUALKAN_VECTOR_GIF_MODEL": "openai/gpt-image-2.6-sunburst",
    }
    assert runtime.resolve_provider(None, "vector", env) == "openrouter"
    assert runtime.resolve_provider(None, "gif", env) == "openrouter"
    assert runtime.resolve_model("vector", "openrouter", env=env) == "openai/gpt-image-2.6-sunburst"
    assert runtime.resolve_model("gif", "openrouter", env=env) == "openai/gpt-image-2.6-sunburst"

    with pytest.raises(runtime.UserError):
        runtime.discover_openrouter_models({}, mode="vector")
    with pytest.raises(runtime.UserError):
        runtime.discover_openrouter_models({}, mode="gif")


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


def test_count_gif_frames_and_animated_gif_verification():
    one_frame = _minimal_gif89a(1)
    two_frame = _minimal_gif89a(2)

    assert runtime.count_gif_frames(one_frame) == 1
    assert runtime.count_gif_frames(two_frame) == 2

    with pytest.raises(runtime.UserError):
        runtime.verify_requested_format("animated-gif", "gif", data=one_frame)

    runtime.verify_requested_format("animated-gif", "gif", data=two_frame)
    runtime.verify_requested_format("gif", "gif", data=one_frame)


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


def test_call_provider_and_extract_image_contracts(monkeypatch):
    captured = []

    def fake_post(url, body, headers=None, timeout=None):
        captured.append({"url": url, "body": body, "headers": headers or {}})
        return {"candidates": [{"content": {"parts": []}}]}

    monkeypatch.setattr(runtime, "post_json", fake_post)

    runtime.call_provider(
        "gemini",
        "gemini-nano-banana-3",
        "Explain DNS",
        "1536x1024",
        "png",
        {"GEMINI_API_KEY": "gem-k"},
    )
    assert captured[-1]["body"]["generationConfig"]["imageConfig"]["aspectRatio"] == "3:2"

    runtime.call_provider(
        "openai",
        "gpt-image-2.6-sunburst",
        "Explain DNS",
        "1536x1024",
        "png",
        {"OPENAI_API_KEY": "oa-k"},
        quality="draft",
    )
    assert captured[-1]["body"]["quality"] == "medium"

    with pytest.raises(runtime.UserError, match="SAFETY"):
        runtime.extract_image("gemini", {"promptFeedback": {"blockReason": "SAFETY"}})

    with pytest.raises(runtime.UserError, match="SAFETY"):
        runtime.extract_image(
            "gemini",
            {"candidates": [{"finishReason": "SAFETY", "content": {"parts": []}}]},
        )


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
    assert posted[-1]["quality"] == "medium"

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
    assert "- [`whiteboard_20261213_161823_f1of2.png`](whiteboard_20261213_161823_f1of2.png)" in brief_text
    assert "- [`whiteboard_20261213_161823_f2of2.png`](whiteboard_20261213_161823_f2of2.png)" in brief_text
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
    assert lines[8] == "---"
    assert sum(1 for line in lines if line == "---") == 2

    parsed = {}
    for line in lines[1:8]:
        key, raw_val = line.split(": ", 1)
        assert raw_val.startswith('"') and raw_val.endswith('"')
        parsed[key] = json.loads(raw_val)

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
