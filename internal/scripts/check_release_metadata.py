#!/usr/bin/env python3
"""Check that a release tag agrees with the citation metadata Zenodo reads.

Zenodo's GitHub integration takes a record's version from `.zenodo.json`.
Between v1.4.51 and v1.4.68 that file (and CITATION.cff) still said 1.4.50,
so eighteen Zenodo records were archived under the wrong version
(found in Mira's 30 Nov 2026 review). Run this before creating a release:

    python3 internal/scripts/check_release_metadata.py v1.4.69

With no argument it uses the tag on HEAD (as in CI on a tag push).
Exits non-zero if CITATION.cff or .zenodo.json disagree with the tag.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def head_tag() -> str:
    out = subprocess.run(
        ["git", "describe", "--tags", "--exact-match", "HEAD"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if out.returncode != 0:
        sys.exit("no tag on HEAD; pass the tag you are about to create, e.g. v1.4.69")
    return out.stdout.strip()


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else head_tag()
    want = tag[1:] if tag.startswith("v") else tag
    problems = []

    cff = (ROOT / "CITATION.cff").read_text()
    m = re.search(r'^version:\s*"?([^"\n]+)"?\s*$', cff, re.M)
    cff_version = m.group(1) if m else None
    if cff_version != want:
        problems.append(f"CITATION.cff version is {cff_version!r}, tag wants {want!r}")
    if not re.search(r"^date-released:\s*\d{4}-\d{2}-\d{2}\s*$", cff, re.M):
        problems.append("CITATION.cff has no date-released line")

    zen = json.loads((ROOT / ".zenodo.json").read_text())
    if zen.get("version") != want:
        problems.append(f".zenodo.json version is {zen.get('version')!r}, tag wants {want!r}")

    if problems:
        print(f"release metadata does not match {tag}:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"release metadata matches {tag} (CITATION.cff and .zenodo.json say {want})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
