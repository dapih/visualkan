[Home](../README.md) · [Quick Start](quick-start.md) · [Installation](installation.md) · [Examples](../examples/README.md) · [User Guide](user-guide.md) · [Parameters](parameters.md) · [Troubleshooting](troubleshooting.md) · [FAQ](faq.md)

# Releasing

Follow these steps to version, verify, and publish releases to `https://github.com/dapih/visualkan`.

## Versioning

`VERSION` holds the single bare semver value (for example `<version>`). Every release updates:

1. `CHANGELOG.md` (summary table row plus `### v<version>` section).
2. `VERSION` and `pyproject.toml` (`[project].version`).
3. Pinned tag examples in `docs/installation.md` and `docs/id/installation.md` (`#v<version>`).
4. Generated skill directories and `.claude-plugin/{plugin,marketplace}.json` via `python scripts/build_skills.py`.

## Pre-release assets and examples checklist

Before tagging a release:

1. Confirm every gallery walkthrough in `examples/*/*/README.md` passes `validate-prompt` and matches the current Step 4 Confirmation Gate fields (`Options:`, `Language:`, `Quality:`, `Output:`, `API calls:`).
2. Confirm every file under `assets/readme/` is referenced by at least one public doc (`scripts/check_docs_parity.py --strict` enforces this).
3. Confirm `examples/` provenance tables match the release version when walkthroughs or images are regenerated.

## Release steps

1. Run `python scripts/build_skills.py` and `python scripts/build_skills.py --check`.
2. Run `python scripts/check_docs_parity.py --strict`.
3. Run `python scripts/run_evals.py --mode deterministic`.
4. Run `python scripts/live_smoke.py --dry-run`.
5. Run `ruff check src scripts tests` and `mypy --explicit-package-bases src/shared/runtime_src src/shared/runtime.py scripts/build_skills.py scripts/release_notes.py scripts/live_smoke.py scripts/check_docs_parity.py scripts/run_evals.py`.
6. Run `python -m pytest -v`.
7. Validate tag and changelog readiness:
   ```bash
   python scripts/release_notes.py guard v<version> --check-main
   ```
8. Commit and push `main` first, verify GitHub Actions `ci` passes on `main`, and only then tag and push:
   ```bash
   git add -A
   git commit -m "chore: release v<version>"
   git push origin main
   # Wait for GitHub Actions `ci` on `main` (ruff, mypy, Python 3.10-3.14 matrix) to pass.
   git tag -a v<version> -m "Release v<version>"
   git push origin refs/tags/v<version>
   ```

Pushing `v<version>` triggers `.github/workflows/release.yml`, which runs the cross-OS verification matrix, static checks (`ruff`, `mypy`), `check_docs_parity.py --strict`, `release_notes.py guard --check-main`, Ubuntu + Windows `npx skills add` channel smoke tests, and GitHub Release publication.

## Rollback and hotfix

- Never force-push `main` or rewrite published release tags.
- If a shipped release has a regression, revert or fix the defect on a new branch off `main`, merge cleanly after CI passes, and tag the next patch version (`vX.Y.(Z+1)`).
- Mark the affected GitHub Release with a brief warning note pointing users to the fixed tag (or mark it as a pre-release while the hotfix ships).
