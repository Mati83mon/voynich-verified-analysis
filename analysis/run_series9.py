"""Series 9 runner (registration R13, R13_SERIES9.md).

    python -m analysis.run_series9 --stage audit [--workers 2]     # phase 0.5: LM domain audit (m1-m5)
    python -m analysis.run_series9 --stage p1_cal                  # plan 1: calibration of the periodicity test
    python -m analysis.run_series9 --stage p1_vms                  # plan 1: VMS (requires committed p1_cal)
    python -m analysis.run_series9 --stage quire_train             # plan 5: quire split + series-1 pipeline, TRAIN
    python -m analysis.run_series9 --stage quire_test              # plan 5: TEST (requires committed quire_train)
    python -m analysis.run_series9 --stage units_3a                # plan 3a: morph counts per unit inventory
    python -m analysis.run_series9 --all [--workers 2]             # every stage, in order

Gate: the commit that introduced R13_SERIES9.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact. Plan stages
additionally require committed phase-0.5 results (results/series9/lm_audit.json). Every decoder run is cached in
results/series9/cache/.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402

import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402

PREREG = ROOT / "R13_SERIES9.md"
OUT = RESULTS / "series9"
CACHE = OUT / "cache"
STAGES = ("audit", "p1_cal", "p1_vms", "quire_train", "quire_test", "units_3a")


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series9.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def require_audit_committed() -> None:
    require_committed("results/series9/lm_audit.json", "phase 0.5 results (R13: no plan calibration before them)")


def cache_path(sub: str, label: str):
    import re
    return CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")


def _cached(sub: str, label: str, fn, arg):
    p = cache_path(sub, label)
    if p.exists():
        return R8.load(p)
    t0 = time.time()
    res = fn(arg)
    res["runtime_s"] = round(time.time() - t0, 1)
    R8.dump(p, res)
    msg = f"{label}: G_test={res['G_test']:.3f}" if "G_test" in res else f"{label}: {res.get('reason', 'done')}"
    if "CER_test" in res:
        msg += f" CER_test={res['CER_test']:.3f}"
    log(msg + f" ({res['runtime_s']} s)")
    return res


# ------------------------------------------------------------------------------------------------------------------
def _m3(job):
    from methods import lm_audit as A
    return _cached("m3", f"R13|A|m3|{job[0]}|{job[1]}|{job[2]}", A.m3_job, job)


def _p9(job):
    from calibration import protocol_s9 as P9
    return _cached("A9", P9.job_label(job), P9.run_job, job)


def _run(fn, jobs, workers):
    out = list(R8.pool_map(fn, jobs, workers))
    return out


def _slim(r: dict) -> dict:
    return {k: v for k, v in r.items() if k not in ("key", "seg", "dec_test")}


def stage_audit(workers: int) -> dict:
    from calibration import protocol_s9 as P9
    from methods import lm_audit as A
    res = {"m1_m2": A.m1_m2()}
    log("m1/m2 done")
    m3 = _run(_m3, A.M3_JOBS, workers)
    res["m3"] = [_slim(r) for r in m3]
    cal, vms, runs = {}, {}, []
    s8 = R8.load(RESULTS / "series8" / "calibration.json")["per_language"]["LAT"]
    null_max_all = [s8["max_G_null"]]
    for model in A.NEW_LAT_MODELS:
        rows = _run(_p9, P9.calibration_jobs(model), workers)
        runs += [_slim(r) for r in rows]
        cal[model] = P9.evaluate_model(rows)
        null_max_all.append(cal[model]["max_G_null"])
        log(f"{model}: passes={cal[model]['passes']} tau={cal[model]['tau']}")
    all_null_max = max(null_max_all)
    for model in A.NEW_LAT_MODELS:
        if not cal[model]["applied_to_vms"]:
            vms[model] = {"applied": False}
            continue
        rows = _run(_p9, P9.vms_jobs(model), workers)
        cal_rows = [r for r in runs if r["model"] == model]
        ev = P9.evaluate_vms_model(cal[model], rows + cal_rows)
        if ev.get("V1"):
            extra = _run(_p9, P9.v5_jobs(model), workers)
            ev = P9.evaluate_vms_model(cal[model], rows + cal_rows + extra)
            runs += [_slim(r) for r in extra]
        g = P9.guard(ev, all_null_max)
        hk3 = None
        if all(ev.get(k) for k in ("V1", "V2", "V3", "V4", "V5")) and g["ok"]:
            hk3 = _hk3_model(model, rows)
        vms[model] = {"applied": True, "evaluation": ev, "guard": g, "H-K3": hk3,
                      "candidate": bool(hk3 is not None and hk3.get("positive")),
                      "runs": [_slim(r) for r in rows]}
    res.update({"calibration": cal, "vms": vms, "calibration_runs": runs, "s8_lat_p": {
        "tau": s8["tau"], "max_G_null": s8["max_G_null"], "min_G_true_success": s8["min_G_true_success"]},
        "all_lat_null_max": all_null_max})
    R8.dump(OUT / "lm_audit.json", res)
    return res


def _hk3_model(model: str, vms_rows: list[dict]) -> dict:
    """R12 §4.4 / R13 §A.3: H-K3 calibration (synthetic zodiac pages, K4/K5 seed 1) and test with this model's key."""
    from analysis.stats import rng_for
    from calibration import protocol_s9 as P9
    from calibration import verbose_ciphers as VC
    from controls import corpora_s7 as CS
    from controls import languages as L
    from cribs import hk3 as H3
    from cribs import zodiac as Z
    from cribs.lists import CRIB_LISTS, HK3_LISTS, SIGNS, SYNTH_PAGE_SIZES
    from methods import verbose_decoder as VD
    lang = "LAT"
    names = H3.names_for(lang)
    inv = {i + 1: c for i, c in enumerate(VC.alphabet(lang))}

    def segmenter(train_tokens, label, seg):
        mdl = VD.MDLSeg(Counter(train_tokens))
        mdl.fit(VD.int_seed(f"{label}|mdl"))
        return VD.Segmenter(mdl, seg)

    def texts(pages, key, segf, fb):
        return ["".join(inv[x] for d in VD.decode(VD.units_of(pg, segf), key, fb) for x in d) for pg in pages]

    calib = {}
    words = list(L.calibration_plaintext(lang).test)
    for fam in ("K4", "K5"):
        job = ("cal", fam, lang, 1, model)
        run = R8.load(cache_path("A9", P9.job_label(job)))
        inp = VC.calibration_input(fam, lang, 1)
        segf = segmenter(inp.train, P9.job_label(job), run["seg"])
        hits = 0
        for rep in range(1, H3.N_CAL + 1):
            rng = rng_for(f"R13|A|K3cal|{model}|{fam}|{rep}")
            pages = []
            for i, n in enumerate(SYNTH_PAGE_SIZES):
                a = int(rng.integers(0, len(words) - n))
                pg = list(words[a:a + n])
                pg[int(rng.integers(0, n))] = CRIB_LISTS[HK3_LISTS[lang][0]][i][0]
                letters = VC.letters_of(lang, pg)
                if fam == "K4":
                    toks, _ = VC.k4_encrypt(letters, VC.int_seed(f"R13|A|K3cal|K4|{model}|{rep}|{i}"))
                else:
                    tab = VC.k5_tables(VC.alphabet(lang), rng_for(f"R12|A|K5|key|{lang}|1"))
                    toks, _ = VC.k5_encrypt(letters, tab, rng_for(f"R13|A|K3cal|K5|{model}|{rep}|{i}"))
                pages.append(toks)
            hits += int(H3.test(names, texts(pages, run["key"], segf, run["log"]["fallback_letter"]),
                                f"R13|A|K3cal|null|{model}|{fam}|{rep}")["positive"])
        calib[fam] = {"detected": hits, "n": H3.N_CAL, "passes": hits >= H3.POWER_MIN}
    if not all(v["passes"] for v in calib.values()):
        return {"calibration": calib, "computed_on_vms": False, "positive": False}
    best = max((r for r in vms_rows if r["what"] == "ZL3b"), key=lambda r: r["G_test"])
    segf = segmenter(CS.vms_part("train", "ZL3b").tokens(), best["label"], best["seg"])
    st = Z.sign_tokens("ZL3b")
    r = H3.test(names, texts([list(st[s]) for s in SIGNS], best["key"], segf, best["log"]["fallback_letter"]),
                f"R13|A|K3|{model}")
    return {"calibration": calib, "computed_on_vms": True, **r}


