"""Series 13 runner (registration R17, R17_SERIES13.md).

    python -m analysis.run_series13 --stage regress    # A2 tests on the 1912 split reproduce the stored values (must pass)
    python -m analysis.run_series13 --stage splits     # A1, A4: bifolium / leaf splits, folds (commit before `test`)
    python -m analysis.run_series13 --stage test       # A2 on the bifolium and leaf splits
    python -m analysis.run_series13 --stage calibrate  # A3: 1000 NULL-SHUF + 1000 BANANA seeds on the bifolium split
    python -m analysis.run_series13 --stage folds      # A4: 5 bifolium folds, leave-one-hand-out (descriptive)
    python -m analysis.run_series13 --stage leakage    # A5: 200 page vs 200 bifolium random splits
    python -m analysis.run_series13 --stage order      # B: bifolium order in quires M and T
    python -m analysis.run_series13 --stage het        # C1: decomposition of the HET generator
    python -m analysis.run_series13 --stage prodcal    # C2: 5000-seed production calibration, H4 at production budget
    python -m analysis.run_series13 --stage rr         # C3: feasible RR scenarios
    python -m analysis.run_series13 --stage report     # needs every stage result committed
    python -m analysis.run_series13 --all [--workers 2]

Gate: the commit that introduced R17_SERIES13.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis import s12_core as C12  # noqa: E402
from analysis import s12_validate as V  # noqa: E402
from analysis import s13_codicology as K  # noqa: E402
from analysis import s13_het as HT  # noqa: E402
from analysis import s13_order as O  # noqa: E402
from analysis import s13_tests as T  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import holm, rng_for  # noqa: E402

PREREG = ROOT / "R17_SERIES13.md"
OUT = RESULTS / "series13"
CACHE = OUT / "cache"
SPLIT_BIF = ROOT / "data" / "split" / "bifolium_split.json"
SPLIT_LEAF = ROOT / "data" / "split" / "leaf_split.json"
STAGES = ("regress", "splits", "test", "calibrate", "folds", "leakage", "order", "het", "prodcal", "rr", "report")
N_CAL = 1000
N_PROD = 5000
N_LEAK = 200
CHUNK = 25
CHUNK_VAL = 50


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series13.py", PREREG)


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


_VMS = None


def _vms():
    global _VMS
    if _VMS is None:
        from analysis.controls import vms
        full = vms("all")
        _VMS = {"full": full, "train": vms("train"), "test": vms("test"), "units": K.units(full)}
    return _VMS


def _pair(split: dict, name: str):
    v = _vms()
    return (K.subcorpus(v["full"], split["train"], f"VMS:{name}:train"),
            K.subcorpus(v["full"], split["test"], f"VMS:{name}:test"))


# ==================================================================================================================
def _close_p(p: float, ref: float, n: int) -> bool:
    return abs(p - ref) <= 4 * math.sqrt(max(ref * (1 - ref), 1 / n) / n) + 2 / (n + 1)


def stage_regress(workers: int) -> dict:
    v = _vms()
    res = cached("regress", "tests_1912", lambda: T.run_all(v["train"], v["test"], "S13-REG"))
    h1j, h11j = _load("results/test/H1.json"), _load("results/test/H11.json")["main"]
    units = _load("results/series2/test/units.json")["VMS"]["tests"]
    d2 = _load("results/series2/test/decisions.json")
    cv = _load("results/series12/apply.json")["H12_CV"]
    ref = {}
    for t in ("H1a", "H1b", "H1c"):
        ref[t] = (h1j[t]["VMS"]["E"], h1j[t]["VMS"]["p"], h1j[t]["VMS"].get("n_perm", 10000))
    for t in ("P1-sel", "P2-sel"):
        ref[t] = (units[t]["E"], units[t]["p"], units[t]["n_perm"])
    for t in ("P3-first", "P3-last"):
        ref[t] = (units[t]["U"], units[t]["p"], units[t]["n_perm"])
    h8 = _find(d2, "H8b")
    ref["H8b"] = (h8["G"], h8.get("p"), 10000)
    ref["H11"] = (h11j["test_accuracy"] - h11j["test_random_mean"], h11j["p_vs_random"], 1000)
    ref["P5a"] = (cv["s2|VMS|F"]["cv_result"]["dLL"], cv["s2|VMS|F"]["cv_result"]["p"], 1000)
    ref["P5b"] = (cv["s2|VMS|L"]["cv_result"]["dLL"], cv["s2|VMS|L"]["cv_result"]["p"], 1000)
    rows, bad = {}, []
    for t, (e, p, n) in ref.items():
        r = res[t]
        tol_e = 0.01 if t == "H11" else 1e-9         # H11: the random-dictionary mean depends on the random stream
        ok_e = abs(r["effect"] - e) <= tol_e * max(1.0, abs(e))
        ok_p = p is None or _close_p(r["p"], p, n)
        rows[t] = {"effect": r["effect"], "effect_ref": e, "p": r["p"], "p_ref": p, "ok_effect": ok_e, "ok_p": ok_p}
        if not (ok_e and ok_p):
            bad.append(t)
    # C2 seeds 0..24 must reproduce the series-12 production cache exactly
    from analysis import nullshuf50 as ns
    marks = ns.markers(v["train"], ["P1-sel", "P2-sel"])
    s12ns, s12b = _load("results/series12/cache/pns/VMS_0.json"), _load("results/series12/cache/pban/VMS_0.json")
    seed_bad = []
    for i in range(3):
        a = T.prod_ns_seed(v["train"], v["test"], marks, i)
        b = T.prod_banana_seed(v["train"], v["test"], i)
        for tt in T.PRODCAL_TESTS:
            if a[tt] != s12ns[i][tt]:
                seed_bad.append(f"NS|{i}|{tt}")
            if b[tt] != s12b[i][tt]:
                seed_bad.append(f"BAN|{i}|{tt}")
    out = {"tests": rows, "mismatches": bad, "prodcal_seed_mismatches": seed_bad, "passes": not bad and not seed_bad}
    R8.dump(OUT / "regression.json", out)
    log(f"regress: passes={out['passes']} {bad} {seed_bad}")
    if not out["passes"]:
        raise RuntimeError("series-13 regression failed")
    return out


def _find(o, key):
    if isinstance(o, dict):
        if key in o and isinstance(o[key], dict) and "G" in o[key]:
            return o[key]
        for v in o.values():
            r = _find(v, key)
            if r is not None:
                return r
    return None


def require_regression() -> None:
    p = OUT / "regression.json"
    if not p.exists() or not R8.load(p)["passes"]:
        raise RuntimeError("the series-13 regression stage has not passed")


# ==================================================================================================================
def stage_splits(workers: int) -> dict:
    require_regression()
    u = _vms()["units"]
    from analysis.paths import sha256, RAW
    meta = {"source": "data/raw/ZL3b-n.txt", "source_sha256": sha256(RAW / "ZL3b-n.txt"),
            "strata": "($I section, $L language) of the first page with text of the unit"}
    for path, unit, seed in ((SPLIT_BIF, "bifolium", K.SEED_BIFOLIUM), (SPLIT_LEAF, "leaf", K.SEED_LEAF)):
        s = {**K.split(u, unit, seed), **meta}
        s["leaves_across"] = K.leaves_split_across(s["train"], s["test"], u, "leaf")
        s["bifolia_across"] = K.leaves_split_across(s["train"], s["test"], u, "bifolium")
        if path.exists():
            old = json.loads(path.read_text(encoding="utf-8"))
            if old["train"] != s["train"] or old["test"] != s["test"]:
                raise RuntimeError(f"{path.name} differs from a fresh build; refusing to overwrite")
        path.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    out = {"bifolia": {bid: {"pages": list(bf.pages), "leaves": list(bf.leaves), "hand": bf.hand, "stratum": bf.stratum}
                       for bid, bf in u["bifolia"].items()},
           "folds": K.folds(u), "hand_folds": K.hand_folds(u)}
    R8.dump(OUT / "splits.json", out)
    log(f"splits: {len(u['bifolia'])} bifolia")
    return out


def _split(path) -> dict:
    rel = str(path.relative_to(ROOT))
    require_committed(rel, "split file")
    return json.loads(path.read_text(encoding="utf-8"))


def stage_test(workers: int) -> dict:
    require_regression()
    out = {}
    for name, path in (("bifolium", SPLIT_BIF), ("leaf", SPLIT_LEAF)):
        tr, te = _pair(_split(path), name)
        out[name] = cached("test", name, lambda tr=tr, te=te, name=name: T.run_all(tr, te, f"S13-TEST|{name}"))
        log(f"test {name}: " + ", ".join(f"{t} {v.get('effect')} p={v.get('p')}" for t, v in out[name].items()))
    R8.dump(OUT / "test.json", out)
    return out


def _cal_job(spec):
    family, start = spec
    tr, te = _pair(_split(SPLIT_BIF), "bifolium")
    return cached("cal", f"{family}|{start}", lambda: [T.cal_seed(tr, te, family, i)
                                                       for i in range(start, min(N_CAL, start + CHUNK))])


def stage_calibrate(workers: int) -> dict:
    require_regression()
    _split(SPLIT_BIF)
    out = {}
    for family in ("S13-BNS", "S13-BBAN"):
        rows = [r for ch in _pool_map(_cal_job, [(family, s) for s in range(0, N_CAL, CHUNK)], workers) for r in ch]
        out[family] = {t: T.rate_summary([r[t] for r in rows]) for t in T.TESTS}
        log(f"calibrate: {family} done")
    strength = {}
    for t in T.TESTS:
        lv = [out[f][t]["levels"]["0.01"]["strength"] for f in out if out[f][t]["levels"]]
        strength[t] = C12.worst_strength(*lv) if lv else None
    out["strength_0.01"] = strength
    R8.dump(OUT / "calibration.json", out)
    return out


def _fold_job(spec):
    kind, idx = spec
    sp = R8.load(OUT / "splits.json")
    s = (sp["folds"] if kind == "fold" else sp["hand_folds"])[idx]
    name = f"{kind}{s.get('fold', s.get('hand'))}"
    tr, te = _pair(s, name)
    return name, cached("folds", name, lambda: T.run_all(tr, te, f"S13-FOLD|{name}"))


def stage_folds(workers: int) -> dict:
    require_regression()
    sp = R8.load(OUT / "splits.json")
    jobs = [("fold", i) for i in range(len(sp["folds"]))] + [("hand", i) for i in range(len(sp["hand_folds"]))]
    res = dict(_pool_map(_fold_job, jobs, workers))
    summ = {}
    for t in T.TESTS:
        fo = [res[f"fold{i}"][t] for i in range(len(sp["folds"]))]
        summ[t] = {"fold_effects": [x.get("effect") for x in fo],
                   "folds_criterion_and_p01": sum(1 for x in fo if x.get("criterion") and x.get("p") is not None
                                                  and x["p"] < 0.01),
                   "hand_out": {h["hand"]: {k: res[f"hand{h['hand']}"][t].get(k) for k in ("effect", "p", "criterion",
                                                                                         "undefined")}
                                for h in sp["hand_folds"]}}
    out = {"runs": res, "summary": summ}
    R8.dump(OUT / "folds.json", out)
    return out


def _leak_job(spec):
    unit, i = spec
    v = _vms()
    s = K.split(v["units"], unit, f"S13-{'PG' if unit == 'page' else 'BG'}|{i}")
    tr, te = _pair(s, f"{unit}{i}")
    return cached("leak", f"{unit}|{i}", lambda: {"i": i, "unit": unit, **T.effects(tr, te, f"S13-LEAK|{unit}|{i}"),
                                                  "leaves_across": K.leaves_split_across(s["train"], s["test"],
                                                                                         v["units"], "leaf")})


def stage_leakage(workers: int) -> dict:
    require_regression()
    jobs = [(u, i) for u in ("page", "bifolium") for i in range(N_LEAK)]
    rows = _pool_map(_leak_job, jobs, workers)
    pg = [r for r in rows if r["unit"] == "page"]
    bf = [r for r in rows if r["unit"] == "bifolium"]
    out = {"n_splits": N_LEAK, "leaves_across_page_mean": float(np.mean([r["leaves_across"] for r in pg])),
           "leaves_across_bifolium_mean": float(np.mean([r["leaves_across"] for r in bf])), "tests": {}}
    for t in T.TRAIN_DEPENDENT:
        out["tests"][t] = T.mean_diff_ci([r[t] for r in pg], [r[t] for r in bf], 2000, rng_for(f"S13-LEAKBOOT|{t}"))
    R8.dump(OUT / "leakage.json", out)
    log("leakage: " + "; ".join(f"{t}: {v['verdict']}" for t, v in out["tests"].items()))
    return out


# ==================================================================================================================
def _order_job(spec):
    q, measure = spec

    def run():
        v = _vms()
        u = v["units"]
        pages = O.vms_pages(v["full"])
        space = O.Space(list(pages.values()))
        k = len(O.ld_orders(u)[q]["current"])
        res = {"vms": O.vms_quire(u, pages, space, q, measure)}
        res["N1"] = O.n1(u, pages, space, q, k, measure)
        lengths = O.quire_page_lengths(u, pages, q)
        texts, excluded = {}, {}
        for code in O.TEXTS:
            s = O.Stream(code, lengths)
            if not s.eligible():
                excluded[code] = f"{len(s.words)} words < (2K-1) x largest block {max(s.block_sizes)}"
                continue
            n2, p1, rec, ken = [], [], [], []
            for i in range(O.N_REP):
                n2.append(O.z_gap(O.transition_matrix(s.space, s.disjoint(rng_for(f"S13-N2|{q}|{measure}|{code}|{i}")),
                                                      measure)))
                Tm = O.transition_matrix(s.space, s.continuous(rng_for(f"S13-P1|{q}|{measure}|{code}|{i}")), measure)
                d = O.describe(Tm, tuple(range(k)), {})
                p1.append(d["z_gap"])
                rec.append(d["best"] == list(range(k)))
                ken.append(O.kendall_distance(d["best"], list(range(k))))
            texts[code] = {"N2": n2, "P1": p1, "recovery": float(np.mean(rec)), "kendall_mean": float(np.mean(ken))}
        mss = O.deu_manuscripts()
        for m in O.deu_eligible(mss, k):
            sp = O.Space(m.pages)
            n2, p1, rec, ken = [], [], [], []
            for i in range(O.N_REP):
                n2.append(O.z_gap(O.transition_matrix(sp, O.deu_disjoint(m, k, rng_for(f"S13-N2|{q}|{measure}|{m.ms}|{i}")),
                                                      measure)))
                Tm = O.transition_matrix(sp, O.deu_continuous(m, k, rng_for(f"S13-P1|{q}|{measure}|{m.ms}|{i}")), measure)
                d = O.describe(Tm, tuple(range(k)), {})
                p1.append(d["z_gap"])
                rec.append(d["best"] == list(range(k)))
                ken.append(O.kendall_distance(d["best"], list(range(k))))
            texts[m.ms] = {"N2": n2, "P1": p1, "recovery": float(np.mean(rec)), "kendall_mean": float(np.mean(ken))}
        dsp = O.deu_space(mss)
        res["N3"] = [O.z_gap(O.transition_matrix(dsp, O.deu_different(mss, k, rng_for(f"S13-N3|{q}|{measure}|{i}")),
                                                 measure)) for i in range(O.N_REP)]
        res["texts"] = texts
        res["excluded_texts"] = excluded
        return res
    return (q, measure), cached("order", f"{q}|{measure}", run)


def stage_order(workers: int) -> dict:
    require_regression()
    raw = dict(_pool_map(_order_job, [(q, m) for q in O.QUIRES for m in ("S1", "S2")], workers))
    out = {"quires": {}, "conjoint_vs_facing": {}}
    v = _vms()
    pages = O.vms_pages(v["full"])
    space = O.Space(list(pages.values()))
    for m in ("S1", "S2"):
        out["conjoint_vs_facing"][m] = O.conjoint_vs_facing(v["units"], pages, space, m)
    for (q, m), r in raw.items():
        z = r["vms"]["z_gap"]
        p_n1 = O.p_upper(r["N1"], z)
        p_n2 = {t: O.p_upper(x["N2"], z) for t, x in r["texts"].items()}
        p_n3 = O.p_upper(r["N3"], z)
        pw = {t: O.power(x["P1"], x["N2"]) for t, x in r["texts"].items()}
        out["quires"][f"{q}|{m}"] = {
            "vms": r["vms"], "p_N1": p_n1, "p_N2": p_n2, "p_N2_max": max(p_n2.values()), "p_N3": p_n3,
            "p_max": max(p_n1, max(p_n2.values()), p_n3), "power": pw, "power_mean": float(np.mean(list(pw.values()))),
            "recovery": {t: x["recovery"] for t, x in r["texts"].items()},
            "kendall_mean": {t: x["kendall_mean"] for t, x in r["texts"].items()},
            "null_quantiles": {"N1": np.quantile(r["N1"], [0.5, 0.95]).tolist(),
                               "N3": np.quantile(r["N3"], [0.5, 0.95]).tolist(),
                               **{f"N2|{t}": np.quantile(x["N2"], [0.5, 0.95]).tolist() for t, x in r["texts"].items()},
                               **{f"P1|{t}": np.quantile(x["P1"], [0.5, 0.95]).tolist() for t, x in r["texts"].items()}},
            "excluded_texts": r["excluded_texts"]}
    for m in ("S1", "S2"):
        ph = holm({q: out["quires"][f"{q}|{m}"]["p_max"] for q in O.QUIRES})
        for q in O.QUIRES:
            x = out["quires"][f"{q}|{m}"]
            x["p_holm"] = ph[q]
            if m == "S1":
                if x["power_mean"] < 0.5:
                    x["decision"] = "NIEROZSTRZYGNIĘTE (moc < 0,5)"
                else:
                    x["decision"] = "CIĄGŁOŚĆ WYKRYTA" if ph[q] < 0.05 else "NIEWYKRYTA"
    R8.dump(OUT / "order.json", out)
    log("order: " + "; ".join(f"{k}: z={v['vms']['z_gap']:.3f} p_max={v['p_max']:.4f} power={v['power_mean']:.3f} "
                              f"{v.get('decision', '')}" for k, v in out["quires"].items()))
    return out


# ==================================================================================================================
_HG = None


def _hgens():
    global _HG
    if _HG is None:
        from analysis import s11_coverage as COV
        from analysis.controls import vms
        test = vms("test")
        _HG = (HT.Generators13(vms("train")), {"LARGE": test, "SMALL": COV.small_template(test)})
    return _HG


def _htruth_job(spec):
    gen, sc, sz, factor = spec
    gens, tpl = _hgens()
    return spec, cached("htruth", f"{gen}|{sc}|{sz}|x{factor}", lambda: HT.truth(gens, gen, sc, sz, tpl[sz], factor))


def _hval_job(spec):
    gen, sc, sz, start = spec
    gens, tpl = _hgens()
    return (gen, sc, sz), cached("hval", f"{gen}|{sc}|{sz}|{start}", lambda: [
        HT.one_rep(gens, gen, sc, sz, tpl[sz], r) for r in range(start, min(HT.R_VAL, start + CHUNK_VAL))])


def stage_het(workers: int) -> dict:
    require_regression()
    cells = HT.cells()
    tj = [(g, sc, sz, f) for g, _, sc, sz in cells for f in (1, 2)] + \
         [("HET", sc, sz, 2) for sc in HT.SCENARIOS for sz in HT.SIZES]
    truths = dict(_pool_map(_htruth_job, tj, workers))
    log("het: truths done")
    by: dict = {}
    for key, reps in _pool_map(_hval_job, [(g, sc, sz, s) for g, _, sc, sz in cells for s in range(0, HT.R_VAL, CHUNK_VAL)],
                               workers):
        by.setdefault(key, []).extend(reps)
    summ, diag = {}, {}
    for g, sh, sc, sz in cells:
        reps = sorted(by[(g, sc, sz)], key=lambda x: x["r"])
        name = V.cell_name(g, sh, sc, sz)
        tr = dict(truths[(g, sc, sz, 1)])
        summ[name] = V.summarise_cell(reps, tr)
        diag[name] = HT.diagnostics(reps, truths[(g, sc, sz, 1)], truths[(g, sc, sz, 2)])
    s12 = _load("results/series12/validate.json")["cells"]
    het_stab = {}
    for sc in HT.SCENARIOS:
        for sz in HT.SIZES:
            t20 = s12[f"HET|line|{sc}|{sz}"]["truth"]
            t40 = truths[("HET", sc, sz, 2)]
            het_stab[f"HET|line|{sc}|{sz}"] = {q: {"truth20": t20[q], "truth40": t40[q],
                                                   "diff": t40[q] - t20[q],
                                                   "se": math.sqrt(t20[f"se_{q}"] ** 2 + t40[f"se_{q}"] ** 2)}
                                               for q in ("adj_w", "adj_a", "C")}
    fam = {g: V.family_status(summ, g) for g in HT.VARIANTS}
    out = {"cells": summ, "diagnostics": diag, "families": fam, "het_truth_stability": het_stab,
           "breaks_N": {g: fam[g]["status"] == "NIEZWALIDOWANE" for g in HT.VARIANTS}}
    R8.dump(OUT / "het.json", out)
    log("het: " + "; ".join(f"{g}: {v['status']}" for g, v in fam.items()))
    return out


# ==================================================================================================================
_PV = None


def _pvms():
    global _PV
    if _PV is None:
        from analysis import nullshuf50 as ns
        v = _vms()
        _PV = (v["train"], v["test"], ns.markers(v["train"], ["P1-sel", "P2-sel"]))
    return _PV


def _pns_job(start):
    tr, te, marks = _pvms()
    return cached("pns", f"{start}", lambda: [T.prod_ns_seed(tr, te, marks, i) for i in range(start, start + CHUNK)])


def _pban_job(start):
    tr, te, _ = _pvms()
    return cached("pban", f"{start}", lambda: [T.prod_banana_seed(tr, te, i) for i in range(start, start + CHUNK)])


def _h4_job(spec):
    family, start = spec
    te = _vms()["test"]
    return cached("h4", f"{family}|{start}", lambda: [T.h4_seed(te, family, i) for i in range(start, start + CHUNK)])


def _s12_prod(kind: str) -> list[dict]:
    rows = []
    for s in range(0, 1000, CHUNK):
        rows.extend(_load(f"results/series12/cache/{kind}/VMS_{s}.json"))
    return [{"i": i, **{t: r[t] for t in T.PRODCAL_TESTS}} for i, r in enumerate(rows)]


def stage_prodcal(workers: int) -> dict:
    require_regression()
    starts = list(range(1000, N_PROD, CHUNK))
    ns_rows = _s12_prod("pns") + [r for ch in _pool_map(_pns_job, starts, workers) for r in ch]
    log("prodcal: NULL-SHUF done")
    ban_rows = _s12_prod("pban") + [r for ch in _pool_map(_pban_job, starts, workers) for r in ch]
    log("prodcal: BANANA done")
    h4 = {}
    for fam in ("S13-H4NS", "S13-H4BAN"):
        rows = [r for ch in _pool_map(_h4_job, [(fam, s) for s in range(0, N_CAL, CHUNK)], workers) for r in ch]
        h4[fam] = T.rate_summary([r["H4"] for r in rows])
    log("prodcal: H4 done")
    out = {"n_seeds": N_PROD, "NULL-SHUF": {}, "BANANA": {}, "strength_0.01": {}, "H4": h4}
    for t in T.PRODCAL_TESTS:
        out["NULL-SHUF"][t] = T.rate_summary([r[t] for r in ns_rows])
        out["BANANA"][t] = T.rate_summary([r[t] for r in ban_rows])
        lv = [out[c][t]["levels"]["0.01"]["strength"] for c in ("NULL-SHUF", "BANANA") if out[c][t]["levels"]]
        out["strength_0.01"][t] = C12.worst_strength(*lv)
        out["NULL-SHUF"][t]["first_1000"] = T.rate_summary([r[t] for r in ns_rows[:1000]])
        out["BANANA"][t]["first_1000"] = T.rate_summary([r[t] for r in ban_rows[:1000]])
    out["strength_0.01"]["H4"] = C12.worst_strength(*(h4[f]["levels"]["0.01"]["strength"] for f in h4))
    R8.dump(OUT / "prodcal.json", out)
    return out


# ==================================================================================================================
RR_NEW = (1.25, 1.45)


def _rr_job(spec):
    rr, sigma = spec
    from analysis import h5_prefixation as h5
    from analysis import s12_exclusion as EX
    from analysis.controls import vms

    def run():
        des = EX.rr_design(vms("test"), h5.interior_vocabulary(vms("train")))
        if rr * des["rate_B"] >= 1:
            return {"label": f"RR={rr}, sigma={sigma}", "infeasible": True, "status": "NIEWYKONALNY"}
        r = EX.rr_sim(des, rr, sigma)
        r["status"] = EX.status(r)
        return r
    return f"RR|{rr}|{sigma}", cached("rr", f"{rr}|{sigma}", run)


def stage_rr(workers: int) -> dict:
    require_regression()
    from analysis import s12_exclusion as EX
    new = dict(_pool_map(_rr_job, [(r, s) for r in RR_NEW for s in EX.SIGMAS], workers))
    old = _load("results/series12/exclusion.json")["RR"]
    allr = {**{k: v for k, v in old.items() if not v.get("infeasible")}, **new}
    sts = [v["status"] for v in allr.values() if v["status"] != "NIEWYKONALNY"]
    fam = ("NIEZWALIDOWANE" if "NIEZWALIDOWANE" in sts else
           "ZWALIDOWANE W BADANEJ RODZINIE" if all(s == "ZWALIDOWANE" for s in sts) else "CZĘŚCIOWO ZWALIDOWANE")
    out = {"new": new, "family_RR": fam, "scenarios": sorted(allr)}
    R8.dump(OUT / "rr.json", out)
    log(f"rr: {fam}")
    return out


# ==================================================================================================================
def stage_report(workers: int) -> dict:
    for f in ("splits", "test", "calibration", "folds", "leakage", "order", "het", "prodcal", "rr"):
        require_committed(f"results/series13/{f}.json", f"{f} results")
    subprocess.run([sys.executable, "-m", "tools.make_report_s13"], cwd=ROOT, check=True)
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series13", *sys.argv[1:]])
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
    fns = {"regress": stage_regress, "splits": stage_splits, "test": stage_test, "calibrate": stage_calibrate,
           "folds": stage_folds, "leakage": stage_leakage, "order": stage_order, "het": stage_het,
           "prodcal": stage_prodcal, "rr": stage_rr, "report": stage_report}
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
