#!/usr/bin/env python3
"""Check EN <-> Tier 1 and Tier 2 Bahasa Indonesia documentation parity, links, and README assets."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TIER1_PAIRS = [
    ("README.md", "README.id.md"),
    ("docs/quick-start.md", "docs/id/quick-start.md"),
    ("docs/installation.md", "docs/id/installation.md"),
]

TIER2_PAIRS = [
    ("docs/user-guide.md", "docs/id/user-guide.md"),
    ("docs/parameters.md", "docs/id/parameters.md"),
    ("docs/troubleshooting.md", "docs/id/troubleshooting.md"),
    ("docs/faq.md", "docs/id/faq.md"),
    ("examples/README.md", "examples/README.id.md"),
]

ALL_PAIRS = [*TIER1_PAIRS, *TIER2_PAIRS]

PUBLIC_EN_DOCS = [
    "README.md",
    "CONTRIBUTING.md",
    "examples/README.md",
    "docs/quick-start.md",
    "docs/installation.md",
    "docs/user-guide.md",
    "docs/parameters.md",
    "docs/architecture.md",
    "docs/releasing.md",
    "docs/security.md",
    "docs/troubleshooting.md",
    "docs/faq.md",
]

MARKER_RE = re.compile(r"<!--\s*translated-from-commit:\s*([0-9a-fA-F]{7,40})\s*-->")
LINK_RE = re.compile(r"\]\(([^)]+)\)")


def _strip_fenced_blocks(text: str) -> tuple[str, int]:
    """Return text without fenced code blocks and the count of fenced code blocks."""
    out_lines: list[str] = []
    in_fence = False
    fence_str = ""
    block_count = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not in_fence:
            match = re.match(r"^(`{3,}|~{3,})", stripped)
            if match:
                in_fence = True
                fence_str = match.group(1)
                block_count += 1
                continue
            out_lines.append(line)
        elif len(stripped) >= len(fence_str) and set(stripped) == {fence_str[0]}:
            in_fence = False
            fence_str = ""
    return "\n".join(out_lines), block_count


def _count_h2_headings(text_no_fences: str) -> int:
    return sum(1 for line in text_no_fences.splitlines() if line.startswith("## "))


def check_links(
    root: Path, rel_paths: list[str], doc_texts: dict[str, str] | None = None
) -> list[str]:
    errors: list[str] = []
    root_str = str(root.resolve())
    by_parent: dict[str, list[tuple[str, str, str]]] = {}
    for rel in rel_paths:
        if doc_texts is not None:
            text = doc_texts.get(rel)
            if text is None:
                continue
        else:
            doc_path = root / rel
            if not doc_path.is_file():
                continue
            text = doc_path.read_text(encoding="utf-8")
        doc_dir = os.path.dirname(os.path.join(root_str, rel))
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            clean = target.split("#", 1)[0].strip()
            if not clean:
                continue
            norm = os.path.normpath(os.path.join(doc_dir, clean))
            parent, name = os.path.split(norm)
            by_parent.setdefault(parent, []).append((rel, target, name))
    for parent, entries in by_parent.items():
        try:
            actual_names = set(os.listdir(parent))
        except OSError:
            for rel, target, _ in entries:
                errors.append(f"Broken link in {rel}: {target}")
            continue
        lower_names = {n.lower() for n in actual_names}
        for rel, target, name in entries:
            if not name or name in actual_names:
                continue
            if name.lower() in lower_names:
                errors.append(f"Case-mismatched link in {rel}: {target}")
            else:
                errors.append(f"Broken link in {rel}: {target}")
    return errors


def _git_output(root: Path, args: list[str]) -> str | None:
    """Run a read-only git command in root; return stripped stdout or None on failure."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def _check_translation_staleness(root: Path, en_rel: str, id_rel: str, marker_sha: str) -> str | None:
    """Warn if en_rel changed since marker_sha without a newer/same-commit update to id_rel."""
    if not (root / ".git").exists():
        return None
    if _git_output(root, ["cat-file", "-e", f"{marker_sha}^{{commit}}"]) is None:
        return None
    changed_en = _git_output(root, ["diff", "--name-only", f"{marker_sha}..HEAD", "--", en_rel])
    if not changed_en:
        return None
    en_sha = _git_output(root, ["log", "-1", "--format=%H", "--", en_rel])
    id_sha = _git_output(root, ["log", "-1", "--format=%H", "--", id_rel])
    if en_sha and id_sha:
        # Synchronized same-commit update or ID updated after EN
        anc = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", en_sha, id_sha],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
        )
        if anc.returncode == 0:
            return None
    return f"Stale translation: {en_rel} changed after {id_rel} (marker {marker_sha})"


