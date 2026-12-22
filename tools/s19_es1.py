"""ES19-1 (registered in R23 §6, descriptive, no effect on the decision): seed robustness of the tournament on VMS.
For each of the 11 families and both profiles, series 19 (replicates with seeds R23) against series 18 (seeds R22), the
same VMS features: is the configuration selected on VMS TRAIN the same, the VMS adequacy in both series, and are the
first three families by log density the same (series 18 ranking restricted to the 11 families).
Output: results/series19/es19_1.json."""
from __future__ import annotations

import json

from analysis.paths import ROOT
from methods import s18_mechanisms as M

S18 = ROOT / "results" / "series18"
S19 = ROOT / "results" / "series19"


def main() -> None:
    v18 = json.loads((S18 / "vms.json").read_text(encoding="utf-8"))
    v19 = json.loads((S19 / "vms.json").read_text(encoding="utf-8"))
    if v18["features"]["ZL3b"] != v19["features"]["ZL3b"]:
        raise RuntimeError("VMS features differ between series 18 and 19")
    res = {"what": "ES19-1 (R23 §6), registered description"}
    for prof in ("H18", "W18"):
        a, b = v18["results"]["ZL3b"][prof], v19["results"]["ZL3b"][prof]
        fam = {}
        for f in M.OLD_FAMILIES:
            x, y = a["families"][f], b["families"][f]
            fam[f] = {"config_s18": x["config"], "config_s19": y["config"], "same_config": x["config"] == y["config"],
                      "adequacy_s18": x["adequacy"], "adequacy_s19": y["adequacy"],
                      "loglik_s18": x["loglik"], "loglik_s19": y["loglik"]}
        r18 = [f for f in a["ranking"] if f in M.OLD_FAMILIES]
        res[prof] = {"families": fam,
                     "same_config": sum(v["same_config"] for v in fam.values()),
                     "adequacy_within_1": sum(abs(v["adequacy_s18"] - v["adequacy_s19"]) <= 1 for v in fam.values()),
                     "top3_s18": r18[:3], "top3_s19": b["ranking"][:3], "same_top3": r18[:3] == b["ranking"][:3]}
    (S19 / "es19_1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({p: {k: v for k, v in res[p].items() if k != "families"} for p in ("H18", "W18")}, indent=1))


if __name__ == "__main__":
    main()