# ------------------------------------------------------------------------------------------------------------------
# plan 1 (R13 §B)
# ------------------------------------------------------------------------------------------------------------------
def _p1(job):
    from calibration import protocol_s9_p1 as P1
    p = cache_path("p1", P1.job_label(job))
    if p.exists():
        return R8.load(p)
    t0 = time.time()
    res = P1.run_job(job)
    res["runtime_s"] = round(time.time() - t0, 1)
    R8.dump(p, res)
    log(f"{P1.job_label(job)} done ({res['runtime_s']} s)")
    return res


def stage_p1_cal(workers: int) -> dict:
    from calibration import protocol_s9_p1 as P1
    rows = _run(_p1, P1.cipher_jobs(), workers)
    rows.sort(key=lambda r: r["label"])
    ev = P1.evaluate_calibration(rows)
    out = {"evaluation": ev, "rows": rows}
    R8.dump(OUT / "p1_calibration.json", out)
    log(f"p1 calibration: passing pairs {ev['passing_pairs']}")
    return out


def stage_p1_vms(workers: int) -> dict:
    from calibration import protocol_s9_p1 as P1
    from methods import periodicity as PD
    require_committed("results/series9/p1_calibration.json", "plan 1 calibration")
    cal = R8.load(OUT / "p1_calibration.json")["evaluation"]
    rows = _run(_p1, P1.vms_jobs([tuple(x) for x in cal["passing_pairs"]]), workers)
    rows.sort(key=lambda r: r["label"])
    descr = {}
    for tr in P1.TRANSLITS:                                 # descriptive only (R13 §B.1 'Opisowo'; D2 (iv))
        paras = P1.vms_paragraphs(tr)
        for u in PD.UNITS:
            ps = PD.build_stream(paras, u)
            st = PD._starts(ps.tok_len, np.arange(len(ps.tok_len)))
            ics = {v: PD.ic_profile(ps.sym, PD.positions(ps, v, st), ps.A) for v in PD.VARIANTS}
            prof = {v: PD.d_stat(ics[v]) for v in PD.VARIANTS}
            descr[f"{tr}|{u}"] = {"F": float(ics["C"][0] * ps.A), "IC1": float(ics["C"][0]),
                                  "A": ps.A, "N": int(len(ps.sym)),
                                  "R": {v: [float(x) for x in prof[v][2]] for v in PD.VARIANTS},
                                  "D": {v: prof[v][0] for v in PD.VARIANTS},
                                  "p_at_max": {v: prof[v][1] for v in PD.VARIANTS}, **PD.describe(ps)}
    out = {"evaluation": P1.evaluate_vms(cal, rows), "rows": rows, "descriptive": descr}
    R8.dump(OUT / "p1_vms.json", out)
    log(f"p1 VMS: H-P positive = {out['evaluation']['H-P_positive']}")
    return out


