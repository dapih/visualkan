#!/usr/bin/env python3
"""Visualkan standalone runtime.

Assembled from src/shared/runtime_src/ by scripts/build_skills.py. Do not edit directly.
Stdlib-only Python 3.11+ module. Copied into each standalone skill directory
with STYLE_CONFIG, MODELS_CONFIG, and THEME_PRESETS baked in so the installed
skill runs with zero external files or third-party packages.
"""

import os
import re
import sys
import threading
from typing import Any

# --- constants.py ---

# BEGIN_BAKED_CONFIG
STYLE_CONFIG = {'name': 'visualkan-infographic', 'style_key': 'infographic', 'title': 'Visualkan Infographic', 'description': 'Turn text-heavy content, processes, and comparisons into structured editorial infographics via an interactive interview.', 'default_size': '1024x1536', 'default_density': 'moderate', 'multi_frame_mode': 'progressive-build', 'prefix': 'infographic', 'extra_options': [{'name': 'layout', 'choices': ['numbered-steps', 'comparison', 'timeline', 'summary-cards', 'bento-grid', 'comparison-matrix', 'hierarchical-layers', 'funnel', 'circular-flow', 'dense-modules'], 'default': 'numbered-steps'}, {'name': 'visual_style', 'choices': ['editorial-clean', 'craft-handmade', 'morandi-journal', 'blueprint-tech', 'bold-graphic', 'aged-academia', 'ikea-manual', 'retro-grid', 'custom'], 'default': 'editorial-clean'}, {'name': 'theme', 'choices': ['light', 'dark'], 'default': 'light'}], 'required_headers': ['CANVAS', 'HEADER', 'COLOR PALETTE', 'LAYOUT', 'SECTIONS|NUMBERED SECTIONS', 'FLOW AND CONNECTIONS', 'TYPOGRAPHY', 'OVERALL FEEL'], 'known_headers': ['CANVAS', 'HEADER', 'COLOR PALETTE', 'LAYOUT', 'SECTIONS', 'NUMBERED SECTIONS', 'FLOW AND CONNECTIONS', 'TYPOGRAPHY', 'OVERALL FEEL', 'ICONS AND ILLUSTRATIONS', 'DATA CALLOUTS', 'FOOTER']}
MODELS_CONFIG = {'schema_version': 2, 'providers_order': ['openai', 'gemini', 'openrouter'], 'providers': {'openai': {'label': 'OpenAI', 'env': 'OPENAI_API_KEY', 'keys_at': 'platform.openai.com', 'url_template': 'https://api.openai.com/v1/images/generations', 'edits_url_template': 'https://api.openai.com/v1/images/edits'}, 'gemini': {'label': 'Gemini', 'env': 'GEMINI_API_KEY', 'keys_at': 'aistudio.google.com/apikey', 'url_template': 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'}, 'openrouter': {'label': 'OpenRouter', 'env': 'OPENROUTER_API_KEY', 'keys_at': 'openrouter.ai/keys', 'url_template': 'https://openrouter.ai/api/v1/images', 'discovery_endpoints': ['https://openrouter.ai/api/v1/models?output_modalities=image', 'https://openrouter.ai/api/v1/images/models']}}, 'catalog': {'gpt-image-2.6-sunburst': {'label': 'GPT Image 2.6 Sunburst', 'provider': 'openai', 'formats': ['png', 'svg'], 'quality_tiers': ['draft', 'standard', 'high'], 'supports_ref': True, 'max_refs': 16, 'cost_tier': 'medium', 'billing_unit': 'per_token', 'est_usd_1k_range': '~$0.04-0.12', 'strength_tag': 'sharp text and structured layouts', 'weakness_tag': 'slower at high quality', 'as_of': '2026-12-20'}, 'gpt-image-2.6-flare': {'label': 'GPT Image 2.6 Flare', 'provider': 'openai', 'formats': ['png', 'svg'], 'quality_tiers': ['draft', 'standard', 'high'], 'supports_ref': True, 'max_refs': 16, 'cost_tier': 'low', 'billing_unit': 'per_token', 'est_usd_1k_range': '~$0.02-0.06', 'strength_tag': 'fast drafts and quick iteration', 'weakness_tag': 'less dense label precision', 'as_of': '2026-12-20'}, 'gemini-nano-banana-3': {'label': 'Gemini Nano Banana 3', 'provider': 'gemini', 'formats': ['png', 'svg'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 14, 'timeout_seconds': 300, 'cost_tier': 'medium', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.04-0.10', 'strength_tag': 'strong reasoning and diagram fidelity', 'weakness_tag': 'no quality tier flag', 'as_of': '2026-12-20'}, 'gemini-nano-banana-2.1': {'label': 'Gemini Nano Banana 2.1', 'provider': 'gemini', 'formats': ['png'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 14, 'cost_tier': 'low', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.02-0.05', 'strength_tag': 'fast raster generation', 'weakness_tag': 'png only, older text rendering', 'as_of': '2026-12-20'}, 'bytedance-seed/seedream-5-5': {'label': 'Seedream 5.5', 'provider': 'openrouter', 'formats': ['png'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 10, 'cost_tier': 'low', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.02-0.04', 'strength_tag': 'balanced editorial polish and cost', 'weakness_tag': 'raster png only, no quality flag', 'as_of': '2026-12-20'}, 'black-forest-labs/flux-3-1-image': {'label': 'FLUX 3.1 Image', 'provider': 'openrouter', 'formats': ['png'], 'quality_tiers': ['draft', 'high'], 'supports_ref': True, 'max_refs': 10, 'cost_tier': 'medium', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.01-0.05', 'strength_tag': 'clean lighting and visual depth', 'weakness_tag': 'low/high quality only, weaker tiny text', 'as_of': '2026-12-20'}, 'recraft/recraft-v4.1-flash-v2': {'label': 'Recraft V4.1 Flash V2', 'provider': 'openrouter', 'formats': ['png'], 'quality_tiers': [], 'supports_ref': False, 'max_refs': 0, 'cost_tier': 'low', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.007', 'strength_tag': 'fast flat graphic design', 'weakness_tag': 'raster only, no quality flag', 'as_of': '2026-12-20'}, 'recraft/recraft-v4.1-vector': {'label': 'Recraft V4.1 Vector', 'provider': 'openrouter', 'formats': ['png', 'svg'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 1, 'cost_tier': 'medium', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.08', 'strength_tag': 'native clean SVG vector paths', 'weakness_tag': 'avoid photorealistic textures', 'as_of': '2026-12-20'}, 'sourceful/riverflow-v2.6-pro': {'label': 'Riverflow V2.6 Pro', 'provider': 'openrouter', 'formats': ['png'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 10, 'timeout_seconds': 300, 'cost_tier': 'high', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.13-0.17', 'strength_tag': 'high-detail typography and composition', 'weakness_tag': 'higher latency and cost, no quality flag', 'as_of': '2026-12-20'}, 'qwen/qwen-image-2.1-pro': {'label': 'Qwen Image 2.1 Pro', 'provider': 'openrouter', 'formats': ['png'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 10, 'cost_tier': 'low', 'billing_unit': 'per_image', 'est_usd_1k_range': '~$0.04-0.05', 'strength_tag': 'strong multilingual label rendering', 'weakness_tag': 'raster png only, no quality flag', 'as_of': '2026-12-20'}, 'google/gemini-nano-banana-3': {'label': 'Nano Banana 3', 'provider': 'openrouter', 'formats': ['png', 'svg'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 14, 'timeout_seconds': 300, 'cost_tier': 'medium', 'billing_unit': 'per_token', 'est_usd_1k_range': '~$0.05-0.12', 'strength_tag': 'strong reasoning via OpenRouter', 'weakness_tag': 'longer timeout, no quality flag', 'as_of': '2026-12-20'}, 'openai/gpt-image-2.6-sunburst': {'label': 'GPT Image 2.6 Sunburst', 'provider': 'openrouter', 'formats': ['png', 'svg'], 'quality_tiers': ['draft', 'standard', 'high'], 'supports_ref': True, 'max_refs': 16, 'cost_tier': 'medium', 'billing_unit': 'per_token', 'est_usd_1k_range': '~$0.05-0.14', 'strength_tag': 'sharp text via OpenRouter', 'weakness_tag': 'intermediary markup over direct API', 'as_of': '2026-12-20'}, 'microsoft/mai-image-2.7': {'label': 'MAI-Image-2.7', 'provider': 'openrouter', 'formats': ['png'], 'quality_tiers': [], 'supports_ref': True, 'max_refs': 5, 'cost_tier': 'medium', 'billing_unit': 'per_token', 'est_usd_1k_range': '~$0.03-0.04', 'strength_tag': 'clean enterprise diagram aesthetic', 'weakness_tag': 'raster png only, no quality flag', 'as_of': '2026-12-20'}}, 'modes': {'standard': {'allow_openrouter_discovery': True, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': ['gpt-image-2.6-sunburst', 'gpt-image-2.6-flare']}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': ['gemini-nano-banana-3', 'gemini-nano-banana-2.1']}, 'openrouter': {'default': 'bytedance-seed/seedream-5-5', 'models': ['bytedance-seed/seedream-5-5', 'black-forest-labs/flux-3-1-image', 'recraft/recraft-v4.1-flash-v2', 'recraft/recraft-v4.1-vector', 'sourceful/riverflow-v2.6-pro', 'qwen/qwen-image-2.1-pro', 'google/gemini-nano-banana-3', 'openai/gpt-image-2.6-sunburst', 'microsoft/mai-image-2.7']}}, 'vector': {'allow_openrouter_discovery': False, 'openai': {'default': 'gpt-image-2.6-sunburst', 'models': ['gpt-image-2.6-sunburst', 'gpt-image-2.6-flare']}, 'gemini': {'default': 'gemini-nano-banana-3', 'models': ['gemini-nano-banana-3']}, 'openrouter': {'default': 'recraft/recraft-v4.1-vector', 'models': ['recraft/recraft-v4.1-vector', 'google/gemini-nano-banana-3', 'openai/gpt-image-2.6-sunburst']}}}}
THEME_PRESETS = {'schema_version': 1, 'presets': {'editorial-slate': {'label': 'Editorial Slate', 'best_for': 'Reports, technical documentation, infographics, and clean executive slides', 'light': {'bg': '#F8FAFC', 'surface': '#FFFFFF', 'text': '#0F172A', 'muted': '#475569', 'accent': '#1D4ED8', 'accent2': '#0F766E', 'border': '#CBD5E1'}, 'dark': {'bg': '#0F172A', 'surface': '#1E293B', 'text': '#F8FAFC', 'muted': '#CBD5E1', 'accent': '#60A5FA', 'accent2': '#2DD4BF', 'border': '#334155'}}, 'warm-studio': {'label': 'Warm Studio', 'best_for': 'Whiteboards, approachable teaching guides, craft infographics, and storytelling decks', 'light': {'bg': '#FAF6F0', 'surface': '#FFFFFF', 'text': '#2B2118', 'muted': '#5C4B3B', 'accent': '#B45309', 'accent2': '#3F6212', 'border': '#D6C7B7'}, 'dark': {'bg': '#1C1714', 'surface': '#2A221D', 'text': '#F5EFE6', 'muted': '#D4C5B4', 'accent': '#F59E0B', 'accent2': '#A3E635', 'border': '#4A3D34'}}, 'nordic-blueprint': {'label': 'Nordic Blueprint', 'best_for': 'System architectures, sequence diagrams, ER/state charts, and engineering specs', 'light': {'bg': '#F1F5F9', 'surface': '#FFFFFF', 'text': '#0B1E3B', 'muted': '#3B5272', 'accent': '#0369A1', 'accent2': '#1D4ED8', 'border': '#BFD0E0'}, 'dark': {'bg': '#0B1E3B', 'surface': '#132B4F', 'text': '#F8FAFC', 'muted': '#C8D7E8', 'accent': '#38BDF8', 'accent2': '#FBBF24', 'border': '#264673'}}, 'high-contrast-mono': {'label': 'High-Contrast Mono', 'best_for': 'Accessible print diagrams, wireframes, IKEA-style manuals, and crisp monochrome exports', 'light': {'bg': '#FFFFFF', 'surface': '#F4F4F5', 'text': '#09090B', 'muted': '#3F3F46', 'accent': '#18181B', 'accent2': '#2563EB', 'border': '#A1A1AA'}, 'dark': {'bg': '#09090B', 'surface': '#18181B', 'text': '#FAFAFA', 'muted': '#D4D4D8', 'accent': '#F4F4F5', 'accent2': '#60A5FA', 'border': '#52525B'}}}}
# END_BAKED_CONFIG
THEME_TOKENS = ("bg", "surface", "text", "muted", "accent", "accent2", "border")
HEX_COLOR_RE = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")
ID_PREFIX_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,31}$")
CSS_VAR_DEF_RE = re.compile(r"(--vk-(?:bg|surface|text|muted|accent|accent2|border))\s*:\s*(#[0-9A-Fa-f]{3,6})")
CSS_VAR_CALL_RE = re.compile(
    r"var\(\s*(--vk-(?:bg|surface|text|muted|accent|accent2|border))\s*(?:,\s*(#[0-9A-Fa-f]{3,6})\s*)?\)",
    re.IGNORECASE,
)
PROMPT_MIN_WORDS = 300
DEFAULT_OUTPUT_DIR = "visualkan-output"
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
GENERATE_TIMEOUT_SECONDS = 120
DISCOVERY_TIMEOUT_SECONDS = 15
MAX_HTTP_RETRIES = 2
MAX_RETRY_AFTER_SECONDS = 30.0
MAX_JSON_BYTES = 10 * 1024 * 1024
MAX_IMAGE_BYTES = 50 * 1024 * 1024
MAX_REF_IMAGE_BYTES = 10 * 1024 * 1024
MAX_RIVERFLOW_REF_BYTES = 3 * 1024 * 1024
MAX_UNLISTED_REFS = 10
REPEATABLE_FLAGS = {"ref"}
BOOL_FLAGS = {"anchor-first", "delete-prompt-file", "delete-input-file"}
BOOL_VALUE_TOKENS = {"true", "false", "1", "0"}
REF_IMAGE_MIME = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}
MAX_IMAGE_REDIRECTS = 3
MIN_DIMENSION = 256
MAX_DIMENSION = 4096
MAX_BATCH_FRAMES = 10
MAX_BATCH_WORKERS = 5
DEFAULT_BATCH_WORKERS = 5
OUTPUT_FORMATS = ("png", "svg")
VALID_MODES = ("standard", "vector")
MODE_ENV_VARS = {
    "standard": {
        "provider": "VISUALKAN_STANDARD_PROVIDER",
        "model": "VISUALKAN_STANDARD_MODEL",
    },
    "vector": {
        "provider": "VISUALKAN_VECTOR_PROVIDER",
        "model": "VISUALKAN_VECTOR_MODEL",
    },
}
STANDARD_ASPECTS = (
    ("1:1", 1.0),
    ("3:2", 3 / 2),
    ("2:3", 2 / 3),
    ("16:9", 16 / 9),
    ("9:16", 9 / 16),
    ("4:3", 4 / 3),
    ("3:4", 3 / 4),
)
QUALITY_MAP_API = {
    "draft": "low",
    "standard": "medium",
    "high": "high",
}
QUALITY_MAP_OPENAI = QUALITY_MAP_API
MODEL_SLUG_RE = re.compile(r"^[A-Za-z0-9._-]+(?:/[A-Za-z0-9._:-]+)?$")
PREFIX_RE = re.compile(r"^[A-Za-z0-9._-]+$")
FRAME_RE = re.compile(r"([1-9]\d*)of([1-9]\d*)")
TIMESTAMP_RE = re.compile(r"^\d{8}_\d{6}$")
PRICING_NUM_RE = re.compile(r"^\d+(?:\.\d+)?(?:[eE][+-]?\d+)?$")
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CTRL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")
UNICODE_LINE_SEP_RE = re.compile(r"[\u0085\u2028\u2029]")
SECRET_TOKEN_RE = re.compile(
    r"(?i)\bBearer\s+\S+|sk-[A-Za-z0-9._-]{8,}|AIza[A-Za-z0-9_-]{10,}"
)
TEMPLATE_BRACKET_RE = re.compile(
    r"\[(?:If\s+(?:sketch|normal|polished|wireframe|hi-fi|dark|light|auto|numbered-steps|comparison|timeline|summary-cards)\b"
    r"|For each\b|Describe\b|Select\b|Insert\b|TODO\b|Your\b|Placeholder\b|Fill\b|Add\b|Replace\b|TBD\b"
    r"|chosen orientation\b|Title\b|Subtitle\b|color\b|explicit\b|exact\b)[^\]]*\]",
    re.IGNORECASE,
)
ALL_CAPS_HEADER_RE = re.compile(r"^[A-Z][A-Z0-9 /&-]{1,40}(?:\s*\([^)\n]*\))?\s*:")
BRIEF_SCHEMA_VERSION = "1"
SUPPORTED_BRIEF_SCHEMAS = ("0", "1")
BRIEF_TOP_LEVEL_KEYS = (
    "format",
    "size",
    "quality",
    "draw_feel",
    "density",
    "frames",
    "language",
)
BRIEF_OPTION_KEYS = (
    "variant",
    "device",
    "platform",
    "fidelity",
    "theme",
    "layout",
    "visual_style",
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
    "animatecolor",
    "set",
    "animatetransform",
    "animatemotion",
    "mpath",
    "feimage",
    "link",
    "base",
    "meta",
    "video",
    "audio",
    "canvas",
    "handler",
    "listener",
}
URI_ATTRS = {"href", "src", "action", "formaction", "poster", "data"}
PRESENTATION_URL_ATTRS = {
    "fill",
    "stroke",
    "clip-path",
    "mask",
    "filter",
    "marker-start",
    "marker-mid",
    "marker-end",
    "cursor",
    "shape-inside",
    "shape-subtract",
}
SAFE_FRAGMENT_RE = re.compile(r"^#[A-Za-z0-9._:-]+$")
SAFE_DATA_IMAGE_RE = re.compile(
    r"^data:image/(?:png|jpeg|webp|gif);base64,[A-Za-z0-9+/=]+$",
    re.IGNORECASE,
)
SVG_LOCAL_URL_RE = re.compile(r"""^url\(\s*['"]?#[A-Za-z0-9._:-]+['"]?\s*\)$""", re.IGNORECASE)
UNSAFE_CSS_RE = re.compile(
    r"url\s*\(|image-set\s*\(|-webkit-image-set\s*\(|expression\s*\(|@import|javascript:|vbscript:|behavior:|-moz-binding",
    re.IGNORECASE,
)
CSS_ESCAPE_RE = re.compile(r"\\(?:([0-9A-Fa-f]{1,6})[ \t\r\n\f]?|([^\r\n\f]))")
SVG_DOCTYPE_RE = re.compile(r"<!\s*(?:doctype|entity)\b", re.IGNORECASE)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
URL_HASH_REF_RE = re.compile(r"url\(#([A-Za-z0-9._:-]+)\)")
QUOTED_STRING_RE = re.compile(r'"[^"\n]*"')
FENCE_LINE_RE = re.compile(r"^(`{3,}|~{3,})[^\n]*$")
INLINE_CODE_RE = re.compile(r"(`+)(.*)\1")
BACKTICK_RUN_RE = re.compile(r"`+")
HTML_TAG_START_RE = re.compile(r"<(\s*/?[A-Za-z!])")
DRIVE_PREFIX_RE = re.compile(r"^[A-Za-z]:")
PATH_SEP_RE = re.compile(r"[\\/]+")
UNSAFE_BASENAME_CHARS_RE = re.compile(r"[\[\]():]")
MULTIPART_NAME_RE = re.compile(r'["\r\n]+')
MULTIPART_FILE_RE = re.compile(r'["\r\n\\/]+')
MULTIPART_CTYPE_RE = re.compile(r"[\r\n]+")
CSS_STRIP_TABLE = str.maketrans("", "", "".join(chr(c) for c in range(32)) + "\x7f\\")
URI_WS_TABLE = str.maketrans("", "", "".join(chr(c) for c in range(33)))
B64_WS_BYTES = b" \t\r\n\f\v"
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
NAT64_PREFIX_INT = 0x0064FF9B << 64


class UserError(Exception):
    """Error whose message is written directly for the end user."""


# --- models.py ---

def _env_str(env, key):
    """Return a stripped environment variable value, treating whitespace-only values as unset."""
    if not env:
        return ""
    val = env.get(key)
    return val.strip() if isinstance(val, str) else ""


def _get_mode_env(mode, kind, env, warn=True):
    """Read mode env var value and its variable name."""
    del warn
    primary_name = MODE_ENV_VARS[mode][kind]
    return _env_str(env, primary_name), primary_name


def get_models_config():
    """Return baked MODELS_CONFIG or load src/shared/models.json in dev mode."""
    if MODELS_CONFIG is not None:
        return MODELS_CONFIG
    import json
    from pathlib import Path

    here = Path(__file__).resolve().parent
    models_path = here / "models.json"
    if not models_path.is_file():
        models_path = here.parent / "models.json"
    try:
        return json.loads(models_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise UserError(f"Could not load model registry {models_path.name}: {err}") from None


def _provider_url(cfg, provider, model=None):
    """Resolve provider endpoint URL from schema v2 url_template or legacy endpoint fields."""
    prov_cfg = cfg["providers"][provider]
    template = (
        prov_cfg.get("url_template")
        or prov_cfg.get("endpoint_template")
        or prov_cfg.get("endpoint")
    )
    if not isinstance(template, str) or not template:
        raise UserError(f'Provider "{provider}" has no configured endpoint URL.')
    if "{model}" in template:
        safe_model = validate_model_slug(model)
        return template.format(model=safe_model)
    return template


def _mode_models(cfg, mode, provider):
    """Return normalized model entry dicts for mode/provider across v2 catalog and legacy v1 schemas."""
    catalog = cfg.get("catalog") if isinstance(cfg.get("catalog"), dict) else {}
    raw_models = cfg["modes"][mode][provider].get("models", [])
    entries: list[dict[str, Any]] = []
    for item in raw_models:
        if isinstance(item, str):
            meta = catalog.get(item)
            if isinstance(meta, dict):
                entry = {"id": item, **meta}
            else:
                entry = {"id": item, "label": item}
            entries.append(entry)
        elif isinstance(item, dict) and item.get("id"):
            model_id = item["id"]
            meta = catalog.get(model_id)
            if isinstance(meta, dict):
                entry = {**meta, **item}
            else:
                entry = dict(item)
            entries.append(entry)
    return entries


def normalize_mode(mode, warn=True):
    """Validate mode against VALID_MODES."""
    del warn
    if mode not in VALID_MODES:
        choices = ", ".join(VALID_MODES)
        raise UserError(f'Unknown mode "{mode}". Choose one of: {choices}.')
    return mode


def format_to_mode(output_format):
    """Map an output format to its model registry mode."""
    if output_format not in OUTPUT_FORMATS:
        choices = ", ".join(OUTPUT_FORMATS)
        raise UserError(f'Unknown output format "{output_format}". Choose one of: {choices}.')
    if output_format == "png":
        return "standard"
    return "vector"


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
    entries = _mode_models(cfg, mode, provider)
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

    import difflib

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
    mode_entries = _mode_models(cfg, mode, provider)
    curated_ids = {item["id"] for item in mode_entries}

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
            allowed = ", ".join(item["id"] for item in mode_entries)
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

    if requested:
        if requested not in providers:
            raise UserError(f'Unknown provider "{requested}". Choose {", ".join(order)}.')
        env_name = providers[requested]["env"]
        if not _env_str(env, env_name):
            raise UserError(
                f"--provider {requested} requires {env_name}, which is not set. "
                f"Create a key at {providers[requested]['keys_at']}."
            )
        return requested

    env_provider, provider_env_name = _get_mode_env(mode, "provider", env)
    if env_provider:
        if env_provider not in providers:
            raise UserError(
                f'{provider_env_name}="{env_provider}" is invalid. Choose {", ".join(order)}.'
            )
        key_name = providers[env_provider]["env"]
        if not _env_str(env, key_name):
            raise UserError(
                f"{provider_env_name} selects {env_provider}, but {key_name} is not set. "
                f"Create a key at {providers[env_provider]['keys_at']}."
            )
        return env_provider

    for name in order:
        if _env_str(env, providers[name]["env"]):
            return name

    key_lines = "\n".join(
        f"  {providers[name]['env'].ljust(20)} # from {providers[name]['keys_at']}"
        for name in order
    )
    raise UserError(
        "No API image generation key found. Set one of:\n"
        f"{key_lines}\n"
        "On agent harnesses with a built-in image generation tool, Auto Mode works with no API key required."
    )


def resolve_model(mode, provider, requested=None, env=None, models_config=None):
    """Select and validate the model for the active mode and provider."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if requested:
        return validate_model_for_mode(mode, provider, requested, cfg)

    env_model, model_env_name = _get_mode_env(mode, "model", env or {})
    if env_model:
        provider_env_name = MODE_ENV_VARS[mode]["provider"]
        try:
            return validate_model_for_mode(mode, provider, env_model, cfg)
        except UserError as err:
            raise UserError(
                f"{err} (from {model_env_name}; ensure {provider_env_name} matches)"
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
        if len(parts) != 2 or not all(p.isascii() and p.isdigit() for p in parts):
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
    """Convert WxH pixel string into the nearest standard aspect ratio by log-ratio distance."""
    import math

    w, h = (int(n) for n in size.split("x"))
    ratio = w / h
    return min(STANDARD_ASPECTS, key=lambda pair: abs(math.log(ratio / pair[1])))[0]


def required_headers_for_style(style_config, variant=None):
    """Return required prompt headers for a style, validating variant if defined."""
    variants = style_config.get("variants")
    if variants:
        chosen = variant or style_config.get("default_variant")
        if chosen is None:
            for opt in style_config.get("extra_options") or []:
                if isinstance(opt, dict) and opt.get("name") == "variant":
                    chosen = opt.get("default")
                    break
        if chosen not in variants:
            allowed = ", ".join(variants)
            raise UserError(f'Unknown variant "{chosen}". Choose one of: {allowed}.')
        return variants[chosen]["required_headers"]
    if variant:
        raise UserError(f'Style "{style_config.get("style_key")}" does not accept --variant.')
    return style_config.get("required_headers", [])


def _header_prefix(line: str) -> str | None:
    """Return the normalized header name for an unindented 'HEADER [(note)]:' line, or None."""
    if not line or line[0].isspace() or ":" not in line:
        return None
    prefix = line.split(":", 1)[0].rstrip()
    if prefix.endswith(")"):
        lparen = prefix.rfind("(")
        if lparen >= 0 and ")" not in prefix[lparen + 1 : -1]:
            return prefix[:lparen].rstrip()
    return prefix


def prompt_gaps(prompt, style_config, variant=None):
    """Check prompt word count, required headers, empty sections, duplicates, and unresolved template brackets."""
    gaps = []
    words = len(prompt.split())
    if words < PROMPT_MIN_WORDS:
        gaps.append(f"only {words} words, and a prompt needs at least {PROMPT_MIN_WORDS}")
    required = required_headers_for_style(style_config, variant=variant)
    needed_alts: dict[str, list[str]] = {}
    ordered_required: list[str] = []
    for header in required:
        alts = [part.strip() for part in header.split("|") if part.strip()]
        if not alts:
            continue
        ordered_required.append(header)
        for alt in alts:
            alt_owners = needed_alts.setdefault(alt, [])
            if header not in alt_owners:
                alt_owners.append(header)

    raw_known = style_config.get("known_headers")
    stop_headers: set[str] | None = (
        set(needed_alts.keys()) | set(raw_known)
        if isinstance(raw_known, list) and raw_known
        else None
    )

    matched_headers: dict[str, bool] = {}
    duplicate_headers: list[str] = []
    if needed_alts:
        lines = prompt.splitlines()
        line_count = len(lines)
        for idx, line in enumerate(lines):
            if not line or line[0].isspace() or ":" not in line:
                continue
            before_colon, after_colon = line.split(":", 1)
            prefix = before_colon.rstrip()
            owners: list[str] | None = needed_alts.get(prefix)
            if owners is None and prefix.endswith(")"):
                lparen = prefix.rfind("(")
                if lparen >= 0 and ")" not in prefix[lparen + 1 : -1]:
                    owners = needed_alts.get(prefix[:lparen].rstrip())
            if not owners:
                continue
            already_seen = [header for header in owners if header in matched_headers]
            if already_seen:
                for header in already_seen:
                    if header not in duplicate_headers:
                        duplicate_headers.append(header)
            if all(header in matched_headers for header in owners):
                continue
            has_content = bool(after_colon.strip())
            if not has_content:
                for nxt_idx in range(idx + 1, line_count):
                    nxt = lines[nxt_idx]
                    if not nxt.strip():
                        continue
                    if stop_headers is not None:
                        if _header_prefix(nxt) in stop_headers:
                            break
                    elif ALL_CAPS_HEADER_RE.match(nxt):
                        break
                    has_content = True
                    break
            for header in owners:
                if header not in matched_headers:
                    matched_headers[header] = has_content

    missing = []
    empty = []
    for header in ordered_required:
        if header not in matched_headers:
            missing.append(header)
        elif not matched_headers[header]:
            empty.append(header)
    if missing:
        plural = "s" if len(missing) > 1 else ""
        gaps.append(f"missing section{plural}: {', '.join(missing)}")
    if empty:
        plural = "s" if len(empty) > 1 else ""
        gaps.append(f"empty section{plural}: {', '.join(empty)}")
    if duplicate_headers:
        plural = "s" if len(duplicate_headers) > 1 else ""
        gaps.append(f"duplicate section{plural}: {', '.join(duplicate_headers)}")
    stripped = QUOTED_STRING_RE.sub("", prompt) if '"' in prompt else prompt
    if "[" in stripped:
        unresolved = list(dict.fromkeys(TEMPLATE_BRACKET_RE.findall(stripped)))
        if unresolved:
            preview = ", ".join(unresolved[:3])
            if len(unresolved) > 3:
                preview += f" (+{len(unresolved) - 3} more)"
            gaps.append(f"contains unresolved template bracket(s): {preview}")
    return gaps


def validate_refs_for_model(ref_count, model, models_config=None):
    """Fail fast when reference image count is unsupported or exceeds the model's cap."""
    if ref_count <= 0:
        return
    cfg = models_config or get_models_config()
    catalog = cfg.get("catalog")
    meta = catalog.get(model) if isinstance(catalog, dict) else None
    if isinstance(meta, dict):
        supports_ref = bool(meta.get("supports_ref", False))
        max_refs = int(meta.get("max_refs", 0))
        if not supports_ref or max_refs <= 0:
            raise UserError(
                f'Model "{model}" does not support --ref reference images. '
                "Choose a ref-capable model or omit --ref."
            )
        if ref_count > max_refs:
            raise UserError(
                f'Model "{model}" accepts at most {max_refs} reference image(s), got {ref_count}.'
            )
        return
    if ref_count > MAX_UNLISTED_REFS:
        raise UserError(
            f'Too many reference images for unlisted model "{model}" '
            f"(max {MAX_UNLISTED_REFS}, got {ref_count})."
        )


def _model_timeout_seconds(cfg, mode, provider, model):
    """Look up optional per-model timeout_seconds from models.json."""
    try:
        entries = _mode_models(cfg, mode, provider)
    except (KeyError, TypeError):
        return GENERATE_TIMEOUT_SECONDS
    for item in entries:
        if isinstance(item, dict) and item.get("id") == model:
            val = item.get("timeout_seconds")
            if isinstance(val, (int, float)) and val > 0:
                return val
    return GENERATE_TIMEOUT_SECONDS


def build_status_report(mode, env, style_config=None, models_config=None):
    """Build non-secret status text showing key availability, env defaults, and models."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)

    env_provider, provider_env_name = _get_mode_env(mode, "provider", env)
    env_model, model_env_name = _get_mode_env(mode, "model", env)

    selected_provider = env_provider
    if not selected_provider:
        for name in cfg["providers_order"]:
            if _env_str(env, cfg["providers"][name]["env"]):
                selected_provider = name
                break

    lines = []
    if style_config:
        lines.append(f"Skill: {style_config['name']} (default size {style_config['default_size']})")
    lines.append(f"Mode: {mode}")
    lines.append(
        f"Env overrides: {provider_env_name}={env_provider or '(unset)'}, "
        f"{model_env_name}={env_model or '(unset)'}"
    )
    lines.append("")
    lines.append("Providers (API Mode):")

    for name in cfg["providers_order"]:
        p = cfg["providers"][name]
        has_key = bool(_env_str(env, p["env"]))
        state = "available" if has_key else f"missing {p['env']}"
        default_tag = f" [selected by {provider_env_name}]" if env_provider == name else ""
        lines.append(f"  {name.ljust(12)} {p['label'].ljust(12)} {state}{default_tag}")

        mode_entry = cfg["modes"][mode][name]
        mode_models = _mode_models(cfg, mode, name)
        use_override = bool(env_model) and name == selected_provider
        active_model = env_model if use_override else mode_entry["default"]
        for item in mode_models:
            marker = "*" if item["id"] == active_model else " "
            lines.append(f"    {marker} {item['id']} ({item['label']})")
        if use_override and env_model not in {m["id"] for m in mode_models}:
            lines.append(f"    * {env_model} (from {model_env_name})")

    discovery_state = (
        "enabled (run discover-openrouter)"
        if cfg["modes"][mode]["allow_openrouter_discovery"]
        else "disabled (hardcoded list only)"
    )
    lines.append("")
    lines.append(f"OpenRouter discovery: {discovery_state}")
    return "\n".join(lines)


# --- http_client.py ---

_HTTP_INIT_LOCK = threading.Lock()
_LAZY_HTTP_NAMES = (
    "urllib",
    "_PinnedHTTPSConnection",
    "_PinnedHTTPSHandler",
    "_NoRedirectHandler",
    "_SafeImageRedirectHandler",
)


def _redact_secrets(text, secrets=()):
    """Scrub active secret values and common API token patterns from error messages."""
    redacted = str(text)
    for secret in secrets:
        if isinstance(secret, str):
            raw = secret.strip()
            if raw.lower().startswith("bearer "):
                token = raw.split(None, 1)[1].strip()
                if len(token) >= 6:
                    redacted = redacted.replace(token, "[REDACTED]")
            if len(raw) >= 6:
                redacted = redacted.replace(raw, "[REDACTED]")
    return SECRET_TOKEN_RE.sub("[REDACTED]", redacted)


def assert_https_url(url):
    """Reject non-HTTPS URLs, empty hosts, or embedded userinfo credentials."""
    import urllib.parse

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise UserError(f'Refusing non-HTTPS URL "{url}".')
    if parsed.username is not None or parsed.password is not None:
        raise UserError(f'Refusing URL with embedded credentials "{url}".')
    return parsed


def _resolve_public_https_ips(url, resolver=None):
    """Validate an HTTPS URL resolves solely to global unicast public IP addresses."""
    import ipaddress
    import socket

    parsed = assert_https_url(url)
    host = (parsed.hostname or "").lower()
    host_bare = host.rstrip(".")
    if not host_bare or host_bare == "localhost" or host_bare.endswith(".localhost"):
        raise UserError(f'Refusing local host URL "{url}".')

    port = parsed.port or 443
    if resolver is None:
        resolver = socket.getaddrinfo
    try:
        infos = resolver(host, port, type=socket.SOCK_STREAM)
    except OSError as err:
        raise UserError(f"Could not resolve {host}: {err}") from None

    if not infos:
        raise UserError(f"No IP addresses resolved for {host}.")

    validated_ips = []
    for info in infos:
        addr_raw = info[4][0].split("%", 1)[0]
        try:
            ip_obj = ipaddress.ip_address(addr_raw)
        except ValueError:
            raise UserError(f'Invalid resolved IP address "{addr_raw}" for {host}.') from None
        check_ip: ipaddress.IPv4Address | ipaddress.IPv6Address
        if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped:
            check_ip = ip_obj.ipv4_mapped
        elif isinstance(ip_obj, ipaddress.IPv6Address) and (int(ip_obj) >> 32) == NAT64_PREFIX_INT:
            check_ip = ipaddress.IPv4Address(int(ip_obj) & 0xFFFFFFFF)
        else:
            check_ip = ip_obj
        if not check_ip.is_global or check_ip.is_multicast:
            raise UserError(f'Refusing non-public IP {addr_raw} for "{host}".')
        validated_ips.append(addr_raw)
    return parsed, validated_ips


def assert_public_https_url(url, resolver=None):
    """Ensure an HTTPS URL resolves only to global public IP addresses."""
    parsed, _ = _resolve_public_https_ips(url, resolver=resolver)
    return parsed


def _init_http_handlers() -> None:
    """Lazily import urllib/http/socket/ssl and bind handler classes once."""
    if "_NoRedirectHandler" in globals():
        return
    with _HTTP_INIT_LOCK:
        if "_NoRedirectHandler" in globals():
            return
        _do_init_http_handlers()


def _do_init_http_handlers() -> None:
    import http.client as _http_client
    import socket as _socket
    import ssl as _ssl
    import urllib as _urllib
    import urllib.error as _urllib_error
    import urllib.parse as _urllib_parse
    import urllib.request as _urllib_request

    class _PinnedHTTPSConnection(_http_client.HTTPSConnection):
        """HTTPS connection pinned to a pre-validated IP while keeping TLS SNI/cert hostname."""

        def __init__(self, host, pinned_ip=None, **kwargs):
            super().__init__(host, **kwargs)
            self._pinned_ip = pinned_ip

        def connect(self):
            target_host = self._pinned_ip or self.host
            source_address = getattr(self, "source_address", None)
            sock = _socket.create_connection((target_host, self.port), self.timeout, source_address)
            if getattr(self, "_tunnel_host", None):
                self.sock = sock
                self._tunnel()  # type: ignore[attr-defined]
            context = getattr(self, "_context", None) or _ssl.create_default_context()
            self.sock = context.wrap_socket(sock, server_hostname=self.host)

    class _PinnedHTTPSHandler(_urllib_request.HTTPSHandler):
        """Open HTTPS connections using DNS-pinned IP addresses populated during SSRF checks."""

        def __init__(self, ip_map, **kwargs):
            super().__init__(**kwargs)
            self._ip_map = ip_map

        def https_open(self, req):
            hostname = (_urllib_parse.urlparse(req.full_url).hostname or "").lower()
            pinned_ip = self._ip_map.get(hostname)
            if not pinned_ip:
                raise UserError(f'No validated IP pinned for "{hostname}".')

            def _factory(host, **kwargs):
                return _PinnedHTTPSConnection(host, pinned_ip=pinned_ip, **kwargs)

            return self.do_open(_factory, req, context=getattr(self, "_context", None))

    class _NoRedirectHandler(_urllib_request.HTTPRedirectHandler):
        """Block all HTTP redirects on authenticated API requests."""

        def redirect_request(self, req, fp, code, msg, headers, newurl):
            raise UserError("Refusing HTTP redirect on authenticated API request.")

    class _SafeImageRedirectHandler(_urllib_request.HTTPRedirectHandler):
        """Validate redirect targets, pin resolved IPs, and strip credentials on downloads."""

        def __init__(self, resolver=None, ip_map=None):
            super().__init__()
            self.resolver = _socket.getaddrinfo if resolver is None else resolver
            self.ip_map = ip_map if ip_map is not None else {}
            self.hops = 0

        def redirect_request(self, req, fp, code, msg, headers, newurl):
            self.hops += 1
            if self.hops > MAX_IMAGE_REDIRECTS:
                raise UserError("Too many redirects while downloading image.")
            parsed, ips = _resolve_public_https_ips(newurl, resolver=self.resolver)
            host = (parsed.hostname or "").lower()
            self.ip_map[host] = ips[0]
            redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
            if redirected is not None:
                for hdr in list(redirected.headers.keys()):
                    if hdr.lower() in ("authorization", "x-goog-api-key"):
                        redirected.headers.pop(hdr, None)
                for hdr in list(redirected.unredirected_hdrs.keys()):
                    if hdr.lower() in ("authorization", "x-goog-api-key"):
                        redirected.unredirected_hdrs.pop(hdr, None)
            return redirected

    globals().update(
        {
            "urllib": _urllib,
            "_http_client": _http_client,
            "_urllib_error": _urllib_error,
            "_urllib_parse": _urllib_parse,
            "_urllib_request": _urllib_request,
            "_PinnedHTTPSConnection": _PinnedHTTPSConnection,
            "_PinnedHTTPSHandler": _PinnedHTTPSHandler,
            "_NoRedirectHandler": _NoRedirectHandler,
            "_SafeImageRedirectHandler": _SafeImageRedirectHandler,
        }
    )


def __getattr__(name: str) -> Any:
    if name in _LAZY_HTTP_NAMES:
        _init_http_handlers()
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _read_bounded(response, max_bytes, label):
    """Read an HTTP response stream up to max_bytes, failing if exceeded or compressed."""
    headers = getattr(response, "headers", None)
    encoding = (headers.get("Content-Encoding") or "").strip().lower() if headers else ""
    if encoding and encoding != "identity":
        raise UserError(f'{label} used unsupported Content-Encoding "{encoding}".')
    data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise UserError(f"{label} exceeded maximum allowed size of {max_bytes} bytes.")
    return data


def _parse_retry_after(headers, max_delay=MAX_RETRY_AFTER_SECONDS):
    """Parse Retry-After seconds or HTTP-date header, clamped to [0, max_delay]."""
    if not headers:
        return None
    raw = headers.get("Retry-After")
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    try:
        delay = float(text)
    except ValueError:
        from datetime import datetime, timezone
        from email.utils import parsedate_to_datetime

        try:
            target = parsedate_to_datetime(text)
            if target.tzinfo is None:
                target = target.replace(tzinfo=timezone.utc)
            delay = (target - datetime.now(timezone.utc)).total_seconds()
        except (TypeError, ValueError, OverflowError):
            return None
    return max(0.0, min(delay, max_delay))


def encode_multipart_form_data(
    fields: list[tuple[str, str]],
    files: list[tuple[str, str, str, bytes]],
    boundary: str | None = None,
) -> tuple[bytes, str]:
    """Build an RFC-clean multipart/form-data payload using only Python stdlib."""
    if boundary is None:
        import uuid

        token = f"visualkan-{uuid.uuid4().hex}"
    else:
        token = boundary
    chunks: list[bytes] = []
    for name, value in fields:
        safe_name = MULTIPART_NAME_RE.sub("_", str(name))
        chunks.append(
            f"--{token}\r\n"
            f'Content-Disposition: form-data; name="{safe_name}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )
    for field_name, filename, content_type, data in files:
        safe_field = MULTIPART_NAME_RE.sub("_", str(field_name))
        safe_file = MULTIPART_FILE_RE.sub("_", str(filename)) or "reference.png"
        safe_ctype = MULTIPART_CTYPE_RE.sub("", str(content_type)) or "application/octet-stream"
        chunks.append(
            f"--{token}\r\n"
            f'Content-Disposition: form-data; name="{safe_field}"; filename="{safe_file}"\r\n'
            f"Content-Type: {safe_ctype}\r\n\r\n".encode("utf-8")
        )
        chunks.append(data)
        chunks.append(b"\r\n")
    chunks.append(f"--{token}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={token}"


def _request_raw_json(
    method,
    url,
    raw_data=None,
    content_type=None,
    headers=None,
    timeout=DISCOVERY_TIMEOUT_SECONDS,
    retry_statuses=(),
    sleep_fn=None,
):
    """Perform an HTTPS request without redirects, with bounded retries and secret redaction."""
    import json

    _init_http_handlers()
    g = globals()
    http_client = g["_http_client"]
    urllib_mod = g["urllib"]
    urllib_error = g["_urllib_error"]

    parsed = assert_https_url(url)
    host = parsed.hostname
    secrets = list((headers or {}).values())
    opener = urllib_mod.request.build_opener(g["_NoRedirectHandler"]())

    for attempt in range(MAX_HTTP_RETRIES + 1):
        request = urllib_mod.request.Request(url, data=raw_data, method=method)
        if content_type:
            request.add_header("Content-Type", content_type)
        for key, value in (headers or {}).items():
            request.add_header(key, value)
        try:
            with opener.open(request, timeout=timeout) as response:
                text = _read_bounded(response, MAX_JSON_BYTES, f"{host} response").decode(
                    "utf-8", "replace"
                )
        except UserError:
            raise
        except urllib_error.HTTPError as error:
            if error.code in retry_statuses and attempt < MAX_HTTP_RETRIES:
                delay = _parse_retry_after(error.headers)
                if delay is None:
                    delay = float(2**attempt)
                if sleep_fn is None:
                    import time

                    sleep_fn = time.sleep
                sleep_fn(delay)
                continue
            try:
                detail = error.read(1024).decode("utf-8", "replace")
            except (OSError, http_client.HTTPException):
                detail = ""
            safe_detail = _redact_secrets(detail[:600], secrets)
            raise UserError(f"{host} returned {error.code}:\n{safe_detail}") from None
        except urllib_error.URLError as error:
            if method == "GET" and retry_statuses and attempt < MAX_HTTP_RETRIES:
                if sleep_fn is None:
                    import time

                    sleep_fn = time.sleep
                sleep_fn(float(2**attempt))
                continue
            safe_reason = _redact_secrets(error.reason, secrets)
            raise UserError(f"{host} could not be reached: {safe_reason}") from None
        except (TimeoutError, http_client.HTTPException, OSError) as error:
            if method == "GET" and retry_statuses and attempt < MAX_HTTP_RETRIES:
                if sleep_fn is None:
                    import time

                    sleep_fn = time.sleep
                sleep_fn(float(2**attempt))
                continue
            safe_err = _redact_secrets(error, secrets)
            raise UserError(f"{host} request failed: {safe_err}") from None

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            safe_text = _redact_secrets(text[:300], secrets)
            raise UserError(f"{host} returned a response that is not JSON:\n{safe_text}") from None

    raise UserError(f"{host} request exhausted retries.")


def _request_json(
    method,
    url,
    body=None,
    headers=None,
    timeout=DISCOVERY_TIMEOUT_SECONDS,
    retry_statuses=(),
    sleep_fn=None,
):
    """Perform an HTTPS JSON request without redirects, with bounded retries and secret redaction."""
    if body is not None:
        import json

        data = json.dumps(body).encode("utf-8")
    else:
        data = None
    return _request_raw_json(
        method,
        url,
        raw_data=data,
        content_type="application/json" if data is not None else None,
        headers=headers,
        timeout=timeout,
        retry_statuses=retry_statuses,
        sleep_fn=sleep_fn,
    )


def post_multipart(
    url,
    fields,
    files,
    headers=None,
    timeout=GENERATE_TIMEOUT_SECONDS,
    sleep_fn=None,
):
    """Perform an HTTPS multipart/form-data POST without redirects, retrying HTTP 429 only."""
    raw_data, content_type = encode_multipart_form_data(fields, files)
    return _request_raw_json(
        "POST",
        url,
        raw_data=raw_data,
        content_type=content_type,
        headers=headers,
        timeout=timeout,
        retry_statuses=(429,),
        sleep_fn=sleep_fn,
    )


def get_json(url, headers=None, timeout=DISCOVERY_TIMEOUT_SECONDS, sleep_fn=None):
    """Perform an HTTPS GET request without redirects and decode a bounded JSON response."""
    return _request_json(
        "GET",
        url,
        headers=headers,
        timeout=timeout,
        retry_statuses=(429, 502, 503, 504),
        sleep_fn=sleep_fn,
    )


def post_json(url, body, headers=None, timeout=GENERATE_TIMEOUT_SECONDS, sleep_fn=None):
    """Perform an HTTPS POST request without redirects, retrying only unbilled HTTP 429."""
    return _request_json(
        "POST",
        url,
        body=body,
        headers=headers,
        timeout=timeout,
        retry_statuses=(429,),
        sleep_fn=sleep_fn,
    )


def download_image(url, timeout=GENERATE_TIMEOUT_SECONDS, resolver=None):
    """Download bounded image bytes from a DNS-pinned public HTTPS URL."""
    _init_http_handlers()
    g = globals()
    http_client = g["_http_client"]
    urllib_mod = g["urllib"]
    urllib_error = g["_urllib_error"]

    parsed, ips = _resolve_public_https_ips(url, resolver=resolver)
    host = (parsed.hostname or "").lower()
    ip_map = {host: ips[0]}
    opener = urllib_mod.request.build_opener(
        g["_SafeImageRedirectHandler"](resolver=resolver, ip_map=ip_map),
        g["_PinnedHTTPSHandler"](ip_map),
    )
    try:
        with opener.open(url, timeout=timeout) as response:
            return _read_bounded(response, MAX_IMAGE_BYTES, "Downloaded image")
    except UserError:
        raise
    except urllib_error.HTTPError as error:
        raise UserError(f"Could not download image from {parsed.hostname} ({error.code}).") from None
    except urllib_error.URLError as error:
        raise UserError(
            f"Could not download image from {parsed.hostname}: {_redact_secrets(error.reason)}"
        ) from None
    except (TimeoutError, http_client.HTTPException, OSError) as error:
        raise UserError(
            f"Could not download image from {parsed.hostname}: {_redact_secrets(error)}"
        ) from None


# --- svg.py ---

def _find_innermost_svg(text):
    low = text.lower()
    search_from = 0
    while True:
        end_idx = low.find("</svg>", search_from)
        if end_idx == -1:
            return None
        open_idx = low.rfind("<svg", search_from, end_idx)
        while open_idx != -1:
            after = open_idx + 4
            if after < end_idx and not (low[after].isalnum() or low[after] == "_"):
                if low.find(">", after, end_idx) != -1:
                    return text[open_idx : end_idx + 6]
                break
            open_idx = low.rfind("<svg", search_from, open_idx)
        search_from = end_idx + 6


def _extract_svg_from_text(text):
    if "```" in text:
        pos = 0
        while True:
            start = text.find("```", pos)
            if start == -1:
                break
            nl = text.find("\n", start + 3)
            if nl == -1:
                break
            end = text.find("```", nl + 1)
            if end == -1:
                break
            svg = _find_innermost_svg(text[nl + 1 : end])
            if svg is not None:
                return svg
            pos = end + 3
    return _find_innermost_svg(text)


def _local_xml_name(tag_or_attr):
    return tag_or_attr.rsplit("}", 1)[-1].lower()


def _decode_css_escape(match):
    hex_digits = match.group(1)
    if hex_digits is not None:
        code_point = int(hex_digits, 16)
        if code_point == 0 or 0xD800 <= code_point <= 0xDFFF or code_point > 0x10FFFF:
            return "\ufffd"
        return chr(code_point)
    return match.group(2)


def _normalize_css_value(value):
    """Strip CSS comments, decode CSS Syntax Level 3 escapes, and remove control characters."""
    if "/*" in value:
        value = CSS_COMMENT_RE.sub("", value)
    if "\\" in value:
        value = CSS_ESCAPE_RE.sub(_decode_css_escape, value)
    return value.translate(CSS_STRIP_TABLE)


def _sanitize_svg_root(root):
    """Mutate an ElementTree <svg> root in place to strip unsafe elements and attributes."""
    blocked = BLOCKED_SVG_TAGS
    pres_attrs = PRESENTATION_URL_ATTRS
    uri_attrs = URI_ATTRS
    unsafe_css = UNSAFE_CSS_RE
    local_url = SVG_LOCAL_URL_RE
    safe_frag = SAFE_FRAGMENT_RE
    safe_data = SAFE_DATA_IMAGE_RE
    uri_ws_table = URI_WS_TABLE

    stack = [root]
    while stack:
        elem = stack.pop()
        if len(elem):
            to_remove: list[Any] | None = None
            for child in elem:
                tag = child.tag
                local_tag = tag.rsplit("}", 1)[-1].lower() if "}" in tag else (tag if tag.islower() else tag.lower())
                if local_tag in blocked:
                    if to_remove is None:
                        to_remove = [child]
                    else:
                        to_remove.append(child)
                else:
                    stack.append(child)
            if to_remove is not None:
                for child in to_remove:
                    elem.remove(child)

        attrib = elem.attrib
        if attrib:
            bad_attrs: list[str] | None = None
            for attr, raw_val in attrib.items():
                local_attr = (
                    attr.rsplit("}", 1)[-1].lower()
                    if "}" in attr
                    else (attr if attr.islower() else attr.lower())
                )
                if local_attr.startswith("on"):
                    pass
                elif local_attr == "style":
                    if not unsafe_css.search(_normalize_css_value(raw_val)):
                        continue
                elif local_attr in pres_attrs:
                    if "(" not in raw_val and "\\" not in raw_val:
                        continue
                    norm_css = _normalize_css_value(raw_val).strip()
                    if not ("url(" in norm_css.lower() and not local_url.fullmatch(norm_css)):
                        continue
                elif local_attr in uri_attrs:
                    cleaned_val = raw_val.translate(uri_ws_table)
                    if safe_frag.fullmatch(cleaned_val) or safe_data.fullmatch(cleaned_val):
                        continue
                else:
                    continue
                if bad_attrs is None:
                    bad_attrs = [attr]
                else:
                    bad_attrs.append(attr)
            if bad_attrs is not None:
                for attr in bad_attrs:
                    del attrib[attr]


def _serialize_svg_root(root):
    import xml.etree.ElementTree as ET

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    return ET.tostring(root, encoding="unicode").encode("utf-8")


def sanitize_svg(data):
    """Strip scripts, event handlers, foreignObject, CSS/external URLs, and unsafe URIs from SVG."""
    import xml.etree.ElementTree as ET

    try:
        text = data.decode("utf-8").lstrip("\ufeff")
    except UnicodeDecodeError:
        raise UserError("Returned SVG is not valid UTF-8.") from None

    if "<!" in text and SVG_DOCTYPE_RE.search(text):
        raise UserError("Refusing SVG containing DOCTYPE or ENTITY declarations.")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise UserError(f"Returned SVG is malformed XML: {err}") from None

    if _local_xml_name(root.tag) != "svg":
        raise UserError("Returned XML root element is not <svg>.")

    _sanitize_svg_root(root)
    return _serialize_svg_root(root)


def _strip_leading_xml_comments(head):
    """Iteratively strip leading whitespace and XML comments from a markup header."""
    pos = 0
    n = len(head)
    while pos < n:
        while pos < n and head[pos] in " \t\r\n\ufeff":
            pos += 1
        if head.startswith("<!--", pos):
            end = head.find("-->", pos + 4)
            if end == -1:
                break
            pos = end + 3
            continue
        break
    return head[pos:]


def detect_format(data, media_type=None):
    """Detect real output format from magic bytes or markup head before falling back to MIME."""
    if data:
        for ext, magic in MAGIC_NUMBERS:
            if data[: len(magic)] == magic:
                return ext
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "webp"
        raw_head = data[:8192].decode("utf-8", errors="ignore")
        head = _strip_leading_xml_comments(raw_head).lower()
        if head.startswith("<svg") or (
            (head.startswith("<?xml") or head.startswith("<!doctype svg")) and "<svg" in head
        ):
            return "svg"
        if head.startswith("<!doctype html") or head.startswith("<html"):
            return "html"
    return MEDIA_TYPE_EXTENSIONS.get(media_type, "png")


def verify_requested_format(requested_format, actual_ext, allow_raster_mismatch=False):
    """Refuse silent extension mismatches and never save SVG/HTML bytes as PNG."""
    if requested_format == "svg" and actual_ext != "svg":
        raise UserError(
            f'Requested SVG output, but the provider returned "{actual_ext}" data instead. '
            "Try recraft/recraft-v4.1-vector on OpenRouter or Auto Mode."
        )
    if requested_format == "png":
        if actual_ext in ("svg", "html"):
            raise UserError(
                f'Requested PNG output, but the provider returned "{actual_ext}" markup instead.'
            )
        if actual_ext != "png" and not allow_raster_mismatch:
            raise UserError(
                f'Requested PNG output, but the provider returned "{actual_ext}" data instead.'
            )


# --- briefs.py ---

def _clean_md_cell(value):
    """Format a scalar value safely for single-line Markdown table cells."""
    text = ANSI_ESCAPE_RE.sub("", str(value))
    text = CTRL_CHARS_RE.sub(" ", text)
    return text.replace("|", "/").strip()


_clean_cell = _clean_md_cell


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
        text = CTRL_CHARS_RE.sub("", text)
        text = UNICODE_LINE_SEP_RE.sub("", text).strip()
        if not text:
            continue
        text = DRIVE_PREFIX_RE.sub("", text)
        name = PATH_SEP_RE.split(text.rstrip("\\/"))[-1].strip()
        name = UNSAFE_BASENAME_CHARS_RE.sub("", name).strip()
        if not name or name in (".", "..") or name in seen:
            continue
        seen.add(name)
        cleaned.append(name)
    return cleaned


def _fence_for_text(text):
    """Return a backtick fence strictly longer than any backtick run inside text."""
    if "`" not in text:
        return "```"
    runs = BACKTICK_RUN_RE.findall(text)
    longest = max((len(r) for r in runs), default=0)
    return "`" * max(3, longest + 1)


def _escape_inline_code(value):
    """Wrap scalar text in a Markdown inline code span that cannot break out."""
    text = _clean_md_cell(value)
    if "`" not in text:
        if text.startswith(" ") and text.endswith(" "):
            return f"` {text} `"
        return f"`{text}`"
    runs = BACKTICK_RUN_RE.findall(text)
    delim = "`" * (max((len(r) for r in runs), default=0) + 1)
    if text.startswith("`") or text.endswith("`") or (text.startswith(" ") and text.endswith(" ")):
        return f"{delim} {text} {delim}"
    return f"{delim}{text}{delim}"


def _neutralize_html(text):
    """Escape HTML-like tag starts unconditionally so injected markup cannot execute in viewers."""
    if "<" not in text:
        return text
    return HTML_TAG_START_RE.sub(r"&lt;\1", text)


def _is_closing_fence(stripped: str, fence_str: str) -> bool:
    """Return True if stripped closes an open CommonMark code fence of length >= opening."""
    return bool(fence_str) and len(stripped) >= len(fence_str) and set(stripped) == {fence_str[0]}


def _neutralize_prose_block(text: str) -> str:
    """Neutralize HTML, demote colliding ##/### headings outside fences, and close dangling fences."""
    safe = _neutralize_html(text)
    out_lines: list[str] = []
    in_fence = False
    fence_str = ""
    for line in safe.splitlines():
        stripped = line.strip()
        if not in_fence:
            fm = FENCE_LINE_RE.match(stripped) if stripped.startswith(("```", "~~~")) else None
            if fm:
                in_fence = True
                fence_str = fm.group(1)
                out_lines.append(line)
                continue
            if line.startswith("## ") or line.startswith("### "):
                out_lines.append(f"#### {line.lstrip('#').lstrip()}")
                continue
        elif _is_closing_fence(stripped, fence_str):
            in_fence = False
            fence_str = ""
        out_lines.append(line)
    if in_fence:
        out_lines.append(fence_str)
    return "\n".join(out_lines)


def _clean_yaml_scalar(value):
    """Sanitize a scalar value for single-line YAML frontmatter without mangling pipes."""
    text = ANSI_ESCAPE_RE.sub("", str(value))
    text = UNICODE_LINE_SEP_RE.sub(" ", text)
    return CTRL_CHARS_RE.sub(" ", text).strip()


def _yaml_double_quoted(value):
    """Emit a safe double-quoted YAML scalar using stdlib JSON encoding."""
    import json

    return json.dumps(_clean_yaml_scalar(value), ensure_ascii=False)


def _extract_brief_field(payload, parameters, key):
    """Read a structured brief metadata field from payload or parameters dict."""
    val = payload.get(key)
    if val is None or val == "":
        val = parameters.get(key)
    if val is None or val == "":
        return None
    return _clean_yaml_scalar(_redact_secrets(val))


def format_brief_markdown(payload, style_config=None):
    """Render a structured companion Markdown brief (schema 1) from a validated JSON payload."""
    if not isinstance(payload, dict):
        raise UserError("Brief payload must be a JSON object.")

    style = (
        _clean_yaml_scalar(_redact_secrets(payload.get("style") or (style_config or {}).get("name") or "visualkan"))
        or "visualkan"
    )
    from datetime import datetime, timezone

    created_at = (
        _clean_yaml_scalar(
            _redact_secrets(
                payload.get("created_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            )
        )
        or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    agent_harness = _clean_yaml_scalar(_redact_secrets(payload.get("agent_harness") or "unknown")) or "unknown"
    llm_model = _clean_yaml_scalar(_redact_secrets(payload.get("llm_model") or "unknown")) or "unknown"
    route = _clean_yaml_scalar(_redact_secrets(payload.get("route") or "unknown")) or "unknown"
    provider = _clean_yaml_scalar(_redact_secrets(payload.get("provider") or "none")) or "none"
    image_model = _clean_yaml_scalar(_redact_secrets(payload.get("image_model") or "unknown")) or "unknown"

    outputs = _sanitize_basename_list(payload.get("outputs"))
    raw_context = payload.get("context")
    context: dict[str, Any] = raw_context if isinstance(raw_context, dict) else {}
    user_prompt = _redact_secrets(str(context.get("user_prompt") or payload.get("user_prompt") or "").strip())
    context_notes = _redact_secrets(str(context.get("notes") or "").strip())
    context_files = _sanitize_basename_list(
        context.get("files") if "files" in context else payload.get("context_files")
    )
    parameters: dict[str, Any] = (
        payload["parameters"] if isinstance(payload.get("parameters"), dict) else {}
    )
    spec = _redact_secrets(str(payload.get("spec") or "").strip())

    raw_prompts = payload.get("final_prompts")
    final_prompts: list[str] = []
    if isinstance(raw_prompts, list):
        final_prompts = [
            _redact_secrets(str(p).strip())
            for p in raw_prompts
            if isinstance(p, str) and p.strip()
        ]
    elif isinstance(payload.get("final_prompt"), str) and payload["final_prompt"].strip():
        final_prompts = [_redact_secrets(payload["final_prompt"].strip())]

    if not (user_prompt or spec or final_prompts):
        raise UserError("Brief payload must include user_prompt, spec, or final_prompts.")

    raw_options_val = payload.get("options")
    raw_options: dict[str, Any] = raw_options_val if isinstance(raw_options_val, dict) else {}
    options: dict[str, str] = {}
    for opt_key in BRIEF_OPTION_KEYS:
        val = raw_options.get(opt_key)
        if val is None or val == "":
            val = _extract_brief_field(payload, parameters, opt_key)
        if val is not None and val != "":
            options[opt_key] = _clean_yaml_scalar(_redact_secrets(val))

    lines = [
        "---",
        f"brief_schema: {_yaml_double_quoted(BRIEF_SCHEMA_VERSION)}",
        f"created_at: {_yaml_double_quoted(created_at)}",
        f"style: {_yaml_double_quoted(style)}",
        f"agent_harness: {_yaml_double_quoted(agent_harness)}",
        f"llm_model: {_yaml_double_quoted(llm_model)}",
        f"route: {_yaml_double_quoted(route)}",
        f"provider: {_yaml_double_quoted(provider)}",
        f"image_model: {_yaml_double_quoted(image_model)}",
    ]
    for top_key in BRIEF_TOP_LEVEL_KEYS:
        top_val = _extract_brief_field(payload, parameters, top_key)
        if top_val:
            lines.append(f"{top_key}: {_yaml_double_quoted(top_val)}")
    if options:
        lines.append("options:")
        for opt_key, opt_val in options.items():
            lines.append(f"  {opt_key}: {_yaml_double_quoted(opt_val)}")
    lines.extend(
        [
            "---",
            "",
            "# Visualkan run brief",
            "",
            "## Outputs",
            "",
        ]
    )
    if outputs:
        for name in outputs:
            lines.append(f"- {_escape_inline_code(name)}")
    else:
        lines.append("- None recorded")

    prompt_body = user_prompt or "(none)"
    prompt_fence = _fence_for_text(prompt_body)
    lines.extend(["", "## Context input", ""])
    lines.extend(["### User prompt", "", f"{prompt_fence}text", prompt_body, prompt_fence])
    if context_notes:
        lines.extend(["", "### Context notes", "", _neutralize_prose_block(context_notes)])
    lines.extend(["", "### Referenced files (names only)", ""])
    if context_files:
        for fname in context_files:
            lines.append(f"- {_escape_inline_code(fname)}")
    else:
        lines.append("- None")

    lines.extend(["", "## Parameters", ""])
    if parameters:
        lines.extend(["| Parameter | Value |", "| --- | --- |"])
        for key, val in parameters.items():
            lines.append(f"| {_escape_inline_code(key)} | {_escape_inline_code(_redact_secrets(val))} |")
    else:
        lines.append("None recorded.")

    safe_spec = _neutralize_prose_block(spec) if spec else "None recorded."
    lines.extend(["", "## Visual specification", "", safe_spec])

    if len(final_prompts) > 1:
        lines.extend(["", "## Final image prompts", ""])
        total = len(final_prompts)
        for idx, prompt_text in enumerate(final_prompts, start=1):
            frame_fence = _fence_for_text(prompt_text)
            lines.extend(
                [f"### Frame {idx} of {total}", "", f"{frame_fence}text", prompt_text, frame_fence, ""]
            )
    else:
        final_body = final_prompts[0] if final_prompts else "(none)"
        final_fence = _fence_for_text(final_body)
        lines.extend(["", "## Final image prompt", "", f"{final_fence}text"])
        lines.append(final_body)
        lines.extend([final_fence, ""])

    return "\n".join(lines).rstrip() + "\n"


def _parse_yaml_scalar(raw):
    """Parse a double-quoted JSON scalar, single-quoted string, or bare scalar."""
    text = raw.strip()
    if not text:
        return ""
    if text.startswith('"') and text.endswith('"'):
        import json

        try:
            decoded = json.loads(text)
            return decoded if isinstance(decoded, str) else str(decoded)
        except json.JSONDecodeError:
            return text[1:-1]
    if text.startswith("'") and text.endswith("'"):
        return text[1:-1].replace("''", "'")
    return text


def _extract_fenced_block(section_text):
    """Extract the first fenced code block body from Markdown text, supporting variable fence lengths."""
    lines = section_text.splitlines()
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        m = FENCE_LINE_RE.match(stripped) if stripped.startswith(("```", "~~~")) else None
        if m:
            fence = m.group(1)
            body_lines: list[str] = []
            i += 1
            while i < len(lines):
                if _is_closing_fence(lines[i].strip(), fence):
                    return "\n".join(body_lines).strip()
                body_lines.append(lines[i])
                i += 1
            return "\n".join(body_lines).strip()
        i += 1
    return ""


def _split_markdown_sections(body, level=2):
    """Split Markdown body by heading level (## or ###), ignoring headings inside fences."""
    marker = "#" * level + " "
    sections: dict[str, list[str]] = {}
    current_name: str | None = None
    in_fence = False
    fence_str = ""
    for line in body.splitlines():
        stripped = line.strip()
        if not in_fence:
            fm = FENCE_LINE_RE.match(stripped) if stripped.startswith(("```", "~~~")) else None
            if fm:
                in_fence = True
                fence_str = fm.group(1)
        elif _is_closing_fence(stripped, fence_str):
            in_fence = False
            fence_str = ""
        if not in_fence and line.startswith(marker) and not line.startswith("#" * (level + 1)):
            current_name = line[len(marker) :].strip()
            sections[current_name] = []
            continue
        if current_name is not None:
            sections[current_name].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def _strip_inline_code_cell(cell):
    text = cell.strip()
    if not text.startswith("`"):
        return text
    m = INLINE_CODE_RE.fullmatch(text)
    if m:
        return m.group(2).strip()
    return text


def _parse_bullet_code_items(text):
    items: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        val = _strip_inline_code_cell(stripped[2:].strip())
        if val and val.lower() not in ("none", "none recorded"):
            items.append(val)
    return items


def parse_brief_markdown(text):
    """Parse a Visualkan companion Markdown brief (legacy schema 0 or schema 1)."""
    if not isinstance(text, str) or not text.strip():
        raise UserError("Brief content is empty.")
    normalized = text.replace("\r\n", "\n").lstrip("\ufeff")
    if not normalized.startswith("---\n"):
        raise UserError("Brief is missing opening YAML frontmatter delimiter ('---').")

    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        if normalized.endswith("\n---"):
            end_idx = len(normalized) - 4
            body = ""
        else:
            raise UserError("Brief is missing closing YAML frontmatter delimiter ('---').")
    else:
        body = normalized[end_idx + 5 :]

    fm_text = normalized[4:end_idx]
    frontmatter: dict[str, Any] = {}
    in_options = False
    for line in fm_text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if in_options and line[0] in (" ", "\t") and ":" in line:
            opt_key, opt_val = line.strip().split(":", 1)
            frontmatter.setdefault("options", {})[opt_key.strip()] = _parse_yaml_scalar(opt_val)
            continue
        in_options = False
        if ":" not in line:
            continue
        key, raw_val = line.split(":", 1)
        clean_key = key.strip()
        if clean_key == "options" and not raw_val.strip():
            frontmatter["options"] = {}
            in_options = True
            continue
        frontmatter[clean_key] = _parse_yaml_scalar(raw_val)

    raw_schema = frontmatter.get("brief_schema")
    brief_schema = str(raw_schema).strip() if raw_schema is not None and str(raw_schema).strip() else "0"
    if brief_schema not in SUPPORTED_BRIEF_SCHEMAS:
        raise UserError(
            f'Unsupported brief_schema "{brief_schema}". Supported schemas: {", ".join(SUPPORTED_BRIEF_SCHEMAS)}.'
        )

    sections = _split_markdown_sections(body, level=2)
    outputs = _parse_bullet_code_items(sections.get("Outputs", ""))

    context_subs = _split_markdown_sections(sections.get("Context input", ""), level=3)
    user_prompt = _extract_fenced_block(context_subs.get("User prompt", ""))
    if user_prompt == "(none)":
        user_prompt = ""
    context_notes = context_subs.get("Context notes", "").strip()
    referenced_files = _parse_bullet_code_items(
        context_subs.get("Referenced files (names only)", "")
    )

    parameters: dict[str, str] = {}
    for line in sections.get("Parameters", "").splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cols = [c.strip() for c in stripped[1:-1].split("|")]
        if len(cols) != 2:
            continue
        if cols[0].lower() == "parameter" and cols[1].lower() == "value":
            continue
        if set(cols[0].replace("-", "").strip()) == set() and set(cols[1].replace("-", "").strip()) == set():
            continue
        parameters[_strip_inline_code_cell(cols[0])] = _strip_inline_code_cell(cols[1])

    spec = sections.get("Visual specification", "").strip()
    if spec == "None recorded.":
        spec = ""

    final_prompts: list[str] = []
    if "Final image prompts" in sections:
        frame_subs = _split_markdown_sections(sections["Final image prompts"], level=3)
        for frame_body in frame_subs.values():
            extracted = _extract_fenced_block(frame_body)
            if extracted and extracted != "(none)":
                final_prompts.append(extracted)
    elif "Final image prompt" in sections:
        extracted = _extract_fenced_block(sections["Final image prompt"])
        if extracted and extracted != "(none)":
            final_prompts.append(extracted)

    return {
        "untrusted_data": True,
        "brief_schema": brief_schema,
        "frontmatter": frontmatter,
        "outputs": outputs,
        "user_prompt": user_prompt,
        "context_notes": context_notes,
        "referenced_files": referenced_files,
        "parameters": parameters,
        "spec": spec,
        "final_prompts": final_prompts,
    }


# --- themes.py ---

def get_theme_presets():
    """Return baked THEME_PRESETS or load src/shared/themes/presets.json in dev mode."""
    if THEME_PRESETS is not None:
        return THEME_PRESETS
    import json
    from pathlib import Path

    here = Path(__file__).resolve().parent
    presets_path = here / "themes" / "presets.json"
    if not presets_path.is_file():
        presets_path = here.parent / "themes" / "presets.json"
    try:
        return json.loads(presets_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise UserError(f"Could not load theme presets {presets_path.name}: {err}") from None


def _parse_hex_color(raw):
    """Validate #RGB or #RRGGBB hex color and normalize to uppercase #RRGGBB."""
    if not isinstance(raw, str):
        raise UserError(f'Invalid hex color "{raw}". Expected #RGB or #RRGGBB.')
    val = raw.strip()
    if not HEX_COLOR_RE.fullmatch(val):
        raise UserError(f'Invalid hex color "{raw}". Expected #RGB or #RRGGBB.')
    if len(val) == 4:
        return "#" + "".join(ch * 2 for ch in val[1:]).upper()
    return val.upper()


def _hex_to_rgb(hex_color):
    norm = _parse_hex_color(hex_color)
    return int(norm[1:3], 16), int(norm[3:5], 16), int(norm[5:7], 16)


def _rgb_to_hex(r, g, b):
    return f"#{max(0, min(255, round(r))):02X}{max(0, min(255, round(g))):02X}{max(0, min(255, round(b))):02X}"


def _relative_luminance(hex_color):
    r, g, b = _hex_to_rgb(hex_color)

    def _chan(c):
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b)


def contrast_ratio(hex1, hex2):
    """Compute WCAG 2.1 contrast ratio between two hex colors."""
    l1 = _relative_luminance(hex1)
    l2 = _relative_luminance(hex2)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def _hls_to_hex(h, lightness, s):
    import colorsys

    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, lightness)), max(0.0, min(1.0, s)))
    return _rgb_to_hex(r * 255.0, g * 255.0, b * 255.0)


def derive_theme_from_color(primary_hex, mode="light"):
    """Derive a 7-token palette from one primary hex color with WCAG >=7:1 body text contrast."""
    import colorsys

    if mode not in ("light", "dark"):
        raise UserError(f'Unknown theme mode "{mode}". Choose "light" or "dark".')
    norm = _parse_hex_color(primary_hex)
    r, g, b = _hex_to_rgb(norm)
    h, lightness, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    tint_s = min(s, 0.22)
    accent_s = max(0.35, min(s, 0.85)) if s >= 0.08 else s

    if mode == "light":
        bg = _hls_to_hex(h, 0.975, tint_s)
        surface = "#FFFFFF"
        text = _hls_to_hex(h, 0.10, min(tint_s, 0.25))
        muted = _hls_to_hex(h, 0.31, min(tint_s, 0.20))
        border = _hls_to_hex(h, 0.82, min(tint_s, 0.18))
        if contrast_ratio(text, bg) < 7.0 or contrast_ratio(text, surface) < 7.0:
            text = "#0F172A"
        accent = norm
        acc_l = lightness
        while contrast_ratio(accent, bg) < 4.5 and acc_l > 0.08:
            acc_l = max(0.08, acc_l - 0.04)
            accent = _hls_to_hex(h, acc_l, accent_s)
        if contrast_ratio(accent, bg) < 4.5:
            accent = text
        acc2_l = min(acc_l, 0.38)
        accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.72))
        while contrast_ratio(accent2, bg) < 4.5 and acc2_l > 0.08:
            acc2_l = max(0.08, acc2_l - 0.04)
            accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.72))
        if contrast_ratio(accent2, bg) < 4.5:
            accent2 = text
    else:
        bg = _hls_to_hex(h, 0.10, min(tint_s, 0.28))
        surface = _hls_to_hex(h, 0.16, min(tint_s, 0.26))
        text = _hls_to_hex(h, 0.96, min(tint_s, 0.15))
        muted = _hls_to_hex(h, 0.79, min(tint_s, 0.18))
        border = _hls_to_hex(h, 0.29, min(tint_s, 0.22))
        if contrast_ratio(text, bg) < 7.0 or contrast_ratio(text, surface) < 7.0:
            text = "#F8FAFC"
        accent = norm
        acc_l = lightness
        while contrast_ratio(accent, bg) < 4.5 and acc_l < 0.92:
            acc_l = min(0.92, acc_l + 0.04)
            accent = _hls_to_hex(h, acc_l, accent_s)
        if contrast_ratio(accent, bg) < 4.5:
            accent = text
        acc2_l = max(acc_l, 0.65)
        accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.75))
        while contrast_ratio(accent2, bg) < 4.5 and acc2_l < 0.92:
            acc2_l = min(0.92, acc2_l + 0.04)
            accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.75))
        if contrast_ratio(accent2, bg) < 4.5:
            accent2 = text

    return {
        "bg": bg,
        "surface": surface,
        "text": text,
        "muted": muted,
        "accent": accent,
        "accent2": accent2,
        "border": border,
    }


