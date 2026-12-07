"""Series 12 (R16 B3-B6, C): tuning of the decision-boundary scenarios and the validation of the frozen interval method N
on new seeds, with Monte Carlo error, truth-sensitivity and the operating characteristics of the reset criteria."""
from __future__ import annotations

import math

import numpy as np

from analysis import collocations as co
from analysis import p4b_reset as p4b
from analysis import s11_coverage as COV
from analysis import s11_p4b as S
from analysis import s12_core as C12
from analysis import s12_generators as G
from analysis.s11_calibration import clopper_pearson
from analysis.stats import rng_for

R_VAL = 1000
TRUTH_N = 20
TRUTH_B = 200
TUNE_STEPS = 8
TUNE_SAMPLES = 4
TUNE_B = 100
LAMBDA_A_RANGE = (0.0, 1.5)
TARGETS = {"HOM": {"R45": 0.45, "R50": 0.50, "R55": 0.55, "R65": 0.65, "R80": 0.80}, "HET": {"R50": 0.50, "R80": 0.80}}
BASE_SCEN = {"RESET": (1.0, 0.0), "PARTIAL": (1.0, 0.5), "NONE": (1.0, 1.0), "ZERO": (0.0, 0.0)}
METHODS = ("N", "Q")


def cells() -> list[tuple[str, str, str, str]]:
    """(generator, shuffle, scenario, size)."""
    out = []
    for sc in list(BASE_SCEN) + list(TARGETS["HOM"]):
        for sz in COV.SIZES:
            out.append(("HOM", "line", sc, sz))
    for sc in BASE_SCEN:
        for sz in COV.SIZES:
            out.append(("HOM", "strat", sc, sz))
    for sc in list(BASE_SCEN) + list(TARGETS["HET"]):
        for sz in COV.SIZES:
            out.append(("HET", "line", sc, sz))
    for sc in ("RESET", "NONE"):
        for sz in COV.SIZES:
            out.append(("MASK", "strat", sc, sz))
    return out


def cell_name(gen: str, sh: str, sc: str, sz: str) -> str:
    return f"{gen}|{sh}|{sc}|{sz}"


def lambdas(gen: str, sc: str, tuned: dict) -> tuple[float, float]:
    if sc in BASE_SCEN:
        return BASE_SCEN[sc]
    return 1.0, tuned[("HET" if gen in ("HET", "MASK") else "HOM")][sc]["lambda_a"]


# ------------------------------------------------------------------------------------------------------------------
def point_masked(pf: p4b.PairFrame, keep_w, keep_a, rng, B: int) -> dict:
    """Point estimate of P4b-S on the kept positions (first part of collocations.run_masked)."""
    obs = pf.pairs()
    mi_w, mi_a, n_w, n_a = p4b._mis(pf, obs, keep_w, keep_a)
    if n_a < p4b.MIN_ACROSS:
        return {"evaluated": False}
    nw, na = np.empty(B), np.empty(B)
    for b in range(B):
        nw[b], na[b], _, _ = p4b._mis(pf, pf.pairs(pf.shuffle_order_strat(rng)), keep_w, keep_a)
    aw, aa = mi_w - float(nw.mean()), mi_a - float(na.mean())
    return {"evaluated": True, "adj_w": aw, "adj_a": aa}


def estimate(gen: str, corpus, group: str, sh: str, unit: str, point_only: bool, B: int) -> dict:
    if gen == "MASK":
        pf = p4b.PairFrame(corpus, group, 2)
        ps = co.phrase_sets(corpus)
        m = co.removal_masks(corpus, pf, ps, "C2")
        rng = rng_for(unit + "|est")
        if point_only:
            return point_masked(pf, m["keep_w"], m["keep_a"], rng, B)
        r = S.run_masked(pf, m["keep_w"], m["keep_a"], rng, B=B)
        r["removed_within_share"] = float((~m["keep_w"]).sum() / max(1, m["keep_w"].size))
        return r
    return S.run(corpus, group, B=B, unit=unit, shuffle=sh, rng_name=unit + "|est", point_only=point_only)


class Generators:
    def __init__(self, train):
        self.hom = COV.Generator(train)
        self.het = G.HetGenerator(train)
        self.mask = G.HetGenerator(train, phrases=True)

    def get(self, gen: str):
        return {"HOM": self.hom, "HET": self.het, "MASK": self.mask}[gen]


