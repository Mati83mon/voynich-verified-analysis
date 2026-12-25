"""Series 27 (registration R30): ink shapes ("glyph components") from a page scan, size-normalised crops.

Steps for one page (the same for every manuscript and for the VMS):
  0. page region: rows and columns where more than 60% of the (slightly blurred) pixels are near white (>= 250, e.g.
     library footers and colour charts on white) or near black (<= 50, scan background) are outside; the longest run of
     remaining rows and of remaining columns, shrunk by 2% on every side, intersected with a fixed frame (4% left,
     right and top, 18% bottom: the Vatican images carry a grey copyright banner and a light band in the bottom
     11-13% that the white/black rule does not catch), is the page region;
  1. grey levels; background flattened by dividing by a Gaussian blur (sigma = 1% of the longer image side);
  2. Otsu threshold -> ink mask; 8-connected components; components smaller than 12 px dropped;
  3. glyph height h_med = median height of components with area >= 30 px;
  4. valid component: 0.25 h_med <= height <= 4 h_med, width <= 6 h_med, area >= 0.02 h_med^2, bounding box not
     inside the page region;
  5. crop = the component's own pixels (other ink in its box removed), scaled by 32 / h_med (relative size kept),
     shrunk further only if a side exceeds 56 px, centred on a 56 x 56 white canvas, ink black.
A page counts as a text page if it has at least MIN_TEXT_COMPONENTS valid components.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

CANVAS = 56
TARGET_H = 32
MIN_AREA = 12
MIN_TEXT_COMPONENTS = 200
MAX_COMPONENTS = 6000
EDGE_X, EDGE_TOP, EDGE_BOTTOM = 0.04, 0.04, 0.18   # fixed outer frame dropped on every image


@dataclass
class PageGlyphs:
    h_med: float
    boxes: np.ndarray          # (n, 4) x, y, w, h in image pixels
    crops: np.ndarray          # (n, 56, 56) uint8, ink 0 on white 255


def ink_mask(grey: np.ndarray) -> np.ndarray:
    if grey.ndim != 2 or grey.dtype != np.uint8:
        raise ValueError("expected a 2-D uint8 grey image")
    sigma = max(grey.shape) / 100.0
    bg = cv2.GaussianBlur(grey.astype(np.float32), (0, 0), sigmaX=sigma)
    norm = np.clip(grey.astype(np.float32) / np.maximum(bg, 1.0) * 255.0, 0, 255).astype(np.uint8)
    _, m = cv2.threshold(norm, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    return m


def _longest_run(ok: np.ndarray) -> tuple[int, int]:
    best, cur, start, bs = 0, 0, 0, 0
    for i, v in enumerate(ok):
        if v:
            if cur == 0:
                start = i
            cur += 1
            if cur > best:
                best, bs = cur, start
        else:
            cur = 0
    if best == 0:
        raise ValueError("no page region")
    return bs, bs + best


def page_region(grey: np.ndarray) -> tuple[int, int, int, int]:
    """x0, y0, x1, y1 of the page region (step 0)."""
    b = cv2.GaussianBlur(grey, (0, 0), 3)
    bad = (b >= 250) | (b <= 50)
    r0, r1 = _longest_run(bad.mean(axis=1) <= 0.6)
    c0, c1 = _longest_run(bad[r0:r1].mean(axis=0) <= 0.6)
    dy, dx = 0.02 * (r1 - r0), 0.02 * (c1 - c0)
    H, W = grey.shape
    return (max(int(c0 + dx), int(EDGE_X * W)), max(int(r0 + dy), int(EDGE_TOP * H)),
            min(int(c1 - dx), int((1 - EDGE_X) * W)), min(int(r1 - dy), int((1 - EDGE_BOTTOM) * H)))


def components(mask: np.ndarray, region: tuple[int, int, int, int] | None = None
               ) -> tuple[np.ndarray, np.ndarray, float, np.ndarray]:
    """Labels, stats, h_med and the indices of valid components (inside region; whole image if None)."""
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    st = stats[1:]
    keep = st[:, cv2.CC_STAT_AREA] >= MIN_AREA
    sized = st[:, cv2.CC_STAT_AREA] >= 30
    if region is not None:
        cx = st[:, cv2.CC_STAT_LEFT] + st[:, cv2.CC_STAT_WIDTH] / 2
        cy = st[:, cv2.CC_STAT_TOP] + st[:, cv2.CC_STAT_HEIGHT] / 2
        sized &= (cx >= region[0]) & (cx <= region[2]) & (cy >= region[1]) & (cy <= region[3])
    if sized.sum() < 20:
        raise ValueError("too few ink components to estimate the glyph height")
    h_med = float(np.median(st[sized, cv2.CC_STAT_HEIGHT]))
    H, W = mask.shape
    x0, y0, x1, y1 = region if region is not None else (0, 0, W, H)
    x, y = st[:, cv2.CC_STAT_LEFT], st[:, cv2.CC_STAT_TOP]
    w, h, a = st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT], st[:, cv2.CC_STAT_AREA]
    ok = (keep & (h >= 0.25 * h_med) & (h <= 4 * h_med) & (w <= 6 * h_med) & (a >= 0.02 * h_med ** 2)
          & (x >= x0) & (y >= y0) & (x + w <= x1) & (y + h <= y1))
    return lab, st, h_med, np.flatnonzero(ok) + 1


def crop(lab: np.ndarray, st_row: np.ndarray, label: int, h_med: float) -> np.ndarray:
    x, y, w, h = (int(st_row[cv2.CC_STAT_LEFT]), int(st_row[cv2.CC_STAT_TOP]), int(st_row[cv2.CC_STAT_WIDTH]),
                  int(st_row[cv2.CC_STAT_HEIGHT]))
    m = (lab[y:y + h, x:x + w] == label).astype(np.float32)
    s = TARGET_H / h_med
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    if max(nw, nh) > CANVAS:
        f = CANVAS / max(nw, nh)
        nw, nh = max(1, round(nw * f)), max(1, round(nh * f))
    small = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
    out = np.full((CANVAS, CANVAS), 255, np.uint8)
    oy, ox = (CANVAS - nh) // 2, (CANVAS - nw) // 2
    out[oy:oy + nh, ox:ox + nw] = (255 - np.clip(small * 255, 0, 255)).astype(np.uint8)
    return out


def prepare(grey: np.ndarray, max_side: int = 2500) -> np.ndarray:
    """Common working resolution: longer side at most max_side (INTER_AREA), never enlarged."""
    if max(grey.shape) > max_side:
        f = max_side / max(grey.shape)
        grey = cv2.resize(grey, (round(grey.shape[1] * f), round(grey.shape[0] * f)), interpolation=cv2.INTER_AREA)
    return grey


def page_glyphs(grey: np.ndarray, rng: np.random.Generator | None = None, max_n: int | None = None) -> PageGlyphs:
    lab, st, h_med, valid = components(ink_mask(grey), page_region(grey))
    if rng is not None and max_n is not None and len(valid) > max_n:
        valid = np.sort(rng.choice(valid, size=max_n, replace=False))
    rows = st[valid - 1]
    crops = np.stack([crop(lab, st[i - 1], int(i), h_med) for i in valid]) if len(valid) else \
        np.zeros((0, CANVAS, CANVAS), np.uint8)
    boxes = rows[:, :4].astype(np.int32) if len(valid) else np.zeros((0, 4), np.int32)
    return PageGlyphs(h_med, boxes, crops)


def text_stats(grey: np.ndarray) -> dict:
    lab, st, h_med, valid = components(ink_mask(grey), page_region(grey))
    return {"h_med": h_med, "n_valid": int(len(valid)),
            "is_text": bool(MIN_TEXT_COMPONENTS <= len(valid) <= MAX_COMPONENTS)}
