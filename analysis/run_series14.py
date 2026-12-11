"""Series 14 runner (registration R18, R18_SERIES14.md): plant drawing vs page text in the VMS herbal section.

    python -m analysis.run_series14 --stage check      # vector hashes, 119 pages, attributes from ZL3b (must pass)
    python -m analysis.run_series14 --stage calibrate  # K1 false alarms, K2 rule-generated text, K3 power
    python -m analysis.run_series14 --stage vms        # S-A, S-B on VMS (needs committed calibration), auxiliaries
    python -m analysis.run_series14 --stage report
    python -m analysis.run_series14 --all [--workers 2]

Gate: the commit that introduced R18_SERIES14.md must be a strict ancestor of the commit that added this file; the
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

from analysis import run_series8 as R8  # noqa: E402
from analysis import s12_core as C12  # noqa: E402
from analysis import s13_codicology as K  # noqa: E402
from analysis import s14_imagetext as X  # noqa: E402
from analysis.paths import RESULTS, ROOT, sha256, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import rng_for  # noqa: E402

PREREG = ROOT / "R18_SERIES14.md"
OUT = RESULTS / "series14"
CACHE = OUT / "cache"
STAGES = ("check", "calibrate", "k2ext", "vms", "report")
N_PERM_VMS = 10_000
N_PERM_CAL = 1000
N_K1, N_K2, N_K3 = 1000, 200, 1000
N_K2_EXT = 1000                 # R18 D1
K3_VARIANTS = [(k, m) for k in (10, 20) for m in (1, 2, 3)]
CHUNK = 25


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series14.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def cached(sub: str, label: str, fn):
    p = CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")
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


_D = None


def _data():
    global _D
    if _D is None:
        from analysis.controls import vms
        c = vms("all")
        u = K.units(c)
        h = X.herbal_pages(c, u)
        _D = {"corpus": c, "units": u, "h": h, "pages": X.page_tokens(c), "tester": X.Tester(h, h["crop"])}
    return _D


# ==================================================================================================================
def stage_check(workers: int) -> dict:
    if sha256(X.FEATURES) != X.SHA_FEATURES or sha256(X.FEATURES_META) != X.SHA_META:
        raise RuntimeError("series-7 image vectors differ from the registered hashes")
    d = _data()
    h = d["h"]
    from collections import Counter
    out = {"n_pages": len(h["docs"]), "strata": dict(Counter(h["strata"])), "quires": dict(Counter(h["quire"])),
           "n_allowed_pairs": int(X.allowed_mask(h).sum() // 2), "n_rows_B": int(d["tester"].rows.size),
           "passes": len(h["docs"]) == 119}
    R8.dump(OUT / "check.json", out)
    log(f"check: {out}")
    if not out["passes"]:
        raise RuntimeError("check failed")
    return out


def require_check() -> None:
    p = OUT / "check.json"
    if not p.exists() or not R8.load(p)["passes"]:
        raise RuntimeError("the series-14 check stage has not passed")


def _k1_job(start):
    def run():
        d = _data()
        res = []
        for i in range(start, min(N_K1, start + CHUNK)):
            pg = X.k1_pages(d["pages"], d["h"], rng_for(f"S14-K1|{i}"))
            r = d["tester"].test(X.text_sim(pg, d["h"]["docs"]), N_PERM_CAL, f"S14-K1-PERM|{i}")
            res.append({"i": i, "p_A": r["p_A"], "p_B": r["p_B"], "p_holm_A": r["p_holm_A"], "p_holm_B": r["p_holm_B"]})
        return res
    return cached("k1", str(start), run)


_TAB = None


def _k2_job(start):
    def run():
        global _TAB
        d = _data()
        if _TAB is None:
            _TAB = X.edit_table(d["corpus"])
        res = []
        for i in range(start, min(N_K2_EXT, start + CHUNK)):
            g = X.k2_corpus(d["corpus"], _TAB, rng_for(f"S14-K2|{i}"), f"VMS-K2-{i}")
            r = d["tester"].test(X.text_sim(X.page_tokens(g), d["h"]["docs"]), N_PERM_CAL, f"S14-K2-PERM|{i}")
            res.append({"i": i, "p_A": r["p_A"], "p_B": r["p_B"], "p_holm_A": r["p_holm_A"], "p_holm_B": r["p_holm_B"]})
        return res
    return cached("k2", str(start), run)


def _k3_job(spec):
    k, m, start = spec

    def run():
        d = _data()
        res = []
        for i in range(start, min(N_K3, start + CHUNK)):
            pg = X.k3_pages(d["pages"], d["h"], k, m, rng_for(f"S14-K3|{k}|{m}|{i}"))
            r = d["tester"].test(X.text_sim(pg, d["h"]["docs"]), N_PERM_CAL, f"S14-K3-PERM|{k}|{m}|{i}")
            res.append({"i": i, "p_holm_A": r["p_holm_A"], "p_holm_B": r["p_holm_B"]})
        return res
    return cached("k3", f"{k}|{m}|{start}", run)


def _axes(rows: list[dict], key: str) -> dict:
    return C12.axes(sum(1 for r in rows if r[key] < 0.01), len(rows), 0.01)


def stage_calibrate(workers: int) -> dict:
    require_check()
    k1 = [r for ch in _pool_map(_k1_job, list(range(0, N_K1, CHUNK)), workers) for r in ch]
    log("calibrate: K1 done")
    k2 = [r for ch in _pool_map(_k2_job, list(range(0, N_K2, CHUNK)), workers) for r in ch]
    log("calibrate: K2 done")
    k3 = {}
    jobs = [(k, m, s) for k, m in K3_VARIANTS for s in range(0, N_K3, CHUNK)]
    by: dict = {}
    for (k, m, s), ch in zip(jobs, _pool_map(_k3_job, jobs, workers)):
        by.setdefault((k, m), []).extend(ch)
    for (k, m), rows in by.items():
        both = sum(1 for r in rows if r["p_holm_A"] < 0.01 and r["p_holm_B"] < 0.01)
        k3[f"k{k}|m{m}"] = {"n": len(rows), "power_both": both / len(rows),
                            "power_A": sum(1 for r in rows if r["p_holm_A"] < 0.01) / len(rows),
                            "power_B": sum(1 for r in rows if r["p_holm_B"] < 0.01) / len(rows)}
    log("calibrate: K3 done")
    out = {"K1": {"n": len(k1), "S_A": _axes(k1, "p_A"), "S_B": _axes(k1, "p_B")},
           "K2": {"n": len(k2), "S_A": _axes(k2, "p_A"), "S_B": _axes(k2, "p_B")}, "K3": k3}
    ok = {"OGRANICZONA", "ZWALIDOWANA"}
    out["K1_passes"] = out["K1"]["S_A"]["strength"] in ok and out["K1"]["S_B"]["strength"] in ok
    out["K2_passes"] = out["K2"]["S_A"]["strength"] in ok and out["K2"]["S_B"]["strength"] in ok
    out["power_k20_m2"] = k3["k20|m2"]["power_both"]
    R8.dump(OUT / "calibration.json", out)
    log(f"calibrate: K1 {out['K1_passes']} K2 {out['K2_passes']} power(k20,m2) {out['power_k20_m2']}")
    return out


def stage_k2ext(workers: int) -> dict:
    """R18 D1: K2 extended to 1000 seeds (seeds 0-199 are the registered K2, reused from the cache)."""
    require_check()
    require_committed("results/series14/calibration.json", "calibration results")
    rows = [r for ch in _pool_map(_k2_job, list(range(0, N_K2_EXT, CHUNK)), workers) for r in ch]
    ok = {"OGRANICZONA", "ZWALIDOWANA"}
    out = {"n": len(rows), "S_A": _axes(rows, "p_A"), "S_B": _axes(rows, "p_B")}
    out["passes"] = out["S_A"]["strength"] in ok and out["S_B"]["strength"] in ok
    R8.dump(OUT / "k2ext.json", out)
    log(f"k2ext: S_A {out['S_A']['k']}/{out['n']} {out['S_A']['strength']}; S_B {out['S_B']['k']}/{out['n']} "
        f"{out['S_B']['strength']}; passes {out['passes']}")
    return out


# ==================================================================================================================
def stage_vms(workers: int) -> dict:
    require_check()
    require_committed("results/series14/calibration.json", "calibration results")
    require_committed("results/series14/k2ext.json", "extended K2 results (D1)")
    cal = R8.load(OUT / "calibration.json")
    k2x = R8.load(OUT / "k2ext.json")
    d = _data()
    h, c = d["h"], d["corpus"]
    docs = h["docs"]
    T1 = X.text_sim(d["pages"], docs)
    main = d["tester"].test(T1, N_PERM_VMS, "S14-PERM|T1|crop")
    T2 = X.jaccard_matrix([X.para_first(c).get(p, set()) for p in docs])
    T3 = X.cos_matrix(X.tfidf(X.bigrams(d["pages"]), docs, 0))
    aux = {"T2_crop": d["tester"].test(T2, N_PERM_VMS, "S14-PERM|T2|crop"),
           "T3_crop": d["tester"].test(T3, N_PERM_VMS, "S14-PERM|T3|crop"),
           "T1_full": X.Tester(h, h["full"]).test(T1, N_PERM_VMS, "S14-PERM|T1|full")}
    sens = X.partial_spearman(h, h["crop"], T1)
    det = main["p_holm_A"] < 0.01 and main["p_holm_B"] < 0.01
    calib_ok = cal["K1_passes"] and cal["K2_passes"]
    if det and calib_ok:
        decision = "ZWIĄZEK OBRAZ–TEKST WYKRYTY"
    elif not det and calib_ok and cal["power_k20_m2"] >= 0.8:
        decision = "NIEWYKRYTY"
    else:
        decision = "NIEROZSTRZYGNIĘTE"
    calib_d1 = cal["K1_passes"] and k2x["passes"]
    if det and calib_d1:
        decision_d1 = "ZWIĄZEK OBRAZ–TEKST WYKRYTY"
    elif not det and calib_d1 and cal["power_k20_m2"] >= 0.8:
        decision_d1 = "NIEWYKRYTY"
    else:
        decision_d1 = "NIEROZSTRZYGNIĘTE"
    top = []
    if det:
        from scipy.stats import rankdata
        tst = d["tester"]
        iu, sel = tst.iu, tst.pairs
        ri, rt = rankdata(tst.I[iu][sel]), rankdata(T1[iu][sel])
        ii, jj = iu[0][sel], iu[1][sel]
        order = np.argsort(-(ri * rt))[:20]
        for k in order:
            a, b = docs[ii[k]], docs[jj[k]]
            common = sorted(set(d["pages"][a]) & set(d["pages"][b]))
            top.append({"pages": [a, b], "image_sim": float(tst.I[ii[k], jj[k]]), "text_sim": float(T1[ii[k], jj[k]]),
                        "common_types": common[:30]})
    out = {"T1_crop": main, "auxiliary": aux, "sensitivity": sens, "decision": decision, "calibration_ok": calib_ok,
           "decision_supplementary_D1": decision_d1, "calibration_ok_D1": calib_d1,
           "power_k20_m2": cal["power_k20_m2"], "candidate_pairs": top}
    R8.dump(OUT / "vms.json", out)
    log(f"vms: S_A={main['S_A']:.4f} p={main['p_A']:.4f}; S_B={main['S_B']:.4f} p={main['p_B']:.4f}; {decision}; "
        f"D1: {decision_d1}")
    return out


def stage_report(workers: int) -> dict:
    for f in ("check", "calibration", "k2ext", "vms"):
        require_committed(f"results/series14/{f}.json", f"{f} results")
    subprocess.run([sys.executable, "-m", "tools.make_report_s14"], cwd=ROOT, check=True)
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series14", *sys.argv[1:]])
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
    fns = {"check": stage_check, "calibrate": stage_calibrate, "k2ext": stage_k2ext, "vms": stage_vms,
           "report": stage_report}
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
