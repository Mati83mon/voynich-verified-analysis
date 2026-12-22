"""ES20-1 (registered in R24 §6, descriptive, no effect on the decision):
 - R1 <-> R3 confusion in C1 (series 20, both profiles) next to series 19 (H18/W18);
 - F19 of VMS TEST against the replicate range of the selected R1 and R3 configurations;
 - adequacy of the true family on C1 targets against the best VMS adequacy (as ES17-1).
Output: results/series20/es20_1.json."""
from __future__ import annotations

import json
from collections import Counter

from analysis import run_series20 as R
from analysis.paths import ROOT

S19 = ROOT / "results" / "series19"
S20 = ROOT / "results" / "series20"
FAM = ("R1", "R3")


def main() -> None:
    cal = json.loads((S20 / "calibration.json").read_text(encoding="utf-8"))
    c19 = json.loads((S19 / "calibration.json").read_text(encoding="utf-8"))
    vms = json.loads((S20 / "vms.json").read_text(encoding="utf-8"))
    res = {"what": "ES20-1 (R24 §6), registered description"}
    for prof, old in (("H20", "H18"), ("W20", "W18")):
        fam = vms["results"]["ZL3b"][prof]["families"]
        x = vms["features"]["ZL3b"]["test"]["F19"]
        reps = {}
        for f in FAM:
            lb = fam[f]["config"]
            rows = json.loads(R.cpath("reps", lb).read_text(encoding="utf-8"))["test"]
            reps[f] = {"config": lb, "range": [min(r["F19"] for r in rows), max(r["F19"] for r in rows)]}
        c1 = [r for r in cal[prof]["rows"] if r["kind"] == "C1"]
        vb = max(v["adequacy"] for v in fam.values())
        ad = [r["true_adequacy"] for r in c1]
        res[prof] = {
            "confusion_s20": {f: cal[prof]["C1"]["confusion"][f] for f in FAM},
            "confusion_s19": {f: c19[old]["C1"]["confusion"][f] for f in FAM},
            "F19_vms": x, "F19_ranges": reps,
            "true_adequacy_distribution": {str(k): v for k, v in sorted(Counter(ad).items())},
            "vms_best_adequacy": vb, "n_true_adequacy_le_vms_best": sum(a <= vb for a in ad), "n_C1": len(c1)}
    (S20 / "es20_1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
