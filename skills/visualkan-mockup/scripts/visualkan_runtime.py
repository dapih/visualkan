#!/usr/bin/env python3
"""Visualkan standalone runtime.

Stdlib-only Python 3.10+ module. Copied into each standalone skill directory
with STYLE_CONFIG and MODELS_CONFIG baked in by scripts/build_skills.py so the
installed skill runs with zero external files or third-party packages.
"""

import base64
import binascii
import difflib
import ipaddress
import json
import os
import re
import socket
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

# BEGIN_BAKED_CONFIG
STYLE_CONFIG = {'name': 'visualkan-mockup', 'style_key': 'mockup', 'title': 'Visualkan Mockup', 'description': 'Turn PRDs, feature specs, and UI ideas into mobile, desktop, or tablet wireframes and mockups via an interactive interview.', 'default_size': '1024x1536', 'device_sizes': {'mobile': '1024x1536', 'tablet': '1024x1536', 'desktop': '1536x1024'}, 'default_density': 'moderate', 'multi_frame_mode': 'user-flow', 'prefix': 'mockup', 'extra_option': {'name': 'device', 'choices': ['mobile', 'desktop', 'tablet'], 'default': 'mobile'}, 'extra_options': [{'name': 'device', 'choices': ['mobile', 'desktop', 'tablet'], 'default': 'mobile'}, {'name': 'fidelity', 'choices': ['wireframe', 'hi-fi'], 'default': 'wireframe'}, {'name': 'theme', 'choices': ['light', 'dark'], 'default': 'light'}], 'required_headers': ['BACKGROUND', 'DEVICE FRAME', 'SCREEN CONTENTS', 'SPACING AND LAYOUT', 'COLORS', 'TYPOGRAPHY', 'OVERALL FEEL']}
MODELS_CONFIG = {'providers_order': ['openai', 'gemini', 'openrouter'], 'providers': {'openai': {'label': 'OpenAI', 'env': 'OPENAI_API_KEY', 'keys_at': 'platform.openai.com', 'endpoint': 'https://api.openai.com/v1/images/generations'}, 'gemini': {'label': 'Gemini', 'env': 'GEMINI_API_KEY', 'keys_at': 'aistudio.google.com/apikey', 'endpoint_template': 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'}, 'openrouter': {'label': 'OpenRouter', 'env': 'OPENROUTER_API_KEY', 'keys_at': 'openrouter.ai/keys', 'endpoint': 'https://openrouter.ai/api/v1/images', 'discovery_endpoints': ['https://openrouter.ai/api/v1/models?output_modalities=image', 'https://openrouter.ai/api/v1/images/models']}}, 'modes': {'standard': {'allow_openrouter_discovery': True, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': [{'id': 'gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}, {'id': 'gpt-image-2.6-flare', 'label': 'GPT Image 2.6 Flare'}]}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': [{'id': 'gemini-nano-banana-3', 'label': 'Gemini Nano Banana 3'}, {'id': 'gemini-nano-banana-2.1', 'label': 'Gemini Nano Banana 2.1'}]}, 'openrouter': {'default': 'bytedance-seed/seedream-5-5', 'models': [{'id': 'bytedance-seed/seedream-5-5', 'label': 'Seedream 5.5'}, {'id': 'black-forest-labs/flux-3-1-image', 'label': 'FLUX 3.1 Image'}, {'id': 'recraft/recraft-v4.1-flash-v2', 'label': 'Recraft V4.1 Flash V2'}, {'id': 'recraft/recraft-v4.1-vector', 'label': 'Recraft V4.1 Vector'}, {'id': 'sourceful/riverflow-v2.6-pro', 'label': 'Riverflow V2.6 Pro'}, {'id': 'qwen/qwen-image-2.1-pro', 'label': 'Qwen Image 2.1 Pro'}, {'id': 'google/gemini-nano-banana-3', 'label': 'Nano Banana 3'}, {'id': 'openai/gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}, {'id': 'microsoft/mai-image-2.7', 'label': 'MAI-Image-2.7'}]}}, 'vector': {'allow_openrouter_discovery': False, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': [{'id': 'gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}, {'id': 'gpt-image-2.6-flare', 'label': 'GPT Image 2.6 Flare'}]}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': [{'id': 'gemini-nano-banana-3', 'label': 'Gemini Nano Banana 3'}, {'id': 'gemini-nano-banana-2.1', 'label': 'Gemini Nano Banana 2.1'}]}, 'openrouter': {'default': 'recraft/recraft-v4.1-vector', 'models': [{'id': 'recraft/recraft-v4.1-vector', 'label': 'Recraft V4.1 Vector'}, {'id': 'google/gemini-nano-banana-3', 'label': 'Nano Banana 3'}, {'id': 'openai/gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}]}}, 'gif': {'allow_openrouter_discovery': False, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': [{'id': 'gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}, {'id': 'gpt-image-2.6-flare', 'label': 'GPT Image 2.6 Flare'}]}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': [{'id': 'gemini-nano-banana-3', 'label': 'Gemini Nano Banana 3'}, {'id': 'gemini-nano-banana-2.1', 'label': 'Gemini Nano Banana 2.1'}]}, 'openrouter': {'default': 'google/gemini-nano-banana-3', 'models': [{'id': 'google/gemini-nano-banana-3', 'label': 'Nano Banana 3'}, {'id': 'openai/gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}]}}}}
# END_BAKED_CONFIG

PROMPT_MIN_WORDS = 300
DEFAULT_OUTPUT_DIR = "visualkan-output"
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
GENERATE_TIMEOUT_SECONDS = 120
DISCOVERY_TIMEOUT_SECONDS = 15
MAX_JSON_BYTES = 10 * 1024 * 1024
MAX_IMAGE_BYTES = 50 * 1024 * 1024
MAX_IMAGE_REDIRECTS = 3
MIN_DIMENSION = 256
MAX_DIMENSION = 4096
MAX_BATCH_FRAMES = 10
MAX_BATCH_WORKERS = 5
DEFAULT_BATCH_WORKERS = 5

OUTPUT_FORMATS = ("png", "svg", "gif", "animated-gif")
AUTO_MODE_PLATFORMS = ("Antigravity", "Gemini CLI", "Codex / ChatGPT Desktop")
VALID_MODES = ("standard", "vector", "gif")
MODE_ENV_VARS = {
    "standard": {
        "provider": "VISUALKAN_STANDARD_PROVIDER",
        "model": "VISUALKAN_STANDARD_MODEL",
    },
    "vector": {
        "provider": "VISUALKAN_VECTOR_GIF_PROVIDER",
        "model": "VISUALKAN_VECTOR_GIF_MODEL",
    },
    "gif": {
        "provider": "VISUALKAN_VECTOR_GIF_PROVIDER",
        "model": "VISUALKAN_VECTOR_GIF_MODEL",
    },
}
STANDARD_ASPECTS = (
    ("3:2", 3 / 2),
    ("2:3", 2 / 3),
    ("16:9", 16 / 9),
    ("9:16", 9 / 16),
    ("4:3", 4 / 3),
    ("3:4", 3 / 4),
)
QUALITY_MAP_OPENAI = {
    "draft": "medium",
    "standard": "medium",
    "high": "high",
}

MODEL_SLUG_RE = re.compile(r"^[A-Za-z0-9._-]+(?:/[A-Za-z0-9._:-]+)?$")
PREFIX_RE = re.compile(r"^[A-Za-z0-9._-]+$")
FRAME_RE = re.compile(r"\d+of\d+")
TIMESTAMP_RE = re.compile(r"^\d{8}_\d{6}$")
PRICING_NUM_RE = re.compile(r"^\d+(?:\.\d+)?(?:[eE][+-]?\d+)?$")
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CTRL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")
TEMPLATE_BRACKET_RE = re.compile(
    r"\[(?:If\s+(?:sketch|normal|polished)\b|For each\b|Describe\b|Select\b"
    r"|chosen orientation\b|Title\b|Subtitle\b|color\b|explicit\b|exact\b)[^\]]*\]",
    re.IGNORECASE,
)

BLOCKED_SVG_TAGS = {
    "script",
    "foreignobject",
    "iframe",
    "object",
    "embed",
    "applet",
    "style",
    "animate",
    "set",
    "animatetransform",
    "animatemotion",
}
UNSAFE_URI_PREFIXES = (
    "javascript:",
    "vbscript:",
    "data:text/html",
    "data:image/svg+xml",
)
EXTERNAL_URI_PREFIXES = ("http://", "https://", "//")

MEDIA_TYPE_EXTENSIONS = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/webp": "webp",
    "image/gif": "gif",
    "image/svg+xml": "svg",
}

MAGIC_NUMBERS = [
    ("png", b"\x89PNG"),
    ("jpg", b"\xff\xd8\xff"),
    ("gif", b"GIF8"),
]


class UserError(Exception):
    """Error whose message is written directly for the end user."""


def get_models_config():
    """Return baked MODELS_CONFIG or load src/shared/models.json in dev mode."""
    if MODELS_CONFIG is not None:
        return MODELS_CONFIG
    models_path = Path(__file__).with_name("models.json")
    return json.loads(models_path.read_text(encoding="utf-8"))


def normalize_mode(mode):
    """Normalize legacy mode aliases and validate against VALID_MODES."""
    normalized = "vector" if mode == "vector-gif" else mode
    if normalized not in VALID_MODES:
        choices = ", ".join(VALID_MODES)
        raise UserError(f'Unknown mode "{mode}". Choose one of: {choices}.')
    return normalized


def format_to_mode(output_format):
    """Map an output format to its model registry mode."""
    if output_format not in OUTPUT_FORMATS:
        choices = ", ".join(OUTPUT_FORMATS)
        raise UserError(f'Unknown output format "{output_format}". Choose one of: {choices}.')
    if output_format == "png":
        return "standard"
    if output_format == "svg":
        return "vector"
    return "gif"


def validate_model_slug(model):
    """Ensure a model identifier cannot inject URL paths, queries, or schemes."""
    if not isinstance(model, str) or not model or ".." in model or not MODEL_SLUG_RE.fullmatch(model):
        raise UserError(f'Invalid model identifier "{model}".')
    return model


def suggest_models(mode, provider, requested, models_config=None, limit=3):
    """Return up to `limit` curated model IDs matching an unprefixed, labeled, or misspelled query."""
    if not isinstance(requested, str) or not requested.strip():
        return []
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if provider not in cfg["providers"]:
        return []
    entries = cfg["modes"][mode][provider]["models"]
    needle = requested.strip().lower()

    exact = []
    for item in entries:
        model_id = item["id"]
        suffix = model_id.split("/", 1)[-1].lower()
        label = item.get("label", "").lower()
        if needle in (model_id.lower(), suffix, label) and model_id not in exact:
            exact.append(model_id)
            if len(exact) >= limit:
                return exact
    if exact:
        return exact

    candidates = {}
    for item in entries:
        model_id = item["id"]
        for key in (model_id.lower(), model_id.split("/", 1)[-1].lower(), item.get("label", "").lower()):
            if key and key not in candidates:
                candidates[key] = model_id

    matches = difflib.get_close_matches(needle, list(candidates.keys()), n=limit * 2, cutoff=0.6)
    fuzzy = []
    for match in matches:
        canonical = candidates[match]
        if canonical not in fuzzy:
            fuzzy.append(canonical)
            if len(fuzzy) >= limit:
                break
    return fuzzy


def validate_model_for_mode(mode, provider, model, models_config=None):
    """Validate that a model is permitted for the given mode and provider."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if provider not in cfg["providers"]:
        choices = ", ".join(cfg["providers_order"])
        raise UserError(f'Unknown provider "{provider}". Choose one of: {choices}.')

    validate_model_slug(model)
    mode_cfg = cfg["modes"][mode]
    mode_entry = mode_cfg[provider]
    curated_ids = {item["id"] for item in mode_entry["models"]}

    if provider in ("openai", "gemini"):
        if model not in curated_ids:
            allowed = ", ".join(sorted(curated_ids))
            suggestions = suggest_models(mode, provider, model, cfg)
            hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
            raise UserError(
                f'Model "{model}" is not in the curated {cfg["providers"][provider]["label"]} '
                f"list for {mode} mode.{hint} Choose one of: {allowed}."
            )
        return model

    if not mode_cfg.get("allow_openrouter_discovery", False):
        if model not in curated_ids:
            allowed = ", ".join(item["id"] for item in mode_entry["models"])
            suggestions = suggest_models(mode, provider, model, cfg)
            hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
            raise UserError(
                f'Model "{model}" is not supported for {mode} mode on OpenRouter. '
                f"Dynamic discovery is disabled for this mode.{hint} Choose one of: {allowed}."
            )
        return model

    if model not in curated_ids and "/" not in model:
        suggestions = suggest_models(mode, provider, model, cfg)
        hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
        raise UserError(
            f'OpenRouter model "{model}" must use "provider/model" format or be in the curated list.{hint}'
        )
    return model


def resolve_provider(requested, mode, env, models_config=None):
    """Select an API provider from explicit request, mode env var, or key order."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    order = cfg["providers_order"]
    providers = cfg["providers"]
    provider_env_name = MODE_ENV_VARS[mode]["provider"]

    if requested:
        if requested not in providers:
            raise UserError(f'Unknown provider "{requested}". Choose {", ".join(order)}.')
        env_name = providers[requested]["env"]
        if not env.get(env_name):
            raise UserError(
                f"--provider {requested} requires {env_name}, which is not set. "
                f"Create a key at {providers[requested]['keys_at']}."
            )
        return requested

    env_provider = (env.get(provider_env_name) or "").strip()
    if env_provider:
        if env_provider not in providers:
            raise UserError(
                f'{provider_env_name}="{env_provider}" is invalid. Choose {", ".join(order)}.'
            )
        key_name = providers[env_provider]["env"]
        if not env.get(key_name):
            raise UserError(
                f"{provider_env_name} selects {env_provider}, but {key_name} is not set. "
                f"Create a key at {providers[env_provider]['keys_at']}."
            )
        return env_provider

    for name in order:
        if env.get(providers[name]["env"]):
            return name

    key_lines = "\n".join(
        f"  {providers[name]['env'].ljust(20)} # from {providers[name]['keys_at']}"
        for name in order
    )
    auto_list = ", ".join(AUTO_MODE_PLATFORMS)
    raise UserError(
        "No API image generation key found. Set one of:\n"
        f"{key_lines}\n"
        f"In {auto_list}, Auto Mode uses the agent harness's own image tool with no key required."
    )


def resolve_model(mode, provider, requested=None, env=None, models_config=None):
    """Select and validate the model for the active mode and provider."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if requested:
        return validate_model_for_mode(mode, provider, requested, cfg)

    env_vars = MODE_ENV_VARS[mode]
    env_model = ((env or {}).get(env_vars["model"]) or "").strip()
    if env_model:
        try:
            return validate_model_for_mode(mode, provider, env_model, cfg)
        except UserError as err:
            raise UserError(
                f"{err} (from {env_vars['model']}; ensure {env_vars['provider']} matches)"
            ) from None

    return cfg["modes"][mode][provider]["default"]


def _find_device_option(style_config):
    """Return the device option spec from extra_options or legacy extra_option."""
    extra_options = style_config.get("extra_options")
    if isinstance(extra_options, dict):
        extra_options = [extra_options]
    if isinstance(extra_options, list):
        for opt in extra_options:
            if isinstance(opt, dict) and opt.get("name") == "device":
                return opt
    extra_option = style_config.get("extra_option")
    if isinstance(extra_option, dict) and extra_option.get("name") == "device":
        return extra_option
    return None


def resolve_device(device, style_config):
    """Validate and resolve --device against the style's device option."""
    device_opt = _find_device_option(style_config)
    if device_opt is None:
        if device is not None:
            raise UserError(f'Style "{style_config.get("style_key")}" does not accept --device.')
        return None
    chosen = device if device is not None else device_opt.get("default", "mobile")
    choices = device_opt.get("choices") or []
    if choices and chosen not in choices:
        raise UserError(f'Unknown device "{chosen}". Choose one of: {", ".join(choices)}.')
    return chosen


def resolve_size(size, style_config, device=None):
    """Resolve explicit WxH (256..4096) or style/device default dimensions."""
    if size is not None:
        if not isinstance(size, str):
            raise UserError(f'--size must look like 1536x1024, got "{size}".')
        parts = size.split("x")
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            raise UserError(f'--size must look like 1536x1024, got "{size}".')
        w, h = int(parts[0]), int(parts[1])
        if not (MIN_DIMENSION <= w <= MAX_DIMENSION and MIN_DIMENSION <= h <= MAX_DIMENSION):
            raise UserError(
                f'--size dimensions must be between {MIN_DIMENSION} and {MAX_DIMENSION}, got "{size}".'
            )
        return f"{w}x{h}"

    device_sizes = style_config.get("device_sizes")
    if isinstance(device_sizes, dict) and device and device in device_sizes:
        return device_sizes[device]
    if device_sizes is None and style_config.get("style_key") == "mockup" and device == "desktop":
        return "1536x1024"
    return style_config.get("default_size", "1536x1024")


def size_to_aspect(size):
    """Convert WxH pixel string into 1:1 or the nearest standard aspect ratio."""
    w, h = (int(n) for n in size.split("x"))
    if w == h:
        return "1:1"
    ratio = w / h
    return min(STANDARD_ASPECTS, key=lambda pair: abs(ratio - pair[1]))[0]


def required_headers_for_style(style_config, variant=None):
    """Return required prompt headers for a style, validating variant if defined."""
    variants = style_config.get("variants")
    if variants:
        chosen = variant or style_config.get("default_variant")
        if chosen not in variants:
            allowed = ", ".join(variants)
            raise UserError(f'Unknown variant "{chosen}". Choose one of: {allowed}.')
        return variants[chosen]["required_headers"]
    if variant:
        raise UserError(f'Style "{style_config.get("style_key")}" does not accept --variant.')
    return style_config.get("required_headers", [])


def prompt_gaps(prompt, style_config, variant=None):
    """Check prompt word count, required style headers, and unresolved template brackets."""
    gaps = []
    words = len(prompt.split())
    if words < PROMPT_MIN_WORDS:
        gaps.append(f"only {words} words, and a prompt needs at least {PROMPT_MIN_WORDS}")
    required = required_headers_for_style(style_config, variant=variant)
    missing = []
    for header in required:
        alts = [re.escape(part.strip()) for part in header.split("|") if part.strip()]
        if not alts:
            continue
        pattern = rf"(?m)^(?:{'|'.join(alts)})(?:\s*\([^)\n]*\))?\s*:"
        if not re.search(pattern, prompt):
            missing.append(header)
    if missing:
        plural = "s" if len(missing) > 1 else ""
        gaps.append(f"missing section{plural}: {', '.join(missing)}")
    stripped = re.sub(r'"[^"\n]*"', "", prompt)
    unresolved = list(dict.fromkeys(TEMPLATE_BRACKET_RE.findall(stripped)))
    if unresolved:
        preview = ", ".join(unresolved[:3])
        if len(unresolved) > 3:
            preview += f" (+{len(unresolved) - 3} more)"
        gaps.append(f"contains unresolved template bracket(s): {preview}")
    return gaps


def sanitize_prefix(prefix):
    """Reject empty or path-traversal filename prefixes."""
    if not isinstance(prefix, str) or not prefix or prefix in (".", ".."):
        raise UserError(f'Invalid output prefix "{prefix}".')
    if "/" in prefix or "\\" in prefix or ".." in prefix or not PREFIX_RE.fullmatch(prefix):
        raise UserError(
            f'Invalid output prefix "{prefix}". Use only letters, numbers, dots, underscores, or hyphens.'
        )
    return prefix


def validate_output_dir(raw_output, skill_root=None):
    """Validate and create an output directory without allowing traversal or symlinks."""
    if not isinstance(raw_output, str) or not raw_output.strip() or "\x00" in raw_output:
        raise UserError(f'Invalid output directory "{raw_output}".')

    raw_path = Path(raw_output)
    if ".." in raw_path.parts:
        raise UserError(f'Refusing parent-directory traversal in --output "{raw_output}".')

    candidate = raw_path if raw_path.is_absolute() else (Path.cwd() / raw_path)
    # Ignore macOS /var and /tmp system-level symlinks while catching any user/workspace symlink.
    for path_check in [candidate, *candidate.parents]:
        if path_check.as_posix() in ("/", "/var", "/tmp"):
            continue
        if path_check.exists() and path_check.is_symlink():
            raise UserError(f'Refusing symlinked output path "{path_check}".')

    resolved = candidate.resolve()
    if ".git" in resolved.parts:
        raise UserError(f'Refusing to write inside a .git directory: "{resolved}".')

    if skill_root is not None:
        root_resolved = Path(skill_root).resolve()
        if resolved == root_resolved or root_resolved in resolved.parents:
            raise UserError(f'Refusing to write inside the skill directory: "{resolved}".')

    resolved.mkdir(parents=True, exist_ok=True)
    if resolved.is_symlink():
        raise UserError(f'Refusing symlinked output directory "{resolved}".')
    return resolved


def validate_frame(frame):
    """Validate an optional --frame identifier like 1of4."""
    if frame is None:
        return None
    if not isinstance(frame, str) or not FRAME_RE.fullmatch(frame):
        raise UserError(f'Invalid --frame "{frame}". Expected format like 1of4.')
    return frame


def validate_timestamp(timestamp):
    """Validate an optional --timestamp identifier in YYYYMMDD_HHMMSS format."""
    if timestamp is None:
        return None
    if not isinstance(timestamp, str) or not TIMESTAMP_RE.fullmatch(timestamp):
        raise UserError(
            f'Invalid --timestamp "{timestamp}". Expected format YYYYMMDD_HHMMSS.'
        )
    return timestamp


def timestamped_output_path(
    directory, prefix, exists, ext="png", now=None, frame=None, timestamp=None
):
    """Build <prefix>_<yyyymmdd>_<hhmmss>[_f<frame>].<ext>, suffixing same-second collisions."""
    safe_prefix = sanitize_prefix(prefix)
    safe_frame = validate_frame(frame)
    safe_timestamp = validate_timestamp(timestamp)
    stamp = safe_timestamp or (now or datetime.now()).strftime(TIMESTAMP_FORMAT)
    out_dir = Path(directory)
    stem = f"{safe_prefix}_{stamp}_f{safe_frame}" if safe_frame else f"{safe_prefix}_{stamp}"
    candidate = out_dir / f"{stem}.{ext}"
    if not exists(candidate):
        return candidate
    for n in range(2, 1000):
        candidate = out_dir / f"{stem}_{n}.{ext}"
        if not exists(candidate):
            return candidate
    raise UserError(f'Could not find a free filename for "{stem}" in {out_dir}.')


def assert_https_url(url):
    """Reject non-HTTPS URLs or empty hosts to block local file reads and plain HTTP."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise UserError(f'Refusing non-HTTPS URL "{url}".')
    return parsed


def assert_public_https_url(url, resolver=socket.getaddrinfo):
    """Ensure an HTTPS URL does not resolve to localhost, private, or link-local IPs."""
    parsed = assert_https_url(url)
    host = (parsed.hostname or "").lower()
    if not host or host == "localhost" or host.endswith(".localhost"):
        raise UserError(f'Refusing local host URL "{url}".')

    port = parsed.port or 443
    try:
        infos = resolver(host, port, type=socket.SOCK_STREAM)
    except OSError as err:
        raise UserError(f"Could not resolve {host}: {err}") from None

    if not infos:
        raise UserError(f"No IP addresses resolved for {host}.")

    for info in infos:
        addr_raw = info[4][0].split("%", 1)[0]
        try:
            ip_obj = ipaddress.ip_address(addr_raw)
        except ValueError:
            raise UserError(f'Invalid resolved IP address "{addr_raw}" for {host}.') from None
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise UserError(f'Refusing non-public IP {addr_raw} for "{host}".')
    return parsed


def _read_bounded(response, max_bytes, label):
    """Read an HTTP response stream up to max_bytes, failing if exceeded."""
    data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise UserError(f"{label} exceeded maximum allowed size of {max_bytes} bytes.")
    return data


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Block all HTTP redirects on authenticated API requests."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise UserError("Refusing HTTP redirect on authenticated API request.")


class _SafeImageRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Validate redirect targets and strip credentials when downloading image bytes."""

    def __init__(self, resolver=socket.getaddrinfo):
        super().__init__()
        self.resolver = resolver
        self.hops = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.hops += 1
        if self.hops > MAX_IMAGE_REDIRECTS:
            raise UserError("Too many redirects while downloading image.")
        assert_public_https_url(newurl, resolver=self.resolver)
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            for hdr in list(redirected.headers.keys()):
                if hdr.lower() in ("authorization", "x-goog-api-key"):
                    redirected.headers.pop(hdr, None)
            for hdr in list(redirected.unredirected_hdrs.keys()):
                if hdr.lower() in ("authorization", "x-goog-api-key"):
                    redirected.unredirected_hdrs.pop(hdr, None)
        return redirected


def get_json(url, headers=None, timeout=DISCOVERY_TIMEOUT_SECONDS):
    """Perform an HTTPS GET request without redirects and decode a bounded JSON response."""
    parsed = assert_https_url(url)
    request = urllib.request.Request(url, method="GET")
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    host = parsed.hostname
    opener = urllib.request.build_opener(_NoRedirectHandler())
    try:
        with opener.open(request, timeout=timeout) as response:
            text = _read_bounded(response, MAX_JSON_BYTES, f"{host} response").decode(
                "utf-8", "replace"
            )
    except UserError:
        raise
    except urllib.error.HTTPError as error:
        detail = error.read(1024).decode("utf-8", "replace")
        raise UserError(f"{host} returned {error.code}:\n{detail[:600]}") from None
    except urllib.error.URLError as error:
        raise UserError(f"{host} could not be reached: {error.reason}") from None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise UserError(f"{host} returned a response that is not JSON:\n{text[:300]}") from None


def post_json(url, body, headers=None, timeout=GENERATE_TIMEOUT_SECONDS):
    """Perform an HTTPS POST request without redirects and decode a bounded JSON response."""
    parsed = assert_https_url(url)
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    host = parsed.hostname
    opener = urllib.request.build_opener(_NoRedirectHandler())
    try:
        with opener.open(request, timeout=timeout) as response:
            text = _read_bounded(response, MAX_JSON_BYTES, f"{host} response").decode(
                "utf-8", "replace"
            )
    except UserError:
        raise
    except urllib.error.HTTPError as error:
        detail = error.read(1024).decode("utf-8", "replace")
        raise UserError(f"{host} returned {error.code}:\n{detail[:600]}") from None
    except urllib.error.URLError as error:
        raise UserError(f"{host} could not be reached: {error.reason}") from None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise UserError(f"{host} returned a response that is not JSON:\n{text[:300]}") from None


def download_image(url, timeout=GENERATE_TIMEOUT_SECONDS, resolver=socket.getaddrinfo):
    """Download bounded image bytes from a public HTTPS URL with validated redirects."""
    parsed = assert_public_https_url(url, resolver=resolver)
    opener = urllib.request.build_opener(_SafeImageRedirectHandler(resolver=resolver))
    try:
        with opener.open(url, timeout=timeout) as response:
            return _read_bounded(response, MAX_IMAGE_BYTES, "Downloaded image")
    except UserError:
        raise
    except urllib.error.HTTPError as error:
        raise UserError(f"Could not download image from {parsed.hostname} ({error.code}).") from None
    except urllib.error.URLError as error:
        raise UserError(f"Could not download image from {parsed.hostname}: {error.reason}") from None


def call_provider(provider, model, prompt, size, output_format, env, models_config=None, quality="high"):
    """Call the selected provider endpoint with header-only authentication."""
    cfg = models_config or get_models_config()
    if quality not in QUALITY_MAP_OPENAI:
        choices = ", ".join(QUALITY_MAP_OPENAI)
        raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')
    api_format = "gif" if output_format == "animated-gif" else output_format

    if provider == "openai":
        endpoint = cfg["providers"]["openai"]["endpoint"]
        return post_json(
            endpoint,
            {
                "model": model,
                "prompt": prompt,
                "size": size,
                "quality": QUALITY_MAP_OPENAI[quality],
                "output_format": api_format,
            },
            {"Authorization": f"Bearer {env['OPENAI_API_KEY']}"},
        )

    if provider == "gemini":
        safe_model = validate_model_slug(model)
        endpoint = cfg["providers"]["gemini"]["endpoint_template"].format(model=safe_model)
        format_note = ""
        if output_format == "svg":
            format_note = " Output valid standalone SVG XML (<svg ...>...</svg>)."
        elif output_format in ("gif", "animated-gif"):
            format_note = f" Output format: {output_format}."
        return post_json(
            endpoint,
            {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": (
                                    f"{prompt}\n\nRender at approximately {size} pixels."
                                    f"{format_note}"
                                )
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "responseModalities": ["TEXT", "IMAGE"],
                    "imageConfig": {"aspectRatio": size_to_aspect(size)},
                },
            },
            headers={"x-goog-api-key": env["GEMINI_API_KEY"]},
        )

    endpoint = cfg["providers"]["openrouter"]["endpoint"]
    return post_json(
        endpoint,
        {
            "model": model,
            "prompt": prompt,
            "aspect_ratio": size_to_aspect(size),
            "output_format": api_format,
        },
        {"Authorization": f"Bearer {env['OPENROUTER_API_KEY']}"},
    )


