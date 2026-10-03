"""Image download (IIIF, longest side 512 px), square padding and the plant crop of R11 §E.2.

Plant crop: pixels with HSV saturation > 0.25 and value > 0.15, morphological closing (15 px), largest connected
component, bounding box + 5% margin; if the component covers < 5% of the image, the whole image is used.
Downloaded images live in data/illustrations_cache/ (git-ignored) and are never redistributed.
"""
from __future__ import annotations

import hashlib
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from analysis.paths import DATA

CACHE = DATA / "illustrations_cache"
SAT_MIN = 0.25
VAL_MIN = 0.15
CLOSE_PX = 15
MIN_AREA = 0.05
MARGIN = 0.05
SIZE = 224


def cache_file(url: str) -> Path:
    return CACHE / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".jpg")


def download(url: str, retries: int = 3) -> Path:
    p = cache_file(url)
    if p.exists() and p.stat().st_size > 0:
        return p
    CACHE.mkdir(parents=True, exist_ok=True)
    last = None
    for k in range(retries):
        r = subprocess.run(["curl", "-fsSL", "-m", "180", "-o", str(p), url], capture_output=True)
        if r.returncode == 0 and p.exists() and p.stat().st_size > 0:
            return p
        last = r.stderr.decode(errors="replace")
        time.sleep(2 * (k + 1))
    if p.exists():
        p.unlink()
    raise RuntimeError(f"download failed: {url}: {last}")


def load_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"))


def pad_square(img: np.ndarray, size: int = SIZE) -> np.ndarray:
    h, w = img.shape[:2]
    s = max(h, w)
    canvas = np.full((s, s, 3), 255, dtype=np.uint8)
    y0, x0 = (s - h) // 2, (s - w) // 2
    canvas[y0:y0 + h, x0:x0 + w] = img
    return cv2.resize(canvas, (size, size), interpolation=cv2.INTER_AREA)


def plant_crop(img: np.ndarray) -> tuple[np.ndarray, dict]:
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    sat = hsv[:, :, 1].astype(float) / 255.0
    val = hsv[:, :, 2].astype(float) / 255.0
    mask = ((sat > SAT_MIN) & (val > VAL_MIN)).astype(np.uint8)
    kernel = np.ones((CLOSE_PX, CLOSE_PX), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    h, w = mask.shape
    if n <= 1:
        return img, {"cropped": False, "area": 0.0}
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    area = stats[k, cv2.CC_STAT_AREA] / (h * w)
    if area < MIN_AREA:
        return img, {"cropped": False, "area": float(area)}
    x, y, bw, bh = (int(stats[k, cv2.CC_STAT_LEFT]), int(stats[k, cv2.CC_STAT_TOP]),
                    int(stats[k, cv2.CC_STAT_WIDTH]), int(stats[k, cv2.CC_STAT_HEIGHT]))
    mx, my = int(round(MARGIN * bw)), int(round(MARGIN * bh))
    x0, y0, x1, y1 = max(0, x - mx), max(0, y - my), min(w, x + bw + mx), min(h, y + bh + my)
    return img[y0:y1, x0:x1], {"cropped": True, "area": float(area), "box": [x0, y0, x1, y1]}
