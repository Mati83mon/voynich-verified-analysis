"""ES18-1 (post hoc, descriptive, after the series-18 VMS stage): adequacy of the true family on C1 targets compared
with the best VMS adequacy, per profile and separately for the old and the new families; how often each VMS feature lies
outside the replicate range of the selected configurations (old / new families). Output: results/series18/es18_1.json.
No decision changes."""
from __future__ import annotations

import json
from collections import Counter

from analysis import s18_tournament as T
from analysis.paths import ROOT
from methods import s18_mechanisms as M

OUT = ROOT / "results" / "series18"


def main() -> None:
    cal = json.loads((OUT / "calibration.json").read_text(encoding="utf-8"))
    vms = json.loads((OUT / "vms.json").read_text(encoding="utf-8"))
    res = {"what": "ES18-1, post hoc description"}
    for prof in T.PROFILES:
        c1 = [x for x in cal[prof]["rows"] if x["kind"] == "C1"]
        ad = [x["true_adequacy"] for x in c1]
        fam = vms["results"]["ZL3b"][prof]["families"]
        vb = max(v["adequacy"] for v in fam.values())
        out = {"true_adequacy_distribution": {str(k): v for k, v in sorted(Counter(ad).items())},
               "vms_best_adequacy": vb, "n_C1": len(c1),
               "n_true_adequacy_le_vms_best": sum(a <= vb for a in ad),
               "share_true_adequacy_le_vms_best": sum(a <= vb for a in ad) / len(c1)}
        for grp, fams in (("old", M.OLD_FAMILIES), ("new", M.NEW_FAMILIES)):
            cnt = Counter(k for f in fams for k in fam[f]["outside"])
            out[grp] = {"vms_best_adequacy": max(fam[f]["adequacy"] for f in fams),
                        "outside_count_per_feature": {k: cnt.get(k, 0) for k in T.PROFILES[prof]},
                        "n_families": len(fams)}
        res[prof] = out
    (OUT / "es18_1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
