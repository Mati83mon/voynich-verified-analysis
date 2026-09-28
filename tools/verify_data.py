"""Verify SHA-256 of every input file (data/SHA256SUMS) and of the generated controls
(data/controls/CONTROLS_SHA256SUMS). Exit code 1 on any mismatch.

Run:  python -m tools.verify_data
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.paths import CONTROLS, ROOT, require, sha256, verify_hashes  # noqa: E402


def main() -> int:
    listed = verify_hashes()
    n = len(listed)
    for line in require(CONTROLS / "CONTROLS_SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split(maxsplit=1)
        if sha256(ROOT / rel.strip()) != digest:
            print(f"MISMATCH {rel}", file=sys.stderr)
            return 1
        n += 1
    print(f"OK: {n} files match their SHA-256")
    return 0


if __name__ == "__main__":
    sys.exit(main())
