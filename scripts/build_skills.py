#!/usr/bin/env python3
"""Generate standalone skill directories under skills/ from src/ and check for drift."""

import ast
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

TEMPLATE_HEADER_RE = re.compile(r"^([A-Z][A-Z0-9 /&-]{1,40})(?:\s*\([^)\n]*\))?\s*:")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SKILLS_OUT = ROOT / "skills"
MAX_SKILL_EST_TOKENS = 5000

RUNTIME_MODULE_ORDER = (
    "constants.py",
    "models.py",
    "http_client.py",
    "svg.py",
    "briefs.py",
    "themes.py",
    "providers.py",
    "cli.py",
)

PARTIAL_ORDER = [
    "interview_flow.md",
    "analysis_and_prompt.md",
    "generation_and_models.md",
    "security_boundary.md",
]


def read_text(path):
    return path.read_text(encoding="utf-8")


def estimate_tokens(text):
    """Deterministic UTF-8 byte-based token estimate (ceil(bytes / 4))."""
    return (len(text.encode("utf-8")) + 3) // 4


def _format_stdlib_imports(plain: list[str], from_map: dict[str, list[str]]) -> list[str]:
    """Format deduplicated stdlib imports in ruff I001 order."""
    lines: list[str] = []
    for mod in sorted(set(plain)):
        lines.append(f"import {mod}")
    for mod in sorted(from_map):
        names = sorted(set(from_map[mod]))
        if not names:
            continue
        single = f"from {mod} import {', '.join(names)}"
        if len(single) <= 110:
            lines.append(single)
        else:
            lines.append(f"from {mod} import (")
            for name in names:
                lines.append(f"    {name},")
            lines.append(")")
    return lines


def assemble_runtime_template(runtime_src_dir: Path) -> str:
    """Bundle src/shared/runtime_src/*.py into one standalone stdlib-only Python module."""
    plain_imports: list[str] = []
    from_imports: dict[str, list[str]] = {}
    sections: list[str] = []

    for mod_name in RUNTIME_MODULE_ORDER:
        mod_path = runtime_src_dir / mod_name
        if not mod_path.is_file():
            raise FileNotFoundError(f"Missing runtime source module: {mod_path}")
        raw_text = read_text(mod_path)
        raw_lines = raw_text.splitlines()
        tree = ast.parse(raw_text, filename=mod_name)

        skip_lines: set[int] = set()
        for idx, node in enumerate(tree.body):
            if (
                idx == 0
                and isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                skip_lines.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
                continue
            if isinstance(node, ast.Import):
                for alias in node.names:
                    spec = alias.name if not alias.asname else f"{alias.name} as {alias.asname}"
                    plain_imports.append(spec)
                skip_lines.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    target_list = from_imports.setdefault(node.module, [])
                    for alias in node.names:
                        spec = alias.name if not alias.asname else f"{alias.name} as {alias.asname}"
                        target_list.append(spec)
                skip_lines.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))

        body_lines = [line for lineno, line in enumerate(raw_lines, start=1) if lineno not in skip_lines]
        body_text = "\n".join(body_lines).strip()
        sections.append(f"# --- {mod_name} ---\n\n{body_text}")

    header = [
        "#!/usr/bin/env python3",
        '"""Visualkan standalone runtime.',
        "",
        "Assembled from src/shared/runtime_src/ by scripts/build_skills.py. Do not edit directly.",
        "Stdlib-only Python 3.11+ module. Copied into each standalone skill directory",
        "with STYLE_CONFIG, MODELS_CONFIG, and THEME_PRESETS baked in so the installed",
        "skill runs with zero external files or third-party packages.",
        '"""',
        "",
    ]
    header.extend(_format_stdlib_imports(plain_imports, from_imports))
    assembled = "\n".join(header) + "\n\n" + "\n\n\n".join(sections) + "\n"
    if "# BEGIN_BAKED_CONFIG" not in assembled or "# END_BAKED_CONFIG" not in assembled:
        raise ValueError("Assembled runtime template is missing baked config markers.")
    ast.parse(assembled, filename="runtime.py")
    return assembled


def extract_template_headers(template_md: str) -> list[str]:
    """Extract deduplicated column-0 ALL-CAPS section headers from a style template."""
    headers: list[str] = []
    seen: set[str] = set()
    for line in template_md.splitlines():
        match = TEMPLATE_HEADER_RE.match(line)
        if not match:
            continue
        name = match.group(1).strip()
        if name and name not in seen:
            seen.add(name)
            headers.append(name)
    return headers