def parse_theme_profile(text):
    """Parse a strict JSON or Markdown key: #HEX theme profile with zero unsafe CSS/URLs."""
    if not isinstance(text, str) or not text.strip():
        raise UserError("Theme profile is empty.")
    stripped = text.strip()
    palette: dict[str, str] = {}
    if stripped.startswith("{"):
        import json

        try:
            loaded = json.loads(stripped)
        except json.JSONDecodeError as err:
            raise UserError(f"Theme profile JSON is invalid: {err}") from None
        if not isinstance(loaded, dict):
            raise UserError("Theme profile JSON must be an object mapping token names to hex colors.")
        for key, val in loaded.items():
            clean_key = str(key).strip().lower().removeprefix("--vk-")
            if clean_key not in THEME_TOKENS:
                raise UserError(
                    f'Unknown theme token "{key}". Allowed tokens: {", ".join(THEME_TOKENS)}.'
                )
            palette[clean_key] = _parse_hex_color(val)
    else:
        for line in stripped.splitlines():
            clean_line = line.strip().lstrip("-* ").strip()
            if not clean_line or clean_line.startswith("#") or clean_line.startswith("<!--"):
                continue
            if ":" not in clean_line:
                continue
            key_raw, val_raw = clean_line.split(":", 1)
            clean_key = key_raw.strip().strip("`").lower().removeprefix("--vk-")
            if clean_key not in THEME_TOKENS:
                continue
            clean_val = val_raw.strip().strip("`\"'")
            palette[clean_key] = _parse_hex_color(clean_val)

    if not palette:
        raise UserError(
            f"Theme profile contained no valid token entries. Allowed tokens: {', '.join(THEME_TOKENS)}."
        )
    return palette


