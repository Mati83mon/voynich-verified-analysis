"""H1a-H1d, H2, H9: glyph enrichment at line-initial / line-final / paragraph-initial positions.

H1a  first glyph 'y' at F of lines that are not paragraph-initial, vs interior of the same lines
H1b  last glyph 'm' at L of all lines, vs interior
H1c  first glyph in {p,t,k,f} at F of paragraph-initial lines, vs interior of the same lines
H1d  exploratory profile over all glyphs + mean token length at positions 1, 2, interior (Vogt 2012)
Null model everywhere: tokens permuted within each line.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import (GALLOWS, N_PERM_SECONDARY, enrichment_test, holm, position_arrays, rng_for)

FEATURES = {
    "y_initial": lambda t: t[0] == "y",
    "m_final": lambda t: t[-1] == "m",
    "gallows_initial": lambda t: t[0] in GALLOWS,
}

SPECS = {
    # name: (feature, position, line population)
    "H1a": ("y_initial", "F", "non_para_start"),
    "H1b": ("m_final", "L", "all"),
    "H1c": ("gallows_initial", "F", "para_start"),
}

THRESHOLDS = {"H1a": 2.0, "H1b": 3.0, "H1c": 3.0}


def _population(corpus: Corpus, which: str):
    if which == "all":
        return position_arrays(corpus, 3)
    if which == "non_para_start":
        return position_arrays(corpus, 3, line_filter=lambda ln: not ln.para_start)
    if which == "para_start":
        return position_arrays(corpus, 3, line_filter=lambda ln: ln.para_start)
    raise ValueError(which)


def run_spec(corpus: Corpus, hyp: str, n_perm: int, tag: str) -> dict:
    feat, pos, pop = SPECS[hyp]
    pa = _population(corpus, pop)
    res = enrichment_test(pa, FEATURES[feat], pos, n_perm, rng_for(f"{hyp}|{tag}|{corpus.name}"))
    res.update({"hypothesis": hyp, "corpus": corpus.name, "feature": feat, "position": pos, "population": pop})
    return res


def profile(corpus: Corpus, n_perm: int = N_PERM_SECONDARY) -> dict:
    """H1d: every glyph as first glyph at F (non-paragraph-initial lines) and as last glyph at L."""
    out = {"first_at_F": {}, "last_at_L": {}}
    pa_f = _population(corpus, "non_para_start")
    pa_l = _population(corpus, "all")
    first = Counter(t[0] for t in pa_f.tokens if t != UNK)
    last = Counter(t[-1] for t in pa_l.tokens if t != UNK)
    for g in sorted(first):
        if first[g] >= 20:
            out["first_at_F"][g] = enrichment_test(pa_f, lambda t, g=g: t[0] == g, "F", n_perm,
                                                   rng_for(f"H1d|F|{g}|{corpus.name}"))
    for g in sorted(last):
        if last[g] >= 20:
            out["last_at_L"][g] = enrichment_test(pa_l, lambda t, g=g: t[-1] == g, "L", n_perm,
                                                  rng_for(f"H1d|L|{g}|{corpus.name}"))
    for key in ("first_at_F", "last_at_L"):
        adj = holm({g: v["p"] for g, v in out[key].items()})
        for g, v in out[key].items():
            v["p_holm"] = adj[g]
            # depletion p (two-sided view): enrichment below 1 is reported by E itself
    out["token_length"] = token_length_by_position(corpus)
    return out


def token_length_by_position(corpus: Corpus) -> dict:
    """Mean token length at position 1, 2, last and interior (lines >= 4 tokens, readable tokens only)."""
    acc = {"pos1": [], "pos2": [], "interior": [], "last": []}
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 4:
            continue
        for i, w in enumerate(t):
            if w == UNK:
                continue
            key = "pos1" if i == 0 else "pos2" if i == 1 else "last" if i == len(t) - 1 else "interior"
            acc[key].append(len(w))
    return {k: {"mean": float(np.mean(v)), "n": len(v)} for k, v in acc.items() if v}


def top_types(corpus: Corpus, hyp: str, k: int = 12) -> list[tuple[str, int]]:
    feat, pos, pop = SPECS[hyp]
    f = FEATURES[feat]
    c: Counter = Counter()
    for ln in corpus.lines:
        if len(ln.tokens) < 3:
            continue
        if pop == "non_para_start" and ln.para_start:
            continue
        if pop == "para_start" and not ln.para_start:
            continue
        t = ln.tokens[0] if pos == "F" else ln.tokens[-1]
        if t != UNK and f(t):
            c[t] += 1
    return c.most_common(k)
