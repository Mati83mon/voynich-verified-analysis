"""SELF_REVIEW S13 (R22): every numeric claim of results/series18/CONCLUSIONS_S18.md re-derived from the JSON files.
Fails (AssertionError) on the first claim that does not hold. Run after writing the conclusions, before committing."""
from __future__ import annotations

import json
import math

from analysis.paths import ROOT

D = ROOT / "results" / "series18"


def j(name):
    return json.loads((D / name).read_text(encoding="utf-8"))


def main() -> None:
    cal, vms, e1, e2 = j("calibration.json"), j("vms.json"), j("es18_1.json"), j("es18_2.json")
    pil = json.loads((ROOT / "docs" / "s18_proposal" / "pilot.json").read_text(encoding="utf-8"))
    h, w = cal["H18"], cal["W18"]
    checks = []

    def ok(name, cond):
        checks.append(name)
        assert cond, name
    # §1
    ok("H18 C1 119/160", (h["C1"]["hits"], h["C1"]["n"]) == (119, 160) and round(h["C1"]["rate"], 3) == 0.744)
    ok("H18 wrong 7/160", h["C1"]["wrong"] == 7)
    ok("H18 C2 11/150", (h["C2"]["false"], h["C2"]["n"]) == (11, 150) and not h["passes"])
    ok("W18 C1 107/160 0.669", h and (w["C1"]["hits"], round(w["C1"]["rate"], 3)) == (107, 0.669))
    ok("W18 wrong 10/160", w["C1"]["wrong"] == 10 and w["C2"]["false"] == 6 and not w["passes"])
    ok("decisions", vms["decision"]["H18"]["decision"] == vms["decision"]["W18"]["decision"] == "NIEROZSTRZYGNIĘTE")
    # §2
    pt = h["C2"]["per_type"]
    ok("TRANS 0/25 H18", pt["TRANS"] == {"None": 25})
    ok("TRANSH 1/25 X1", pt["TRANSH"].get("X1") == 1 and sum(v for k, v in pt["TRANSH"].items() if k != "None") == 1)
    ok("AUTO 2/25 X1", pt["AUTO"].get("X1") == 2 and sum(v for k, v in pt["AUTO"].items() if k != "None") == 2)
    ok("VIG X1 7 H18, 4 W18", pt["VIG"].get("X1") == 7 and w["C2"]["per_type"]["VIG"].get("X1") == 4)
    ok("VIG->X1 F17 inside 6", e2["H18"]["VIG_won_by_X1_F17_inside"] == 6 and len(e2["H18"]["VIG_won_by_X1"]) == 7)
    m = e2["H18"]
    ok("misses 41 = 20+13+8", m["C1_misses"] == 41 and m["miss_reasons"] == {
        "ranking: best is another family": 20, "margin < ln 100 (true family on top)": 13,
        "adequacy below threshold (true family on top)": 8})
    ok("runner-up new 5, S2 4", m["runner_up_is_new_family"] == 5 and m["runner_up_when_margin_too_small"]["S2"] == 4)
    pf = h["C1"]["per_family"]
    ok("weakest families", [pf[f]["hits"] for f in ("R3", "R2", "M3", "S1", "S3")] == [3, 4, 5, 5, 5]
       and min(v["hits"] for v in pf.values()) == 3)
    cf = m["counterfactual_old_families_only"]
    ok("counterfactual H18", (cf["C1_hits"], cf["C1_n"], cf["C1_wrong"], cf["C2_false"]) == (93, 110, 1, 0))
    cw = e2["W18"]["counterfactual_old_families_only"]
    ok("counterfactual W18", (cw["C1_hits"], cw["C1_wrong"], cw["C2_false"]) == (89, 4, 6))
    # §3
    rh, rw = vms["results"]["ZL3b"]["H18"], vms["results"]["ZL3b"]["W18"]
    ok("H18 best M2 8/16 margin 23.84", rh["best"] == "M2" and rh["families"]["M2"]["adequacy"] == 8
       and round(rh["margin"], 2) == 23.84)
    ok("H18 max adequacy 11 M5", max(v["adequacy"] for v in rh["families"].values()) == 11
       and rh["families"]["M5"]["adequacy"] == 11)
    ok("W18 M2 7/12 best", rw["best"] == "M2" and rw["families"]["M2"]["adequacy"] == 7
       and max(v["adequacy"] for v in rw["families"].values()) == 7)
    ok("IT2a no winner", all(vms["results"]["IT2a"][p]["winner"] is None for p in ("H18", "W18")))
    ok("new 6 old 11", e1["H18"]["new"]["vms_best_adequacy"] == 6 and e1["H18"]["old"]["vms_best_adequacy"] == 11)
    ok("F16 16/16", sum("F16" in v["outside"] for v in rh["families"].values()) == 16)
    ok("S3 above, S1 S2 below", rh["families"]["S3"]["outside"]["F16"] == "powyżej"
       and rh["families"]["S1"]["outside"]["F16"] == rh["families"]["S2"]["outside"]["F16"] == "poniżej")
    vf = vms["features"]
    ok("F18 0.631 / 0.627", round(vf["ZL3b"]["test"]["F18"], 3) == 0.631 and round(vf["IT2a"]["test"]["F18"], 3) == 0.627)
    lag = pil["candidates"]["lag2"]["replicate_ranges"]
    ok("pilot R1 max 0.407, R2 max 0.177", round(max(v[1] for k, v in lag.items() if k.startswith("R1")), 3) == 0.407
       and round(max(v[1] for k, v in lag.items() if k.startswith("R2")), 3) == 0.177)
    out18 = {f: v["outside"].get("F18") for f, v in rh["families"].items() if "F18" in v["outside"]}
    ok("F18 outside 13: 12 above, M6 below", len(out18) == 13 and list(out18.values()).count("powyżej") == 12
       and out18.get("M6") == "poniżej")
    cnt = {k: sum(k in v["outside"] for v in rh["families"].values()) for k in ("F16", "F2", "F8", "F11", "F12", "F9", "F18")}
    ok("outside counts", cnt == {"F16": 16, "F2": 15, "F8": 15, "F11": 15, "F12": 15, "F9": 14, "F18": 13})
    ok("ln100", abs(math.log(100) - 4.605) < 1e-3)
    print(f"{len(checks)} claims checked, all hold")


if __name__ == "__main__":
    main()
