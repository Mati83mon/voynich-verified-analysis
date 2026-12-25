"""Download the six series-26 scans (Beinecke MS 408, IIIF full size) and check their registered SHA-256 (R29 §2).

    python -m tools.s26_fetch_scans /path/to/scans
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

from methods import s26_glyphs as G


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m tools.s26_fetch_scans /path/to/scans")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for page in G.PAGES:
        path = out / f"{page}.jpg"
        if not path.exists():
            tmp = path.with_suffix(".part")
            subprocess.run(["curl", "-fsSL", "-m", "300", "-o", str(tmp), G.scan_url(page)], check=True)
            tmp.replace(path)
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != G.SCANS[page][2]:
            raise RuntimeError(f"{page}: SHA-256 {got} differs from the registered {G.SCANS[page][2]}")
        print(page, "ok", got)


if __name__ == "__main__":
    main()
