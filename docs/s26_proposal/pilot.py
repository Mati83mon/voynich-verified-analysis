"""Series 26 design pilot (before registration R29). Uses no glyph shapes of the VMS.

1. availability of eligible instances per page and page-matched quotas (methods/s26_glyphs.py);
2. the task list size (unique instances, duplicates, lines for line-start clicks);
3. synthetic check of the shape pipeline (methods/s26_shapes.py): drawn glyphs with a categorical difference (circle vs
   circle with a stroke), a small graded difference (5% taller) and no difference, 60 + 60 each, 199 permutations;
4. time of one statistic (10 x 5-fold CV) on 120 x 337 features.
Run: python docs/s26_proposal/pilot.py  ->  docs/s26_proposal/pilot.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from methods import s26_glyphs as G  # noqa: E402
from methods import s26_shapes as S  # noqa: E402

H = 60.0


def draw(kind: str, rng: np.random.Generator) -> np.ndarray:
    img = np.zeros((120, 120), np.uint8)
    cx, cy = 60 + rng.normal(0, 2), 60 + rng.normal(0, 2)
    r = 11 * (1 + rng.normal(0, 0.06))
    ry = r * (1.05 if kind == "tall" else 1.0)
    th = int(rng.integers(2, 4))
    cv2.ellipse(img, (int(cx), int(cy)), (int(round(r)), int(round(ry))), float(rng.normal(0, 8)), 0, 360, 255, th)
    if kind == "stroke":
        x = int(cx + r)
        cv2.line(img, (x, int(cy - r * 0.8)), (x + int(rng.normal(2, 1)), int(cy + r * 0.9)), 255, th)
    noise = rng.random(img.shape) < 0.002
    img[noise] = 255
    return img


def synth(kind_a: str, kind_b: str, label: str) -> dict:
    rng = np.random.default_rng([26, len(label), sum(map(ord, label))])
    box = {"x0": 20, "y0": 20, "x1": 100, "y1": 100}
    Xa = np.array([S.features(S.glyph_mask(draw(kind_a, rng), box), H) for _ in range(60)])
    Xb = np.array([S.features(S.glyph_mask(draw(kind_b, rng), box), H) for _ in range(60)])
    t = S.perm_test(Xa, Xb, np.random.default_rng([26, 1, len(label)]), n_perm=199)
    return {"auc": t.auc, "p": t.p, "perm_mean": t.perm_mean, "perm_q95": t.perm_q95}


def main() -> None:
    d = G.design()
    out = {"availability": G.availability(), "cell_counts": G.cell_counts(),
           "tasks": len(d["tasks"]), "duplicates": sum(1 for t in d["tasks"] if t["dup_of_iid"]),
           "unique_instances": len({t["iid"] for t in d["tasks"]}), "lines": len(d["lines"]),
           "comparison_sizes": {k: [len(c["a"]), len(c["b"])] for k, c in d["comparisons"].items()}}
    out["synthetic"] = {"categorical": synth("o", "stroke", "cat"), "graded_5pct": synth("o", "tall", "grad"),
                        "none": synth("o", "o", "none")}
    rng = np.random.default_rng(0)
    X = rng.normal(size=(120, S.N_FEATURES))
    y = np.r_[np.zeros(60, int), np.ones(60, int)]
    S.cv_auc(X, y)
    t0 = time.time()
    for _ in range(5):
        S.cv_auc(X, rng.permutation(y))
    out["seconds_per_statistic"] = (time.time() - t0) / 5
    Path(__file__).with_name("pilot.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("tasks", "duplicates", "unique_instances", "lines", "synthetic",
                                          "seconds_per_statistic")}, indent=1))


if __name__ == "__main__":
    main()
