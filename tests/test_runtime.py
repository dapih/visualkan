"""Behavioral and security boundary tests for src/shared/runtime.py."""

import io
import json
import socket
import sys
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
    assert runtime.resolve_model("standard", "openrouter") == "microsoft/mai-image-2.7"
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