def _prefix_svg_ids(root, id_prefix):
    """Prefix all element IDs and update matching #id and url(#id) references inside SVG XML."""
    if not ID_PREFIX_RE.fullmatch(id_prefix):
        raise UserError(
            f'Invalid --id-prefix "{id_prefix}". Start with a letter and use only letters, digits, _ or - (max 32 chars).'
        )
    prefix_dash = f"{id_prefix}-"
    id_map: dict[str, str] = {}
    for elem in root.iter():
        old_id = elem.attrib.get("id")
        if old_id and not old_id.startswith(prefix_dash):
            new_id = f"{prefix_dash}{old_id}"
            id_map[old_id] = new_id
            elem.attrib["id"] = new_id

    if not id_map:
        return

    def _replace_url_ref(match):
        old_ref = match.group(1)
        new_ref = id_map.get(old_ref, old_ref)
        return f"url(#{new_ref})"

    uri_attrs = URI_ATTRS
    pres_attrs = PRESENTATION_URL_ATTRS
    url_hash_re = URL_HASH_REF_RE
    for elem in root.iter():
        attrib = elem.attrib
        if not attrib:
            continue
        for attr, val in attrib.items():
            if not val:
                continue
            local_attr = (
                attr.rsplit("}", 1)[-1].lower()
                if "}" in attr
                else (attr if attr.islower() else attr.lower())
            )
            if local_attr in uri_attrs and val[0] == "#":
                old_ref = val[1:]
                new_ref = id_map.get(old_ref)
                if new_ref is not None:
                    attrib[attr] = f"#{new_ref}"
            elif local_attr in pres_attrs and "url(#" in val:
                attrib[attr] = url_hash_re.sub(_replace_url_ref, val)


