"""ES16-1 (post hoc, descriptive, after the series-16 VMS stage): what failed in calibration and where VMS falls outside.

1. C1: how often the true family has the highest density (ranking alone, without the adequacy condition), and the
   distribution of the true family's adequacy on held-out plaintexts (the reference for reading the VMS adequacy).
2. VMS (ZL3b, profile H): for every family's selected configuration, the features outside [min; max] of its 40 TEST
   replicates and the position of the VMS value (below / above).
Output: results/series16/es16_1.json. Does not change any registered decision.
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np

from analysis import run_series16 as R
from analysis import s16_tournament as T
from analysis.paths import ROOT

OUT = ROOT / "results" / "series16"


def main() -> None:
    cal = json.loads((OUT / "calibration.json").read_text(encoding="utf-8"))
    vms = json.loads((OUT / "vms.json").read_text(encoding="utf-8"))
    res = {"what": "ES16-1, post hoc description", "C1": {}, "VMS_H_outside": {}}
    for prof in ("H", "W"):
        c1 = [x for x in cal[prof]["rows"] if x["kind"] == "C1"]
        c2 = [x for x in cal[prof]["rows"] if x["kind"] == "C2"]
        adeq = Counter(x["true_adequacy"] for x in c1)
        res["C1"][prof] = {"best_is_true": sum(x["best"] == x["family"] for x in c1), "n": len(c1),
                           "true_adequacy_distribution": {str(k): adeq[k] for k in sorted(adeq)},
                           "true_adequacy_below_threshold": sum(x["true_adequacy"] < T.MIN_ADEQ[prof] for x in c1),
                           "C2_best_family": dict(Counter(x["best"] for x in c2))}
        vb = max(v["adequacy"] for v in vms["results"]["ZL3b"][prof]["families"].values())
        res["C1"][prof]["share_true_adequacy_le_vms_best"] = sum(x["true_adequacy"] <= vb for x in c1) / len(c1)
        res["C1"][prof]["vms_best_adequacy"] = vb
    x = vms["features"]["ZL3b"]["test"]
    for fam, v in vms["results"]["ZL3b"]["H"]["families"].items():
        rows = json.loads(R.cpath("reps", v["config"]).read_text(encoding="utf-8"))["test"]
        out = {}
        for k in T.PROFILES["H"]:
            vals = np.array([r[k] for r in rows])
            if x[k] < vals.min():
                out[k] = {"vms": x[k], "reps_min": float(vals.min()), "side": "poniżej"}
            elif x[k] > vals.max():
                out[k] = {"vms": x[k], "reps_max": float(vals.max()), "side": "powyżej"}
        res["VMS_H_outside"][fam] = {"config": v["config"], "n_outside": len(out), "features": out}
    cnt = Counter(k for f in res["VMS_H_outside"].values() for k in f["features"])
    res["VMS_H_outside_count_per_feature"] = {k: cnt.get(k, 0) for k in T.PROFILES["H"]}
    (OUT / "es16_1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("C1", "VMS_H_outside_count_per_feature")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
