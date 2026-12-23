"""Series 25 feasibility study (exploratory, not registered, no hypothesis about VMS tested).

Question: can words be located on the Beinecke scans reliably enough to compare glyph shapes by position in the word
(word-initial / medial / final forms)? A positional-form test needs every word on a page matched to its token in the
transliteration. This script measures how often a simple image segmentation reproduces the transliteration's
line count and per-line word count on six text-heavy pages.

Method (fixed before looking at the result for any page):
  - scan in grey levels, ink mask by adaptive threshold (OpenCV, Gaussian, block 51, C 15), small specks removed;
  - text region: columns 12-92% and rows 3-97% of the page; line period = maximum of the autocorrelation of the
    horizontal ink profile (40-200 px); lines = peaks of the profile smoothed over a third of the period, at least
    0.7 periods apart (attempt 2; attempt 1 is described in the code);
  - per line band (half the median spacing above and below the peak): vertical ink profile, gaps of at least G pixels
    without ink separate words, G = 0.45 x the median line spacing;
  - detected lines are aligned to transliteration lines by a monotone alignment on word counts (attempt 3; the first
    version compared lines only when the line counts were equal, which never happened).
Scans: Beinecke MS 408 IIIF (collections.library.yale.edu), downloaded to a local directory and NOT committed.
Output: results/series25/feasibility.json.  Run: python -m tools.s25_feasibility /path/to/scans
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

from analysis.controls import vms
from analysis.paths import ROOT

PAGES = ("f58r", "f58v", "f103r", "f105r", "f107r", "f111r")
OUT = ROOT / "results" / "series25"


def ink_mask(path: Path) -> np.ndarray:
    g = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if g is None:
        raise FileNotFoundError(path)
    m = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 15)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= 12
    return keep[lab]


def lines_and_words(mask: np.ndarray) -> tuple[list[int], list[int], float]:
    H, W = mask.shape
    y0, y1, x0, x1 = int(0.03 * H), int(0.97 * H), int(0.12 * W), int(0.92 * W)
    reg = mask[y0:y1, x0:x1]
    prof = reg.sum(axis=1).astype(float)
    # attempt 2: the line period from the autocorrelation of the ink profile (attempt 1, local maxima of a profile
    # smoothed over 15 px, found 1.4-1.9x too many lines: ascenders and gallows make several maxima per line)
    x = prof - prof.mean()
    ac = np.correlate(x, x, mode="full")[len(x) - 1:]
    lo, hi = 40, 200
    period = int(lo + np.argmax(ac[lo:hi]))
    k = np.ones(max(3, period // 3)) / max(3, period // 3)
    sm = np.convolve(prof, k, mode="same")
    cand = [i for i in range(1, len(sm) - 1) if sm[i] >= sm[i - 1] and sm[i] > sm[i + 1] and sm[i] > 0.15 * sm.max()]
    if len(cand) < 3:
        raise ValueError("no text lines found")
    peaks: list[int] = []
    for i in sorted(cand, key=lambda i: -sm[i]):
        if all(abs(i - p) >= 0.7 * period for p in peaks):
            peaks.append(i)
    peaks.sort()
    spacing = float(np.median(np.diff(peaks)))
    gap = 0.45 * spacing
    counts = []
    for p in peaks:
        band = reg[max(0, int(p - spacing / 2)):int(p + spacing / 2), :]
        col = band.sum(axis=0) > 0
        xs = np.flatnonzero(col)
        if len(xs) == 0:
            counts.append(0)
            continue
        n, run = 1, 0
        for x in range(xs[0], xs[-1] + 1):
            if col[x]:
                if run >= gap:
                    n += 1
                run = 0
            else:
                run += 1
        counts.append(n)
    return [int(p + y0) for p in peaks], counts, spacing


SKIP = 3.0


def align(det: list[int], tl: list[int]) -> list[tuple[int, int]]:
    """Attempt 3: monotone alignment of detected lines to transliteration lines (both in reading order) minimising
    the sum of |word-count differences| plus SKIP for every detected or transliteration line left unmatched."""
    n, m = len(det), len(tl)
    D = np.full((n + 1, m + 1), np.inf)
    D[0, :] = SKIP * np.arange(m + 1)
    D[:, 0] = SKIP * np.arange(n + 1)
    B = np.zeros((n + 1, m + 1), dtype=int)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            opts = (D[i - 1, j - 1] + abs(det[i - 1] - tl[j - 1]), D[i - 1, j] + SKIP, D[i, j - 1] + SKIP)
            B[i, j] = int(np.argmin(opts))
            D[i, j] = opts[B[i, j]]
    pairs, i, j = [], n, m
    while i > 0 and j > 0:
        if B[i, j] == 0:
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif B[i, j] == 1:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m tools.s25_feasibility /path/to/scans")
    scans = Path(sys.argv[1])
    corpus = vms("all", "ZL3b-n.txt")
    out = {"what": "series-25 feasibility (exploratory, not registered)", "pages": {}}
    for page in PAGES:
        tl = [len(ln.tokens) for ln in corpus.lines if ln.doc == page]
        peaks, counts, spacing = lines_and_words(ink_mask(scans / f"{page}.jpg"))
        rec = {"transliteration_lines": len(tl), "detected_lines": len(peaks), "line_spacing_px": spacing}
        pairs = align(counts, tl)
        diff = [counts[i] - tl[j] for i, j in pairs]
        rec.update({"aligned_lines": len(pairs), "exact_word_count_lines": sum(d == 0 for d in diff),
                    "within_1_lines": sum(abs(d) <= 1 for d in diff),
                    "mean_abs_diff": float(np.mean(np.abs(diff))) if diff else None})
        out["pages"][page] = rec
        print(page, rec, flush=True)
    pv = list(out["pages"].values())
    n_tl = sum(v["transliteration_lines"] for v in pv)
    out["summary"] = {"transliteration_lines": n_tl, "aligned_lines": sum(v["aligned_lines"] for v in pv),
                      "share_tl_lines_exact_word_count": sum(v["exact_word_count_lines"] for v in pv) / n_tl,
                      "share_tl_lines_within_1": sum(v["within_1_lines"] for v in pv) / n_tl}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "feasibility.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out["summary"]))


if __name__ == "__main__":
    main()