def ensure_accessible_svg(root, title=None, id_prefix=None):
    """Set role='img', ensure <title> when provided, and optionally prefix internal IDs."""
    root.attrib["role"] = "img"
    if title is not None:
        clean_title = _clean_yaml_scalar(_redact_secrets(title))
        if clean_title:
            existing_title = next(
                (child for child in list(root) if _local_xml_name(child.tag) == "title"),
                None,
            )
            if existing_title is not None:
                existing_title.text = clean_title
            else:
                import xml.etree.ElementTree as ET

                tag_prefix = ""
                if root.tag.startswith("{") and "}" in root.tag:
                    tag_prefix = root.tag[: root.tag.index("}") + 1]
                title_elem = ET.Element(f"{tag_prefix}title")
                title_elem.text = clean_title
                root.insert(0, title_elem)
    if id_prefix is not None:
        _prefix_svg_ids(root, id_prefix)


def _extract_existing_vk_tokens(root):
    """Collect any existing --vk-* hex values from inline svg style or <style> :root blocks."""
    existing: dict[str, str] = {}
    root_style = root.attrib.get("style", "")
    for var_name, hex_val in CSS_VAR_DEF_RE.findall(root_style):
        existing[var_name.removeprefix("--vk-").lower()] = _parse_hex_color(hex_val)
    for elem in root.iter():
        if _local_xml_name(elem.tag) == "style" and elem.text:
            for var_name, hex_val in CSS_VAR_DEF_RE.findall(elem.text):
                role = var_name.removeprefix("--vk-").lower()
                existing.setdefault(role, _parse_hex_color(hex_val))
    return existing


