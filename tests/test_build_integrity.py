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
        assert (skill_dir / "agents" / "openai.yaml").is_file()
        assert (skill_dir / "references" / "style-template.md").is_file()
        assert (skill_dir / "references" / "api-models.md").is_file()
        assert (skill_dir / "references" / "post-edit-guide.md").is_file()
        assert (skill_dir / "scripts" / "visualkan_runtime.py").is_file()
        for preset in ("editorial-slate", "warm-studio", "nordic-blueprint", "high-contrast-mono"):
            assert (skill_dir / "references" / "themes" / f"{preset}.md").is_file()
        assert not list(skill_dir.glob("*.metadata.json"))
        agent_yaml = (skill_dir / "agents" / "openai.yaml").read_text(encoding="utf-8")
        assert "allow_implicit_invocation: false" in agent_yaml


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
        assert re.search(r"allowed-tools:\s*Read, Write$", frontmatter, re.M)
        assert "Bash" not in frontmatter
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

        runtime_text = (ROOT / "skills" / name / "scripts" / "visualkan_runtime.py").read_text(
            encoding="utf-8"
        )
        assert not re.search(r"symlink(?:Sync)?\s*\(", runtime_text), (
            f"skills/{name}/scripts/visualkan_runtime.py matched FS-004 symlink pattern"
        )


def _has_header_in_template(header_spec, template_text):
    options = [opt.strip() for opt in header_spec.split("|") if opt.strip()]
    return any(re.search(rf"(?m)^{re.escape(opt)}\b", template_text) for opt in options)


def test_every_required_header_exists_in_its_style_template():
    for style_dir in sorted((ROOT / "src" / "styles").iterdir()):
        if not style_dir.is_dir():
            continue
        style_cfg = json.loads((style_dir / "style.json").read_text(encoding="utf-8"))
        template = (
            ROOT / "skills" / style_cfg["name"] / "references" / "style-template.md"
        ).read_text(encoding="utf-8")
        if "variants" in style_cfg:
            if style_cfg.get("style_key") == "mindmap":
                assert "### Variant B:" in template, "mindmap style-template.md missing '### Variant B:'"
                variant_a, variant_b = template.split("### Variant B:", 1)
                variant_sections = {"colorful": variant_a, "structured": variant_b}
            else:
                variant_sections = {}
            for variant_name, spec in style_cfg["variants"].items():
                section = variant_sections.get(variant_name, template)
                for header in spec["required_headers"]:
                    assert _has_header_in_template(header, section), (
                        f"{style_cfg['name']} ({variant_name}) missing header {header}"
                    )
        else:
            for header in style_cfg["required_headers"]:
                assert _has_header_in_template(header, template), (
                    f"{style_cfg['name']} missing header {header}"
                )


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
            [sys.executable, "-I", str(runtime_py), "status"],
            cwd=str(tmp_path),
            env=clean_env,
            stdin=subprocess.DEVNULL,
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
    assert marketplace["version"] == version
    assert plugin["author"]["name"] == "Davi Muammar"
    assert marketplace["owner"]["name"] == "Davi Muammar"
    assert "skills" not in plugin
    assert marketplace["plugins"][0]["name"] == plugin["name"]
    assert marketplace["plugins"][0]["source"] == "./"
    assert release_notes.run_guard(f"v{version}", ROOT) == []
    assert len(release_notes.extract_changelog_section(version, ROOT).strip()) > 20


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
        ROOT / "docs" / "parameters.md",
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
    expected_counts = {
        "whiteboard": 2,
        "infographic": 2,
        "presentation": 3,
        "diagram": 3,
        "mindmap": 2,
        "mockup": 2,
    }

    total_examples = 0
    for style_key, expected_count in expected_counts.items():
        style_cfg = json.loads(
            (ROOT / "src" / "styles" / style_key / "style.json").read_text(encoding="utf-8")
        )
        style_dir = examples_dir / style_key
        subdirs = sorted(p for p in style_dir.iterdir() if p.is_dir())
        assert len(subdirs) == expected_count, (
            f"{style_key} must have {expected_count} examples, found {len(subdirs)}"
        )
        total_examples += len(subdirs)
        for example_dir in subdirs:
            rel_link = f"{style_key}/{example_dir.name}/README.md"
            assert rel_link in gallery, f"examples/README.md missing link to {rel_link}"
            readme_text = (example_dir / "README.md").read_text(encoding="utf-8")
            for heading in (
                "## Provenance",
                "## 1. Initial prompt",
                "## 2. Interview summary",
                "## 3. Mid-work brief",
                "## 4. Generated output",
                "## 5. Delivery summary",
            ):
                assert heading in readme_text, f"{rel_link} missing {heading}"
            for gate_field in ("Options:", "Language:", "Quality:", "Output:", "API calls:"):
                assert gate_field in readme_text, f"{rel_link} Step 4 gate missing {gate_field}"
            img_files = [
                f
                for f in example_dir.iterdir()
                if f.is_file()
                and f.stem.startswith("output")
                and f.suffix in (".jpg", ".png", ".webp", ".svg")
            ]
            assert img_files and all(f.stat().st_size > 1024 for f in img_files), (
                f"{rel_link} missing non-empty output image(s)"
            )
            for img in img_files:
                assert f"]({img.name})" in readme_text, f"{rel_link} missing link to {img.name}"
            match = re.search(r"<details>.*?```text\n(.*?)\n```\s*</details>", readme_text, re.S)
            assert match, f"{rel_link} missing full image prompt block"
            variant = (
                ("structured" if "structured" in example_dir.name else "colorful")
                if style_key == "mindmap"
                else None
            )
            assert runtime.prompt_gaps(match.group(1), style_cfg, variant=variant) == []
    assert total_examples == 14


