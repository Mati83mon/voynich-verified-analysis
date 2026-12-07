"""Series 11 (R15 part B, D3c): 1000-seed calibration of the negative controls and the calibration status rule.

NULL-SHUF and BANANA are the procedures of analysis.nullshuf50.one_seed and analysis.banana_multi.one_seed with new seed
families (S11-NS|..., S11-BAN|...), disjoint from MS-50, which served to design the rules. P5/H12 is computed once per
seed by analysis.s11_h12.run_unit, which returns the original p (identical to analysis.s2_units.run_h12) and the p of the
nested-LOO variant (P5a-N, P5b-N).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import beta

from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h8b_backoff_lm as h8b
from analysis import s11_h12 as H
from analysis import s11_p4b as S
from analysis import s2_markers as mk
from analysis.banana_multi import banana_pair
from analysis.controls import banana, shuffle_within_lines
from analysis.corpus import Corpus
from analysis.stats import N_PERM_SECONDARY, rng_for

N_SEEDS = 1000
N_BOOT_P5 = 300
P4B_VALIDITY_B = 100
VMS_TESTS = ("H1a", "H1b", "H1c", "H3-first", "H3-last", "H4", "H12a", "H12b", "P1-sel", "P2-sel", "P3-first",
             "P3-last", "P4", "P5a", "P5b", "H8b")
EXTRA = ("P5a-N", "P5b-N")
SHARED = {"H3-first": "P3-first", "H3-last": "P3-last", "H4": "P4", "H12a": "P5a", "H12b": "P5b"}
ORDER = {"LIBERALNA": 0, "NIEROZSTRZYGNIĘTA": 1, "POTWIERDZONA": 2}


def clopper_pearson(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    if n <= 0:
        raise ValueError("n must be positive")
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))
    return lo, hi


def status(k: int, n: int, alpha: float) -> dict:
    """R15 B3: POTWIERDZONA if the CP upper bound <= 2 alpha, LIBERALNA if the CP lower bound > alpha."""
    lo, hi = clopper_pearson(k, n)
    # R15 B3 lists the categories in this order; they overlap when alpha < lo and hi <= 2 alpha (rate significantly
    # above alpha but within the registered tolerance 2 alpha): first match wins, the overlap is flagged (R15 D1).
    st = "POTWIERDZONA" if hi <= 2 * alpha else "LIBERALNA" if lo > alpha else "NIEROZSTRZYGNIĘTA"
    return {"k": k, "n": n, "rate": k / n, "cp_lo": lo, "cp_hi": hi, "alpha": alpha, "status": st,
            "rate_significantly_above_alpha": bool(lo > alpha)}


def worst(*statuses: str) -> str:
    return min(statuses, key=lambda s: ORDER[s])


def summarise_p(pvals: list, n_requested: int) -> dict:
    ps = [p for p in pvals if p is not None]
    out = {"n_requested": n_requested, "n_with_p": len(ps), "n_undefined": n_requested - len(ps)}
    if not ps:
        out["levels"] = None
        return out
    out["levels"] = {str(a): status(sum(1 for p in ps if p < a), len(ps), a) for a in (0.05, 0.01)}
    out["min_p"], out["median_p"] = float(min(ps)), float(np.median(ps))
    return out


# ------------------------------------------------------------------------------------------------------------------
# VMS tests under the two controls
# ------------------------------------------------------------------------------------------------------------------
def _tests_on(tr: Corpus, te: Corpus, tag: str, marks: dict | None, select_on_train: bool) -> dict:
    res: dict = {}
    for hyp in ("H1a", "H1b", "H1c"):
        res[hyp] = h1.run_spec(te, hyp, N_PERM_SECONDARY, tag)["p"]
    for key in ("P1-sel", "P2-sel"):
        g = mk.select(tr, key[:2])["choice"] if select_on_train else marks.get(key)
        if g is None:
            res[key] = None
            continue
        try:
            res[key] = mk.evaluate(te, key[:2], mk.feature_for(key[:2], g), N_PERM_SECONDARY,
                                   rng_for(f"{tag}|{key}|{te.name}"))["p"]
        except ValueError:
            res[key] = None
    for which in ("first", "last"):
        res[f"P3-{which}"] = h3.full_test(te, which, N_PERM_SECONDARY)["p"]
    res["P4"] = h4.permutation_test(h4.pairs(te, "folio"), rng_for(f"{tag}|P4|{te.name}"), N_PERM_SECONDARY)["p"]
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        r = H.run_unit(tr, te, edge, "vms", N_BOOT_P5)
        res[key] = r["original"]["p"]
        res[f"{key}-N"] = r["nested"]["p"]
    res["H8b"] = h8b.run(tr, te, N_PERM_SECONDARY, "folio", n_boot=200)["p"]
    out = {t: res.get(SHARED.get(t, t)) for t in VMS_TESTS}
    out.update({k: res[k] for k in EXTRA})
    return out


def ns_seed(train: Corpus, test: Corpus, marks: dict, i: int) -> dict:
    rng = rng_for(f"S11-NS|VMS|{i}")
    tr_s = shuffle_within_lines(train, rng, f"{train.name}+S11NS-{i}")
    te_s = shuffle_within_lines(test, rng, f"{test.name}+S11NS-{i}")
    return _tests_on(tr_s, te_s, f"S11NS-{i}", marks, select_on_train=False)


def banana_seed(train: Corpus, test: Corpus, i: int) -> dict:
    btr, bte = banana_pair(train, test, rng_for(f"S11-BAN|VMS|{i}"))
    btr.name, bte.name = f"{train.name}|S11B{i}", f"{test.name}|S11B{i}"
    return _tests_on(btr, bte, f"S11B-{i}", None, select_on_train=True)


# ------------------------------------------------------------------------------------------------------------------
# P4b validity on 1000 seeds (R15 B2)
# ------------------------------------------------------------------------------------------------------------------
def p4b_validity_seed(corpus: Corpus, group_by: str, which: str, name: str, i: int) -> dict:
    tag = f"S11-P4b-{which}|{name}|{i}"
    rng = rng_for(tag)
    data = shuffle_within_lines(corpus, rng, f"{name}+{tag}") if which == "cal" else banana(corpus, rng, f"{name}+{tag}")
    rec = S.run(data, group_by, B=P4B_VALIDITY_B, unit=tag)
    out = {"i": i, "evaluated": rec["evaluated"], "p_delta": rec.get("p_delta"), "p_w": rec.get("p_w")}
    if rec["evaluated"]:
        out["reset"] = {m: S.decide(rec, m)["reset"] for m in S.METHODS}
    else:
        out["reset"] = {m: False for m in S.METHODS}
    return out


def p4b_validity_summary(rows: list[dict]) -> dict:
    n = len(rows)
    pd = [r["p_delta"] if r["evaluated"] else None for r in rows]
    out = {"n_seeds": n, "n_evaluated": sum(1 for r in rows if r["evaluated"]), "p_delta": summarise_p(pd, n),
           "false_reset": {m: status(sum(1 for r in rows if r["reset"][m]), n, 0.01) for m in S.METHODS}}
    return out


def test_status(summary: dict, test: str) -> dict:
    """Worst status over the two controls at alpha = 0.05 and 0.01 for one test."""
    out = {}
    for a in ("0.05", "0.01"):
        sts = []
        for ctrl in ("NULL-SHUF", "BANANA"):
            lv = summary[ctrl][test]["levels"]
            if lv is not None:
                sts.append(lv[a]["status"])
        out[a] = worst(*sts) if sts else None
    return out


def isfinite_or_none(x) -> bool:
    return x is not None and math.isfinite(x)


# ------------------------------------------------------------------------------------------------------------------
# series 6 variants (R15 D3c): P5 (original and nested) under NULL-SHUF and BANANA
# ------------------------------------------------------------------------------------------------------------------
S6_VARIANTS = ("HEB-L", "HEB-0", "ARA-AL", "ARA-0")


def s6_seed(variant: str, control: str, i: int) -> dict:
    from analysis import allograph_text as A
    tr, te = A.corpus(variant, "train"), A.corpus(variant, "test")
    if control == "NULL-SHUF":
        rng = rng_for(f"S11-R10-NS|{variant}|{i}")
        tr, te = (shuffle_within_lines(tr, rng, f"{tr.name}+S11NS-{i}"),
                  shuffle_within_lines(te, rng, f"{te.name}+S11NS-{i}"))
    elif control == "BANANA":
        tr0, te0 = tr, te
        tr, te = banana_pair(tr0, te0, rng_for(f"S11-R10-BAN|{variant}|{i}"))
        tr.name, te.name = f"{tr0.name}|S11B{i}", f"{te0.name}|S11B{i}"
    else:
        raise ValueError(control)
    out = {}
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        r = H.run_unit(tr, te, edge, "pooled", N_BOOT_P5, A.label)
        out[key], out[f"{key}-N"] = r["original"]["p"], r["nested"]["p"]
    return out
