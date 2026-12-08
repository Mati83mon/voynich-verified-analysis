"""Series 13 (R17 A2, A5, C2): the eleven structural tests on any TRAIN/TEST pair, with the production budgets of series 12,
an effect-only variant for the leakage study, and the reduced production suite for the 5000-seed calibration."""
from __future__ import annotations

import numpy as np

from analysis import h1_position_enrichment as h1
from analysis import h11_section_lexicon as h11
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h8b_backoff_lm as h8b
from analysis import s12_cv_h12 as CV
from analysis import s2_markers as mk
from analysis.banana_multi import banana_pair
from analysis.controls import banana, shuffle_within_lines
from analysis.corpus import Corpus
from analysis.s2_units import THRESH
from analysis.stats import N_BOOT, N_PERM_PRIMARY, N_PERM_SECONDARY, holm, rng_for

TESTS = ("H1a", "H1b", "H1c", "P1-sel", "P2-sel", "P3-first", "P3-last", "H8b", "H11", "P5a", "P5b")
TRAIN_DEPENDENT = ("P1-sel", "P2-sel", "H8b", "H11", "P5a", "P5b")
PHENOMENA = {"E1": ("H1a", "H1b", "H1c", "P1-sel", "P2-sel"), "E2": ("P3-first", "P3-last"), "E3": ("P5a", "P5b"),
             "E4": ("H8b",), "E5": ("H11",)}
H8B_MAX_CONTROL_G = 0.007558978818602842      # results/series2/test/decisions.json, H8b max_control_G (series 2)
N_RANDOM_H11 = 1000
N_RANDOM_H11_LEAK = 100
PRODCAL_TESTS = ("H1a", "H1b", "H1c", "P1-sel", "P2-sel", "P3-first", "P3-last", "H8b", "P5a-CV", "P5b-CV")


def _undef(reason: str) -> dict:
    return {"undefined": reason, "criterion": None, "p": None}


def run_one(t: str, tr: Corpus, te: Corpus, tag: str, effect_only: bool = False, n_random: int = N_RANDOM_H11) -> dict:
    n_prim, n_sec = (0, 0) if effect_only else (N_PERM_PRIMARY, N_PERM_SECONDARY)
    if t in ("H1a", "H1b", "H1c"):
        r = h1.run_spec(te, t, max(n_prim, 1), tag)
        return {"effect": r["E"], "p": None if effect_only else r["p"], "criterion": bool(r["E"] >= h1.THRESHOLDS[t])}
    if t in ("P1-sel", "P2-sel"):
        g = mk.select(tr, t[:2])["choice"]
        if g is None:
            return _undef("no marker selected on TRAIN")
        try:
            r = mk.evaluate(te, t[:2], mk.feature_for(t[:2], g), max(n_prim, 1), rng_for(f"{tag}|{t}|{te.name}"))
        except ValueError as e:
            return _undef(str(e))
        return {"effect": r["E"], "p": None if effect_only else r["p"], "marker": g,
                "criterion": bool(r["E"] >= THRESH[t])}
    if t in ("P3-first", "P3-last"):
        r = h3.full_test(te, t.split("-")[1], max(n_sec, 1))
        return {"effect": r["U"], "p": None if effect_only else r["p"], "criterion": bool(r["U"] >= THRESH["P3"])}
    if t == "H8b":
        r = h8b.run(tr, te, max(n_prim, 1), "folio") if not effect_only else h8b.run(tr, te, 1, "folio", n_boot=1)
        crit = bool(r["G"] >= 0.05 and r["G_ci"][0] > 0 and r["G"] >= 2 * H8B_MAX_CONTROL_G) if not effect_only else None
        return {"effect": r["G"], "effect_ci": r["G_ci"] if not effect_only else None,
                "p": None if effect_only else r["p"], "criterion": crit}
    if t == "H11":
        try:
            r = h11.run(tr, te, n_random=n_random)
        except ValueError as e:
            return _undef(str(e))
        d = r["test_accuracy"] - r["test_random_mean"]
        return {"effect": d, "accuracy": r["test_accuracy"], "random_mean": r["test_random_mean"],
                "p": None if effect_only else r["p_vs_random"], "criterion": bool(d >= 0.10)}
    if t in ("P5a", "P5b"):
        try:
            r = CV.run_unit(tr, te, "F" if t == "P5a" else "L", "vms", 10 if effect_only else N_BOOT)
        except ValueError as e:
            return _undef(str(e))
        c = r["cv_result"]
        return {"effect": c["dLL"], "effect_ci": None if effect_only else c["dLL_ci"],
                "p": None if effect_only else c["p"],
                "criterion": None if effect_only else bool(c["dLL"] > 0 and c["dLL_ci"][0] > 0),
                "b_voc_cv": r["b_voc_cv"], "b_both_cv": r["b_both_cv"]}
    raise KeyError(t)


def run_all(tr: Corpus, te: Corpus, tag: str, tests=TESTS) -> dict:
    out = {t: run_one(t, tr, te, f"{tag}|{t}") for t in tests}
    p = {t: v["p"] for t, v in out.items() if v.get("p") is not None}
    adj = holm(p) if p else {}
    for t, v in out.items():
        v["p_holm"] = adj.get(t)
        v["criterion_and_holm"] = None if v.get("criterion") is None or v["p_holm"] is None else \
            bool(v["criterion"] and v["p_holm"] < 0.01)
    return out


def effects(tr: Corpus, te: Corpus, tag: str) -> dict:
    return {t: run_one(t, tr, te, f"{tag}|{t}", effect_only=True, n_random=N_RANDOM_H11_LEAK).get("effect")
            for t in TRAIN_DEPENDENT}


