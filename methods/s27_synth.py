"""Series 27 (R30 §4): invented handwritten scripts, a control for false attribution (C2b).

Each script has 24 glyphs of 1-3 strokes (cubic Bezier, elliptic arc or loop, line) in a unit box (about a quarter
with an ascender or descender).
A page (1800 x 2500 grey) has a parchment-like background (low-frequency and fine noise), lines of words (word length
2-8, glyphs drawn with Zipf-like frequencies), per-instance jitter of the control points, size and slant, a pen of
varying width, a slight blur and JPEG compression (quality 85). Seeds R30|SYN|<script>|<page>.
"""
from __future__ import annotations

import cv2
import numpy as np

from analysis.stats import rng_for

N_SCRIPTS = 20
N_GLYPHS = 24
PAGES = 4
W, H = 1800, 2500


def alphabet(rng: np.random.Generator) -> list[list[tuple]]:
    """Glyph = 1-3 strokes; a stroke is a cubic Bezier (50%), an elliptic arc or loop (35%) or a line (15%)."""
    glyphs = []
    for _ in range(N_GLYPHS):
        lo, hi = 0.0, 1.0
        r = rng.random()
        if r < 0.12:
            hi = 1.8
        elif r < 0.24:
            lo = -0.8
        width = rng.uniform(0.5, 1.0)
        strokes = []
        for _ in range(int(rng.integers(1, 4))):
            k = rng.random()
            if k < 0.5:
                strokes.append(("bez", np.column_stack([rng.uniform(0, width, 4), rng.uniform(lo, hi, 4)])))
            elif k < 0.85:
                rx, ry = rng.uniform(0.15, 0.45) * width * 2, rng.uniform(0.15, 0.45)
                strokes.append(("arc", np.array([rng.uniform(rx / 2, max(rx / 2, width - rx / 2)),
                                                 rng.uniform(lo + ry, hi - ry) if hi - lo > 2 * ry else 0.5,
                                                 rx / 2, ry, rng.uniform(0, 2 * np.pi),
                                                 rng.uniform(2.0, 2 * np.pi)])))
            else:
                strokes.append(("bez", np.array([[a, b] for a, b in np.linspace(
                    [rng.uniform(0, width), rng.uniform(lo, hi)], [rng.uniform(0, width), rng.uniform(lo, hi)], 4)])))
        glyphs.append((width, strokes))
    return glyphs


def bezier(p: np.ndarray, n: int = 40) -> np.ndarray:
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p[0] + 3 * ((1 - t) ** 2) * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]


def stroke_points(kind: str, prm: np.ndarray, rng: np.random.Generator, n: int = 48) -> np.ndarray:
    if kind == "bez":
        return bezier(prm + rng.normal(0, 0.04, prm.shape), n)
    cx, cy, rx, ry, a0, sw = prm + rng.normal(0, [0.03, 0.03, 0.02, 0.02, 0.15, 0.2])
    t = np.linspace(a0, a0 + sw, n)
    return np.column_stack([cx + abs(rx) * np.cos(t), cy + abs(ry) * np.sin(t)])


def background(rng: np.random.Generator) -> np.ndarray:
    low = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 6)
    low = cv2.resize(low, (W, H), interpolation=cv2.INTER_CUBIC)
    low = low / (np.abs(low).max() + 1e-6)
    base = rng.uniform(195, 222)
    img = base + 10 * low + rng.normal(0, 4, (H, W))
    return img.astype(np.float32)


def page(script: int, page_no: int) -> np.ndarray:
    rs = rng_for(f"R30|SYN|{script}")
    glyphs = alphabet(rs)
    xh = rs.uniform(26, 40)
    pen = rs.uniform(2.5, 4.5)
    ink = rs.uniform(35, 80)
    slant = rs.uniform(-0.15, 0.15)
    freq = 1.0 / np.arange(1, N_GLYPHS + 1) ** 0.9
    freq /= freq.sum()
    order = rs.permutation(N_GLYPHS)
    rng = rng_for(f"R30|SYN|{script}|{page_no}")
    img = background(rng)
    canvas = np.zeros((H, W), np.float32)
    y = 0.08 * H + 1.8 * xh
    while y < 0.80 * H:
        x = 0.08 * W + rng.uniform(0, xh)
        while True:
            n = int(rng.integers(2, 9))
            ids = order[rng.choice(N_GLYPHS, size=n, p=freq)]
            word_w = sum(glyphs[g][0] for g in ids) * xh * 1.2
            if x + word_w > 0.92 * W:
                break
            for g in ids:
                scale = xh * rng.uniform(0.92, 1.08)
                gw, strokes = glyphs[g]
                for kind, prm in strokes:
                    c = stroke_points(kind, prm, rng)
                    px = x + (c[:, 0] + slant * c[:, 1]) * scale
                    py = y - c[:, 1] * scale
                    thick = max(1, int(round(pen * rng.uniform(0.8, 1.2))))
                    cv2.polylines(canvas, [np.column_stack([px, py]).round().astype(np.int32)], False, 1.0, thick,
                                  cv2.LINE_AA)
                x += (gw + rng.uniform(0.08, 0.22)) * scale
            x += rng.uniform(0.6, 1.0) * xh
        y += rng.uniform(1.9, 2.2) * xh
    out = img * (1 - np.clip(canvas, 0, 1)) + ink * np.clip(canvas, 0, 1)
    out = cv2.GaussianBlur(out, (0, 0), 0.7)
    out = np.clip(out, 0, 255).astype(np.uint8)
    ok, enc = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if not ok:
        raise RuntimeError("JPEG encoding failed")
    return cv2.imdecode(enc, cv2.IMREAD_GRAYSCALE)
