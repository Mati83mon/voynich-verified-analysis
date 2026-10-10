"""Series 10 runner (registration R14, R14_SERIES10.md): DIPL-15, descriptive and calibration part.

    python -m analysis.run_series10 --stage calibrate [--workers 2]   # R14 §5: replicates, pseudo-VMS, K1-K4
    python -m analysis.run_series10 --stage vms [--workers 2]         # R14 §4: comparison with VMS (needs committed calibration)
    python -m analysis.run_series10 --stage report                    # R14 §6-7: decision, predictions, SUMMARY_S10.md
    python -m analysis.run_series10 --all [--workers 2]

Gate: the commit that introduced R14_SERIES10.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact. Every sample
is cached in results/series10/cache/ (one JSON per sample).
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402

import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402

PREREG = ROOT / "R14_SERIES10.md"
OUT = RESULTS / "series10"
CACHE = OUT / "cache"
S7 = RESULTS / "series7"
STAGES = ("calibrate", "vms", "report")
N_REPS = 40
TRAIN_REPS = tuple(range(101, 111))
PSEUDO_R = 41
REF_FAMILIES = ("D0", "D1/2", "D3", "D4", "D5", "D5L", "D7")
K1_CONFIGS = ("H32-q0.05-N64-p1", "H42-q0.2-N256-p0.5")
K3_PSEUDO = (("D3", "LAT"), ("D7", "DEU"))
MIN_WIN = 13
MIN_MARGIN = 2
K4_TOL = 1e-12
_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        from methods import generators as G
        _CTX = G.Context()
    return _CTX


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series10.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def cache_path(sub: str, label: str):
    return CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")


# ------------------------------------------------------------------------------------------------------------------
# features
# ------------------------------------------------------------------------------------------------------------------
def e_features(tokens: list[str], f: dict, label: str) -> dict:
    """R14 §3: E1 glyph types, E2 MDL morphs, E3 = F4, E4 = F5, E5 R^2 of the Zipf fit."""
    from methods import verbose_decoder as VD
    mdl = VD.MDLSeg(Counter(tokens))
    mdl.fit(VD.int_seed(f"{label}|mdl"))
    freq = np.array(sorted(Counter(tokens).values(), reverse=True), dtype=float)
    r = min(500, len(freq))
    x, y = np.log10(np.arange(1, r + 1)), np.log10(freq[:r])
    slope, icpt = np.polyfit(x, y, 1)
    resid = y - (slope * x + icpt)
    r2 = 1.0 - float((resid ** 2).sum()) / float(((y - y.mean()) ** 2).sum())
    return {"E1": len({ch for t in tokens for ch in t}), "E2": sum(len(mdl.n[k]) for k in "UPS"), "E3": f["F4"],
            "E4": f["F5"], "E5": r2}


def corpus_features(c, label: str, with_e: bool) -> dict:
    from methods import ppc as P
    from analysis.corpus import UNK
    f = P.features(c, label)
    out = {"features": f}
    if with_e:
        out["E"] = e_features([t for ln in c.lines for t in ln.tokens if t != UNK], f, label)
    return out


def _sample(job):
    """job = (kind, lang, vid, r); kind 'test' (VMS TEST size, with E) or 'train' (VMS TRAIN size)."""
    from methods import dipl15 as D
    kind, lang, vid, r = job
    v = D.parse_vid(vid)
    label = D.sample_label(lang, v, r)
    p = cache_path(kind, label)
    if p.exists():
        return R8.load(p)
    t0 = time.time()
    n = None if kind == "test" else ctx().train.n_tokens()
    c, meta = D.generate(lang, v, r, ctx(), n=n)
    res = {"kind": kind, "lang": lang, "vid": vid, "r": r, **meta, **corpus_features(c, label, kind == "test")}
    res["runtime_s"] = round(time.time() - t0, 1)
    R8.dump(p, res)
    return res


def _s7_pseudo(job):
    """K3 pseudo-VMS: a series-7 generator sample with replicate 41 (seed R11|D|<family>|<lang>|41)."""
    from methods import generators as G
    fam, lang = job
    label = f"R14|K3|{fam}|{lang}|{PSEUDO_R}"
    p = cache_path("pseudo", label)
    if p.exists():
        return R8.load(p)
    c = G.generate(fam, lang, PSEUDO_R, ctx())
    res = {"family": fam, "lang": lang, "r": PSEUDO_R, "label": label, **corpus_features(c, label, False)}
    R8.dump(p, res)
    return res


def _run(fn, jobs, workers):
    """Results in label order (pool_map yields in completion order; IMPLEMENTATION_ERRORS_S10 I9)."""
    return sorted(R8.pool_map(fn, jobs, workers), key=lambda r: r["label"])


def vms_features(part: str, with_e: bool) -> dict:
    from controls import corpora_s7 as CS
    out = {}
    for tr in ("ZL3b", "IT2a"):
        label = f"VMS-{part.upper()}-{tr}"
        out[tr] = corpus_features(CS.vms_part(part, tr), label, with_e)
    return out


def s7_reference_reps() -> dict[str, list[dict]]:
    """Frozen replicate features of the series-7 reference families (results/series7/cache/D)."""
    from controls import languages as L
    from methods import generators as G
    out = {}
    for fam in REF_FAMILIES:
        langs = [None] if fam == "D0" else [lg for lg in L.LANGS if G.applicable(fam, lg, None)[0]]
        for lang in langs:
            rows = []
            for r in range(1, N_REPS + 1):
                fn = f"{fam.replace('/', '_')}_{lang}_{r}"
                rows.append(R8.load(S7 / "cache" / "D" / f"{fn}.json")["features"])
            out[f"{fam}|{lang}"] = rows
    return out


def count_reproduced(target: dict, reps: list[dict], keys) -> dict:
    per = {}
    for k in keys:
        vals = [x[k] for x in reps]
        lo, hi = np.quantile(vals, [0.025, 0.975])
        per[k] = {"value": target[k], "q025": float(lo), "q975": float(hi), "median": float(np.median(vals)),
                  "reproduced": bool(lo <= target[k] <= hi)}
    return {"n_reproduced": sum(v["reproduced"] for v in per.values()), "per_feature": per}


def _rep_jobs(variants, kind="test", reps=None):
    from methods import dipl15 as D
    reps = reps or range(1, N_REPS + 1)
    return [(kind, lang, v.vid, r) for lang in D.LANGS for v in variants for r in reps]


# ------------------------------------------------------------------------------------------------------------------
# stage calibrate (R14 §5)
# ------------------------------------------------------------------------------------------------------------------
def stage_calibrate(workers: int) -> dict:
    from methods import dipl15 as D
    from methods import ppc as P
    ctx()
    vms = vms_features("test", False)
    s7 = R8.load(S7 / "ppc.json")["vms_features"]
    k4 = {}
    for tr in vms:
        diff = max(abs(vms[tr]["features"][k] - s7[tr][k]) for k in P.FEATURES)
        k4[tr] = {"bitwise_identical": vms[tr]["features"] == s7[tr], "max_abs_diff": diff,
                  "identical": bool(diff <= K4_TOL)}                    # R14 D2: tolerance 1e-12
    log(f"K4: {k4}")
    grid = D.grid()
    rows = _run(_sample, _rep_jobs(grid), workers)
    reps = {}
    for r in sorted(rows, key=lambda x: (x["lang"], x["vid"], x["r"])):
        reps.setdefault(f"{r['lang']}|{r['vid']}", []).append(r["features"])
    log(f"{len(rows)} replicates")
    pseudo_jobs = [("test", lang, vid, PSEUDO_R) for lang in D.LANGS for vid in K1_CONFIGS]
    pseudo = {f"{r['lang']}|{r['vid']}": r for r in _run(_sample, pseudo_jobs, workers)}
    ref = s7_reference_reps()
    k1, k2 = {}, {}
    for key, ps in sorted(pseudo.items()):
        k1[key] = count_reproduced(ps["features"], reps[key], P.FEATURES)["n_reproduced"]
        k2[key] = {rk: count_reproduced(ps["features"], rr, P.FEATURES)["n_reproduced"] for rk, rr in ref.items()}
    s7p = {f"{r['family']}|{r['lang']}": r for r in _run(_s7_pseudo, list(K3_PSEUDO), workers)}
    k3 = {pk: {ck: count_reproduced(pv["features"], cr, P.FEATURES)["n_reproduced"] for ck, cr in sorted(reps.items())}
          for pk, pv in sorted(s7p.items())}
    res = {
        "K1": {"scores": k1, "min": min(k1.values()), "all_ge_13": all(v >= MIN_WIN for v in k1.values())},
        "K2": {"scores": k2, "max": max(max(v.values()) for v in k2.values()),
               "ok": all(s < MIN_WIN for v in k2.values() for s in v.values())},
        "K3": {"scores": k3, "max": max(max(v.values()) for v in k3.values()),
               "ok": all(s < MIN_WIN for v in k3.values() for s in v.values())},
        "K4": {"per_translit": k4, "ok": all(v["identical"] for v in k4.values())},
        "n_configs": len(reps), "n_replicates": len(rows),
        "pseudo_vms": {k: {"label": v["label"], "features": v["features"]} for k, v in pseudo.items()},
        "s7_pseudo_vms": {k: {"label": v["label"], "features": v["features"]} for k, v in s7p.items()},
    }
    res["passes"] = bool(res["K2"]["ok"] and res["K3"]["ok"] and res["K4"]["ok"])
    R8.dump(OUT / "calibration.json", res)
    log(f"calibration passes={res['passes']} K1min={res['K1']['min']} K2max={res['K2']['max']} K3max={res['K3']['max']}")
    return res


# ------------------------------------------------------------------------------------------------------------------
# stage vms (R14 §4)
# ------------------------------------------------------------------------------------------------------------------
def _reps_by_config(rows) -> dict[str, list[dict]]:
    out = {}
    for r in sorted(rows, key=lambda x: (x["lang"], x["vid"], x["r"])):
        out.setdefault(f"{r['lang']}|{r['vid']}", []).append(r)
    return out


def stage_vms(workers: int) -> dict:
    from methods import dipl15 as D
    from methods import ppc as P
    require_committed("results/series10/calibration.json", "calibration (R14 §5)")
    cal = R8.load(OUT / "calibration.json")
    if not cal["passes"]:
        out = {"applied": False, "reason": "calibration not passed (R14 §5)"}
        R8.dump(OUT / "vms.json", out)
        return out
    ctx()
    vt = vms_features("test", True)
    vtr = vms_features("train", False)
    grid = D.grid()
    reps = _reps_by_config(_run(_sample, _rep_jobs(grid), workers))
    per = {}
    ekeys = ("E1", "E2", "E3", "E4", "E5")
    for key, rr in reps.items():
        feats = [x["features"] for x in rr]
        es = [x["E"] for x in rr]
        per[key] = {tr: count_reproduced(vt[tr]["features"], feats, P.FEATURES) for tr in ("ZL3b", "IT2a")}
        per[key]["E"] = {tr: count_reproduced(vt[tr]["E"], es, ekeys) for tr in ("ZL3b", "IT2a")}
        per[key]["layer_share_mean"] = {k: float(np.mean([x["layer_share"].get(k, 0.0) for x in rr]))
                                        for k in sorted({k for x in rr for k in x["layer_share"]})}
        per[key]["runtime_s_median"] = float(np.median([x["runtime_s"] for x in rr]))
    train_rows = _reps_by_config(_run(_sample, _rep_jobs(grid, "train", TRAIN_REPS), workers))
    train_score = {key: count_reproduced(vtr["ZL3b"]["features"], [x["features"] for x in rr], P.FEATURES)["n_reproduced"]
                   for key, rr in train_rows.items()}
    order = {f"{lang}|{v.vid}": i for i, (lang, v) in enumerate((lg, v) for lg in D.LANGS for v in grid)}
    selected = {}
    for lang in D.LANGS:
        keys = [k for k in train_score if k.startswith(lang + "|")]
        selected[lang] = max(keys, key=lambda k: (train_score[k], -order[k]))
    ppc7 = R8.load(S7 / "ppc.json")["per_config"]
    ref_best = {}
    for k, v in ppc7.items():
        fam = v["family"]
        if fam in REF_FAMILIES and v["n_reproduced"] > ref_best.get(fam, {"n": -1})["n"]:
            ref_best[fam] = {"n": v["n_reproduced"], "lang": v["lang"]}
    best_ref = max(v["n"] for v in ref_best.values())
    zl = {k: v["ZL3b"]["n_reproduced"] for k, v in per.items()}
    need_r = sorted(set(selected.values()) | {k for k, s in zl.items() if s >= MIN_WIN})
    r_jobs = []
    for key in need_r:
        lang, vid = key.split("|")
        v = D.parse_vid(vid)
        rv = D.Variant(v.hv, v.hc, v.q, v.n_nom, v.p_code, True)
        r_jobs += [("test", lang, rv.vid, r) for r in range(1, N_REPS + 1)]
    r_reps = _reps_by_config(_run(_sample, r_jobs, workers))
    r_scores = {}
    for key, rr in r_reps.items():
        r_scores[key] = {tr: count_reproduced(vt[tr]["features"], [x["features"] for x in rr], P.FEATURES)["n_reproduced"]
                         for tr in ("ZL3b", "IT2a")}
    gate = {}
    for key in per:
        lang, vid = key.split("|")
        rkey = f"{lang}|{vid}-R"
        g = {"i": zl[key] >= MIN_WIN, "ii": zl[key] - best_ref >= MIN_MARGIN,
             "iii": per[key]["IT2a"]["n_reproduced"] >= MIN_WIN,
             "iv": (r_scores[rkey]["ZL3b"] <= zl[key] - MIN_MARGIN) if rkey in r_scores else None,
             "v": bool(cal["passes"])}
        g["open"] = bool(g["i"] and g["ii"] and g["iii"] and g["iv"] and g["v"])
        gate[key] = g
    best_any = max(per, key=lambda k: (zl[k], per[k]["IT2a"]["n_reproduced"], -order[k]))
    out = {"applied": True, "vms_test": vt, "vms_train_features": {tr: vtr[tr]["features"] for tr in vtr},
           "per_config": per, "train_score": train_score, "selected_on_train": selected,
           "selected_test_scores": {lang: {"config": k, "ZL3b": zl[k], "IT2a": per[k]["IT2a"]["n_reproduced"]}
                                    for lang, k in selected.items()},
           "best_any": {"config": best_any, "ZL3b": zl[best_any], "IT2a": per[best_any]["IT2a"]["n_reproduced"]},
           "reference_families_best": ref_best, "best_reference": best_ref,
           "dipl15_R": r_scores, "gate": gate, "gate_open_any": any(g["open"] for g in gate.values()),
           "gate_open_configs": sorted(k for k, g in gate.items() if g["open"])}
    R8.dump(OUT / "vms.json", out)
    log(f"VMS: best ZL3b {zl[best_any]} ({best_any}); selected {out['selected_test_scores']}; gate {out['gate_open_any']}")
    return out


# ------------------------------------------------------------------------------------------------------------------
# stage report (R14 §6–7)
# ------------------------------------------------------------------------------------------------------------------
CONCLUSIONS = {2: "Metoda wykrywa strukturę/statystykę, ale nie daje odczytu",
               1: "Metoda nie przeszła kalibracji — nie stosujemy jej do VMS"}


def stage_report(workers: int) -> dict:
    from tools.make_report_s2 import f as fmt
    for rel, what in (("results/series10/calibration.json", "calibration"), ("results/series10/vms.json", "VMS stage")):
        require_committed(rel, what)
    cal = R8.load(OUT / "calibration.json")
    vm = R8.load(OUT / "vms.json")
    num = 2 if (cal["passes"] and vm["applied"]) else 1
    preds = []
    if vm["applied"]:
        per = vm["per_config"]
        zl = {k: v["ZL3b"]["n_reproduced"] for k, v in per.items()}
        best = max(zl.values())
        preds.append({"prediction": "najlepsza konfiguracja ≤ 6/16 cech na ZL3b (punktowo 4); bramka §4.3 nieotwarta",
                      "result": f"najlepsza: {vm['best_any']['config']} {best}/16; bramka otwarta: {fmt(vm['gate_open_any'])}",
                      "verdict": "trafna" if best <= 6 and not vm["gate_open_any"] else "chybiona"})
        target = ("F1", "F9", "F10", "F12", "F13", "F14")
        sel = list(vm["selected_on_train"].values())
        hit = {f: sum(per[k]["ZL3b"]["per_feature"][f]["reproduced"] for k in per) for f in target}
        hit_sel = {f: sum(per[k]["ZL3b"]["per_feature"][f]["reproduced"] for k in sel) for f in target}
        preds.append({"prediction": "nieodtworzone F1, F9, F10, F12, F13, F14",
                      "result": "liczba konfiguracji (z 48) odtwarzających: " + ", ".join(f"{k} {v}" for k, v in hit.items())
                                + "; w konfiguracjach wybranych na TRAIN: " + ", ".join(f"{k} {v}" for k, v in hit_sel.items()),
                      "verdict": "trafna" if not any(hit.values()) else
                                 "częściowo trafna" if sum(1 for v in hit.values() if v == 0) >= 3 else "chybiona"})
        dr = []
        for key, sc in vm["dipl15_R"].items():
            base = key[:-2]
            dr.append((key, sc["ZL3b"], zl[base]))
        preds.append({"prediction": "DIPL-15-R w granicach ±1 cechy od DIPL-15",
                      "result": "; ".join(f"{k[:-2]}: R {a} vs {b}" for k, a, b in dr),
                      "verdict": "trafna" if all(abs(a - b) <= 1 for _, a, b in dr) else "chybiona"})
        e2_vms = vm["vms_test"]["ZL3b"]["E"]["E2"]
        e2_below = sum(per[k]["E"]["ZL3b"]["per_feature"]["E2"]["q975"] < e2_vms for k in per)
        e1_in = sum(per[k]["E"]["ZL3b"]["per_feature"]["E1"]["reproduced"] for k in per)
        preds.append({"prediction": "E2 (morfy MDL) DIPL-15 poniżej VMS TEST; E1 w zakresie VMS",
                      "result": f"VMS ZL3b E2 = {e2_vms}; konfiguracji z q97,5 E2 < VMS: {e2_below}/48; E1 odtworzone: {e1_in}/48",
                      "verdict": "trafna" if e2_below == 48 and e1_in == 48 else
                                 "częściowo trafna" if e2_below == 48 or e1_in == 48 else "chybiona"})
    preds.append({"prediction": "K1 ≥ 13/16 dla 4 konfiguracji; K2, K3, K4 spełnione",
                  "result": f"K1 min {cal['K1']['min']}; K2 max {cal['K2']['max']} ({fmt(cal['K2']['ok'])}); "
                            f"K3 max {cal['K3']['max']} ({fmt(cal['K3']['ok'])}); K4 {fmt(cal['K4']['ok'])}",
                  "verdict": "trafna" if cal["K1"]["all_ge_13"] and cal["passes"] else
                             "częściowo trafna" if cal["passes"] else "chybiona"})
    preds.append({"prediction": "wniosek 2", "result": f"wniosek {num}", "verdict": "trafna" if num == 2 else "chybiona"})
    out = {"conclusion_number": num, "conclusion": CONCLUSIONS[num], "calibration_passes": cal["passes"],
           "applied_to_vms": vm["applied"], "gate_phase2_open": bool(vm.get("gate_open_any", False)),
           "phase2_planned": False, "predictions": preds,
           "caveat": "generator, który odtwarza cechy statystyczne VMS, nie jest dowodem mechanizmu (R14)"}
    R8.dump(OUT / "decisions.json", out)
    import subprocess
    subprocess.run([sys.executable, "-m", "tools.make_report_s10"], cwd=ROOT, check=True)
    return out


# ------------------------------------------------------------------------------------------------------------------
def main() -> None:
    # F9/F10 of methods.ppc sum over a set of glyphs; with Python's randomised string hashing the summation order, and so
    # the last bit of these features, changes between processes (IMPLEMENTATION_ERRORS_S10 I8). A fixed hash seed makes
    # every JSON written by this runner byte-reproducible.
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series10", *sys.argv[1:]])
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
    for st in stages:
        t0 = time.time()
        head = git("rev-parse", "HEAD")
        log(f"=== stage {st}")
        {"calibrate": stage_calibrate, "vms": stage_vms, "report": stage_report}[st](a.workers)
        entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
        if st in man["stages"]:
            man.setdefault("history", []).append({"stage": st, **man["stages"][st]})
        man["stages"][st] = entry
        R8.dump(man_path, man)
        if st == "report":                                  # header of SUMMARY_S10 shows the current report entry
            import subprocess
            subprocess.run([sys.executable, "-m", "tools.make_report_s10"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