def _extract_svg_from_text(text):
    match = re.search(r"<svg\b[^>]*>.*?</svg>", text, re.DOTALL | re.IGNORECASE)
    return match.group(0) if match else None


def _local_xml_name(tag_or_attr):
    return tag_or_attr.rsplit("}", 1)[-1].lower()


def sanitize_svg(data):
    """Strip scripts, event handlers, foreignObject, and unsafe URIs from SVG bytes."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise UserError("Returned SVG is not valid UTF-8.") from None

    if re.search(r"<!\s*(doctype|entity)\b", text, re.IGNORECASE):
        raise UserError("Refusing SVG containing DOCTYPE or ENTITY declarations.")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise UserError(f"Returned SVG is malformed XML: {err}") from None

    if _local_xml_name(root.tag) != "svg":
        raise UserError("Returned XML root element is not <svg>.")

    def _clean_element(elem):
        elem_name = _local_xml_name(elem.tag)
        for child in list(elem):
            if _local_xml_name(child.tag) in BLOCKED_SVG_TAGS:
                elem.remove(child)
            else:
                _clean_element(child)

        for attr in list(elem.attrib):
            local_attr = _local_xml_name(attr)
            if local_attr.startswith("on"):
                del elem.attrib[attr]
                continue
            if local_attr in ("href", "src"):
                cleaned_val = re.sub(r"[\x00-\x20]+", "", elem.attrib[attr]).lower()
                if cleaned_val.startswith(UNSAFE_URI_PREFIXES):
                    del elem.attrib[attr]
                elif elem_name in ("image", "use") and cleaned_val.startswith(EXTERNAL_URI_PREFIXES):
                    del elem.attrib[attr]

    _clean_element(root)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    return ET.tostring(root, encoding="utf-8")


def extract_image(provider, body, output_format="png"):
    """Extract base64, raw bytes, or HTTPS download URL from provider response JSON."""
    if provider == "gemini":
        candidates = (body or {}).get("candidates") or [{}]
        first_candidate = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
        parts = (first_candidate.get("content") or {}).get("parts") or []
        part = next((p for p in parts if (p.get("inlineData") or {}).get("data")), None)
        if part:
            inline = part["inlineData"]
            return {"b64": inline["data"], "mediaType": inline.get("mimeType")}
        if output_format == "svg":
            for item in parts:
                text = item.get("text")
                if isinstance(text, str):
                    svg = _extract_svg_from_text(text)
                    if svg:
                        return {"bytes": svg.encode("utf-8"), "mediaType": "image/svg+xml"}
        block_reason = ((body or {}).get("promptFeedback") or {}).get("blockReason")
        finish_reason = first_candidate.get("finishReason")
        reason = block_reason or finish_reason
        if reason:
            raise UserError(f"Gemini blocked or stopped generation ({reason}).")
        return None

    data = (body or {}).get("data") or []
    if not data:
        return None
    first = data[0]
    media_type = first.get("media_type")
    if first.get("b64_json"):
        return {"b64": first["b64_json"], "mediaType": media_type}
    if first.get("url"):
        return {"url": first["url"], "mediaType": media_type}
    return None


def detect_format(data, media_type=None):
    """Detect real output format from magic bytes or SVG markup before falling back to MIME."""
    if data:
        for ext, magic in MAGIC_NUMBERS:
            if data[: len(magic)] == magic:
                return ext
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "webp"
        head = data[:512].decode("utf-8", errors="ignore").lstrip("\ufeff \t\r\n").lower()
        if head.startswith("<svg") or (
            (head.startswith("<?xml") or head.startswith("<!doctype svg")) and "<svg" in head
        ):
            return "svg"
    return MEDIA_TYPE_EXTENSIONS.get(media_type, "png")


def _skip_gif_subblocks(data, pos):
    """Advance past a GIF sub-block sequence terminated by a zero-length block."""
    n = len(data)
    while pos < n:
        block_size = data[pos]
        pos += 1
        if block_size == 0:
            break
        pos = min(pos + block_size, n)
    return pos


def count_gif_frames(data):
    """Count Image Descriptor (0x2C) frames in a GIF87a/GIF89a byte stream."""
    if not isinstance(data, (bytes, bytearray)) or len(data) < 13:
        raise UserError("GIF data is too short or invalid.")
    if data[:6] not in (b"GIF87a", b"GIF89a"):
        raise UserError("Invalid GIF header; expected GIF87a or GIF89a.")

    n = len(data)
    pos = 13
    packed_lsd = data[10]
    if packed_lsd & 0x80:
        pos += 3 * (1 << ((packed_lsd & 0x07) + 1))

    frames = 0
    while pos < n:
        introducer = data[pos]
        pos += 1
        if introducer == 0x3B:
            break
        if introducer == 0x21:
            if pos >= n:
                break
            pos += 1
            pos = _skip_gif_subblocks(data, pos)
        elif introducer == 0x2C:
            if pos + 9 > n:
                break
            frames += 1
            packed_img = data[pos + 8]
            pos += 9
            if packed_img & 0x80:
                pos += 3 * (1 << ((packed_img & 0x07) + 1))
            if pos >= n:
                break
            pos += 1
            pos = _skip_gif_subblocks(data, pos)
        else:
            break
    return frames


def verify_requested_format(requested_format, actual_ext, data=None):
    """Refuse silent extension mismatches when SVG or GIF was explicitly requested."""
    if requested_format == "svg" and actual_ext != "svg":
        raise UserError(
            f'Requested SVG output, but the provider returned "{actual_ext}" data instead. '
            "Try recraft/recraft-v4.1-vector on OpenRouter or Auto Mode."
        )
    if requested_format in ("gif", "animated-gif") and actual_ext != "gif":
        raise UserError(
            f'Requested {requested_format} output, but the provider returned "{actual_ext}" data instead. '
            "Switch models or use Auto Mode."
        )
    if requested_format == "animated-gif" and actual_ext == "gif" and data is not None:
        if count_gif_frames(data) < 2:
            raise UserError(
                "Requested animated-gif output, but the provider returned a static single-frame GIF."
            )


def _format_release_date(created):
    if isinstance(created, (int, float)) and created > 0:
        return datetime.fromtimestamp(created, tz=timezone.utc).strftime("%Y-%m-%d")
    return "unknown"


def _clean_cell(value):
    text = ANSI_ESCAPE_RE.sub("", str(value))
    text = CTRL_CHARS_RE.sub(" ", text)
    return text.replace("|", "/").strip()


def _valid_price_number(value):
    if value in (None, "", "0", 0):
        return None
    text = str(value).strip()
    if PRICING_NUM_RE.fullmatch(text):
        return text
    return None


def _format_pricing(pricing):
    if not isinstance(pricing, dict) or not pricing:
        return "unlisted"
    parts = []
    img_cost = _valid_price_number(pricing.get("image"))
    if img_cost is not None:
        parts.append(f"${img_cost}/image")
    mp_cost = _valid_price_number(pricing.get("megapixel"))
    if mp_cost is not None:
        parts.append(f"${mp_cost}/MP")
    p_cost = _valid_price_number(pricing.get("prompt"))
    c_cost = _valid_price_number(pricing.get("completion"))
    if p_cost is not None or c_cost is not None:
        parts.append(f"in:{p_cost or '?'} out:{c_cost or '?'}/tok")
    return _clean_cell(", ".join(parts)) if parts else "unlisted"


def format_openrouter_models(items):
    """Validate and sanitize OpenRouter model entries before displaying to agent harness context."""
    rows = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        model_id = item.get("id")
        if (
            not isinstance(model_id, str)
            or "/" not in model_id
            or ".." in model_id
            or not MODEL_SLUG_RE.fullmatch(model_id)
        ):
            continue
        provider = _clean_cell(model_id.split("/", 1)[0])
        rows.append(
            {
                "id": model_id,
                "provider": provider,
                "release_date": _format_release_date(item.get("created")),
                "pricing": _format_pricing(item.get("pricing")),
            }
        )
    rows.sort(key=lambda r: (r["release_date"], r["id"]), reverse=True)
    return rows


def discover_openrouter_models(env, mode="standard", models_config=None):
    """Fetch currently available OpenRouter image models for standard image generation."""
    mode = normalize_mode(mode)
    if mode != "standard":
        raise UserError(
            "OpenRouter dynamic discovery is disabled for SVG and GIF generation. "
            f"Use one of the curated {mode} models."
        )
    cfg = models_config or get_models_config()
    endpoints = cfg["providers"]["openrouter"]["discovery_endpoints"]
    headers = {}
    if env.get("OPENROUTER_API_KEY"):
        headers["Authorization"] = f"Bearer {env['OPENROUTER_API_KEY']}"

    last_error = None
    for url in endpoints:
        try:
            payload = get_json(url, headers=headers, timeout=DISCOVERY_TIMEOUT_SECONDS)
            items = payload.get("data") if isinstance(payload, dict) else payload
            if isinstance(items, list) and items:
                return format_openrouter_models(items)
        except UserError as err:
            last_error = err
            continue
    if last_error is not None:
        raise last_error
    return []


def parse_args(argv):
    """Split CLI arguments into --flag values and positional command tokens."""
    flags = {}
    positional = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg.startswith("--"):
            key = arg[2:]
            nxt = argv[i + 1] if i + 1 < len(argv) else None
            if nxt is None or nxt.startswith("--"):
                flags[key] = True
            else:
                flags[key] = nxt
                i += 1
        else:
            positional.append(arg)
        i += 1
    return flags, positional


def build_status_report(mode, env, style_config=None, models_config=None):
    """Build non-secret status text showing key availability, env defaults, and models."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)

    env_vars = MODE_ENV_VARS[mode]
    env_provider = (env.get(env_vars["provider"]) or "").strip()
    env_model = (env.get(env_vars["model"]) or "").strip()

    lines = []
    if style_config:
        lines.append(f"Skill: {style_config['name']} (default size {style_config['default_size']})")
    lines.append(f"Mode: {mode}")
    lines.append(
        f"Env overrides: {env_vars['provider']}={env_provider or '(unset)'}, "
        f"{env_vars['model']}={env_model or '(unset)'}"
    )
    lines.append("")
    lines.append("Providers (API Mode):")

    for name in cfg["providers_order"]:
        p = cfg["providers"][name]
        has_key = bool(env.get(p["env"]))
        state = "available" if has_key else f"missing {p['env']}"
        default_tag = f" [selected by {env_vars['provider']}]" if env_provider == name else ""
        lines.append(f"  {name.ljust(12)} {p['label'].ljust(12)} {state}{default_tag}")

        mode_entry = cfg["modes"][mode][name]
        active_model = env_model if (env_model and (not env_provider or env_provider == name)) else mode_entry["default"]
        for item in mode_entry["models"]:
            marker = "*" if item["id"] == active_model else " "
            lines.append(f"    {marker} {item['id']} ({item['label']})")
        if env_model and env_provider == name and env_model not in {m["id"] for m in mode_entry["models"]}:
            lines.append(f"    * {env_model} (from {env_vars['model']})")

    discovery_state = (
        "enabled (run discover-openrouter)"
        if cfg["modes"][mode]["allow_openrouter_discovery"]
        else "disabled (hardcoded list only)"
    )
    lines.append("")
    lines.append(f"OpenRouter discovery: {discovery_state}")
    return "\n".join(lines)


