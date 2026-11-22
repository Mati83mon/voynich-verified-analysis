"""V5. Zoomed crops at given detected-line indices (1-based, as numbered on the V4 strips) and
horizontal fraction, for close visual verification of individual words."""
from __future__ import annotations

import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.v3_image_metrics import IMG, WORK_W, ink_mask, lines_of  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "visual" / "zoom"


def zoom(folio: str, first_line: int, last_line: int, x_from: float, x_to: float, tag: str, scale: float = 1.6) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    full = cv2.imread(str(IMG / f"{folio}.jpg"))
    s = full.shape[1] / WORK_W
    _, pitch, peaks = lines_of(ink_mask(folio))
    ys = [int(p * s) for p in peaks]
    P = int(pitch * s)
    top = max(0, ys[first_line - 1] - int(0.8 * P))
    bot = min(full.shape[0], ys[last_line - 1] + int(0.8 * P))
    crop = full[top:bot, int(x_from * full.shape[1]):int(x_to * full.shape[1])]
    crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    p = OUT / f"{folio}_{tag}.jpg"
    cv2.imwrite(str(p), crop, [cv2.IMWRITE_JPEG_QUALITY, 72])
    return p


if __name__ == "__main__":
    f, a, b, x0, x1, tag = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    print(zoom(f, a, b, x0, x1, tag))


def fraction_crop(folio: str, y0: float, y1: float, x0: float, x1: float, tag: str, scale: float = 1.0) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    im = cv2.imread(str(IMG / f"{folio}.jpg"))
    if im is None:
        raise FileNotFoundError(folio)
    h, w = im.shape[:2]
    crop = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    if scale != 1.0:
        crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    p = OUT / f"{folio}_{tag}.jpg"
    cv2.imwrite(str(p), crop, [cv2.IMWRITE_JPEG_QUALITY, 72])
    return p


def make_all() -> list[Path]:
    """Every zoom crop referenced in the visual-verification report."""
    out = [
        zoom("f115v", 19, 21, 0.08, 0.55, "yshedy_L19"),
        fraction_crop("f26r", 0.03, 0.40, 0.05, 0.98, "top", scale=0.8),
        fraction_crop("f81v", 0.285, 0.345, 0.31, 0.92, "L12-14_ytedy_ytedy"),
        fraction_crop("f75r", 0.20, 0.33, 0.13, 0.90, "L10-16"),
    ]
    # f67v fold-out: right panel (sun diagram) in quadrants, left panel in halves
    X0, X1, Y0, Y1 = 0.515, 0.99, 0.07, 0.87
    xm, ym = (X0 + X1) / 2, (Y0 + Y1) / 2
    for k, (a, b, c, d) in {"right_NW": (X0, xm + 0.016, Y0, ym + 0.021), "right_NE": (xm - 0.016, X1, Y0, ym + 0.021),
                            "right_SW": (X0, xm + 0.016, ym - 0.021, Y1), "right_SE": (xm - 0.016, X1, ym - 0.021, Y1),
                            "left_top": (0.03, 0.50, 0.03, 0.52), "left_bottom": (0.03, 0.50, 0.46, 0.95)}.items():
        out.append(fraction_crop("f67v", c, d, a, b, k))
    return out
