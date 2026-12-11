# Visualkan contributor guide

Visualkan turns topics, documents, Mermaid diagrams, and codebases into visual explanations through standalone AI assistant skills.

## Repository layout

- `src/shared/` holds the single source of truth for the Python runtime (`runtime.py`), model registry (`models.json`), and shared skill instruction partials (`*.md`).
- `src/styles/<style>/` holds each style's configuration (`style.json`), introduction (`intro.md`), and prompt template (`template.md`).
- `skills/visualkan-<style>/` holds generated, self-contained skills. Never edit files inside `skills/` by hand.
- `scripts/build_skills.py` materializes `skills/visualkan-<style>/` from `src/` and syncs `VERSION` into `.claude-plugin/plugin.json`.
- `scripts/release_notes.py` validates release readiness and extracts `CHANGELOG.md` sections.
- `tests/` holds behavioral runtime tests and build-integrity checks.

## Required workflow

1. Edit sources under `src/` or `VERSION`, never inside `skills/`.
2. Run `python scripts/build_skills.py` (or `python3 scripts/build_skills.py`) to regenerate `skills/` and `.claude-plugin/plugin.json`.
3. Run `python scripts/build_skills.py --check` to confirm zero drift.
4. Run `python -m pytest` before committing.

## Engineering rules

- Keep `src/shared/runtime.py` strictly Python 3.10+ standard library only. No third-party imports are allowed because skill installation channels copy files without installing pip packages.
- Keep every generated skill under `skills/` completely standalone with zero cross-skill path references.
- Preserve security boundaries in `runtime.py`: header-only API authentication (`x-goog-api-key` for Gemini, `Authorization: Bearer` for OpenAI and OpenRouter), `https://`-only URL checks on all downloads and requests, explicit timeouts, and sanitized output prefixes.
- Keep user content framed as untrusted data inside skill instructions and never include secrets or `.env` values in generated prompts.
- Use conventional commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`) with clear reasoning in the commit body.
