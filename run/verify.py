"""
Verify that the committed artifacts match the hashes in run_manifest.md.

Usage:
    python run/verify.py           # verify every row
    python run/verify.py --list    # print the manifest, don't verify

Exit 0 if all match; exit 1 on any missing or mismatched artifact.
"""
import argparse
import hashlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "run_manifest.md"


def hash16(path: Path) -> str:
    """SHA-256, first 16 hex chars — the project's canonical hash form."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha.update(chunk)
    return sha.hexdigest()[:16]


def parse_manifest(path: Path) -> list[tuple[str, str]]:
    """Return [(artifact_path, expected_hash)] from a markdown table.

    Parses rows that start with a backtick-wrapped artifact path and end with
    a backtick-wrapped hash. Ignores the header and separator. Stops at the
    first non-table line after the table has started.
    """
    rows: list[tuple[str, str]] = []
    in_table = False
    for line in path.read_text().splitlines():
        if line.strip().startswith("| Artifact"):
            in_table = True
            continue
        if not in_table:
            continue
        if line.strip().startswith("|---"):
            continue
        if line.strip().startswith("| `"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            artifact = cells[0].strip("`")
            expected = cells[-1].strip("`")
            rows.append((artifact, expected))
        elif not line.strip().startswith("|"):
            break
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list", action="store_true", help="print manifest rows and exit")
    args = ap.parse_args()

    if not MANIFEST.exists():
        print(f"missing manifest: {MANIFEST}")
        return 1

    rows = parse_manifest(MANIFEST)
    if not rows:
        print("manifest is empty or unparseable")
        return 1

    if args.list:
        for artifact, expected in rows:
            print(f"{artifact}\t{expected}")
        return 0

    failures = 0
    for artifact, expected in rows:
        p = REPO / artifact
        if not p.exists():
            print(f"MISSING  {artifact}")
            failures += 1
            continue
        actual = hash16(p)
        if actual == expected:
            print(f"OK       {artifact}  {actual}")
        else:
            print(f"MISMATCH {artifact}  expected={expected}  actual={actual}")
            failures += 1

    total = len(rows)
    matched = total - failures
    print()
    print(f"{matched}/{total} artifacts match.")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
