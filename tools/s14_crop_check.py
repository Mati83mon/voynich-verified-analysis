"""Post-hoc descriptive check ES14-1 (after the review of 2026-12-11): what the series-7 "plant crop" of the 119 herbal
pages used in series 14 actually covers.

    python -m tools.s14_crop_check      # writes results/series14/crop_check.json

No association statistic is computed. Inputs: results/series7/illustrations/features_meta.json and features.npz (the
same files, with the same hashes, as R18 §0).
"""
from __future__ import annotations

import hashlib
import json

import numpy as np

from analysis.paths import RESULTS

S7 = RESULTS / "series7" / "illustrations"
OUT = RESULTS / "series14" / "crop_check.json"
EXPECTED = {"features.npz": "d8504e35", "features_meta.json": "99c6cea2"}


def sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    hashes = {name: sha(S7 / name) for name in EXPECTED}
    for name, prefix in EXPECTED.items():
        if not hashes[name].startswith(prefix):
            raise RuntimeError(f"{name}: hash {hashes[name]} does not match R18 §0 ({prefix}…)")
    records = json.loads((S7 / "features_meta.json").read_text(encoding="utf-8"))["records"]
    idx = [i for i, r in enumerate(records) if r["pool"] == "VMS-H"]
    if len(idx) != 119:
        raise RuntimeError(f"expected 119 VMS-H records, found {len(idx)}")
    share, not_cropped = [], 0
    for i in idx:
        r = records[i]
        c = r["crop"]
        if not c["cropped"]:
            not_cropped += 1
            share.append(1.0)
            continue
        x0, y0, x1, y1 = c["box"]
        share.append((x1 - x0) * (y1 - y0) / (r["w"] * r["h"]))
    share = np.array(share)
    z = np.load(S7 / "features.npz")
    a, b = z["dino_crop"][idx], z["dino_full"][idx]
    a = a / np.linalg.norm(a, axis=1, keepdims=True)
    b = b / np.linalg.norm(b, axis=1, keepdims=True)
    cos = (a * b).sum(axis=1)
    small = [records[i]["doc"] for i, s in zip(idx, share) if s < 0.9]
    out = {
        "what": "ES14-1: share of the page covered by the series-7 plant-crop box, and cosine between the crop and "
                "full-page DINOv2 vectors of the same page (119 herbal pages of series 14)",
        "input_sha256": hashes,
        "n_pages": len(idx),
        "n_not_cropped": not_cropped,
        "box_share_quantiles": {q: float(np.quantile(share, float(q))) for q in ("0", "0.25", "0.5", "0.75", "1")},
        "n_box_share_ge_0.9": int((share >= 0.9).sum()),
        "pages_box_share_lt_0.9": small,
        "cos_crop_full": {"min": float(cos.min()), "median": float(np.median(cos)),
                          "n_ge_0.9999": int((cos >= 0.9999).sum())},
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
