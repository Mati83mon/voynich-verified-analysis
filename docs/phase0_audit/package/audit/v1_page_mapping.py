"""V1. Map the repository's page-NNN.jpg images to Beinecke MS 408 folios by image similarity
(ORB feature matching with RANSAC homography inliers), instead of trusting file names."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import RESULTS, repo_root, write_json  # noqa: E402

BEINECKE = Path(__file__).resolve().parents[1] / "data" / "beinecke"


def load_gray(p: Path, width: int = 900) -> np.ndarray:
    img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(p)
    s = width / img.shape[1]
    return cv2.resize(img, (width, int(img.shape[0] * s)), interpolation=cv2.INTER_AREA)


def inliers(orb, bf, a, b) -> int:
    ka, da = orb.detectAndCompute(a, None)
    kb, db = orb.detectAndCompute(b, None)
    if da is None or db is None:
        return 0
    m = bf.knnMatch(da, db, k=2)
    good = [x[0] for x in m if len(x) == 2 and x[0].distance < 0.75 * x[1].distance]
    if len(good) < 8:
        return len(good)
    src = np.float32([ka[g.queryIdx].pt for g in good]).reshape(-1, 1, 2)
    dst = np.float32([kb[g.trainIdx].pt for g in good]).reshape(-1, 1, 2)
    _, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    return int(mask.sum()) if mask is not None else 0


def main(candidates: range = range(110, 215)) -> dict:
    repo = repo_root()
    targets = json.loads((BEINECKE / "targets.json").read_text())
    orb = cv2.ORB_create(nfeatures=3000)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    folio_imgs = {f: load_gray(BEINECKE / "img" / f"f{f}.jpg") for f in targets}
    pages = {}
    for n in candidates:
        p = repo / "images" / "pages" / f"page-{n:03d}.jpg"
        if p.exists():
            pages[n] = load_gray(p)
    out = {}
    for f, fimg in folio_imgs.items():
        scores = sorted(((inliers(orb, bf, fimg, pimg), n) for n, pimg in pages.items()), reverse=True)
        out[f] = {"best_page": f"page-{scores[0][1]:03d}.jpg", "inliers": scores[0][0],
                  "second": f"page-{scores[1][1]:03d}.jpg", "second_inliers": scores[1][0],
                  "beinecke_canvas": targets[f]["canvas_index"], "beinecke_iiif": targets[f]["service"],
                  "beinecke_px": [targets[f]["w"], targets[f]["h"]]}
    write_json(out, "v1_page_mapping.json")
    return out


if __name__ == "__main__":
    import pprint
    pprint.pprint(main(range(40, 215)))
