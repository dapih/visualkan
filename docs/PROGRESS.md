# Rebuild progress tracker

Target repository: `https://github.com/dapih/visualkan.git`
Reference repository (`current-repo/`): strictly read-only.

## Phases

- [x] **P1: Repository foundation and operational artifacts**
  - Initialized `visualkan/` git repository with `main` branch and `origin` remote (`https://github.com/dapih/visualkan.git`).
  - Added `.gitattributes`, `.gitignore`, `VERSION` (`0.1.0`), `pyproject.toml`, `LICENSE`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, `docs/PROGRESS.md`, and `docs/LESSONS.md`.
- [x] **P2: Shared model registry, stdlib-only Python runtime, and runtime tests**
  - `src/shared/models.json` (5A Standard and 5B Vector/GIF registries)
  - `src/shared/runtime.py` (stdlib-only, header-only Gemini auth, HTTPS-only URLs, timeouts, prefix sanitization, SVG/GIF format guard, OpenRouter discovery, `~/.visualkan/config.json`)
  - `tests/test_runtime.py` (11 behavioral and security boundary tests)
- [x] **P3: Shared skill partials, 6 style specs, generator script, and integrity tests**
  - `src/shared/{interview_flow,analysis_and_prompt,generation_and_models,security_boundary}.md`
  - `src/styles/{whiteboard,infographic,presentation,diagram,mindmap,mockup}/{style.json,intro.md,template.md}`
  - `scripts/build_skills.py` (`--check` drift verification)
  - Generated `skills/visualkan-*/` and `.claude-plugin/{plugin,marketplace}.json`
  - `tests/test_build_integrity.py` (6 structural and standalone isolation tests)
- [x] **P4: Public documentation, Python release script, and CI workflows**
  - `scripts/release_notes.py`
  - `README.md`, `docs/ARCHITECTURE.md`, `docs/SECURITY.md`, `docs/RELEASING.md`
  - `.github/workflows/{verify,ci,release}.yml`
- [x] **P5: Full verification and local commits**
  - `scripts/build_skills.py --check` passed (zero drift)
  - `pytest -v` passed (17 passed)
  - `npx skills add` `--list` discovered all 6 standalone skills; single-skill install (`visualkan-whiteboard`) ran `visualkan_runtime.py status` standalone
  - `current-repo/` confirmed unmodified
  - Clean local commits landed on `main` (remote archive/push awaiting operator confirmation)

## Skill build status

| Skill | Source (`src/styles/`) | Generated (`skills/`) | Standalone test |
|---|---|---|---|
| `visualkan-whiteboard` | Done | Done | Passed (`pytest` + `npx skills add`) |
| `visualkan-infographic` | Done | Done | Passed (`pytest`) |
| `visualkan-presentation` | Done | Done | Passed (`pytest`) |
| `visualkan-diagram` | Done | Done | Passed (`pytest`) |
| `visualkan-mindmap` | Done | Done | Passed (`pytest`) |
| `visualkan-mockup` | Done | Done | Passed (`pytest`) |