def _check_all_translation_staleness(
    root: Path, marker_entries: list[tuple[str, str, str]]
) -> list[str]:
    """Batch-check translation staleness across all EN/ID pairs with minimal git spawns."""
    if not marker_entries or not (root / ".git").exists():
        return []

    unique_paths = list(dict.fromkeys(p for en_rel, id_rel, _ in marker_entries for p in (en_rel, id_rel)))
    try:
        log_proc = subprocess.run(
            ["git", "-C", str(root), "log", "--format=%x00%H", "--name-only", "--", *unique_paths],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return []
    if log_proc.returncode != 0:
        return []

    latest_sha: dict[str, str] = {}
    current_sha = ""
    for line in log_proc.stdout.splitlines():
        if line.startswith("\x00"):
            current_sha = line[1:].strip()
        elif line and current_sha and line not in latest_sha:
            latest_sha[line] = current_sha

    unique_markers = list(dict.fromkeys(sha for _, _, sha in marker_entries))
    try:
        cat_proc = subprocess.run(
            ["git", "-C", str(root), "cat-file", "--batch-check"],
            input="\n".join(f"{sha}^{{commit}}" for sha in unique_markers) + "\n",
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return []
    valid_markers: set[str] = set()
    if cat_proc.returncode == 0:
        for sha, out_line in zip(unique_markers, cat_proc.stdout.splitlines(), strict=False):
            if " missing" not in out_line and " commit " in out_line:
                valid_markers.add(sha)

    by_marker: dict[str, list[tuple[str, str, str]]] = {}
    for en_rel, id_rel, marker_sha in marker_entries:
        if marker_sha in valid_markers:
            by_marker.setdefault(marker_sha, []).append((en_rel, id_rel, marker_sha))

    warnings: list[str] = []
    for marker_sha, entries in by_marker.items():
        en_paths = list(dict.fromkeys(en_rel for en_rel, _, _ in entries))
        changed_out = _git_output(root, ["diff", "--name-only", f"{marker_sha}..HEAD", "--", *en_paths])
        if not changed_out:
            continue
        changed_set = set(changed_out.splitlines())
        for en_rel, id_rel, _ in entries:
            if en_rel not in changed_set:
                continue
            en_sha = latest_sha.get(en_rel)
            id_sha = latest_sha.get(id_rel)
            if en_sha and id_sha:
                if en_sha == id_sha:
                    continue
                anc = subprocess.run(
                    ["git", "-C", str(root), "merge-base", "--is-ancestor", en_sha, id_sha],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    check=False,
                )
                if anc.returncode == 0:
                    continue
            warnings.append(f"Stale translation: {en_rel} changed after {id_rel} (marker {marker_sha})")
    return warnings


def check_parity(root: Path = ROOT) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) across Tier 1 and Tier 2 EN+ID docs, links, and assets/readme/."""
    errors: list[str] = []
    warnings: list[str] = []
    all_doc_rels = list(dict.fromkeys([*PUBLIC_EN_DOCS, *(id_rel for _, id_rel in ALL_PAIRS)]))
    doc_texts: dict[str, str] = {}
    for rel in all_doc_rels:
        doc_path = root / rel
        if doc_path.is_file():
            doc_texts[rel] = doc_path.read_text(encoding="utf-8")

    marker_entries: list[tuple[str, str, str]] = []
    for en_rel, id_rel in ALL_PAIRS:
        if en_rel not in doc_texts:
            errors.append(f"Missing EN doc: {en_rel}")
            continue
        if id_rel not in doc_texts:
            errors.append(f"Missing ID doc: {id_rel}")
            continue

        en_text = doc_texts[en_rel]
        id_text = doc_texts[id_rel]

        marker_match = MARKER_RE.search(id_text)
        if not marker_match:
            warnings.append(f"Missing translated-from-commit marker in {id_rel}")
        else:
            marker_entries.append((en_rel, id_rel, marker_match.group(1)))

        en_clean, en_blocks = _strip_fenced_blocks(en_text)
        id_clean, id_blocks = _strip_fenced_blocks(id_text)
        en_h2 = _count_h2_headings(en_clean)
        id_h2 = _count_h2_headings(id_clean)

        if en_h2 != id_h2:
            warnings.append(
                f"H2 heading count mismatch: {en_rel} ({en_h2}) vs {id_rel} ({id_h2})"
            )
        if en_blocks != id_blocks:
            warnings.append(
                f"Fenced code block mismatch: {en_rel} ({en_blocks}) vs {id_rel} ({id_blocks})"
            )

    warnings.extend(_check_all_translation_staleness(root, marker_entries))
    errors.extend(check_links(root, all_doc_rels, doc_texts=doc_texts))

    assets_dir = root / "assets" / "readme"
    if assets_dir.is_dir():
        corpus = "\n".join(doc_texts.values())
        for asset in sorted(assets_dir.iterdir()):
            if asset.is_file() and asset.name not in corpus:
                warnings.append(f"Unreferenced README asset: assets/readme/{asset.name}")

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check EN <-> ID docs parity and links.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat parity and asset warnings as errors (exit non-zero).",
    )
    parser.add_argument(
        "--root",
        default=str(ROOT),
        help="Repository root directory to check.",
    )
    args = parser.parse_args(argv)
    errors, warnings = check_parity(Path(args.root))

    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)
    for warn in warnings:
        level = "ERROR" if args.strict else "WARN"
        stream = sys.stderr if args.strict else sys.stdout
        print(f"{level}: {warn}", file=stream)

    if errors or (args.strict and warnings):
        return 1
    print(
        f"Docs parity check passed ({len(ALL_PAIRS)} EN+ID pairs "
        f"({len(TIER1_PAIRS)} Tier 1 + {len(TIER2_PAIRS)} Tier 2), {len(warnings)} warning(s))."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
