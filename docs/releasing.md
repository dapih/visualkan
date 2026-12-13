# Releasing

Follow these steps to version, verify, and publish releases to `https://github.com/dapih/visualkan`.

## Versioning

`VERSION` holds the single bare semver value, such as `0.1.0`. Every release updates:

1. `CHANGELOG.md` (summary table row plus `### v<version>` section).
2. `VERSION`.
3. Pinned tag examples in `docs/installation.md` (`#v<version>`).
4. Generated skill directories and `.claude-plugin/plugin.json` with `python scripts/build_skills.py`.

## Release steps

1. Run `python scripts/build_skills.py`.
2. Run `python scripts/build_skills.py --check`.
3. Run `python -m pytest -v`.
4. Validate release readiness and dry-run API contracts locally:
   ```bash
   python scripts/release_notes.py guard v0.1.0
   python scripts/live_smoke.py --dry-run
   ```
5. Commit, tag, and push:
   ```bash
   git add -A
   git commit -m "chore: release v0.1.0"
   git tag -a v0.1.0 -m "visualkan 0.1.0"
   git push origin main
   git push origin refs/tags/v0.1.0
   ```

Pushing `v<version>` triggers `.github/workflows/release.yml`. That workflow runs the cross-OS verification matrix, validates the tag and changelog, smoke-tests `npx skills add` for one skill and all six skills, and publishes the GitHub Release.

## Initial migration of `dapih/visualkan`

Before pushing the rebuilt `main` to `https://github.com/dapih/visualkan`, preserve the prior `v0.0.3` state with an archive tag:

```bash
git fetch origin main:refs/remotes/origin/old-main
git tag archive/v0.0.3 refs/remotes/origin/old-main
git push origin refs/tags/archive/v0.0.3
```

Push the rebuilt `main` after operator review.