def _require_str_flag(flags, name):
    val = flags.get(name)
    if not isinstance(val, str) or not val:
        raise UserError(f"--{name} VALUE is required.")
    return val


def _optional_str_flag(flags, name):
    val = flags.get(name)
    if val is None:
        return None
    if not isinstance(val, str) or not val:
        raise UserError(f"--{name} VALUE is required.")
    return val


def _validate_allowed_flags(flags, allowed_flags):
    unknown = [f for f in flags if f not in allowed_flags]
    if unknown:
        raise UserError(f"Unknown flags: {', '.join('--' + f for f in unknown)}")


def _read_prompt_input(prompt_file, stdin=None):
    """Read prompt text from a file path or '-' (stdin), wrapping I/O errors."""
    if prompt_file == "-":
        stream = stdin if stdin is not None else sys.stdin
        try:
            raw = stream.read()
            text = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
        except (OSError, UnicodeDecodeError) as err:
            raise UserError(f"Could not read prompt from stdin: {err}") from None
    else:
        prompt_path = Path(prompt_file)
        if not prompt_path.is_file():
            raise UserError(f"Prompt file not found: {prompt_file}")
        try:
            text = prompt_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            raise UserError(f"Could not read prompt file {prompt_file}: {err}") from None

    prompt = text.strip()
    if not prompt:
        raise UserError(f"Prompt file is empty: {prompt_file}")
    return prompt


