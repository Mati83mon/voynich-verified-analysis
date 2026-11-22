"""V3. Objective, glyph-agnostic image measurements on Beinecke MS 408 scans (IIIF full resolution):
number of text lines and number of word blobs per page, versus ZL3b and the repository's LLM files.

No glyph recognition is involved (classical image processing only), so this check is independent
of any transcriber, human or model. Word-gap threshold is calibrated on CALIBRATION folios only
and then applied unchanged to the test folios.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import load_ivtff, md_table, write_json, RESULTS  # noqa: E402

IMG = Path(__file__).resolve().parents[1] / "data" / "beinecke" / "img"
WORK_W = 1400                              # working width in px
INK_RATIO = 0.78                           # pixel/background ratio below which a pixel is ink
CALIBRATION = ["f103r", "f113r", "f116r"]  # pages used to set the gap threshold
TEST = ["f108r", "f108v", "f111r", "f111v", "f112r", "f112v", "f114v", "f115r", "f115v"]


def ink_mask(folio: str) -> np.ndarray:
    img = cv2.imread(str(IMG / f"{folio}.jpg"), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(folio)
    img = cv2.resize(img, (WORK_W, int(img.shape[0] * WORK_W / img.shape[1])), interpolation=cv2.INTER_AREA)
    bg = cv2.medianBlur(img, 41)                                   # vellum background estimate
    norm = img.astype(float) / np.maximum(bg, 1)
    mask = ((norm < INK_RATIO) & (bg > 90)).astype(np.uint8)       # ink = clearly darker than local vellum
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return mask


def text_box(mask: np.ndarray) -> tuple[int, int, int, int]:
    """Main text block: columns/rows whose ink density is above a fraction of the median line density.
    Left ~9 % (gutter + facing page + marginal stars) and right ~5 % margins are excluded."""
    h, w = mask.shape
    x0, x1 = int(0.09 * w), int(0.95 * w)
    rows = mask[:, x0:x1].mean(axis=1)
    sm = uniform_filter1d(rows, 25)
    thr = 0.25 * np.percentile(sm, 90)
    on = np.where(sm > thr)[0]
    y0, y1 = int(on.min()), int(on.max())
    return x0, x1, max(0, y0 - 10), min(h, y1 + 10)


def lines_of(mask: np.ndarray):
    x0, x1, y0, y1 = text_box(mask)
    # a narrow central column limits blurring of the profile by line slant
    cx0, cx1 = x0 + int(0.30 * (x1 - x0)), x0 + int(0.70 * (x1 - x0))
    prof = mask[y0:y1, cx0:cx1].sum(axis=1).astype(float)
    sm = uniform_filter1d(prof, 7)
    spec = np.abs(np.fft.rfft(sm - sm.mean()))
    per = 1.0 / np.maximum(np.fft.rfftfreq(len(sm)), 1e-9)
    sel = (per > 22) & (per < 60)
    pitch = int(round(per[sel][np.argmax(spec[sel])]))
    peaks, _ = find_peaks(sm, distance=int(0.65 * pitch), prominence=0.12 * np.percentile(sm, 95))
    return (x0, x1, y0, y1), pitch, peaks + y0


def words_in_band(mask: np.ndarray, yc: int, pitch: int, x0: int, x1: int, gap: float) -> int:
    half = int(0.35 * pitch)
    band = mask[max(0, yc - half): yc + half, x0:x1]
    col = band.sum(axis=0) > 0
    # runs of ink columns
    runs, start = [], None
    for i, v in enumerate(col):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(col)))
    if not runs:
        return 0
    # merge runs separated by gaps smaller than gap*pitch; drop specks
    merged = [list(runs[0])]
    for s, e in runs[1:]:
        if s - merged[-1][1] < gap * pitch:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return sum(1 for s, e in merged if (e - s) > 0.25 * pitch)


def page_metrics(folio: str, gap: float) -> dict:
    mask = ink_mask(folio)
    (x0, x1, y0, y1), pitch, peaks = lines_of(mask)
    per_line = [words_in_band(mask, int(p), pitch, x0, x1, gap) for p in peaks]
    return {"lines": int(len(peaks)), "pitch_px": pitch, "words": int(sum(per_line)), "per_line": per_line}


def main() -> dict:
    zl = load_ivtff("ZL3b-n.txt")
    zl_lines = {f: sum(1 for ln in zl.lines if ln.folio == f and ln.is_paragraph) for f in CALIBRATION + TEST}
    zl_tokens = {f: sum(len(ln.tokens) for ln in zl.lines if ln.folio == f and ln.is_paragraph) for f in CALIBRATION + TEST}
    # calibrate gap threshold on the calibration pages (total word count error)
    grid = np.round(np.arange(0.20, 0.80, 0.02), 2)
    cal = {}
    masks_cache = {}
    for g in grid:
        err = 0.0
        for f in CALIBRATION:
            m = page_metrics(f, g)
            err += abs(m["words"] - zl_tokens[f]) / zl_tokens[f]
        cal[float(g)] = err / len(CALIBRATION)
    best_gap = min(cal, key=cal.get)
    rows = []
    res = {}
    for f in CALIBRATION + TEST:
        m = page_metrics(f, best_gap)
        res[f] = m | {"zl3b_paragraph_lines": zl_lines[f], "zl3b_paragraph_tokens": zl_tokens[f],
                      "role": "calibration" if f in CALIBRATION else "test"}
        rows.append({"folio": f, "role": res[f]["role"], "image_lines": m["lines"], "ZL3b_lines": zl_lines[f],
                     "image_words": m["words"], "ZL3b_tokens": zl_tokens[f],
                     "rel_err_%": 100 * (m["words"] - zl_tokens[f]) / zl_tokens[f]})
    test_err = [abs(r["rel_err_%"]) for r in rows if r["role"] == "test"]
    out = {"best_gap_fraction_of_pitch": best_gap, "calibration_curve": cal, "pages": res,
           "test_mean_abs_rel_err_%": float(np.mean(test_err)), "test_max_abs_rel_err_%": float(np.max(test_err))}
    write_json(out, "v3_image_metrics.json")
    md = f"# V3 — Glyph-agnostic image measurements (gap = {best_gap} x line pitch, calibrated on {CALIBRATION})\n\n"
    md += md_table(rows, ["folio", "role", "image_lines", "ZL3b_lines", "image_words", "ZL3b_tokens", "rel_err_%"], {"rel_err_%": ".1f"})
    md += f"\n\nTest pages: mean |relative error| of word count vs ZL3b = {np.mean(test_err):.1f}% (max {np.max(test_err):.1f}%).\n"
    (RESULTS / "v3_image_metrics.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
    print((RESULTS / "v3_image_metrics.md").read_text())
