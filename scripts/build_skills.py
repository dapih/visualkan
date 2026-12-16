#!/usr/bin/env python3
"""Generate standalone skill directories under skills/ from src/ and check for drift."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SKILLS_OUT = ROOT / "skills"

PARTIAL_ORDER = [
    "interview_flow.md",
    "analysis_and_prompt.md",
    "generation_and_models.md",
    "security_boundary.md",
]


def read_text(path):
    return path.read_text(encoding="utf-8")


def build_runtime_source(runtime_template, style_config, models_config):
    """Bake STYLE_CONFIG and MODELS_CONFIG directly into runtime.py."""
    marker_start = "# BEGIN_BAKED_CONFIG"
    marker_end = "# END_BAKED_CONFIG"
    start_idx = runtime_template.index(marker_start)
    end_idx = runtime_template.index(marker_end) + len(marker_end)

    baked_block = "\n".join(
        [
            marker_start,
            f"STYLE_CONFIG = {repr(style_config)}",
            f"MODELS_CONFIG = {repr(models_config)}",
            marker_end,
        ]
    )
    return runtime_template[:start_idx] + baked_block + runtime_template[end_idx:]


def build_style_defaults_markdown(style_config):
    """Build the ## Style defaults section from style.json metadata."""
    lines = ["## Style defaults", ""]
    device_sizes = style_config.get("device_sizes")
    if isinstance(device_sizes, dict) and device_sizes:
        device_list = ", ".join(
            f"`{device}` `{size}`" for device, size in device_sizes.items()
        )
        lines.append(
            f"- **Default size**: `{style_config['default_size']}` ({device_list})"
        )
    else:
        lines.append(f"- **Default size**: `{style_config['default_size']}`")

    lines.append(f"- **Default prefix**: `{style_config['prefix']}`")
    lines.append(
        "- **Default draw feel**: `normal` (`sketch`, `normal`, `polished`)"
    )
    default_density = style_config.get("default_density", "moderate")
    lines.append(
        f"- **Default density**: `{default_density}` "
        "(`simple` 3 to 4, `moderate` 5 to 7, `detailed` 8 to 12)"
    )
    multi_frame_mode = style_config.get("multi_frame_mode", "progressive-build")
    lines.append(
        "- **Default frame mode**: `single` "
        f"(`single` or `multi-frame` using `{multi_frame_mode}`)"
    )
    lines.append(
        "- **Default output format**: `png` "
        "(also supports `svg`, `gif`, `animated-gif`)"
    )

    extra_options = style_config.get("extra_options")
    if extra_options is None and isinstance(style_config.get("extra_option"), dict):
        extra_options = [style_config["extra_option"]]
    for option in extra_options or []:
        name = option["name"]
        default = option.get("default", "")
        choices = ", ".join(f"`{choice}`" for choice in option.get("choices", []))
        if choices:
            lines.append(f"- **Default {name}**: `{default}` (choices: {choices})")
        else:
            lines.append(f"- **Default {name}**: `{default}`")

    return "\n".join(lines)


