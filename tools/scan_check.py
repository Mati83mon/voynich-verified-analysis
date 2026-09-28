"""H0: do the line-initial and line-final glyphs that drive H1 exist on the vellum as transliterated in ZL3b?

Step 1  python -m tools.scan_check crops && python -m tools.scan_check strips
        Detects text lines on the Beinecke scans (data/scans/, see tools/fetch_scans.py) inside a manually
        fixed text box per page, writes numbered contact sheets of the left ends of the detected lines
        (results/scan_check/sheets/) and full-width strips of every text box with the detected line numbers
        drawn at both ends (results/scan_check/strips/). No transliteration is shown anywhere.
        python -m tools.scan_check calibrate  shows the shape of line-final m on TRAIN folio f108r.
Step 2  The reader writes results/scan_check/readings.tsv (folio, line, first glyph, last glyph, note) from the
        crops alone and commits it BEFORE step 3 (pre-registration H0).
Step 3  python -m tools.scan_check compare
        Aligns the readings with the ZL3b paragraph lines of the same folio and reports agreement on the
        binary features used by H1 (first glyph = y, first glyph in {p,t,k,f}, last glyph = m) and on the raw
        first / last glyph.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.corpus import UNK, load_ivtff  # noqa: E402
from analysis.paths import DATA, RESULTS, require, write_json  # noqa: E402

SCANS = DATA / "scans"
OUT = RESULTS / "scan_check"
CROPS = SCANS / "crops"            # per-line crops: working material, not versioned (data/scans is git-ignored)
EXTRA = SCANS / "extra"            # right-end sheets and whole-block images (superseded by the strips)
READINGS = OUT / "readings.tsv"
INK_RATIO = 0.78
GALLOWS = set("ptkf")
# text boxes as fractions of the page (x0, y0, x1, y1), read off 700-px overviews before any reading;
# a page may have several boxes (text interrupted by the drawing).
BOXES = {
    "f2v": [(0.215, 0.145, 0.890, 0.262), (0.215, 0.560, 0.890, 0.668)],
    "f26r": [(0.060, 0.090, 0.900, 0.312)],
    "f111r": [(0.115, 0.030, 0.915, 0.845)],
    "f113r": [(0.080, 0.035, 0.915, 0.895)],
}


def ink_mask(gray: np.ndarray) -> np.ndarray:
    bg = cv2.medianBlur(gray, 41)
    norm = gray.astype(float) / np.maximum(bg, 1)
    mask = ((norm < INK_RATIO) & (bg > 90)).astype(np.uint8)
    return cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def detect_lines(mask: np.ndarray, box) -> tuple[list[int], float]:
    x0, y0, x1, y1 = box
    # left 40 % of the box: lines are interrupted by drawings further right on herbal pages
    prof = mask[y0:y1, x0:x0 + int(0.4 * (x1 - x0))].sum(axis=1).astype(float)
    sm = uniform_filter1d(prof, 9)
    spec = np.abs(np.fft.rfft(sm - sm.mean()))
    freqs = np.fft.rfftfreq(len(sm))
    ok = (freqs > 1 / 110) & (freqs < 1 / 45)          # line pitch 45-110 px at full resolution
    pitch = 1 / freqs[ok][np.argmax(spec[ok])]
    peaks, _ = find_peaks(sm, distance=int(0.65 * pitch), prominence=0.15 * np.percentile(sm, 95))
    return [int(y0 + p) for p in peaks], float(pitch)


def page_slant(mask: np.ndarray, box, ys: list[int], pitch: float) -> float:
    """Global line slant (dy/dx) of the page: the slope that maximises the ink collected in bands of
    +-0.25 pitch along straight lines through all detected line centres (a one-parameter Hough search).
    Line centres come from the left 40 % of the box, so the lines are anchored at its middle (x_a)."""
    x0, _, x1, _ = box
    xa = x0 + int(0.2 * (x1 - x0))
    xs = np.arange(x0, x1, 6)
    cs = np.vstack([np.zeros((1, len(xs))), np.cumsum(mask[:, xs].astype(np.int64), axis=0)])
    half = max(2, int(0.25 * pitch))
    best, best_s = -1.0, 0.0
    for sl in np.linspace(-0.06, 0.06, 121):
        tot = 0.0
        for yc in ys:
            yy = np.clip((yc + sl * (xs - xa)).astype(int), half, mask.shape[0] - half - 1)
            tot += float((cs[yy + half, np.arange(len(xs))] - cs[yy - half, np.arange(len(xs))]).sum())
        if tot > best:
            best, best_s = tot, float(sl)
    return best_s


def line_extent(mask: np.ndarray, box, yc: int, pitch: float, slant: float) -> tuple[int, int, int]:
    """Leftmost ink column at the line's left end; rightmost ink column inside a band that follows the page
    slant from the left end; line centre y at that right end."""
    x0, _, x1, _ = box
    band = mask[max(0, yc - int(0.35 * pitch)): yc + int(0.35 * pitch), x0:x1]
    cols = uniform_filter1d(band.sum(axis=0).astype(float), 5)
    on = np.flatnonzero(cols >= 2.0)
    if on.size == 0:
        raise ValueError(f"no ink in the band at y={yc}")
    left = int(x0 + on[0])
    xa = x0 + int(0.2 * (x1 - x0))
    counts = np.zeros(x1 - x0)
    half = int(0.3 * pitch)
    for k, x in enumerate(range(x0, x1)):
        y = int(yc + slant * (x - xa))
        counts[k] = mask[max(0, y - half): y + half, x].sum()
    sm = uniform_filter1d(counts, 5)
    on = np.flatnonzero(sm >= 2.0)
    # walk right from the left end; a gap wider than 4 line pitches ends the line (a short paragraph-final
    # line must not pick up the neighbouring line's words further right)
    on = on[on >= left - x0]
    right = left
    if on.size:
        gaps = np.flatnonzero(np.diff(on) > 4 * pitch)
        stop = on[gaps[0]] if gaps.size else on[-1]
        right = int(x0 + stop)
    return left, right, int(yc + slant * (right - xa))


def make_crops() -> dict:
    CROPS.mkdir(parents=True, exist_ok=True)
    sheets = OUT / "sheets"
    sheets.mkdir(parents=True, exist_ok=True)
    EXTRA.mkdir(parents=True, exist_ok=True)
    index = {}
    for folio, boxes in BOXES.items():
        img = cv2.imread(str(require(SCANS / f"{folio}.jpg")))
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        mask = ink_mask(gray)
        h, w = gray.shape
        lines = []
        for bx in boxes:
            box = (int(bx[0] * w), int(bx[1] * h), int(bx[2] * w), int(bx[3] * h))
            ys, pitch = detect_lines(mask, box)
            slant = page_slant(mask, box, ys, pitch)
            for yc in ys:
                lx, rx, yr = line_extent(mask, box, yc, pitch, slant)
                lines.append((yc, lx, rx, yr, pitch))
        lines.sort()
        entries = []
        for k, (yc, lx, rx, yr, pitch) in enumerate(lines, 1):
            ya, yb = max(0, yc - int(0.8 * pitch)), min(h, yc + int(0.8 * pitch))
            left = img[ya:yb, max(0, lx - 30): lx + 360]
            ra, rb = max(0, yr - int(0.8 * pitch)), min(h, yr + int(0.8 * pitch))
            right = img[ra:rb, max(0, rx - 360): min(w, rx + 30)]
            cv2.imwrite(str(CROPS / f"{folio}_L{k:02d}_left.jpg"), left, [cv2.IMWRITE_JPEG_QUALITY, 90])
            cv2.imwrite(str(CROPS / f"{folio}_L{k:02d}_right.jpg"), right, [cv2.IMWRITE_JPEG_QUALITY, 90])
            entries.append({"line": k, "y_left": yc, "x_left": lx, "x_right": rx, "y_right": yr})
        index[folio] = {"lines_detected": len(entries), "lines": entries}
        _contact_sheets(folio, len(entries), sheets)
        # whole text blocks, left and right 55 % (for pages where drawings break the automatic line crops)
        for b, bx in enumerate(boxes, 1):
            x0, y0, x1, y1 = int(bx[0] * w), int(bx[1] * h), int(bx[2] * w), int(bx[3] * h)
            span = x1 - x0
            for side, (a, z) in (("left", (x0, x0 + int(0.55 * span))), ("right", (x1 - int(0.55 * span), x1))):
                blk = img[y0:y1, a:z]
                cv2.imwrite(str(EXTRA / f"{folio}_block{b}_{side}.jpg"), blk, [cv2.IMWRITE_JPEG_QUALITY, 85])
    write_json(index, OUT / "crops_index.json")
    return index


def _contact_sheets(folio: str, n: int, sheets: Path, per_sheet: int = 10) -> None:
    for side in ("left", "right"):
        for s in range(0, n, per_sheet):
            rows = []
            for k in range(s + 1, min(n, s + per_sheet) + 1):
                im = cv2.imread(str(CROPS / f"{folio}_L{k:02d}_{side}.jpg"))
                im = cv2.resize(im, (780, int(im.shape[0] * 780 / im.shape[1])))
                lab = np.full((im.shape[0], 90, 3), 255, np.uint8)
                cv2.putText(lab, f"{k:02d}", (8, im.shape[0] // 2 + 12), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 200), 2)
                rows.append(np.hstack([lab, im]))
                rows.append(np.full((6, 870, 3), 40, np.uint8))
            dest = sheets if side == "left" else EXTRA
            cv2.imwrite(str(dest / f"{folio}_{side}_{s // per_sheet + 1}.jpg"), np.vstack(rows),
                        [cv2.IMWRITE_JPEG_QUALITY, 62])


def make_strips(height: int = 460, overlap: int = 70) -> dict:
    """Full-width horizontal strips of each text box (the reading material for H0: first and last glyph of
    every line are read from these, in order, top to bottom). A y-ruler every 100 px is drawn in the left
    margin so that overlapping strips can be matched."""
    import json
    sheets = OUT / "strips"
    sheets.mkdir(parents=True, exist_ok=True)
    index = json.loads(require(OUT / "crops_index.json").read_text(encoding="utf-8"))
    out = {}
    for folio, boxes in BOXES.items():
        img = cv2.imread(str(require(SCANS / f"{folio}.jpg")))
        h, w = img.shape[:2]
        # detected line numbers: at the left end (ruler) and at the estimated right end of each line
        for e in index[folio]["lines"]:
            cv2.putText(img, f"{e['line']}", (max(0, e["x_left"] - 150), e["y_left"] + 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (200, 0, 0), 2)
            cv2.putText(img, f"{e['line']}", (min(w - 60, e["x_right"] + 25), e["y_right"] + 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (200, 0, 0), 2)
        names = []
        for b, bx in enumerate(boxes, 1):
            x0, y0, x1, y1 = int(bx[0] * w), int(bx[1] * h), int(bx[2] * w), int(bx[3] * h)
            y, s = y0, 1
            while y < y1:
                ya, yb = y, min(y1, y + height)
                strip = img[ya:yb, max(0, x0 - 160): min(w, x1 + 90)].copy()
                ruler = np.full((strip.shape[0], 110, 3), 255, np.uint8)
                for yy in range((ya // 100 + 1) * 100, yb, 100):
                    cv2.line(ruler, (70, yy - ya), (110, yy - ya), (0, 0, 200), 2)
                    cv2.putText(ruler, str(yy), (2, yy - ya + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 200), 1)
                name = f"{folio}_b{b}_s{s:02d}.jpg"
                cv2.imwrite(str(sheets / name), np.hstack([ruler, strip]), [cv2.IMWRITE_JPEG_QUALITY, 62])
                names.append(name)
                y += height - overlap
                s += 1
        out[folio] = names
    return out


def calibration_sheet(folio: str = "f108r", region=(0.55, 0.02, 0.95, 0.33)) -> dict:
    """Reader calibration on a TRAIN folio (never on an H0 folio): the right part of the top third of the page,
    saved next to the list of ZL3b line-final tokens of that folio, to learn the shape of line-final m
    (ZL3b lines 8 'qetam', 12 'alam', 17 'tedam' fall in this region)."""
    from analysis.split import load_split
    if folio not in load_split()["train"]:
        raise ValueError(f"{folio} is not a TRAIN folio")
    img = cv2.imread(str(require(SCANS / f"{folio}.jpg")))
    h, w = img.shape[:2]
    crop = img[int(region[1] * h):int(region[3] * h), int(region[0] * w):int(region[2] * w)]
    (OUT / "calibration").mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / "calibration" / f"{folio}_top_right.jpg"), crop, [cv2.IMWRITE_JPEG_QUALITY, 70])
    last = [ln.tokens[-1] for ln in load_ivtff("ZL3b-n.txt").lines if ln.doc == folio]
    (OUT / "calibration" / f"{folio}_ZL3b_line_final_tokens.txt").write_text(
        "\n".join(f"{k}\t{t}" for k, t in enumerate(last, 1)) + "\n", encoding="utf-8")
    return {"folio": folio, "lines": len(last), "m_final_lines": [k for k, t in enumerate(last, 1) if t.endswith("m")]}


# ------------------------------------------------------------------------------------------------
def read_readings(path: Path = READINGS) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    with open(require(path), encoding="utf-8") as fh:
        for row in csv.DictReader((l for l in fh if not l.startswith("#")), delimiter="\t"):
            out.setdefault(row["folio"], []).append(row)
    if not out:
        raise RuntimeError("no readings")
    return out


def zl_edges(folio: str) -> list[tuple[str, str]]:
    zl = load_ivtff("ZL3b-n.txt")
    rows = []
    for ln in zl.lines:
        if ln.doc != folio:
            continue
        f = ln.tokens[0]
        l_ = ln.tokens[-1]
        rows.append((f[0] if f != UNK else "?", l_[-1] if l_ != UNK else "?"))
    if not rows:
        raise RuntimeError(f"{folio} has no paragraph lines in ZL3b")
    return rows


def align(a: list[tuple[str, str]], b: list[tuple[str, str]]) -> list[tuple[int, int]]:
    """Global alignment of two sequences of (first glyph, last glyph) pairs (Needleman-Wunsch).
    Score: +1 per matching glyph (0-2 per pair), gap -1."""
    n, m = len(a), len(b)
    S = np.zeros((n + 1, m + 1))
    S[:, 0] = -np.arange(n + 1)
    S[0, :] = -np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = (a[i - 1][0] == b[j - 1][0]) + (a[i - 1][1] == b[j - 1][1])
            S[i, j] = max(S[i - 1, j - 1] + s, S[i - 1, j] - 1, S[i, j - 1] - 1)
    i, j, pairs = n, m, []
    while i > 0 and j > 0:
        s = (a[i - 1][0] == b[j - 1][0]) + (a[i - 1][1] == b[j - 1][1])
        if S[i, j] == S[i - 1, j - 1] + s:
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif S[i, j] == S[i - 1, j] - 1:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def agreement(pairs_glyphs: list[tuple[tuple[str, str], tuple[str, str]]]) -> dict:
    feats = {"first_is_y": lambda p: p[0] == "y", "first_is_gallows": lambda p: p[0] in GALLOWS,
             "last_is_m": lambda p: p[1] == "m"}
    out = {}
    for name, f in feats.items():
        idx = 0 if name.startswith("first") else 1
        usable = [(r, z) for r, z in pairs_glyphs if r[idx] not in ("?", "") and z[idx] != "?"]
        agree = sum(1 for r, z in usable if f(r) == f(z))
        both_pos = sum(1 for r, z in usable if f(r) and f(z))
        read_pos = sum(1 for r, z in usable if f(r))
        zl_pos = sum(1 for r, z in usable if f(z))
        out[name] = {"n": len(usable), "agreement": agree / len(usable) if usable else float("nan"),
                     "positives_reading": read_pos, "positives_ZL3b": zl_pos, "positives_both": both_pos}
    for idx, name in ((0, "first_glyph_exact"), (1, "last_glyph_exact")):
        usable = [(r, z) for r, z in pairs_glyphs if r[idx] not in ("?", "") and z[idx] != "?"]
        out[name] = {"n": len(usable),
                     "agreement": sum(1 for r, z in usable if r[idx] == z[idx]) / len(usable) if usable else float("nan")}
    return out


def compare() -> dict:
    readings = read_readings()
    res = {"per_folio": {}, "pooled": None}
    pooled = []
    for folio, rows in readings.items():
        rd = [(r["first"].strip(), r["last"].strip()) for r in sorted(rows, key=lambda r: int(r["line"]))]
        zl = zl_edges(folio)
        pairs = align(rd, zl)
        pg = [(rd[i], zl[j]) for i, j in pairs]
        pooled.extend(pg)
        res["per_folio"][folio] = {"lines_read": len(rd), "lines_ZL3b": len(zl), "aligned": len(pairs),
                                   "agreement": agreement(pg),
                                   "disagreements": [{"reading_line": i + 1, "ZL3b_line": j + 1, "reading": rd[i],
                                                      "ZL3b": zl[j]} for i, j in pairs if rd[i] != zl[j]]}
    res["pooled"] = agreement(pooled)
    feats = ("first_is_y", "first_is_gallows", "last_is_m")
    res["criterion_90pct_each_feature"] = all(res["pooled"][f]["agreement"] >= 0.90 for f in feats)
    write_json(res, OUT / "comparison.json")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("crops", "strips", "calibrate", "compare"):
        raise SystemExit("usage: python -m tools.scan_check crops|strips|calibrate|compare")
    if sys.argv[1] == "calibrate":
        print(calibration_sheet())
        raise SystemExit(0)
    if sys.argv[1] == "crops":
        r = make_crops()
        print({k: v["lines_detected"] for k, v in r.items()})
    elif sys.argv[1] == "strips":
        print({k: len(v) for k, v in make_strips().items()})
    else:
        print(compare()["pooled"])
