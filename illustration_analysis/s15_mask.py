"""Series 15 (R19 §2): separate the drawing of a VMS herbal page from its script.

All constants are the registered ones (pixels for an image whose longer side is 1024 px). The functions are
deterministic. `plant_mask` returns the masks; `render_p` the text-free plant image IMG-P; `render_b` the script-layer
image IMG-B. A page whose plant mask is empty after the registered filters cannot give IMG-P (status "mask_empty").
"""
from __future__ import annotations

import cv2
import numpy as np

PAGE_V = 0.30
BG_DIL = 15
CLOSE_BRIGHT = 25
CLOSE_PAGE = 61
ERODE_PAGE = 15
ERODE_INNER = 20
PAINT_DAB = 10.0
PAINT_MIN = 60
ADAPT_BLOCK = 31
ADAPT_C = 6
STROKE_DL = 20
TOUCH = 4
GROW_ITER = 3
CLOSE_PLANT = 9
BAND = 25
BAND_FRAC = 0.5
STRIP_ASPECT = 0.12
STRIP_LEN = 0.25
MIN_COMP = 0.002
PARCH_DL = 15
PARCH_DAB = 10.0
BOX_BAND = 60
BOX_PCT = (0.5, 99.5)
MARGIN = 0.03
FILL = (196, 180, 150)
SIZE = 224
LONG_SIDE = 1024


def _k(r: int) -> np.ndarray:
    return np.ones((2 * r + 1, 2 * r + 1), np.uint8)


def _largest(mask: np.ndarray) -> np.ndarray:
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    if n <= 1:
        raise ValueError("no bright component (page) found")
    return lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))