def _read_binary_input(input_file, stdin=None):
    """Read raw bytes from a file path or '-' (stdin), wrapping I/O errors."""
    if input_file == "-":
        stream = stdin if stdin is not None else sys.stdin
        try:
            if hasattr(stream, "buffer"):
                data = stream.buffer.read()
            else:
                chunk = stream.read()
                data = chunk if isinstance(chunk, (bytes, bytearray)) else str(chunk).encode("utf-8")
        except (OSError, UnicodeEncodeError) as err:
            raise UserError(f"Could not read input from stdin: {err}") from None
    else:
        input_path = Path(input_file)
        if not input_path.is_file():
            raise UserError(f"Input file not found: {input_file}")
        try:
            data = input_path.read_bytes()
        except OSError as err:
            raise UserError(f"Could not read input file {input_file}: {err}") from None

    if not bytes(data).strip():
        raise UserError(f"Input file is empty: {input_file}")
    return bytes(data)


def _write_exclusive_bytes(out_path, data):
    """Write output bytes exclusively without following symlinks."""
    if out_path.is_symlink():
        raise UserError(f'Refusing symlinked output file "{out_path}".')
    try:
        with open(out_path, "xb") as fh:
            fh.write(data)
    except (FileExistsError, OSError) as err:
        raise UserError(f'Could not write output file "{out_path}": {err}') from None


