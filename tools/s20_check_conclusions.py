"""SELF_REVIEW S8 (R24): every numeric claim of results/series20/CONCLUSIONS_S20.md re-derived from the JSON files."""
from __future__ import annotations

import json

from analysis.paths import ROOT

D = ROOT / "results" / "series20"


def j(name):
    return json.loads((D / name).read_text(encoding="utf-8"))


def main() -> None:
    cal, vms, es = j("calibration.json"), j("vms.json"), j("es20_1.json")
    h, w = cal["H20"], cal["W20"]
    n = 0

    def ok(name, cond):
        nonlocal n
        n += 1
        assert cond, name
    ok("H20 92/110 0.836 CP", (h["C1"]["hits"], round(h["C1"]["rate"], 3), round(h["C1"]["cp"][0], 3),
                               round(h["C1"]["cp"][1], 3)) == (92, 0.836, 0.754, 0.9))
    ok("H20 wrong 1, C2 1/150, pass", (h["C1"]["wrong"], h["C2"]["false"], h["C2"]["n"], h["passes"]) == (1, 1, 150, True))
    ok("W20 91/110 0.827 wrong 1 C2 0 pass", (w["C1"]["hits"], round(w["C1"]["rate"], 3), w["C1"]["wrong"],
                                              w["C2"]["false"], w["passes"]) == (91, 0.827, 1, 0, True))
    ok("decisions", vms["decision"]["H20"]["decision"] == vms["decision"]["W20"]["decision"] == "ŻADNA Z BADANYCH RODZIN")
    pf = h["C1"]["per_family"]
    ok("R1 6/10 R3 7/10, no R1->R3", pf["R1"]["hits"] == 6 and pf["R3"]["hits"] == 7
       and "R3" not in h["C1"]["confusion"]["R1"])
    ok("s19 R1 0/10", es["H20"]["confusion_s19"]["R1"].get("R1", 0) == 0)
    rh, rw = vms["results"]["ZL3b"]["H20"], vms["results"]["ZL3b"]["W20"]
    ok("H20 M2 margin 5.48 A 8, best 9 M5", rh["best"] == "M2" and round(rh["margin"], 2) == 5.48
       and rh["families"]["M2"]["adequacy"] == 8 and rh["families"]["M5"]["adequacy"] == 9
       and max(v["adequacy"] for v in rh["families"].values()) == 9)
    ok("W20 M4 5/13, best 7 M2", rw["best"] == "M4" and rw["families"]["M4"]["adequacy"] == 5
       and rw["families"]["M2"]["adequacy"] == 7 and max(v["adequacy"] for v in rw["families"].values()) == 7)
    ok("ES20-1 0/110 H20, 3/110 W20", es["H20"]["n_true_adequacy_le_vms_best"] == 0 and es["W20"]["n_true_adequacy_le_vms_best"] == 3
       and es["H20"]["n_C1"] == 110)
    cnt = {k: sum(k in v["outside"] for v in rh["families"].values()) for k in ("F16", "F2", "F4", "F8", "F19")}
    ok("outside counts", cnt == {"F16": 11, "F2": 10, "F4": 10, "F8": 10, "F19": 8})
    ok("F19 0.516", round(vms["features"]["ZL3b"]["test"]["F19"], 3) == 0.516)
    above = [f for f, v in rh["families"].items() if v["outside"].get("F19") == "powyżej"]
    ok("F19 above 8 incl R3", len(above) == 8 and "R3" in above)
    r3 = es["H20"]["F19_ranges"]["R3"]
    ok("R3 ITA range 0.269-0.463", r3["config"].startswith("R3|ITA") and [round(x, 3) for x in r3["range"]] == [0.269, 0.463])
    ok("IT2a no winner", all(vms["results"]["IT2a"][p]["winner"] is None for p in ("H20", "W20")))
    ok("C1 rate 84%, wrong 1%", round(h["C1"]["rate"] * 100) == 84 and round(h["C1"]["wrong_rate"] * 100) == 1)
    print(f"{n} claims checked, all hold")


if __name__ == "__main__":
    main()