def build_api_models_markdown(models_config):
    """Build slim references/api-models.md setup and CLI guide from src/shared/models.json."""
    providers_order = models_config["providers_order"]
    provider_list = ", ".join(f"`{name}`" for name in providers_order)
    provider_placeholder = f"<{'|'.join(providers_order)}>"

    lines = [
        "# API Mode Setup and Runtime Guide",
        "",
        "Curated providers, models, and active defaults live directly inside `scripts/visualkan_runtime.py`. Run `status --mode <standard|vector|gif>` below to inspect available keys, active overrides, and permitted models for your chosen output format (`standard` for `png`, `vector` for `svg`, `gif` for `gif` and `animated-gif`).",
        "",
        "OpenRouter dynamic model discovery is enabled for `standard` (`png`) runs only and is disabled for `vector` and `gif` outputs.",
        "",
        "## OS-aware Python commands and status check",
        "",
        "Use the Python command appropriate for your OS when invoking `scripts/visualkan_runtime.py`:",
        "",
        "- **macOS / Linux / WSL**: `python3 \"<this skill's own directory>/scripts/visualkan_runtime.py\" status --mode <standard|vector|gif>`",
        "- **Windows PowerShell**: `python \"<this skill's own directory>/scripts/visualkan_runtime.py\" status --mode <standard|vector|gif>` (or `py -3 ...`; avoid broken Microsoft Store `python3` alias stubs)",
        "",
        "## OpenRouter live discovery (`standard` `png` only)",
        "",
        "When the user selects OpenRouter for `png` output and asks to see more models:",
        "",
        "1. Run:",
        "```bash",
        "python3 \"<this skill's own directory>/scripts/visualkan_runtime.py\" discover-openrouter --mode standard",
        "```",
        "(On Windows PowerShell, replace `python3` with `python` or `py -3`.)",
        "2. Display the returned table (`Model ID`, `Provider`, `Release Date`, `Pricing`).",
        "3. Let the user pick any model ID from the list.",
        "4. If they want to keep that choice as their default, print the manual environment variable commands below for their OS (never edit files or run a script to persist defaults).",
        "",
        "## Read-only environment variable setup",
        "",
        f"User defaults are read-only environment variables configured manually outside the skill (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` for `png`; `VISUALKAN_VECTOR_GIF_PROVIDER` and `VISUALKAN_VECTOR_GIF_MODEL` for `svg`, `gif`, and `animated-gif`). Valid provider values are {provider_list}:",
        "",
        "### Windows PowerShell",
        "",
        "```powershell",
        "# Standard (png)",
        f"$env:VISUALKAN_STANDARD_PROVIDER = \"{provider_placeholder}\"",
        "$env:VISUALKAN_STANDARD_MODEL = \"<model-id>\"",
        "",
        "# Vector / GIF (svg, gif, animated-gif)",
        f"$env:VISUALKAN_VECTOR_GIF_PROVIDER = \"{provider_placeholder}\"",
        "$env:VISUALKAN_VECTOR_GIF_MODEL = \"<model-id>\"",
        "```",
        "",
        "For permanent setup on Windows, add these under **Edit environment variables for your account**.",
        "",
        "### macOS (`~/.zshrc`)",
        "",
        "```zsh",
        "# Standard (png)",
        f"export VISUALKAN_STANDARD_PROVIDER=\"{provider_placeholder}\"",
        "export VISUALKAN_STANDARD_MODEL=\"<model-id>\"",
        "",
        "# Vector / GIF (svg, gif, animated-gif)",
        f"export VISUALKAN_VECTOR_GIF_PROVIDER=\"{provider_placeholder}\"",
        "export VISUALKAN_VECTOR_GIF_MODEL=\"<model-id>\"",
        "```",
        "",
        "### Linux (`~/.bashrc`)",
        "",
        "```bash",
        "# Standard (png)",
        f"export VISUALKAN_STANDARD_PROVIDER=\"{provider_placeholder}\"",
        "export VISUALKAN_STANDARD_MODEL=\"<model-id>\"",
        "",
        "# Vector / GIF (svg, gif, animated-gif)",
        f"export VISUALKAN_VECTOR_GIF_PROVIDER=\"{provider_placeholder}\"",
        "export VISUALKAN_VECTOR_GIF_MODEL=\"<model-id>\"",
        "```",
        "",
        "## Runtime CLI capabilities",
        "",
        "`scripts/visualkan_runtime.py` supports:",
        "- `--quality draft|standard|high` for OpenAI image generation",
        "- `--frame XofY` for `multi-frame` output filenames (for example `_f1of4`)",
        "- `--timestamp YYYYMMDD_HHMMSS` to keep multi-frame images and an opt-in companion Markdown brief under one shared run timestamp",
        "- `--prompt-file -` to read the prompt from stdin",
        "- `--delete-prompt-file` to delete a temporary prompt file automatically after reading",
        "- `validate-prompt` subcommand (for example `validate-prompt --prompt-file -`) to verify word count, required headers, and bracket leaks before generating",
        "- `batch-generate` subcommand (for example `batch-generate --input-file - --output \"<output-dir>\" --timestamp \"<YYYYMMDD_HHMMSS>\"`) with JSON `{\"frames\": [...]}` and optional `--max-workers N`, `--timestamp YYYYMMDD_HHMMSS`, and `--delete-input-file` to pre-validate and run `multi-frame` API calls concurrently",
        "- `sanitize-svg` subcommand (for example `sanitize-svg --input-file - --output \"<output-dir>\" --prefix \"<prefix>\"`) to sanitize and write standalone SVG XML safely with exclusive-create guards",
        "- `write-brief` subcommand (for example `write-brief --input-file - --output \"<output-dir>\" --prefix \"<prefix>\" --timestamp \"<YYYYMMDD_HHMMSS>\"`) to write an opt-in companion Markdown brief safely with double-quoted YAML frontmatter metadata, basename-only file sanitization, and exclusive-create guards",
        "",
    ]
    return "\n".join(lines)


