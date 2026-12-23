"""Series 22, exploratory description after the pilot gate closed the series (NOT registered, no decision).

The pilot rule (docs/s22_proposal/pilot.py) excluded P1 (own C1 hits 2/5 in W20), so no tournament was registered.
This script only describes, without a tournament, where VMS (series-20 features, ZL3b TEST) lies relative to the TEST
replicates of every P1 configuration: is F19 (edge specialisation) inside the range, and how many profile features of
VMS fall inside the replicate ranges. Output: results/series22/explore_p1.json."""
from __future__ import annotations

import json
import re

from analysis import s20_tournament as T
from analysis.paths import ROOT
from methods import s22_mechanisms as M

OUT = ROOT / "results" / "series22"


def main() -> None:
    x = json.loads((ROOT / "results" / "series20" / "vms.json").read_text(encoding="utf-8"))["features"]["ZL3b"]["test"]
    rows_out = {}
    for c in M.new_grid():
        p = OUT / "cache" / "reps" / (re.sub(r"[^A-Za-z0-9._-]+", "_", c.label) + ".json")
        rows = json.loads(p.read_text(encoding="utf-8"))["test"]
        rng = {k: (min(r[k] for r in rows), max(r[k] for r in rows)) for k in T.PROFILES["H20"]}
        rows_out[c.label] = {"F19_range": list(rng["F19"]), "F19_vms_inside": rng["F19"][0] <= x["F19"] <= rng["F19"][1],
                             "features_inside": {p: sum(rng[k][0] <= x[k] <= rng[k][1] for k in T.PROFILES[p])
                                                 for p in T.PROFILES},
                             "outside": [k for k in T.PROFILES["H20"] if not rng[k][0] <= x[k] <= rng[k][1]]}
    inside = [lb for lb, v in rows_out.items() if v["F19_vms_inside"]]
    res = {"what": "exploratory, not registered, no decision", "F19_vms": x["F19"], "configs": rows_out,
           "n_configs": len(rows_out), "n_F19_inside": len(inside),
           "max_features_inside_H20": max(v["features_inside"]["H20"] for v in rows_out.values()),
           "max_features_inside_H20_among_F19_inside": max((rows_out[lb]["features_inside"]["H20"] for lb in inside), default=None),
           "best_config_H20": max(rows_out, key=lambda lb: rows_out[lb]["features_inside"]["H20"])}
    (OUT / "explore_p1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "configs"}, indent=1))


if __name__ == "__main__":
    main()
