#!/usr/bin/env python3
"""Release guard and changelog extractor for Visualkan."""

import json
import re
import subprocess
import sys
from pathlib import Path

try:
    from scripts.build_skills import check_drift
except ImportError:
    from build_skills import check_drift  # type: ignore[import-not-found,no-redef]

ROOT = Path(__file__).resolve().parent.parent


def read_version(root=ROOT):
    return (root / "VERSION").read_text(encoding="utf-8").strip()


def extract_changelog_section(version, root=ROOT):
    """Return the body under ### v<version> in CHANGELOG.md, ignoring # inside code fences."""
    clean_version = version.removeprefix("v")
    lines = (root / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
    pattern = re.compile(rf"^### v{re.escape(clean_version)}(\s|$)")
    start = next((idx for idx, line in enumerate(lines) if pattern.match(line)), -1)
    if start == -1:
        raise ValueError(f'CHANGELOG.md has no "### v{clean_version}" heading.')

    end = len(lines)
    in_fence = False
    fence_char = ""
    for idx in range(start + 1, len(lines)):
        stripped = lines[idx].lstrip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            token = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = token[0]
            elif token[0] == fence_char:
                in_fence = False
                fence_char = ""
            continue
        if not in_fence and re.match(r"^#{1,3} ", lines[idx]):
            end = idx
            break

    body = "\n".join(lines[start + 1 : end]).strip()
    if not body:
        raise ValueError(f'The "### v{clean_version}" section in CHANGELOG.md is empty.')
    return body


def _is_tag_ancestor_of_main(tag, root=ROOT):
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", tag, "origin/main"],
        cwd=str(root),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def run_guard(tag, root=ROOT, check_main=False):
    """Verify release tag, VERSION, CHANGELOG.md, plugin manifests, and generated skills."""
    failures = []
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        failures.append(f'Tag "{tag}" must match vX.Y.Z with no prerelease suffix.')

    version = read_version(root)
    tag_version = tag.removeprefix("v")
    if tag_version != version:
        failures.append(f"Tag version {tag_version} does not match VERSION {version}.")

    try:
        extract_changelog_section(version, root)
    except ValueError as err:
        failures.append(str(err))

    changelog_text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    if not re.search(rf"(?m)^\|\s*{re.escape(version)}\s*\|", changelog_text):
        failures.append(f'CHANGELOG.md summary table is missing a row for "{version}".')

    plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    marketplace = json.loads(
        (root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    plugin_name = plugin.get("name")
    if not isinstance(plugin_name, str) or not plugin_name.strip():
        failures.append("plugin.json is missing a non-empty \"name\" field.")
    if plugin.get("version") != version:
        failures.append(
            f"plugin.json version {plugin.get('version')} does not match VERSION {version}."
        )
    if marketplace.get("version") != version:
        failures.append(
            f"marketplace.json version {marketplace.get('version')} does not match VERSION {version}."
        )
    if plugin_name and not any(
        isinstance(p, dict) and p.get("name") == plugin_name
        for p in marketplace.get("plugins", [])
    ):
        failures.append(
            f'marketplace.json has no plugin entry matching "{plugin_name}".'
        )

    if check_main and re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        if not _is_tag_ancestor_of_main(tag, root=root):
            failures.append(f'Tag "{tag}" is not reachable from origin/main.')

    drifts = check_drift(root)
    failures.extend(drifts)
    return failures


def main(argv):
    if len(argv) < 2:
        print(
            "Usage: release_notes.py <guard vX.Y.Z [--check-main] | notes X.Y.Z>",
            file=sys.stderr,
        )
        return 2

    cmd, arg = argv[0], argv[1]
    extra = argv[2:]
    if cmd == "guard":
        if extra and extra != ["--check-main"]:
            print(f"Unknown guard flags: {' '.join(extra)}", file=sys.stderr)
            return 2
        failures = run_guard(arg, check_main=("--check-main" in extra))
        if failures:
            for item in failures:
                print(f"FAIL: {item}", file=sys.stderr)
            return 1
        print(f"Release guard passed for {arg}.")
        return 0

    if cmd == "notes":
        if extra:
            print(f"Unexpected arguments: {' '.join(extra)}", file=sys.stderr)
            return 2
        try:
            print(extract_changelog_section(arg))
            return 0
        except ValueError as err:
            print(err, file=sys.stderr)
            return 1

    print(f'Unknown command "{cmd}".', file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
