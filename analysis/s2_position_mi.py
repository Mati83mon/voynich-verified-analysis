"""Series 2, P3: U statistic of series 1 (analysis.h3_position_glyph_mi) with the interval of R5.3.

Interval: 50% of the groups (folio/page for VMS and pooled corpora, line for single manuscripts) drawn without
replacement, U recomputed on the lines of the drawn groups; 2.5-97.5% quantiles. Inside each replicate the bias is
estimated from 50 within-line re-draws (200 for the point estimate, as in series 1).
"""
from __future__ import annotations

import numpy as np

from analysis import h3_position_glyph_mi as h3
from analysis.corpus import Corpus
from analysis.stats import N_PERM_SECONDARY, position_arrays

N_DEBIAS_INNER = 50


def half_interval(corpus: Corpus, which: str, unit: str, rng, n_rep: int) -> dict:
    pa = position_arrays(corpus, 3)
    lines = [ln for ln in corpus.lines if len(ln.tokens) >= 3]
    if len(lines) != pa.n_lines:
        raise RuntimeError("line bookkeeping mismatch")
    groups = np.array([ln.folio if unit == "page" else ln.line_id for ln in lines], dtype=object)
    uniq = np.unique(groups)
    k = max(2, int(np.ceil(0.5 * len(uniq))))
    us = []
    for _ in range(n_rep):
        pick = set(rng.choice(uniq, size=k, replace=False))
        idx = np.array([j for j, g in enumerate(groups) if g in pick])
        if len(idx) < 20:
            continue
        sub = h3._subset(pa, idx)
        us.append(h3.u_statistic(sub, h3._codes(sub, which), rng, N_DEBIAS_INNER)["U"])
    if not us:
        raise ValueError("no usable half-samples")
    us = np.array(us)
    return {"U_ci": (float(np.quantile(us, 0.025)), float(np.quantile(us, 0.975))), "n_rep_used": len(us),
            "unit": unit, "n_groups": int(len(uniq))}


def run(corpus: Corpus, which: str, unit: str, rng, n_rep: int, n_perm: int = N_PERM_SECONDARY) -> dict:
    out = h3.full_test(corpus, which, n_perm)
    out.update(half_interval(corpus, which, unit, rng, n_rep))
    return out