# ------------------------------------------------------------------------------------------------------------------
# A3: calibration on a given split
# ------------------------------------------------------------------------------------------------------------------
def cal_seed(tr: Corpus, te: Corpus, family: str, i: int) -> dict:
    tag = f"{family}|{i}"
    rng = rng_for(tag)
    if family.endswith("NS"):
        a, b = shuffle_within_lines(tr, rng, f"{tr.name}+{tag}"), shuffle_within_lines(te, rng, f"{te.name}+{tag}")
    else:
        a, b = banana_pair(tr, te, rng)
        a.name, b.name = f"{tr.name}|{tag}", f"{te.name}|{tag}"
    res = {t: run_one(t, a, b, f"{tag}|{t}") for t in TESTS}
    return {"i": i, **{t: v.get("p") for t, v in res.items()}}


# ------------------------------------------------------------------------------------------------------------------
# C2: 5000-seed production calibration on the 1912 split (same seed families and tags as series 12)
# ------------------------------------------------------------------------------------------------------------------
def _prod_suite(tr: Corpus, te: Corpus, tag: str, marks: dict | None, select_on_train: bool) -> dict:
    res: dict = {}
    for hyp in ("H1a", "H1b", "H1c"):
        res[hyp] = h1.run_spec(te, hyp, N_PERM_PRIMARY, tag)["p"]
    for key in ("P1-sel", "P2-sel"):
        g = mk.select(tr, key[:2])["choice"] if select_on_train else marks.get(key)
        if g is None:
            res[key] = None
            continue
        try:
            res[key] = mk.evaluate(te, key[:2], mk.feature_for(key[:2], g), N_PERM_PRIMARY,
                                   rng_for(f"{tag}|{key}|{te.name}"))["p"]
        except ValueError:
            res[key] = None
    for which in ("first", "last"):
        res[f"P3-{which}"] = h3.full_test(te, which, N_PERM_SECONDARY)["p"]
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        res[f"{key}-CV"] = CV.run_unit(tr, te, edge, "vms", N_BOOT)["cv_result"]["p"]
    res["H8b"] = h8b.run(tr, te, N_PERM_PRIMARY, "folio")["p"]
    return res


def prod_ns_seed(train: Corpus, test: Corpus, marks: dict, i: int) -> dict:
    """Identical shuffles and test tags to analysis.s12_calibration.prod_ns_seed (seeds 0-999 reproduce series 12)."""
    rng = rng_for(f"S12-PNS|VMS|{i}")
    tr_s = shuffle_within_lines(train, rng, f"{train.name}+S12PNS-{i}")
    te_s = shuffle_within_lines(test, rng, f"{test.name}+S12PNS-{i}")
    return {"i": i, **_prod_suite(tr_s, te_s, f"S12PNS-{i}", marks, False)}


def prod_banana_seed(train: Corpus, test: Corpus, i: int) -> dict:
    btr, bte = banana_pair(train, test, rng_for(f"S12-PBAN|VMS|{i}"))
    btr.name, bte.name = f"{train.name}|S12PB{i}", f"{test.name}|S12PB{i}"
    return {"i": i, **_prod_suite(btr, bte, f"S12PB-{i}", None, True)}


def h4_p(corpus: Corpus, n_perm: int = N_PERM_PRIMARY) -> float:
    """p of H4 exactly as analysis.h4_boundary_dependency.run (same rng stream up to the permutation test; the
    half-sample interval, drawn after it, is not needed for calibration)."""
    rng = rng_for(f"H4|{corpus.name}")
    pr = h4.pairs(corpus, "folio", False)
    h4.effect_sizes(pr, rng)
    return float(h4.permutation_test(pr, rng, n_perm)["p"])


def h4_seed(test: Corpus, family: str, i: int) -> dict:
    tag = f"{family}|{i}"
    rng = rng_for(tag)
    c = shuffle_within_lines(test, rng, f"{test.name}+{tag}") if family.endswith("NS") else \
        banana(test, rng, f"{test.name}+{tag}")
    return {"i": i, "H4": h4_p(c)}


def rate_summary(values: list, alpha: float = 0.01) -> dict:
    from analysis import s12_core as C12
    ps = [v for v in values if v is not None]
    if not ps:
        return {"n_with_p": 0, "levels": None}
    return {"n_with_p": len(ps), "n_undefined": len(values) - len(ps),
            "levels": {str(a): C12.axes(sum(1 for p in ps if p < a), len(ps), a) for a in (0.05, alpha)}}


def phenomena(rows: dict) -> dict:
    """rows: test -> label; returns phenomenon -> tests detected with ZWALIDOWANA (label exactly 'WYKRYTY')."""
    return {k: [t for t in ts if rows.get(t) == "WYKRYTY"] for k, ts in PHENOMENA.items()}


def mean_diff_ci(a: list[float], b: list[float], n_boot: int, rng: np.random.Generator) -> dict:
    a, b = np.asarray([x for x in a if x is not None], float), np.asarray([x for x in b if x is not None], float)
    d = float(a.mean() - b.mean())
    boots = np.array([rng.choice(a, a.size).mean() - rng.choice(b, b.size).mean() for _ in range(n_boot)])
    lo, hi = float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))
    verdict = "przeciek zawyża" if lo > 0 else "przeciek zaniża" if hi < 0 else "różnicy nie wykryto"
    return {"mean_page": float(a.mean()), "mean_bifolium": float(b.mean()), "diff": d, "ci": [lo, hi],
            "n_page": int(a.size), "n_bifolium": int(b.size), "verdict": verdict}
