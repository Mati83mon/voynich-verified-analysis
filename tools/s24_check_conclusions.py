"""SELF_REVIEW S8 (R28): numeric claims of results/series24/CONCLUSIONS_S24.md re-derived from the JSON files."""
from __future__ import annotations

import json

from analysis import run_series24 as R
from analysis.paths import ROOT

D = ROOT / "results" / "series24"


def main() -> None:
    cal = json.loads((D / "calibration.json").read_text(encoding="utf-8"))
    vms = json.loads((D / "vms.json").read_text(encoding="utf-8"))
    es = json.loads((D / "es24_1.json").read_text(encoding="utf-8"))
    h, w = cal["H20"], cal["W20"]
    n = 0

    def ok(name, cond):
        nonlocal n
        n += 1
        assert cond, name
    ok("H20 97/110 0.882 CP", (h["C1"]["hits"], round(h["C1"]["rate"], 3), [round(c, 3) for c in h["C1"]["cp"]],
                               h["C1"]["wrong"], h["C2"]["false"], h["passes"]) == (97, 0.882, [0.806, 0.936], 3, 2, True))
    ok("W20 92/110 0.836", (w["C1"]["hits"], round(w["C1"]["rate"], 3), w["C1"]["wrong"], w["C2"]["false"], w["passes"])
       == (92, 0.836, 2, 1, True))
    ok("decisions", vms["decision"]["H20"]["decision"] == vms["decision"]["W20"]["decision"] == "ŻADNA Z BADANYCH RODZIN")
    r = vms["results"]["ZL3b"]["H20"]
    ok("H20 best R3 ZHO L1, margin 4.50, A 9", r["best"] == "R3" and r["families"]["R3"]["config"] == "R3|ZHO|-|CW=-|L=1"
       and round(r["margin"], 2) == 4.50 and r["families"]["R3"]["adequacy"] == 9)
    ok("best new ZHO 9", es["best_new_language"] == "ZHO" and es["max_adequacy_H20_new"] == 9
       and es["best_per_language"]["ZHO"]["config"] == "R3|ZHO|-|CW=-|L=1")
    ok("F2 inside 5 ZHO, no VIE", len(es["F2_inside_VIE_ZHO"]) == 5 and all("|ZHO|" in x for x in es["F2_inside_VIE_ZHO"]))
    c = es["configs"]["R3|ZHO|-|CW=-|L=1"]
    ok("R3 ZHO F4 F19 inside", "F4" not in c["outside_H20"] and "F19" not in c["outside_H20"] and "F2" not in c["outside_H20"])
    rows = json.loads(R.rep_path("R3|ZHO|-|CW=-|L=1").read_text(encoding="utf-8"))["test"]
    x = vms["features"]["ZL3b"]["test"]

    def rg(k):
        return [round(min(q[k] for q in rows), 3), round(max(q[k] for q in rows), 3)]
    ok("F2 range 1.40-2.59", rg("F2") == [1.404, 2.591])
    ok("TTR 0.288 vs 0.148-0.165", round(x["F6"], 3) == 0.288 and rg("F6") == [0.148, 0.165])
    ok("hapax 0.672 vs 0.525-0.571", round(x["F7"], 3) == 0.672 and rg("F7") == [0.525, 0.571])
    ok("ZHO outside F8 F11 F12 F16", all(k in c["outside_H20"] for k in ("F8", "F11", "F12", "F16")))
    ok("VIE 3/17", es["best_per_language"]["VIE"]["adequacy"]["H20"] == 3)
    ok("best overall M5 DEU/ITA 11", es["max_adequacy_H20_old"] == 11 and es["best_per_language"]["DEU"]["config"].startswith("M5")
       and es["best_per_language"]["ITA"]["adequacy"]["H20"] == 11)
    print(f"{n} claims checked, all hold")


if __name__ == "__main__":
    main()