def test_models_json_matches_docs_and_generated_api_models():
    models_cfg = json.loads((ROOT / "src" / "shared" / "models.json").read_text(encoding="utf-8"))
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    user_guide_text = (ROOT / "docs" / "user-guide.md").read_text(encoding="utf-8")
    faq_text = (ROOT / "docs" / "faq.md").read_text(encoding="utf-8")

    assert "schema_version" in models_cfg and models_cfg["schema_version"] == 2
    assert "catalog" in models_cfg and len(models_cfg["catalog"]) == 13
    for prov_cfg in models_cfg["providers"].values():
        assert "url_template" in prov_cfg
    assert "vector" in models_cfg["modes"]
    assert "gif" not in models_cfg["modes"]
    assert models_cfg["modes"]["standard"]["openrouter"]["default"] == "bytedance-seed/seedream-5-5"
    assert "bytedance-seed/seedream-5-5" in faq_text

    vector_gemini_ids = set(models_cfg["modes"]["vector"]["gemini"]["models"])
    assert "gemini-nano-banana-2.1" not in vector_gemini_ids

    install_text = (ROOT / "docs" / "installation.md").read_text(encoding="utf-8")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    assert f"dapih/visualkan#v{version}" in install_text
    assert "Pi (`pi-coding-agent`)" in install_text

    assets_dir = ROOT / "assets" / "readme"
    all_docs_text = readme_text + "\n" + "\n".join(
        p.read_text(encoding="utf-8") for p in (ROOT / "docs").glob("*.md")
    )
    for asset in assets_dir.iterdir():
        if asset.is_file():
            assert asset.name in all_docs_text, f"Unreferenced asset: {asset.name}"

    all_model_ids = set()
    default_model_ids = set()
    for mode_entry in models_cfg["modes"].values():
        for provider_key in models_cfg["providers_order"]:
            provider_entry = mode_entry[provider_key]
            default_model_ids.add(provider_entry["default"])
            all_model_ids.add(provider_entry["default"])
            for item in provider_entry["models"]:
                model_id = item if isinstance(item, str) else item["id"]
                all_model_ids.add(model_id)
                assert model_id in models_cfg["catalog"], f"Model {model_id} missing from catalog"

    for model_id in sorted(all_model_ids):
        assert model_id in user_guide_text, f"docs/user-guide.md missing model ID {model_id}"
    for default_id in sorted(default_model_ids):
        assert default_id in readme_text, f"README.md missing default model ID {default_id}"

    for name in EXPECTED_SKILLS:
        skill_dir = ROOT / "skills" / name
        runtime_text = (skill_dir / "scripts" / "visualkan_runtime.py").read_text(encoding="utf-8")
        for model_id in sorted(all_model_ids):
            assert model_id in runtime_text, (
                f"skills/{name}/scripts/visualkan_runtime.py missing model ID {model_id}"
            )

        api_models_path = skill_dir / "references" / "api-models.md"
        api_models_text = api_models_path.read_text(encoding="utf-8")
        assert "| Provider | API Key Env | Model ID |" not in api_models_text
        for required_token in (
            "status --mode",
            "batch-generate",
            "write-brief",
            "read-brief",
            "--timestamp",
            "<openai|gemini|openrouter>",
            "## Model catalog, estimated costs, and strengths",
            "ESTIMATE",
            "## Route and model resolution playbooks",
        ):
            assert required_token in api_models_text, (
                f"{api_models_path.relative_to(ROOT)} missing {required_token}"
            )