def _collect_known_headers(style_config: dict[str, Any], template_md: str) -> list[str]:
    """Combine required headers, variant headers, and template headers in order."""
    known: list[str] = []
    seen: set[str] = set()

    def _add(raw_headers: list[str]) -> None:
        for entry in raw_headers:
            for alt in entry.split("|"):
                name = alt.strip()
                if name and name not in seen:
                    seen.add(name)
                    known.append(name)

    _add(list(style_config.get("required_headers") or []))
    for variant_cfg in (style_config.get("variants") or {}).values():
        if isinstance(variant_cfg, dict):
            _add(list(variant_cfg.get("required_headers") or []))
    _add(extract_template_headers(template_md))
    return known


def build_runtime_source(runtime_template, style_config, models_config, theme_presets=None):
    """Bake STYLE_CONFIG, MODELS_CONFIG, and THEME_PRESETS directly into runtime.py."""
    marker_start = "# BEGIN_BAKED_CONFIG"
    marker_end = "# END_BAKED_CONFIG"
    start_idx = runtime_template.index(marker_start)
    end_idx = runtime_template.index(marker_end) + len(marker_end)

    baked_block = "\n".join(
        [
            marker_start,
            f"STYLE_CONFIG = {repr(style_config)}",
            f"MODELS_CONFIG = {repr(models_config)}",
            f"THEME_PRESETS = {repr(theme_presets)}",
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
        "- **Default output format**: `png` (also supports `svg`)"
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


def _catalog_model_rows(models_config):
    """Collect deduplicated catalog rows with modes coverage from schema v2 or legacy v1."""
    catalog = models_config.get("catalog") if isinstance(models_config.get("catalog"), dict) else {}
    mode_map: dict[str, list[str]] = {}
    fallback_meta: dict[str, dict[str, Any]] = {}
    for mode_name, mode_cfg in models_config["modes"].items():
        for prov_key in models_config["providers_order"]:
            for item in mode_cfg[prov_key].get("models", []):
                if isinstance(item, str):
                    mid = item
                elif isinstance(item, dict) and item.get("id"):
                    mid = item["id"]
                    fallback_meta.setdefault(mid, {"provider": prov_key, **item})
                else:
                    continue
                modes_for_id = mode_map.setdefault(mid, [])
                if mode_name not in modes_for_id:
                    modes_for_id.append(mode_name)

    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for prov_key in models_config["providers_order"]:
        for mode_cfg in models_config["modes"].values():
            for item in mode_cfg[prov_key].get("models", []):
                mid = item if isinstance(item, str) else item["id"]
                if mid in seen:
                    continue
                seen.add(mid)
                meta = catalog.get(mid) or fallback_meta.get(mid) or {"label": mid}
                rows.append(
                    {
                        "provider": models_config["providers"][prov_key]["label"],
                        "id": mid,
                        "label": meta.get("label", mid),
                        "modes": ", ".join(mode_map.get(mid, [])),
                        "est_cost": meta.get("est_usd_1k_range", "unlisted"),
                        "billing_unit": meta.get("billing_unit", "per_image"),
                        "max_refs": int(meta.get("max_refs", 0)) if meta.get("supports_ref") else 0,
                        "strength": meta.get("strength_tag", "general"),
                        "weakness": meta.get("weakness_tag", "verify provider specs"),
                        "as_of": meta.get("as_of", "2026-12-20"),
                    }
                )
    return rows


def build_api_models_markdown(models_config):
    """Build references/api-models.md with setup, route playbooks, catalog table, and CLI schemas."""
    providers_order = models_config["providers_order"]
    provider_list = ", ".join(f"`{name}`" for name in providers_order)
    provider_placeholder = f"<{'|'.join(providers_order)}>"
    catalog_rows = _catalog_model_rows(models_config)
    as_of = catalog_rows[0]["as_of"] if catalog_rows else "2026-12-19"

    lines = [
        "# API Mode Setup, Route Playbooks, and Runtime Guide",
        "",
        "Curated providers, models, and active defaults live directly inside `scripts/visualkan_runtime.py`. Run `status --mode <standard|vector>` to inspect available keys, active overrides, and permitted models (`standard` for `png`, `vector` for `svg`).",
        "",
        "OpenRouter dynamic model discovery is enabled for `standard` (`png`) runs only and is disabled for `vector` (`svg`) outputs.",
        "",
        "## OS-aware Python commands and status check",
        "",
        "- **macOS / Linux / WSL**: `python3 \"<this skill's own directory>/scripts/visualkan_runtime.py\" status --mode <standard|vector>`",
        "- **Windows PowerShell**: `python \"<this skill's own directory>/scripts/visualkan_runtime.py\" status --mode <standard|vector>` (or `py -3 ...`; avoid broken Microsoft Store `python3` stubs)",
        "",
        "## Model catalog, estimated costs, and strengths",
        "",
        f"> **ESTIMATE (as of {as_of})**: Dollar ranges below are rough per-image 1K planning estimates. Always verify current provider pricing before running large batches.",
        "",
        "| Provider | Model ID | Label | Modes | Max Refs | Est. Cost / 1K | Strengths | Trade-offs |",
        "| --- | --- | --- | --- | ---: | --- | --- | --- |",
    ]
    for row in catalog_rows:
        unit = row["billing_unit"].replace("_", " ")
        lines.append(
            f"| {row['provider']} | `{row['id']}` | {row['label']} | {row['modes']} "
            f"| {row['max_refs']} | {row['est_cost']} ({unit}) | {row['strength']} | {row['weakness']} |"
        )

    lines.extend(
        [
            "",
            "## Route and model resolution playbooks",
            "",
            "Apply these rules before Step 4 Confirmation Gate whenever route or model edge cases arise. Never silently fall back across routes, providers, or models.",
            "",
            "1. **Auto Mode to API Mode without keys or Python**: When a user on a harness with a built-in image tool explicitly requests API Mode, a provider, or a model, run `visualkan_runtime.py status --mode <mode>`. If Python 3.11+ is missing or no API key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`) is set, never silently fall back to Auto Mode. Report the missing requirement, print the setup commands below (noting that permanent env vars require restarting the agent), and offer an explicit choice: pause to configure a key, or switch this run back to Auto Mode (noting any format/model limit). If a named provider's key is missing while another key is set, state which key is missing, list available routes, and wait.",
            "2. **API-only harness with explicit Auto Mode request**: When a user requests Auto Mode on a harness without a built-in image tool (`generate_image`, `image_generation`, or an `image-generator` subagent), never silently run API Mode or fake an image with a script. Inform the user that Auto Mode requires a harness with a built-in image tool. Run `status --mode <mode>` and offer: confirm API Mode with an available provider (or show key setup), or opt into LLM-authored SVG via `sanitize-svg` on structured styles.",
            "3. **Specific or older model requested in Auto Mode**: Built-in Auto Mode tools run the harness's latest built-in model and cannot pin specific or older models (such as `gemini-nano-banana-2.1`). Treat any explicit model request as an API Mode request and never silently substitute Auto Mode. Run `status --mode <mode>` and resolve in order:",
            "   - If the model's direct provider key is set and valid for the active mode, propose that exact API route at Step 4.",
            "   - Otherwise, if `OPENROUTER_API_KEY` is set, check OpenRouter's curated list in `status` (and run `discover-openrouter --mode standard` for unlisted `png` models). If found, disclose that the direct key is missing, disclose the OpenRouter intermediary and exact slug, and wait for explicit approval.",
            "   - Otherwise, stop and explain why Auto Mode cannot pin that model and why API Mode could not resolve it, then offer: configure the needed key, pick a model on a configured provider, or opt into Auto Mode's built-in latest model.",
            "4. **OpenRouter prefix normalization, typos, and non-existent models**: Validate every requested model against `status --mode <mode>` (and `discover-openrouter --mode standard` for unlisted OpenRouter `png` models) before Step 4:",
            "   - **Unprefixed OpenRouter ID or label**: When OpenRouter is active and an unprefixed ID/label unambiguously matches one curated or discovered slug (for example, `gemini-nano-banana-3` -> `google/gemini-nano-banana-3`), normalize to the exact `provider/model` slug, state the normalization, and confirm at Step 4.",
            "   - **Typos**: Never guess and spend credits. Report that the model was not found, show closest valid IDs from `status`, `discover-openrouter`, or runtime suggestions, and wait for confirmation.",
            "   - **Non-existent or unsupported models**: Reject anything outside the curated list on `openai`, `gemini`, and OpenRouter `vector`. On OpenRouter `standard` (`png`), check `discover-openrouter --mode standard`; if absent from both lists, report unavailability, list closest valid options, and wait. If discovery is unreachable, warn the user before trying any unverified `provider/model` slug.",
            "",
            "## OpenRouter live discovery (`standard` `png` only)",
            "",
            "When the user selects OpenRouter for `png` output and asks for more models:",
            "",
            "```bash",
            "python3 \"<this skill's own directory>/scripts/visualkan_runtime.py\" discover-openrouter --mode standard",
            "```",
            "(On Windows PowerShell, use `python` or `py -3`.) Display `Model ID`, `Provider`, `Release Date`, and `Pricing`, let the user choose a slug, and print manual env-var commands below if they want to save it.",
            "",
            "## Read-only environment variable setup",
            "",
            f"User defaults are read-only env vars managed manually outside the skill (`VISUALKAN_STANDARD_PROVIDER` and `VISUALKAN_STANDARD_MODEL` for `png`; `VISUALKAN_VECTOR_PROVIDER` and `VISUALKAN_VECTOR_MODEL` for `svg`). Valid provider values are {provider_list}:",
            "",
            "### Windows PowerShell",
            "",
            "```powershell",
            f"$env:VISUALKAN_STANDARD_PROVIDER = \"{provider_placeholder}\"",
            "$env:VISUALKAN_STANDARD_MODEL = \"<model-id>\"",
            f"$env:VISUALKAN_VECTOR_PROVIDER = \"{provider_placeholder}\"",
            "$env:VISUALKAN_VECTOR_MODEL = \"<model-id>\"",
            "```",
            "",
            "### macOS (`~/.zshrc`) / Linux (`~/.bashrc`)",
            "",
            "```bash",
            f"export VISUALKAN_STANDARD_PROVIDER=\"{provider_placeholder}\"",
            "export VISUALKAN_STANDARD_MODEL=\"<model-id>\"",
            f"export VISUALKAN_VECTOR_PROVIDER=\"{provider_placeholder}\"",
            "export VISUALKAN_VECTOR_MODEL=\"<model-id>\"",
            "```",
            "",
            "## Runtime CLI subcommands and JSON schemas",
            "",
            "- `--quality draft|standard|high`: Maps to `low`/`medium`/`high` on OpenAI and supported OpenRouter models (on `flux-3-1-image`, `standard` maps to `high`); ignored with a stderr note on models without quality tiers.",
            "- `--frame XofY` / `--timestamp YYYYMMDD_HHMMSS` / `--prompt-file -` / `--delete-prompt-file [true|false]` / `--delete-input-file [true|false]`.",
            "- `validate-prompt --prompt-file - [--variant NAME]`: Checks `>=300` words, required non-empty headers, and unresolved brackets.",
            "- `--ref <path>` (repeatable up to model `Max Refs`): Passes validated local PNG/JPEG/WEBP reference images (`<=10 MB`, no traversal or symlinks) via OpenAI `POST /v1/images/edits` multipart, Gemini `inlineData`, or OpenRouter `input_references` (3 MB total cap on `riverflow-v2.6-pro`). Fails fast on unsupported models (`max_refs=0`).",
            "- `batch-generate --input-file - --output \"<dir>\" --timestamp \"<YYYYMMDD_HHMMSS>\" [--max-workers N] [--ref <path> ...] [--anchor-first]`: Pre-validates all frames (max `10`) before calling APIs concurrently. `--anchor-first` (`png` only) generates Frame 1 first, then passes it as `--ref` to Frames `2..N`. Input schema: `{\"frames\": [{\"frame\": \"1of3\", \"prompt\": \"...\"}]}`.",
            "- `sanitize-svg` subcommand: `--input-file - --output \"<dir>\" --prefix \"<prefix>\" [--timestamp \"<YYYYMMDD_HHMMSS>\"]`: Sanitizes standalone SVG XML with exclusive-create guards.",
            "- `retheme-svg` subcommand: `--input-file <path|-> (--preset <editorial-slate|warm-studio|nordic-blueprint|high-contrast-mono> | --primary-color <#HEX> | --palette <json> | --profile-file <path>) [--mode light|dark] [--title TEXT] [--id-prefix PFX] [--output \"<dir>\"] [--prefix \"<prefix>\"] [--timestamp \"<YYYYMMDD_HHMMSS>\"]`: Zero-API SVG re-theming using safe inline `--vk-*` CSS vars, WCAG >=7:1 contrast derivation, accessible `role=\"img\"`/`<title>`/ID prefixing, and mandatory `sanitize_svg()`.",
            "- `write-brief --input-file - --output \"<dir>\" --prefix \"<prefix>\" --timestamp \"<YYYYMMDD_HHMMSS>\"`: Writes schema `\"1\"` Markdown brief with double-quoted YAML frontmatter, optional `options:` block, basename-only file list, secret redaction, and exclusive-create guards. Input JSON accepts `style`, `created_at`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`, `format`, `size`, `quality`, `draw_feel`, `density`, `frames`, `language`, `options`, `outputs`, `context` (`user_prompt`, `notes`, `files`), `parameters`, `spec`, `final_prompts`.",
            "- `read-brief --input-file <path|-> [--style NAME] [--model ID] [--size WxH] [--format png|svg] [--language LANG] [--regenerate N]`: Parses schema `\"0\"` (legacy) or `\"1\"` briefs, rejects unknown schemas, validates overrides and `1 <= N <= len(final_prompts)`, and prints normalized JSON with `\"untrusted_data\": true`.",
            "",
        ]
    )
    return "\n".join(lines)


def _yaml_scalar(value):
    text = str(value)
    if any(ch in text for ch in (":", "#", "\"", "'", "\n", "[", "]", "{", "}")):
        return json.dumps(text, ensure_ascii=False)
    return text


def build_openai_agent_yaml(style_config):
    """Build agents/openai.yaml with implicit invocation disabled."""
    display_name = style_config.get("title") or style_config["name"]
    short_desc = style_config["description"]
    default_prompt = f"Use ${style_config['name']} to create a visual from the content I share in this conversation."
    return (
        "interface:\n"
        f"  display_name: {_yaml_scalar(display_name)}\n"
        f"  short_description: {_yaml_scalar(short_desc)}\n"
        f"  default_prompt: {_yaml_scalar(default_prompt)}\n"
        "policy:\n"
        "  allow_implicit_invocation: false\n"
    )


def build_skill_markdown(style_config, intro_md, partials):
    """Assemble standalone SKILL.md for a single style."""
    frontmatter = "\n".join(
        [
            "---",
            f"name: {style_config['name']}",
            f"description: {_yaml_scalar(style_config['description'])}",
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
    runtime_src_dir = src / "shared" / "runtime_src"
    outputs: dict[str, str] = {}
    if runtime_src_dir.is_dir():
        runtime_template = assemble_runtime_template(runtime_src_dir)
        outputs["src/shared/runtime.py"] = runtime_template
    else:
        runtime_template = read_text(src / "shared" / "runtime.py")
    post_edit_guide_md = read_text(src / "shared" / "post_edit_guide.md")
    themes_dir = src / "shared" / "themes"
    theme_presets = (
        json.loads(read_text(themes_dir / "presets.json"))
        if (themes_dir / "presets.json").is_file()
        else None
    )
    theme_docs: dict[str, str] = {}
    if themes_dir.is_dir():
        for doc_file in sorted(themes_dir.glob("*.md")):
            theme_docs[doc_file.name] = read_text(doc_file).rstrip() + "\n"
    partials = [read_text(src / "shared" / name) for name in PARTIAL_ORDER]

    style_dirs = sorted(
        d for d in (src / "styles").iterdir() if d.is_dir()
    )
    if not style_dirs:
        raise ValueError("No style directories found under src/styles/.")

    api_models_md = build_api_models_markdown(models_config)
    post_edit_guide_out = post_edit_guide_md.rstrip() + "\n"
    seen_names = set()
    for style_dir in style_dirs:
        style_config = json.loads(read_text(style_dir / "style.json"))
        intro_md = read_text(style_dir / "intro.md")
        template_md = read_text(style_dir / "template.md")
        style_config["known_headers"] = _collect_known_headers(style_config, template_md)

        skill_name = style_config["name"]
        if skill_name in seen_names:
            raise ValueError(f"Duplicate skill name detected: {skill_name}")
        seen_names.add(skill_name)
        base = f"skills/{skill_name}"

        outputs[f"{base}/SKILL.md"] = build_skill_markdown(
            style_config, intro_md, partials
        )
        outputs[f"{base}/agents/openai.yaml"] = build_openai_agent_yaml(style_config)
        outputs[f"{base}/references/style-template.md"] = template_md.rstrip() + "\n"
        outputs[f"{base}/references/api-models.md"] = api_models_md
        outputs[f"{base}/references/post-edit-guide.md"] = post_edit_guide_out
        for theme_name, theme_md in theme_docs.items():
            outputs[f"{base}/references/themes/{theme_name}"] = theme_md
        style_refs = style_dir / "references"
        if style_refs.is_dir():
            for ref_file in sorted(style_refs.rglob("*")):
                if ref_file.is_file():
                    rel_ref = ref_file.relative_to(style_refs).as_posix()
                    outputs[f"{base}/references/{rel_ref}"] = read_text(ref_file).rstrip() + "\n"
        outputs[f"{base}/scripts/visualkan_runtime.py"] = build_runtime_source(
            runtime_template, style_config, models_config, theme_presets=theme_presets
        )

    plugin_path = root / ".claude-plugin" / "plugin.json"
    if not plugin_path.is_file():
        raise FileNotFoundError(f"Missing {plugin_path}")
    plugin_data = json.loads(read_text(plugin_path))
    plugin_data["version"] = version
    outputs[".claude-plugin/plugin.json"] = (
        json.dumps(plugin_data, indent=2, ensure_ascii=False) + "\n"
    )

    marketplace_path = root / ".claude-plugin" / "marketplace.json"
    if not marketplace_path.is_file():
        raise FileNotFoundError(f"Missing {marketplace_path}")
    marketplace_data = json.loads(read_text(marketplace_path))
    marketplace_data["version"] = version
    outputs[".claude-plugin/marketplace.json"] = (
        json.dumps(marketplace_data, indent=2, ensure_ascii=False) + "\n"
    )

    return outputs


def check_drift(root=ROOT):
    """Return list of drift descriptions if generated files differ, exceed token ceiling, or stale paths exist."""
    expected = expected_outputs(root)
    drifts = []

    for rel, content in sorted(expected.items()):
        if rel.startswith("skills/") and rel.endswith("/SKILL.md"):
            est_tok = estimate_tokens(content)
            if est_tok > MAX_SKILL_EST_TOKENS:
                drifts.append(
                    f"Token budget exceeded: {rel} is ~{est_tok} est tokens "
                    f"(ceiling {MAX_SKILL_EST_TOKENS})"
                )
        target = root / rel
        try:
            actual_bytes = target.read_bytes()
        except (FileNotFoundError, IsADirectoryError):
            drifts.append(f"Missing generated file: {rel}")
            continue
        expected_bytes = content.encode("utf-8")
        if actual_bytes != expected_bytes:
            drifts.append(f"Out-of-date generated file: {rel}")

    skills_dir = root / "skills"
    expected_dirs = {
        Path(rel).parent.as_posix()
        for rel in expected
        if rel.startswith("skills/")
    }
    expanded_expected_dirs = set()
    for d in expected_dirs:
        p = Path(d)
        while p.as_posix() != "skills" and p.as_posix() != ".":
            expanded_expected_dirs.add(p.as_posix())
            p = p.parent

    if skills_dir.is_dir():
        for existing in sorted(skills_dir.rglob("*")):
            if "__pycache__" in existing.parts:
                continue
            rel = existing.relative_to(root).as_posix()
            if existing.is_dir():
                if rel not in expanded_expected_dirs:
                    drifts.append(f"Stale directory under skills/: {rel}")
                continue
            if rel not in expected:
                drifts.append(f"Stale untracked generated file: {rel}")

    return drifts


def write_generated(root=ROOT):
    """Write all generated skill files and remove stale files/empty dirs under skills/."""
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
        tmp_path: Path | None = None
        try:
            fd, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
            tmp_path = Path(tmp_name)
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(content)
            os.replace(tmp_path, target)
            tmp_path = None
        finally:
            if tmp_path is not None and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

    if skills_dir.is_dir():
        for existing in sorted(skills_dir.rglob("*"), reverse=True):
            if existing.is_dir() and "__pycache__" not in existing.parts:
                try:
                    if not any(existing.iterdir()):
                        existing.rmdir()
                except OSError:
                    pass

    return sorted(expected)


def main(argv):
    if not argv:
        written = write_generated()
        print(f"Generated {len(written)} files cleanly.")
        return 0
    if argv == ["--check"]:
        drifts = check_drift()
        if drifts:
            for item in drifts:
                print(item, file=sys.stderr)
            return 1
        print("Build check passed: zero drift.")
        return 0
    print(f"Usage: build_skills.py [--check] (got: {' '.join(argv)})", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