def cmd_status(flags, env=None):
    env = env if env is not None else os.environ
    mode = normalize_mode(flags["mode"] if isinstance(flags.get("mode"), str) else "standard")
    print(build_status_report(mode, env, style_config=STYLE_CONFIG))


def cmd_discover_openrouter(flags, env=None):
    env = env if env is not None else os.environ
    mode = normalize_mode(flags["mode"] if isinstance(flags.get("mode"), str) else "standard")
    rows = discover_openrouter_models(env, mode=mode)
    if not rows:
        print("No OpenRouter image models returned.")
        return
    print("Model ID | Provider | Release Date | Pricing")
    print("--- | --- | --- | ---")
    for row in rows:
        print(f"{row['id']} | {row['provider']} | {row['release_date']} | {row['pricing']}")


def cmd_validate_prompt(flags, stdin=None):
    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    _validate_allowed_flags(flags, {"prompt-file", "variant"})
    prompt_file = _require_str_flag(flags, "prompt-file")
    variant = _optional_str_flag(flags, "variant")
    prompt = _read_prompt_input(prompt_file, stdin=stdin)
    gaps = prompt_gaps(prompt, STYLE_CONFIG, variant=variant)
    if gaps:
        listed = "\n".join(f"  - {g}" for g in gaps)
        raise UserError(
            f"Prompt does not meet style requirements for {STYLE_CONFIG['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the prompt."
        )
    print("OK")


