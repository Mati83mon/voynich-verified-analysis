"""Series 24 runner (registration R28, R28_SERIES24.md): the series-20 tournament with eight more natural languages.

    python -m analysis.run_series24 --stage check       # pools, REP/TGT overlap, alphabets, configuration list (no VMS features)
    python -m analysis.run_series24 --stage reps        # 20 TRAIN-size + 40 TEST-size replicates per configuration
    python -m analysis.run_series24 --stage targets     # C1 (110) and C2 (150) pseudo-VMS pairs
    python -m analysis.run_series24 --stage calibrate   # tournament on every target (needs committed reps and targets)
    python -m analysis.run_series24 --stage vms         # VMS features and decision (needs committed calibration)
    python -m analysis.run_series24 --stage report

Gate: the commit that introduced R28_SERIES24.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact. Replicates
and targets are cached in results/series24/cache/ (one JSON per configuration / target).
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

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
from collections import Counter  # noqa: E402

import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis import s12_core as C12  # noqa: E402
from analysis import s20_tournament as T  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import rng_for  # noqa: E402

PREREG = ROOT / "R28_SERIES24.md"
OUT = RESULTS / "series24"
REP_SRC, TGT_SRC = "s17rep", "s17tgt"
CACHE = OUT / "cache"
STAGES = ("check", "reps", "targets", "calibrate", "vms", "report")
N_C1 = 10
N_C2 = 25
C1_MIN_RATE = 0.75
MAX_FALSE = 0.05
C1_FAMILY_MIN = 7
_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        from methods import s24_languages as M
        _CTX = M.Ctx16()
    return _CTX


S20_CACHE = RESULTS / "series20" / "cache" / "reps"


def grid19() -> list:
    """R28 §3: the 326 configurations of series 20 and the 80 new-language ones (name kept from the series-19 runner)."""
    from methods import s24_languages as M
    return M.grid()


def by_label19() -> dict:
    return {c.label: c for c in grid19()}


def rep_path(label: str):
    """R28 §3: the series-20 configurations use the series-20 replicates (seeds R24); new languages the series-24 cache."""
    from methods import s24_languages as M
    if by_label19()[label].lang not in M.NEW_LANGS:
        return S20_CACHE / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")
    return cpath("reps", label)


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series24.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def cpath(sub: str, label: str):
    return CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")


def _pool(fn, jobs, workers):
    if workers <= 1:
        for j in jobs:
            yield fn(j)
        return
    with mp.get_context("fork").Pool(workers, maxtasksperchild=10) as pool:
        yield from pool.imap_unordered(fn, jobs, chunksize=1)


def features(c, label: str) -> dict:
    from methods import s20_features as F
    return F.features(c, label)


# ==================================================================================================================
# check
# ==================================================================================================================
def stage_check(workers: int) -> dict:
    from controls import languages as L
    from methods import s24_languages as M
    from methods import s17_plaintext as P17
    for lang in L.LANGS:
        alpha = set(L.alphabet(lang))
        for src in P17.SOURCES:
            letters = {ch for w in P17.pool_words(lang, src) for ch in w}
            bad = sorted(letters - alpha)
            if bad:
                raise RuntimeError(f"{lang}/{src}: letters outside the alphabet {bad[:10]}")
            if lang == "ARA":
                for ch in letters:
                    M.letter_value(ch, lang)
    pools = P17.describe()
    overlap = P17.overlap_check()
    s17 = R8.load(RESULTS / "series17" / "check.json")      # R22 §2 / R23 §2: the series-17 pools, unchanged
    def norm(x):
        return json.loads(json.dumps(x, default=R8._json_default))
    if norm(pools) != s17["pools"] or norm(overlap) != s17["rep_tgt_shared_8grams"]:
        raise RuntimeError("plaintext pools differ from series 17")
    g = grid19()
    c = ctx()
    out = {"n_configs": len(g), "per_family": dict(Counter(x.family for x in g)),
           "labels_sha256": hashlib.sha256("\n".join(sorted(x.label for x in g)).encode()).hexdigest(), "n_tokens": c.n, "n_units": len(c.units),
           "units": c.units, "n_sigma": len(c.sigma), "n_types": int(len(c.type_lens)),
           "line_length_mean": float(np.mean(c.line_lengths)), "para_size_mean": float(np.mean(c.para_sizes)),
           "shares": c.shares, "pools": pools, "rep_tgt_shared_8grams": overlap,
           "new_language_pools": M.describe(), "passes": len(g) == 406}
    R8.dump(OUT / "check.json", out)
    log(f"check: {len(g)} configurations, {len(c.units)} units, {len(c.sigma)} strings; passes {out['passes']}")
    if not out["passes"]:
        raise RuntimeError("check failed")
    return out


# ==================================================================================================================
# reps
# ==================================================================================================================
def _rep_job(label: str) -> str:
    p = rep_path(label)
    if p.exists():
        return label
    from methods import s24_languages as M
    if by_label19()[label].lang not in M.NEW_LANGS:
        raise RuntimeError(f"{label}: series-20 replicates missing ({p})")
    cfg = by_label19()[label]
    t0 = time.time()
    res = {"label": label, "train": [], "test": []}
    for part, n in (("train", T.N_TRAIN_REPS), ("test", T.N_TEST_REPS)):
        for r in range(n):
            name = f"R28|{label}|{part}|{r}"
            c = M.sample(cfg, ctx(), part, REP_SRC, rng_for(name), name)
            res[part].append(features(c, name))
    res["runtime_s"] = round(time.time() - t0, 1)
    R8.dump(p, res)
    return label


def stage_reps(workers: int) -> dict:
    require_committed("results/series24/check.json", "check stage")
    labels = [c.label for c in grid19()]
    done = 0
    for lb in _pool(_rep_job, labels, workers):
        done += 1
        if done % 20 == 0:
            log(f"reps: {done}/{len(labels)} ({lb})")
    rt = [R8.load(rep_path(lb))["runtime_s"] for lb in labels]
    out = {"n_configs": len(labels), "n_samples": len(labels) * (T.N_TRAIN_REPS + T.N_TEST_REPS)}
    R8.dump(OUT / "reps.json", out)                     # deterministic; run times only in the log (I6)
    log(f"reps: {out}; runtime of the cached configurations {sum(rt):.0f} s total, max {max(rt):.0f} s")
    return out


def load_reps() -> dict:
    out = {}
    for c in grid19():
        r = R8.load(rep_path(c.label))
        out[c.label] = {"train": r["train"], "test": r["test"]}
    return out


# ==================================================================================================================
# targets
# ==================================================================================================================
def c1_specs() -> list[tuple]:
    from methods import s24_languages as M
    g = grid19()
    specs = []
    for fam in M.FAMILIES:
        cfgs = [c.label for c in g if c.family == fam]
        rng = rng_for(f"R28|C1|{fam}")
        for i in range(N_C1):
            specs.append(("C1", fam, i, cfgs[int(rng.integers(len(cfgs)))]))
    return specs


def c2_specs() -> list[tuple]:
    from methods import s24_languages as M
    return [("C2", k, i, None) for k in M.C2_TYPES for i in range(N_C2)]


def _target_job(spec) -> str:
    kind, fam, i, label = spec
    tag = f"{kind}_{fam}_{i}"
    p = cpath("targets", tag)
    if p.exists():
        return tag
    from methods import s24_languages as M
    name = f"R28|{kind}|{fam}|{i}"
    rng = rng_for(name)
    if kind == "C1":
        a, b = M.pseudo_pair(by_label19()[label], ctx(), rng, name, TGT_SRC)
    else:
        a, b = M.c2_pair(fam, ctx(), rng, name, TGT_SRC)
    R8.dump(p, {"kind": kind, "family": fam, "i": i, "config": label,
                "train": features(a, name + ":train"), "test": features(b, name + ":test")})
    return tag


def stage_targets(workers: int) -> dict:
    require_committed("results/series24/check.json", "check stage")
    specs = c1_specs() + c2_specs()
    for _ in _pool(_target_job, specs, workers):
        pass
    out = {"n_C1": sum(s[0] == "C1" for s in specs), "n_C2": sum(s[0] == "C2" for s in specs),
           "C1_configs": {f"{s[1]}_{s[2]}": s[3] for s in specs if s[0] == "C1"}}
    R8.dump(OUT / "targets.json", out)
    log(f"targets: C1 {out['n_C1']}, C2 {out['n_C2']}")
    return out


def load_targets() -> list[dict]:
    return [R8.load(cpath("targets", f"{s[0]}_{s[1]}_{s[2]}")) for s in c1_specs() + c2_specs()]


# ==================================================================================================================
# calibrate
# ==================================================================================================================
def tournaments() -> dict:
    reps = load_reps()
    cfgs = by_label19()
    return {prof: T.Reps(reps, cfgs, prof) for prof in T.PROFILES}


def _cp(k: int, n: int) -> list[float]:
    lo, hi = C12.clopper_pearson(k, n)
    return [lo, hi]


def stage_calibrate(workers: int) -> dict:
    require_committed("results/series24/reps.json", "reps stage")
    require_committed("results/series24/targets.json", "targets stage")
    from methods import s24_languages as M
    tours = tournaments()
    tg = load_targets()
    out = {}
    for prof, tour in tours.items():
        rows = []
        for t in tg:
            r = tour.run(t["train"], t["test"])
            rows.append({"kind": t["kind"], "family": t["family"], "i": t["i"], "config": t["config"],
                         "winner": r["winner"], "best": r["best"], "margin": r["margin"],
                         "best_adequacy": r["families"][r["best"]]["adequacy"],
                         "true_adequacy": r["families"][t["family"]]["adequacy"] if t["kind"] == "C1" else None,
                         "true_rank": r["ranking"].index(t["family"]) + 1 if t["kind"] == "C1" else None})
        c1 = [x for x in rows if x["kind"] == "C1"]
        c2 = [x for x in rows if x["kind"] == "C2"]
        hits = sum(x["winner"] == x["family"] for x in c1)
        wrong = sum(x["winner"] is not None and x["winner"] != x["family"] for x in c1)
        c2f = sum(x["winner"] is not None for x in c2)
        per_fam = {f: {"hits": sum(x["winner"] == f for x in c1 if x["family"] == f),
                       "n": sum(x["family"] == f for x in c1),
                       "best_is_true": sum(x["best"] == f for x in c1 if x["family"] == f)} for f in M.FAMILIES}
        conf = {f: dict(Counter(str(x["winner"]) for x in c1 if x["family"] == f)) for f in M.FAMILIES}
        c2t = {k: dict(Counter(str(x["winner"]) for x in c2 if x["family"] == k)) for k in M.C2_TYPES}
        res = {"C1": {"n": len(c1), "hits": hits, "rate": hits / len(c1), "cp": _cp(hits, len(c1)),
                      "wrong": wrong, "wrong_rate": wrong / len(c1), "wrong_cp": _cp(wrong, len(c1)),
                      "per_family": per_fam, "confusion": conf},
               "C2": {"n": len(c2), "false": c2f, "rate": c2f / len(c2), "cp": _cp(c2f, len(c2)), "per_type": c2t},
               "rows": rows}
        res["passes"] = bool(res["C1"]["rate"] >= C1_MIN_RATE and res["C1"]["wrong_rate"] <= MAX_FALSE
                             and res["C2"]["rate"] <= MAX_FALSE)
        out[prof] = res
        log(f"calibrate {prof}: C1 {hits}/{len(c1)} wrong {wrong}; C2 false {c2f}/{len(c2)}; passes {res['passes']}")
    R8.dump(OUT / "calibration.json", out)
    return out


# ==================================================================================================================
# vms
# ==================================================================================================================
def vms_features() -> dict:
    from analysis import s13_codicology as K13
    from analysis.controls import vms
    from methods import s24_languages as M
    split = json.loads(M.SPLIT.read_text(encoding="utf-8"))
    out = {}
    for tr, fn in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        full = vms("all", fn)
        out[tr] = {part: features(K13.subcorpus(full, split[part], f"VMS:{tr}:{part}"), f"R28|VMS|{tr}|{part}")
                   for part in ("train", "test")}
    return out


def stage_vms(workers: int) -> dict:
    require_committed("results/series24/calibration.json", "calibration")
    cal = R8.load(OUT / "calibration.json")
    tours = tournaments()
    reps = load_reps()
    vf = vms_features()
    out = {"features": vf, "results": {}}
    for tr in vf:
        out["results"][tr] = {}
        for prof, tour in tours.items():
            r = tour.run(vf[tr]["train"], vf[tr]["test"])
            for f, v in r["families"].items():
                v["count95"] = T.count95(vf[tr]["test"], reps[v["config"]]["test"])
                rows = reps[v["config"]]["test"]
                x = vf[tr]["test"]
                v["outside"] = {k: ("poniżej" if x[k] < min(q[k] for q in rows) else "powyżej")
                                for k in T.PROFILES[prof]
                                if x[k] < min(q[k] for q in rows) or x[k] > max(q[k] for q in rows)}
            out["results"][tr][prof] = r
    dec = {}
    for prof in T.PROFILES:
        r = out["results"]["ZL3b"][prof]
        c = cal[prof]
        w = r["winner"]
        if w is not None and c["passes"] and c["C1"]["per_family"][w]["hits"] >= C1_FAMILY_MIN:
            d = f"ZGODNY Z PROFILEM: {w}"
        elif w is None and c["passes"]:
            d = "ŻADNA Z BADANYCH RODZIN"
        else:
            d = "NIEROZSTRZYGNIĘTE"
        dec[prof] = {"decision": d, "winner": w, "best": r["best"], "margin": r["margin"],
                     "best_adequacy": r["families"][r["best"]]["adequacy"], "calibration_passes": c["passes"]}
    out["decision"] = dec
    R8.dump(OUT / "vms.json", out)
    log(f"vms: {dec}")
    return out


def stage_report(workers: int) -> dict:
    for f in ("check.json", "reps.json", "targets.json", "calibration.json", "vms.json"):
        require_committed(f"results/series24/{f}", f)
    subprocess.run([sys.executable, "-m", "tools.s24_es1"], cwd=ROOT, check=True)        # R28 §5
    subprocess.run([sys.executable, "-m", "tools.make_report_s24"], cwd=ROOT, check=True)
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series24", *sys.argv[1:]])
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=STAGES, required=True)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"check": stage_check, "reps": stage_reps, "targets": stage_targets, "calibrate": stage_calibrate,
           "vms": stage_vms, "report": stage_report}
    t0 = time.time()
    head = git("rev-parse", "HEAD")
    log(f"=== stage {a.stage}")
    fns[a.stage](a.workers)
    entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
    if a.stage in man["stages"]:
        man.setdefault("history", []).append({"stage": a.stage, **man["stages"][a.stage]})
    man["stages"][a.stage] = entry
    R8.dump(man_path, man)


if __name__ == "__main__":
    main()
