#!/usr/bin/env python3
"""Download Beinecke MS 408 full-resolution scans (IIIF) for the folios used by the visual checks.
Source: Yale University Library, Beinecke Rare Book & Manuscript Library, MS 408, IIIF manifest 2002046."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "beinecke"
MANIFEST_URL = "https://collections.library.yale.edu/manifests/2002046"
FOLIOS = ["26r", "67v", "75r", "81v", "103r", "108r", "108v", "111r", "111v", "112r", "112v", "113r", "114v",
          "115r", "115v", "116r"]


def main() -> None:
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    mpath = OUT / "manifest_2002046.json"
    subprocess.run(["curl", "-fsSL", "-m", "120", "-o", str(mpath), MANIFEST_URL], check=True)
    m = json.loads(mpath.read_text())
    targets = {}
    for i, c in enumerate(m["items"]):
        label = " ".join(sum(c["label"].values(), []))
        if label in FOLIOS:
            svc = c["items"][0]["items"][0]["body"]["service"][0]
            targets[label] = {"canvas_index": i + 1, "service": svc.get("@id") or svc.get("id"),
                              "w": c["width"], "h": c["height"]}
    missing = set(FOLIOS) - set(targets)
    if missing:
        raise RuntimeError(f"folios not found in manifest: {sorted(missing)}")
    (OUT / "targets.json").write_text(json.dumps(targets, indent=1))
    for f, t in targets.items():
        subprocess.run(["curl", "-fsSL", "-m", "300", "-o", str(OUT / "img" / f"f{f}.jpg"),
                        t["service"] + "/full/full/0/default.jpg"], check=True)
        print("downloaded", f)


if __name__ == "__main__":
    main()
