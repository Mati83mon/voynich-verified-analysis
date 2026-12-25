"""SELF_REVIEW S16 (R30): numeric claims of results/series27/CONCLUSIONS_S27.md re-derived from the JSON files."""
from __future__ import annotations

import json

from analysis.paths import ROOT

D = ROOT / "results" / "series27"


def main() -> None:
    cal = json.loads((D / "calibration.json").read_text(encoding="utf-8"))
    vms = json.loads((D / "vms.json").read_text(encoding="utf-8"))
    sea = json.loads((D / "search.json").read_text(encoding="utf-8"))
    ext = json.loads((D / "extract_summary.json").read_text(encoding="utf-8"))
    rows, inv = cal["held_out"], cal["invented"]
    n = 0

    def ok(name, cond):
        nonlocal n
        n += 1
        assert cond, name
    ok("decision", vms["decision"] == "NIEROZSTRZYGNIĘTE (narzędzie)" and not cal["gates_passed"])
    ok("C1 14/62 22.6%", sum(r["attributed"] == r["tradition"] for r in rows) == 14 and len(rows) == 62
       and round(100 * cal["C1"]["rate"], 1) == 22.6)
    ok("C2a 59/62 95.2%", sum(r["loto_false"] for r in rows) == 59 and round(100 * cal["C2a"]["rate"], 1) == 95.2)
    ok("C2b 13/20 65.0%", sum(r["attributed"] != "ŻADNA" for r in inv) == 13 and round(100 * cal["C2b"]["rate"], 1) == 65.0)
    tau = cal["tau"]
    others = [v for t, v in tau.items() if t != "LAT"]
    ok("tau LAT 0.066 widest, others 0.033-0.058", round(tau["LAT"], 3) == 0.066 and tau["LAT"] > max(others)
       and round(min(others), 3) == 0.033 and round(max(others), 3) == 0.058)
    ok("52 of 62 held out -> LAT", sum(r["attributed"] == "LAT" for r in rows) == 52)
    ok("12 of 20 invented -> LAT", sum(r["attributed"] == "LAT" for r in inv) == 12)
    ok("GRC HEB SYR ETH 0%", all(cal["per_tradition_C1"][t] == 0.0 for t in ("GRC", "HEB", "SYR", "ETH")))
    ok("VMS h_med 15 smallest", ext["VMS"]["h_med_median"] == 15.0
       and all(v["h_med_median"] > 15.0 for t, v in ext.items() if t != "VMS"))
    ratios = [r for g in vms["groups"] for r in g["ratios"].values()]
    ok("VMS within all 8 in all 10 groups, max 0.971", len(vms["groups"]) == 10 and len(ratios) == 80
       and max(ratios) < 1 and round(max(ratios), 3) == 0.971)
    ok("library control 4/4, 3/4", cal["ES27_4_library"] == {"vat": {"correct": 4, "n": 4}, "hd": {"correct": 3, "n": 4}})
    ok("all 10 groups LAT", vms["counts"] == {"LAT": 10})
    ok("36 candidates, Vat.sir.469 1804 first", len(sea["candidates"]) == 36
       and sea["nearest_10"][0]["manuscript"] == "Vat.sir.469" and "1804" in sea["nearest_10"][0]["date"])
    print(f"{n} claims checked, all hold")


if __name__ == "__main__":
    main()