def _merge_style_css_vars(existing_style, palette):
    """Replace or append safe --vk-* CSS custom properties on an inline style attribute."""
    kept: list[str] = []
    for part in existing_style.split(";"):
        piece = part.strip()
        if not piece or ":" not in piece:
            continue
        prop = piece.split(":", 1)[0].strip().lower()
        if prop.startswith("--vk-"):
            continue
        kept.append(piece)
    for role in THEME_TOKENS:
        if role in palette:
            kept.append(f"--vk-{role}:{palette[role]}")
    return ";".join(kept)


def retheme_svg(data, palette, title=None, id_prefix=None):
    """Retheme standalone SVG using safe inline --vk-* vars, accessible tags, and sanitize_svg."""
    if not isinstance(palette, dict) or not palette:
        raise UserError("Retheme palette must be a non-empty mapping of token names to hex colors.")
    normalized_palette: dict[str, str] = {}
    for key, val in palette.items():
        clean_key = str(key).strip().lower().removeprefix("--vk-")
        if clean_key not in THEME_TOKENS:
            raise UserError(
                f'Unknown theme token "{key}". Allowed tokens: {", ".join(THEME_TOKENS)}.'
            )
        normalized_palette[clean_key] = _parse_hex_color(val)

    try:
        text = data.decode("utf-8").lstrip("\ufeff")
    except UnicodeDecodeError:
        raise UserError("Input SVG is not valid UTF-8.") from None

    if "<!" in text and SVG_DOCTYPE_RE.search(text):
        raise UserError("Refusing SVG containing DOCTYPE or ENTITY declarations.")

    import xml.etree.ElementTree as ET

    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise UserError(f"Input SVG is malformed XML: {err}") from None

    if _local_xml_name(root.tag) != "svg":
        raise UserError("Input XML root element is not <svg>.")

    old_tokens = _extract_existing_vk_tokens(root)
    old_hex_to_role: dict[str, str] = {}
    for role, old_hex in old_tokens.items():
        if role in normalized_palette:
            old_hex_to_role.setdefault(old_hex, role)

    root.attrib["style"] = _merge_style_css_vars(root.attrib.get("style", ""), normalized_palette)

    def _replace_var_fallback(match):
        var_name = match.group(1)
        role = var_name.removeprefix("--vk-").lower()
        new_hex = normalized_palette.get(role)
        if new_hex:
            return f"var({var_name}, {new_hex})"
        return match.group(0)

    hex_re = HEX_COLOR_RE
    var_call_re = CSS_VAR_CALL_RE
    for elem in root.iter():
        attrib = elem.attrib
        if not attrib:
            continue
        role_attr = attrib.get("data-vk-role", "").strip().lower()
        for attr in ("fill", "stroke"):
            raw_val = attrib.get(attr)
            if raw_val is None:
                continue
            val = raw_val.strip()
            if "var(--vk-" in val.lower():
                attrib[attr] = var_call_re.sub(_replace_var_fallback, val)
                continue
            if role_attr in normalized_palette and val.lower() != "none":
                attrib[attr] = normalized_palette[role_attr]
                continue
            if val.startswith("#") and hex_re.fullmatch(val):
                norm_val = "#" + "".join(ch * 2 for ch in val[1:]).upper() if len(val) == 4 else val.upper()
                mapped_role = old_hex_to_role.get(norm_val)
                if mapped_role and mapped_role in normalized_palette:
                    attrib[attr] = normalized_palette[mapped_role]

    ensure_accessible_svg(root, title=title, id_prefix=id_prefix)
    _sanitize_svg_root(root)
    return _serialize_svg_root(root)