def build_skill_markdown(style_config, intro_md, partials):
    """Assemble standalone SKILL.md for a single style."""
    frontmatter = "\n".join(
        [
            "---",
            f"name: {style_config['name']}",
            f"description: {style_config['description']}",
            "disable-model-invocation: true",
            "allowed-tools: Bash, Read, Write",
            "---",
        ]
    )
    sections = [
        frontmatter,
        "",
        intro_md.strip(),
        "",
        build_style_defaults_markdown(style_config),
    ]
    for partial in partials:
        sections.extend(["", partial.strip()])
    return "\n".join(sections) + "\n"


def expected_outputs(root=ROOT):
    """Compute every generated file path (relative to root) and its exact LF text."""
    src = root / "src"
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not version:
        raise ValueError("VERSION file is empty.")

    models_config = json.loads(read_text(src / "shared" / "models.json"))
    runtime_template = read_text(src / "shared" / "runtime.py")
    post_edit_guide_md = read_text(src / "shared" / "post_edit_guide.md")
    partials = [read_text(src / "shared" / name) for name in PARTIAL_ORDER]

    outputs = {}

    style_dirs = sorted(
        d for d in (src / "styles").iterdir() if d.is_dir()
    )
    if not style_dirs:
        raise ValueError("No style directories found under src/styles/.")

    for style_dir in style_dirs:
        style_config = json.loads(read_text(style_dir / "style.json"))
        intro_md = read_text(style_dir / "intro.md")
        template_md = read_text(style_dir / "template.md")

        skill_name = style_config["name"]
        base = f"skills/{skill_name}"

        outputs[f"{base}/SKILL.md"] = build_skill_markdown(
            style_config, intro_md, partials
        )
        outputs[f"{base}/references/style-template.md"] = template_md.rstrip() + "\n"
        outputs[f"{base}/references/api-models.md"] = build_api_models_markdown(
            models_config
        )
        outputs[f"{base}/references/post-edit-guide.md"] = (
            post_edit_guide_md.rstrip() + "\n"
        )
        outputs[f"{base}/scripts/visualkan_runtime.py"] = build_runtime_source(
            runtime_template, style_config, models_config
        )

    plugin_path = root / ".claude-plugin" / "plugin.json"
    if not plugin_path.is_file():
        raise FileNotFoundError(f"Missing {plugin_path}")
    plugin_data = json.loads(read_text(plugin_path))
    plugin_data["version"] = version
    outputs[".claude-plugin/plugin.json"] = (
        json.dumps(plugin_data, indent=2, ensure_ascii=False) + "\n"
    )

    return outputs


def check_drift(root=ROOT):
    """Return list of drift descriptions if generated files differ or extra files exist."""
    expected = expected_outputs(root)
    drifts = []

    for rel, content in sorted(expected.items()):
        target = root / rel
        if not target.is_file():
            drifts.append(f"Missing generated file: {rel}")
            continue
        actual_bytes = target.read_bytes()
        expected_bytes = content.encode("utf-8")
        if actual_bytes != expected_bytes:
            drifts.append(f"Out-of-date generated file: {rel}")

    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for existing in sorted(skills_dir.rglob("*")):
            if existing.is_dir() or "__pycache__" in existing.parts:
                continue
            rel = existing.relative_to(root).as_posix()
            if rel not in expected:
                drifts.append(f"Stale untracked generated file: {rel}")

    return drifts


def write_generated(root=ROOT):
    """Write all generated skill files and remove stale files under skills/."""
    expected = expected_outputs(root)
    skills_dir = root / "skills"

    # Remove stale files under skills/ before writing
    if skills_dir.is_dir():
        for existing in sorted(skills_dir.rglob("*")):
            if existing.is_file() and "__pycache__" not in existing.parts:
                rel = existing.relative_to(root).as_posix()
                if rel not in expected:
                    existing.unlink()

    for rel, content in sorted(expected.items()):
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")

    return sorted(expected)


def main(argv):
    if "--check" in argv:
        drifts = check_drift()
        if drifts:
            for item in drifts:
                print(item, file=sys.stderr)
            return 1
        print("Build check passed: zero drift.")
        return 0

    written = write_generated()
    print(f"Generated {len(written)} files cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
