#!/usr/bin/env python3
"""Visualkan Runtime: the Control Catalog and image generation.

This file is reached two ways, and it is the same file both times. An agent
runs it by an absolute path that needs no PATH lookup, composed from the
Anchor Sentence in the skill body (ADR 0008). The maintainer script imports
`controls_report` from it to generate controls.md, so the Control catalog has
one source (ADR 0010).

It ships wherever the skill directory ships, because every Channel copies the
whole subtree rooted at SKILL.md. Nothing installs it, and nothing rewrites the
body that names it.

Standard library only. Nothing installs dependencies for a skill on any
Channel, so an import outside the standard library would fail at generation
time, which is the moment the user is trying to spend money. See ADR 0011.

It carries no version of its own. The version that matters is the one in the
<skill>/<name>.metadata.json sidecar, which the maintainer script writes.
"""

import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

DEFAULT_PREFIX = "visualkan"

# Where a Visual Explanation lands when nothing says otherwise, relative to the
# working directory. The agent passes an absolute path built from the workspace
# root, because only it knows where that is. See ADR 0015.
DEFAULT_OUTPUT_DIR = "visualkan-output"

# The name states the moment the image was generated, and that is also its
# ordering. See ADR 0015.
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"


class UserError(Exception):
    """An error whose message is written for the user, and printed unchanged."""


# --- Backend registry ------------------------------------------------------
# `native` is deliberately absent. That backend runs inside the host agent via
# the agent's own image generation tool, so the Runtime is never involved. See
# ADR 0004.
BACKENDS = {
    "openai": {
        "label": "OpenAI gpt-image-2",
        "env": "OPENAI_API_KEY",
        "model": "gpt-image-2",
        "keys_at": "platform.openai.com",
    },
    "gemini": {
        "label": "Gemini Nano Banana 2",
        "env": "GEMINI_API_KEY",
        "model": "gemini-2.0-flash-preview-image-generation",
        "keys_at": "aistudio.google.com/apikey",
    },
    "openrouter": {
        "label": "OpenRouter",
        "env": "OPENROUTER_API_KEY",
        "model": "bytedance-seed/seedream-4.5",
        "keys_at": "openrouter.ai/keys",
    },
    "grok": {
        "label": "xAI Grok Imagine",
        "env": "XAI_API_KEY",
        "model": "grok-imagine-image-2.0",
        "keys_at": "console.x.ai",
    },
}

# Auto-detection order, matching the documented priority. `grok` is appended
# rather than inserted, so adding it changes nothing for anyone who already had
# a key set.
DETECT_ORDER = ["openai", "gemini", "openrouter", "grok"]

# Backends that take a ratio rather than pixels. Reporting a pixel size for one
# of these would state something the request never carried.
ASPECT_BACKENDS = {"openrouter", "grok"}

# Every tool name a Platform may expose for the native route. The Runtime never
# detects one — only the agent can read its own tool list — but its messages
# have to name all of them, because a user whose platform calls it something
# else is otherwise told the route does not exist. Named by tool, never by
# vendor: any platform offering one qualifies.
NATIVE_TOOL_NAMES = ["generate_image", "image_generation"]


def backend_choices():
    """The legal `--backend` values, spelled for the middle of a sentence."""
    return f"{', '.join(DETECT_ORDER[:-1])}, or {DETECT_ORDER[-1]}"

# --- Control registry ------------------------------------------------------
# The legal values for every Control, printed by the `controls` command. One
# list serves the skill and the Wizard, so a menu cannot drift from the code. A
# list of legal values is policy, which ADR 0004 gives to this file.

