"""Runtime constants, compiled regexes, baked configuration markers, and UserError."""

import re
from typing import Any

# BEGIN_BAKED_CONFIG
STYLE_CONFIG: dict[str, Any] | None = None
MODELS_CONFIG: dict[str, Any] | None = None
THEME_PRESETS: dict[str, Any] | None = None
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