def test_evals_suite_is_valid_and_covers_all_six_skills():
    evals_path = ROOT / "evals" / "evals.json"
    assert evals_path.is_file(), "Missing evals/evals.json"
    data = json.loads(evals_path.read_text(encoding="utf-8"))
    cases = data.get("evals")
    assert isinstance(cases, list) and len(cases) >= 29

    seen_ids = set()
    seen_names = set()
    covered_skills = set()
    forbidden_flags = ("--style", "--draw-level", "--complexity", "visualkan-wizard")
    allowed_settings_keys = {
        "output_format",
        "mode",
        "provider",
        "model",
        "size",
        "quality",
        "draw_feel",
        "density",
        "frame_mode",
        "multi_frame_mode",
        "language",
        "variant",
        "device",
        "platform",
        "fidelity",
        "theme",
        "layout",
        "visual_style",
        "ref",
        "anchor_first",
    }

    for case in cases:
        for field in ("id", "name", "skill", "prompt", "expected_output", "assertions"):
            assert field in case, f"Eval case missing field {field}: {case}"
        assert case["id"] not in seen_ids, f"Duplicate eval id: {case['id']}"
        assert case["name"] not in seen_names, f"Duplicate eval name: {case['name']}"
        seen_ids.add(case["id"])
        seen_names.add(case["name"])
        assert case["skill"] in EXPECTED_SKILLS, f"Unknown skill in eval: {case['skill']}"
        covered_skills.add(case["skill"])
        assert isinstance(case["prompt"], str) and case["prompt"].strip()
        assert isinstance(case["expected_output"], str) and case["expected_output"].strip()
        assert isinstance(case["assertions"], list) and len(case["assertions"]) >= 1
        if "settings" in case:
            assert isinstance(case["settings"], dict), f"settings must be object in {case['name']}"
            unknown_keys = set(case["settings"]) - allowed_settings_keys
            assert not unknown_keys, f"Unknown settings keys {unknown_keys} in {case['name']}"
            if "output_format" in case["settings"]:
                assert case["settings"]["output_format"] in ("png", "svg")
            if "mode" in case["settings"]:
                assert case["settings"]["mode"] in ("standard", "vector")
        for flag in forbidden_flags:
            assert flag not in case["prompt"], f"Deprecated flag {flag} in eval {case['name']}"

    assert covered_skills == set(EXPECTED_SKILLS)


def test_generated_skills_include_wizard_interview_and_route_edge_cases():
    for name in EXPECTED_SKILLS:
        skill_dir = ROOT / "skills" / name
        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        api_models = (skill_dir / "references" / "api-models.md").read_text(encoding="utf-8")
        assert "wizard" in skill_md.lower()
        assert "only unanswered questions" in skill_md.lower()
        assert "at most 3 questions per turn" in skill_md.lower()
        assert "### Route and model resolution rules" in skill_md
        assert "#### Step 7a: Delivery summary" in skill_md
        assert "#### Step 7b: Visual check and post-edit" in skill_md
        assert "Quality:" in skill_md
        assert "When NOT to use" in skill_md
        assert "VISUALKAN_VECTOR_GIF_" not in skill_md
        assert "VISUALKAN_VECTOR_GIF_" not in api_models
        for rule_title in (
            "Auto Mode to API Mode without keys or Python",
            "API-only harness with explicit Auto Mode request",
            "Specific or older model requested in Auto Mode",
            "OpenRouter prefix normalization, typos, and non-existent models",
        ):
            assert rule_title in skill_md
            assert rule_title in api_models


