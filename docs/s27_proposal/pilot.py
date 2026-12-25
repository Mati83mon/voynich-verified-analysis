"""Series 27 design pilot (before registration R30). No distances between the VMS and any tradition are computed.

1. per tradition (and VMS, invented scripts): valid components per page and glyph height h_med;
2. a montage of 60 random crops per tradition (first page of each manuscript) to check what the extraction keeps
   (library banners, colour charts, drawings) -> docs/s27_proposal/montage.png;
3. DINOv2-small time per crop on 512 crops.
Run: python docs/s27_proposal/pilot.py /path/to/s27_images  ->  docs/s27_proposal/pilot.json, montage.png
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from methods import s27_embed as E  # noqa: E402
from methods import s27_glyphs as GL  # noqa: E402
from methods import s27_synth as Y  # noqa: E402


def grey(images: Path, rec: dict) -> np.ndarray:
    data = (images / rec["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != rec["sha256"]:
        raise RuntimeError(rec["file"])
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)


def main() -> None:
    images = Path(sys.argv[1])
    root = Path(__file__).resolve().parents[2]
    pool = json.loads((root / "data" / "s27" / "pool.json").read_text(encoding="utf-8"))
    out, rows = {"traditions": {}}, []
    rng = np.random.default_rng(27)
    sample_crops = []
    groups = {t: [m["pages"][0] for m in v["manuscripts"]] for t, v in pool["traditions"].items()
              if v["status"] == "kept"}
    groups["VMS"] = pool["vms"][:16]
    for t, pages in groups.items():
        n_valid, hm, crops = [], [], []
        for rec in pages:
            g = GL.prepare(grey(images, rec))
            pg = GL.page_glyphs(g, np.random.default_rng(len(crops)), 300)
            n_valid.append(GL.text_stats(g)["n_valid"])
            hm.append(pg.h_med)
            crops.append(pg.crops)
        allc = np.vstack(crops)
        pick = allc[rng.choice(len(allc), size=min(60, len(allc)), replace=False)]
        sample_crops.append(pick)
        rows.append((t, pick))
        out["traditions"][t] = {"pages": len(pages), "valid_median": float(np.median(n_valid)),
                                "h_med_median": float(np.median(hm)), "h_med_range": [min(hm), max(hm)]}
    syn = [GL.text_stats(GL.prepare(Y.page(s, 0))) for s in range(0, Y.N_SCRIPTS, 4)]
    out["invented"] = {"valid_median": float(np.median([s["n_valid"] for s in syn])),
                       "h_med_median": float(np.median([s["h_med"] for s in syn]))}
    W = 60 * GL.CANVAS
    lines = []
    for t, pick in rows:
        strip = np.full((GL.CANVAS, W), 255, np.uint8)
        strip[:, :len(pick) * GL.CANVAS] = np.hstack(list(pick))
        label = np.full((GL.CANVAS, 70), 255, np.uint8)
        cv2.putText(label, t, (3, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1, cv2.LINE_AA)
        lines.append(np.hstack([label, strip]))
    cv2.imwrite(str(Path(__file__).with_name("montage.png")), np.vstack(lines))
    crops = np.vstack(sample_crops)[:512]
    E.embed(crops[:16])
    t0 = time.time()
    E.embed(crops)
    out["seconds_per_crop"] = (time.time() - t0) / len(crops)
    out["model_revision"] = E.revision()
    Path(__file__).with_name("pilot.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
