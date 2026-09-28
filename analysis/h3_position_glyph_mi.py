"""H3: alphabet-free dependence between line position and the first / last glyph of a token.

For each line with >= 3 tokens a balanced triplet is taken: the first token (class F), the last
token (class L) and one uniformly chosen interior token (class I). U = debiased MI(class; glyph) / H(glyph),
where the bias is the mean MI after re-drawing the triplet from a within-line permutation.
Corpora are compared at an equal number of lines (subsampling).
"""
from __future__ import annotations

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import (N_DEBIAS, N_PERM_SECONDARY, entropy_bits, mutual_information, perm_p,
                            position_arrays, rng_for)


def _triplet_indices(pa, rng, shuffled: bool):
    n = pa.lengths
    m = len(n)
    if shuffled:
        f = rng.integers(0, n)
        l_ = rng.integers(0, n - 1)
        l_ = l_ + (l_ >= f)
    else:
        f = np.zeros(m, dtype=int)
        l_ = n - 1
    a, b = np.minimum(f, l_), np.maximum(f, l_)
    i = rng.integers(0, n - 2)
    i = i + (i >= a)
    i = i + (i >= b)
    return pa.starts + f, pa.starts + l_, pa.starts + i


def _codes(pa, which: str) -> np.ndarray:
    out = np.full(len(pa.tokens), -1, dtype=int)
    for k, t in enumerate(pa.tokens):
        if t != UNK:
            out[k] = ord(t[0] if which == "first" else t[-1])
    return out


def _mi_for(codes, fi, li, ii) -> tuple[float, float]:
    cls = np.concatenate([np.zeros(len(fi), int), np.ones(len(li), int), np.full(len(ii), 2)])
    g = np.concatenate([codes[fi], codes[li], codes[ii]])
    keep = g >= 0
    return mutual_information(cls[keep], g[keep]), entropy_bits(g[keep])


def u_statistic(pa, codes, rng, n_debias: int = N_DEBIAS) -> dict:
    fi, li, ii = _triplet_indices(pa, rng, shuffled=False)
    mi, h = _mi_for(codes, fi, li, ii)
    null = np.array([_mi_for(codes, *_triplet_indices(pa, rng, shuffled=True))[0] for _ in range(n_debias)])
    return {"mi_raw": mi, "bias": float(null.mean()), "mi_debiased": mi - float(null.mean()),
            "H_glyph": h, "U": (mi - float(null.mean())) / h if h > 0 else float("nan")}


def full_test(corpus: Corpus, which: str, n_perm: int = N_PERM_SECONDARY) -> dict:
    """U on all lines of the corpus plus a within-line permutation p-value (MI_obs vs MI_null)."""
    pa = position_arrays(corpus, 3)
    codes = _codes(pa, which)
    rng = rng_for(f"H3|full|{which}|{corpus.name}")
    fi, li, ii = _triplet_indices(pa, rng, shuffled=False)
    mi, h = _mi_for(codes, fi, li, ii)
    null = np.array([_mi_for(codes, *_triplet_indices(pa, rng, shuffled=True))[0] for _ in range(n_perm)])
    return {"corpus": corpus.name, "glyph": which, "lines": pa.n_lines, "mi_raw": mi,
            "mi_debiased": mi - float(null.mean()), "H_glyph": h,
            "U": (mi - float(null.mean())) / h if h > 0 else float("nan"),
            "p": perm_p(mi, null, "greater"), "n_perm": n_perm}


def subsampled(corpus: Corpus, which: str, n_lines: int, reps: int = 50, n_debias: int = N_DEBIAS) -> dict:
    pa_all = position_arrays(corpus, 3)
    if pa_all.n_lines < n_lines:
        raise ValueError(f"{corpus.name} has only {pa_all.n_lines} lines, need {n_lines}")
    rng = rng_for(f"H3|sub|{which}|{corpus.name}|{n_lines}")
    us = []
    for _ in range(reps):
        pick = np.sort(rng.choice(pa_all.n_lines, size=n_lines, replace=False))
        sub = _subset(pa_all, pick)
        us.append(u_statistic(sub, _codes(sub, which), rng, n_debias)["U"])
    us = np.array(us)
    return {"corpus": corpus.name, "glyph": which, "n_lines": n_lines, "reps": reps,
            "U_median": float(np.median(us)), "U_lo": float(np.quantile(us, 0.025)),
            "U_hi": float(np.quantile(us, 0.975))}


def _subset(pa, pick):
    from analysis.stats import PositionArrays
    toks, starts, lengths = [], [], []
    for j in pick:
        s, n = pa.starts[j], pa.lengths[j]
        starts.append(len(toks))
        lengths.append(n)
        toks.extend(pa.tokens[s:s + n])
    valid = np.array([0.0 if t == UNK else 1.0 for t in toks])
    return PositionArrays(toks, valid, np.array(starts), np.array(lengths), pa.line_folio[pick], pa.para_start[pick])
