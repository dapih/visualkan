[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# Releasing

Follow these steps to version, verify, and publish releases to `https://github.com/dapih/visualkan`.

## Versioning

`VERSION` holds the single bare semver value (for example `0.2.0`). Every release updates:

1. `CHANGELOG.md` (summary table row plus `### v<version>` section).
2. `VERSION` and `pyproject.toml` (`[project].version`).
3. Pinned tag examples in `docs/installation.md` and `docs/id/installation.md` (`#v<version>`).
4. Generated skill directories and `.claude-plugin/{plugin,marketplace}.json` via `python scripts/build_skills.py`.

## Release steps

1. Run `python scripts/build_skills.py` and `python scripts/build_skills.py --check`.
2. Run `python scripts/check_docs_parity.py --strict`.
3. Run `python scripts/run_evals.py --mode deterministic`.
4. Run `python scripts/live_smoke.py --dry-run`.
5. Run `ruff check src scripts tests` and `mypy --explicit-package-bases src/shared/runtime.py scripts/build_skills.py scripts/release_notes.py scripts/live_smoke.py scripts/check_docs_parity.py scripts/run_evals.py`.
6. Run `python -m pytest -v`.
7. Validate tag and changelog readiness:
   ```bash
   python scripts/release_notes.py guard v0.2.0 --check-main
   ```
8. Commit, tag, and push:
   ```bash
   git add -A
   git commit -m "chore: release v0.2.0"
   git tag -a v0.2.0 -m "Release v0.2.0"
   git push origin main
   git push origin refs/tags/v0.2.0
   ```

Pushing `v<version>` triggers `.github/workflows/release.yml`, which runs the cross-OS verification matrix, static checks (`ruff`, `mypy`), `check_docs_parity.py --strict`, `release_notes.py guard --check-main`, Ubuntu + Windows `npx skills add` channel smoke tests, and GitHub Release publication.
