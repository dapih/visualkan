#!/usr/bin/env python3
"""Release guard and changelog extractor for Visualkan."""

import json
import re
import sys
from pathlib import Path

from build_skills import check_drift

ROOT = Path(__file__).resolve().parent.parent


def read_version(root=ROOT):
    return (root / "VERSION").read_text(encoding="utf-8").strip()


def extract_changelog_section(version, root=ROOT):
    """Return the body under ### v<version> in CHANGELOG.md."""
    clean_version = version.lstrip("v")
    lines = (root / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
    pattern = re.compile(rf"^### v{re.escape(clean_version)}(\s|$)")
    start = next((idx for idx, line in enumerate(lines) if pattern.match(line)), -1)
    if start == -1:
        raise ValueError(f'CHANGELOG.md has no "### v{clean_version}" heading.')

    end = len(lines)
    for idx in range(start + 1, len(lines)):
        if re.match(r"^#{1,3} ", lines[idx]):
            end = idx
            break

    body = "\n".join(lines[start + 1 : end]).strip()
    if not body:
        raise ValueError(f'The "### v{clean_version}" section in CHANGELOG.md is empty.')
    return body


def run_guard(tag, root=ROOT):
    """Verify release tag, VERSION, CHANGELOG.md, plugin manifests, and generated skills."""
    failures = []
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        failures.append(f'Tag "{tag}" must match vX.Y.Z with no prerelease suffix.')

    version = read_version(root)
    tag_version = tag.lstrip("v")
    if tag_version != version:
        failures.append(f"Tag version {tag_version} does not match VERSION {version}.")

    try:
        extract_changelog_section(version, root)
    except ValueError as err:
        failures.append(str(err))

    plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    marketplace = json.loads(
        (root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    if plugin.get("version") != version:
        failures.append(
            f"plugin.json version {plugin.get('version')} does not match VERSION {version}."
        )
    if not any(p.get("name") == plugin.get("name") for p in marketplace.get("plugins", [])):
        failures.append(
            f'marketplace.json has no plugin entry matching "{plugin.get("name")}".'
        )

    drifts = check_drift(root)
    failures.extend(drifts)
    return failures


def main(argv):
    if len(argv) < 2:
        print("Usage: release_notes.py <guard vX.Y.Z | notes X.Y.Z>", file=sys.stderr)
        return 2

    cmd, arg = argv[0], argv[1]
    if cmd == "guard":
        failures = run_guard(arg)
        if failures:
            for item in failures:
                print(f"FAIL: {item}", file=sys.stderr)
            return 1
        print(f"Release guard passed for {arg}.")
        return 0

    if cmd == "notes":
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