# ------------------------------------------------------------------------------------------------------------------
# plan 5 (R13 §C)
# ------------------------------------------------------------------------------------------------------------------
QUIRE_DIR = OUT / "quire"


def _series1_with_quire_split(stage: str) -> dict:
    """Run the unchanged series-1 pipeline (analysis.run_all) with the quire split in place of the folio split."""
    import analysis.split as SP
    from analysis import run_all as RA
    from analysis.corpus import describe
    from analysis.paths import write_json
    from methods import quire_split as QS
    qs = QS.load_or_create()
    out_dir = QUIRE_DIR / stage
    out_dir.mkdir(parents=True, exist_ok=True)
    orig = SP.load_split
    SP.load_split = lambda: {"train": qs["train"], "test": qs["test"]}
    try:
        C = RA.corpora_for(stage)
        write_json({k: describe(v) for k, v in C.items()}, out_dir / "corpora.json")
        steps = [("H1", lambda: RA.run_h1(C, stage)), ("H2", lambda: RA.run_h2(C)), ("H3", lambda: RA.run_h3(C, stage)),
                 ("H4", lambda: RA.run_h4(C, stage)), ("H5", lambda: RA.run_h5(C, stage)),
                 ("H8", lambda: RA.run_h8(C, stage)), ("H9", lambda: RA.run_h9(stage)),
                 ("H10", lambda: RA.run_h10(C, stage)), ("H11", lambda: RA.run_h11(C, stage)),
                 ("H12", lambda: RA.run_h12(C, stage))]
        R = {}
        for name, fn in steps:
            t = time.time()
            R[name] = fn()
            write_json(R[name], out_dir / f"{name}.json")
            log(f"quire {stage} {name} done in {time.time() - t:.1f}s")
        res = {"stage": stage, "split": {k: qs[k] for k in ("quires_train", "quires_test", "train_share")}}
        if stage == "test":
            dec = RA.decide(R)
            write_json(dec, out_dir / "decisions.json")
            res["comparison"] = QS.compare_decisions(R8.load(RESULTS / "test" / "decisions.json"), dec)
        R8.dump(out_dir / "summary.json", res)
        return res
    finally:
        SP.load_split = orig


