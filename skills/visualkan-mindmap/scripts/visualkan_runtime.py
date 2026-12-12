#!/usr/bin/env python3
"""Visualkan standalone runtime.

Stdlib-only Python 3.10+ module. Copied into each standalone skill directory
with STYLE_CONFIG and MODELS_CONFIG baked in by scripts/build_skills.py so the
installed skill runs with zero external files or third-party packages.
"""

import base64
import ipaddress
import json
import os
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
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
MAX_JSON_BYTES = 10 * 1024 * 1024
MAX_IMAGE_BYTES = 50 * 1024 * 1024
MAX_IMAGE_REDIRECTS = 3

OUTPUT_FORMATS = ("png", "svg", "gif", "animated-gif")
AUTO_MODE_PLATFORMS = ("Antigravity", "Gemini CLI", "Codex / ChatGPT Desktop")
VALID_MODES = ("standard", "vector-gif")
MODE_ENV_VARS = {
    "standard": {
        "provider": "VISUALKAN_STANDARD_PROVIDER",
        "model": "VISUALKAN_STANDARD_MODEL",
    },
    "vector-gif": {
        "provider": "VISUALKAN_VECTOR_GIF_PROVIDER",
        "model": "VISUALKAN_VECTOR_GIF_MODEL",
    },
}

MODEL_SLUG_RE = re.compile(r"^[A-Za-z0-9._-]+(?:/[A-Za-z0-9._:-]+)?$")
PREFIX_RE = re.compile(r"^[A-Za-z0-9._-]+$")
PRICING_NUM_RE = re.compile(r"^\d+(?:\.\d+)?(?:[eE][+-]?\d+)?$")
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CTRL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")

BLOCKED_SVG_TAGS = {"script", "foreignobject", "iframe", "object", "embed", "applet"}
UNSAFE_URI_PREFIXES = ("javascript:", "vbscript:", "data:text/html")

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


def resolve_provider(requested, mode, env, models_config=None):
    """Select an API provider from explicit request, mode env var, or key order."""
    cfg = models_config or get_models_config()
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
        f"In {auto_list}, Auto Mode uses the AI assistant's own image tool with no key required."
    )


def resolve_model(mode, provider, requested=None, env=None, models_config=None):
    """Select and validate the model for the active mode and provider."""
    cfg = models_config or get_models_config()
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

    _clean_element(root)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    return ET.tostring(root, encoding="utf-8")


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
    """Validate and sanitize OpenRouter model entries before displaying to agent context."""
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


def build_status_report(mode, env, style_config=None, models_config=None):
    """Build non-secret status text showing key availability, env defaults, and models."""
    cfg = models_config or get_models_config()
    if mode not in VALID_MODES:
        raise UserError(f'Unknown mode "{mode}". Choose standard or vector-gif.')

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


def cmd_status(flags, env=None):
    env = env if env is not None else os.environ
    mode = flags["mode"] if isinstance(flags.get("mode"), str) else "standard"
    print(build_status_report(mode, env, style_config=STYLE_CONFIG))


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


def cmd_generate(flags, env=None):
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
    provider = resolve_provider(requested_provider, mode, env)
    requested_model = flags["model"] if isinstance(flags.get("model"), str) else None
    model = resolve_model(mode, provider, requested=requested_model, env=env)

    device = flags["device"] if isinstance(flags.get("device"), str) else "mobile"
    size = resolve_size(
        flags["size"] if isinstance(flags.get("size"), str) else None,
        STYLE_CONFIG,
        device=device,
    )

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = (
        flags["output"] if isinstance(flags.get("output"), str) else DEFAULT_OUTPUT_DIR
    )
    out_dir = validate_output_dir(raw_output, skill_root=skill_root)
    prefix = sanitize_prefix(
        flags["prefix"]
        if isinstance(flags.get("prefix"), str)
        else STYLE_CONFIG.get("prefix", "visualkan")
    )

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
    if ext == "svg":
        data = sanitize_svg(data)

    out_path = timestamped_output_path(out_dir, prefix, Path.exists, ext)
    if out_path.is_symlink():
        raise UserError(f'Refusing symlinked output file "{out_path}".')
    with open(out_path, "xb") as fh:
        fh.write(data)

    print(out_path.resolve().as_posix())


RUNTIME_USAGE = """visualkan runtime

  python3 <this file> status [--mode standard|vector-gif]
  python3 <this file> discover-openrouter [--mode standard]
  python3 <this file> generate --prompt-file PATH [options]
"""


def main(argv):
    flags, positional = parse_args(argv)
    command = positional[0] if positional else None
    if command == "status":
        cmd_status(flags)
    elif command == "discover-openrouter":
        cmd_discover_openrouter(flags)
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
