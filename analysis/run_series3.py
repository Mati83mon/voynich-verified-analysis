"""Series 3 runner (registration R7): multi-seed NULL-SHUF (MS-50) and the P4b reset metric.

    python -m analysis.run_series3 --stage train [--workers 2]   # P4b on the TRAIN halves (report only)
    python -m analysis.run_series3 --stage test  [--workers 2]   # P4b on TEST, validity V1-V3, NULL-SHUF-50,
                                                                  # reclassification under R7
The TEST stage refuses to run unless results/series3/train/manifest.json exists, was produced from the same
PRE_REGISTRATIONS.md (SHA-256) and is committed.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import math
import multiprocessing as mp
import platform
import sys
import time

import numpy as np
import scipy

from analysis import diplomatic as D
from analysis import nullshuf50 as ns
from analysis import p4b_reset as p4b
from analysis import s2_units as su
from analysis.banana_multi import MAX_FAILS
from analysis.controls import CONTROL_FILES, banana, control_split, load_control, shuffle_within_lines, vms
from analysis.paths import RESULTS, ROOT, registration_intact, sha256, verify_hashes, write_json
from analysis.run_all import git, log
from analysis.run_series2 import POOLED, REF_ALL_POOLED, classify
from analysis.stats import rng_for

PREREG = ROOT / "PRE_REGISTRATIONS.md"
OUT = RESULTS / "series3"
S1 = RESULTS / "test"
S2 = RESULTS / "series2" / "test"
SERIES1_TESTS = ("H1a", "H1b", "H1c", "H3-first", "H3-last", "H4", "H12a", "H12b")
SERIES1_BANANA = {"H1a": "H1a", "H1b": "H1b", "H1c": "H1c", "H3-first": "P3-first", "H3-last": "P3-last",
                  "H4": "P4"}                      # series-1 rules that contained BANANA -> BANANA-50 entry
VMS_TESTS = list(SERIES1_TESTS) + ["P1-sel", "P2-sel", "P3-first", "P3-last", "P4", "P5a", "P5b", "H8b"]
VALIDITY_SEEDS = 50
VALIDITY_B = 100


def check_train_stage_done() -> dict:
    man_path = OUT / "train" / "manifest.json"
    if not man_path.exists():
        raise RuntimeError("results/series3/train/manifest.json missing: run --stage train and commit it first")
    man = json.loads(man_path.read_text(encoding="utf-8"))
    if not registration_intact(PREREG, man["prereg_sha256"]):
        raise RuntimeError("PRE_REGISTRATIONS.md changed after the series-3 train stage")
    if git("status", "--porcelain", "--", "results/series3/train"):
        raise RuntimeError("results/series3/train has uncommitted changes")
    if not git("log", "--format=%H", "--", "results/series3/train/manifest.json"):
        raise RuntimeError("series-3 TRAIN results are not committed")
    return man


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------------
# P4b units
# ------------------------------------------------------------------------------------------------------------
def p4b_specs() -> list[tuple[str, str]]:
    specs = [("vms", "VMS")] + [("pooled", c) for c in POOLED]
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    specs += [("ms", m) for m in ms_all if D.eligible(m)]
    specs += [("control", c) for c in CONTROL_FILES]
    return specs


def _corpus(kind: str, name: str, part: str):
    if kind == "vms":
        return vms(part), "folio"
    if kind == "pooled":
        return D.corpus(name, part), "folio"
    if kind == "ms":
        return D.ms_corpus(name, part), "line"
    if kind == "control":
        return control_split(load_control(name), part), "para"
    raise ValueError(kind)


def _p4b_job(spec: tuple[str, str, str, int]) -> tuple[str, dict]:
    kind, name, part, min_glyphs = spec
    c, grp = _corpus(kind, name, part)
    t0 = time.time()
    r = p4b.run(c, grp, min_glyphs=min_glyphs, unit=f"{name}:{part}")
    r["runtime_s"] = round(time.time() - t0, 1)
    r["kind"] = kind
    return f"{name}|{min_glyphs}", r


def _validity_job(spec: tuple[str, str, int]) -> dict:
    which, name, i = spec
    c, grp = _corpus("vms" if name == "VMS" else "pooled", name, "test")
    rng = rng_for(f"P4b-{which}|{name}|{i}")
    data = shuffle_within_lines(c, rng, f"{name}+cal{i}") if which == "cal" else banana(c, rng, f"{name}+ban{i}")
    r = p4b.run(data, grp, B=VALIDITY_B, unit=f"{name}|{which}|{i}")
    return {"p_delta": r.get("p_delta"), "reset": r["reset"], "evaluated": r["evaluated"]}


# ------------------------------------------------------------------------------------------------------------
# NULL-SHUF-50 scope (R7.1)
# ------------------------------------------------------------------------------------------------------------
def scope_reference_units(units: dict) -> dict[str, set[str]]:
    """R7.1(d): reference units whose point estimate is at least as strong as the VMS value (tests other than P4)."""
    lat = set(D.members("LAT-DIPL"))
    allm = set(D.members("ALL-DIPL"))
    refs = {m for m in units if m in allm or m in lat} | set(REF_ALL_POOLED)
    out: dict[str, set[str]] = {}
    for k in su.TESTS:
        if k == "P4":
            continue
        s_vms = su.strength(k, units["VMS"]["tests"][k])
        for u in refs:
            v = units[u]["tests"].get(k, {"undefined": ""})
            if "undefined" in v:
                continue
            s = su.strength(k, v)
            if not math.isnan(s) and s >= s_vms:
                out.setdefault(u, set()).add(k)
    return out


def run_nullshuf50(units: dict, pool) -> dict:
    res = {"VMS": ns.run(vms("train"), vms("test"), "vms", "VMS", VMS_TESTS, pool)}
    log("NULL-SHUF-50 VMS done")
    lat_tests = list(su.TESTS)
    scope = scope_reference_units(units)
    scope.setdefault("LAT-DIPL", set()).update(lat_tests)
    res["scope_reference_units"] = {u: sorted(t) for u, t in sorted(scope.items())}
    for u, tests in sorted(scope.items()):
        kind = "pooled" if u in POOLED else "ms"
        tr = D.corpus(u, "train") if kind == "pooled" else D.ms_corpus(u, "train")
        te = D.corpus(u, "test") if kind == "pooled" else D.ms_corpus(u, "test")
        res[u] = ns.run(tr, te, kind, u, sorted(tests), pool)
        log(f"NULL-SHUF-50 {u} ({', '.join(sorted(tests))}) done")
    return res


# ------------------------------------------------------------------------------------------------------------
# Reclassification (R7.1) and P4b in R5.4 (R7.2)
# ------------------------------------------------------------------------------------------------------------
def _ban_ok(ban: dict, key: str) -> bool | None:
    b = ban.get(key)
    return None if b is None else bool(b["passes"])


def reclassify(ns50: dict, p4b_test: dict, validity: dict) -> dict:
    d1 = _load(S1 / "decisions.json")
    units = _load(S2 / "units.json")
    d2 = _load(S2 / "decisions.json")
    ban = _load(S2 / "BANANA50.json")
    out: dict = {"series1_VMS": {}, "series2_VMS": {}, "series2_LAT-DIPL": {}}
    nv = ns50["VMS"]
    for t in SERIES1_TESTS:
        o = d1[t]
        b_key = SERIES1_BANANA.get(t)
        b_ok = _ban_ok(ban["VMS"], b_key) if b_key else None
        new = bool(o["effect_criterion"] and o["p_holm"] < 0.01 and nv[t]["passes"] and (b_ok is not False))
        out["series1_VMS"][t] = {"original_positive": o["positive"], "effect_criterion": o["effect_criterion"],
                                 "p_holm": o["p_holm"], "original_negative_control_ok": o["negative_control_ok"],
                                 "nullshuf50": _brief(nv[t]), "banana50": _brief(ban["VMS"][b_key]) if b_key else None,
                                 "positive_R7": new, "changed": new != o["positive"]}
    for t in su.TESTS:
        v = units["VMS"]["tests"][t]
        eff = bool(v.get("effect_ok")) and v.get("p_holm", 1.0) < 0.01
        new = bool(eff and nv[t]["passes"] and ban["VMS"][t]["passes"])
        orig = d2["per_corpus"]["VMS"][t]["positive"]
        out["series2_VMS"][t] = {"original_positive": orig, "effect_and_holm": eff, "nullshuf50": _brief(nv[t]),
                                 "banana50": _brief(ban["VMS"][t]), "positive_R7": new, "changed": new != orig}
    h8 = d2["H8b"]
    eff8 = bool(h8["G"] >= 0.05 and h8["G_ci"][0] > 0 and h8["p"] < 0.01 and h8["G"] >= 2 * h8["max_control_G"])
    new8 = bool(eff8 and nv["H8b"]["passes"] and ban["VMS"]["H8b"]["passes"])
    out["series2_VMS"]["H8b"] = {"original_positive": h8["positive"], "effect_criterion": eff8,
                                 "G": h8["G"], "G_ci": h8["G_ci"], "nullshuf50": _brief(nv["H8b"]),
                                 "banana50": _brief(ban["VMS"]["H8b"]), "positive_R7": new8,
                                 "changed": new8 != h8["positive"]}
    nl = ns50["LAT-DIPL"]
    for t in su.TESTS:
        v = units["LAT-DIPL"]["tests"][t]
        eff = "undefined" not in v and bool(v.get("effect_ok")) and v.get("p_holm", 1.0) < 0.01
        new = bool(eff and nl[t]["passes"] and ban["LAT-DIPL"][t]["passes"])
        orig = d2["per_corpus"]["LAT-DIPL"][t]["positive"]
        out["series2_LAT-DIPL"][t] = {"original_positive": orig, "effect_and_holm": eff, "nullshuf50": _brief(nl[t]),
                                      "banana50": _brief(ban["LAT-DIPL"][t]), "positive_R7": new,
                                      "changed": new != orig}
    out["R5.4_R7"] = reclassify_r54(units, ns50, ban, p4b_test, validity)
    return out


def _brief(s: dict) -> dict:
    return {k: s[k] for k in ("n_seeds", "n_p_below_0.05", "n_p_below_0.01", "min_p", "median_p", "passes")}


def _units_with_r7_positivity(units: dict, ns50: dict, ban: dict) -> dict:
    u2 = copy.deepcopy(units)
    for u, tests in ns50["scope_reference_units"].items():
        for t in tests:
            v = u2[u]["tests"][t]
            if "undefined" in v:
                continue
            eff = bool(v.get("effect_ok")) and v.get("p_holm", 1.0) < 0.01
            ok = ns50[u][t]["passes"]
            if u == "LAT-DIPL":
                ok = ok and ban["LAT-DIPL"][t]["passes"]
            v["positive_wo_banana_series2"] = v.get("positive_wo_banana")
            v["positive_wo_banana"] = bool(eff and ok)
    return u2


def reclassify_r54(units: dict, ns50: dict, ban: dict, p4b_test: dict, validity: dict) -> dict:
    u2 = _units_with_r7_positivity(units, ns50, ban)
    lat_ms = [m for m in D.members("LAT-DIPL") if m in u2]
    all_ms = [m for m in D.members("ALL-DIPL") if m in u2]
    refs = {"REF-LAT": [(m, u2[m], None) for m in lat_ms] + [("LAT-DIPL", u2["LAT-DIPL"], None)],
            "REF-ALL": [(m, u2[m], None) for m in all_ms] + [(c, u2[c], None) for c in REF_ALL_POOLED]}
    valid = validity["valid_VMS"] and validity["valid_LAT-DIPL"] and validity["V1"]["passes"]
    vms_reset = p4b_test["VMS|2"]["reset"]
    out = {}
    for name, ref in refs.items():
        c = classify(u2["VMS"], ref)
        resets = [u for u, _, _ in ref if p4b_test.get(f"{u}|2", {}).get("reset")]
        if not valid or not vms_reset:
            cls = "NIEROZSTRZYGNIĘTY"
        elif resets:
            cls = "NIEWYJĄTKOWY"
        else:
            cls = "WYJĄTKOWY"
        c["per_test"]["P4"] = {"class": cls, "metric": "P4b (R7.2)", "VMS_reset": vms_reset, "method_valid": valid,
                               "reference_units_reset": resets,
                               "reference_units_evaluated": sum(1 for u, _, _ in ref
                                                                if p4b_test.get(f"{u}|2", {}).get("evaluated"))}
        n_exc = sum(1 for v in c["per_test"].values() if v["class"] == "WYJĄTKOWY")
        n_not = sum(1 for v in c["per_test"].values() if v["class"] == "NIEWYJĄTKOWY")
        c.update({"n_WYJĄTKOWY": n_exc, "n_NIEWYJĄTKOWY": n_not, "n_NIEROZSTRZYGNIĘTY": 7 - n_exc - n_not,
                  "verdict": "wyjątkowe" if n_exc >= 5 and n_not == 0 else "niewyjątkowe" if n_not >= 5 else "mieszane"})
        out[name] = c
    return out


def p4b_answer(p4b_test: dict, validity: dict) -> dict:
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    elig = [m for m in ms_all if D.eligible(m)]
    ev = [m for m in elig if p4b_test[f"{m}|2"]["evaluated"]]
    resets = [m for m in ev if p4b_test[f"{m}|2"]["reset"]]
    # Holm across the evaluated manuscripts on the larger of the two p-values that the reset criterion uses
    pmax = {m: max(p4b_test[f"{m}|2"]["p_w"], p4b_test[f"{m}|2"]["p_delta"]) for m in ev}
    from analysis.stats import holm
    adj = holm(pmax) if pmax else {}
    resets_holm = [m for m in resets if adj[m] < p4b.ALPHA]
    vms_reset = p4b_test["VMS|2"]["reset"]
    valid = validity["valid_VMS"] and validity["valid_LAT-DIPL"] and validity["V1"]["passes"]
    if not vms_reset:
        verdict = "upada: VMS nie spełnia kryterium reset"
    elif resets:
        verdict = "nie utrzymuje się"
    else:
        verdict = "utrzymuje się"
    return {"n_eligible": len(elig), "n_evaluated": len(ev), "not_evaluated": sorted(set(elig) - set(ev)),
            "n_reset": len(resets), "reset_units": resets, "n_reset_after_holm": len(resets_holm),
            "VMS_reset": vms_reset, "method_valid": valid, "verdict_0_of_N": verdict,
            "n_meeting_within_dependence": sum(1 for m in ev if p4b_test[f"{m}|2"]["crit_within_dependence"]),
            "n_meeting_delta": sum(1 for m in ev if p4b_test[f"{m}|2"]["crit_delta"])}


def validity_summary(p4b_test: dict, cal: dict) -> dict:
    out = {"V1": {}}
    for c in ("LAT-R", "NAI-R"):
        r = p4b_test[f"{c}|2"]
        out["V1"][c] = {"reset": r["reset"], "evaluated": r["evaluated"]}
    out["V1"]["passes"] = not any(v["reset"] for k, v in out["V1"].items() if isinstance(v, dict))
    for name in ("VMS", "LAT-DIPL"):
        v2 = cal[f"cal|{name}"]
        v3 = cal[f"banana|{name}"]
        n2 = sum(1 for r in v2 if r["p_delta"] is not None and r["p_delta"] < 0.05)
        r2 = sum(1 for r in v2 if r["reset"])
        n3 = sum(1 for r in v3 if r["p_delta"] is not None and r["p_delta"] < 0.05)
        out[f"V2_{name}"] = {"n_p_delta_below_0.05": n2, "n_reset": r2, "n_seeds": len(v2),
                             "n_evaluated": sum(1 for r in v2 if r["evaluated"]),
                             "passes": bool(n2 <= MAX_FAILS and r2 == 0)}
        out[f"V3_{name}"] = {"n_p_delta_below_0.05": n3, "n_reset": sum(1 for r in v3 if r["reset"]),
                             "n_seeds": len(v3), "n_evaluated": sum(1 for r in v3 if r["evaluated"]),
                             "passes": bool(n3 <= MAX_FAILS)}
        out[f"valid_{name}"] = bool(out[f"V2_{name}"]["passes"] and out[f"V3_{name}"]["passes"])
    return out


# ------------------------------------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["train", "test"], required=True)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    stage = args.stage
    verify_hashes()
    man_train = check_train_stage_done() if stage == "test" else None
    out_dir = OUT / stage
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    D.registry()
    specs = p4b_specs()
    glyph_variants = (2, 1) if stage == "test" else (2,)
    jobs = [(k, n, stage, g) for g in glyph_variants for k, n in specs]
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        p4 = {}
        for key, r in pool.imap_unordered(_p4b_job, jobs):
            p4[key] = r
        log(f"{stage} P4b done for {len(p4)} unit-variants")
        write_json(p4, out_dir / "P4b.json")
        if stage == "test":
            cal_jobs = [(w, n, i) for w in ("cal", "banana") for n in ("VMS", "LAT-DIPL") for i in range(VALIDITY_SEEDS)]
            cal_res = pool.map(_validity_job, cal_jobs)
            cal = {}
            for (w, n, i), r in zip(cal_jobs, cal_res):
                cal.setdefault(f"{w}|{n}", []).append(r)
            write_json(cal, out_dir / "P4b_validity_runs.json")
            validity = validity_summary(p4, cal)
            write_json(validity, out_dir / "P4b_validity.json")
            log("test P4b validity done")
            units = _load(S2 / "units.json")
            ns50 = run_nullshuf50(units, pool)
            write_json(ns50, out_dir / "NULLSHUF50.json")
            decisions = reclassify(ns50, p4, validity)
            decisions["P4b_answer"] = p4b_answer(p4, validity)
            write_json(decisions, out_dir / "decisions.json")
    manifest = {"stage": stage, "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prereg_sha256": sha256(PREREG), "git_head_at_run": git("rev-parse", "HEAD"),
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "runtime_s": round(time.time() - t0, 1), "n_p4b_jobs": len(jobs)}
    if man_train is not None:
        manifest["train_manifest"] = man_train
    write_json(manifest, out_dir / "manifest.json")
    log(f"{stage} series 3 finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