def plant_mask(img: np.ndarray) -> dict:
    if img.ndim != 3 or img.shape[2] != 3 or max(img.shape[:2]) != LONG_SIDE:
        raise ValueError(f"expected an RGB image with longer side {LONG_SIDE}, got {img.shape}")
    v = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)[:, :, 2].astype(float) / 255.0
    # 1. background outside the leaf: dark components touching the image border
    dk = (v <= PAGE_V).astype(np.uint8)
    nb, lb, _, _ = cv2.connectedComponentsWithStats(dk, connectivity=8)
    border = np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]]))
    is_bg = np.zeros(nb, bool)
    is_bg[border[border > 0]] = True
    bg = cv2.dilate(is_bg[lb].astype(np.uint8), _k(BG_DIL)).astype(bool)
    # 2. leaf and its interior
    bright = cv2.morphologyEx((v > PAGE_V).astype(np.uint8), cv2.MORPH_CLOSE,
                              np.ones((CLOSE_BRIGHT, CLOSE_BRIGHT), np.uint8))
    page = _largest(bright).astype(np.uint8)
    page = cv2.morphologyEx(page, cv2.MORPH_CLOSE, np.ones((CLOSE_PAGE, CLOSE_PAGE), np.uint8))
    page = cv2.erode(page, _k(ERODE_PAGE))
    inner = cv2.erode(page, _k(ERODE_INNER)).astype(bool) & ~bg
    page = page.astype(bool)
    if inner.sum() == 0:
        raise ValueError("empty page interior")
    lab3 = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    L8 = lab3[:, :, 0]
    L = L8.astype(float)
    A = lab3[:, :, 1].astype(float) - 128.0
    B = lab3[:, :, 2].astype(float) - 128.0
    Lp, Ap, Bp = float(np.median(L[page])), float(np.median(A[page])), float(np.median(B[page]))
    dab = np.hypot(A - Ap, B - Bp)
    # 3. paint
    paint = (inner & (dab > PAINT_DAB)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(paint, connectivity=8)
    good = np.zeros(n, bool)
    good[1:] = st[1:, cv2.CC_STAT_AREA] >= PAINT_MIN
    paint = good[lab]
    # 4. ink strokes
    dark = cv2.adaptiveThreshold(L8, 1, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, ADAPT_BLOCK,
                                 ADAPT_C).astype(bool)
    strokes = dark & inner & (L < Lp - STROKE_DL) & ~paint
    ns, labs, _, _ = cv2.connectedComponentsWithStats(strokes.astype(np.uint8), connectivity=8)
    # 5. plant = paint + strokes touching it (3 growth iterations)
    plant = paint.copy()
    added = np.zeros(ns, bool)
    for _ in range(GROW_ITER):
        near = cv2.dilate(plant.astype(np.uint8), _k(TOUCH)).astype(bool)
        hit = np.unique(labs[near & strokes])
        hit = hit[hit > 0]
        new = hit[~added[hit]]
        if new.size == 0:
            break
        added[new] = True
        plant = plant | added[labs]
    plant = cv2.morphologyEx(plant.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((CLOSE_PLANT, CLOSE_PLANT), np.uint8))
    plant = plant.astype(bool) & inner
    band = inner & ~cv2.erode(inner.astype(np.uint8), _k(BAND)).astype(bool)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(plant.astype(np.uint8), connectivity=8)
    inband = np.bincount(lab2[band].ravel(), minlength=n2) / np.maximum(st2[:, cv2.CC_STAT_AREA], 1)
    w2, h2 = st2[:, cv2.CC_STAT_WIDTH].astype(float), st2[:, cv2.CC_STAT_HEIGHT].astype(float)
    ys, xs = np.where(inner)
    span = float(max(ys.max() - ys.min(), xs.max() - xs.min()))
    strip = (np.minimum(w2, h2) / np.maximum(np.maximum(w2, h2), 1.0) < STRIP_ASPECT) & \
            (np.maximum(w2, h2) > STRIP_LEN * span)
    keep = np.zeros(n2, bool)
    keep[1:] = (inband[1:] <= BAND_FRAC) & ~strip[1:] & (st2[1:, cv2.CC_STAT_AREA] >= MIN_COMP * inner.sum())
    plant = keep[lab2]
    # 6. script layer
    text = strokes & ~added[labs]
    parchlike = (np.abs(L - Lp) < PARCH_DL) & (dab < PARCH_DAB)
    box_band = inner & ~cv2.erode(inner.astype(np.uint8), _k(BOX_BAND)).astype(bool)
    return {"inner": inner, "plant": plant, "text": text, "paint": paint, "parchlike": parchlike,
            "box_band": box_band, "parchment_lab": [Lp, Ap, Bp],
            "stats": {"inner_px": int(inner.sum()), "plant_share": float(plant.sum() / inner.sum()),
                      "paint_share": float(paint.sum() / inner.sum()), "text_share": float(text.sum() / inner.sum()),
                      "n_stroke_components": int(ns - 1), "n_added_components": int(added.sum())}}


def _square(c: np.ndarray, size: int) -> np.ndarray:
    s = max(c.shape[:2])
    can = np.empty((s, s, 3), np.uint8)
    can[:] = FILL
    oy, ox = (s - c.shape[0]) // 2, (s - c.shape[1]) // 2
    can[oy:oy + c.shape[0], ox:ox + c.shape[1]] = c
    return cv2.resize(can, (size, size), interpolation=cv2.INTER_AREA)


def plant_box(m: dict) -> tuple[int, int, int, int] | None:
    ys, xs = np.where(m["plant"] & ~m["box_band"])
    if ys.size == 0:
        return None
    y0, y1 = np.percentile(ys, BOX_PCT)
    x0, x1 = np.percentile(xs, BOX_PCT)
    my, mx = MARGIN * (y1 - y0), MARGIN * (x1 - x0)
    H, W = m["plant"].shape
    return (int(max(0, np.floor(x0 - mx))), int(max(0, np.floor(y0 - my))),
            int(min(W, np.ceil(x1 + mx) + 1)), int(min(H, np.ceil(y1 + my) + 1)))


def render_p(img: np.ndarray, m: dict, size: int = SIZE) -> np.ndarray | None:
    box = plant_box(m)
    if box is None:
        return None
    fg = img.copy()
    fg[~m["plant"] | (m["plant"] & m["parchlike"])] = FILL
    x0, y0, x1, y1 = box
    return _square(fg[y0:y1, x0:x1], size)


def render_b(img: np.ndarray, m: dict, size: int = SIZE) -> np.ndarray:
    can = np.empty_like(img)
    can[:] = FILL
    can[m["text"]] = img[m["text"]]
    ys, xs = np.where(m["inner"])
    return _square(can[ys.min():ys.max() + 1, xs.min():xs.max() + 1], size)
