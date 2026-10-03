"""Run every pre-registered analysis for one stage.

    python -m analysis.run_all --stage train     # VMS TRAIN folios (+ control TRAIN halves)
    python -m analysis.run_all --stage test      # VMS TEST folios  (+ control TEST halves), decisions

The test stage refuses to run unless results/train/manifest.json exists, was produced from the same
PRE_REGISTRATIONS.md (SHA-256) and the train results are committed in git (clean tree for results/train).
All randomness is seeded (analysis/stats.py: GLOBAL_SEED and per-test names).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import scipy

from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h5_prefixation as h5
from analysis import h8_position_lm as h8
from analysis import h10_stalnecker_laws as h10
from analysis import h11_section_lexicon as h11
from analysis import h12_affix_models as h12
from analysis.controls import (CONTROL_FILES, NAIBBE_CONTROLS, banana, control_split, load_control,
                               shuffle_within_lines, vms)
from analysis.corpus import describe
from analysis.paths import RESULTS, ROOT, registration_intact, sha256, verify_hashes, write_json
from analysis.stats import N_PERM_PRIMARY, N_PERM_SECONDARY, holm, position_arrays, rng_for

PREREG = ROOT / "PRE_REGISTRATIONS.md"
PRIMARY = ["H1a", "H1b", "H1c", "H4", "H5a", "H8"]
SECONDARY = ["H3-first", "H3-last", "H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7", "H11", "H12a", "H12b"]
ALPHA = 0.01


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def check_train_stage_done() -> dict:
    man_path = RESULTS / "train" / "manifest.json"
    if not man_path.exists():
        raise RuntimeError("results/train/manifest.json missing: run --stage train and commit it first")
    man = json.loads(man_path.read_text(encoding="utf-8"))
    if not registration_intact(PREREG, man["prereg_sha256"]):
        raise RuntimeError("PRE_REGISTRATIONS.md changed after the train stage; amendments after TRAIN must be "
                           "recorded without changing decisions, and the train stage must be re-run")
    if git("status", "--porcelain", "--", "results/train"):
        raise RuntimeError("results/train has uncommitted changes: commit the TRAIN results before the TEST stage")
    if not git("log", "--format=%H", "--", "results/train/manifest.json"):
        raise RuntimeError("TRAIN results are not committed")
    return man


# ------------------------------------------------------------------------------------------------
def corpora_for(stage: str) -> dict:
    train = vms("train")
    data = vms(stage)
    rng = rng_for(f"controls|{stage}")
    out = {"VMS_TRAIN": train, "VMS": data,
           "NULL-SHUF": shuffle_within_lines(data, rng, "NULL-SHUF"),
           "BANANA": banana(data, rng, "BANANA")}
    for code in CONTROL_FILES:
        full = load_control(code)
        out[f"{code}:full"] = full
        out[f"{code}:train"] = control_split(full, "train")
        out[f"{code}:{stage}"] = control_split(full, stage)
    return out


def run_h1(C, stage) -> dict:
    res = {}
    for hyp in ("H1a", "H1b", "H1c"):
        res[hyp] = {"VMS": h1.run_spec(C["VMS"], hyp, N_PERM_PRIMARY, stage),
                    "NULL-SHUF": h1.run_spec(C["NULL-SHUF"], hyp, N_PERM_PRIMARY, stage),
                    "BANANA": h1.run_spec(C["BANANA"], hyp, N_PERM_PRIMARY, stage),
                    "top_types": h1.top_types(C["VMS"], hyp)}
    res["H1d"] = h1.profile(C["VMS"])
    return res


def run_h2(C) -> dict:
    res = {}
    for code in list(NAIBBE_CONTROLS) + ["LAT-R", "LAT-P", "ITA-V"]:
        res[code] = {}
        for hyp in ("H1a", "H1b", "H1c"):
            try:
                res[code][hyp] = h1.run_spec(C[f"{code}:full"], hyp, N_PERM_PRIMARY, "H2")
            except ValueError as e:
                res[code][hyp] = {"undefined": str(e)}
            r = res[code][hyp]
            if "E" in r and not np.isfinite(r["E"]):
                res[code][hyp] = {"undefined": "feature absent from line interiors (E not defined)",
                                  "k_pos": r["k_pos"], "n_pos": r["n_pos"]}
        res[code]["role"] = "pre-registered Naibbe control" if code in NAIBBE_CONTROLS else "descriptive only"
    return res


def run_h3(C, stage) -> dict:
    res = {"full": {}}
    for name in ("VMS", "NULL-SHUF", "BANANA"):
        for which in ("first", "last"):
            res["full"][f"{name}|{which}"] = h3.full_test(C[name], which)
    comp = {"VMS": C["VMS"]}
    for code in CONTROL_FILES:
        comp[code] = C[f"{code}:{stage}"]
    n_min = min(position_arrays(c, 3).n_lines for c in comp.values())
    res["n_lines_matched"] = n_min
    res["subsampled"] = {f"{k}|{w}": h3.subsampled(c, w, n_min) for k, c in comp.items() for w in ("first", "last")}
    return res


def run_h4(C, stage) -> dict:
    res = {"VMS": h4.run(C["VMS"], N_PERM_PRIMARY),
           "NULL-SHUF": h4.run(C["NULL-SHUF"], N_PERM_SECONDARY, n_rep=200),
           "BANANA": h4.run(C["BANANA"], N_PERM_SECONDARY, n_rep=200)}
    for code in CONTROL_FILES:
        res[code] = h4.run(C[f"{code}:{stage}"], N_PERM_SECONDARY, group_by="para")
    return res


def run_h5(C, stage) -> dict:
    vocab = h5.interior_vocabulary(C["VMS_TRAIN"])
    res = {"vocab_size": len(vocab), "H5a": h5.h5(C["VMS"], vocab, "y"),
           "H5a|NULL-SHUF": h5.h5(C["NULL-SHUF"], vocab, "y"), "H5a|BANANA": h5.h5(C["BANANA"], vocab, "y")}
    for g in "dsoq":
        res[f"H5b-{g}"] = h5.h5(C["VMS"], vocab, g)
    res["H6"] = h5.h6(C["VMS"], vocab)
    res["H6|NULL-SHUF"] = h5.h6(C["NULL-SHUF"], vocab)
    res["H7"] = h5.h7(C["VMS"], vocab)
    res["H7|NULL-SHUF"] = h5.h7(C["NULL-SHUF"], vocab)
    for code in NAIBBE_CONTROLS:
        v = h5.interior_vocabulary(C[f"{code}:train"])
        res[f"H5a|{code}"] = h5.h5(C[f"{code}:{stage}"], v, "y")
        res[f"H7|{code}"] = h5.h7(C[f"{code}:{stage}"], v)
    return res


def run_h8(C, stage) -> dict:
    rng = rng_for(f"H8-null|{stage}")
    res = {"VMS": h8.run(C["VMS_TRAIN"], C["VMS"], N_PERM_PRIMARY),
           "NULL-SHUF": h8.run(shuffle_within_lines(C["VMS_TRAIN"], rng, "VMS_TRAIN+SHUF"), C["NULL-SHUF"],
                               N_PERM_SECONDARY)}
    for code in CONTROL_FILES:
        res[code] = h8.run(C[f"{code}:train"], C[f"{code}:{stage}"], N_PERM_SECONDARY, group_by="para")
    return res


def run_h9(stage) -> dict:
    res = {}
    it = vms(stage, translit="IT2a-n.txt")
    res["IT2a"] = {hyp: h1.run_spec(it, hyp, N_PERM_PRIMARY, "H9") for hyp in ("H1a", "H1b", "H1c")}
    data = vms(stage)
    res["hands"] = {}
    for hand in ("1", "2", "3", "4", "5"):
        sub = data.filter(lambda ln, h=hand: ln.hand == h, name=f"VMS|hand{hand}")
        n = sum(1 for ln in sub.lines if len(ln.tokens) >= 3)
        if n < 100:
            res["hands"][hand] = {"skipped": f"only {n} lines with >= 3 tokens (< 100)"}
            continue
        res["hands"][hand] = {hyp: h1.run_spec(sub, hyp, N_PERM_SECONDARY, "H9") for hyp in ("H1a", "H1b")}
    nogap = data.filter(lambda ln: not ln.has_gap, name="VMS|no-gap")
    res["no_gap"] = {hyp: h1.run_spec(nogap, hyp, N_PERM_SECONDARY, "H9") for hyp in ("H1a", "H1b")}
    joined = vms(stage, uncertain_space="join")
    joined.name = "VMS|comma-joined"
    res["comma_joined"] = {hyp: h1.run_spec(joined, hyp, N_PERM_SECONDARY, "H9") for hyp in ("H1a", "H1b")}
    return res


def run_h10(C, stage) -> dict:
    res = {"calibration_full_ZL3b_original_loader": h10.calibration(), "VMS": {}, "controls": {}}
    for law in h10.LAWS:
        res["VMS"][law] = h10.ratio_with_null(C["VMS"], law)
    for code in NAIBBE_CONTROLS:
        res["controls"][code] = {law: h10.ratio_with_null(C[f"{code}:full"], law) for law in h10.LAWS}
    return res


def run_h11(C, stage) -> dict:
    res = {"main": h11.run(C["VMS_TRAIN"], C["VMS"], save_examples=stage == "test")}
    res["within_hand"] = {}
    for hand in ("2", "3"):
        try:
            res["within_hand"][hand] = h11.run(C["VMS_TRAIN"], C["VMS"], n_random=500, hand=hand)
        except ValueError as e:
            res["within_hand"][hand] = {"skipped": str(e)}
    return res


def run_h12(C, stage) -> dict:
    rng = rng_for(f"H12-null|{stage}")
    tr_s = shuffle_within_lines(C["VMS_TRAIN"], rng, "VMS_TRAIN+SHUF")
    res = {}
    for edge, key in (("F", "H12a"), ("L", "H12b")):
        res[key] = {"VMS": h12.run(C["VMS_TRAIN"], C["VMS"], edge),
                    "NULL-SHUF": h12.run(tr_s, C["NULL-SHUF"], edge)}
        for code in NAIBBE_CONTROLS:
            res[key][code] = h12.run(C[f"{code}:train"], C[f"{code}:{stage}"], edge, n_boot=300)
    return res


# ------------------------------------------------------------------------------------------------
def decide(R: dict) -> dict:
    """Apply the pre-registered criteria (TEST stage)."""
    p_primary = {"H1a": R["H1"]["H1a"]["VMS"]["p"], "H1b": R["H1"]["H1b"]["VMS"]["p"],
                 "H1c": R["H1"]["H1c"]["VMS"]["p"], "H4": R["H4"]["VMS"]["p"], "H5a": R["H5"]["H5a"]["p"],
                 "H8": R["H8"]["VMS"]["p"]}
    p_secondary = {"H3-first": R["H3"]["full"]["VMS|first"]["p"], "H3-last": R["H3"]["full"]["VMS|last"]["p"],
                   "H6": R["H5"]["H6"]["p"], "H7": R["H5"]["H7"]["p"], "H11": R["H11"]["main"]["p_vs_random"],
                   "H12a": R["H12"]["H12a"]["VMS"]["p"], "H12b": R["H12"]["H12b"]["VMS"]["p"]}
    for g in "dsoq":
        p_secondary[f"H5b-{g}"] = R["H5"][f"H5b-{g}"]["p"]
    adj = {**holm(p_primary), **holm(p_secondary)}
    D: dict = {}

    def entry(h, effect_ok, neg_ok, detail):
        D[h] = {"p_holm": adj.get(h), "effect_criterion": bool(effect_ok), "negative_control_ok": bool(neg_ok),
                "positive": bool(effect_ok and neg_ok and adj.get(h, 1.0) < ALPHA), "detail": detail}

    for hyp in ("H1a", "H1b", "H1c"):
        r = R["H1"][hyp]
        neg = r["NULL-SHUF"]["p"] > 0.05 and r["BANANA"]["p"] > 0.05
        entry(hyp, r["VMS"]["E"] >= h1.THRESHOLDS[hyp], neg,
              {"E": r["VMS"]["E"], "threshold": h1.THRESHOLDS[hyp], "p_raw": r["VMS"]["p"],
               "NULL-SHUF_p": r["NULL-SHUF"]["p"], "BANANA_p": r["BANANA"]["p"]})
    r4 = R["H4"]
    valid_nair = r4["NAI-R"]["R_ci"][0] <= 1 <= r4["NAI-R"]["R_ci"][1]
    valid_latr = r4["LAT-R"]["R_ci"][0] <= 1 <= r4["LAT-R"]["R_ci"][1]          # added by amendment R4
    valid = valid_nair and valid_latr
    entry("H4", r4["VMS"]["R"] < 0.5 and r4["VMS"]["R_ci"][1] < 0.8 and valid,
          r4["NULL-SHUF"]["p"] > 0.05 and r4["BANANA"]["p"] > 0.05,
          {"R": r4["VMS"]["R"], "R_ci": r4["VMS"]["R_ci"], "D": r4["VMS"]["D"], "method_valid_NAI-R": valid_nair,
           "method_valid_LAT-R": valid_latr, "NAI-R_R_ci": r4["NAI-R"]["R_ci"], "LAT-R_R_ci": r4["LAT-R"]["R_ci"]})
    r5 = R["H5"]
    entry("H5a", r5["H5a"]["RR"] >= 1.5, r5["H5a|NULL-SHUF"]["RR"] < 1.2 and r5["H5a|BANANA"]["p"] > 0.05,
          {"RR": r5["H5a"]["RR"], "n_A": r5["H5a"]["n_A"], "n_B": r5["H5a"]["n_B"],
           "NULL-SHUF_RR": r5["H5a|NULL-SHUF"]["RR"]})
    for g in "dsoq":
        entry(f"H5b-{g}", r5[f"H5b-{g}"]["RR"] >= 1.5, True, {"RR": r5[f"H5b-{g}"]["RR"], "n_A": r5[f"H5b-{g}"]["n_A"]})
    entry("H6", r5["H6"]["RR"] >= 1.5, r5["H6|NULL-SHUF"]["RR"] < 1.2 or r5["H6|NULL-SHUF"]["p"] > 0.05,
          {"RR": r5["H6"]["RR"], "n_A": r5["H6"]["n_A"], "NULL-SHUF_RR": r5["H6|NULL-SHUF"]["RR"]})
    entry("H7", r5["H7"]["RR"] >= 1.5, r5["H7|NULL-SHUF"]["RR"] < 1.2 or r5["H7|NULL-SHUF"]["p"] > 0.05,
          {"RR": r5["H7"]["RR"], "n_A": r5["H7"]["n_A"], "NULL-SHUF_RR": r5["H7|NULL-SHUF"]["RR"]})
    r8 = R["H8"]
    gmax = max(r8[c]["G"] for c in ("LAT-P", "NAI-P", "NAI-R"))
    entry("H8", r8["VMS"]["G"] >= 0.05 and r8["VMS"]["G_ci"][0] > 0 and r8["VMS"]["G"] >= 2 * gmax,
          r8["NULL-SHUF"]["p"] > 0.05,
          {"G": r8["VMS"]["G"], "G_ci": r8["VMS"]["G_ci"], "max_control_G": gmax, "NULL-SHUF_G": r8["NULL-SHUF"]["G"]})
    r3 = R["H3"]
    for which in ("first", "last"):
        v = r3["subsampled"][f"VMS|{which}"]
        ctrl = [r3["subsampled"][f"{c}|{which}"] for c in ("LAT-R", "LAT-P", "NAI-R")]
        eff = v["U_median"] >= 0.01 and v["U_median"] >= 3 * max(c["U_median"] for c in ctrl) \
            and all(v["U_lo"] > c["U_hi"] for c in ctrl)
        neg = r3["full"][f"NULL-SHUF|{which}"]["p"] > 0.05 and r3["full"][f"BANANA|{which}"]["p"] > 0.05
        entry(f"H3-{which}", eff, neg, {"U_VMS": v, "controls": {c["corpus"]: c for c in ctrl}})
    r11 = R["H11"]["main"]
    entry("H11", r11["test_accuracy"] - r11["test_random_mean"] >= 0.10, r11["p_vs_label_perm"] < 0.01,
          {"accuracy": r11["test_accuracy"], "random_mean": r11["test_random_mean"],
           "label_perm_mean": r11["label_perm_mean"], "dictionary_size": r11["dictionary_size"]})
    for key in ("H12a", "H12b"):
        r = R["H12"][key]
        entry(key, r["VMS"]["dLL"] > 0 and r["VMS"]["dLL_ci"][0] > 0, r["NULL-SHUF"]["p"] > 0.05,
              {"dLL": r["VMS"]["dLL"], "dLL_ci": r["VMS"]["dLL_ci"], "NULL-SHUF_dLL": r["NULL-SHUF"]["dLL"],
               "NULL-SHUF_p": r["NULL-SHUF"]["p"]})
    # H2 - Naibbe reproduction
    h2 = {}
    for hyp in ("H1a", "H1b", "H1c"):
        rep = {}
        for code in NAIBBE_CONTROLS:
            r = R["H2"][code][hyp]
            rep[code] = bool("E" in r and r["E"] >= 1.5 and r["p"] < 0.01)
        h2[hyp] = {"reproduced_by": [c for c, v in rep.items() if v],
                   "unexplained_by_published_Naibbe": bool(D[hyp]["positive"] and not any(rep.values()))}
    D["H2"] = h2
    # H9 robustness
    r9 = R["H9"]
    ok = {}
    for hyp in ("H1a", "H1b"):
        it_ok = r9["IT2a"][hyp]["E"] >= h1.THRESHOLDS[hyp] and r9["IT2a"][hyp]["p"] < 0.01
        hands_ok = all(v[hyp]["E"] >= 1.5 and v[hyp]["p"] < 0.05 for v in r9["hands"].values() if "skipped" not in v)
        gap_ok = r9["no_gap"][hyp]["E"] >= h1.THRESHOLDS[hyp] and r9["no_gap"][hyp]["p"] < 0.01
        join_ok = r9["comma_joined"][hyp]["E"] >= h1.THRESHOLDS[hyp] and r9["comma_joined"][hyp]["p"] < 0.01
        ok[hyp] = {"IT2a": it_ok, "hands": hands_ok, "no_gap": gap_ok, "comma_joined": join_ok}
    D["H9"] = {"per_hypothesis": ok, "positive": all(all(v.values()) for v in ok.values())}
    # H10 Stalnecker
    r10 = R["H10"]
    h10d = {}
    for law in h10.LAWS:
        v = r10["VMS"][law]
        repl = v["meets_threshold"] and v["p"] < 0.01
        naibbe = [c for c in NAIBBE_CONTROLS if r10["controls"][c][law]["meets_threshold"]
                  and r10["controls"][c][law]["p"] < 0.01]
        h10d[law] = {"replicates_on_TEST": bool(repl), "reproduced_by_naibbe": naibbe,
                     "specific_to_VMS": bool(repl and not naibbe), "ratio": v["ratio"], "p": v["p"]}
    D["H10"] = {"calibration_ok": all(r10["calibration_full_ZL3b_original_loader"][l]["matches_published"]
                                      for l in h10.LAWS), "laws": h10d}
    return D


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["train", "test"], required=True)
    args = ap.parse_args()
    stage = args.stage
    verify_hashes()
    man_train = check_train_stage_done() if stage == "test" else None
    out_dir = RESULTS / stage
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    C = corpora_for(stage)
    write_json({k: describe(v) for k, v in C.items()}, out_dir / "corpora.json")
    R = {}
    steps = [("H1", lambda: run_h1(C, stage)), ("H2", lambda: run_h2(C)), ("H3", lambda: run_h3(C, stage)),
             ("H4", lambda: run_h4(C, stage)), ("H5", lambda: run_h5(C, stage)), ("H8", lambda: run_h8(C, stage)),
             ("H9", lambda: run_h9(stage)), ("H10", lambda: run_h10(C, stage)), ("H11", lambda: run_h11(C, stage)),
             ("H12", lambda: run_h12(C, stage))]
    for name, fn in steps:
        t = time.time()
        R[name] = fn()
        write_json(R[name], out_dir / f"{name}.json")
        log(f"{stage} {name} done in {time.time() - t:.1f}s")
    manifest = {"stage": stage, "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prereg_sha256": sha256(PREREG), "git_head_at_run": git("rev-parse", "HEAD"),
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "runtime_s": round(time.time() - t0, 1)}
    if stage == "test":
        manifest["train_manifest"] = man_train
        decisions = decide(R)
        write_json(decisions, out_dir / "decisions.json")
    write_json(manifest, out_dir / "manifest.json")
    log(f"{stage} stage finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
