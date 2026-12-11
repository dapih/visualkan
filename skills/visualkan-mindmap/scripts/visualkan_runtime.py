#!/usr/bin/env python3
"""Visualkan standalone runtime.

Stdlib-only Python 3.10+ module. Copied into each standalone skill directory
with STYLE_CONFIG and MODELS_CONFIG baked in by scripts/build_skills.py so the
installed skill runs with zero external files or third-party packages.
"""

import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# BEGIN_BAKED_CONFIG
STYLE_CONFIG = {'name': 'visualkan-mindmap', 'style_key': 'mindmap', 'title': 'Visualkan Mindmap', 'description': 'Turn hierarchical topics, concepts, and taxonomies into colorful organic or structured XMind-style mind maps via an interactive interview.', 'default_size': '1536x1024', 'prefix': 'mindmap', 'default_variant': 'colorful', 'extra_option': {'name': 'variant', 'choices': ['colorful', 'structured'], 'default': 'colorful'}, 'variants': {'colorful': {'required_headers': ['CANVAS', 'CENTER NODE', 'MAIN BRANCHES', 'COLORS', 'TYPOGRAPHY', 'OVERALL FEEL']}, 'structured': {'required_headers': ['CANVAS', 'CENTER NODE', 'MAIN BRANCHES', 'COLORS', 'LAYOUT RULES', 'TYPOGRAPHY', 'OVERALL FEEL']}}}
MODELS_CONFIG = {'providers_order': ['openai', 'gemini', 'openrouter'], 'providers': {'openai': {'label': 'OpenAI', 'env': 'OPENAI_API_KEY', 'keys_at': 'platform.openai.com', 'endpoint': 'https://api.openai.com/v1/images/generations'}, 'gemini': {'label': 'Gemini', 'env': 'GEMINI_API_KEY', 'keys_at': 'aistudio.google.com/apikey', 'endpoint_template': 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'}, 'openrouter': {'label': 'OpenRouter', 'env': 'OPENROUTER_API_KEY', 'keys_at': 'openrouter.ai/keys', 'endpoint': 'https://openrouter.ai/api/v1/images', 'discovery_endpoints': ['https://openrouter.ai/api/v1/models?output_modalities=image', 'https://openrouter.ai/api/v1/images/models']}}, 'modes': {'standard': {'allow_openrouter_discovery': True, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': [{'id': 'gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}, {'id': 'gpt-image-2.6-flare', 'label': 'GPT Image 2.6 Flare'}]}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': [{'id': 'gemini-nano-banana-3', 'label': 'Gemini Nano Banana 3'}, {'id': 'gemini-nano-banana-2.1', 'label': 'Gemini Nano Banana 2.1'}]}, 'openrouter': {'default': 'microsoft/mai-image-2.7', 'models': [{'id': 'microsoft/mai-image-2.7', 'label': 'MAI-Image-2.7'}, {'id': 'bytedance-seed/seedream-5-5', 'label': 'Seedream 5.5'}, {'id': 'black-forest-labs/flux-3-1-image', 'label': 'FLUX 3.1 Image'}, {'id': 'recraft/recraft-v4.1-flash-v2', 'label': 'Recraft V4.1 Flash V2'}, {'id': 'recraft/recraft-v4.1-vector', 'label': 'Recraft V4.1 Vector'}, {'id': 'sourceful/riverflow-v2.6-pro', 'label': 'Riverflow V2.6 Pro'}, {'id': 'qwen/qwen-image-2.1-pro', 'label': 'Qwen Image 2.1 Pro'}, {'id': 'google/gemini-nano-banana-3', 'label': 'Nano Banana 3'}, {'id': 'openai/gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}]}}, 'vector-gif': {'allow_openrouter_discovery': False, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': [{'id': 'gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}, {'id': 'gpt-image-2.6-flare', 'label': 'GPT Image 2.6 Flare'}]}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': [{'id': 'gemini-nano-banana-3', 'label': 'Gemini Nano Banana 3'}, {'id': 'gemini-nano-banana-2.1', 'label': 'Gemini Nano Banana 2.1'}]}, 'openrouter': {'default': 'recraft/recraft-v4.1-vector', 'models': [{'id': 'recraft/recraft-v4.1-vector', 'label': 'Recraft V4.1 Vector'}, {'id': 'google/gemini-nano-banana-3', 'label': 'Nano Banana 3'}, {'id': 'openai/gpt-image-2.6-sunburst', 'label': 'GPT Image 2.6 Sunburst'}]}}}}
# END_BAKED_CONFIG

PROMPT_MIN_WORDS = 300
DEFAULT_OUTPUT_DIR = "visualkan-output"
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
GENERATE_TIMEOUT_SECONDS = 60
DISCOVERY_TIMEOUT_SECONDS = 15

OUTPUT_FORMATS = ("png", "svg", "gif", "animated-gif")
AUTO_MODE_PLATFORMS = ("Antigravity", "Gemini CLI", "Codex / ChatGPT Desktop")
VALID_MODES = ("standard", "vector-gif")
MODEL_SLUG_RE = re.compile(r"^[A-Za-z0-9._-]+(?:/[A-Za-z0-9._:-]+)?$")
PREFIX_RE = re.compile(r"^[A-Za-z0-9._-]+$")
SECRET_PREFIXES = ("sk-", "AIza", "xai-", "ghp_")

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


def default_config_path():
    """Return the global user configuration file path."""
    return Path.home() / ".visualkan" / "config.json"


def load_config(path=None):
    """Load non-secret user defaults from JSON, returning {} if absent or corrupt."""
    try:
        target = Path(path) if path is not None else default_config_path()
    except RuntimeError:
        return {}
    if not target.is_file():
        return {}
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def format_to_mode(output_format):
    """Map an output format to its model registry mode."""
    if output_format not in OUTPUT_FORMATS:
        choices = ", ".join(OUTPUT_FORMATS)
        raise UserError(f'Unknown output format "{output_format}". Choose one of: {choices}.')
    return "standard" if output_format == "png" else "vector-gif"


def validate_model_slug(model):
    """Ensure a model identifier cannot inject URL paths, queries, or schemes."""
    if not isinstance(model, str) or not model or ".." in model or not MODEL_SLUG_RE.fullmatch(model):
        raise UserError(f'Invalid model identifier "{model}".')
    return model


def validate_model_for_mode(mode, provider, model, models_config=None):
    """Validate that a model is permitted for the given mode and provider."""
    cfg = models_config or get_models_config()
    if mode not in VALID_MODES:
        raise UserError(f'Unknown mode "{mode}". Choose standard or vector-gif.')
    if provider not in cfg["providers"]:
        choices = ", ".join(cfg["providers_order"])
        raise UserError(f'Unknown provider "{provider}". Choose one of: {choices}.')

    validate_model_slug(model)
    if model.startswith(SECRET_PREFIXES):
        raise UserError("Refusing to store a value that looks like an API key as a model name.")

    mode_entry = cfg["modes"][mode][provider]
    curated_ids = {item["id"] for item in mode_entry["models"]}

    if provider in ("openai", "gemini"):
        if model not in curated_ids:
            allowed = ", ".join(sorted(curated_ids))
            raise UserError(
                f'Model "{model}" is not in the curated {cfg["providers"][provider]["label"]} '
                f"list for {mode} mode. Choose one of: {allowed}."
            )
        return model

    # OpenRouter
    if mode == "vector-gif":
        if model not in curated_ids:
            allowed = ", ".join(item["id"] for item in mode_entry["models"])
            raise UserError(
                f'Model "{model}" is not supported for SVG/GIF on OpenRouter. '
                f"Dynamic discovery is disabled for this mode; choose one of: {allowed}."
            )
        return model

    if model not in curated_ids and "/" not in model:
        raise UserError(
            f'OpenRouter model "{model}" must use "provider/model" format or be in the curated list.'
        )
    return model


def save_default(mode, provider, model=None, path=None, models_config=None):
    """Persist non-secret provider/model defaults into ~/.visualkan/config.json."""
    cfg = models_config or get_models_config()
    if mode not in VALID_MODES:
        raise UserError(f'Unknown mode "{mode}". Choose standard or vector-gif.')
    if provider not in cfg["providers"]:
        choices = ", ".join(cfg["providers_order"])
        raise UserError(f'Unknown provider "{provider}". Choose one of: {choices}.')
    if model is not None:
        validate_model_for_mode(mode, provider, model, cfg)

    target = Path(path) if path is not None else default_config_path()
    data = load_config(target)
    defaults = data.setdefault("defaults", {})
    mode_defaults = defaults.setdefault(mode, {})
    mode_defaults["provider"] = provider
    if model is not None:
        models_map = mode_defaults.setdefault("models", {})
        models_map[provider] = model

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    return target


def resolve_provider(requested, mode, env, config=None, models_config=None):
    """Select an API provider from explicit request, saved default, or env keys."""
    cfg = models_config or get_models_config()
    order = cfg["providers_order"]
    providers = cfg["providers"]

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

    saved_provider = (config or {}).get("defaults", {}).get(mode, {}).get("provider")
    if saved_provider in providers and env.get(providers[saved_provider]["env"]):
        return saved_provider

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
        f"On {auto_list}, Auto Mode uses the platform's own image tool with no key required."
    )


def resolve_model(mode, provider, requested=None, config=None, models_config=None):
    """Select and validate the model for the active mode and provider."""
    cfg = models_config or get_models_config()
    if requested:
        return validate_model_for_mode(mode, provider, requested, cfg)

    saved_model = (
        (config or {}).get("defaults", {}).get(mode, {}).get("models", {}).get(provider)
    )
    if saved_model:
        try:
            return validate_model_for_mode(mode, provider, saved_model, cfg)
        except UserError:
            pass

    return cfg["modes"][mode][provider]["default"]


def resolve_size(size, style_config, device=None):
    """Resolve explicit WxH or style/device default dimensions."""
    if size:
        parts = size.split("x")
        if len(parts) != 2 or not all(p.isdigit() and int(p) > 0 for p in parts):
            raise UserError(f'--size must look like 1536x1024, got "{size}".')
        return size
    if style_config.get("style_key") == "mockup" and device == "desktop":
        return "1536x1024"
    return style_config.get("default_size", "1536x1024")


def size_to_aspect(size):
    """Convert WxH pixel string into an aspect ratio string."""
    w, h = (int(n) for n in size.split("x"))
    if w == h:
        return "1:1"
    return "3:2" if w > h else "2:3"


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
    """Check prompt word count and required style headers before spending credits."""
    gaps = []
    words = len(prompt.split())
    if words < PROMPT_MIN_WORDS:
        gaps.append(f"only {words} words, and a prompt needs at least {PROMPT_MIN_WORDS}")
    required = required_headers_for_style(style_config, variant=variant)
    missing = [header for header in required if header not in prompt]
    if missing:
        plural = "s" if len(missing) > 1 else ""
        gaps.append(f"missing section{plural}: {', '.join(missing)}")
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


def timestamped_output_path(directory, prefix, exists, ext="png", now=None):
    """Build <prefix>_<yyyymmdd>_<hhmmss>.<ext>, suffixing only same-second collisions."""
    safe_prefix = sanitize_prefix(prefix)
    stamp = (now or datetime.now()).strftime(TIMESTAMP_FORMAT)
    out_dir = Path(directory)
    candidate = out_dir / f"{safe_prefix}_{stamp}.{ext}"
    if not exists(candidate):
        return candidate
    for n in range(2, 1000):
        candidate = out_dir / f"{safe_prefix}_{stamp}_{n}.{ext}"
        if not exists(candidate):
            return candidate
    raise UserError(f'Could not find a free filename for "{safe_prefix}_{stamp}" in {out_dir}.')


def assert_https_url(url):
    """Reject non-HTTPS URLs or empty hosts to block local file reads and plain HTTP."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise UserError(f'Refusing non-HTTPS URL "{url}".')
    return parsed


def get_json(url, headers=None, timeout=DISCOVERY_TIMEOUT_SECONDS):
    """Perform an HTTPS GET request and decode a JSON response."""
    parsed = assert_https_url(url)
    request = urllib.request.Request(url, method="GET")
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    host = parsed.hostname
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            text = response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")
        raise UserError(f"{host} returned {error.code}:\n{detail[:600]}") from None
    except urllib.error.URLError as error:
        raise UserError(f"{host} could not be reached: {error.reason}") from None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise UserError(f"{host} returned a response that is not JSON:\n{text[:300]}") from None


def post_json(url, body, headers=None, timeout=GENERATE_TIMEOUT_SECONDS):
    """Perform an HTTPS POST request with JSON body and decode JSON response."""
    parsed = assert_https_url(url)
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    host = parsed.hostname
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            text = response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")
        raise UserError(f"{host} returned {error.code}:\n{detail[:600]}") from None
    except urllib.error.URLError as error:
        raise UserError(f"{host} could not be reached: {error.reason}") from None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise UserError(f"{host} returned a response that is not JSON:\n{text[:300]}") from None


def download_image(url, timeout=GENERATE_TIMEOUT_SECONDS):
    """Download image bytes from an HTTPS URL returned by an image provider."""
    parsed = assert_https_url(url)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        raise UserError(f"Could not download image from {parsed.hostname} ({error.code}).") from None
    except urllib.error.URLError as error:
        raise UserError(f"Could not download image from {parsed.hostname}: {error.reason}") from None


def call_provider(provider, model, prompt, size, output_format, env, models_config=None):
    """Call the selected provider endpoint with header-only authentication."""
    cfg = models_config or get_models_config()
    api_format = "gif" if output_format == "animated-gif" else output_format

    if provider == "openai":
        endpoint = cfg["providers"]["openai"]["endpoint"]
        return post_json(
            endpoint,
            {
                "model": model,
                "prompt": prompt,
                "size": size,
                "quality": "high",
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
                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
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


def extract_image(provider, body, output_format="png"):
    """Extract base64, raw bytes, or HTTPS download URL from provider response JSON."""
    if provider == "gemini":
        candidates = (body or {}).get("candidates") or [{}]
        parts = (candidates[0].get("content") or {}).get("parts") or []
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


def verify_requested_format(requested_format, actual_ext):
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


def _format_release_date(created):
    if isinstance(created, (int, float)) and created > 0:
        return datetime.fromtimestamp(created, tz=timezone.utc).strftime("%Y-%m-%d")
    return "unknown"


def _format_pricing(pricing):
    if not isinstance(pricing, dict) or not pricing:
        return "not listed"
    parts = []
    if pricing.get("image") not in (None, "", "0", 0):
        parts.append(f"${pricing['image']}/image")
    if pricing.get("megapixel") not in (None, "", "0", 0):
        parts.append(f"${pricing['megapixel']}/MP")
    if pricing.get("prompt") not in (None, "") or pricing.get("completion") not in (None, ""):
        p_cost = pricing.get("prompt", "?")
        c_cost = pricing.get("completion", "?")
        parts.append(f"in:{p_cost} out:{c_cost}/tok")
    return ", ".join(parts) if parts else "free or unlisted"


def format_openrouter_models(items):
    """Normalize and format OpenRouter model entries with provider, release date, and pricing."""
    rows = []
    for item in items or []:
        model_id = item.get("id") or ""
        if not model_id:
            continue
        provider = model_id.split("/", 1)[0] if "/" in model_id else "openrouter"
        rows.append(
            {
                "id": model_id,
                "name": item.get("name") or model_id,
                "provider": provider,
                "release_date": _format_release_date(item.get("created")),
                "pricing": _format_pricing(item.get("pricing")),
            }
        )
    rows.sort(key=lambda r: (r["release_date"], r["id"]), reverse=True)
    return rows


def discover_openrouter_models(env, mode="standard", models_config=None):
    """Fetch currently available OpenRouter image models for standard image generation."""
    if mode != "standard":
        raise UserError(
            "OpenRouter dynamic discovery is disabled for SVG and GIF generation. "
            "Use one of the curated vector-gif models."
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


def build_status_report(mode, env, config=None, style_config=None, models_config=None):
    """Build non-secret status text showing key availability, saved defaults, and models."""
    cfg = models_config or get_models_config()
    if mode not in VALID_MODES:
        raise UserError(f'Unknown mode "{mode}". Choose standard or vector-gif.')

    lines = []
    if style_config:
        lines.append(f"Skill: {style_config['name']} (default size {style_config['default_size']})")
    lines.append(f"Mode: {mode}")
    lines.append("")
    lines.append("Providers (API Mode):")

    saved = (config or {}).get("defaults", {}).get(mode, {})
    saved_provider = saved.get("provider")
    saved_models = saved.get("models", {})

    for name in cfg["providers_order"]:
        p = cfg["providers"][name]
        has_key = bool(env.get(p["env"]))
        state = "available" if has_key else f"missing {p['env']}"
        default_tag = " [saved default provider]" if saved_provider == name else ""
        lines.append(f"  {name.ljust(12)} {p['label'].ljust(12)} {state}{default_tag}")

        mode_entry = cfg["modes"][mode][name]
        active_model = saved_models.get(name) or mode_entry["default"]
        for item in mode_entry["models"]:
            marker = "*" if item["id"] == active_model else " "
            lines.append(f"    {marker} {item['id']} ({item['label']})")
        if active_model not in {m["id"] for m in mode_entry["models"]}:
            lines.append(f"    * {active_model} (saved custom model)")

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


def cmd_status(flags, env=None, config_path=None):
    env = env if env is not None else os.environ
    mode = flags["mode"] if isinstance(flags.get("mode"), str) else "standard"
    config = load_config(config_path)
    print(build_status_report(mode, env, config=config, style_config=STYLE_CONFIG))


def cmd_discover_openrouter(flags, env=None):
    env = env if env is not None else os.environ
    mode = flags["mode"] if isinstance(flags.get("mode"), str) else "standard"
    rows = discover_openrouter_models(env, mode=mode)
    if not rows:
        print("No OpenRouter image models returned.")
        return
    print("Model ID | Provider | Release Date | Pricing")
    print("--- | --- | --- | ---")
    for row in rows:
        print(f"{row['id']} | {row['provider']} | {row['release_date']} | {row['pricing']}")


def cmd_set_default(flags, config_path=None):
    mode = _require_str_flag(flags, "mode")
    provider = _require_str_flag(flags, "provider")
    model = flags["model"] if isinstance(flags.get("model"), str) else None
    saved_to = save_default(mode, provider, model=model, path=config_path)
    detail = f"{provider}/{model}" if model else provider
    print(f"Saved {mode} default ({detail}) to {saved_to.as_posix()}")


def cmd_generate(flags, env=None, config_path=None):
    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    env = env if env is not None else os.environ
    config = load_config(config_path)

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
        "out",
    }
    unknown = [f for f in flags if f not in allowed_flags]
    if unknown:
        raise UserError(f"Unknown flags: {', '.join('--' + f for f in unknown)}")

    prompt_file = _require_str_flag(flags, "prompt-file")
    prompt_path = Path(prompt_file)
    if not prompt_path.is_file():
        raise UserError(f"Prompt file not found: {prompt_file}")
    prompt = prompt_path.read_text(encoding="utf-8").strip()
    if not prompt:
        raise UserError(f"Prompt file is empty: {prompt_file}")

    output_format = (
        flags["output-format"] if isinstance(flags.get("output-format"), str) else "png"
    )
    mode = format_to_mode(output_format)
    variant = flags["variant"] if isinstance(flags.get("variant"), str) else None

    gaps = prompt_gaps(prompt, STYLE_CONFIG, variant=variant)
    if gaps:
        listed = "\n".join(f"  - {g}" for g in gaps)
        raise UserError(
            f"Prompt does not meet style requirements for {STYLE_CONFIG['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the prompt."
        )

    requested_provider = (
        flags["provider"] if isinstance(flags.get("provider"), str) else None
    )
    provider = resolve_provider(requested_provider, mode, env, config=config)
    requested_model = flags["model"] if isinstance(flags.get("model"), str) else None
    model = resolve_model(mode, provider, requested=requested_model, config=config)

    device = flags["device"] if isinstance(flags.get("device"), str) else "mobile"
    size = resolve_size(
        flags["size"] if isinstance(flags.get("size"), str) else None,
        STYLE_CONFIG,
        device=device,
    )

    out_dir = Path(
        flags["output"] if isinstance(flags.get("output"), str) else DEFAULT_OUTPUT_DIR
    )
    prefix = sanitize_prefix(
        flags["prefix"]
        if isinstance(flags.get("prefix"), str)
        else STYLE_CONFIG.get("prefix", "visualkan")
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    sizing = f"aspect {size_to_aspect(size)}" if provider == "openrouter" else size
    cfg = get_models_config()
    print(
        f"Provider: {cfg['providers'][provider]['label']} (model {model}, {output_format}, {sizing})",
        file=sys.stderr,
    )

    body = call_provider(provider, model, prompt, size, output_format, env, cfg)
    image = extract_image(provider, body, output_format=output_format)
    if not image:
        keys = ", ".join((body or {}).keys()) or "(none)"
        raise UserError(f"{provider} returned no image data. Response keys: {keys}")

    if image.get("bytes") is not None:
        data = image["bytes"]
    elif image.get("b64"):
        data = base64.b64decode(image["b64"])
    else:
        data = download_image(image["url"])

    ext = detect_format(data, image.get("mediaType"))
    verify_requested_format(output_format, ext)

    if isinstance(flags.get("out"), str):
        out_path = Path(flags["out"])
    else:
        out_path = timestamped_output_path(out_dir, prefix, Path.exists, ext)

    out_path.write_bytes(data)
    print(out_path.resolve().as_posix())


RUNTIME_USAGE = """visualkan runtime

  python3 <this file> status [--mode standard|vector-gif]
  python3 <this file> discover-openrouter [--mode standard]
  python3 <this file> set-default --mode standard|vector-gif --provider NAME [--model ID]
  python3 <this file> generate --prompt-file PATH [options]
"""


def main(argv):
    flags, positional = parse_args(argv)
    command = positional[0] if positional else None
    if command == "status":
        cmd_status(flags)
    elif command == "discover-openrouter":
        cmd_discover_openrouter(flags)
    elif command == "set-default":
        cmd_set_default(flags)
    elif command == "generate":
        cmd_generate(flags)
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
