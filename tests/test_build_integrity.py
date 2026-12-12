"""Structural integrity and standalone isolation tests for generated skills."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_skills  # noqa: E402
import release_notes  # noqa: E402

EXPECTED_SKILLS = [
    "visualkan-diagram",
    "visualkan-infographic",
    "visualkan-mindmap",
    "visualkan-mockup",
    "visualkan-presentation",
    "visualkan-whiteboard",
]


def test_generated_skills_match_source_with_zero_drift():
    assert build_skills.check_drift(ROOT) == []


def test_expected_six_standalone_skills_exist_without_legacy_sidecars():
    skills_dir = ROOT / "skills"
    actual = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    assert actual == EXPECTED_SKILLS

    for name in EXPECTED_SKILLS:
        skill_dir = skills_dir / name
        assert (skill_dir / "SKILL.md").is_file()
        assert (skill_dir / "references" / "style-template.md").is_file()
        assert (skill_dir / "scripts" / "visualkan_runtime.py").is_file()
        assert not list(skill_dir.glob("*.metadata.json"))


def test_frontmatter_and_zero_cross_skill_references():
    forbidden_patterns = [
        r"\.\./",
        r"visualkan-wizard",
        r"VISUALKAN-WIZARD-RUN",
        r"\bADR\s+\d+",
    ]
    for name in EXPECTED_SKILLS:
        skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = skill_md.split("---", 2)[1]
        assert f"name: {name}" in frontmatter
        assert "description:" in frontmatter
        assert re.search(r"disable-model-invocation:\s*true", frontmatter)
        assert re.search(r"allowed-tools:\s*Bash, Read, Write$", frontmatter, re.M)
        assert "Glob" not in frontmatter and "Grep" not in frontmatter
        assert "argument-hint:" not in frontmatter
        assert "https://openrouter.ai/api/v1/models?output_modalities=image" in skill_md
        assert "https://openrouter.ai/api/v1/images/models" in skill_md
        assert "set-default" not in skill_md
        assert "config.json" not in skill_md

        for file_path in (ROOT / "skills" / name).rglob("*"):
            if file_path.is_dir() or "__pycache__" in file_path.parts:
                continue
            text = file_path.read_text(encoding="utf-8")
            for pattern in forbidden_patterns:
                assert not re.search(pattern, text), (
                    f"{file_path.relative_to(ROOT)} matched forbidden pattern {pattern}"
                )


def test_every_required_header_exists_in_its_style_template():
    for style_dir in sorted((ROOT / "src" / "styles").iterdir()):
        if not style_dir.is_dir():
            continue
        style_cfg = json.loads((style_dir / "style.json").read_text(encoding="utf-8"))
        template = (
            ROOT / "skills" / style_cfg["name"] / "references" / "style-template.md"
        ).read_text(encoding="utf-8")
        if "variants" in style_cfg:
            for variant_name, spec in style_cfg["variants"].items():
                for header in spec["required_headers"]:
                    assert header in template, (
                        f"{style_cfg['name']} ({variant_name}) missing header {header}"
                    )
        else:
            for header in style_cfg["required_headers"]:
                assert header in template, f"{style_cfg['name']} missing header {header}"


def test_each_generated_skill_runs_standalone_outside_repo(tmp_path):
    clean_env = {
        "PATH": os.environ.get("PATH", ""),
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        "HOME": str(tmp_path),
        "USERPROFILE": str(tmp_path),
    }
    for name in EXPECTED_SKILLS:
        isolated = tmp_path / name
        shutil.copytree(ROOT / "skills" / name, isolated)
        runtime_py = isolated / "scripts" / "visualkan_runtime.py"
        result = subprocess.run(
            [sys.executable, str(runtime_py), "status"],
            cwd=str(tmp_path),
            env=clean_env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"{name} failed standalone: {result.stderr}"
        assert f"Skill: {name}" in result.stdout


def test_plugin_manifests_and_release_notes_align_with_version():
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    marketplace = json.loads(
        (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    assert plugin["version"] == version
    assert "skills" not in plugin
    assert marketplace["plugins"][0]["name"] == plugin["name"]
    assert marketplace["plugins"][0]["source"] == "./"
    assert release_notes.run_guard(f"v{version}", ROOT) == []
    assert "Security hardening" in release_notes.extract_changelog_section(version, ROOT)


def test_public_docs_do_not_link_to_private_developer_files():
    private_names = {
        "AGENTS.md",
        "CLAUDE.md",
        "lessons.md",
        "progress.md",
        "LESSONS.md",
        "PROGRESS.md",
    }
    user_docs = [
        ROOT / "README.md",
        ROOT / "docs" / "installation.md",
        ROOT / "docs" / "quick-start.md",
        ROOT / "docs" / "user-guide.md",
        ROOT / "docs" / "troubleshooting.md",
        ROOT / "docs" / "faq.md",
    ]
    public_docs = user_docs + [
        ROOT / "docs" / "architecture.md",
        ROOT / "docs" / "releasing.md",
        ROOT / "docs" / "security.md",
    ]
    for doc_path in user_docs:
        assert doc_path.is_file(), f"Missing user doc: {doc_path.relative_to(ROOT)}"
        text = doc_path.read_text(encoding="utf-8")
        assert "set-default" not in text
        assert "~/.visualkan/config.json" not in text

    for doc_path in public_docs:
        assert doc_path.is_file(), f"Missing public doc: {doc_path.relative_to(ROOT)}"
        text = doc_path.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel_target = target.split("#", 1)[0]
            if not rel_target:
                continue
            resolved = (doc_path.parent / rel_target).resolve()
            assert resolved.exists(), (
                f"{doc_path.relative_to(ROOT)} links to missing file {target}"
            )
            assert resolved.name in {p.name for p in resolved.parent.iterdir()}, (
                f"{doc_path.relative_to(ROOT)} link {target} has mismatched filename case"
            )
            assert resolved.name not in private_names, (
                f"{doc_path.relative_to(ROOT)} links to private file {resolved.name}"
            )


def test_examples_gallery_is_complete_and_valid():
    sys.path.insert(0, str(ROOT / "src" / "shared"))
    import runtime  # noqa: E402

    examples_dir = ROOT / "examples"
    gallery = (examples_dir / "README.md").read_text(encoding="utf-8")
    styles = ["whiteboard", "infographic", "presentation", "diagram", "mindmap", "mockup"]

    for style_key in styles:
        style_cfg = json.loads(
            (ROOT / "src" / "styles" / style_key / "style.json").read_text(encoding="utf-8")
        )
        style_dir = examples_dir / style_key
        subdirs = sorted(p for p in style_dir.iterdir() if p.is_dir())
        assert len(subdirs) == 2, f"{style_key} must have 2 examples, found {len(subdirs)}"
        for example_dir in subdirs:
            rel_link = f"{style_key}/{example_dir.name}/README.md"
            assert rel_link in gallery, f"examples/README.md missing link to {rel_link}"
            readme_text = (example_dir / "README.md").read_text(encoding="utf-8")
            for heading in (
                "## 1. Initial prompt",
                "## 2. Interview summary",
                "## 3. Mid-work brief",
                "## 4. Generated output",
                "## 5. Delivery summary",
            ):
                assert heading in readme_text, f"{rel_link} missing {heading}"
            img_files = [
                f for f in example_dir.iterdir() if f.is_file() and f.stem == "output" and f.suffix in (".jpg", ".png", ".webp")
            ]
            assert len(img_files) == 1 and img_files[0].stat().st_size > 1024, (
                f"{rel_link} missing non-empty output image"
            )
            assert f"]({img_files[0].name})" in readme_text
            match = re.search(r"<details>.*?```text\n(.*?)\n```\s*</details>", readme_text, re.S)
            assert match, f"{rel_link} missing full image prompt block"
            variant = (
                ("structured" if "structured" in example_dir.name else "colorful")
                if style_key == "mindmap"
                else None
            )
            assert runtime.prompt_gaps(match.group(1), style_cfg, variant=variant) == []
