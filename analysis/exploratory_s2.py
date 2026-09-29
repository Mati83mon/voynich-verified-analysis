"""Series 2 exploratory analyses E4-E6 - NOT pre-registered, run after the series-2 TEST stage.
They explain results; they do not change any decision in results/series2/test/decisions.json.

E4  NULL-SHUF with 50 seeds for the VMS tests whose single-seed NULL-SHUF control failed (P5a, H8b) and for P5b:
    is the failure a chance event of one seed or a miscalibrated test?
E5  P4 (R) is a ratio and explodes when MI inside the line is ~0. Descriptive re-read restricted to units with
    MI_within >= 0.05 bit (the threshold used for Naibbe-L in R5.7): how many real manuscripts reset the dependency?
E6  Where the VMS sits in the distribution of the 96 manuscripts (percentile per test), which genres produce the
    strongest edge effects, and in how many of the 7 tests one manuscript reaches the VMS value (joint profile).
E7  Token length and share of one-glyph tokens by line position (VMS and LAT-DIPL, TEST) - explains the BANANA-50
    failures of H8b and P4 on LAT-DIPL.
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np

from analysis import diplomatic as D
from analysis import h8b_backoff_lm as h8b
from analysis import h12_affix_models as h12
from analysis import s2_units as su
from analysis.controls import shuffle_within_lines, vms
from analysis.paths import RESULTS, write_json
from analysis.stats import N_PERM_SECONDARY, rng_for

OUT = RESULTS / "series2" / "exploratory"


def e4(n_seeds: int = 50) -> dict:
    tr, te = vms("train"), vms("test")
    ps = {"P5a": [], "P5b": [], "H8b": []}
    vals = {"P5a": [], "P5b": [], "H8b": []}
    for i in range(n_seeds):
        rng = rng_for(f"E4|{i}")
        trs = shuffle_within_lines(tr, rng, f"VMS_TRAIN+SHUF{i}")
        tes = shuffle_within_lines(te, rng, f"VMS+SHUF{i}")
        for edge, key in (("F", "P5a"), ("L", "P5b")):
            r = h12.run(trs, tes, edge, n_boot=300)
            ps[key].append(r["p"])
            vals[key].append(r["dLL"])
        r = h8b.run(trs, tes, N_PERM_SECONDARY, "folio", n_boot=200)
        ps["H8b"].append(r["p"])
        vals["H8b"].append(r["G"])
    out = {}
    for k in ps:
        p = np.array(ps[k])
        out[k] = {"n_seeds": n_seeds, "n_p_below_0.05": int((p < 0.05).sum()), "n_p_below_0.01": int((p < 0.01).sum()),
                  "median_p": float(np.median(p)), "stat_mean": float(np.mean(vals[k])),
                  "stat_q95": float(np.quantile(vals[k], 0.95)), "p_values": p.tolist(), "stats": vals[k]}
    return out


def e5(units: dict) -> dict:
    reg = D.registry()
    rows = []
    for m, u in units.items():
        v = u["tests"]["P4"]
        if "undefined" in v:
            continue
        rows.append({"unit": m, "lang": reg[m].lang if m in reg else "-", "R": v["R"], "R_ci": v["R_ci"],
                     "mi_within": v["mi_within"], "mi_across": v["mi_across"], "n_across": v["n_across"],
                     "p": v["p"], "genre": reg[m].genre if m in reg else ""})
    strong = [r for r in rows if r["mi_within"] >= 0.05 and r["unit"] != "VMS"]
    return {"n_units": len(rows), "n_with_mi_within_ge_0.05": len(strong),
            "n_R_below_0.5": sum(1 for r in strong if r["R"] < 0.5),
            "n_R_ci_upper_below_0.8": sum(1 for r in strong if r["R_ci"][1] < 0.8),
            "R_quantiles": [float(np.quantile([r["R"] for r in strong], q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95)],
            "lowest_R": sorted(strong, key=lambda r: r["R"])[:8],
            "VMS": next(r for r in rows if r["unit"] == "VMS")}


def e6(units: dict) -> dict:
    reg = D.registry()
    ms = [m for m in units if m in reg]
    out = {}
    for k in su.TESTS:
        s_vms = su.strength(k, units["VMS"]["tests"][k])
        pts = [(su.strength(k, units[m]["tests"][k]), m) for m in ms if "undefined" not in units[m]["tests"][k]]
        pts = [(s, m) for s, m in pts if not math.isnan(s)]
        if not pts:
            out[k] = {"n": 0}
            continue
        arr = np.array([s for s, _ in pts])
        top = sorted(pts, key=lambda t: -t[0])[:6]
        out[k] = {"n": len(pts), "S_VMS": s_vms, "share_units_below_VMS": float(np.mean(arr < s_vms)),
                  "median_units": float(np.median(arr)),
                  "n_units_positive": sum(1 for _, m in pts if units[m]["tests"][k].get("positive_wo_banana")),
                  "top_units": [{"unit": m, "S": s, "lang": reg[m].lang, "genre": reg[m].genre,
                                 "content": reg[m].content[:80],
                                 "positive": units[m]["tests"][k].get("positive_wo_banana"),
                                 "marker": units[m]["tests"][k].get("marker")} for s, m in top]}
    # joint profile: in how many of the 7 tests does a manuscript reach the VMS point estimate?
    joint = []
    for m in ms:
        hits, defined = [], 0
        for k in su.TESTS:
            v = units[m]["tests"][k]
            if "undefined" in v:
                continue
            defined += 1
            if su.strength(k, v) >= su.strength(k, units["VMS"]["tests"][k]):
                hits.append(k)
        joint.append({"unit": m, "n_tests_at_or_above_VMS": len(hits), "tests": hits, "n_defined": defined,
                      "genre": reg[m].genre, "content": reg[m].content[:80]})
    joint.sort(key=lambda r: -r["n_tests_at_or_above_VMS"])
    counts = {}
    for r in joint:
        counts[r["n_tests_at_or_above_VMS"]] = counts.get(r["n_tests_at_or_above_VMS"], 0) + 1
    out["joint_profile"] = {"distribution_of_counts": dict(sorted(counts.items())), "top": joint[:10]}
    return out


def e7() -> dict:
    """Why BANANA-50 fails for H8b and P4 on LAT-DIPL: BANANA keeps token lengths and positions, so any
    position-dependence of token length (and of one-glyph tokens) survives the control."""
    from analysis.corpus import UNK
    out = {}
    for name, c in (("VMS", vms("test")), ("LAT-DIPL", D.corpus("LAT-DIPL", "test"))):
        acc = {"F": [], "I": [], "L": []}
        for ln in c.lines:
            t = ln.tokens
            if len(t) < 3:
                continue
            for i, w in enumerate(t):
                if w != UNK:
                    acc["F" if i == 0 else "L" if i == len(t) - 1 else "I"].append(len(w))
        out[name] = {pos: {"mean_len": float(np.mean(v)), "share_len1": float(np.mean(np.array(v) == 1)), "n": len(v)}
                     for pos, v in acc.items()}
    return out


def main() -> None:
    units = json.loads((RESULTS / "series2" / "test" / "units.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(e5(units), OUT / "E5_p4_stable_units.json")
    write_json(e6(units), OUT / "E6_vms_percentiles.json")
    write_json(e7(), OUT / "E7_length_by_position.json")
    write_json(e4(), OUT / "E4_null_shuf_50.json")
    print("E4-E6 written to", OUT)


if __name__ == "__main__":
    sys.exit(main())