# --- providers.py ---

def call_provider(
    provider,
    model,
    prompt,
    size,
    output_format,
    env,
    models_config=None,
    quality="high",
    ref_images=None,
):
    """Call the selected provider endpoint with header-only authentication."""
    cfg = models_config or get_models_config()
    if quality not in QUALITY_MAP_OPENAI:
        choices = ", ".join(QUALITY_MAP_OPENAI)
        raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')
    mode = format_to_mode(output_format)
    timeout = _model_timeout_seconds(cfg, mode, provider, model)
    refs: list[dict[str, Any]] = list(ref_images or [])
    if refs:
        validate_refs_for_model(len(refs), model, cfg)
        if (
            model == "sourceful/riverflow-v2.6-pro"
            and sum(len(r["data"]) for r in refs) > MAX_RIVERFLOW_REF_BYTES
        ):
            raise UserError(
                f'Total reference image size exceeds Riverflow body cap ({MAX_RIVERFLOW_REF_BYTES} bytes).'
            )

    if provider == "openai":
        api_key = _env_str(env, cfg["providers"]["openai"]["env"])
        if not api_key:
            raise UserError("OPENAI_API_KEY is not set.")
        if refs:
            edits_endpoint = cfg["providers"]["openai"].get(
                "edits_url_template", "https://api.openai.com/v1/images/edits"
            )
            fields = [
                ("model", model),
                ("prompt", prompt),
                ("size", size),
                ("quality", QUALITY_MAP_OPENAI[quality]),
                ("output_format", output_format),
            ]
            field_name = "image[]" if len(refs) > 1 else "image"
            files = [(field_name, r["filename"], r["mime_type"], r["data"]) for r in refs]
            return post_multipart(
                edits_endpoint,
                fields,
                files,
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=timeout,
            )
        endpoint = _provider_url(cfg, "openai")
        return post_json(
            endpoint,
            {
                "model": model,
                "prompt": prompt,
                "size": size,
                "quality": QUALITY_MAP_OPENAI[quality],
                "output_format": output_format,
            },
            {"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )

    if provider == "gemini":
        api_key = _env_str(env, cfg["providers"]["gemini"]["env"])
        if not api_key:
            raise UserError("GEMINI_API_KEY is not set.")
        if quality != "high":
            print(
                f"Note: Gemini does not support --quality; ignoring --quality {quality}.",
                file=sys.stderr,
            )
        endpoint = _provider_url(cfg, "gemini", model=model)
        format_note = (
            " Output valid standalone SVG XML (<svg ...>...</svg>)."
            if output_format == "svg"
            else ""
        )
        parts: list[dict[str, Any]] = [
            {
                "text": (
                    f"{prompt}\n\nRender at approximately {size} pixels."
                    f"{format_note}"
                )
            }
        ]
        if refs:
            import base64

            for ref in refs:
                parts.append(
                    {
                        "inlineData": {
                            "mimeType": ref["mime_type"],
                            "data": base64.b64encode(ref["data"]).decode("ascii"),
                        }
                    }
                )
        return post_json(
            endpoint,
            {
                "contents": [{"parts": parts}],
                "generationConfig": {
                    "responseModalities": ["TEXT", "IMAGE"],
                    "imageConfig": {"aspectRatio": size_to_aspect(size)},
                },
            },
            headers={"x-goog-api-key": api_key},
            timeout=timeout,
        )

    if provider == "openrouter":
        api_key = _env_str(env, cfg["providers"]["openrouter"]["env"])
        if not api_key:
            raise UserError("OPENROUTER_API_KEY is not set.")
        endpoint = _provider_url(cfg, "openrouter")
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "aspect_ratio": size_to_aspect(size),
            "size": size,
            "output_format": output_format,
        }
        if refs:
            import base64

            payload["input_references"] = [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": (
                            f"data:{ref['mime_type']};base64,"
                            f"{base64.b64encode(ref['data']).decode('ascii')}"
                        )
                    },
                }
                for ref in refs
            ]
        catalog = cfg.get("catalog")
        meta = catalog.get(model) if isinstance(catalog, dict) else None
        tiers = meta.get("quality_tiers") if isinstance(meta, dict) else None
        if isinstance(tiers, list):
            if not tiers:
                if quality != "high":
                    print(
                        f'Note: "{model}" does not support --quality; ignoring --quality {quality}.',
                        file=sys.stderr,
                    )
            elif quality in tiers:
                payload["quality"] = QUALITY_MAP_API[quality]
            else:
                payload["quality"] = "high"
                print(
                    f'Note: "{model}" supports low/high quality only; mapping --quality {quality} to "high".',
                    file=sys.stderr,
                )
        else:
            payload["quality"] = QUALITY_MAP_API[quality]
        return post_json(
            endpoint,
            payload,
            {"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )

    choices = ", ".join(cfg["providers_order"])
    raise UserError(f'Unknown provider "{provider}". Choose one of: {choices}.')


def extract_image(provider, body, output_format="png"):
    """Extract base64, raw bytes, or HTTPS download URL from provider response JSON."""
    if not isinstance(body, dict):
        return None
    if provider == "gemini":
        candidates = body.get("candidates")
        first_candidate = (
            candidates[0] if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict) else {}
        )
        content = first_candidate.get("content")
        raw_parts = content.get("parts") if isinstance(content, dict) else None
        parts: list[Any] = raw_parts if isinstance(raw_parts, list) else []
        if output_format == "svg":
            svg_inline = next(
                (
                    p
                    for p in parts
                    if isinstance(p, dict)
                    and isinstance(p.get("inlineData"), dict)
                    and p["inlineData"].get("data")
                    and str(p["inlineData"].get("mimeType") or "").lower().startswith("image/svg+xml")
                ),
                None,
            )
            if svg_inline:
                inline = svg_inline["inlineData"]
                return {"b64": inline["data"], "mediaType": inline.get("mimeType")}
            for item in parts:
                text = item.get("text") if isinstance(item, dict) else None
                if isinstance(text, str):
                    svg = _extract_svg_from_text(text)
                    if svg:
                        return {"bytes": svg.encode("utf-8"), "mediaType": "image/svg+xml"}
        part = next(
            (
                p
                for p in parts
                if isinstance(p, dict)
                and isinstance(p.get("inlineData"), dict)
                and p["inlineData"].get("data")
            ),
            None,
        )
        if part:
            inline = part["inlineData"]
            return {"b64": inline["data"], "mediaType": inline.get("mimeType")}
        prompt_feedback = body.get("promptFeedback")
        block_reason = prompt_feedback.get("blockReason") if isinstance(prompt_feedback, dict) else None
        finish_reason = first_candidate.get("finishReason")
        if block_reason:
            raise UserError(f"Gemini blocked generation ({block_reason}).")
        if finish_reason == "STOP":
            raise UserError("Gemini finished without returning image data (finishReason=STOP).")
        if finish_reason:
            raise UserError(f"Gemini stopped generation ({finish_reason}).")
        return None

    data = body.get("data")
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        return None
    first = data[0]
    media_type = first.get("media_type")
    if first.get("b64_json"):
        return {"b64": first["b64_json"], "mediaType": media_type}
    if first.get("url"):
        return {"url": first["url"], "mediaType": media_type}
    return None


def _format_release_date(created):
    if isinstance(created, (int, float)) and created > 0:
        from datetime import datetime, timezone

        try:
            return datetime.fromtimestamp(created, tz=timezone.utc).strftime("%Y-%m-%d")
        except (OverflowError, OSError, ValueError):
            return "unknown"
    return "unknown"


def _valid_price_number(value):
    if value is None or value == "":
        return None
    text = str(value).strip()
    if PRICING_NUM_RE.fullmatch(text):
        return text
    return None


def _is_zero_price(text):
    try:
        return float(text) == 0.0
    except ValueError:
        return False


def _format_pricing(pricing):
    if not isinstance(pricing, dict) or not pricing:
        return "unlisted"
    saw_numeric = False
    parts = []
    img_cost = _valid_price_number(pricing.get("image"))
    if img_cost is not None:
        saw_numeric = True
        if not _is_zero_price(img_cost):
            parts.append(f"${img_cost}/image")
    mp_cost = _valid_price_number(pricing.get("megapixel"))
    if mp_cost is not None:
        saw_numeric = True
        if not _is_zero_price(mp_cost):
            parts.append(f"${mp_cost}/MP")
    img_tok = _valid_price_number(pricing.get("image_output")) or _valid_price_number(
        pricing.get("image_token")
    )
    if img_tok is not None:
        saw_numeric = True
        if not _is_zero_price(img_tok):
            parts.append(f"${float(img_tok) * 1_000_000:.2f}/1M img-tok")
    p_cost = _valid_price_number(pricing.get("prompt"))
    c_cost = _valid_price_number(pricing.get("completion"))
    if p_cost is not None or c_cost is not None:
        saw_numeric = True
        if (p_cost is not None and not _is_zero_price(p_cost)) or (
            c_cost is not None and not _is_zero_price(c_cost)
        ):
            parts.append(f"in:{p_cost or '?'} out:{c_cost or '?'}/tok")
    if parts:
        return _clean_md_cell(", ".join(dict.fromkeys(parts)))
    return "free" if saw_numeric else "unlisted"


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
            "OpenRouter dynamic discovery is disabled for SVG generation. "
            f"Use one of the curated {mode} models."
        )
    cfg = models_config or get_models_config()
    endpoints = cfg["providers"]["openrouter"]["discovery_endpoints"]
    headers = {}
    api_key = _env_str(env, "OPENROUTER_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    last_error = None
    for url in endpoints:
        try:
            payload = get_json(url, headers=headers, timeout=DISCOVERY_TIMEOUT_SECONDS)
            items = payload.get("data") if isinstance(payload, dict) else payload
            if isinstance(items, list) and items:
                rows = format_openrouter_models(items)
                if rows:
                    return rows
        except UserError as err:
            last_error = err
            continue
    if last_error is not None:
        raise last_error
    return []


def _normalize_model_id(name):
    return name.strip().lower().split("/", 1)[-1]


def _warn_if_model_mismatch(provider, requested_model, body):
    """Emit a non-blocking stderr warning when a provider reports a different model."""
    if not isinstance(body, dict):
        return
    returned = body.get("model")
    if not returned and provider == "gemini":
        returned = body.get("modelVersion")
        if not returned:
            candidates = body.get("candidates")
            if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict):
                returned = candidates[0].get("modelVersion")
    if not isinstance(returned, str) or not returned.strip():
        return
    req_norm = _normalize_model_id(requested_model)
    ret_norm = _normalize_model_id(returned)
    if (
        ret_norm == req_norm
        or ret_norm.startswith(req_norm + "-")
        or ret_norm.startswith(req_norm + ":")
    ):
        return
    print(
        f'Warning: requested model "{requested_model}" on {provider}, '
        f'but response reported "{returned.strip()}".',
        file=sys.stderr,
    )


