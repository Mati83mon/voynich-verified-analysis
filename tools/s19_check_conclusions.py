"""SELF_REVIEW S8 (R23): every numeric claim of results/series19/CONCLUSIONS_S19.md re-derived from the JSON files."""
from __future__ import annotations

import json

from analysis.paths import ROOT

D = ROOT / "results" / "series19"


def j(name, d=D):
    return json.loads((d / name).read_text(encoding="utf-8"))


def main() -> None:
    cal, vms, es = j("calibration.json"), j("vms.json"), j("es19_1.json")
    e2 = j("es18_2.json", ROOT / "results" / "series18")
    h, w = cal["H18"], cal["W18"]
    n = 0

    def ok(name, cond):
        nonlocal n
        n += 1
        assert cond, name
    ok("H18 C1 82/110 0.745", (h["C1"]["hits"], h["C1"]["n"], round(h["C1"]["rate"], 3)) == (82, 110, 0.745))
    ok("H18 wrong 6 0.055", h["C1"]["wrong"] == 6 and round(h["C1"]["wrong_rate"], 3) == 0.055)
    ok("H18 C2 0/150, fail", h["C2"]["false"] == 0 and h["C2"]["n"] == 150 and not h["passes"])
    ok("W18 84/110 0.764 wrong 5 C2 6 pass", (w["C1"]["hits"], round(w["C1"]["rate"], 3), w["C1"]["wrong"],
                                               w["C2"]["false"], w["passes"]) == (84, 0.764, 5, 6, True))
    ok("decisions", vms["decision"]["H18"]["decision"] == "NIEROZSTRZYGNIĘTE"
       and vms["decision"]["W18"]["decision"] == "ŻADNA Z BADANYCH RODZIN")
    cf = e2["H18"]["counterfactual_old_families_only"]
    ok("ES18-2 93/110, 1 wrong", (cf["C1_hits"], cf["C1_wrong"]) == (93, 1))
    ok("R1 0/10, 3 -> R3", h["C1"]["per_family"]["R1"]["hits"] == 0 and h["C1"]["confusion"]["R1"].get("R3") == 3)
    rh, rw = vms["results"]["ZL3b"]["H18"], vms["results"]["ZL3b"]["W18"]
    ok("W18 M2 6/12, best 7/12 M5", rw["best"] == "M2" and rw["families"]["M2"]["adequacy"] == 6
       and rw["families"]["M5"]["adequacy"] == 7 and max(v["adequacy"] for v in rw["families"].values()) == 7)
    ok("H18 M2 7/16, best 11 M5", rh["best"] == "M2" and rh["families"]["M2"]["adequacy"] == 7
       and rh["families"]["M5"]["adequacy"] == 11 and max(v["adequacy"] for v in rh["families"].values()) == 11)
    cnt = {k: sum(k in v["outside"] for v in rh["families"].values()) for k in ("F16", "F2", "F8", "F18")}
    ok("outside counts", cnt == {"F16": 11, "F2": 10, "F8": 10, "F18": 8})
    ok("IT2a no winner", all(vms["results"]["IT2a"][p]["winner"] is None for p in ("H18", "W18")))
    ok("ES19-1 configs 6/11, 3/11", es["H18"]["same_config"] == 6 and es["W18"]["same_config"] == 3)
    ok("ES19-1 adequacy 9/11, 11/11", es["H18"]["adequacy_within_1"] == 9 and es["W18"]["adequacy_within_1"] == 11)
    ok("M2 first both", es["H18"]["top3_s18"][0] == es["H18"]["top3_s19"][0] == es["W18"]["top3_s18"][0]
       == es["W18"]["top3_s19"][0] == "M2")
    d = es["vms_feature_differences"]
    big = max((abs(v), part, k) for part in d for k, v in d[part].items())
    ok("max diff F16 test 0.0019", big[1:] == ("test", "F16") and round(big[0], 4) == 0.0019)
    ok("C2 types all 0 in H18", all(list(v) == ["None"] for v in h["C2"]["per_type"].values()))
    print(f"{n} claims checked, all hold")


if __name__ == "__main__":
    main()
