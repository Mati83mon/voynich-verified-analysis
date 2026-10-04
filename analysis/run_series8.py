"""Series 8 runner (registration R12, file R12_VERBOSE_CRIB.md): verbose-cipher decoder VD (method A) and cribs from
inside the manuscript (method B).

    python -m analysis.run_series8 --all [--workers 2]                 # calibrate, vms, cribs, report
    python -m analysis.run_series8 --stage calibrate|vms|cribs|report [--workers 2]
    bash tools/reproduce_series8.sh

The gate refuses to run unless the commit that introduced R12_VERBOSE_CRIB.md is a strict ancestor of the commit that
added this file, the registration text of that commit is still a byte prefix of the current file, the code has no
uncommitted changes and the data hashes match. Every decoder run is cached in results/series8/cache/ (JSON).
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
from collections import Counter  # noqa: E402

import numpy as np  # noqa: E402

from analysis.paths import RESULTS, ROOT, registration_intact, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402

PREREG = ROOT / "R12_VERBOSE_CRIB.md"
OUT = RESULTS / "series8"
CACHE = OUT / "cache"
CODE_DIRS = ("analysis", "methods", "controls", "calibration", "cribs", "tools", "tests")


# ------------------------------------------------------------------------------------------------------------------
def check_gate(code_file: str = "analysis/run_series8.py", prereg=PREREG) -> dict:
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
    dirty = git("status", "--porcelain", "--", *CODE_DIRS, rel)
    if dirty.strip():
        raise RuntimeError(f"uncommitted changes in code:\n{dirty}")
    return {"registration_commit": reg, "code_commit": code}


def _json_default(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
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
    return CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")


def pool_map(func, jobs, workers: int):
    if workers <= 1 or len(jobs) <= 1:
        for j in jobs:
            yield func(j)
        return
    with mp.get_context("fork").Pool(workers, maxtasksperchild=20) as pool:
        for r in pool.imap_unordered(func, jobs):
            yield r


# ------------------------------------------------------------------------------------------------------------------
# Method A
# ------------------------------------------------------------------------------------------------------------------
def _a_job(job: tuple) -> dict:
    from calibration import protocol_s8 as P
    label = P.job_label(job)
    p = cache_path("A", label)
    if p.exists():
        return load(p)
    t0 = time.time()
    res = P.run_job(job)
    res["runtime_s"] = round(time.time() - t0, 1)
    dump(p, res)
    msg = f"{label}: G_test={res['G_test']:.3f}"
    if "CER_test" in res:
        msg += f" CER_test={res['CER_test']:.3f}"
    log(msg + f" ({res['runtime_s']} s)")
    return res


def _run_jobs(jobs: list[tuple], workers: int) -> list[dict]:
    from calibration import protocol_s8 as P
    todo = [j for j in jobs if not cache_path("A", P.job_label(j)).exists()]
    log(f"{len(jobs)} jobs, {len(todo)} to compute")
    for _ in pool_map(_a_job, todo, workers):
        pass
    return [load(cache_path("A", P.job_label(j))) for j in jobs]


def _slim(r: dict) -> dict:
    return {k: v for k, v in r.items() if k not in ("key", "seg", "dec_test")}


def stage_calibrate(workers: int) -> dict:
    from calibration import protocol_s8 as P
    rows = _run_jobs(P.calibration_jobs() + P.null_jobs(), workers)
    cal = P.evaluate_calibration(rows)
    dump(OUT / "calibration.json", {"per_language": cal, "runs": [_slim(r) for r in rows]})
    return cal


def stage_vms(workers: int) -> dict:
    from calibration import protocol_s8 as P
    cal = load(OUT / "calibration.json")["per_language"]
    langs = [l for l, c in cal.items() if c["applied_to_vms"]]
    if not langs:
        out = {"applied_languages": [], "per_language": {}, "note": "no language passed calibration (R12 §3.5)"}
        dump(OUT / "vms.json", out)
        return out
    rows = _run_jobs(P.vms_jobs(langs), workers)
    cal_rows = load(OUT / "calibration.json")["runs"]
    res = P.evaluate_vms(cal, rows + cal_rows)          # V1–V4 (V5 computed below only for V1 languages)
    v1 = [l for l, r in res.items() if r["V1"]]
    if v1:
        extra = _run_jobs(P.v5_jobs(v1), workers)
        res = P.evaluate_vms(cal, rows + cal_rows + extra)
    out = {"applied_languages": langs, "per_language": res, "runs": [_slim(r) for r in rows]}
    dump(OUT / "vms.json", out)
    return out


# ------------------------------------------------------------------------------------------------------------------
# Method B
# ------------------------------------------------------------------------------------------------------------------
def _hk2_cal_job(name: str) -> dict:
    from cribs import isomorph as I
    p = cache_path("B", f"hk2cal_{name}")
    if p.exists():
        return load(p)
    t0 = time.time()
    r = I.calibrate_list(name)
    r["runtime_s"] = round(time.time() - t0, 1)
    dump(p, r)
    log(f"H-K2 calibration {name}: P1 {r['P1']['detected']}/20, N1 {r['N1']['detected']}/20 ({r['runtime_s']} s)")
    return r


def _hk2_vms_job(args: tuple) -> dict:
    from cribs import isomorph as I
    from cribs import zodiac as Z
    from cribs.lists import CRIB_LISTS
    name, translit, units = args
    p = cache_path("B", f"hk2vms_{name}_{translit}_{units}")
    if p.exists():
        return load(p)
    pu = I.vms_page_units(Z.sign_tokens(translit), units)
    r = I.test(CRIB_LISTS[name], pu, f"R12|B|K2|{name}|{translit}|{units}")
    r.update({"list": name, "translit": translit, "units": units})
    dump(p, r)
    return r


def stage_cribs(workers: int) -> dict:
    from cribs import inventory as INV
    from cribs import isomorph as I
    from cribs import labels as LB
    from cribs import zodiac as Z
    from cribs.lists import CRIB_LISTS, SIGNS
    out = {"inventory": INV.inventory()}
    # H-K1
    hk1 = {}
    for tr in ("ZL3b", "IT2a"):
        rows = Z.labels(tr)
        g = LB.group_labels(rows)
        val = LB.s1(g)
        null = LB.null_s1(g, LB.Pool(Z.background_pool("ZL3b")), f"R12|B|K1|null|{tr}")
        hk1[tr] = {"S1": val, "n_labels": sum(len(v) for v in g.values()), "excluded_unreadable":
                   sum(1 for r in rows if r[3] is None), "null_mean": float(null.mean()),
                   "null_q99": float(np.quantile(null, 0.99)), "p_high": float((1 + np.sum(null >= val)) / (1 + len(null))),
                   "recurring_labels": sorted(Counter(l for v in g.values() for l in v if
                                                      sum(l in g[s] for s in SIGNS) >= 2).items()),
                   "S2": LB.s2(g)}
        log(f"H-K1 {tr}: S1 = {val:.3f} (null mean {null.mean():.3f})")
    counts = {s: len(v) for s, v in LB.group_labels(Z.labels("ZL3b")).items()}
    hk1["mechanism_map"] = LB.mechanism_map(counts)
    hk1["decision"] = LB.decide(hk1["ZL3b"]["S1"], hk1["IT2a"]["S1"])
    out["H-K1"] = hk1
    # H-K2: calibration, then VMS for the lists that passed
    names = list(CRIB_LISTS)
    cal = {}
    for _ in pool_map(_hk2_cal_job, names, workers):
        pass
    for name in names:
        cal[name] = load(cache_path("B", f"hk2cal_{name}"))
    passing = [n for n in names if cal[n]["passes"]]
    jobs = [(n, tr, u) for n in passing for tr in ("ZL3b", "IT2a") for u in ("U1", "U2")]
    for _ in pool_map(_hk2_vms_job, jobs, workers):
        pass
    res = {j: load(cache_path("B", f"hk2vms_{j[0]}_{j[1]}_{j[2]}")) for j in jobs}
    zl = {(n, u): res[(n, "ZL3b", u)] for n in passing for u in ("U1", "U2")}
    it = {(n, u): res[(n, "IT2a", u)] for n in passing for u in ("U1", "U2")}
    out["H-K2"] = {"calibration": {n: {k: (v if not isinstance(v, dict) else {"detected": v["detected"], "n": v["n"]})
                                       for k, v in cal[n].items()} for n in names},
                   "passing_lists": passing,
                   "vms": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in res.items()},
                   "decisions": I.decide_vms(zl, it)}
    # H-K3 only if some language satisfies V1–V5
    vms = load(OUT / "vms.json") if (OUT / "vms.json").exists() else None
    if vms is None:
        raise RuntimeError("stage vms must run before stage cribs (H-K3 depends on V1–V5)")
    cand = [l for l, r in vms["per_language"].items() if r["V1"] and r.get("V2") and r.get("V3") and r.get("V4")
            and r.get("V5")]
    out["H-K3"] = {"computed": bool(cand), "languages": cand,
                   "note": None if cand else "no language satisfied V1–V5; H-K3 not computed (R12 §4.4)"}
    if cand:
        out["H-K3"]["results"] = {l: _hk3(l, vms) for l in cand}
    dump(OUT / "cribs.json", out)
    return out


def _hk3(lang: str, vms: dict) -> dict:
    """R12 §4.4: calibration on synthetic pages, then the test on the decoded zodiac pages (best ZL3b key)."""
    from calibration import protocol_s8 as P
    from calibration import verbose_ciphers as VC
    from cribs import hk3 as H3
    from cribs import zodiac as Z
    from cribs.lists import CRIB_LISTS, HK3_LISTS, SIGNS, SYNTH_PAGE_SIZES
    from methods import verbose_decoder as VD
    from analysis.stats import rng_for
    names = H3.names_for(lang)
    inv = {i + 1: c for i, c in enumerate(VC.alphabet(lang))}
    lm = VD.lm_s8(lang)

    def segmenter(train_tokens, label, seg):
        mdl = VD.MDLSeg(Counter(train_tokens))
        mdl.fit(VD.int_seed(f"{label}|mdl"))
        return VD.Segmenter(mdl, seg)

    def page_texts(pages_tokens, key, segf, fb):
        return ["".join(inv[x] for d in VD.decode(VD.units_of(pg, segf), key, fb) for x in d) for pg in pages_tokens]

    calib = {}
    for fam in P.families(lang):
        job = ("cal", fam, lang, 1)
        run = load(cache_path("A", P.job_label(job)))
        inp = VC.calibration_input(fam, lang, 1)
        segf = segmenter(inp.train, P.job_label(job), run["seg"])
        fb = run["log"]["fallback_letter"]
        words = list(VC.L.calibration_plaintext(lang).test)
        hits = 0
        for rep in range(1, H3.N_CAL + 1):
            rng = rng_for(f"R12|B|K3cal|{lang}|{fam}|{rep}")
            pages = []
            for i, n in enumerate(SYNTH_PAGE_SIZES):
                a = int(rng.integers(0, len(words) - n))
                pg = list(words[a:a + n])
                pg[int(rng.integers(0, n))] = CRIB_LISTS[HK3_LISTS[lang][0]][i][0]
                letters = VC.letters_of(lang, pg)
                if fam == "K4":
                    toks, _ = VC.k4_encrypt(letters, VC.int_seed(f"R12|B|K3cal|K4|{lang}|{rep}|{i}"))
                else:
                    tab = VC.k5_tables(VC.alphabet(lang), rng_for(f"R12|A|K5|key|{lang}|1"))
                    toks, _ = VC.k5_encrypt(letters, tab, rng_for(f"R12|B|K3cal|K5|{lang}|{rep}|{i}"))
                pages.append(toks)
            r = H3.test(names, page_texts(pages, run["key"], segf, fb), f"R12|B|K3cal|null|{lang}|{fam}|{rep}")
            hits += int(r["positive"])
        calib[fam] = {"detected": hits, "n": H3.N_CAL, "passes": hits >= H3.POWER_MIN}
    if not all(v["passes"] for v in calib.values()):
        return {"calibration": calib, "computed_on_vms": False, "positive": False}
    best = max((r for r in vms["runs"] if r["kind"] == "vms" and r["what"] == "ZL3b" and r["lang"] == lang),
               key=lambda r: r["G_test"])
    full = load(cache_path("A", best["label"]))
    from controls import corpora_s7 as CS
    segf = segmenter(CS.vms_part("train", "ZL3b").tokens(), best["label"], full["seg"])
    st = Z.sign_tokens("ZL3b")
    texts = page_texts([list(st[s]) for s in SIGNS], full["key"], segf, full["log"]["fallback_letter"])
    r = H3.test(names, texts, f"R12|B|K3|{lang}")
    return {"calibration": calib, "computed_on_vms": True, **r}


# ------------------------------------------------------------------------------------------------------------------
def conclusion_from(cal: dict, vms: dict, cribs: dict) -> dict:
    """R12 §6: exactly one of the three registered conclusions, checked from 3 down to 1."""
    applied = [l for l, c in cal.items() if c["applied_to_vms"]]
    cands = []
    hk3 = cribs.get("H-K3", {}).get("results", {})
    for l, r in vms.get("per_language", {}).items():
        if all(r.get(k) for k in ("V1", "V2", "V3", "V4", "V5")) and hk3.get(l, {}).get("positive"):
            cands.append(l)
    hk2_applied = cribs.get("H-K2", {}).get("passing_lists", [])
    if cands:
        n, text = 3, "Kandydacka hipoteza odszyfrowania przeszła wszystkie wcześniej zarejestrowane kontrole"
    elif applied or hk2_applied:
        n, text = 2, "Metoda wykrywa strukturę/statystykę, ale nie daje odczytu"
    else:
        n, text = 1, "Metoda nie przeszła kalibracji — nie stosujemy jej do VMS"
    return {"conclusion_number": n, "conclusion": text, "vd_applied_languages": applied,
            "hk2_applied_lists": hk2_applied, "candidates_V1_V7": cands}


def stage_report() -> dict:
    from cribs import inventory as INV
    cal = load(OUT / "calibration.json")["per_language"]
    vms = load(OUT / "vms.json")
    cribs = load(OUT / "cribs.json")
    dec = conclusion_from(cal, vms, cribs)
    dec["astra_map"] = INV.astra_map(cal, vms.get("per_language", {}), cribs["H-K1"], cribs["H-K2"],
                                     None if not cribs["H-K3"]["computed"] else
                                     {"positive": any(v.get("positive") for v in cribs["H-K3"]["results"].values())})
    dump(OUT / "decisions.json", dec)
    return dec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("calibrate", "vms", "cribs", "report"))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    if not a.all and not a.stage:
        ap.error("--all or --stage")
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    stages = ["calibrate", "vms", "cribs", "report"] if a.all else [a.stage]
    man_path = OUT / "manifest.json"
    man = load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "git_head_at_run": git("rev-parse", "HEAD"), "python": sys.version.split()[0],
                "numpy": np.__version__, "platform": platform.platform()})
    for st in stages:
        t0 = time.time()
        head_start = git("rev-parse", "HEAD")
        log(f"=== stage {st}")
        if st == "calibrate":
            stage_calibrate(a.workers)
        elif st == "vms":
            stage_vms(a.workers)
        elif st == "cribs":
            stage_cribs(a.workers)
        elif st == "report":
            stage_report()
        entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "runtime_s": round(time.time() - t0, 1), "head_at_start": head_start, "head": git("rev-parse", "HEAD")}
        if st in man["stages"]:
            man.setdefault("history", []).append({"stage": st, **man["stages"][st]})
        man["stages"][st] = entry
        dump(man_path, man)
        if st == "report":
            from tools import make_report_s8
            make_report_s8.main()


if __name__ == "__main__":
    main()