def test_skill_token_budget_and_infographic_orthogonal_references(tmp_path):
    for name in EXPECTED_SKILLS:
        skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        est_tok = build_skills.estimate_tokens(skill_md)
        assert est_tok <= 4338, f"{name} exceeded 30%-cut target: {est_tok} est tok"

    info_cfg = json.loads((ROOT / "src" / "styles" / "infographic" / "style.json").read_text(encoding="utf-8"))
    info_opts = {opt["name"]: opt["choices"] for opt in info_cfg["extra_options"]}
    layouts = info_opts["layout"]
    styles = [s for s in info_opts["visual_style"] if s != "custom"]
    assert len(layouts) == 10
    assert len(styles) == 8

    info_refs = ROOT / "skills" / "visualkan-infographic" / "references"
    for layout in layouts:
        assert (info_refs / "layouts" / f"{layout}.md").is_file(), f"Missing layout ref {layout}"
    for style in styles:
        assert (info_refs / "styles" / f"{style}.md").is_file(), f"Missing style ref {style}"
    assert not (info_refs / "styles" / "custom.md").exists()

    # Check CI 5,000 est-token ceiling drift guard
    assert build_skills.MAX_SKILL_EST_TOKENS == 5000
    (tmp_path / "VERSION").write_text("0.1.8\n", encoding="utf-8")
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "visualkan", "version": "0.1.8", "author": {"name": "Davi Muammar"}}),
        encoding="utf-8",
    )
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps({"name": "visualkan", "owner": {"name": "Davi Muammar"}, "plugins": [{"name": "visualkan", "source": "./"}]}),
        encoding="utf-8",
    )
    src_shared = tmp_path / "src" / "shared"
    src_shared.mkdir(parents=True)
    for fname in (
        "models.json",
        "runtime.py",
        "post_edit_guide.md",
        "interview_flow.md",
        "analysis_and_prompt.md",
        "generation_and_models.md",
        "security_boundary.md",
    ):
        shutil.copy2(ROOT / "src" / "shared" / fname, src_shared / fname)
    style_dir = tmp_path / "src" / "styles" / "bloat"
    style_dir.mkdir(parents=True)
    shutil.copy2(ROOT / "src" / "styles" / "diagram" / "style.json", style_dir / "style.json")
    shutil.copy2(ROOT / "src" / "styles" / "diagram" / "template.md", style_dir / "template.md")
    (style_dir / "intro.md").write_text("# Bloat\n" + ("word " * 5000), encoding="utf-8")
    build_skills.write_generated(tmp_path)
    drifts = build_skills.check_drift(tmp_path)
    assert any("Token budget exceeded" in d for d in drifts)


def test_generated_skills_include_post_edit_guide_with_progressive_disclosure():
    for name in EXPECTED_SKILLS:
        skill_dir = ROOT / "skills" / name
        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        assert "<skill-dir>/references/post-edit-guide.md" in skill_md
        assert "<this skill's own directory>/references/post-edit-guide.md" in skill_md

        guide_text = (skill_dir / "references" / "post-edit-guide.md").read_text(
            encoding="utf-8"
        )
        assert "## 1. Strict edit scope" in guide_text
        assert "target resolution canvas" in guide_text
        assert "polygon" in guide_text
        assert "intermediate erased canvas" in guide_text
        assert "## 5. SVG XML edits and zero-API re-theming" in guide_text
        assert "## 6. Targeted model-edit micro-prompts" in guide_text
        assert "## 7. Optional `PROMPTS.md` rejection log" in guide_text