def _sanitize_basename_list(items):
    """Extract unique bare filenames from path strings while stripping directory segments."""
    if not isinstance(items, list):
        return []
    cleaned = []
    seen = set()
    for raw in items:
        if raw is None:
            continue
        text = ANSI_ESCAPE_RE.sub("", str(raw))
        text = CTRL_CHARS_RE.sub("", text).strip()
        if not text:
            continue
        name = re.split(r"[\\/]+", text.rstrip("\\/"))[-1].strip()
        if not name or name in (".", "..") or name in seen:
            continue
        seen.add(name)
        cleaned.append(name)
    return cleaned


def _clean_md_cell(value):
    """Format a scalar value safely for single-line Markdown table cells."""
    text = ANSI_ESCAPE_RE.sub("", str(value))
    text = CTRL_CHARS_RE.sub(" ", text)
    return text.replace("|", "/").strip()


def _clean_yaml_scalar(value):
    """Sanitize a scalar value for single-line YAML frontmatter without mangling pipes."""
    text = ANSI_ESCAPE_RE.sub("", str(value))
    return CTRL_CHARS_RE.sub(" ", text).strip()


def _yaml_double_quoted(value):
    """Emit a safe double-quoted YAML scalar using stdlib JSON encoding."""
    return json.dumps(_clean_yaml_scalar(value), ensure_ascii=False)


