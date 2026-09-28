"""Download the Beinecke MS 408 scans used by H0 (full resolution, IIIF) into data/scans/ (git-ignored).

Source: Beinecke Rare Book & Manuscript Library, Yale University, MS 408, IIIF manifest 2002046.
The images are not redistributed with the repository; only small edge crops are (results/scan_check/crops/).

Run:  python -m tools.fetch_scans
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.paths import DATA  # noqa: E402

MANIFEST_URL = "https://collections.library.yale.edu/manifests/2002046"
H0_FOLIOS = ["2v", "26r", "111r", "113r"]
CALIBRATION_FOLIOS = ["108r"]  # TRAIN folio used only to calibrate the reader on the shape of line-final m
OUT = DATA / "scans"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    mpath = OUT / "manifest_2002046.json"
    subprocess.run(["curl", "-fsSL", "-m", "180", "-o", str(mpath), MANIFEST_URL], check=True)
    m = json.loads(mpath.read_text(encoding="utf-8"))
    targets = {}
    for i, c in enumerate(m["items"]):
        label = " ".join(sum(c["label"].values(), []))
        if label in H0_FOLIOS + CALIBRATION_FOLIOS:
            svc = c["items"][0]["items"][0]["body"]["service"][0]
            targets[label] = {"canvas_index": i + 1, "service": svc.get("@id") or svc.get("id"),
                              "width": c["width"], "height": c["height"]}
    missing = set(H0_FOLIOS + CALIBRATION_FOLIOS) - set(targets)
    if missing:
        raise RuntimeError(f"folios not found in the manifest: {sorted(missing)}")
    (OUT / "targets.json").write_text(json.dumps(targets, indent=1), encoding="utf-8")
    for f, t in targets.items():
        dest = OUT / f"f{f}.jpg"
        subprocess.run(["curl", "-fsSL", "-m", "600", "-o", str(dest), t["service"] + "/full/full/0/default.jpg"],
                       check=True)
        print("downloaded", dest.name, t["width"], "x", t["height"])


if __name__ == "__main__":
    main()
