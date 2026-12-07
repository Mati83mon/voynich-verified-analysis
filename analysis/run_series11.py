"""Series 11 runner (registration R15, R15_SERIES11.md): methodological correction after the external review.

    python -m analysis.run_series11 --stage regress   [--workers 2]  # R15 A1 + regression of H12 and H5 (must pass)
    python -m analysis.run_series11 --stage coverage  [--workers 2]  # R15 A3-A5: coverage simulation, method M*
    python -m analysis.run_series11 --stage calibrate [--workers 2]  # R15 B1, B2, D3c: 1000-seed calibration
    python -m analysis.run_series11 --stage apply     [--workers 2]  # R15 A6-A8, C, D, E, F (needs committed coverage
                                                                     # and calibration results)
    python -m analysis.run_series11 --stage report                   # R15 G: status table, errata, SUMMARY_S11.md
    python -m analysis.run_series11 --all [--workers 2]

Gate: the commit that introduced R15_SERIES11.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact.
Every expensive unit of work is cached in results/series11/cache/ (one JSON per job).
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
from analysis import s11_calibration as K  # noqa: E402
from analysis import s11_coverage as COV  # noqa: E402
from analysis import s11_h12 as H  # noqa: E402
from analysis import s11_h5 as E  # noqa: E402
from analysis import s11_p4b as S  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import N_BOOT, rng_for  # noqa: E402

PREREG = ROOT / "R15_SERIES11.md"
OUT = RESULTS / "series11"
CACHE = OUT / "cache"
STAGES = ("regress", "coverage", "calibrate", "apply", "report")
TOL = 1e-12
CHUNK_COV = 50
CHUNK_SEEDS = 25


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series11.py", PREREG)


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


# ==================================================================================================================
# A1 - regression: every stored P4b / P4b-S result is recomputed with the replicate-keeping replica
# ==================================================================================================================
def p4b_specs() -> list[tuple[str, str]]:
    specs = []
    for src, rel in (("s3-test", "results/series3/test/P4b.json"), ("s3-train", "results/series3/train/P4b.json"),
                     ("s3-E8b", "results/series3/exploratory/E8b_P4bS.json"),
                     ("s4-mech", "results/series4/mechanism.json"), ("s4-sec", "results/series4/sections_P4bS.json"),
                     ("s5", "results/series5/removal.json")):
        for key in sorted(_load(rel)):
            specs.append((src, key))
    return specs


def _stored(src: str, key: str) -> dict:
    rel = {"s3-test": "results/series3/test/P4b.json", "s3-train": "results/series3/train/P4b.json",
           "s3-E8b": "results/series3/exploratory/E8b_P4bS.json", "s4-mech": "results/series4/mechanism.json",
           "s4-sec": "results/series4/sections_P4bS.json", "s5": "results/series5/removal.json"}[src]
    return _load(rel)[key]


def _recompute(src: str, key: str) -> dict:
    """{label: record with reps} for one stored entry (series 5 entries give the full run and every variant)."""
    from analysis import run_series3 as R3
    from analysis import run_series4 as R4
    from analysis import run_series5 as R5
    old = _stored(src, key)
    if src in ("s3-test", "s3-train"):
        name, mg = key.rsplit("|", 1)
        part = old["unit"].rsplit(":", 1)[1]
        c, grp = R3._corpus(old["kind"], name, part)
        return {"": S.run(c, grp, min_glyphs=int(mg), unit=f"{name}:{part}")}
    if src == "s3-E8b":
        c, grp = R3._corpus(old["kind"], key, "test")
        return {"": S.run(c, grp, min_glyphs=2, unit=f"{key}:test", shuffle="strat")}
    if src in ("s4-mech", "s4-sec"):
        name, part = key.split("|")
        c, grp, _ = R4.unit_corpus(name, part)
        return {"": S.run(c, grp, min_glyphs=2, unit=f"{name}:{part}", shuffle="strat")}
    if src == "s5":
        name, part = key.split("|")
        c, pf, _ = R5._frame(name, part)
        ps = co.phrase_sets(c)
        allw, alla = np.ones(pf.w_left.size, dtype=bool), np.ones(pf.a_left.size, dtype=bool)
        out = {"full": S.run_masked(pf, allw, alla, rng_for(f"P4bS|{name}:{part}|2"))}
        for v in R5.VARIANTS + R5.SYMMETRIC:
            m = co.removal_masks(c, pf, ps, v)
            out[v] = S.run_masked(pf, m["keep_w"], m["keep_a"], rng_for(f"R9|{name}:{part}|{v}"))
        return out
    raise ValueError(src)


def _stored_view(src: str, key: str, label: str) -> dict:
    old = _stored(src, key)
    if src == "s4-mech":
        return old["P4bS"]
    if src == "s5":
        return old["full"] if label == "full" else old["variants"][label]["after"]
    return old


def _regress_job(spec: tuple[str, str]) -> dict:
    src, key = spec
    recs = cached("p4b", f"{src}__{key}", lambda: _recompute(src, key))
    out = {"src": src, "key": key, "parts": {}}
    for label, rec in recs.items():
        bad = S.compare_to_stored(rec, _stored_view(src, key, label), TOL)
        out["parts"][label or "-"] = {"mismatch": bad, "evaluated": rec.get("evaluated")}
    return out


def _h12_regress_job(spec: tuple[str, str, str]) -> dict:
    kind, name, edge = spec
    from analysis import allograph_text as A
    from analysis.controls import vms
    key = {"F": "P5a", "L": "P5b"}[edge]
    if kind == "s1":
        r = cached("h12", f"s1__VMS__{edge}", lambda: H.run(vms("train"), vms("test"), edge))
        old = _load("results/test/H12.json")[{"F": "H12a", "L": "H12b"}[edge]]["VMS"]
    elif kind == "s6":
        r = cached("h12", f"s6__{name}__{edge}",
                   lambda: H.run_unit(A.corpus(name, "train"), A.corpus(name, "test"), edge, "pooled", N_BOOT, A.label))
        old = _load("results/series6/p5_main.json")[name]["P5"][key]
    elif kind == "s2":
        r = cached("h12", f"s2__{name}__{edge}", lambda: _s2_unit_h12(name, edge))
        old = _load("results/series2/test/units.json")[name]["tests"][key]
    else:
        raise ValueError(kind)
    if "undefined" in old:
        return {"kind": kind, "name": name, "edge": edge, "skipped": old["undefined"]}
    o = r["original"]
    bad = [k for k, a, b in (("dLL", o["dLL"], old["dLL"]), ("p", o["p"], old["p"]))
           if not S._close(a, b, TOL)]
    if any(not S._close(a, b, TOL) for a, b in zip(o["dLL_ci"], old["dLL_ci"])):
        bad.append("dLL_ci")
    if "b_both" in old and not S._close(r["b_both"], old["b_both"], TOL):
        bad.append("b_both")
    return {"kind": kind, "name": name, "edge": edge, "mismatch": bad}


def _s2_kind(name: str) -> str:
    from analysis.run_series2 import POOLED
    return "vms" if name == "VMS" else "pooled" if name in POOLED else "ms"


def _s2_unit_h12(name: str, edge: str) -> dict:
    from analysis.controls import vms
    from analysis.s2_units import _params
    kind = _s2_kind(name)
    if kind == "vms":
        tr, te = vms("train"), vms("test")
    elif kind == "pooled":
        tr, te = D.corpus(name, "train"), D.corpus(name, "test")
    else:
        tr, te = D.ms_corpus(name, "train"), D.ms_corpus(name, "test")
    return H.run_unit(tr, te, edge, kind, _params(kind)["n_boot"])


def _h5_regress() -> dict:
    from analysis import h5_prefixation as h5
    from analysis.controls import vms
    vocab = h5.interior_vocabulary(vms("train"))
    stored = _load("results/test/H5.json")
    out = {}
    for t in E.TESTS:
        r = cached("h5", t, lambda t=t: E.analyse(vms("test"), vocab, t))
        bad = [k for k, a, b in (("RR", r["RR"], stored[t]["RR"]), ("p", r["p_fisher"], stored[t]["p"]))
               if not S._close(a, b, 1e-9 * max(1.0, abs(b)))]
        out[t] = {"mismatch": bad}
    return out


def stage_regress(workers: int) -> dict:
    specs = p4b_specs()
    log(f"regress: {len(specs)} stored P4b/P4b-S entries")
    res = _pool_map(_regress_job, specs, workers)
    units2 = sorted(_load("results/series2/test/units.json"))
    h12_jobs = ([("s1", "VMS", e) for e in ("F", "L")] +
                [("s6", v, e) for v in ("HEB-L", "HEB-AL", "HEB-0", "ARA-AL", "ARA-0") for e in ("F", "L")] +
                [("s2", u, e) for u in units2 for e in ("F", "L")])
    h12r = _pool_map(_h12_regress_job, h12_jobs, workers)
    log("regress: H12 done")
    h5r = _h5_regress()
    n_bad = sum(1 for r in res for p in r["parts"].values() if p["mismatch"])
    n_parts = sum(len(r["parts"]) for r in res)
    h12_bad = [r for r in h12r if r.get("mismatch")]
    h5_bad = [t for t, v in h5r.items() if v["mismatch"]]
    out = {"tolerance": TOL, "p4b_entries": len(res), "p4b_records": n_parts, "p4b_mismatching_records": n_bad,
           "p4b_mismatches": [r for r in res if any(p["mismatch"] for p in r["parts"].values())],
           "h12_runs": len(h12r), "h12_skipped": [r for r in h12r if "skipped" in r], "h12_mismatches": h12_bad,
           "h5_tests": len(h5r), "h5_mismatches": h5_bad,
           "passes": bool(n_bad == 0 and not h12_bad and not h5_bad)}
    R8.dump(OUT / "regression.json", out)
    log(f"regress: passes={out['passes']} (P4b mismatching records {n_bad}/{n_parts}, H12 {len(h12_bad)}, H5 {len(h5_bad)})")
    if not out["passes"]:
        raise RuntimeError("regression failed - see results/series11/regression.json")
    return out


def require_regression() -> None:
    p = OUT / "regression.json"
    if not p.exists() or not R8.load(p)["passes"]:
        raise RuntimeError("the regression stage has not passed")


# ==================================================================================================================
# A3-A5 - coverage simulation
# ==================================================================================================================
_GEN = None


def _gen_and_templates():
    global _GEN
    if _GEN is None:
        from analysis.controls import vms
        test = vms("test")
        _GEN = (COV.Generator(vms("train")), {"LARGE": test, "SMALL": COV.small_template(test)})
    return _GEN


def _truth_job(spec: tuple[str, str, str]) -> tuple[str, dict]:
    sh, scen, size = spec
    gen, tpl = _gen_and_templates()
    cell = COV.cell_name(sh, scen, size)
    return cell, cached("truth", cell, lambda: COV.truth(gen, tpl[size], sh, scen, size))


def _cov_job(spec: tuple[str, str, str, int]) -> tuple[str, list]:
    sh, scen, size, start = spec
    gen, tpl = _gen_and_templates()
    cell = COV.cell_name(sh, scen, size)
    n = COV.SHUFFLES[sh]
    reps = cached("cov", f"{cell}|{start}",
                  lambda: [COV.one_rep(gen, tpl[size], sh, scen, size, r) for r in range(start, min(n, start + CHUNK_COV))])
    return cell, reps


def stage_coverage(workers: int) -> dict:
    require_regression()
    cells = [(sh, sc, sz) for sh in COV.SHUFFLES for sc in COV.SCENARIOS for sz in COV.SIZES]
    truths = dict(_pool_map(_truth_job, cells, workers))
    log("coverage: truth done")
    jobs = [(sh, sc, sz, s) for sh, sc, sz in cells for s in range(0, COV.SHUFFLES[sh], CHUNK_COV)]
    by_cell: dict[str, list] = {}
    for cell, reps in _pool_map(_cov_job, jobs, workers):
        by_cell.setdefault(cell, []).extend(reps)
    summ = {}
    for sh, sc, sz in cells:
        cell = COV.cell_name(sh, sc, sz)
        reps = sorted(by_cell[cell], key=lambda x: x["r"])
        summ[cell] = COV.summarise_cell(reps, truths[cell], sc)
    sel = COV.select_method(summ)
    gen, tpl = _gen_and_templates()
    out = {"cells": summ, "selection": sel, "M_star": sel["M_star"], "interval_status": sel["interval_status"],
           "generator": {"n_types": len(gen.types), "n_glyphs": int(gen.S.shape[0]),
                         "S_range": [float(gen.S.min()), float(gen.S.max())],
                         "template_lines": {k: len(v.lines) for k, v in tpl.items()}},
           "replicates": dict(COV.SHUFFLES)}
    R8.dump(OUT / "coverage.json", out)
    log(f"coverage: M* = {sel['M_star']} ({sel['interval_status']}); admissible {sel['admissible']}")
    return out


# ==================================================================================================================
# B - calibration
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


def _ns_job(start: int) -> list[dict]:
    tr, te, marks = _vms_pair()
    return cached("ns", f"VMS|{start}", lambda: [K.ns_seed(tr, te, marks, i)
                                                 for i in range(start, min(K.N_SEEDS, start + CHUNK_SEEDS))])


def _ban_job(start: int) -> list[dict]:
    tr, te, _ = _vms_pair()
    return cached("banana", f"VMS|{start}", lambda: [K.banana_seed(tr, te, i)
                                                     for i in range(start, min(K.N_SEEDS, start + CHUNK_SEEDS))])


def _p4bv_job(spec: tuple[str, str, int]) -> list[dict]:
    which, name, start = spec
    from analysis.controls import vms

    def run():
        c, grp = (vms("test"), "folio") if name == "VMS" else (D.corpus(name, "test"), "folio")
        return [K.p4b_validity_seed(c, grp, which, name, i) for i in range(start, min(K.N_SEEDS, start + CHUNK_SEEDS))]
    return cached("p4bv", f"{which}|{name}|{start}", run)


def _s6_job(spec: tuple[str, str, int]) -> list[dict]:
    variant, control, start = spec
    return cached("s6ctrl", f"{variant}|{control}|{start}",
                  lambda: [K.s6_seed(variant, control, i) for i in range(start, min(K.N_SEEDS, start + CHUNK_SEEDS))])


def stage_calibrate(workers: int) -> dict:
    require_regression()
    starts = list(range(0, K.N_SEEDS, CHUNK_SEEDS))
    ns_rows = [r for ch in _pool_map(_ns_job, starts, workers) for r in ch]
    log("calibrate: NULL-SHUF done")
    ban_rows = [r for ch in _pool_map(_ban_job, starts, workers) for r in ch]
    log("calibrate: BANANA done")
    tests = list(K.VMS_TESTS) + list(K.EXTRA)
    summ = {"NULL-SHUF": {t: K.summarise_p([r[t] for r in ns_rows], len(ns_rows)) for t in tests},
            "BANANA": {t: K.summarise_p([r[t] for r in ban_rows], len(ban_rows)) for t in tests}}
    summ["status"] = {t: K.test_status(summ, t) for t in tests}
    pv = {}
    for which in ("cal", "banana"):
        for name in ("VMS", "LAT-DIPL"):
            rows = [r for ch in _pool_map(_p4bv_job, [(which, name, s) for s in starts], workers) for r in ch]
            pv[f"{which}|{name}"] = K.p4b_validity_summary(rows)
    log("calibrate: P4b validity done")
    s6 = {}
    for v in K.S6_VARIANTS:
        for ctrl in ("NULL-SHUF", "BANANA"):
            rows = [r for ch in _pool_map(_s6_job, [(v, ctrl, s) for s in starts], workers) for r in ch]
            s6[f"{v}|{ctrl}"] = {k: K.summarise_p([r[k] for r in rows], len(rows)) for k in ("P5a", "P5b", "P5a-N", "P5b-N")}
    log("calibrate: series-6 controls done")
    out = {"n_seeds": K.N_SEEDS, "vms_tests": summ, "p4b_validity": pv, "series6": s6,
           "rule": "R15 B3: POTWIERDZONA if CP95 upper <= 2 alpha; LIBERALNA if CP95 lower > alpha"}
    R8.dump(OUT / "calibration.json", out)
    return out


# ==================================================================================================================
# apply (A6-A8, C, D, E, F)
# ==================================================================================================================
def _p4b_records() -> dict[tuple[str, str, str], dict]:
    out = {}
    for src, key in p4b_specs():
        p = cache_path("p4b", f"{src}__{key}")
        if not p.exists():
            raise RuntimeError(f"missing cached record {p} - run the regression stage")
        for label, rec in R8.load(p).items():
            out[(src, key, label)] = rec
    return out


def apply_p4b(recs: dict, m_star: str, interval_status: str, cal: dict) -> dict:
    from analysis import exploratory_s3 as X3
    from analysis import p4b_reset as p4b
    changes, rows = [], {}
    n_reset_q = n_reset_m = n_dep_ratio = 0
    for (src, key, label), rec in recs.items():
        if not rec.get("evaluated"):
            continue
        dq = S.decide(rec, "Q")
        dm = S.decide(rec, m_star)
        if dq["reset"] != bool(rec["reset"]):
            raise RuntimeError(f"Q decision differs from stored reset for {src} {key} {label}")
        n_reset_q += dq["reset"]
        n_reset_m += dm["reset"]
        if dm["reset"] and not dm["reset_ratio_free"]:
            n_dep_ratio += 1
        rows[f"{src}|{key}|{label}"] = {"reset_Q": dq["reset"], "reset_M": dm["reset"],
                                        "reset_ratio_free_M": dm["reset_ratio_free"], "bounds_M": dm["bounds"],
                                        "delta": rec["delta"], "rho": rec["rho"], "adj_w": rec["adj_w"],
                                        "adj_a": rec["adj_a"], "p_w": rec["p_w"], "p_delta": rec["p_delta"]}
        if dq["reset"] != dm["reset"]:
            changes.append({"src": src, "key": key, "part": label, "reset_Q": dq["reset"], "reset_M": dm["reset"],
                            "rho": rec["rho"], "rho_upper_Q": dq["bounds"]["rho"][1],
                            "rho_upper_M": dm["bounds"]["rho"][1], "adj_w_lower_Q": dq["bounds"]["adj_w"][0],
                            "adj_w_lower_M": dm["bounds"]["adj_w"][0]})
    # answer "0 of N" (R7.2) with resets under M*; Holm on the E8c (B = 20 000) p-values
    test = {k: v for (src, k, lab), v in recs.items() if src == "s3-test"}
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    elig = [m for m in ms_all if D.eligible(m)]
    ev = [m for m in elig if test[f"{m}|2"]["evaluated"]]
    p4m = {m: dict(S.strip_reps(test[f"{m}|2"]), reset=S.decide(test[f"{m}|2"], m_star)["reset"]) for m in ev}
    high = _load("results/series3/exploratory/E8c_high_resolution_p.json")
    computed_high = {}
    for m in ev:
        if p4m[m]["reset"] and f"{m}|line" not in high:
            from analysis.run_series3 import _corpus
            c, grp = _corpus("ms", m, "test")
            computed_high[f"{m}|line"] = cached("e8c", m, lambda c=c, grp=grp, m=m: p4b.perm_p(
                c, grp, X3.B_HIGH, rng_for(f"E8c|{m}|line"), "line"))
    holm = X3._holm(p4m, {**high, **computed_high}, "line", ev)
    vms_reset_m = S.decide(test["VMS|2"], m_star)["reset"]
    pv = cal["p4b_validity"]

    def valid_for(name: str) -> dict:
        sts = {f"{w}_p_delta_0.01": pv[f"{w}|{name}"]["p_delta"]["levels"]["0.01"]["status"] for w in ("cal", "banana")}
        sts["false_reset_M"] = K.worst(*(pv[f"{w}|{name}"]["false_reset"][m_star]["status"] for w in ("cal", "banana")))
        sts["overall"] = K.worst(*sts.values())
        return sts
    v1 = {c: S.decide(test[f"{c}|2"], m_star)["reset"] for c in ("LAT-R", "NAI-R")}
    validity = {"VMS": valid_for("VMS"), "LAT-DIPL": valid_for("LAT-DIPL"), "V1_resets_M": v1,
                "V1_passes": not any(v1.values())}
    resets_m = [m for m in ev if p4m[m]["reset"]]
    answer = {"n_eligible": len(elig), "n_evaluated": len(ev), "VMS_reset_M": vms_reset_m,
              "n_reset_M": len(resets_m), "reset_units_M": resets_m, "holm": holm,
              "E8c_computed_in_series11": sorted(computed_high), "validity": validity,
              "interval_status": interval_status,
              "verdict_0_of_N": ("upada: VMS nie spełnia kryterium reset" if not vms_reset_m else
                                 "nie utrzymuje się" if resets_m else "utrzymuje się")}
    # R5.4 class of P4 under M*
    units2 = _load("results/series2/test/units.json")
    from analysis.run_series2 import REF_ALL_POOLED
    lat_ms = [m for m in D.members("LAT-DIPL") if m in units2]
    all_ms = [m for m in D.members("ALL-DIPL") if m in units2]
    refs = {"REF-LAT": lat_ms + ["LAT-DIPL"], "REF-ALL": all_ms + list(REF_ALL_POOLED)}
    method_ok = (validity["VMS"]["overall"] != "LIBERALNA" and validity["LAT-DIPL"]["overall"] != "LIBERALNA"
                 and validity["V1_passes"] and interval_status == "SKALIBROWANY")
    r54 = {}
    for nm, units in refs.items():
        rs = [u for u in units if f"{u}|2" in test and test[f"{u}|2"].get("evaluated")
              and S.decide(test[f"{u}|2"], m_star)["reset"]]
        cls = ("NIEROZSTRZYGNIĘTY" if not (method_ok and vms_reset_m) else "NIEWYJĄTKOWY" if rs else "WYJĄTKOWY")
        r54[nm] = {"class_P4_M": cls, "reference_units_reset_M": rs, "method_ok": method_ok}
    return {"M_star": m_star, "interval_status": interval_status, "n_records": len(rows),
            "n_reset_Q": n_reset_q, "n_reset_M": n_reset_m, "n_reset_M_depending_on_ratio": n_dep_ratio,
            "changes": changes, "answer_0_of_N": answer, "R5.4_P4": r54, "records": rows}


def apply_series5(recs: dict, m_star: str) -> dict:
    from analysis import run_series5 as R5
    ctrl = _load("results/series5/controls.json")
    out = {}
    for unitkey in sorted(_load("results/series5/removal.json")):
        stored = _load("results/series5/removal.json")[unitkey]
        full = recs[("s5", unitkey, "full")]
        full_reset_m = S.decide(full, m_star)["reset"] if full.get("evaluated") else False
        out[unitkey] = {}
        for v in R5.VARIANTS:
            after = recs[("s5", unitkey, v)]
            after_reset_m = S.decide(after, m_star)["reset"] if after.get("evaluated") else False
            share = stored["variants"][v]["removed_within_share"]
            spec = {}
            for c in ("NCR", "NCF"):
                key = f"{unitkey}|{v}|{c}"
                if key not in ctrl:
                    spec[c] = {"evaluated": False}
                    continue
                draws = [d for d in ctrl[key]["draws"] if d.get("evaluated")]
                if not draws or not after.get("evaluated"):
                    spec[c] = {"evaluated": False}
                    continue
                q05_d = float(np.quantile([d["delta"] for d in draws], 0.05))
                q05_w = float(np.quantile([d["adj_w"] for d in draws], 0.05))
                s = {"evaluated": True, "n_draws": len(draws), "delta_q05": q05_d, "adj_w_q05": q05_w,
                     "delta_after": after["delta"], "adj_w_after": after["adj_w"],
                     "specific": bool(after["delta"] < q05_d and after["adj_w"] < q05_w)}
                if c == "NCF":
                    s["mean_shortfall_share"] = ctrl[key]["mean_shortfall_share"]
                    s["assessed"] = bool(ctrl[key]["mean_shortfall_share"] <= 0.10)
                spec[c] = s
            full_m = {"evaluated": bool(full.get("evaluated")), "reset": full_reset_m}
            after_m = {"reset": after_reset_m}
            cls = co.decide(full_m, after_m, share, spec["NCR"], spec["NCF"])
            out[unitkey][v] = {"class_R15": cls, "reset_full_M": full_reset_m, "reset_after_M": after_reset_m,
                               "removed_within_share": share, "specificity_R9.2prime": spec,
                               "class_R9": _load("results/series5/decisions.json")["per_unit"].get(unitkey, {}).get(v, {}).get("class")}
    test_dec = {k.split("|")[0]: {v: out[k][v]["class_R15"] for v in R5.VARIANTS} for k in out if k.endswith("|test")}
    return {"per_unit": out, "answer_R15": co.answer(test_dec)}


def apply_h12(workers: int) -> dict:
    units2 = sorted(_load("results/series2/test/units.json"))
    res = {}
    for kind, names in (("s1", ["VMS"]), ("s6", ["HEB-L", "HEB-AL", "HEB-0", "ARA-AL", "ARA-0"]), ("s2", units2)):
        for n in names:
            for e in ("F", "L"):
                p = cache_path("h12", f"{kind}__{n}__{e}")
                if p.exists():
                    r = R8.load(p)
                    res[f"{kind}|{n}|{e}"] = {k: r[k] for k in ("original", "nested", "b_both", "b_both_nested",
                                                                 "b_voc", "n_test_edge", "folds")}
    return res


def _secondary_holm(h12n: dict, h5: dict) -> dict:
    from analysis.stats import holm
    d1 = _load("results/test/decisions.json")
    fam = ["H3-first", "H3-last", "H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7", "H11", "H12a", "H12b"]
    stored_p = {}
    # stored raw p of the secondary family (series 1)
    from analysis.run_all import SECONDARY
    if list(SECONDARY) != fam:
        raise RuntimeError("secondary family differs from series 1")
    s1 = {t: _load(f"results/test/{f}.json") for t, f in (("H3", "H3"), ("H11", "H11"))}
    stored_p["H3-first"] = s1["H3"]["full"]["VMS|first"]["p"]
    stored_p["H3-last"] = s1["H3"]["full"]["VMS|last"]["p"]
    stored_p["H11"] = s1["H11"]["main"]["p_vs_random"]
    for t in ("H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7"):
        stored_p[t] = _load("results/test/H5.json")[t]["p"]
    h12s = _load("results/test/H12.json")
    stored_p["H12a"], stored_p["H12b"] = h12s["H12a"]["VMS"]["p"], h12s["H12b"]["VMS"]["p"]
    check = holm(stored_p)
    for t in fam:
        if not S._close(check[t], d1[t]["p_holm"], 1e-9):
            raise RuntimeError(f"stored secondary Holm for {t} not reproduced")
    new_p = dict(stored_p)
    for t in ("H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7"):
        new_p[t] = h5[t]["E1_p_strat"]
    new_p["H12a"] = h12n["s1|VMS|F"]["nested"]["p"]
    new_p["H12b"] = h12n["s1|VMS|L"]["nested"]["p"]
    adj = holm(new_p)
    return {"p_raw_series1": stored_p, "p_raw_R15": new_p, "p_holm_R15": adj}


def apply_h5() -> dict:
    return {t: R8.load(cache_path("h5", t)) for t in E.TESTS}


def apply_series4() -> dict:
    mech = _load("results/series4/mechanism.json")
    out = {}
    for k, v in sorted(mech.items()):
        phi = v.get("phi_init")
        split = v.get("split") or {}
        orig = v.get("decision")
        if not v.get("evaluated"):
            lab = "NIEOCENIANY"
        elif orig in ("FORMUŁA WYJAŚNIA RESET", "FORMUŁA WYJAŚNIA CZĘŚĆ"):
            lab = orig
        elif phi is not None and phi < 0.2:
            lab = "NIE DOTYCZY"
        elif not split.get("evaluated"):
            lab = "NIEOCENIANY"
        else:
            lab = "NIE POTWIERDZONO"
        out[k] = {"decision_R8": orig, "label_R15": lab, "phi_init": phi,
                  "split_evaluated": bool(split.get("evaluated")), "D": split.get("D"), "p_D": split.get("p_D")}
    counts: dict = {}
    for v in out.values():
        counts[v["label_R15"]] = counts.get(v["label_R15"], 0) + 1
    return {"per_unit": out, "counts": counts}


def apply_series6(h12n: dict, cal: dict) -> dict:
    d6 = _load("results/series6/decisions.json")
    out = {}
    vms_lower = {"P5a": 0.300, "P5b": 0.188}
    for script, (a, z) in {"HEB": ("HEB-L", "HEB-0"), "ARA": ("ARA-AL", "ARA-0")}.items():
        for e, key in (("F", "P5a"), ("L", "P5b")):
            ra = R8.load(cache_path("h12", f"s6__{a}__{e}"))
            rz = R8.load(cache_path("h12", f"s6__{z}__{e}"))
            dn = H.paired_contrast(ra, rz, "page", 1000, rng_for(f"S11-D|{script}|{e}"), "d_nested")
            do = H.paired_contrast(ra, rz, "page", 1000, rng_for(f"S11-D|{script}|{e}|orig"), "d_orig")
            sts = {}
            for v in (a, z):
                for ctrl in ("NULL-SHUF", "BANANA"):
                    sts[f"{v}|{ctrl}"] = cal["series6"][f"{v}|{ctrl}"][f"{key}-N"]["levels"]["0.01"]["status"]
            worst = K.worst(*sts.values())
            if worst == "LIBERALNA":
                lab = "NIESKALIBROWANY"
            elif dn["D"] > 0 and dn["D_ci"][0] > 0 and dn["p"] < 0.01:
                lab = "WYKRYTY"
            else:
                lab = "NIEWYKRYTY"
            excl = bool(ra["nested"]["dLL_ci"][1] < vms_lower[key])
            out[f"{script}|{key}"] = {"A": a, "Z": z, "dLL_A_nested": ra["nested"], "dLL_Z_nested": rz["nested"],
                                      "dLL_A_original": ra["original"], "dLL_Z_original": rz["original"],
                                      "D_nested": dn, "D_original": do, "control_status_0.01": sts,
                                      "worst_control": worst, "label_R15": lab, "VMS_scale_excluded": excl,
                                      "VMS_lower_bound_R10.4": vms_lower[key],
                                      "classification_R10": d6["classes"][script][key]}
    return out


def apply_h0() -> dict:
    comp = _load("results/scan_check/comparison.json")
    out = {}
    for feat in ("first_is_y", "first_is_gallows", "last_is_m"):
        n = tp = fp = fn = 0
        for f, v in comp["per_folio"].items():
            a = v["agreement"][feat]
            n += a["n"]
            tp += a["positives_both"]
            fp += a["positives_reading"] - a["positives_both"]
            fn += a["positives_ZL3b"] - a["positives_both"]
        tn = n - tp - fp - fn
        po = (tp + tn) / n
        pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / (n * n)
        kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
        cp = lambda k, m: list(K.clopper_pearson(k, m)) if m > 0 else None  # noqa: E731
        out[feat] = {"n": n, "TP": tp, "FP": fp, "FN": fn, "TN": tn, "agreement": po,
                     "sensitivity": tp / (tp + fn) if tp + fn else None, "sensitivity_cp": cp(tp, tp + fn),
                     "precision": tp / (tp + fp) if tp + fp else None, "precision_cp": cp(tp, tp + fp),
                     "specificity": tn / (tn + fp) if tn + fp else None, "specificity_cp": cp(tn, tn + fp),
                     "kappa": kappa, "reference": "ZL3b"}
    return out


def apply_r54_ms_only() -> dict:
    """R15 F(b): R5.4 classes (R7 positivity) with the pooled corpora removed from the reference sets (descriptive)."""
    from analysis import run_series3 as R3
    from analysis.run_series2 import classify
    units = _load("results/series2/test/units.json")
    ns50 = _load("results/series3/test/NULLSHUF50.json")
    ban = _load("results/series2/test/BANANA50.json")
    u2 = R3._units_with_r7_positivity(units, ns50, ban)
    lat_ms = [m for m in D.members("LAT-DIPL") if m in u2]
    all_ms = [m for m in D.members("ALL-DIPL") if m in u2]
    out = {}
    for nm, ms in (("REF-LAT", lat_ms), ("REF-ALL", all_ms)):
        c = classify(u2["VMS"], [(m, u2[m], None) for m in ms])
        out[nm] = {"per_test": {k: v["class"] for k, v in c["per_test"].items() if k != "P4"},
                   "n_reference_units": len(ms)}
    return out


def apply_three_quantities(recs: dict) -> dict:
    """R15 A8: (i) raw plug-in MI, (ii) excess over independence with the margins kept (E8e), (iii) excess over the
    within-line shuffle (P4b), side by side for VMS TEST and the reference units of the reset question."""
    units = _load("results/series3/exploratory/E8e_marginal_permutation.json")["units"]
    out = {}
    for name in ("VMS", "deu-ref-F002", "deu-ref-F007", "deu-ref-F281", "ITA-V"):
        r = recs[("s3-test", f"{name}|2", "")]
        u = units[name]
        out[name] = {"raw_MI_w": r["MI_w"], "raw_MI_a": r["MI_a"],
                     "marg_excess_w": u["adj_w_marg"], "marg_excess_a": u["adj_a_marg"], "p_a_marg": u["p_a_marg"],
                     "shuffle_excess_w": r["adj_w"], "shuffle_excess_a": r["adj_a"],
                     "n_within": r["n_within"], "n_across": r["n_across"]}
    return out


def stage_apply(workers: int) -> dict:
    require_regression()
    require_committed("results/series11/coverage.json", "coverage results")
    require_committed("results/series11/calibration.json", "calibration results")
    cov = R8.load(OUT / "coverage.json")
    cal = R8.load(OUT / "calibration.json")
    recs = _p4b_records()
    m_star, ist = cov["M_star"], cov["interval_status"]
    out = {"M_star": m_star, "interval_status": ist}
    out["P4b"] = apply_p4b(recs, m_star, ist, cal)
    log("apply: P4b done")
    out["series5"] = apply_series5(recs, m_star)
    out["three_quantities"] = apply_three_quantities(recs)
    h12n = apply_h12(workers)
    out["H12"] = h12n
    out["H5"] = apply_h5()
    out["secondary_holm"] = _secondary_holm(h12n, out["H5"])
    out["series4"] = apply_series4()
    out["series6"] = apply_series6(h12n, cal)
    out["H0"] = apply_h0()
    out["R5.4_manuscripts_only"] = apply_r54_ms_only()
    R8.dump(OUT / "apply.json", {k: v for k, v in out.items()})
    log("apply: done")
    return out


# ==================================================================================================================
def stage_report(workers: int) -> dict:
    require_committed("results/series11/apply.json", "apply results")
    subprocess.run([sys.executable, "-m", "tools.make_report_s11"], cwd=ROOT, check=True)
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series11", *sys.argv[1:]])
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
    stages = list(STAGES) if a.all else [a.stage]
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"regress": stage_regress, "coverage": stage_coverage, "calibrate": stage_calibrate,
           "apply": stage_apply, "report": stage_report}
    for st in stages:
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
