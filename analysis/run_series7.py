"""Series 7 runner (registration R11, file R10_AI_DECIPHERMENT.md): structure model (B), substitution solver with
calibration (C), posterior predictive checks of mechanism families (D).

    python -m analysis.run_series7 --all [--workers 2]          # calibrate, structure, solve, ppc
    python -m analysis.run_series7 --stage structure|calibrate|solve|ppc|report [--workers 2]
    bash tools/reproduce_series7.sh                              # everything, including part E, ES7-1 and the report

The gate refuses to run unless the commit that introduced R10_AI_DECIPHERMENT.md is a strict ancestor of the commit
that added this file, the registration text of that commit is still a byte prefix of the current file, the code has no
uncommitted changes and the data hashes match. Individual runs are cached in results/series7/cache/ (JSON) so that an
interrupted computation resumes; the cache is part of the published results.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from analysis.paths import RESULTS, ROOT, registration_intact, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402

PREREG = ROOT / "R10_AI_DECIPHERMENT.md"
OUT = RESULTS / "series7"
CACHE = OUT / "cache"
CODE_DIRS = ("analysis", "methods", "controls", "calibration", "tools", "tests")


# ------------------------------------------------------------------------------------------------------------------
def check_gate(code_file: str = "analysis/run_series7.py", prereg=PREREG) -> dict:
    rel = prereg.relative_to(ROOT).as_posix()
    reg_commits = git("log", "--reverse", "--diff-filter=A", "--format=%H", "--", rel)
    code_commits = git("log", "--reverse", "--diff-filter=A", "--format=%H", "--", code_file)
    if not reg_commits or not code_commits:
        raise RuntimeError(f"{rel} or {code_file} is not committed")
    reg, code = reg_commits.splitlines()[0], code_commits.splitlines()[0]
    if reg == code:
        raise RuntimeError("registration and code were committed together; the registration must come first")
    if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", reg, code]).returncode != 0:
        raise RuntimeError(f"registration commit {reg[:7]} is not an ancestor of the code commit {code[:7]}")
    reg_text = subprocess.run(["git", "-C", str(ROOT), "show", f"{reg}:{rel}"], capture_output=True,
                              check=True).stdout
    if not registration_intact(prereg, hashlib.sha256(reg_text).hexdigest()):
        raise RuntimeError("the registration text was changed after it was committed")
    dirty = git("status", "--porcelain", "--", *CODE_DIRS, "illustration_analysis", "R10_AI_DECIPHERMENT.md")
    if dirty.strip():
        raise RuntimeError(f"uncommitted changes in code:\n{dirty}")
    return {"registration_commit": reg, "code_commit": code}


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    raise TypeError(type(o))


def dump(path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=_json_default), encoding="utf-8")
    tmp.replace(path)


def load(path):
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def cache_path(sub: str, label: str):
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", label)
    return CACHE / sub / f"{safe}.json"


def pool_map(func, jobs, workers: int):
    if workers <= 1 or len(jobs) <= 1:
        for j in jobs:
            yield func(j)
        return
    ctx = mp.get_context("fork")
    with ctx.Pool(workers, maxtasksperchild=50) as pool:
        for r in pool.imap_unordered(func, jobs):
            yield r


# ------------------------------------------------------------------------------------------------------------------
# B
# ------------------------------------------------------------------------------------------------------------------
B_CORPORA = ("VMS-ZL3b", "VMS-IT2a", "LAT-R", "LAT-P", "ITA-V", "NAI-R", "NAI-L", "BANANA-V", "MONO-LAT")


def _b_corpus_job(name: str) -> dict:
    from methods import structure_eval as SE
    p = cache_path("B", f"corpus_{name}")
    if p.exists():
        return load(p)
    t0 = time.time()
    train, test = SE.corpus_parts(name)
    res = SE.evaluate_corpus(name, train, test, SE.seed_key(name), holm_family=name.startswith("VMS"))
    models = res.pop("_models")
    classes = res.pop("_classes_best")
    res["classes_best"] = classes
    if name == "VMS-ZL3b":
        res["class_description"] = SE.describe_classes(models["B1"], train, res["unit"])
        lp = {}
        for field in ("section", "hand"):
            hits, rows = 0, []
            for s in range(1, SE.N_CONTROL_SEEDS + 1):
                d = SE.label_perm(train, test, res["unit"], res["K"], models["B1"], field, s)
                key = "sec" if field == "section" else "hand"
                rows.append(d["deltas"][key])
                hits += int(d["deltas"][key]["lower_gt0"])
            lp[field] = {"hits": hits, "runs": rows}
        res["label_perm"] = lp
    if name == "BANANA-V":
        tr2, _te2 = SE.corpus_parts("BANANA-V2")
        from methods import hmm_structure as H
        s2 = H.corpus_to_seqs(tr2, unit=res["unit"])
        m2, _ = H.fit_best("B1", res["K"], s2, H.Vocab(s2.words), SE.rngs("R11|B|BANANA-V2|B1", SE.N_RESTARTS))
        a, n = SE.ari(classes, m2.type_classes(s2))
        res["ARI_translit_reference"] = {"ARI": a, "n_types": n}
    res["runtime_s"] = round(time.time() - t0, 1)
    dump(p, res)
    return res


def _b_control_job(job: tuple) -> dict:
    from methods import structure_eval as SE
    kind, s, K, unit = job
    p = cache_path("B", f"control_{kind}_{s}")
    if p.exists():
        return load(p)
    train, test = SE.corpus_parts("VMS-ZL3b")
    if kind == "NS":
        d = SE.null_shuf(train, test, unit, K, s)
    elif kind == "BAN":
        d = SE.banana_class(K, unit, s)
    else:
        raise ValueError(kind)
    out = {"kind": kind, "seed": s, **d}
    dump(p, out)
    return out


def stage_structure(workers: int) -> dict:
    from methods import structure_eval as SE
    log("B: corpus evaluations")
    res = {r["corpus"]: r for r in pool_map(_b_corpus_job, list(B_CORPORA), workers)}
    zl = res["VMS-ZL3b"]
    jobs = [("NS", s, zl["K"], zl["unit"]) for s in range(1, SE.N_CONTROL_SEEDS + 1)]
    jobs += [("BAN", s, zl["K"], zl["unit"]) for s in range(1, SE.N_CONTROL_SEEDS + 1)]
    log("B: NULL-SHUF-10 and BANANA-10")
    ctrl = list(pool_map(_b_control_job, jobs, workers))
    hits = {"NULL-SHUF-10": {"pos": 0, "dep": 0}, "BANANA-10": {"class": 0},
            "LABEL-PERM-10-section": {"sec": zl["label_perm"]["section"]["hits"]},
            "LABEL-PERM-10-hand": {"hand": zl["label_perm"]["hand"]["hits"]}}
    for c in ctrl:
        key = "NULL-SHUF-10" if c["kind"] == "NS" else "BANANA-10"
        for k, v in c["deltas"].items():
            hits[key][k] += int(v["lower_gt0"])
    a_tr, n_tr = SE.ari(zl["classes_best"], res["VMS-IT2a"]["classes_best"])
    ban = res["BANANA-V"]
    ban_ref = {"ARI_seed_median": ban["stability"]["ARI_seed_median"], "ARI_half": ban["stability"]["ARI_half"],
               "ARI_translit": ban["ARI_translit_reference"]["ARI"]}
    dec = SE.decide(zl, res["VMS-IT2a"], hits, a_tr, ban_ref)
    dec["ARI_translit_n_types"] = n_tr
    inv = {v: abs(res["MONO-LAT"]["bits"][v] - res["LAT-R"]["bits"][v]) for v in res["LAT-R"]["bits"]}
    dec["invariance_MONO_LAT"] = {"abs_diff_bits": inv, "passes": all(x < 1e-6 for x in inv.values())}
    same = {}
    for name in B_CORPORA:
        if name.startswith("VMS"):
            continue
        same[name] = {k: bool(v["lower_gt0"]) for k, v in res[name]["deltas"].items()}
    dec["same_dependency_in_controls"] = same
    out = {"corpora": {k: {kk: vv for kk, vv in v.items() if kk != "classes_best"} for k, v in res.items()},
           "controls_vms": {"hits": hits, "runs": ctrl}, "decision": dec}
    dump(OUT / "structure.json", out)
    return out


# ------------------------------------------------------------------------------------------------------------------
# C
# ------------------------------------------------------------------------------------------------------------------
def _c_job(job: tuple) -> dict:
    from calibration import protocol as CP
    label = CP.job_label(job)
    p = cache_path("C", label)
    if p.exists():
        return load(p)
    t0 = time.time()
    r = CP.run_job(job)
    r["runtime_s"] = round(time.time() - t0, 1)
    dump(p, r)
    return r


def stage_calibrate(workers: int) -> dict:
    from calibration import protocol as CP
    jobs = CP.calibration_jobs()
    log(f"C: calibration + null runs ({len(jobs)} solver runs × {3} restarts)")
    results = []
    t0 = time.time()
    for i, r in enumerate(pool_map(_c_job, jobs, workers), 1):
        results.append(r)
        if i % 25 == 0:
            log(f"   {i}/{len(jobs)} runs, {time.time() - t0:.0f} s")
    ev = CP.evaluate_calibration(results)
    slim = [{k: v for k, v in r.items() if k != "key"} for r in results]
    out = {"evaluation": ev, "runs": sorted(slim, key=lambda r: r["label"])}
    dump(OUT / "calibration.json", out)
    return out


def stage_solve(workers: int) -> dict:
    from calibration import protocol as CP
    from methods import substitution_solver as S
    cal = load(OUT / "calibration.json")["evaluation"]["per_variant_language"]
    passing = [(v["variant"], v["lang"]) for v in cal.values() if v["applied_to_vms"]]
    out = {"applied": [f"{v}|{l}" for v, l in passing], "candidates": {}}
    if not passing:
        out["note"] = "no (variant, language) pair passed calibration; the solver is not applied to the VMS"
        dump(OUT / "solve_vms.json", out)
        return out
    jobs = CP.vms_jobs(passing)
    log(f"C: VMS runs ({len(jobs)})")
    runs = list(pool_map(_c_job, jobs, workers))
    by = {}
    for r in runs:
        tr, un = r["what"].split("/")
        by.setdefault((r["variant"], r["lang"], un, tr), []).append(r)
    inputs = {}
    for v, lang in passing:
        tau = cal[f"{v}|{lang}"]["tau"]
        max_null = cal[f"{v}|{lang}"]["max_G_null"]
        for un in ("U1", "U2"):
            zl = sorted(by[(v, lang, un, "ZL3b")], key=lambda r: r["seed"])
            it = sorted(by[(v, lang, un, "IT2a")], key=lambda r: r["seed"])
            if (("ZL3b", un)) not in inputs:
                inputs[("ZL3b", un)] = CP.vms_input("ZL3b", un)
            inp = inputs[("ZL3b", un)]
            g_zl = [r["G_test"] for r in zl]
            g_it = [r["G_test"] for r in it]
            c1 = sum(g >= tau for g in g_zl) >= CP.MIN_SEEDS_OK
            agree = CP.mean_pairwise_agreement([r["key"] for r in zl], inp.train, v)
            c2 = agree >= CP.KEY_AGREE_MIN
            best_zl = max(zl, key=lambda r: r["train_score"])
            best_it = max(it, key=lambda r: r["train_score"])
            agree_tr = S.key_agreement(best_zl["key"], best_it["key"], inp.train, v)
            c3 = bool(sum(g >= tau for g in g_it) >= CP.MIN_SEEDS_OK and agree_tr >= CP.KEY_AGREE_MIN)
            c4 = bool(float(np.median(g_zl)) > max_null)
            cand = {"variant": v, "lang": lang, "units": un, "tau": tau, "G_test_ZL3b": g_zl, "G_test_IT2a": g_it,
                    "max_G_null": max_null, "C1": bool(c1), "key_agreement_seeds": agree, "C2": bool(c2),
                    "key_agreement_ZL3b_IT2a": agree_tr, "C3": c3, "C4": c4, "C5": None, "C6": None, "C7": None}
            if c1:
                cand["C5"] = _c5(v, lang, un, zl, best_zl, inp, tau, workers)
            if c1 and c2 and c3 and c4 and cand["C5"]["passes"]:
                cand["C6"] = _c6(best_zl, lang, v, inp)
            cand["all_C1_C6"] = bool(c1 and c2 and c3 and c4 and cand["C5"] and cand["C5"]["passes"]
                                     and cand["C6"] and cand["C6"]["passes"])
            cand["C7"] = None if not cand["all_C1_C6"] else "tools/reproduce_series7.sh"
            out["candidates"][f"{v}|{lang}|{un}"] = cand
    out["runs"] = [{k: val for k, val in r.items() if k != "key"} for r in runs]
    dump(OUT / "solve_vms.json", out)
    return out


def _c5(v, lang, un, zl_runs, best_zl, inp, tau, workers) -> dict:
    from calibration import protocol as CP
    jobs = [("vms", lang, f"ZL3b/{un}", s, v, True) for s in range(1, CP.N_SEEDS + 1)]
    for nul in CP.NULLS:
        jobs += [("null", lang, nul, s, v, True) for s in range(1, CP.N_SEEDS + 1)]
    scr = list(pool_map(_c_job, jobs, workers))
    real_null = {}
    for nul in CP.NULLS:
        real_null[nul] = [load(cache_path("C", CP.job_label(("null", lang, nul, s, v))))["G_test"]
                          for s in range(1, CP.N_SEEDS + 1)]
    g_real_vms = [r["G_test"] for r in sorted(zl_runs, key=lambda r: r["seed"])]
    g_scr_vms = [r["G_test"] for r in sorted([r for r in scr if r["kind"] == "vms"], key=lambda r: r["seed"])]
    d_vms = float(np.median(np.array(g_real_vms) - np.array(g_scr_vms)))
    d_null = {}
    for nul in CP.NULLS:
        g_s = [r["G_test"] for r in sorted([r for r in scr if r["what"] == nul], key=lambda r: r["seed"])]
        d_null[nul] = float(np.median(np.array(real_null[nul]) - np.array(g_s)))
    kp = CP.key_permutation_control(best_zl, inp, tau, v)
    ok_i = d_vms > max(d_null.values())
    return {"diff_real_minus_scrambled_VMS": d_vms, "diff_nulls": d_null, "i_passes": bool(ok_i),
            "key_permutation": kp, "passes": bool(ok_i and kp["passes"])}


def _c6(best_zl, lang, v, inp) -> dict:
    from analysis.stats import rng_for
    from calibration import protocol as CP
    from methods import generators as G
    from methods import ppc as P
    ctx = G.Context()
    vms_f = P.features(ctx_test(), "VMS-TEST-ZL3b")
    reps = []
    for r in range(1, CP.N_C6_REPS + 1):
        rng = rng_for(f"R11|C6|{best_zl['label']}|{r}")
        c = CP.inverse_cipher_corpus(best_zl, lang, v, inp.train, rng, ctx)
        reps.append(P.features(c, f"C6|{best_zl['label']}|{r}"))
    feats = {f: {"vms": vms_f[f], "reproduced": P.reproduced(vms_f[f], [x[f] for x in reps])} for f in P.FEATURES}
    n = sum(1 for x in feats.values() if x["reproduced"])
    return {"n_reproduced": n, "features": feats, "passes": n == len(P.FEATURES)}


def ctx_test():
    from controls import corpora_s7 as CS
    return CS.vms_part("test", "ZL3b")


# ------------------------------------------------------------------------------------------------------------------
# D
# ------------------------------------------------------------------------------------------------------------------
_CTX = None
_D6 = None


def _d_init(d6_params):
    global _CTX, _D6
    from methods import generators as G
    _CTX = G.Context()
    _D6 = d6_params


def _d_job(job: tuple) -> dict:
    from methods import generators as G
    from methods import ppc as P
    fam, lang, r = job
    p = cache_path("D", f"{fam}_{lang}_{r}")
    if p.exists():
        return load(p)
    global _CTX
    if _CTX is None:
        _CTX = G.Context()
    c = G.generate(fam, lang, r, _CTX, _D6)
    f = P.features(c, f"{fam}|{lang}|{r}")
    out = {"family": fam, "lang": lang, "r": r, "features": f}
    dump(p, out)
    return out


def stage_ppc(workers: int) -> dict:
    from methods import generators as G
    from methods import ppc_run as PR
    ctx = G.Context()
    p6 = OUT / "d6_fit.json"
    if p6.exists():
        d6 = load(p6)
    else:
        log("D: fitting D6 on VMS TRAIN")
        d6 = PR.fit_d6(ctx)
        dump(p6, d6)
    vms_f = PR.vms_features()
    jobs, skipped = PR.replicate_jobs(ctx)
    log(f"D: {len(jobs)} replicates")
    if workers <= 1:
        _d_init(d6["chosen"])
        rows = [_d_job(j) for j in jobs]
    else:
        mpctx = mp.get_context("fork")
        with mpctx.Pool(workers, initializer=_d_init, initargs=(d6["chosen"],)) as pool:
            rows = list(pool.imap_unordered(_d_job, jobs))
    reps = {}
    for r in rows:
        reps.setdefault(f"{r['family']}|{r['lang']}", []).append(r["features"])
    ev = PR.evaluate(vms_f["ZL3b"], reps)
    out = {"vms_features": vms_f, "d6_fit": d6["chosen"], "S_symbols": ctx.S, "skipped": skipped, **ev}
    dump(OUT / "ppc.json", out)
    return out


# ------------------------------------------------------------------------------------------------------------------
def final_conclusion() -> dict:
    return conclusion_from(load(OUT / "calibration.json")["evaluation"]["per_variant_language"],
                           load(OUT / "solve_vms.json"))


def conclusion_from(cal: dict, sol: dict) -> dict:
    """R11 §8: exactly one of the three registered conclusions, checked from 3 down to 1."""
    applied = [k for k, v in cal.items() if v["applied_to_vms"]]
    cands = [k for k, v in sol.get("candidates", {}).items() if v.get("all_C1_C6")]
    if cands:
        n, text = 3, "Kandydacka hipoteza odszyfrowania przeszła wszystkie wcześniej zarejestrowane kontrole"
    elif applied:
        n, text = 2, "Metoda wykrywa strukturę/statystykę, ale nie daje odczytu"
    else:
        n, text = 1, "Metoda nie przeszła kalibracji — nie stosujemy jej do VMS"
    return {"conclusion_number": n, "conclusion": text, "applied_pairs": applied, "candidates_all_criteria": cands}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("structure", "calibrate", "solve", "ppc", "report"))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    if not a.all and not a.stage:
        ap.error("--all or --stage")
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    # --all = the text stages; part E (illustration_analysis.run), ES7-1 (methods.exploratory_s7) and the report follow
    # separately (tools/reproduce_series7.sh runs everything in the registered order)
    stages = ["calibrate", "structure", "solve", "ppc"] if a.all else [a.stage]
    man_path = OUT / "manifest.json"
    man = load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "git_head_at_run": git("rev-parse", "HEAD"), "python": sys.version.split()[0],
                "numpy": np.__version__, "platform": platform.platform()})
    for st in stages:
        t0 = time.time()
        head_start = git("rev-parse", "HEAD")
        log(f"=== stage {st}")
        if st == "structure":
            stage_structure(a.workers)
        elif st == "calibrate":
            stage_calibrate(a.workers)
        elif st == "solve":
            stage_solve(a.workers)
        elif st == "ppc":
            stage_ppc(a.workers)
        elif st == "report":
            dump(OUT / "decisions.json", final_conclusion())
        entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "runtime_s": round(time.time() - t0, 1), "head_at_start": head_start, "head": git("rev-parse", "HEAD")}
        if st in man["stages"]:
            man.setdefault("history", []).append({"stage": st, **man["stages"][st]})
        man["stages"][st] = entry
        dump(man_path, man)
        if st == "report":
            from tools import make_report_s7
            make_report_s7.main()


if __name__ == "__main__":
    main()
