#!/usr/bin/env python3
"""Check EN <-> Tier 1 and Tier 2 Bahasa Indonesia documentation parity, links, and README assets."""

import argparse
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
            match = re.match(r"^(`{3,})", stripped)
            if match:
                in_fence = True
                fence_str = match.group(1)
                block_count += 1
                continue
            out_lines.append(line)
        elif stripped == fence_str:
            in_fence = False
            fence_str = ""
    return "\n".join(out_lines), block_count


def _count_h2_headings(text_no_fences: str) -> int:
    return sum(1 for line in text_no_fences.splitlines() if line.startswith("## "))


def check_links(root: Path, rel_paths: list[str]) -> list[str]:
    errors: list[str] = []
    for rel in rel_paths:
        doc_path = root / rel
        if not doc_path.is_file():
            continue
        text = doc_path.read_text(encoding="utf-8")
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            clean = target.split("#", 1)[0].strip()
            if not clean:
                continue
            resolved = (doc_path.parent / clean).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {rel}: {target}")
            elif resolved.name not in {p.name for p in resolved.parent.iterdir()}:
                errors.append(f"Case-mismatched link in {rel}: {target}")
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


def check_parity(root: Path = ROOT) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) across Tier 1 and Tier 2 EN+ID docs, links, and assets/readme/."""
    errors: list[str] = []
    warnings: list[str] = []

    for en_rel, id_rel in ALL_PAIRS:
        en_path = root / en_rel
        id_path = root / id_rel
        if not en_path.is_file():
            errors.append(f"Missing EN doc: {en_rel}")
            continue
        if not id_path.is_file():
            errors.append(f"Missing ID doc: {id_rel}")
            continue

        en_text = en_path.read_text(encoding="utf-8")
        id_text = id_path.read_text(encoding="utf-8")

        marker_match = MARKER_RE.search(id_text)
        if not marker_match:
            warnings.append(f"Missing translated-from-commit marker in {id_rel}")
        else:
            stale_msg = _check_translation_staleness(root, en_rel, id_rel, marker_match.group(1))
            if stale_msg:
                warnings.append(stale_msg)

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

    all_doc_rels = list(dict.fromkeys([*PUBLIC_EN_DOCS, *(id_rel for _, id_rel in ALL_PAIRS)]))
    errors.extend(check_links(root, all_doc_rels))

    assets_dir = root / "assets" / "readme"
    if assets_dir.is_dir():
        corpus_parts: list[str] = []
        for rel in all_doc_rels:
            doc_path = root / rel
            if doc_path.is_file():
                corpus_parts.append(doc_path.read_text(encoding="utf-8"))
        corpus = "\n".join(corpus_parts)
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
