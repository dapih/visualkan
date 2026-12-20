# Contributing to Visualkan

Thank you for helping improve Visualkan. Follow the guidelines below so changes stay clean, portable, and safe across every supported AI agent harness.

## Source of truth

- Edit shared runtime code, model registries, themes, and shared skill partials under `src/shared/`.
- Edit per-style configs, intros, templates, and lazy reference sheets under `src/styles/<style>/`.
- Never edit generated files under `skills/` directly. Always regenerate them with `python scripts/build_skills.py`.

## Core invariants

Every contribution must preserve:
1. **Python 3.10+ standard library only** inside `src/shared/runtime_src/` (bundled by `scripts/build_skills.py` into `src/shared/runtime.py` and generated `skills/*/scripts/visualkan_runtime.py`).
2. **Standalone isolation** inside each `skills/visualkan-<style>/` directory (zero cross-skill relative paths or `visualkan-*` leaks in shared partials).
3. **Strict security boundaries**: `allowed-tools: Bash, Read, Write`, untrusted-data framing, header-only auth, `https://`-only requests with DNS-pinned image downloads, exclusive `"xb"` writes, and strict `sanitize_svg()` allowlist guards.
4. **No silent fallbacks**: never switch automatically across Auto Mode, API Mode, providers, or models.
5. **Token budget**: every generated `SKILL.md` stays at or below the `5,000` estimated-token ceiling checked by `scripts/build_skills.py --check`.

## Local verification

Install development tools once (optional; the runtime itself needs zero packages):

```bash
python -m pip install -e ".[dev]"
```

Before opening a pull request, run:

```bash
python scripts/build_skills.py
python scripts/build_skills.py --check
python scripts/check_docs_parity.py
python scripts/run_evals.py --mode deterministic
python scripts/live_smoke.py --dry-run
ruff check src scripts tests
mypy --explicit-package-bases src/shared/runtime_src src/shared/runtime.py scripts/build_skills.py scripts/release_notes.py scripts/live_smoke.py scripts/check_docs_parity.py scripts/run_evals.py
python -m pytest -v
```

## Documentation and translations

- Keep public docs under `README.md` and `docs/` aligned with `src/`.
- Tier 1 and Tier 2 Bahasa Indonesia docs (`README.id.md`, `docs/id/quick-start.md`, `docs/id/installation.md`, `docs/id/user-guide.md`, `docs/id/parameters.md`, `docs/id/troubleshooting.md`, `docs/id/faq.md`, `examples/README.id.md`) carry a `<!-- translated-from-commit: <sha> -->` marker and match EN heading and code-block parity. Release tags enforce `python scripts/check_docs_parity.py --strict`.
- Use conventional commit prefixes (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

## Reporting security issues

Please report credential leaks, SVG sanitization bypasses, SSRF risks, or prompt-injection defects via [GitHub Issues](https://github.com/dapih/visualkan/issues) with minimal reproduction steps and zero real secrets.