def _truth_point(gens: Generators, gen: str, sh: str, template, size: str, lam_w: float, lam_a: float,
                 tag: str, n: int, B: int) -> dict:
    big = COV.replicate_template(template, COV.TRUTH_COPIES[size])
    est = []
    for i in range(n):
        name = f"{tag}|{i}"
        c = gens.get(gen).generate(big, lam_w, lam_a, rng_for(name), name)
        r = estimate(gen, c, COV.group_for(size), sh, name, True, B)
        if not r["evaluated"]:
            raise RuntimeError(f"truth sample not evaluated: {name}")
        est.append((r["adj_w"], r["adj_a"]))
    a = np.array(est)
    tw, ta = float(a[:, 0].mean()), float(a[:, 1].mean())
    sw, sa = float(a[:, 0].std(ddof=1)), float(a[:, 1].std(ddof=1))
    return {"adj_w": tw, "adj_a": ta, "delta": tw - ta, "rho": ta / tw if tw > 0 else None, "C": ta - 0.5 * tw,
            "se_adj_w": sw / math.sqrt(n), "se_adj_a": sa / math.sqrt(n),
            "se_C": float(np.std(a[:, 1] - 0.5 * a[:, 0], ddof=1)) / math.sqrt(n), "n_samples": n, "B": B}


def tune(gens: Generators, gen: str, template, target: float, label: str) -> dict:
    lo, hi = LAMBDA_A_RANGE
    path = []
    for step in range(TUNE_STEPS):
        mid = (lo + hi) / 2
        t = _truth_point(gens, gen, "line", template, "LARGE", 1.0, mid, f"S12-TUNE|{gen}|{label}|{step}",
                         TUNE_SAMPLES, TUNE_B)
        path.append({"lambda_a": mid, "rho": t["rho"]})
        if t["rho"] < target:
            lo = mid
        else:
            hi = mid
    best = min(path, key=lambda x: abs(x["rho"] - target))
    return {"target": target, "lambda_a": best["lambda_a"], "rho_at_lambda": best["rho"], "path": path}


def truth(gens: Generators, gen: str, sh: str, sc: str, sz: str, template, tuned: dict) -> dict:
    lw, la = lambdas(gen, sc, tuned)
    t = _truth_point(gens, gen, sh, template, sz, lw, la, f"S12-TRUTH|{cell_name(gen, sh, sc, sz)}", TRUTH_N, TRUTH_B)
    t.update({"lambda_w": lw, "lambda_a": la})
    return t


def one_rep(gens: Generators, gen: str, sh: str, sc: str, sz: str, template, tuned: dict, r: int) -> dict:
    lw, la = lambdas(gen, sc, tuned)
    cell = cell_name(gen, sh, sc, sz)
    name = f"S12-VAL|{cell}|{r}"
    c = gens.get(gen).generate(template, lw, la, rng_for(name), name)
    rec = estimate(gen, c, COV.group_for(sz), sh, name, False, 400)
    out = {"r": r, "evaluated": bool(rec.get("evaluated"))}
    if not out["evaluated"]:
        out["reason"] = rec.get("reason")
        return out
    out.update({k: rec[k] for k in ("adj_w", "adj_a", "delta", "rho", "p_w", "p_delta", "n_within", "n_across")})
    out["C"] = C12.c_point(rec)
    if "removed_within_share" in rec:
        out["removed_within_share"] = rec["removed_within_share"]
    out["methods"] = {}
    for m in METHODS:
        d = C12.decide(rec, m)
        out["methods"][m] = {"bounds": d["bounds"], "reset_R72": d["reset_R72"], "reset_ratio_free": d["reset_ratio_free"],
                             "reset_C": d["reset_C"]}
    return out


# ------------------------------------------------------------------------------------------------------------------
def _cov(ev: list[dict], m: str, q: str, t: float, side: str) -> dict:
    if side == "lower":
        hits = [x["methods"][m]["bounds"][q][0] <= t for x in ev]
    elif side == "upper":
        hits = [x["methods"][m]["bounds"][q][1] >= t for x in ev]
    else:
        hits = [x["methods"][m]["bounds"][q][0] <= t <= x["methods"][m]["bounds"][q][1] for x in ev]
    k, n = int(sum(hits)), len(hits)
    lo, hi = clopper_pearson(k, n)
    p = k / n
    return {"k": k, "n": n, "rate": p, "cp_lo": lo, "cp_hi": hi, "mc_se": C12.mc_se(p, n)}


def _rate(ev: list[dict], m: str, key: str) -> dict:
    k, n = sum(1 for x in ev if x["methods"][m][key]), len(ev)
    lo, hi = clopper_pearson(k, n)
    return {"k": k, "n": n, "rate": k / n, "cp_lo": lo, "cp_hi": hi}