# `requires` lists the section headers a finished Image Prompt must carry for
# that Style. They are taken from the Style Template itself, and `generate`
# rejects a prompt missing any of them.
#
# This is the gate that makes moving the templates out of the skill body safe.
# Without it, an agent that skipped the template would produce a weaker prompt
# and nothing would notice. See ADR 0007.
STYLES = {
    "whiteboard": {
        "size": "1536x1024",
        "blurb": "Hand-drawn teaching board. Markers, doodles, arrows, one color per Section.",
        # CONNECTIONS is gated because field 3 of the Content Analysis makes
        # Relationships mandatory. Ungated, a whiteboard of disconnected boxes
        # passed, and the analysis work was discarded on the way to the picture.
        "requires": [
            "CANVAS", "TITLE", "LAYOUT", "SECTIONS", "CONNECTIONS", "COLORS",
            "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
    "infographic": {
        "size": "1024x1536",
        "blurb": "Numbered editorial layout. Portrait, icon per Section, best for text-heavy Content.",
        "requires": [
            "CANVAS", "HEADER", "COLOR PALETTE", "LAYOUT", "NUMBERED SECTIONS",
            "FLOW AND CONNECTIONS", "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
    "presentation": {
        "size": "1536x1024",
        "blurb": "One keynote slide. A single dominant visual and 2 to 5 takeaways.",
        "requires": [
            "CANVAS", "TITLE", "VISUAL HIERARCHY", "PRIMARY VISUAL", "KEY POINTS",
            "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
    "diagram": {
        "size": "1024x1024",
        "blurb": "Technical figure. Boxes, arrows, exact labels, engineering documentation.",
        "requires": [
            "CANVAS", "TITLE", "DIAGRAM TYPE", "NODES/ELEMENTS", "CONNECTIONS",
            "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
    "mindmap": {
        "size": "1536x1024",
        "blurb": "Radial and colorful. Organic branches from a center, vibrant at every Draw Level.",
        "requires": [
            "CANVAS", "CENTER NODE", "MAIN BRANCHES", "COLORS", "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
    "mindmap-structured": {
        "size": "1536x1024",
        "blurb": "XMind style. Muted palette, badges and counts, ready for a board pack.",
        "requires": [
            "CANVAS", "CENTER NODE", "MAIN BRANCHES", "COLORS", "LAYOUT RULES",
            "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
    "mockup": {
        "size": "1024x1536",
        "blurb": "UI wireframe inside a device frame. Pair it with --device.",
        # SCREEN CONTENTS is the picture. Without it the gate passed a prompt
        # that described an empty browser window, which every other Style
        # refuses: each one gates the header carrying its own content.
        "requires": [
            "BACKGROUND", "DEVICE FRAME", "SCREEN CONTENTS", "SPACING AND LAYOUT",
            "COLORS", "TYPOGRAPHY", "OVERALL FEEL",
        ],
    },
}

# The Prompt Quality Checklist in the skill already states this floor. It is
# stated here too, because a number the Runtime enforces cannot be prose alone.
PROMPT_MIN_WORDS = 300

DRAW_LEVELS = {
    "sketch": "Rough and hand-drawn. Playful, visibly made by a person.",
    "normal": "Balanced. Clean execution that still reads as drawn.",
    "polished": "Precise and professional. Exact geometry and typesetting.",
}

# The Section counts are the Clarification trigger. Content that cannot fill
# `min` Sections forces the agent to invent them. See ADR 0005.
COMPLEXITIES = {
    "simple": {"min": 3, "max": 4},
    "moderate": {"min": 5, "max": 7},
    "detailed": {"min": 8, "max": 12},
}

DEVICES = {
    "mobile": "Phone frame, portrait.",
    "desktop": "Browser window, landscape.",
    "tablet": "Tablet frame, portrait.",
}

MODES = {
    "single": "One Frame. One call to the image API.",
    "multi-frame": "Three to five Frames that build up. One call for each, so the cost multiplies.",
}


# --- Pure helpers (covered by the test suite) ------------------------------


def parse_args(argv):
    """Split argv into flags and positionals.

    Hand-rolled rather than argparse: the rejection messages `generate`
    produces from GENERATE_FLAGS are a tested interface, not an implementation
    detail. See ADR 0011.
    """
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


def detect_backend(requested, env):
    if requested == "native":
        raise UserError(
            "The native backend does not use this Runtime.\n"
            f"A platform that provides its own {' or '.join(NATIVE_TOOL_NAMES)} tool "
            "generates there.\n"
            f"Use --backend {backend_choices()} here."
        )
    if requested:
        backend = BACKENDS.get(requested)
        if not backend:
            raise UserError(
                f'Unknown backend "{requested}". Choose {backend_choices()}.'
            )
        if not env.get(backend["env"]):
            raise UserError(
                f"--backend {requested} requires {backend['env']}, which is not set."
            )
        return requested
    for name in DETECT_ORDER:
        if env.get(BACKENDS[name]["env"]):
            return name
    keys = "\n".join(
        f"  {BACKENDS[name]['env'].ljust(20)} # from {BACKENDS[name]['keys_at']}"
        for name in DETECT_ORDER
    )
    raise UserError(
        "No image generation backend found. Set one of:\n"
        f"{keys}\n"
        f"On a platform with its own {' or '.join(NATIVE_TOOL_NAMES)} tool, "
        "use that tool instead."
    )


def validate_model(backend, model):
    """ADR 0003: --model applies to openrouter only.

    Reject it elsewhere rather than accepting it and silently generating with a
    different model.
    """
    if model and backend != "openrouter":
        raise UserError(
            "--model applies to --backend openrouter only.\n"
            f"The {backend} backend runs a fixed model, so --model would be ignored.\n"
            "Either drop --model, or pass --backend openrouter to choose a model."
        )
    return model or BACKENDS[backend]["model"]


def available_backends(env):
    """Report which Backends this environment can reach.

    Does not throw and never reads a key value. detect_backend raises when none
    is present, so the catalog cannot reuse it. ADR 0004 keeps key handling
    inside this file.

    `native` is never counted, and cannot be. Whether a generate_image tool
    exists is agent-side knowledge that this process never observes, so claiming
    it here would put a guess in a catalog whose value is that it prints facts.
    """
    return [name for name in DETECT_ORDER if env.get(BACKENDS[name]["env"])]


def controls_report(env, ver=None):
    """Build the Control catalog that the `controls` command prints.

    The Wizard reads this output instead of carrying its own copy of the value
    lists.
    """
    lines = []

    lines.append(f"Visualkan Controls v{ver}" if ver else "Visualkan Controls")
    lines.append("")

    lines.append("--style          Default: whiteboard")
    for name, style in STYLES.items():
        lines.append(f"  {name.ljust(20)}{style['size'].ljust(11)}{style['blurb']}")
    lines.append("")

    lines.append("--draw-level     Default: normal")
    for name, blurb in DRAW_LEVELS.items():
        lines.append(f"  {name.ljust(20)}{blurb}")
    lines.append("")

    lines.append("--complexity     Default: moderate")
    for name, span in COMPLEXITIES.items():
        lines.append(f"  {name.ljust(20)}{span['min']} to {span['max']} Sections")
    lines.append("")

    lines.append("--device         Default: mobile. Applies to --style mockup only.")
    for name, blurb in DEVICES.items():
        lines.append(f"  {name.ljust(20)}{blurb}")
    lines.append("")

    lines.append("--mode           Default: single")
    for name, blurb in MODES.items():
        lines.append(f"  {name.ljust(20)}{blurb}")
    lines.append("")

    # `env` is None when the report is generated into a file. Such a file ships
    # to a reader whose machine it cannot see, so it names each key instead of
    # claiming whether that key is set. An empty dict is a different claim: a
    # real machine with no key set.
    on_machine = env is not None
    lines.append("--backend        Default: the first available in this list")
    for name in DETECT_ORDER:
        key_name = BACKENDS[name]["env"]
        if on_machine:
            state = "available" if env.get(key_name) else f"set {key_name}"
        else:
            state = key_name
        lines.append(f"  {name.ljust(20)}{BACKENDS[name]['label'].ljust(24)}{state}")
    # Described by capability, never by product name. Any platform that gives
    # the agent one of these tools qualifies, and only the agent can see one.
    lines.append(
        f"  {'native'.ljust(20)}Any platform with its own "
        f"{' or '.join(NATIVE_TOOL_NAMES)} tool."
    )
    lines.append(f"  {' ' * 20}Only the agent can detect it.")
    if on_machine:
        available = available_backends(env)
        lines.append(
            f"  Auto-detect chooses: {available[0]}"
            if available
            else "  Auto-detect finds nothing here. Set a key, or use a native generate_image tool."
        )
    else:
        lines.append("  Auto-detect chooses the first backend above whose key is set.")
    lines.append("")

    lines.append("--model          Applies to --backend openrouter only. See ADR 0003.")
    lines.append(f"  {'default'.ljust(20)}{BACKENDS['openrouter']['model']}")
    lines.append("")

    lines.append("--size, --output, --prefix, --from   See the usage text.")

    return "\n".join(lines)


# --- Style Templates -------------------------------------------------------
# A Style Template is a markdown file in `references/`, a sibling of this
# file's own directory. The agent reads it directly, by the path the skill body
# anchors. See ADR 0009, which reversed ADR 0007 on delivery alone.
#
# Forward slashes work in bash, cmd.exe, and PowerShell alike, including paths
# that contain a space. A backslash does not survive every one of them, so a
# written path never carries one: every path printed to the user goes through
# `.as_posix()`.


def template_path(style):
    if style not in STYLES:
        raise UserError(
            f'Unknown style "{style}". Choose one of: {", ".join(STYLES)}.'
        )
    return HERE.parent / "references" / f"style-{style}.md"


def prompt_gaps(prompt, style):
    """Check a finished Image Prompt against what its Style requires.

    Returns the missing pieces rather than raising, so callers choose the
    wording.
    """
    gaps = []
    words = len(prompt.split())
    if words < PROMPT_MIN_WORDS:
        gaps.append(f"only {words} words, and a prompt needs at least {PROMPT_MIN_WORDS}")
    required = STYLES.get(style, {}).get("requires", [])
    missing = [header for header in required if header not in prompt]
    if missing:
        plural = "s" if len(missing) > 1 else ""
        gaps.append(f"missing section{plural}: {', '.join(missing)}")
    return gaps


def resolve_size(size=None, style=None, device=None):
    if size:
        parts = size.split("x")
        if len(parts) != 2 or not all(p.isdigit() and p for p in parts):
            raise UserError(f'--size must look like 1536x1024, got "{size}".')
        return size
    if style == "mockup" and device == "desktop":
        return "1536x1024"
    return STYLES.get(style, {}).get("size", "1536x1024")


def size_to_aspect(size):
    """OpenRouter takes a ratio, not pixels.

    Models set their own pixel floors — seedream-4.5 rejects anything under 3.7
    megapixels — so sending explicit pixels breaks per model, while a ratio
    works with all of them.
    """
    w, h = (int(n) for n in size.split("x"))
    if w == h:
        return "1:1"
    return "3:2" if w > h else "2:3"


def extract_image(backend, body):
    if backend == "gemini":
        candidates = (body or {}).get("candidates") or [{}]
        parts = (candidates[0].get("content") or {}).get("parts") or []
        part = next((p for p in parts if (p.get("inlineData") or {}).get("data")), None)
        if not part:
            return None
        inline = part["inlineData"]
        return {"b64": inline["data"], "mediaType": inline.get("mimeType")}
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


# --- Output format ---------------------------------------------------------
# The file name must state the truth about the bytes. Every backend is asked
# for PNG, but a provider can answer with something else, so the extension is
# decided after the bytes arrive, not before.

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


def image_extension(data, media_type=None):
    if data:
        for ext, magic in MAGIC_NUMBERS:
            if data[: len(magic)] == magic:
                return ext
        # WebP is a RIFF container. The format tag sits at offset 8.
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "webp"
    return MEDIA_TYPE_EXTENSIONS.get(media_type, "png")


def timestamped_output_path(directory, prefix, exists, ext="png", now=None):
    """Name the file for the moment it was generated.

    The timestamp is also the ordering. A multi-frame run calls `generate` once
    per Frame, seconds apart, so filename order is generation order without the
    Runtime ever learning what a Frame is — which it must not, because Mode is
    an agent-side Control that never reaches here.

    A numeric suffix appears only when two Frames land inside the same second.
    That is the one case a timestamp alone would silently overwrite.
    """
    stamp = (now or datetime.now()).strftime(TIMESTAMP_FORMAT)
    directory = Path(directory)
    candidate = directory / f"{prefix}_{stamp}.{ext}"
    if not exists(candidate):
        return candidate
    for n in range(2, 1000):
        candidate = directory / f"{prefix}_{stamp}_{n}.{ext}"
        if not exists(candidate):
            return candidate
    raise UserError(
        f'Could not find a free filename for "{prefix}_{stamp}" in {directory}.'
    )


# --- Generate --------------------------------------------------------------


def post_json(url, body, headers=None):
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    host = urllib.parse.urlparse(url).hostname

    try:
        with urllib.request.urlopen(request) as response:
            text = response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")
        raise UserError(f"{host} returned {error.code}:\n{detail[:600]}") from None
    except urllib.error.URLError as error:
        raise UserError(f"{host} could not be reached: {error.reason}") from None

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise UserError(
            f"{host} returned a response that is not JSON:\n{text[:300]}"
        ) from None


def call_backend(backend, model, prompt, size, env):
    if backend == "openai":
        return post_json(
            "https://api.openai.com/v1/images/generations",
            {"model": model, "prompt": prompt, "size": size, "quality": "high",
             "output_format": "png"},
            {"Authorization": f"Bearer {env['OPENAI_API_KEY']}"},
        )
    if backend == "grok":
        # x.ai takes a ratio, like OpenRouter, and returns the OpenAI shape.
        # `resolution` is asked for explicitly because every label in a Visual
        # Explanation is text a reader has to make out. `quality` and `n` are
        # left off: medium is both the default and the ceiling there, and one
        # image is the default.
        return post_json(
            "https://api.x.ai/v1/images/generations",
            {"model": model, "prompt": prompt, "aspect_ratio": size_to_aspect(size),
             "resolution": "2k", "response_format": "b64_json"},
            {"Authorization": f"Bearer {env['XAI_API_KEY']}"},
        )
    if backend == "gemini":
        key = urllib.parse.quote(env["GEMINI_API_KEY"], safe="")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
            f":generateContent?key={key}"
        )
        return post_json(
            url,
            {
                "contents": [
                    {"parts": [{"text": f"{prompt}\n\nRender at approximately {size} pixels."}]}
                ],
                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
            },
        )
    return post_json(
        "https://openrouter.ai/api/v1/images",
        {"model": model, "prompt": prompt, "aspect_ratio": size_to_aspect(size),
         "output_format": "png"},
        {"Authorization": f"Bearer {env['OPENROUTER_API_KEY']}"},
    )


# Every flag `generate` reads, and the Controls the agent owns instead. A flag
# outside the first set was a typo (`--styel`) or a Control that never reaches
# this Runtime. Both used to be swallowed in silence, which bought a confident
# wrong image at full price. ADR 0004: one code path per job, so reject.
GENERATE_FLAGS = {
    "prompt-file", "backend", "model", "style", "device", "size", "output", "prefix", "out",
}

AGENT_SIDE_CONTROLS = {"complexity", "draw-level", "mode", "from"}


def cmd_generate(flags):
    env = os.environ

    unknown = [f for f in flags if f not in GENERATE_FLAGS]
    if unknown:
        agent_side = [f for f in unknown if f in AGENT_SIDE_CONTROLS]
        plural = "s" if len(unknown) > 1 else ""
        message = (
            f"Unknown flag{plural} for generate: "
            f"{', '.join('--' + f for f in unknown)}\n"
        )
        if agent_side:
            verb = "shape" if len(agent_side) > 1 else "shapes"
            message += (
                f"\n{', '.join('--' + f for f in agent_side)} {verb} the prompt, "
                "not the API call. The agent applies them while it writes the "
                "prompt file, so they never reach this Runtime.\n"
            )
        raise UserError(f"{message}\n{RUNTIME_USAGE}")

    prompt_file = flags.get("prompt-file")
    if not isinstance(prompt_file, str):
        raise UserError(
            "--prompt-file PATH is required. Write the prompt to a file, do not "
            "pass it as an argument."
        )
    prompt_path = Path(prompt_file)
    if not prompt_path.exists():
        raise UserError(f"Prompt file not found: {prompt_file}")
    prompt = prompt_path.read_text(encoding="utf-8").strip()
    if not prompt:
        raise UserError(f"Prompt file is empty: {prompt_file}")

    style = flags["style"] if isinstance(flags.get("style"), str) else "whiteboard"

    # The gate. A prompt that skipped the Style Template fails here, before any
    # money is spent, instead of quietly producing a weaker image. See ADR 0007.
    gaps = prompt_gaps(prompt, style)
    if gaps:
        listed = "\n".join(f"  - {g}" for g in gaps)
        raise UserError(
            f'This prompt does not match what the "{style}" style requires:\n'
            f"{listed}\n\n"
            "Read the Style Template and rebuild the prompt from it:\n"
            f"  {template_path(style).as_posix()}"
        )

    backend = detect_backend(
        flags["backend"] if isinstance(flags.get("backend"), str) else None, env
    )
    model = validate_model(
        backend, flags["model"] if isinstance(flags.get("model"), str) else None
    )
    size = resolve_size(
        size=flags["size"] if isinstance(flags.get("size"), str) else None,
        style=style,
        device=flags["device"] if isinstance(flags.get("device"), str) else "mobile",
    )

    out_dir = Path(
        flags["output"] if isinstance(flags.get("output"), str) else DEFAULT_OUTPUT_DIR
    )
    prefix = flags["prefix"] if isinstance(flags.get("prefix"), str) else DEFAULT_PREFIX
    out_dir.mkdir(parents=True, exist_ok=True)

    # Report what the backend was actually asked for. OpenRouter and Grok
    # receive a ratio, so claiming a pixel size there would be false.
    sizing = f"aspect {size_to_aspect(size)}" if backend in ASPECT_BACKENDS else size
    print(f"Backend: {BACKENDS[backend]['label']} (model {model}, {sizing})", file=sys.stderr)

    body = call_backend(backend, model, prompt, size, env)
    image = extract_image(backend, body)
    if not image:
        keys = ", ".join((body or {}).keys()) or "(none)"
        raise UserError(
            f"{BACKENDS[backend]['label']} returned no image data.\nResponse keys: {keys}"
        )

    if image.get("b64"):
        data = base64.b64decode(image["b64"])
    else:
        try:
            with urllib.request.urlopen(image["url"]) as response:
                data = response.read()
        except urllib.error.HTTPError as error:
            raise UserError(
                f"Could not download the image from {image['url']} ({error.code})."
            ) from None
        except urllib.error.URLError as error:
            raise UserError(
                f"Could not download the image from {image['url']}: {error.reason}"
            ) from None

    ext = image_extension(data, image.get("mediaType"))
    if isinstance(flags.get("out"), str):
        out_path = Path(flags["out"])
        # --out is an exact path, so honour it. Say so when the bytes disagree.
        given = out_path.suffix.lstrip(".").lower()
        normalised = "jpg" if given == "jpeg" else given
        if normalised != ext:
            print(
                f"Warning: the image is {ext.upper()}, but --out names {out_path}.",
                file=sys.stderr,
            )
    else:
        out_path = timestamped_output_path(out_dir, prefix, Path.exists, ext)

    Path(out_path).write_bytes(data)
    # Absolute, always. A relative path is only findable by someone who knows
    # which directory the agent's shell was standing in, and the user reading
    # this line is usually not that person.
    print(Path(out_path).resolve().as_posix())


# --- Entry point -----------------------------------------------------------
# Reached when an agent runs this file directly by absolute path. The
# maintainer script imports the functions instead of spawning this.
#
# Python needs no equivalent of the entry-point guard the Node Runtime carried.
# That guard compared process.argv[1] against the loaded module and silently
# failed wherever npm installed a global command as a symlink. No command is
# installed any more, and `__name__` is not path-derived, so the failure mode
# cannot recur.

RUNTIME_USAGE = f"""visualkan runtime

  python3 <this file> controls
  python3 <this file> generate --prompt-file PATH [options]

generate options:
  --prompt-file PATH   File holding the prompt (required)
  --backend NAME       {" | ".join(DETECT_ORDER)} (default: auto-detect)
  --model NAME         openrouter only (see ADR 0003)
  --style NAME         Sets the default size
  --device NAME        mobile | desktop | tablet (mockup style)
  --size WxH           Override the size
  --output DIR         Output directory (default: {DEFAULT_OUTPUT_DIR})
  --prefix NAME        Filename prefix (default: {DEFAULT_PREFIX})
  --out PATH           Exact output path, overrides --output and --prefix

Files are named <prefix>_<yyyymmdd>_<hhmmss>.<ext>, so they sort in the order
they were generated. The extension states what the backend actually returned.
"""


def main(argv):
    flags, positional = parse_args(argv)
    command = positional[0] if positional else None
    if command == "controls":
        print(controls_report(os.environ))
    elif command == "generate":
        cmd_generate(flags)
    elif command in (None, "help"):
        print(RUNTIME_USAGE)
    else:
        raise UserError(f'Unknown runtime command "{command}".\n\n{RUNTIME_USAGE}')


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except UserError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