def _decode_strict_base64(raw_b64):
    """Strictly decode a base64 string, stripping whitespace while rejecting invalid chars."""
    import binascii

    if not isinstance(raw_b64, str):
        raise UserError("Provider returned invalid base64 image data.")
    try:
        return binascii.a2b_base64(raw_b64, strict_mode=True)
    except (binascii.Error, ValueError):
        pass
    try:
        stripped = raw_b64.encode("ascii").translate(None, B64_WS_BYTES)
    except UnicodeEncodeError:
        try:
            stripped = "".join(raw_b64.split()).encode("ascii")
        except UnicodeEncodeError as err:
            raise UserError(f"Provider returned invalid base64 image data: {err}") from None
    try:
        return binascii.a2b_base64(stripped, strict_mode=True)
    except (binascii.Error, ValueError) as err:
        raise UserError(f"Provider returned invalid base64 image data: {err}") from None


def _fetch_and_prepare_image(
    provider, model, prompt, size, output_format, env, cfg, quality="high", ref_images=None
):
    """Call provider, extract and decode/download bytes, verify format, and sanitize SVG."""
    body = call_provider(
        provider,
        model,
        prompt,
        size,
        output_format,
        env,
        cfg,
        quality=quality,
        ref_images=ref_images,
    )
    _warn_if_model_mismatch(provider, model, body)
    image = extract_image(provider, body, output_format=output_format)
    if not image:
        keys = ", ".join((body or {}).keys()) or "(none)"
        raise UserError(f"{provider} returned no image data. Response keys: {keys}")

    if image.get("bytes") is not None:
        data = image["bytes"]
    elif image.get("b64"):
        data = _decode_strict_base64(image["b64"])
    else:
        data = download_image(image["url"])

    ext = detect_format(data, image.get("mediaType"))
    verify_requested_format(output_format, ext)
    if ext == "svg":
        data = sanitize_svg(data)
    return data, ext


# --- cli.py ---

def sanitize_prefix(prefix):
    """Reject empty or path-traversal filename prefixes."""
    if not isinstance(prefix, str) or not prefix or prefix in (".", ".."):
        raise UserError(f'Invalid output prefix "{prefix}".')
    if "/" in prefix or "\\" in prefix or ".." in prefix or not PREFIX_RE.fullmatch(prefix):
        raise UserError(
            f'Invalid output prefix "{prefix}". Use only letters, numbers, dots, underscores, or hyphens.'
        )
    return prefix


def validate_output_dir(raw_output, skill_root=None, create=False):
    """Validate an output directory without allowing traversal, symlinks, or .git writes."""
    from pathlib import Path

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
        if os.path.islink(path_check):
            raise UserError(f'Refusing symlinked output path "{path_check}".')

    if any(part.lower() == ".git" for part in candidate.parts):
        raise UserError(f'Refusing to write inside a .git directory: "{candidate}".')

    resolved = candidate.resolve()
    if any(part.lower() == ".git" for part in resolved.parts):
        raise UserError(f'Refusing to write inside a .git directory: "{resolved}".')

    if skill_root is not None:
        root_resolved = Path(skill_root).resolve()
        if resolved == root_resolved or root_resolved in resolved.parents:
            raise UserError(f'Refusing to write inside the skill directory: "{resolved}".')

    if create:
        ensure_output_dir(resolved)
    return resolved


def ensure_output_dir(resolved_dir):
    """Create a pre-validated output directory and re-check it is not a symlink."""
    if os.path.islink(resolved_dir):
        raise UserError(f'Refusing symlinked output directory "{resolved_dir}".')
    try:
        resolved_dir.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        raise UserError(f'Could not create output directory "{resolved_dir}": {err}') from None
    if os.path.islink(resolved_dir):
        raise UserError(f'Refusing symlinked output directory "{resolved_dir}".')
    return resolved_dir


def _parse_frame_tuple(frame):
    """Parse and validate a frame tag into (idx, total) with 1 <= idx <= total."""
    if not isinstance(frame, str):
        raise UserError(f'Invalid --frame "{frame}". Expected format like 1of4.')
    match = FRAME_RE.fullmatch(frame)
    if not match:
        raise UserError(f'Invalid --frame "{frame}". Expected format like 1of4.')
    idx, total = int(match.group(1)), int(match.group(2))
    if idx > total:
        raise UserError(
            f'Invalid --frame "{frame}". Frame index {idx} exceeds total {total}.'
        )
    return idx, total


def validate_frame(frame):
    """Validate an optional --frame identifier like 1of4."""
    if frame is None:
        return None
    idx, total = _parse_frame_tuple(frame)
    return f"{idx}of{total}"


def validate_timestamp(timestamp):
    """Validate an optional --timestamp identifier in YYYYMMDD_HHMMSS format."""
    if timestamp is None:
        return None
    if not isinstance(timestamp, str) or not TIMESTAMP_RE.fullmatch(timestamp):
        raise UserError(
            f'Invalid --timestamp "{timestamp}". Expected format YYYYMMDD_HHMMSS.'
        )
    from datetime import datetime

    try:
        datetime.strptime(timestamp, TIMESTAMP_FORMAT)
    except ValueError:
        raise UserError(
            f'Invalid --timestamp "{timestamp}". Expected a valid calendar date and time.'
        ) from None
    return timestamp


def _path_occupied(path):
    """Return True if a path exists or is a dangling symlink."""
    from pathlib import Path

    p = Path(path)
    return p.exists() or os.path.islink(p)


def timestamped_output_path(
    directory, prefix, exists, ext="png", now=None, frame=None, timestamp=None
):
    """Build <prefix>_<yyyymmdd>_<hhmmss>[_f<frame>].<ext>, suffixing same-second collisions."""
    from datetime import datetime
    from pathlib import Path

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


def _store_flag(flags, key, value):
    if key in REPEATABLE_FLAGS:
        if not isinstance(value, str) or not value:
            raise UserError(f"--{key} PATH is required.")
        existing = flags.get(key)
        if existing is None:
            flags[key] = [value]
        else:
            existing.append(value)
        return
    if key in flags:
        raise UserError(f"Duplicate flag: --{key}")
    flags[key] = value


def parse_args(argv):
    """Split CLI arguments into --flag values and positional command tokens."""
    flags: dict[str, Any] = {}
    positional = []
    i = 0
    end_of_options = False
    while i < len(argv):
        arg = argv[i]
        if end_of_options:
            positional.append(arg)
            i += 1
            continue
        if arg == "--":
            end_of_options = True
            i += 1
            continue
        if arg.startswith("--"):
            body = arg[2:]
            if "=" in body:
                key, value = body.split("=", 1)
                _store_flag(flags, key, value)
            else:
                key = body
                nxt = argv[i + 1] if i + 1 < len(argv) else None
                if key in BOOL_FLAGS:
                    if nxt is not None and nxt.strip().lower() in BOOL_VALUE_TOKENS:
                        _store_flag(flags, key, nxt)
                        i += 1
                    else:
                        _store_flag(flags, key, True)
                elif nxt is None or nxt.startswith("--"):
                    _store_flag(flags, key, True)
                else:
                    _store_flag(flags, key, nxt)
                    i += 1
        else:
            positional.append(arg)
        i += 1
    return flags, positional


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
        from pathlib import Path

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
        from pathlib import Path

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
    """Write output bytes atomically without overwriting existing files or following symlinks."""
    import tempfile
    from pathlib import Path

    if os.path.islink(out_path):
        raise UserError(f'Refusing symlinked output file "{out_path}".')
    tmp_path: Path | None = None
    try:
        fd, tmp_name = tempfile.mkstemp(
            dir=out_path.parent, prefix=f".{out_path.name}.", suffix=".tmp"
        )
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
        try:
            os.link(tmp_path, out_path)
        except FileExistsError as err:
            raise UserError(f'Could not write output file "{out_path}": {err}') from None
        except OSError:
            # Filesystems without hard-link support fall back to exclusive create.
            with open(out_path, "xb") as fh:
                fh.write(data)
    except (FileExistsError, OSError) as err:
        raise UserError(f'Could not write output file "{out_path}": {err}') from None
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def _parse_bool_flag(flags, name):
    """Parse an optional boolean flag strictly (bare flag, true/1, false/0)."""
    val = flags.get(name)
    if val is None:
        return False
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        lowered = val.strip().lower()
        if lowered in ("true", "1"):
            return True
        if lowered in ("false", "0"):
            return False
    raise UserError(f'--{name} expects true/false (or no value), got "{val}".')


def _delete_temp_file_on_success(should_delete, path_obj):
    if should_delete and path_obj is not None and path_obj.is_file():
        path_obj.unlink(missing_ok=True)


def _parse_batch_frames(raw_text, style_config, variant=None):
    """Parse and pre-flight validate a batch-generate JSON payload before any API call."""
    import json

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
    seen_tuples = set()
    declared_totals = set()
    for idx, item in enumerate(raw_frames, start=1):
        if not isinstance(item, dict):
            raise UserError(f"Batch frame #{idx} must be a JSON object.")
        raw_prompt = item.get("prompt")
        if not isinstance(raw_prompt, str) or not raw_prompt.strip():
            raise UserError(f"Batch frame #{idx} must include a non-empty \"prompt\" string.")
        prompt_text = raw_prompt.strip()

        raw_frame = item.get("frame")
        frame_tuple = (
            _parse_frame_tuple(f"{idx}of{total}")
            if raw_frame is None
            else _parse_frame_tuple(raw_frame)
        )
        frame_tag = f"{frame_tuple[0]}of{frame_tuple[1]}"
        if frame_tuple in seen_tuples:
            raise UserError(f'Duplicate frame tag "{frame_tag}" in batch.')
        seen_tuples.add(frame_tuple)
        declared_totals.add(frame_tuple[1])
        frames.append({"frame": frame_tag, "prompt": prompt_text})

    if len(declared_totals) > 1:
        totals_list = ", ".join(str(t) for t in sorted(declared_totals))
        raise UserError(f"Mixed frame totals in batch ({totals_list}). Use one consistent total.")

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


def _prepare_generation_context(flags, env, style_config):
    """Validate shared generation flags and resolve provider, model, sizing, and output path."""
    from pathlib import Path

    output_format = _optional_str_flag(flags, "output-format") or "png"
    mode = format_to_mode(output_format)
    variant = _optional_str_flag(flags, "variant")
    requested_provider = _optional_str_flag(flags, "provider")
    requested_model = _optional_str_flag(flags, "model")
    device = resolve_device(_optional_str_flag(flags, "device"), style_config)
    size = resolve_size(_optional_str_flag(flags, "size"), style_config, device=device)
    quality = _optional_str_flag(flags, "quality") or "high"
    if quality not in QUALITY_MAP_OPENAI:
        choices = ", ".join(QUALITY_MAP_OPENAI)
        raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')
    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    prefix = sanitize_prefix(
        _optional_str_flag(flags, "prefix") or style_config.get("prefix", "visualkan")
    )
    provider = resolve_provider(requested_provider, mode, env)
    model = resolve_model(mode, provider, requested=requested_model, env=env)
    cfg = get_models_config()
    sizing = f"aspect {size_to_aspect(size)}" if provider == "openrouter" else size
    return {
        "output_format": output_format,
        "mode": mode,
        "variant": variant,
        "provider": provider,
        "model": model,
        "device": device,
        "size": size,
        "quality": quality,
        "out_dir": out_dir,
        "prefix": prefix,
        "cfg": cfg,
        "sizing": sizing,
    }


def cmd_status(flags, env=None):
    _validate_allowed_flags(flags, {"mode"})
    env = env if env is not None else os.environ
    mode = normalize_mode(_optional_str_flag(flags, "mode") or "standard")
    print(build_status_report(mode, env, style_config=STYLE_CONFIG))


def cmd_discover_openrouter(flags, env=None):
    _validate_allowed_flags(flags, {"mode"})
    env = env if env is not None else os.environ
    mode = normalize_mode(_optional_str_flag(flags, "mode") or "standard")
    rows = discover_openrouter_models(env, mode=mode)
    if not rows:
        print("No OpenRouter image models returned.")
        return
    print("Model ID | Provider | Release Date | Pricing")
    print("--- | --- | --- | ---")
    for row in rows:
        print(f"{row['id']} | {row['provider']} | {row['release_date']} | {row['pricing']}")
    print(
        "\nESTIMATE: Live OpenRouter prices may change without notice; "
        "verify current rates on openrouter.ai before large batches."
    )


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


def cmd_sanitize_svg(flags, stdin=None):
    from pathlib import Path

    _validate_allowed_flags(
        flags, {"input-file", "output", "prefix", "frame", "timestamp", "delete-input-file"}
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    input_path = Path(input_file) if input_file != "-" else None

    raw_data = _read_binary_input(input_file, stdin=stdin)
    actual_ext = detect_format(raw_data)
    if actual_ext != "svg":
        raise UserError(f'Expected SVG input, but detected "{actual_ext}" data instead.')
    cleaned = sanitize_svg(raw_data)

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
    prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
    frame = validate_frame(_optional_str_flag(flags, "frame"))
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(
        out_dir, prefix, _path_occupied, "svg", frame=frame, timestamp=timestamp
    )
    _write_exclusive_bytes(out_path, cleaned)
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_input_file, input_path)


def cmd_write_brief(flags, stdin=None):
    """Write a companion Markdown run brief safely with exclusive-create guards."""
    import json
    from pathlib import Path

    _validate_allowed_flags(
        flags, {"input-file", "output", "prefix", "timestamp", "delete-input-file"}
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    input_path = Path(input_file) if input_file != "-" else None

    raw_text = _read_prompt_input(input_file, stdin=stdin)
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as err:
        raise UserError(f"Brief input is not valid JSON: {err}") from None

    markdown_text = format_brief_markdown(payload, style_config=STYLE_CONFIG)

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
    prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(
        out_dir, prefix, _path_occupied, "md", timestamp=timestamp
    )
    _write_exclusive_bytes(out_path, markdown_text.encode("utf-8"))
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_input_file, input_path)


