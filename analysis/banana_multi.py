"""BANANA-50 (registration R5.6): the BANANA negative control repeated with 50 seeds.

For seed i, TRAIN and TEST of a unit are both replaced by BANANA text (every token -> random glyph string of the
same length drawn from the glyph unigram distribution of TRAIN+TEST); the whole procedure is then repeated
(selection of the P1/P2 marker on BANANA-TRAIN, P5 and H8b models fitted on BANANA-TRAIN). Only p-values are kept.
Rule: the control passes if at most 5 of the 50 seeds give p < 0.05 (for a valid test P(>= 6 of 50) = 0.038).
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h8b_backoff_lm as h8b
from analysis import s2_markers as mk
from analysis.corpus import UNK, Corpus
from analysis.s2_units import run_h12
from analysis.stats import N_PERM_SECONDARY, rng_for

N_SEEDS = 50
MAX_FAILS = 5


def banana_pair(train: Corpus, test: Corpus, rng) -> tuple[Corpus, Corpus]:
    c = Counter(ch for corp in (train, test) for ln in corp.lines for t in ln.tokens if t != UNK for ch in t)
    glyphs = np.array(sorted(c))
    p = np.array([c[g] for g in glyphs], dtype=float)
    p /= p.sum()

    def conv(corp: Corpus, tag: str) -> Corpus:
        new = [tuple(UNK if t == UNK else "".join(glyphs[rng.choice(len(glyphs), size=len(t), p=p)])
                     for t in ln.tokens) for ln in corp.lines]
        return corp.with_tokens(new, f"{corp.name}+{tag}")
    return conv(train, "B-TRAIN"), conv(test, "B-TEST")


def one_seed(train: Corpus, test: Corpus, kind: str, i: int, h8_group: str, with_h1: bool) -> dict:
    rng = rng_for(f"BANANA50|{test.name}|{i}")
    btr, bte = banana_pair(train, test, rng)
    btr.name, bte.name = f"{train.name}|B{i}", f"{test.name}|B{i}"
    out: dict = {}
    if with_h1:
        for hyp in ("H1a", "H1b", "H1c"):
            out[hyp] = h1.run_spec(bte, hyp, N_PERM_SECONDARY, f"B50-{i}")["p"]
    for tname, key in (("P1", "P1-sel"), ("P2", "P2-sel")):
        sel = mk.select(btr, tname)
        if sel["choice"] is None:
            out[key] = None
            continue
        try:
            out[key] = mk.evaluate(bte, tname, mk.feature_for(tname, sel["choice"]), N_PERM_SECONDARY,
                                   rng_for(f"B50|{key}|{bte.name}"))["p"]
        except ValueError:
            out[key] = None
    for which in ("first", "last"):
        out[f"P3-{which}"] = h3.full_test(bte, which, N_PERM_SECONDARY)["p"]
    h4_group = "folio" if kind in ("vms", "pooled") else "line"
    pr = h4.pairs(bte, h4_group)
    out["P4"] = h4.permutation_test(pr, rng_for(f"B50|P4|{bte.name}"), N_PERM_SECONDARY)["p"]
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        out[key] = run_h12(btr, bte, edge, kind, 300, lambda c: c)["p"]
    out["H8b"] = h8b.run(btr, bte, N_PERM_SECONDARY, h8_group, n_boot=200)["p"]
    return out


def run(train: Corpus, test: Corpus, kind: str, h8_group: str, with_h1: bool, n_seeds: int = N_SEEDS,
        pool=None) -> dict:
    args = [(train, test, kind, i, h8_group, with_h1) for i in range(n_seeds)]
    res = pool.starmap(one_seed, args) if pool is not None else [one_seed(*a) for a in args]
    keys = res[0].keys()
    summary = {}
    for k in keys:
        ps = [r[k] for r in res if r[k] is not None]
        n_sig = sum(1 for p in ps if p < 0.05)
        summary[k] = {"n_seeds": len(ps), "n_p_below_0.05": n_sig, "n_p_below_0.01": sum(1 for p in ps if p < 0.01),
                      "min_p": min(ps) if ps else None, "median_p": float(np.median(ps)) if ps else None,
                      "passes": bool(ps and n_sig <= MAX_FAILS), "p_values": ps}
    return summary