def stage_quire_train(workers: int) -> dict:
    return _series1_with_quire_split("train")


def stage_quire_test(workers: int) -> dict:
    require_committed("results/series9/quire/train/summary.json", "plan 5 TRAIN stage")
    return _series1_with_quire_split("test")


# ------------------------------------------------------------------------------------------------------------------
# plan 3a (R13 §D.2)
# ------------------------------------------------------------------------------------------------------------------
def _u3a(job):
    from methods import unit_inventories as UI
    p = cache_path("u3a", UI.job_label(job))
    if p.exists():
        return R8.load(p)
    t0 = time.time()
    res = UI.morph_count_job(job)
    res["runtime_s"] = round(time.time() - t0, 1)
    R8.dump(p, res)
    log(f"{UI.job_label(job)}: morphs={res['n_morphs']} ({res['runtime_s']} s)")
    return res


def stage_units_3a(workers: int) -> dict:
    from methods import unit_inventories as UI
    rows = _run(_u3a, UI.jobs(), workers)
    rows.sort(key=lambda r: r["label"])
    out = {"gate": UI.evaluate_gate(rows), "rows": rows}
    R8.dump(OUT / "units_3a.json", out)
    log(f"3a gate: {out['gate']['opened']}")
    return out


# ------------------------------------------------------------------------------------------------------------------
def main() -> None:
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
    man.update({**gate, "git_head_at_run": git("rev-parse", "HEAD"), "python": sys.version.split()[0],
                "numpy": np.__version__, "platform": platform.platform()})
    for st in stages:
        t0 = time.time()
        head = git("rev-parse", "HEAD")
        log(f"=== stage {st}")
        if st != "audit":
            require_audit_committed()
        {"audit": stage_audit, "p1_cal": stage_p1_cal, "p1_vms": stage_p1_vms, "quire_train": stage_quire_train,
         "quire_test": stage_quire_test, "units_3a": stage_units_3a}[st](a.workers)
        entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
        if st in man["stages"]:
            man.setdefault("history", []).append({"stage": st, **man["stages"][st]})
        man["stages"][st] = entry
        R8.dump(man_path, man)


if __name__ == "__main__":
    main()
