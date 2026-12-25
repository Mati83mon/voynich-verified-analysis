"""Series 26 (R29 §5-§6): glyph shape features from annotated boxes and the cross-validated position classifier.

Ink: grey-level scan, adaptive threshold (Gaussian, block 51, C 15; the series-25 setting). A glyph mask is the ink
inside the annotator's box, without connected components smaller than 12 pixels (computed inside the box). Features
(337): 13 scalars (tight ink width and height over the page line height h, ink area over h^2, height/width, number of
components, fill ratio, 7 log Hu moments) and a 324-value HOG of the tight mask padded to a square and resized to 32x32
(9 orientations, 8x8 cells, 2x2 blocks, L2-Hys).
Classifier: standardisation and L2 logistic regression (C = 0.1) fitted inside each training fold; statistic = mean
ROC AUC over 10 repetitions of stratified 5-fold cross-validation (shuffle seeds 0-9). Permutation p-value with 1000
label permutations: p = (1 + #{AUC_perm >= AUC_obs}) / 1001.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import cv2
import numpy as np
from skimage.feature import hog
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

MIN_COMPONENT = 12
HOG_SIZE = 32
N_FEATURES = 13 + 324
N_REPEATS = 10
N_FOLDS = 5
C_REG = 0.1
N_PERM = 1000
SCALAR_NAMES = ("width_h", "height_h", "area_h2", "aspect", "n_components", "fill",
                "hu1", "hu2", "hu3", "hu4", "hu5", "hu6", "hu7")


def ink_page(grey: np.ndarray) -> np.ndarray:
    if grey.ndim != 2 or grey.dtype != np.uint8:
        raise ValueError("expected a 2-D uint8 grey image")
    return cv2.adaptiveThreshold(grey, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 15)


def box_pixels(box: dict, shape: tuple[int, int]) -> tuple[int, int, int, int]:
    H, W = shape
    x0, x1 = sorted((float(box["x0"]), float(box["x1"])))
    y0, y1 = sorted((float(box["y0"]), float(box["y1"])))
    a, b = max(0, math.floor(x0)), min(W, math.ceil(x1))
    c, d = max(0, math.floor(y0)), min(H, math.ceil(y1))
    if b <= a or d <= c:
        raise ValueError(f"box outside the page or empty: {box}")
    return a, c, b, d


def glyph_mask(ink: np.ndarray, box: dict) -> np.ndarray | None:
    """Ink inside the box without small components; None if nothing is left."""
    a, c, b, d = box_pixels(box, ink.shape)
    crop = (ink[c:d, a:b] > 0).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(crop, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= MIN_COMPONENT
    m = keep[lab]
    if not m.any():
        return None
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def features(mask: np.ndarray, h: float) -> np.ndarray:
    if h <= 0:
        raise ValueError("line height must be positive")
    ht, w = mask.shape
    area = float(mask.sum())
    ncomp = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)[0] - 1
    hu = cv2.HuMoments(cv2.moments(mask.astype(np.uint8), binaryImage=True)).ravel()
    hu = -np.sign(hu) * np.log10(np.abs(hu) + 1e-30)
    scal = np.array([w / h, ht / h, area / h ** 2, ht / w, ncomp, area / (w * ht)], float)
    side = max(ht, w)
    sq = np.zeros((side, side), np.float32)
    oy, ox = (side - ht) // 2, (side - w) // 2
    sq[oy:oy + ht, ox:ox + w] = mask
    small = cv2.resize(sq, (HOG_SIZE, HOG_SIZE), interpolation=cv2.INTER_AREA)
    hv = hog(small, orientations=9, pixels_per_cell=(8, 8), cells_per_block=(2, 2), block_norm="L2-Hys",
             feature_vector=True)
    out = np.concatenate([scal, hu, hv]).astype(float)
    if out.shape != (N_FEATURES,) or not np.all(np.isfinite(out)):
        raise ValueError("bad feature vector")
    return out


def line_height(ys: list[float | None]) -> float:
    """R29 §5: median positive difference between y of consecutive clicked line starts (transliteration order);
    at least 10 such pairs."""
    diffs = [b - a for a, b in zip(ys, ys[1:]) if a is not None and b is not None and b > a]
    if len(diffs) < 10:
        raise ValueError(f"only {len(diffs)} consecutive line pairs; need 10")
    return float(np.median(diffs))


def cv_auc(X: np.ndarray, y: np.ndarray) -> float:
    if X.shape[0] != y.shape[0] or set(np.unique(y)) != {0, 1}:
        raise ValueError("need two classes")
    aucs = []
    for r in range(N_REPEATS):
        for tr, te in StratifiedKFold(N_FOLDS, shuffle=True, random_state=r).split(X, y):
            sc = StandardScaler().fit(X[tr])
            m = LogisticRegression(C=C_REG, max_iter=5000, tol=1e-6).fit(sc.transform(X[tr]), y[tr])
            aucs.append(roc_auc_score(y[te], m.decision_function(sc.transform(X[te]))))
    return float(np.mean(aucs))


@dataclass
class Test:
    auc: float
    p: float
    n_a: int
    n_b: int
    perm_mean: float
    perm_q95: float


def perm_test(Xa: np.ndarray, Xb: np.ndarray, rng: np.random.Generator, n_perm: int = N_PERM) -> Test:
    X = np.vstack([Xa, Xb])
    y = np.r_[np.zeros(len(Xa), int), np.ones(len(Xb), int)]
    obs = cv_auc(X, y)
    null = np.array([cv_auc(X, rng.permutation(y)) for _ in range(n_perm)])
    p = (1 + int(np.sum(null >= obs))) / (n_perm + 1)
    return Test(obs, p, len(Xa), len(Xb), float(null.mean()), float(np.quantile(null, 0.95)))


def holm(ps: dict[str, float]) -> dict[str, float]:
    items = sorted(ps.items(), key=lambda kv: (kv[1], kv[0]))
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def iou(a: dict, b: dict) -> float:
    ax0, ax1 = sorted((a["x0"], a["x1"]))
    ay0, ay1 = sorted((a["y0"], a["y1"]))
    bx0, bx1 = sorted((b["x0"], b["x1"]))
    by0, by1 = sorted((b["y0"], b["y1"]))
    iw = max(0.0, min(ax1, bx1) - max(ax0, bx0))
    ih = max(0.0, min(ay1, by1) - max(ay0, by0))
    inter = iw * ih
    union = (ax1 - ax0) * (ay1 - ay0) + (bx1 - bx0) * (by1 - by0) - inter
    return inter / union if union > 0 else 0.0


def cohen_d(a: np.ndarray, b: np.ndarray) -> float:
    va, vb = a.var(ddof=1), b.var(ddof=1)
    s = math.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2))
    return float((b.mean() - a.mean()) / s) if s > 0 else 0.0