def cmd_read_brief(flags, stdin=None):
    """Parse a companion Markdown brief and apply optional rerun/override flags."""
    _validate_allowed_flags(
        flags, {"input-file", "style", "model", "size", "format", "language", "regenerate"}
    )
    input_file = _require_str_flag(flags, "input-file")
    raw_text = _read_prompt_input(input_file, stdin=stdin)
    parsed = parse_brief_markdown(raw_text)

    overrides: dict[str, Any] = {}
    for key in ("style", "model", "language"):
        val = _optional_str_flag(flags, key)
        if val is not None:
            overrides[key] = val

    raw_size = _optional_str_flag(flags, "size")
    if raw_size is not None:
        overrides["size"] = resolve_size(raw_size, STYLE_CONFIG or {})

    raw_format = _optional_str_flag(flags, "format")
    if raw_format is not None:
        format_to_mode(raw_format)
        overrides["format"] = raw_format

    raw_regen = _optional_str_flag(flags, "regenerate")
    regen_frame = None
    if raw_regen is not None:
        if not raw_regen.isascii() or not raw_regen.isdigit():
            raise UserError(f'--regenerate must be a positive integer frame number, got "{raw_regen}".')
        regen_frame = int(raw_regen)
        total_frames = len(parsed["final_prompts"])
        if regen_frame < 1 or regen_frame > total_frames:
            raise UserError(
                f"--regenerate {regen_frame} is out of range; brief contains {total_frames} prompt(s)."
            )
        overrides["regenerate"] = regen_frame

    fm = parsed["frontmatter"]
    params = parsed["parameters"]
    settings: dict[str, Any] = {
        "style": overrides.get("style") or fm.get("style") or params.get("style"),
        "model": overrides.get("model") or fm.get("image_model") or params.get("image_model"),
        "size": overrides.get("size") or fm.get("size") or params.get("size"),
        "format": overrides.get("format") or fm.get("format") or params.get("format"),
        "language": overrides.get("language") or fm.get("language") or params.get("language"),
        "quality": fm.get("quality") or params.get("quality"),
        "draw_feel": fm.get("draw_feel") or params.get("draw_feel"),
        "density": fm.get("density") or params.get("density"),
        "frames": fm.get("frames") or params.get("frames"),
        "options": fm.get("options") if isinstance(fm.get("options"), dict) else {},
    }
    parsed["overrides"] = overrides
    parsed["settings"] = settings
    if regen_frame is not None:
        parsed["regenerate_frame"] = regen_frame
        parsed["selected_prompt"] = parsed["final_prompts"][regen_frame - 1]

    import json

    print(json.dumps(parsed, indent=2, ensure_ascii=False))


def _resolve_retheme_palette(flags):
    """Resolve retheme-svg palette from exactly one input source."""
    preset_name = _optional_str_flag(flags, "preset")
    primary_color = _optional_str_flag(flags, "primary-color")
    palette_json = _optional_str_flag(flags, "palette")
    profile_file = _optional_str_flag(flags, "profile-file")
    chosen = [bool(preset_name), bool(primary_color), bool(palette_json), bool(profile_file)]
    if sum(chosen) != 1:
        raise UserError(
            "Provide exactly one of --preset, --primary-color, --palette, or --profile-file."
        )
    theme_mode = _optional_str_flag(flags, "mode") or "light"
    if theme_mode not in ("light", "dark"):
        raise UserError(f'Unknown --mode "{theme_mode}". Choose "light" or "dark".')

    if preset_name:
        presets_doc = get_theme_presets()
        presets = presets_doc.get("presets", {})
        if preset_name not in presets:
            allowed = ", ".join(sorted(presets))
            raise UserError(f'Unknown preset "{preset_name}". Choose one of: {allowed}.')
        return presets[preset_name][theme_mode]
    if primary_color:
        return derive_theme_from_color(primary_color, mode=theme_mode)
    if palette_json:
        return parse_theme_profile(palette_json)
    assert profile_file is not None
    profile_text = _read_prompt_input(profile_file)
    return parse_theme_profile(profile_text)


def cmd_retheme_svg(flags, stdin=None):
    """Retheme standalone SVG locally with zero API calls, enforcing sanitize_svg and xb writes."""
    from pathlib import Path

    _validate_allowed_flags(
        flags,
        {
            "input-file",
            "output",
            "prefix",
            "timestamp",
            "preset",
            "mode",
            "primary-color",
            "palette",
            "profile-file",
            "title",
            "id-prefix",
            "delete-input-file",
        },
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    input_path = Path(input_file) if input_file != "-" else None

    raw_data = _read_binary_input(input_file, stdin=stdin)
    actual_ext = detect_format(raw_data)
    if actual_ext != "svg":
        raise UserError(f'Expected SVG input, but detected "{actual_ext}" data instead.')

    palette = _resolve_retheme_palette(flags)
    title = _optional_str_flag(flags, "title")
    id_prefix = _optional_str_flag(flags, "id-prefix")
    rethemed = retheme_svg(raw_data, palette, title=title, id_prefix=id_prefix)

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
    prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(out_dir, prefix, _path_occupied, "svg", timestamp=timestamp)
    _write_exclusive_bytes(out_path, rethemed)
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_input_file, input_path)


def _load_reference_image(raw_path: str) -> dict[str, Any]:
    """Validate and load a single raster PNG, JPEG, or WEBP reference image."""
    from pathlib import Path

    if not isinstance(raw_path, str) or not raw_path.strip():
        raise UserError("--ref PATH is required.")
    candidate = Path(raw_path)
    if ".." in candidate.parts:
        raise UserError(f'Refusing path traversal in --ref "{raw_path}".')
    if os.path.islink(candidate):
        raise UserError(f'Refusing symlinked reference image "{raw_path}".')
    for parent in candidate.parents:
        if os.path.islink(parent):
            raise UserError(f'Refusing reference image under symlinked directory "{raw_path}".')
    if not candidate.is_file():
        raise UserError(f'Reference image not found: "{raw_path}".')
    try:
        data = candidate.read_bytes()
    except OSError as err:
        raise UserError(f'Could not read reference image "{raw_path}": {err}') from None
    if not data:
        raise UserError(f'Reference image is empty: "{raw_path}".')
    if len(data) > MAX_REF_IMAGE_BYTES:
        raise UserError(
            f'Reference image "{raw_path}" exceeds maximum allowed size of {MAX_REF_IMAGE_BYTES} bytes.'
        )
    ext = detect_format(data)
    if ext not in REF_IMAGE_MIME:
        raise UserError(
            f'Reference image "{raw_path}" must be PNG, JPEG, or WEBP (detected "{ext}").'
        )
    return {
        "filename": candidate.name,
        "mime_type": REF_IMAGE_MIME[ext],
        "data": data,
    }


def _load_reference_images(flags: dict[str, Any]) -> list[dict[str, Any]]:
    raw = flags.get("ref")
    if raw is None:
        return []
    paths = [raw] if isinstance(raw, str) else list(raw) if isinstance(raw, list) else []
    if not paths:
        raise UserError("--ref PATH is required.")
    return [_load_reference_image(p) for p in paths]


def cmd_generate(flags, env=None, stdin=None):
    from pathlib import Path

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
        "ref",
        "delete-prompt-file",
    }
    _validate_allowed_flags(flags, allowed_flags)

    prompt_file = _require_str_flag(flags, "prompt-file")
    delete_prompt_file = _parse_bool_flag(flags, "delete-prompt-file")
    prompt_path = Path(prompt_file) if prompt_file != "-" else None

    prompt = _read_prompt_input(prompt_file, stdin=stdin)
    output_format = _optional_str_flag(flags, "output-format") or "png"
    format_to_mode(output_format)
    variant = _optional_str_flag(flags, "variant")

    gaps = prompt_gaps(prompt, STYLE_CONFIG, variant=variant)
    if gaps:
        listed = "\n".join(f"  - {g}" for g in gaps)
        raise UserError(
            f"Prompt does not meet style requirements for {STYLE_CONFIG['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the prompt."
        )

    frame = validate_frame(_optional_str_flag(flags, "frame"))
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))
    ctx = _prepare_generation_context(flags, env, STYLE_CONFIG)
    cfg = ctx["cfg"]
    provider = ctx["provider"]
    model = ctx["model"]
    size = ctx["size"]
    quality = ctx["quality"]
    out_dir = ctx["out_dir"]
    prefix = ctx["prefix"]
    ref_images = _load_reference_images(flags)
    validate_refs_for_model(len(ref_images), model, cfg)

    ref_note = f", {len(ref_images)} ref" if ref_images else ""
    print(
        f"Provider: {cfg['providers'][provider]['label']} "
        f"(model {model}, {output_format}, {ctx['sizing']}{ref_note})",
        file=sys.stderr,
    )

    data, ext = _fetch_and_prepare_image(
        provider,
        model,
        prompt,
        size,
        output_format,
        env,
        cfg,
        quality=quality,
        ref_images=ref_images or None,
    )

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(
        out_dir, prefix, _path_occupied, ext, frame=frame, timestamp=timestamp
    )
    _write_exclusive_bytes(out_path, data)
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_prompt_file, prompt_path)


def cmd_batch_generate(flags, env=None, stdin=None):
    """Validate a multi-frame JSON batch up front and generate frames concurrently."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime
    from pathlib import Path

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
        "ref",
        "anchor-first",
        "delete-input-file",
    }
    _validate_allowed_flags(flags, allowed_flags)

    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    anchor_first = _parse_bool_flag(flags, "anchor-first")
    input_path = Path(input_file) if input_file != "-" else None

    raw_text = _read_prompt_input(input_file, stdin=stdin)
    output_format = _optional_str_flag(flags, "output-format") or "png"
    format_to_mode(output_format)
    if anchor_first and output_format != "png":
        raise UserError(
            "--anchor-first requires --output-format png because reference images must be raster PNG, JPEG, or WEBP."
        )
    variant = _optional_str_flag(flags, "variant")
    frames = _parse_batch_frames(raw_text, STYLE_CONFIG, variant=variant)

    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp")) or datetime.now().strftime(
        TIMESTAMP_FORMAT
    )
    max_workers = _resolve_max_workers(flags.get("max-workers"), len(frames))
    ctx = _prepare_generation_context(flags, env, STYLE_CONFIG)
    cfg = ctx["cfg"]
    provider = ctx["provider"]
    model = ctx["model"]
    size = ctx["size"]
    quality = ctx["quality"]
    out_dir = ctx["out_dir"]
    prefix = ctx["prefix"]
    ref_images = _load_reference_images(flags)
    required_ref_slots = len(ref_images) + (1 if anchor_first and len(frames) > 1 else 0)
    validate_refs_for_model(required_ref_slots, model, cfg)

    anchor_note = ", anchor-first" if anchor_first else ""
    ref_note = f", {len(ref_images)} ref" if ref_images else ""
    print(
        f"Provider: {cfg['providers'][provider]['label']} (model {model}, {output_format}, "
        f"{ctx['sizing']}, batch {len(frames)} frames, {max_workers} workers{anchor_note}{ref_note})",
        file=sys.stderr,
    )

    write_lock = threading.Lock()

    def _run_one(item, item_refs):
        try:
            data, ext = _fetch_and_prepare_image(
                provider,
                model,
                item["prompt"],
                size,
                output_format,
                env,
                cfg,
                quality=quality,
                ref_images=item_refs or None,
            )
            with write_lock:
                ensure_output_dir(out_dir)
                out_path = timestamped_output_path(
                    out_dir, prefix, _path_occupied, ext, frame=item["frame"], timestamp=timestamp
                )
                _write_exclusive_bytes(out_path, data)
            return {
                "frame": item["frame"],
                "status": "ok",
                "path": out_path.resolve().as_posix(),
                "ext": ext,
                "data": data,
            }
        except UserError as err:
            return {
                "frame": item["frame"],
                "status": "error",
                "error": str(err),
            }
        except Exception as err:
            return {
                "frame": item["frame"],
                "status": "error",
                "error": f"Unexpected {type(err).__name__}: {_redact_secrets(err)}",
            }

    anchor_path: str | None = None
    if anchor_first and len(frames) > 1:
        first_res = _run_one(frames[0], ref_images)
        if first_res["status"] != "ok":
            raise UserError(
                f"Anchor frame {first_res['frame']} failed (--timestamp {timestamp}): "
                f"{first_res['error']}. Remaining frames were not started."
            )
        anchor_path = first_res["path"]
        anchor_ext = first_res["ext"]
        anchor_ref = {
            "filename": Path(anchor_path).name,
            "mime_type": REF_IMAGE_MIME.get(anchor_ext, "image/png"),
            "data": first_res["data"],
        }
        follow_refs = [*ref_images, anchor_ref]
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_run_one, item, follow_refs) for item in frames[1:]]
            results = [first_res, *(future.result() for future in futures)]
    else:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_run_one, item, ref_images) for item in frames]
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
        failed_tags = ", ".join(res["frame"] for res in errors)
        if anchor_path:
            retry_hint = (
                f"Saved frames remain on disk; retry only the failed frame(s) ({failed_tags}) "
                f'with --timestamp {timestamp} --ref "{anchor_path}" '
                "(use generate --frame XofY for one frame, or batch-generate without --anchor-first for multiple)."
            )
        else:
            retry_hint = (
                f"Saved frames remain on disk; retry only the failed frame(s) ({failed_tags}) "
                f"with --timestamp {timestamp}."
            )
        raise UserError(
            f"Batch generation had failures ({ok_count}/{len(results)} succeeded; "
            f"--timestamp {timestamp}):\n{failed_lines}\n"
            f"{retry_hint}"
        )
    _delete_temp_file_on_success(delete_input_file, input_path)


RUNTIME_USAGE = """visualkan runtime

  python <this file> status [--mode standard|vector]
  python <this file> discover-openrouter [--mode standard]
  python <this file> validate-prompt --prompt-file PATH|- [--variant NAME]
  python <this file> sanitize-svg --input-file PATH|- [--output DIR] [--prefix NAME] [--frame TAG] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file [true|false]]
  python <this file> retheme-svg --input-file PATH|- (--preset NAME | --primary-color #HEX | --palette JSON | --profile-file PATH) [--mode light|dark] [--title TEXT] [--id-prefix PFX] [--output DIR] [--prefix NAME] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file [true|false]]
  python <this file> write-brief --input-file PATH|- [--output DIR] [--prefix NAME] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file [true|false]]
  python <this file> read-brief --input-file PATH|- [--style NAME] [--model ID] [--size WxH] [--format png|svg] [--language LANG] [--regenerate N]
  python <this file> generate --prompt-file PATH|- [--output-format png|svg] [--timestamp YYYYMMDD_HHMMSS] [--ref PATH ...] [options]
  python <this file> batch-generate --input-file PATH|- [--output-format png|svg] [--timestamp YYYYMMDD_HHMMSS] [--max-workers N] [--ref PATH ...] [--anchor-first] [options]
"""


def main(argv):
    flags, positional = parse_args(argv)
    if len(positional) > 1:
        extra = " ".join(positional[1:])
        raise UserError(f"Unexpected positional argument(s): {extra}")
    command = positional[0] if positional else None
    if command == "status":
        cmd_status(flags)
    elif command == "discover-openrouter":
        cmd_discover_openrouter(flags)
    elif command == "validate-prompt":
        cmd_validate_prompt(flags)
    elif command == "sanitize-svg":
        cmd_sanitize_svg(flags)
    elif command == "retheme-svg":
        cmd_retheme_svg(flags)
    elif command == "write-brief":
        cmd_write_brief(flags)
    elif command == "read-brief":
        cmd_read_brief(flags)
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
