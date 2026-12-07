"""Series 12 runner (registration R16, R16_SERIES12.md): closing the inference layer after the second external review.

    python -m analysis.run_series12 --stage regress    # new code reproduces the R15 decisions (must pass)
    python -m analysis.run_series12 --stage tune       # R16 B3: lambda_a of the decision-boundary scenarios
    python -m analysis.run_series12 --stage validate   # R16 B4-B6, C: frozen-N validation on new seeds
    python -m analysis.run_series12 --stage exclusion  # R16 E: coverage of the RR and dLL intervals
    python -m analysis.run_series12 --stage calibrate  # R16 D, H(ii): production budgets, calibration of D
    python -m analysis.run_series12 --stage apply      # R16 A, C, F, G, H(i) (needs committed tune/validate/
                                                       # exclusion/calibrate results)
    python -m analysis.run_series12 --stage report
    python -m analysis.run_series12 --all [--workers 2]

Gate: the commit that introduced R16_SERIES12.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from analysis import collocations as co  # noqa: E402
from analysis import diplomatic as D  # noqa: E402
from analysis import run_series8 as R8  # noqa: E402
from analysis import s11_coverage as COV  # noqa: E402
from analysis import s11_p4b as S  # noqa: E402
from analysis import s12_calibration as K2  # noqa: E402
from analysis import s12_core as C12  # noqa: E402
from analysis import s12_cv_h12 as CV  # noqa: E402
from analysis import s12_exclusion as EX  # noqa: E402
from analysis import s12_validate as V  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import N_BOOT, rng_for  # noqa: E402

PREREG = ROOT / "R16_SERIES12.md"
OUT = RESULTS / "series12"
CACHE = OUT / "cache"
S11 = RESULTS / "series11"
STAGES = ("regress", "tune", "validate", "exclusion", "calibrate", "apply", "report")
CHUNK_VAL = 50
CHUNK_SEEDS = 25


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series12.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def cache_path(sub: str, label: str):
    return CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")


def cached(sub: str, label: str, fn):
    p = cache_path(sub, label)
    if p.exists():
        return R8.load(p)
    res = fn()
    R8.dump(p, res)
    return res


def _pool_map(fn, jobs, workers: int):
    if workers <= 1 or len(jobs) <= 1:
        return [fn(j) for j in jobs]
    with mp.get_context("fork").Pool(workers) as pool:
        return list(pool.imap(fn, jobs, chunksize=1))


def _load(rel: str):
    return R8.load(ROOT / rel)


def _s11_records() -> dict:
    from analysis import run_series11 as R11
    return R11._p4b_records()


# ==================================================================================================================
def stage_regress(workers: int) -> dict:
    recs = _s11_records()
    ap11 = _load("results/series11/apply.json")["P4b"]["records"]
    bad = []
    for (src, key, label), rec in recs.items():
        if not rec.get("evaluated"):
            continue
        d12, d11 = C12.decide(rec, "N"), S.decide(rec, "N")
        same_b = all(list(map(float, d12["bounds"][q])) == list(map(float, d11["bounds"][q])) for q in S.QUANTITIES)
        if d12["reset_R72"] != d11["reset"] or d12["reset_ratio_free"] != d11["reset_ratio_free"] or not same_b:
            bad.append(f"{src}|{key}|{label}")
        if ap11[f"{src}|{key}|{label}"]["reset_M"] != d12["reset_R72"]:
            bad.append(f"apply11:{src}|{key}|{label}")
    from analysis.controls import vms
    h12_bad = []
    for e in ("F", "L"):
        r = cached("cv", f"s1__VMS__{e}", lambda e=e: CV.run(vms("train"), vms("test"), e))
        o = R8.load(S11 / "cache" / "h12" / f"s1__VMS__{e}.json")["original"]
        if not (S._close(r["original"]["dLL"], o["dLL"], 1e-12) and S._close(r["original"]["p"], o["p"], 1e-12)
                and all(S._close(a, b, 1e-12) for a, b in zip(r["original"]["dLL_ci"], o["dLL_ci"]))):
            h12_bad.append(e)
    cal11 = _load("results/series11/calibration.json")["vms_tests"]
    cnt_bad = []
    for ctrl in ("NULL-SHUF", "BANANA"):
        for t, v in cal11[ctrl].items():
            for a, lv in (v["levels"] or {}).items():
                ax = C12.axes(lv["k"], lv["n"], float(a))
                if (ax["cp_lo"], ax["cp_hi"]) != (lv["cp_lo"], lv["cp_hi"]):
                    cnt_bad.append(f"{ctrl}|{t}|{a}")
    out = {"p4b_records_checked": sum(1 for r in recs.values() if r.get("evaluated")), "p4b_mismatches": bad,
           "cv_original_path_mismatches": h12_bad, "cp_mismatches": cnt_bad,
           "passes": not bad and not h12_bad and not cnt_bad}
    R8.dump(OUT / "regression.json", out)
    log(f"regress: passes={out['passes']}")
    if not out["passes"]:
        raise RuntimeError("series-12 regression failed")
    return out


def require_regression() -> None:
    p = OUT / "regression.json"
    if not p.exists() or not R8.load(p)["passes"]:
        raise RuntimeError("the series-12 regression stage has not passed")


# ==================================================================================================================
_G = None


def _gens():
    global _G
    if _G is None:
        from analysis.controls import vms
        test = vms("test")
        _G = (V.Generators(vms("train")), {"LARGE": test, "SMALL": COV.small_template(test)})
    return _G


def _tune_job(spec):
    gen, label, target = spec
    gens, tpl = _gens()
    return (gen, label), cached("tune", f"{gen}|{label}", lambda: V.tune(gens, gen, tpl["LARGE"], target, label))


def stage_tune(workers: int) -> dict:
    require_regression()
    jobs = [(g, lab, t) for g, d in V.TARGETS.items() for lab, t in d.items()]
    res = dict(_pool_map(_tune_job, jobs, workers))
    out = {g: {lab: res[(g, lab)] for lab in d} for g, d in V.TARGETS.items()}
    R8.dump(OUT / "tune.json", out)
    log("tune: " + ", ".join(f"{g}|{lab} lambda_a={v['lambda_a']:.4f} rho={v['rho_at_lambda']:.3f}"
                             for g, d in out.items() for lab, v in d.items()))
    return out


def _truth_job(spec):
    gen, sh, sc, sz = spec
    gens, tpl = _gens()
    tuned = R8.load(OUT / "tune.json")
    cell = V.cell_name(gen, sh, sc, sz)
    return cell, cached("truth", cell, lambda: V.truth(gens, gen, sh, sc, sz, tpl[sz], tuned))


def _val_job(spec):
    gen, sh, sc, sz, start = spec
    gens, tpl = _gens()
    tuned = R8.load(OUT / "tune.json")
    cell = V.cell_name(gen, sh, sc, sz)
    return cell, cached("val", f"{cell}|{start}", lambda: [
        V.one_rep(gens, gen, sh, sc, sz, tpl[sz], tuned, r) for r in range(start, min(V.R_VAL, start + CHUNK_VAL))])


def stage_validate(workers: int) -> dict:
    require_regression()
    require_committed("results/series12/tune.json", "tuning results")
    cells = V.cells()
    truths = dict(_pool_map(_truth_job, cells, workers))
    log("validate: truth done")
    jobs = [(*c, s) for c in cells for s in range(0, V.R_VAL, CHUNK_VAL)]
    by: dict[str, list] = {}
    for cell, reps in _pool_map(_val_job, jobs, workers):
        by.setdefault(cell, []).extend(reps)
    summ = {V.cell_name(*c): V.summarise_cell(sorted(by[V.cell_name(*c)], key=lambda x: x["r"]), truths[V.cell_name(*c)])
            for c in cells}
    out = {"cells": summ, "families": {f: V.family_status(summ, f) for f in ("HOM", "HET", "MASK")},
           "criterion_C": V.criterion_c_status(summ), "method": "N (frozen in series 11)", "R": V.R_VAL}
    R8.dump(OUT / "validate.json", out)
    log("validate: " + "; ".join(f"{f}: {v['status']}" for f, v in out["families"].items())
        + f"; criterion C calibrated: {out['criterion_C']['calibrated']}")
    return out


# ==================================================================================================================
def _rr_job(spec):
    rr, sigma = spec
    from analysis import h5_prefixation as h5
    from analysis.controls import vms
    def run():
        des = EX.rr_design(vms("test"), h5.interior_vocabulary(vms("train")))
        if rr * des["rate_B"] >= 1:      # R16 D2: a rate above 1 cannot be simulated; recorded, not dropped silently
            return {"label": f"RR={rr}, sigma={sigma}", "truth": rr, "infeasible": True, "status": "NIEWYKONALNY",
                    "reason": f"RR x rate_B = {rr} x {des['rate_B']:.4f} >= 1",
                    "design": {"rate_B": des["rate_B"], "n_folios": des["n_folios"]}}
        r = EX.rr_sim(des, rr, sigma)
        r["status"] = EX.status(r)
        r["design"] = {"rate_B": des["rate_B"], "n_folios": des["n_folios"], "n_A": int(des["n_A_f"].sum()),
                       "n_B": int(des["n_B_f"].sum())}
        return r
    return f"RR|{rr}|{sigma}", cached("excl", f"RR|{rr}|{sigma}", run)


LL_SOURCES = {"VMS-P5a": "s1__VMS__F", "HEB-L-P5a": "s6__HEB-L__F", "ARA-AL-P5a": "s6__ARA-AL__F"}


def _ll_job(spec):
    src, mu = spec
    def run():
        tok = R8.load(S11 / "cache" / "h12" / f"{LL_SOURCES[src]}.json")["tokens"]
        des = EX.ll_design(tok)
        thr = mu if mu in (0.188, 0.300) else None
        r = EX.ll_sim(des, mu, src, thr)
        r["status"] = EX.status(r)
        return r
    return f"LL|{src}|{mu}", cached("excl", f"LL|{src}|{mu}", run)


def stage_exclusion(workers: int) -> dict:
    require_regression()
    rr = dict(_pool_map(_rr_job, [(r, s) for r in EX.RR_SCEN for s in EX.SIGMAS], workers))
    ll = dict(_pool_map(_ll_job, [(s, m) for s in LL_SOURCES for m in EX.MU_SCEN], workers))
    fam = {}
    for name, d in (("RR", rr), ("LL", ll)):
        sts = [v["status"] for v in d.values() if v["status"] != "NIEWYKONALNY"]
        fam[name] = ("NIEZWALIDOWANE" if "NIEZWALIDOWANE" in sts else
                     "ZWALIDOWANE W BADANEJ RODZINIE" if all(s == "ZWALIDOWANE" for s in sts) else "CZĘŚCIOWO ZWALIDOWANE")
    out = {"RR": rr, "LL": ll, "families": fam}
    R8.dump(OUT / "exclusion.json", out)
    log(f"exclusion: {fam}")
    return out


# ==================================================================================================================
_VMS = None


def _vms_pair():
    global _VMS
    if _VMS is None:
        from analysis import nullshuf50 as ns
        from analysis.controls import vms
        tr, te = vms("train"), vms("test")
        _VMS = (tr, te, ns.markers(tr, ["P1-sel", "P2-sel"]))
    return _VMS


def _pns_job(start):
    tr, te, marks = _vms_pair()
    return cached("pns", f"VMS|{start}", lambda: [K2.prod_ns_seed(tr, te, marks, i)
                                                  for i in range(start, min(K2.N_SEEDS, start + CHUNK_SEEDS))])


def _pban_job(start):
    tr, te, _ = _vms_pair()
    return cached("pban", f"VMS|{start}", lambda: [K2.prod_banana_seed(tr, te, i)
                                                   for i in range(start, min(K2.N_SEEDS, start + CHUNK_SEEDS))])


def _plat_job(spec):
    which, start = spec
    return cached("plat", f"{which}|{start}", lambda: [K2.prod_p4b_lat_seed(D.corpus("LAT-DIPL", "test"), which, i)
                                                       for i in range(start, min(K2.N_SEEDS, start + CHUNK_SEEDS))])


def _dcal_job(spec):
    script, edge, start = spec
    return cached("dcal", f"{script}|{edge}|{start}",
                  lambda: [K2.d_cal_seed(script, edge, i) for i in range(start, min(K2.N_SEEDS, start + CHUNK_SEEDS))])


def _prod_summary(rows: list[dict]) -> dict:
    out = {t: C12.summarise_p([r[t] for r in rows], len(rows)) for t in K2.PROD_TESTS}
    out["P4b_p_delta"] = C12.summarise_p([r["P4b_p_delta"] for r in rows], len(rows))
    for m in ("Q", "N"):
        for crit in ("R72", "C"):
            key = f"P4b_reset_{crit}_{m}"
            out[key] = K2.rate_status(rows, key)
    return out


def stage_calibrate(workers: int) -> dict:
    require_regression()
    starts = list(range(0, K2.N_SEEDS, CHUNK_SEEDS))
    pns = [r for ch in _pool_map(_pns_job, starts, workers) for r in ch]
    log("calibrate: production NULL-SHUF done")
    pban = [r for ch in _pool_map(_pban_job, starts, workers) for r in ch]
    log("calibrate: production BANANA done")
    prod = {"NULL-SHUF": _prod_summary(pns), "BANANA": _prod_summary(pban)}
    strength = {}
    for t in list(K2.PROD_TESTS) + ["P4b_p_delta"]:
        lv = [prod[c][t]["levels"]["0.01"]["strength"] for c in ("NULL-SHUF", "BANANA") if prod[c][t]["levels"]]
        strength[t] = C12.worst_strength(*lv) if lv else None
    for m in ("Q", "N"):
        for crit in ("R72", "C"):
            key = f"P4b_reset_{crit}_{m}"
            strength[key] = C12.worst_strength(prod["NULL-SHUF"][key]["strength"], prod["BANANA"][key]["strength"])
    prod["strength_0.01"] = strength
    lat = {}
    for which in ("cal", "banana"):
        rows = [r for ch in _pool_map(_plat_job, [(which, s) for s in starts], workers) for r in ch]
        lat[which] = {"p_delta": C12.summarise_p([r["p_delta"] if r["evaluated"] else None for r in rows], len(rows)),
                      **{f"reset_{c}_{m}": K2.rate_status(rows, f"reset_{c}_{m}") for c in ("R72", "C") for m in ("Q", "N")}}
    log("calibrate: LAT-DIPL production P4b done")
    dcal = {}
    for script in ("HEB", "ARA"):
        for edge in ("F", "L"):
            rows = [r for ch in _pool_map(_dcal_job, [(script, edge, s) for s in starts], workers) for r in ch]
            dcal[f"{script}|{edge}"] = {"p_boot": C12.summarise_p([r["p_boot"] for r in rows], len(rows)),
                                        "p_rand": C12.summarise_p([r["p_rand"] for r in rows], len(rows))}
    log("calibrate: D calibration done")
    out = {"n_seeds": K2.N_SEEDS, "production_VMS": prod, "production_LAT_P4b": lat, "D_calibration": dcal}
    R8.dump(OUT / "calibration.json", out)
    return out


# ==================================================================================================================
def apply_reset(recs: dict) -> dict:
    from analysis import exploratory_s3 as X3
    from analysis import p4b_reset as p4b
    from analysis.run_series2 import REF_ALL_POOLED
    from analysis.run_series3 import _corpus
    rows, changes = {}, []
    n = {"R72_N": 0, "C_N": 0}
    for (src, key, label), rec in recs.items():
        if not rec.get("evaluated"):
            continue
        d = C12.decide(rec, "N")
        rows[f"{src}|{key}|{label}"] = {"reset_R72_N": d["reset_R72"], "reset_C_N": d["reset_C"], "C": d["C"],
                                        "C_bounds": d["bounds"]["C"], "delta_bounds": d["bounds"]["delta"],
                                        "adj_w_bounds": d["bounds"]["adj_w"]}
        n["R72_N"] += d["reset_R72"]
        n["C_N"] += d["reset_C"]
        if d["reset_R72"] != d["reset_C"]:
            changes.append({"src": src, "key": key, "part": label, "reset_R72_N": d["reset_R72"], "reset_C_N": d["reset_C"],
                            "rho": rec["rho"], "C": d["C"], "C_upper": d["bounds"]["C"][1]})
    test = {k: v for (src, k, lab), v in recs.items() if src == "s3-test"}
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    elig = [m for m in ms_all if D.eligible(m)]
    ev = [m for m in elig if test[f"{m}|2"]["evaluated"]]
    p4m = {m: dict(S.strip_reps(test[f"{m}|2"]), reset=C12.decide(test[f"{m}|2"], "N")["reset_C"]) for m in ev}
    high = _load("results/series3/exploratory/E8c_high_resolution_p.json")
    computed = {}
    for m in ev:
        if p4m[m]["reset"] and f"{m}|line" not in high:
            c, grp = _corpus("ms", m, "test")
            computed[f"{m}|line"] = cached("e8c", m, lambda c=c, grp=grp, m=m: p4b.perm_p(
                c, grp, X3.B_HIGH, rng_for(f"E8c|{m}|line"), "line"))
    holm = X3._holm(p4m, {**high, **computed}, "line", ev)
    vms_c = C12.decide(test["VMS|2"], "N")["reset_C"]
    resets = [m for m in ev if p4m[m]["reset"]]
    units2 = _load("results/series2/test/units.json")
    refs = {"REF-LAT": [m for m in D.members("LAT-DIPL") if m in units2] + ["LAT-DIPL"],
            "REF-ALL": [m for m in D.members("ALL-DIPL") if m in units2] + list(REF_ALL_POOLED)}
    r54 = {k: [u for u in us if f"{u}|2" in test and test[f"{u}|2"].get("evaluated")
               and C12.decide(test[f"{u}|2"], "N")["reset_C"]] for k, us in refs.items()}
    vms_rec = rows["s3-test|VMS|2|"]
    return {"n_records": len(rows), "n_reset_R72_N": n["R72_N"], "n_reset_C_N": n["C_N"], "changes": changes,
            "VMS": {"reset_C": vms_c, **vms_rec}, "answer_0_of_N_C": {
                "n_evaluated": len(ev), "reset_units": resets, "holm": holm, "E8c_computed": sorted(computed),
                "verdict": ("upada: VMS nie spełnia kryterium" if not vms_c else
                            "nie utrzymuje się" if resets else "utrzymuje się")},
            "R5.4_reference_units_reset_C": r54, "records": rows}


def _ncm_draws(name: str, part: str, v: str) -> dict:
    """R16 F: NC-M removal matched on (left length, right length, position in line, last glyph of the left token)."""
    from analysis import run_series5 as R5
    c, pf, _ = R5._frame(name, part)
    ps = co.phrase_sets(c)
    m = co.removal_masks(c, pf, ps, v)
    mw, _ = co.usable_masks(pf)
    removed = mw & ~m["keep_w"]
    L = lambda n: min(n, 5)  # noqa: E731
    toks = [t for ln in c.lines for t in ln.tokens]
    pos = np.zeros(pf.w_left.size, dtype=int)
    last_in_line = pf.line_of[pf.w_right] != pf.line_of[np.minimum(pf.w_right + 1, pf.line_of.size - 1)]
    last_in_line |= pf.w_right == pf.line_of.size - 1
    first_in_line = np.r_[True, pf.line_of[1:] != pf.line_of[:-1]][pf.w_left]
    pos[first_in_line] = 0
    pos[~first_in_line & ~last_in_line] = 1
    pos[last_in_line & ~first_in_line] = 2
    cell = np.array([f"{L(len(toks[a]))}|{L(len(toks[b]))}|{p}|{toks[a][-1]}"
                     for a, b, p in zip(pf.w_left, pf.w_right, pos)], dtype=object)
    need = {}
    for cc in cell[removed]:
        need[cc] = need.get(cc, 0) + 1
    draws, short = [], []
    for i in range(100):
        rng = rng_for(f"S12-NCM|{name}:{part}|{v}|{i}")
        keep = np.ones(pf.w_left.size, dtype=bool)
        sh = 0
        for cc, k in need.items():
            cand = np.flatnonzero(mw & m["keep_w"] & (cell == cc))
            if cand.size < k:
                sh += k - cand.size
                pick = cand
            else:
                pick = rng.choice(cand, size=k, replace=False)
            keep[pick] = False
        short.append(sh / max(1, int(removed.sum())))
        alla = np.ones(pf.a_left.size, dtype=bool)
        r = S.run_masked(pf, keep, alla, rng, B=100, n_half=50, b_inner=10)
        draws.append({k: r.get(k) for k in ("evaluated", "adj_w", "adj_a", "delta", "rho", "p_w", "p_delta", "reset")})
    return {"draws": draws, "mean_shortfall_share": float(np.mean(short)), "n_removed": int(removed.sum()),
            "n_cells": len(need)}


def apply_series5(recs: dict) -> dict:
    from analysis import run_series5 as R5
    ctrl = _load("results/series5/controls.json")
    out = {}
    for unitkey in sorted(_load("results/series5/removal.json")):
        stored = _load("results/series5/removal.json")[unitkey]
        full = recs[("s5", unitkey, "full")]
        full_c = C12.decide(full, "N")["reset_C"] if full.get("evaluated") else False
        out[unitkey] = {}
        for v in R5.VARIANTS:
            after = recs[("s5", unitkey, v)]
            after_c = C12.decide(after, "N")["reset_C"] if after.get("evaluated") else False
            share = stored["variants"][v]["removed_within_share"]
            name, part = unitkey.split("|")
            spec = {}
            sources = {"NCR": ctrl.get(f"{unitkey}|{v}|NCR"), "NCF": ctrl.get(f"{unitkey}|{v}|NCF")}
            if name in ("deu-ref-F002", "deu-ref-F281") and part == "test":
                sources["NCM"] = cached("ncm", f"{unitkey}|{v}", lambda n=name, p=part, vv=v: _ncm_draws(n, p, vv))
            for c, src in sources.items():
                draws = [d for d in (src or {}).get("draws", []) if d.get("evaluated")]
                if not draws or not after.get("evaluated"):
                    spec[c] = {"evaluated": False}
                    continue
                q05_d = float(np.quantile([d["delta"] for d in draws], 0.05))
                q05_w = float(np.quantile([d["adj_w"] for d in draws], 0.05))
                s = {"evaluated": True, "n_draws": len(draws), "delta_q05": q05_d, "adj_w_q05": q05_w,
                     "specific": bool(after["delta"] < q05_d and after["adj_w"] < q05_w)}
                if c in ("NCF", "NCM"):
                    s["mean_shortfall_share"] = src["mean_shortfall_share"]
                    s["assessed"] = bool(src["mean_shortfall_share"] <= 0.10)
                spec[c] = s
            cls = co.decide({"evaluated": bool(full.get("evaluated")), "reset": full_c}, {"reset": after_c}, share,
                            spec["NCR"], spec["NCF"])
            out[unitkey][v] = {"class_R16": cls, "reset_full_C": full_c, "reset_after_C": after_c,
                               "removed_within_share": share, "specificity": spec,
                               "NCM_specific": spec.get("NCM", {}).get("specific")}
    test_dec = {k.split("|")[0]: {v: out[k][v]["class_R16"] for v in R5.VARIANTS} for k in out if k.endswith("|test")}
    return {"per_unit": out, "answer_R16": co.answer(test_dec)}


def _cv_job(spec):
    kind, name, edge = spec
    from analysis import allograph_text as A
    from analysis.controls import vms
    from analysis.s2_units import _params

    def run():
        if kind == "s1":
            return CV.run(vms("train"), vms("test"), edge)
        if kind == "s6":
            return CV.run_unit(A.corpus(name, "train"), A.corpus(name, "test"), edge, "pooled", N_BOOT)
        from analysis.run_series2 import POOLED
        k = "vms" if name == "VMS" else "pooled" if name in POOLED else "ms"
        tr = vms("train") if k == "vms" else D.corpus(name, "train") if k == "pooled" else D.ms_corpus(name, "train")
        te = vms("test") if k == "vms" else D.corpus(name, "test") if k == "pooled" else D.ms_corpus(name, "test")
        return CV.run_unit(tr, te, edge, k, _params(k)["n_boot"])
    r = cached("cv", f"{kind}__{name}__{edge}", run)
    return f"{kind}|{name}|{edge}", {k: r[k] for k in ("original", "cv_result", "b_voc", "b_both", "b_voc_cv",
                                                        "b_both_cv", "n_test_edge", "cv")}


def apply_h12(workers: int) -> dict:
    units2 = sorted(k for k, v in _load("results/series2/test/units.json").items()
                    if "undefined" not in v["tests"].get("P5a", {"undefined": 1}) or
                    "undefined" not in v["tests"].get("P5b", {"undefined": 1}))
    jobs = ([("s1", "VMS", e) for e in ("F", "L")] +
            [("s6", v, e) for v in ("HEB-L", "HEB-AL", "HEB-0", "ARA-AL", "ARA-0") for e in ("F", "L")] +
            [("s2", u, e) for u in units2 for e in ("F", "L")])
    out = {}
    for k, v in _pool_map(_safe_cv_job, jobs, workers):
        out[k] = v
    return out


def _safe_cv_job(spec):
    try:
        return _cv_job(spec)
    except ValueError as e:              # unit without edge tokens of this kind (recorded, not hidden)
        return f"{spec[0]}|{spec[1]}|{spec[2]}", {"undefined": str(e)}


def apply_series6(cal: dict) -> dict:
    d6 = _load("results/series6/decisions.json")
    exc = _load("results/series12/exclusion.json")
    out = {}
    for script, (a, z) in K2.PAIRS.items():
        for e, key in (("F", "P5a"), ("L", "P5b")):
            ra = R8.load(S11 / "cache" / "h12" / f"s6__{a}__{e}.json")
            rz = R8.load(S11 / "cache" / "h12" / f"s6__{z}__{e}.json")
            diff, grp = K2.paired(ra, rz)
            s = K2.d_stats(diff, grp, N_BOOT, K2.N_SIGNFLIP, rng_for(f"S12-DB|{script}|{e}"),
                           rng_for(f"S12-SF|{script}|{e}"))
            dc = cal["D_calibration"][f"{script}|{e}"]
            strength = dc["p_rand"]["levels"]["0.01"]["strength"]
            if strength == "NIEWYSTARCZAJĄCA":
                lab = "NIESKALIBROWANY"
            elif s["D"] > 0 and s["D_ci"][0] > 0 and s["p_rand"] < 0.01:
                lab = "WYKRYTY"
            else:
                lab = "NIEWYKRYTY"
            thr = {"P5a": 0.300, "P5b": 0.188}[key]
            upper = ra["nested"]["dLL_ci"][1]
            out[f"{script}|{key}"] = {"D": s, "D_rand_strength": strength, "label_R16": lab,
                                      "upper_dLL_A": upper, "threshold_R10.4": thr,
                                      "upper_below_threshold": bool(upper < thr),
                                      "LL_interval_family_status": exc["families"]["LL"],
                                      "classification_R10": d6["classes"][script][key]}
    return out


def stage_apply(workers: int) -> dict:
    require_regression()
    for f, w in (("tune", "tuning"), ("validate", "validation"), ("exclusion", "exclusion"), ("calibration", "calibration")):
        require_committed(f"results/series12/{f}.json", f"{w} results")
    cal = R8.load(OUT / "calibration.json")
    recs = _s11_records()
    out = {"reset_C": apply_reset(recs)}
    log("apply: reset criterion C done")
    out["series5"] = apply_series5(recs)
    log("apply: series 5 done")
    out["H12_CV"] = apply_h12(workers)
    log("apply: H12-CV done")
    out["series6"] = apply_series6(cal)
    R8.dump(OUT / "apply.json", out)
    log("apply: done")
    return out


def stage_report(workers: int) -> dict:
    require_committed("results/series12/apply.json", "apply results")
    subprocess.run([sys.executable, "-m", "tools.make_report_s12"], cwd=ROOT, check=True)
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series12", *sys.argv[1:]])
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=STAGES)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    if not a.all and not a.stage:
        ap.error("--all or --stage")
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"regress": stage_regress, "tune": stage_tune, "validate": stage_validate, "exclusion": stage_exclusion,
           "calibrate": stage_calibrate, "apply": stage_apply, "report": stage_report}
    for st in (list(STAGES) if a.all else [a.stage]):
        t0 = time.time()
        head = git("rev-parse", "HEAD")
        log(f"=== stage {st}")
        fns[st](a.workers)
        entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
        if st in man["stages"]:
            man.setdefault("history", []).append({"stage": st, **man["stages"][st]})
        man["stages"][st] = entry
        R8.dump(man_path, man)


if __name__ == "__main__":
    main()
