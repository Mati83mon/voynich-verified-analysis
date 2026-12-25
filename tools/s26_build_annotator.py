"""Build the series-26 annotation tool (R29 §4): one self-contained HTML file with the six scans embedded byte for
byte and the registered task design.

    python -m tools.s26_build_annotator --scans /path/to/scans --out /path/to/voynich_s26_annotator.html

The scan directory must hold <page>.jpg for the six pages with the SHA-256 recorded in R29 §2
(tools/s26_fetch_scans.py downloads them). The design JSON must reproduce the registered SHA-256.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path

from analysis.paths import ROOT
from methods import s26_glyphs as G

TEMPLATE = ROOT / "tools" / "s26_annotator.html"


def verified_scan(scans: Path, page: str) -> bytes:
    path = scans / f"{page}.jpg"
    if not path.exists():
        raise FileNotFoundError(path)
    data = path.read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if got != G.SCANS[page][2]:
        raise RuntimeError(f"{path}: SHA-256 {got} differs from the registered {G.SCANS[page][2]}")
    return data


def safe_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def build(scans: Path, out: Path) -> dict:
    text = G.design_json()
    sha = G.design_sha256(text)
    if sha != G.REGISTERED_DESIGN_SHA256:
        raise RuntimeError(f"design SHA-256 {sha} differs from the registered {G.REGISTERED_DESIGN_SHA256}")
    design = json.loads(text)
    design["meta"] = {"design_sha256": sha, "pages": list(G.PAGES)}
    embedded = {p: base64.b64encode(verified_scan(scans, p)).decode("ascii") for p in G.PAGES}
    tpl = TEMPLATE.read_text(encoding="utf-8")
    for marker in ("/*__DESIGN__*/", "/*__SCANS__*/"):
        if tpl.count(marker) != 1:
            raise RuntimeError(f"template must contain {marker} exactly once")
    html = tpl.replace("/*__DESIGN__*/", safe_json(design)).replace("/*__SCANS__*/", safe_json(embedded))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return {"out": str(out), "bytes": out.stat().st_size, "design_sha256": sha,
            "html_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
            "tasks": len(design["tasks"]), "lines": len(design["lines"])}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scans", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    print(json.dumps(build(a.scans, a.out), indent=1))


if __name__ == "__main__":
    main()
