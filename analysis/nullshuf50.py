"""NULL-SHUF-50 (registration R7.1): the within-line shuffle control repeated with 50 seeds.

For seed i the TEST tokens of the unit are permuted inside every line (TRAIN too when the test fits a model: H12/P5,
H8b); P1-sel/P2-sel keep the marker chosen on the real TRAIN (R6.2). Every test is then run exactly as registered
(2 000 permutations; P5/H12 bootstrap 300) and only the p-value is kept.
Rule (R7.1): the control passes if at most 5 of the 50 seeds give p < 0.05.
"""
from __future__ import annotations

import numpy as np

from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h8b_backoff_lm as h8b
from analysis import s2_markers as mk
from analysis.banana_multi import MAX_FAILS
from analysis.controls import shuffle_within_lines
from analysis.corpus import Corpus
from analysis.s2_units import run_h12
from analysis.stats import N_PERM_SECONDARY, rng_for

N_SEEDS = 50
H4_GROUP = {"vms": "folio", "pooled": "folio", "ms": "line"}
H8B_GROUP = {"vms": "folio", "pooled": "page"}
# test name -> which statistic to compute (series-1 and series-2 names share one computation)
SHARED = {"H3-first": "P3-first", "H3-last": "P3-last", "H4": "P4", "H12a": "P5a", "H12b": "P5b"}


def markers(train: Corpus, tests: list[str]) -> dict[str, str | None]:
    out = {}
    for key in ("P1-sel", "P2-sel"):
        if key in tests:
            out[key] = mk.select(train, key[:2])["choice"]
    return out


def one_seed(train: Corpus, test: Corpus, kind: str, unit: str, tests: tuple[str, ...], marks: dict, i: int) -> dict:
    rng = rng_for(f"NULLSHUF50|{unit}|{i}")
    tr_s = shuffle_within_lines(train, rng, f"{train.name}+NS50-{i}")
    te_s = shuffle_within_lines(test, rng, f"{test.name}+NS50-{i}")
    need = {SHARED.get(t, t) for t in tests}
    res: dict = {}
    for hyp in ("H1a", "H1b", "H1c"):
        if hyp in need:
            res[hyp] = h1.run_spec(te_s, hyp, N_PERM_SECONDARY, f"NS50-{i}")["p"]
    for key in ("P1-sel", "P2-sel"):
        if key in need:
            g = marks.get(key)
            if g is None:
                res[key] = None
                continue
            try:
                res[key] = mk.evaluate(te_s, key[:2], mk.feature_for(key[:2], g), N_PERM_SECONDARY,
                                       rng_for(f"NS50|{key}|{unit}|{i}"))["p"]
            except ValueError:
                res[key] = None
    for which in ("first", "last"):
        if f"P3-{which}" in need:
            res[f"P3-{which}"] = h3.full_test(te_s, which, N_PERM_SECONDARY)["p"]
    if "P4" in need:
        res["P4"] = h4.permutation_test(h4.pairs(te_s, H4_GROUP[kind]), rng_for(f"NS50|P4|{unit}|{i}"),
                                        N_PERM_SECONDARY)["p"]
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        if key in need:
            res[key] = run_h12(tr_s, te_s, edge, kind, 300, lambda c: c)["p"]
    if "H8b" in need:
        res["H8b"] = h8b.run(tr_s, te_s, N_PERM_SECONDARY, H8B_GROUP[kind], n_boot=200)["p"]
    return {t: res.get(SHARED.get(t, t)) for t in tests}


def summarise(per_seed: list[dict]) -> dict:
    """A control passes only if every seed produced a p-value and at most MAX_FAILS of them are < 0.05."""
    out = {}
    for k in per_seed[0]:
        ps = [r[k] for r in per_seed if r[k] is not None]
        n_sig = sum(1 for p in ps if p < 0.05)
        out[k] = {"n_seeds": len(ps), "n_seeds_requested": len(per_seed), "n_p_below_0.05": n_sig,
                  "n_p_below_0.01": sum(1 for p in ps if p < 0.01),
                  "min_p": min(ps) if ps else None, "median_p": float(np.median(ps)) if ps else None,
                  "passes": bool(ps and len(ps) == len(per_seed) and n_sig <= MAX_FAILS), "p_values": ps}
    return out


def run(train: Corpus, test: Corpus, kind: str, unit: str, tests: list[str], pool=None,
        n_seeds: int = N_SEEDS) -> dict:
    marks = markers(train, tests)
    args = [(train, test, kind, unit, tuple(tests), marks, i) for i in range(n_seeds)]
    per_seed = pool.starmap(one_seed, args) if pool is not None else [one_seed(*a) for a in args]
    out = summarise(per_seed)
    for k, g in marks.items():
        out[k]["marker_code"] = g
    return out