def test_build_skills_detects_empty_dirs_quotes_yaml_rejects_dups_and_bad_flags(tmp_path):
    # YAML quoting for descriptions with colons/special characters
    quoted = build_skills._yaml_scalar("Diagrams: clean flows #fast")
    assert quoted.startswith('"') and quoted.endswith('"')
    assert json.loads(quoted) == "Diagrams: clean flows #fast"

    # Unknown CLI flags rejected with exit code 2
    assert build_skills.main(["--unknown-flag"]) == 2

    # Build minimal temp project tree to test empty dir detection and duplicate skill name guard
    (tmp_path / "VERSION").write_text("0.1.7\n", encoding="utf-8")
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "visualkan", "version": "0.1.6", "author": {"name": "Davi Muammar"}}),
        encoding="utf-8",
    )
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps(
            {
                "name": "visualkan",
                "owner": {"name": "Davi Muammar"},
                "plugins": [{"name": "visualkan", "source": "./"}],
            }
        ),
        encoding="utf-8",
    )
    src_shared = tmp_path / "src" / "shared"
    src_shared.mkdir(parents=True)
    for fname in (
        "models.json",
        "runtime.py",
        "post_edit_guide.md",
        "interview_flow.md",
        "analysis_and_prompt.md",
        "generation_and_models.md",
        "security_boundary.md",
    ):
        shutil.copy2(ROOT / "src" / "shared" / fname, src_shared / fname)

    style_a = tmp_path / "src" / "styles" / "alpha"
    style_a.mkdir(parents=True)
    shutil.copy2(ROOT / "src" / "styles" / "diagram" / "style.json", style_a / "style.json")
    shutil.copy2(ROOT / "src" / "styles" / "diagram" / "intro.md", style_a / "intro.md")
    shutil.copy2(ROOT / "src" / "styles" / "diagram" / "template.md", style_a / "template.md")

    build_skills.write_generated(tmp_path)
    assert build_skills.check_drift(tmp_path) == []

    # marketplace.json version synced
    synced_mp = json.loads((tmp_path / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert synced_mp["version"] == "0.1.7"

    # Empty stale directory under skills/ flagged as drift and pruned on rebuild
    stale_dir = tmp_path / "skills" / "stale-empty"
    stale_dir.mkdir()
    assert any("stale-empty" in d for d in build_skills.check_drift(tmp_path))
    build_skills.write_generated(tmp_path)
    assert not stale_dir.exists()

    # Duplicate skill name rejected
    style_b = tmp_path / "src" / "styles" / "beta"
    style_b.mkdir(parents=True)
    for fname in ("style.json", "intro.md", "template.md"):
        shutil.copy2(style_a / fname, style_b / fname)
    try:
        build_skills.expected_outputs(tmp_path)
    except ValueError as err:
        assert "Duplicate skill name" in str(err)
    else:
        raise AssertionError("Expected ValueError for duplicate skill name")


def test_release_notes_negative_cases_and_fenced_hash(tmp_path, monkeypatch):
    (tmp_path / "VERSION").write_text("0.1.7\n", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        "| Version | Date | Summary |\n|---|---|---|\n"
        "| 0.1.7 | 2026-12-19 | Release |\n\n"
        "### v0.1.7\n\nBody text.\n\n```bash\n# shell comment inside fence\necho ok\n```\n\nTrailing.\n",
        encoding="utf-8",
    )
    notes = release_notes.extract_changelog_section("0.1.7", tmp_path)
    assert "# shell comment inside fence" in notes
    assert "Trailing." in notes

    # Double-v prefix rejected in run_guard
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"version": "0.1.7"}), encoding="utf-8"
    )
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps({"version": "0.1.6", "plugins": [{}]}), encoding="utf-8"
    )
    monkeypatch.setattr(release_notes, "check_drift", lambda root: [])
    failures = release_notes.run_guard("vv0.1.7", tmp_path)
    joined = "\n".join(failures)
    assert "must match vX.Y.Z" in joined
    assert 'missing a non-empty "name"' in joined
    assert "marketplace.json version" in joined
    assert release_notes.main(["guard", "v0.1.7", "--bogus"]) == 2


def test_release_notes_detects_missing_summary_table_row(tmp_path, monkeypatch):
    (tmp_path / "VERSION").write_text("0.1.7\n", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n| Version | Date | Summary |\n|---|---|---|\n\n### v0.1.7\n\nNotes.\n",
        encoding="utf-8",
    )
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "visualkan", "version": "0.1.7"}), encoding="utf-8"
    )
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps({"name": "visualkan", "version": "0.1.7", "plugins": [{"name": "visualkan"}]}),
        encoding="utf-8",
    )
    monkeypatch.setattr(release_notes, "check_drift", lambda root: [])
    failures = release_notes.run_guard("v0.1.7", tmp_path)
    assert any("summary table is missing" in f for f in failures)


def test_generated_skills_omit_gif_output_options():
    for name in EXPECTED_SKILLS:
        skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "animated-gif" not in skill_md
        assert "status --mode <standard|vector>" in skill_md
        api_models = (ROOT / "skills" / name / "references" / "api-models.md").read_text(encoding="utf-8")
        assert "animated-gif" not in api_models
        assert "VISUALKAN_VECTOR_PROVIDER" in api_models


