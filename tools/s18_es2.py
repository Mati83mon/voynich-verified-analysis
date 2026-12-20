"""ES18-2 (post hoc, descriptive, written after the series-18 calibration and VMS stages; no VMS data used): why the
calibration of H18 and W18 failed.

 a) every C1 miss classified: ranking wrong (best != true family), margin < ln 100 with the true family on top (and the
    runner-up family), adequacy below the threshold;
 b) counterfactual: the same targets and replicates, tournament restricted to the 11 series-17 families (profiles H18 /
    W18 with F18) — C1 on the old-family targets, C2 on all 150 targets;
 c) C2 VIG targets won by X1: F17 and F18 of the target against the range of the selected X1 configuration.
Output: results/series18/es18_2.json. No decision changes."""
from __future__ import annotations

import json
import math
from collections import Counter

import numpy as np

from analysis import run_series18 as R
from analysis import s18_tournament as T
from analysis.paths import ROOT
from methods import s18_mechanisms as M

OUT = ROOT / "results" / "series18"


def main() -> None:
    reps = R.load_reps()
    cfgs = M.by_label()
    tg = R.load_targets()
    res = {"what": "ES18-2, post hoc description of the calibration failure (no VMS data)"}
    old = {lb: v for lb, v in reps.items() if cfgs[lb].family in M.OLD_FAMILIES}
    for prof in T.PROFILES:
        full = T.Reps(reps, cfgs, prof)
        restricted = T.Reps(old, {lb: cfgs[lb] for lb in old}, prof)
        miss, runner_up = Counter(), Counter()
        vig_x1 = []
        cf_c1 = cf_wrong = cf_n = cf_c2 = 0
        cf_c2_types = Counter()
        for t in tg:
            r = full.run(t["train"], t["test"])
            if t["kind"] == "C1" and r["winner"] != t["family"]:
                if r["best"] != t["family"]:
                    miss["ranking: best is another family"] += 1
                elif r["margin"] < math.log(100.0):
                    miss["margin < ln 100 (true family on top)"] += 1
                    runner_up[r["ranking"][1]] += 1
                else:
                    miss["adequacy below threshold (true family on top)"] += 1
            if t["kind"] == "C2" and t["family"] == "VIG" and r["winner"] == "X1":
                lb = r["families"]["X1"]["config"]
                rows = reps[lb]["test"]
                vig_x1.append({"config": lb, "F17": t["test"]["F17"], "F17_range": [min(q["F17"] for q in rows),
                                                                                  max(q["F17"] for q in rows)],
                               "F18": t["test"]["F18"], "F18_range": [min(q["F18"] for q in rows),
                                                                      max(q["F18"] for q in rows)],
                               "adequacy": r["families"]["X1"]["adequacy"]})
            if t["kind"] == "C1" and t["family"] in M.OLD_FAMILIES:
                rr = restricted.run(t["train"], t["test"])
                cf_n += 1
                cf_c1 += rr["winner"] == t["family"]
                cf_wrong += rr["winner"] is not None and rr["winner"] != t["family"]
            if t["kind"] == "C2":
                rr = restricted.run(t["train"], t["test"])
                if rr["winner"] is not None:
                    cf_c2 += 1
                    cf_c2_types[f"{t['family']} -> {rr['winner']}"] += 1
        n_miss = sum(miss.values())
        res[prof] = {"C1_misses": n_miss, "miss_reasons": dict(miss),
                     "runner_up_when_margin_too_small": dict(runner_up.most_common()),
                     "runner_up_is_new_family": sum(v for f, v in runner_up.items() if f in M.NEW_FAMILIES),
                     "counterfactual_old_families_only": {
                         "C1_hits": cf_c1, "C1_n": cf_n, "C1_rate": cf_c1 / cf_n, "C1_wrong": cf_wrong,
                         "C2_false": cf_c2, "C2_n": sum(t["kind"] == "C2" for t in tg),
                         "C2_false_by_type": dict(cf_c2_types)},
                     "VIG_won_by_X1": vig_x1,
                     "VIG_won_by_X1_F17_inside": int(np.sum([v["F17_range"][0] <= v["F17"] <= v["F17_range"][1]
                                                             for v in vig_x1]))}
    (OUT / "es18_2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({p: {k: v for k, v in res[p].items() if k != "VIG_won_by_X1"} for p in T.PROFILES},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