def format_brief_markdown(payload, style_config=None):
    """Render a structured companion Markdown brief from a validated JSON payload."""
    if not isinstance(payload, dict):
        raise UserError("Brief payload must be a JSON object.")

    style = (
        _clean_yaml_scalar(payload.get("style") or (style_config or {}).get("name") or "visualkan")
        or "visualkan"
    )
    created_at = (
        _clean_yaml_scalar(
            payload.get("created_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        )
        or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    agent_harness = _clean_yaml_scalar(payload.get("agent_harness") or "unknown") or "unknown"
    llm_model = _clean_yaml_scalar(payload.get("llm_model") or "unknown") or "unknown"
    route = _clean_yaml_scalar(payload.get("route") or "unknown") or "unknown"
    provider = _clean_yaml_scalar(payload.get("provider") or "none") or "none"
    image_model = _clean_yaml_scalar(payload.get("image_model") or "unknown") or "unknown"

    outputs = _sanitize_basename_list(payload.get("outputs"))
    context = payload.get("context") if isinstance(payload.get("context"), dict) else {}
    user_prompt = str(context.get("user_prompt") or payload.get("user_prompt") or "").strip()
    context_notes = str(context.get("notes") or "").strip()
    context_files = _sanitize_basename_list(
        context.get("files") if "files" in context else payload.get("context_files")
    )
    parameters = payload.get("parameters") if isinstance(payload.get("parameters"), dict) else {}
    spec = str(payload.get("spec") or "").strip()

    raw_prompts = payload.get("final_prompts")
    final_prompts = []
    if isinstance(raw_prompts, list):
        final_prompts = [str(p).strip() for p in raw_prompts if isinstance(p, str) and p.strip()]
    elif isinstance(payload.get("final_prompt"), str) and payload["final_prompt"].strip():
        final_prompts = [payload["final_prompt"].strip()]

    if not (user_prompt or spec or final_prompts):
        raise UserError("Brief payload must include user_prompt, spec, or final_prompts.")

    lines = [
        "---",
        f"created_at: {_yaml_double_quoted(created_at)}",
        f"style: {_yaml_double_quoted(style)}",
        f"agent_harness: {_yaml_double_quoted(agent_harness)}",
        f"llm_model: {_yaml_double_quoted(llm_model)}",
        f"route: {_yaml_double_quoted(route)}",
        f"provider: {_yaml_double_quoted(provider)}",
        f"image_model: {_yaml_double_quoted(image_model)}",
        "---",
        "",
        "# Visualkan run brief",
        "",
        "## Outputs",
        "",
    ]
    if outputs:
        for name in outputs:
            lines.append(f"- [`{name}`]({name})")
    else:
        lines.append("- None recorded")

    lines.extend(["", "## Context input", ""])
    lines.extend(["### User prompt", "", "```text", user_prompt or "(none)", "```"])
    if context_notes:
        lines.extend(["", "### Context notes", "", context_notes])
    lines.extend(["", "### Referenced files (names only)", ""])
    if context_files:
        for fname in context_files:
            lines.append(f"- `{fname}`")
    else:
        lines.append("- None")

    lines.extend(["", "## Parameters", ""])
    if parameters:
        lines.extend(["| Parameter | Value |", "| --- | --- |"])
        for key, val in parameters.items():
            lines.append(f"| `{_clean_md_cell(key)}` | `{_clean_md_cell(val)}` |")
    else:
        lines.append("None recorded.")

    lines.extend(["", "## Visual specification", "", spec or "None recorded."])

    if len(final_prompts) > 1:
        lines.extend(["", "## Final image prompts", ""])
        total = len(final_prompts)
        for idx, prompt_text in enumerate(final_prompts, start=1):
            lines.extend([f"### Frame {idx} of {total}", "", "```text", prompt_text, "```", ""])
    else:
        lines.extend(["", "## Final image prompt", "", "```text"])
        lines.append(final_prompts[0] if final_prompts else "(none)")
        lines.extend(["```", ""])

    return "\n".join(lines).rstrip() + "\n"


def cmd_sanitize_svg(flags, stdin=None):
    _validate_allowed_flags(
        flags, {"input-file", "output", "prefix", "frame", "timestamp", "delete-input-file"}
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = bool(flags.get("delete-input-file"))
    input_path = Path(input_file) if input_file != "-" else None

    try:
        raw_data = _read_binary_input(input_file, stdin=stdin)
        actual_ext = detect_format(raw_data)
        if actual_ext != "svg":
            raise UserError(f'Expected SVG input, but detected "{actual_ext}" data instead.')
        cleaned = sanitize_svg(raw_data)

        skill_root = Path(__file__).resolve().parent.parent
        raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
        out_dir = validate_output_dir(raw_output, skill_root=skill_root)
        default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
        prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
        frame = validate_frame(_optional_str_flag(flags, "frame"))
        timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

        out_path = timestamped_output_path(
            out_dir, prefix, Path.exists, "svg", frame=frame, timestamp=timestamp
        )
        _write_exclusive_bytes(out_path, cleaned)
        print(out_path.resolve().as_posix())
    finally:
        if delete_input_file and input_path is not None and input_path.is_file():
            input_path.unlink(missing_ok=True)


def cmd_write_brief(flags, stdin=None):
    """Write a companion Markdown run brief safely with exclusive-create guards."""
    _validate_allowed_flags(
        flags, {"input-file", "output", "prefix", "timestamp", "delete-input-file"}
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = bool(flags.get("delete-input-file"))
    input_path = Path(input_file) if input_file != "-" else None

    try:
        raw_text = _read_prompt_input(input_file, stdin=stdin)
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as err:
            raise UserError(f"Brief input is not valid JSON: {err}") from None

        markdown_text = format_brief_markdown(payload, style_config=STYLE_CONFIG)

        skill_root = Path(__file__).resolve().parent.parent
        raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
        out_dir = validate_output_dir(raw_output, skill_root=skill_root)
        default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
        prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
        timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

        out_path = timestamped_output_path(
            out_dir, prefix, Path.exists, "md", timestamp=timestamp
        )
        _write_exclusive_bytes(out_path, markdown_text.encode("utf-8"))
        print(out_path.resolve().as_posix())
    finally:
        if delete_input_file and input_path is not None and input_path.is_file():
            input_path.unlink(missing_ok=True)


def _fetch_and_prepare_image(
    provider, model, prompt, size, output_format, env, cfg, quality="high"
):
    """Call provider, extract and decode/download bytes, verify format, and sanitize SVG."""
    body = call_provider(
        provider, model, prompt, size, output_format, env, cfg, quality=quality
    )
    image = extract_image(provider, body, output_format=output_format)
    if not image:
        keys = ", ".join((body or {}).keys()) or "(none)"
        raise UserError(f"{provider} returned no image data. Response keys: {keys}")

    if image.get("bytes") is not None:
        data = image["bytes"]
    elif image.get("b64"):
        raw_b64 = image["b64"]
        if not isinstance(raw_b64, str):
            raise UserError("Provider returned invalid base64 image data.")
        try:
            data = base64.b64decode(re.sub(r"\s+", "", raw_b64), validate=True)
        except (binascii.Error, ValueError) as err:
            raise UserError(f"Provider returned invalid base64 image data: {err}") from None
    else:
        data = download_image(image["url"])

    ext = detect_format(data, image.get("mediaType"))
    verify_requested_format(output_format, ext, data=data)
    if ext == "svg":
        data = sanitize_svg(data)
    return data, ext


def _parse_batch_frames(raw_text, style_config, variant=None):
    """Parse and pre-flight validate a batch-generate JSON payload before any API call."""
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as err:
        raise UserError(f"Batch input is not valid JSON: {err}") from None

    if not isinstance(payload, dict):
        raise UserError("Batch input must be a JSON object with a \"frames\" array.")

    raw_frames = payload.get("frames")
    if not isinstance(raw_frames, list) or not raw_frames:
        raise UserError("Batch input must include a non-empty \"frames\" array.")
    if len(raw_frames) > MAX_BATCH_FRAMES:
        raise UserError(
            f"Batch input exceeds maximum of {MAX_BATCH_FRAMES} frames (got {len(raw_frames)})."
        )

    total = len(raw_frames)
    frames = []
    seen_frames = set()
    for idx, item in enumerate(raw_frames, start=1):
        if not isinstance(item, dict):
            raise UserError(f"Batch frame #{idx} must be a JSON object.")
        raw_prompt = item.get("prompt")
        if not isinstance(raw_prompt, str) or not raw_prompt.strip():
            raise UserError(f"Batch frame #{idx} must include a non-empty \"prompt\" string.")
        prompt_text = raw_prompt.strip()

        raw_frame = item.get("frame")
        frame_tag = (
            validate_frame(f"{idx}of{total}")
            if raw_frame is None
            else validate_frame(raw_frame)
        )
        if frame_tag in seen_frames:
            raise UserError(f'Duplicate frame tag "{frame_tag}" in batch.')
        seen_frames.add(frame_tag)
        frames.append({"frame": frame_tag, "prompt": prompt_text})

    failures = []
    for entry in frames:
        gaps = prompt_gaps(entry["prompt"], style_config, variant=variant)
        if gaps:
            failures.append(f'  - Frame {entry["frame"]}: {"; ".join(gaps)}')
    if failures:
        listed = "\n".join(failures)
        raise UserError(
            f"Prompt does not meet style requirements for {style_config['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the failing prompt(s)."
        )
    return frames


def _resolve_max_workers(raw_value, frame_count):
    """Validate optional --max-workers (1..MAX_BATCH_WORKERS) and clamp to frame_count."""
    if raw_value is None:
        return min(DEFAULT_BATCH_WORKERS, frame_count)
    if (
        isinstance(raw_value, bool)
        or not isinstance(raw_value, str)
        or not raw_value.isascii()
        or not raw_value.isdigit()
    ):
        raise UserError(
            f'--max-workers must be an integer between 1 and {MAX_BATCH_WORKERS}, got "{raw_value}".'
        )
    parsed = int(raw_value)
    if not (1 <= parsed <= MAX_BATCH_WORKERS):
        raise UserError(
            f'--max-workers must be between 1 and {MAX_BATCH_WORKERS}, got "{raw_value}".'
        )
    return min(parsed, frame_count)


def cmd_generate(flags, env=None, stdin=None):
    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    env = env if env is not None else os.environ

    allowed_flags = {
        "prompt-file",
        "output-format",
        "provider",
        "model",
        "variant",
        "device",
        "size",
        "output",
        "prefix",
        "frame",
        "timestamp",
        "quality",
        "delete-prompt-file",
    }
    _validate_allowed_flags(flags, allowed_flags)

    prompt_file = _require_str_flag(flags, "prompt-file")
    delete_prompt_file = bool(flags.get("delete-prompt-file"))
    prompt_path = Path(prompt_file) if prompt_file != "-" else None

    try:
        prompt = _read_prompt_input(prompt_file, stdin=stdin)

        output_format = _optional_str_flag(flags, "output-format") or "png"
        mode = format_to_mode(output_format)
        variant = _optional_str_flag(flags, "variant")

        gaps = prompt_gaps(prompt, STYLE_CONFIG, variant=variant)
        if gaps:
            listed = "\n".join(f"  - {g}" for g in gaps)
            raise UserError(
                f"Prompt does not meet style requirements for {STYLE_CONFIG['name']}:\n"
                f"{listed}\nRead references/style-template.md and rebuild the prompt."
            )

        requested_provider = _optional_str_flag(flags, "provider")
        provider = resolve_provider(requested_provider, mode, env)
        requested_model = _optional_str_flag(flags, "model")
        model = resolve_model(mode, provider, requested=requested_model, env=env)

        device = resolve_device(_optional_str_flag(flags, "device"), STYLE_CONFIG)
        size = resolve_size(_optional_str_flag(flags, "size"), STYLE_CONFIG, device=device)
        quality = _optional_str_flag(flags, "quality") or "high"
        if quality not in QUALITY_MAP_OPENAI:
            choices = ", ".join(QUALITY_MAP_OPENAI)
            raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')
        frame = validate_frame(_optional_str_flag(flags, "frame"))
        timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

        skill_root = Path(__file__).resolve().parent.parent
        raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
        out_dir = validate_output_dir(raw_output, skill_root=skill_root)
        prefix = sanitize_prefix(
            _optional_str_flag(flags, "prefix") or STYLE_CONFIG.get("prefix", "visualkan")
        )

        sizing = f"aspect {size_to_aspect(size)}" if provider == "openrouter" else size
        cfg = get_models_config()
        print(
            f"Provider: {cfg['providers'][provider]['label']} (model {model}, {output_format}, {sizing})",
            file=sys.stderr,
        )

        data, ext = _fetch_and_prepare_image(
            provider, model, prompt, size, output_format, env, cfg, quality=quality
        )

        out_path = timestamped_output_path(
            out_dir, prefix, Path.exists, ext, frame=frame, timestamp=timestamp
        )
        _write_exclusive_bytes(out_path, data)
        print(out_path.resolve().as_posix())
    finally:
        if delete_prompt_file and prompt_path is not None and prompt_path.is_file():
            prompt_path.unlink(missing_ok=True)


def cmd_batch_generate(flags, env=None, stdin=None):
    """Validate a multi-frame JSON batch up front and generate frames concurrently."""
    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    env = env if env is not None else os.environ

    allowed_flags = {
        "input-file",
        "output-format",
        "provider",
        "model",
        "variant",
        "device",
        "size",
        "output",
        "prefix",
        "timestamp",
        "quality",
        "max-workers",
        "delete-input-file",
    }
    _validate_allowed_flags(flags, allowed_flags)

    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = bool(flags.get("delete-input-file"))
    input_path = Path(input_file) if input_file != "-" else None

    try:
        raw_text = _read_prompt_input(input_file, stdin=stdin)

        output_format = _optional_str_flag(flags, "output-format") or "png"
        mode = format_to_mode(output_format)
        variant = _optional_str_flag(flags, "variant")
        frames = _parse_batch_frames(raw_text, STYLE_CONFIG, variant=variant)

        requested_provider = _optional_str_flag(flags, "provider")
        provider = resolve_provider(requested_provider, mode, env)
        requested_model = _optional_str_flag(flags, "model")
        model = resolve_model(mode, provider, requested=requested_model, env=env)

        device = resolve_device(_optional_str_flag(flags, "device"), STYLE_CONFIG)
        size = resolve_size(_optional_str_flag(flags, "size"), STYLE_CONFIG, device=device)
        quality = _optional_str_flag(flags, "quality") or "high"
        if quality not in QUALITY_MAP_OPENAI:
            choices = ", ".join(QUALITY_MAP_OPENAI)
            raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')

        timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp")) or datetime.now().strftime(
            TIMESTAMP_FORMAT
        )
        skill_root = Path(__file__).resolve().parent.parent
        raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
        out_dir = validate_output_dir(raw_output, skill_root=skill_root)
        prefix = sanitize_prefix(
            _optional_str_flag(flags, "prefix") or STYLE_CONFIG.get("prefix", "visualkan")
        )
        max_workers = _resolve_max_workers(flags.get("max-workers"), len(frames))

        sizing = f"aspect {size_to_aspect(size)}" if provider == "openrouter" else size
        cfg = get_models_config()
        print(
            f"Provider: {cfg['providers'][provider]['label']} (model {model}, {output_format}, "
            f"{sizing}, batch {len(frames)} frames, {max_workers} workers)",
            file=sys.stderr,
        )

        write_lock = threading.Lock()

        def _run_one(item):
            try:
                data, ext = _fetch_and_prepare_image(
                    provider, model, item["prompt"], size, output_format, env, cfg, quality=quality
                )
                with write_lock:
                    out_path = timestamped_output_path(
                        out_dir, prefix, Path.exists, ext, frame=item["frame"], timestamp=timestamp
                    )
                    _write_exclusive_bytes(out_path, data)
                return {
                    "frame": item["frame"],
                    "status": "ok",
                    "path": out_path.resolve().as_posix(),
                }
            except UserError as err:
                return {
                    "frame": item["frame"],
                    "status": "error",
                    "error": str(err),
                }

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_run_one, item) for item in frames]
            results = [future.result() for future in futures]

        for res in results:
            if res["status"] == "ok":
                print(res["path"])

        errors = [res for res in results if res["status"] == "error"]
        if errors:
            ok_count = len(results) - len(errors)
            failed_lines = "\n".join(
                f"  - Frame {res['frame']}: {res['error']}" for res in errors
            )
            raise UserError(
                f"Batch generation had failures ({ok_count}/{len(results)} succeeded; "
                f"--timestamp {timestamp}):\n{failed_lines}\n"
                f"Saved frames remain on disk; retry only the failed frame(s) with --timestamp {timestamp}."
            )
    finally:
        if delete_input_file and input_path is not None and input_path.is_file():
            input_path.unlink(missing_ok=True)


RUNTIME_USAGE = """visualkan runtime

  python3 <this file> status [--mode standard|vector|gif|vector-gif]
  python3 <this file> discover-openrouter [--mode standard]
  python3 <this file> validate-prompt --prompt-file PATH|- [--variant NAME]
  python3 <this file> sanitize-svg --input-file PATH|- [--output DIR] [--prefix NAME] [--frame TAG] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file]
  python3 <this file> write-brief --input-file PATH|- [--output DIR] [--prefix NAME] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file]
  python3 <this file> generate --prompt-file PATH|- [--timestamp YYYYMMDD_HHMMSS] [options]
  python3 <this file> batch-generate --input-file PATH|- [--timestamp YYYYMMDD_HHMMSS] [--max-workers N] [options]
"""


def main(argv):
    flags, positional = parse_args(argv)
    command = positional[0] if positional else None
    if command == "status":
        cmd_status(flags)
    elif command == "discover-openrouter":
        cmd_discover_openrouter(flags)
    elif command == "validate-prompt":
        cmd_validate_prompt(flags)
    elif command == "sanitize-svg":
        cmd_sanitize_svg(flags)
    elif command == "write-brief":
        cmd_write_brief(flags)
    elif command == "generate":
        cmd_generate(flags)
    elif command == "batch-generate":
        cmd_batch_generate(flags)
    elif command in (None, "help"):
        print(RUNTIME_USAGE)
    else:
        raise UserError(f'Unknown command "{command}".\n\n{RUNTIME_USAGE}')


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except UserError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
