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


def build_skill_markdown(style_config, intro_md, partials):
    """Assemble standalone SKILL.md for a single style."""
    frontmatter = "\n".join(
        [
            "---",
            f"name: {style_config['name']}",
            f"description: {style_config['description']}",
            "disable-model-invocation: true",
            "allowed-tools: Bash, Read, Write, Glob, Grep",
            "---",
        ]
    )
    sections = [frontmatter, "", intro_md.strip()]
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