def tolerance_status(c: dict) -> dict:
    tol = "SPEŁNIONA" if c["cp_lo"] >= 0.95 else "PRZEKROCZONA" if c["cp_hi"] < 0.95 else "NIEROZSTRZYGNIĘTA"
    return {"tolerance": tol, "nominal_undercoverage": bool(c["cp_hi"] < 0.975)}


def summarise_cell(reps: list[dict], tr: dict) -> dict:
    ev = [x for x in reps if x["evaluated"]]
    out = {"n": len(reps), "n_evaluated": len(ev), "truth": tr, "methods": {}}
    for m in METHODS:
        res = {"two_sided": {}, "one_sided": {}, "resets": {}}
        for q in C12.QUANTITIES_C:
            t = tr[q]
            if t is None or (q == "rho" and tr["lambda_w"] == 0):
                continue
            res["two_sided"][q] = _cov(ev, m, q, t, "two")
        res["one_sided"]["adj_w_lower"] = _cov(ev, m, "adj_w", tr["adj_w"], "lower")
        if tr["lambda_w"] > 0:
            res["one_sided"]["C_upper"] = _cov(ev, m, "C", tr["C"], "upper")
            if tr["rho"] is not None:
                res["one_sided"]["rho_upper"] = _cov(ev, m, "rho", tr["rho"], "upper")
        # truth sensitivity: one-sided decision bounds with the truth shifted by +-2 SE
        sens = {}
        for key, q, side, se in (("adj_w_lower", "adj_w", "lower", tr["se_adj_w"]), ("C_upper", "C", "upper", tr["se_C"])):
            if key not in res["one_sided"]:
                continue
            sens[key] = {sgn: _cov(ev, m, q, tr[q] + (2 * se if sgn == "+2SE" else -2 * se), side)["rate"]
                         for sgn in ("+2SE", "-2SE")}
            sens[key]["status_changes"] = any(
                tolerance_status(_cov(ev, m, q, tr[q] + d, side)) != tolerance_status(res["one_sided"][key])
                for d in (2 * se, -2 * se))
        res["truth_sensitivity"] = sens
        for key in ("reset_R72", "reset_ratio_free", "reset_C"):
            res["resets"][key] = _rate(ev, m, key)
        res["status"] = {k: tolerance_status(v) for k, v in res["one_sided"].items() if k in ("adj_w_lower", "C_upper")}
        out["methods"][m] = res
    return out


def family_status(summ: dict, family: str) -> dict:
    """R16 B6 for method N over the cells of one generator family."""
    rows = []
    for cell, c in summ.items():
        if not cell.startswith(family + "|"):
            continue
        n = c["methods"]["N"]
        for key, st in n["status"].items():
            sens = n["truth_sensitivity"].get(key, {})
            rows.append({"cell": cell, "bound": key, "rate": n["one_sided"][key]["rate"],
                         "cp": [n["one_sided"][key]["cp_lo"], n["one_sided"][key]["cp_hi"]], **st,
                         "truth_sensitive": bool(sens.get("status_changes"))})
    failed = [r for r in rows if r["tolerance"] == "PRZEKROCZONA"]
    under = [r for r in rows if r["nominal_undercoverage"]]
    unres = [r for r in rows if r["tolerance"] == "NIEROZSTRZYGNIĘTA"]
    sens = [r for r in rows if r["truth_sensitive"]]
    if failed:
        status = "NIEZWALIDOWANE"
    elif not under and not sens:
        status = "ZWALIDOWANE W BADANEJ RODZINIE"
    else:
        status = "CZĘŚCIOWO ZWALIDOWANE"
    return {"status": status, "n_bounds": len(rows), "failed": failed, "nominal_undercoverage": under,
            "tolerance_unresolved": unres, "truth_sensitive": sens}


def criterion_c_status(summ: dict) -> dict:
    """R16 C: false reset at true rho >= 0.5 (HOM and HET line cells NONE, R50, R55, R65, R80): CP upper <= 0.05."""
    rows = []
    for cell, c in summ.items():
        gen, sh, sc, sz = cell.split("|")
        if gen not in ("HOM", "HET") or sh != "line" or sc not in ("NONE", "R50", "R55", "R65", "R80"):
            continue
        r = c["methods"]["N"]["resets"]["reset_C"]
        rows.append({"cell": cell, "rho_true": c["truth"]["rho"], **r, "ok": bool(r["cp_hi"] <= 0.05)})
    return {"calibrated": all(r["ok"] for r in rows), "cells": rows}