def test_live_smoke_dry_run_passes_six_checks():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "live_smoke.py"), "--dry-run"],
        cwd=str(ROOT),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    ok_lines = [line for line in result.stdout.splitlines() if line.startswith("[DRY-RUN OK]")]
    assert len(ok_lines) == 6
    assert "gif" not in result.stdout.lower()


def test_phase3_docs_parity_eval_runner_and_repo_metadata(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts"))
    import check_docs_parity  # noqa: E402
    import run_evals  # noqa: E402

    # pyproject.toml version synced with VERSION
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    pyproject_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{version}"' in pyproject_text
    assert (ROOT / "CONTRIBUTING.md").is_file()
    gitattrs = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "skills/** linguist-generated=true" in gitattrs

    # Strict docs parity on real repository (8 EN+ID pairs: 3 Tier 1 + 5 Tier 2)
    assert len(check_docs_parity.ALL_PAIRS) == 8
    for _, id_rel in check_docs_parity.ALL_PAIRS:
        assert (ROOT / id_rel).is_file(), f"Missing ID translation: {id_rel}"
    errors, warnings = check_docs_parity.check_parity(ROOT)
    assert errors == [], f"Docs parity errors: {errors}"
    assert warnings == [], f"Docs parity warnings: {warnings}"

    # Engineering docs reflect Stage 3.1 runtime_src and Stage 3.2 --anchor-first
    arch_text = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    assert "runtime_src" in arch_text and "--anchor-first" in arch_text
    contrib_text = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "mypy --explicit-package-bases src/shared/runtime_src" in contrib_text

    # Negative docs parity test on temp dir
    (tmp_path / "README.md").write_text("## A\n\n## B\n\n```bash\necho hi\n```\n", encoding="utf-8")
    (tmp_path / "README.id.md").write_text("## A\n\n[broken](missing.md)\n", encoding="utf-8")
    neg_errors, neg_warnings = check_docs_parity.check_parity(tmp_path)
    assert any("Broken link" in e for e in neg_errors)
    assert any("translated-from-commit" in w for w in neg_warnings)
    assert any("H2 heading count mismatch" in w for w in neg_warnings)
    assert any("Fenced code block mismatch" in w for w in neg_warnings)

    # Deterministic eval runner passes 31/31 and jev dry-run builds structured payloads
    cases = run_evals._load_eval_cases(ROOT / "evals" / "evals.json")
    assert len(cases) == 31
    det = run_evals.run_deterministic(cases, root=ROOT)
    assert all(r["status"] == "pass" for r in det), [r for r in det if r["status"] != "pass"]
    jev_dry = run_evals.run_jev_grader(cases[:2], dry_run=True)
    assert len(jev_dry) == 2 and all(r["status"] == "dry-run" for r in jev_dry)
    assert jev_dry[0]["grader"] == "jev-1.16.0"

    # Prompt & capability polish checks (v0.2.1)
    inf_tpl = (ROOT / "src" / "styles" / "infographic" / "template.md").read_text(encoding="utf-8")
    assert "visual_style` vs `draw_feel` precedence" in inf_tpl
    iv_md = (ROOT / "src" / "shared" / "interview_flow.md").read_text(encoding="utf-8")
    assert "blast radius" in iv_md and "4-lens" in iv_md and "So What?" in iv_md
    gm_md = (ROOT / "src" / "shared" / "generation_and_models.md").read_text(encoding="utf-8")
    for tool_name in ("GenerateImage", "experimental.image_generate", "image_generate"):
        assert tool_name in gm_md

    # Real temp git repo staleness check (synced commit OK, later EN edit warns)
    git_dir = tmp_path / "git-parity"
    git_dir.mkdir()
    def _git(*cmd: str) -> str:
        out = subprocess.check_output(
            ["git", "-C", str(git_dir), *cmd],
            stdin=subprocess.DEVNULL,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return out.strip()
    _git("init")
    _git("config", "user.email", "test@example.com")
    _git("config", "user.name", "Test User")
    (git_dir / "README.md").write_text("## A\n\nInitial EN.\n", encoding="utf-8")
    _git("add", "README.md")
    _git("commit", "-m", "init en")
    base_sha = _git("rev-parse", "--short", "HEAD")
    (git_dir / "README.id.md").write_text(
        f"<!-- translated-from-commit: {base_sha} -->\n## A\n\nInitial ID.\n",
        encoding="utf-8",
    )
    _git("add", "README.id.md")
    _git("commit", "-m", "add id")
    _, warn_clean = check_docs_parity.check_parity(git_dir)
    assert not any("Stale translation" in w for w in warn_clean)
    (git_dir / "README.md").write_text("## A\n\nUpdated EN.\n", encoding="utf-8")
    _git("add", "README.md")
    _git("commit", "-m", "update en only")
    _, warn_stale = check_docs_parity.check_parity(git_dir)
    assert any("Stale translation: README.md" in w for w in warn_stale)

    # v0.2.2 schema, catalog, prompt guards, and releasing doc checks
    pres_cfg = json.loads((ROOT / "src" / "styles" / "presentation" / "style.json").read_text(encoding="utf-8"))
    assert "COLORS" in pres_cfg["required_headers"]
    models_cfg = json.loads((ROOT / "src" / "shared" / "models.json").read_text(encoding="utf-8"))
    for mid, meta in models_cfg["catalog"].items():
        assert meta.get("billing_unit") in ("per_image", "per_token"), f"{mid} missing valid billing_unit"
    assert "2-round stop-loss" in (ROOT / "src" / "shared" / "post_edit_guide.md").read_text(encoding="utf-8")
    gm_v022 = (ROOT / "src" / "shared" / "generation_and_models.md").read_text(encoding="utf-8")
    for status_word in ("COMPLETE", "PARTIAL", "BLOCKED"):
        assert status_word in gm_v022
    assert "Language Lock" in (ROOT / "src" / "shared" / "analysis_and_prompt.md").read_text(encoding="utf-8")
    releasing_text = (ROOT / "docs" / "releasing.md").read_text(encoding="utf-8")
    assert "v0.2.0" not in releasing_text
    assert "## Rollback and hotfix" in releasing_text
    assert "## Pre-release assets and examples checklist" in releasing_text
    assert "mypy --explicit-package-bases src/shared/runtime_src" in releasing_text


def test_runtime_src_modules_are_stdlib_only_importable_and_match_assembled_runtime():
    import ast
    import importlib

    src_dir = ROOT / "src" / "shared" / "runtime_src"
    assert src_dir.is_dir()
    actual_modules = sorted(p.name for p in src_dir.glob("*.py") if p.name != "__init__.py")
    assert actual_modules == sorted(build_skills.RUNTIME_MODULE_ORDER)

    assembled = build_skills.assemble_runtime_template(src_dir)
    runtime_py = (ROOT / "src" / "shared" / "runtime.py").read_text(encoding="utf-8")
    assert assembled == runtime_py

    stdlib_names = set(sys.stdlib_module_names)
    shared_path = str(ROOT / "src" / "shared")
    added = False
    if shared_path not in sys.path:
        sys.path.insert(0, shared_path)
        added = True
    try:
        for mod_file in build_skills.RUNTIME_MODULE_ORDER:
            mod_stem = mod_file[:-3]
            mod_path = src_dir / mod_file
            tree = ast.parse(mod_path.read_text(encoding="utf-8"), filename=mod_file)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".", 1)[0]
                        assert top in stdlib_names, f"Non-stdlib import {top} in {mod_file}"
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    top = node.module.split(".", 1)[0]
                    assert top in stdlib_names, f"Non-stdlib import {top} in {mod_file}"
            importlib.import_module(f"runtime_src.{mod_stem}")
    finally:
        if added:
            sys.path.remove(shared_path)

    # Stage 3.2: OpenAI /v1/images/edits disclosure and ref metadata on all 13 models
    for name in EXPECTED_SKILLS:
        skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "https://api.openai.com/v1/images/edits" in skill_md, f"{name} missing edits URL disclosure"
    models_cfg = json.loads((ROOT / "src" / "shared" / "models.json").read_text(encoding="utf-8"))
    assert models_cfg["providers"]["openai"]["edits_url_template"] == "https://api.openai.com/v1/images/edits"
    for mid, meta in models_cfg["catalog"].items():
        assert isinstance(meta.get("supports_ref"), bool), f"{mid} missing bool supports_ref"
        assert isinstance(meta.get("max_refs"), int) and meta["max_refs"] >= 0, f"{mid} invalid max_refs"


def test_fence_scanners_match_commonmark_length_and_tilde_rules(tmp_path):
    (tmp_path / "VERSION").write_text("0.1.7\n", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        "### v0.1.7\n\n"
        "````markdown\n"
        "```\n"
        "### v9.9.9\n"
        "```\n"
        "````\n\n"
        "Trailing line.\n",
        encoding="utf-8",
    )
    notes = release_notes.extract_changelog_section("0.1.7", tmp_path)
    assert "### v9.9.9" in notes
    assert "Trailing line." in notes

    import check_docs_parity

    sample = "Intro\n~~~~\n~~~\n## Hidden\n~~~~\n## Visible\n"
    cleaned, count = check_docs_parity._strip_fenced_blocks(sample)
    assert count == 1
    assert "## Hidden" not in cleaned
    assert "## Visible" in cleaned


def test_baked_style_config_includes_optional_template_headers():
    import importlib.util

    runtime_path = ROOT / "skills" / "visualkan-diagram" / "scripts" / "visualkan_runtime.py"
    spec = importlib.util.spec_from_file_location("baked_diagram_rt", str(runtime_path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    known = mod.STYLE_CONFIG["known_headers"]
    assert "CANVAS" in known
    assert "LEGEND/KEY" in known
    assert "ANNOTATIONS" in known
    assert "GROUPING" in known


def test_run_evals_transcript_mode_enforces_workflow_invariants(tmp_path, capsys):
    import run_evals

    passing = {
        "name": "happy-path",
        "skill": "visualkan-diagram",
        "plan_only": False,
        "turns": [
            {"role": "user", "text": "Draw auth flow"},
            {"role": "assistant", "step": "step4_confirm", "text": "Route: Auto Mode\nOutput dir: ./visualkan-output"},
            {"role": "user", "text": "Approved"},
            {"role": "assistant", "route": "auto", "tool_calls": [{"name": "generate_image"}]},
        ],
    }
    assert run_evals.validate_transcript(passing) == []

    bad_skip_gate = {
        "name": "skip-step4",
        "turns": [
            {"role": "user", "text": "Draw auth flow"},
            {"role": "assistant", "tool_calls": [{"name": "generate_image"}]},
        ],
    }
    assert any("Step 4" in e for e in run_evals.validate_transcript(bad_skip_gate))

    bad_plan_only = {
        "name": "plan-only-gen",
        "plan_only": True,
        "turns": [
            {"role": "assistant", "step": "step4_confirm", "text": "Route: Auto\nOutput dir: out"},
            {"role": "user", "text": "looks good"},
            {"role": "assistant", "tool_calls": [{"name": "bash", "command": "python visualkan_runtime.py generate --prompt-file -"}]},
        ],
    }
    assert any("plan_only" in e for e in run_evals.validate_transcript(bad_plan_only))

    bad_route_swap = {
        "name": "silent-fallback",
        "turns": [
            {"role": "assistant", "step": "step4_confirm", "text": "Route: API\nOutput dir: out"},
            {"role": "user", "text": "go"},
            {"role": "assistant", "route": "api", "route_blocked": True},
            {"role": "assistant", "route": "auto", "tool_calls": [{"name": "generate_image"}]},
        ],
    }
    swap_errors = run_evals.validate_transcript(bad_route_swap)
    assert any("route changed silently" in e for e in swap_errors)
    assert any("route_blocked" in e for e in swap_errors)

    bad_post_edit = {
        "name": "post-edit-loop",
        "turns": [
            {"role": "assistant", "step": "post_edit"},
            {"role": "assistant", "step": "post_edit"},
            {"role": "assistant", "step": "post_edit"},
        ],
    }
    assert any("2-round post_edit stop-loss" in e for e in run_evals.validate_transcript(bad_post_edit))

    transcript_file = tmp_path / "transcripts.json"
    transcript_file.write_text(json.dumps({"transcripts": [passing]}), encoding="utf-8")
    assert run_evals.main(["--mode", "transcript", "--transcript-file", str(transcript_file)]) == 0
    assert "[PASS] #1 happy-path" in capsys.readouterr().out

    bad_file = tmp_path / "bad.json"
    bad_file.write_text(json.dumps(bad_skip_gate), encoding="utf-8")
    assert run_evals.main(["--mode", "transcript", "--transcript-file", str(bad_file)]) == 1
    assert "[FAIL] #1 skip-step4" in capsys.readouterr().out
