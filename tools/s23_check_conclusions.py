"""SELF_REVIEW S7 (R27): numeric claims of results/series23/CONCLUSIONS_S23.md re-derived from the JSON files."""
from __future__ import annotations

import json

from analysis.paths import ROOT

D = ROOT / "results" / "series23"


def main() -> None:
    s = json.loads((D / "surrogates.json").read_text(encoding="utf-8"))
    lit = json.loads((D / "literature.json").read_text(encoding="utf-8"))
    pr = json.loads((D / "predictions.json").read_text(encoding="utf-8"))
    x, m = s["vms_test"], s["models"]
    n = 0

    def ok(name, cond):
        nonlocal n
        n += 1
        assert cond, name

    def r(k, mod):
        return [round(v, 3) for v in m[mod]["ranges"][k]]
    ok("F19 0.516, A1 0.514-0.525", round(x["F19"], 3) == 0.516 and r("F19", "A1") == [0.514, 0.525]
       and m["A1"]["inside"]["F19"] and m["A3"]["inside"]["F19"] and m["A4"]["inside"]["F19"])
    ok("F4 2.054, A2-A4 2.059-2.085", round(x["F4"], 3) == 2.054 and round(min(m[k]["ranges"]["F4"][0] for k in ("A2", "A3", "A4")), 3) == 2.059
       and round(max(m[k]["ranges"]["F4"][1] for k in ("A2", "A3", "A4")), 3) == 2.085 and m["A5"]["inside"]["F4"])
    ok("F2", round(x["F2"], 3) == 1.796 and r("F2", "A2") == [3.312, 3.425] and r("F2", "A3") == [2.144, 2.234]
       and r("F2", "A4") == [1.758, 1.796] and not m["A4"]["inside"]["F2"])
    ok("F8 F11 F18 only A5", all(m["A5"]["inside"][k] and not any(m[o]["inside"][k] for o in ("A0", "A1", "A2", "A3", "A4"))
                                 for k in ("F8", "F11", "F18")))
    ok("F16 F17 F12 F9 F10 none", all(not any(m[o]["inside"][k] for o in m) for k in ("F16", "F17", "F12", "F9", "F10")))
    ok("A5 F16 range", r("F16", "A5") == [-0.023, -0.017] and round(x["F16"], 3) == -0.072)
    v = lit["vms"]
    ok("E->S", [round(v[k]["E_to_S"]["rate"], 3) for k in ("ZL3b:all", "ZL3b:A", "ZL3b:B", "IT2a:all")] == [0.8, 0.771, 0.816, 0.808]
       and round(min(p["E_to_S"] for p in lit["pools"].values()), 3) == 0.068 and round(max(p["E_to_S"] for p in lit["pools"].values()), 3) == 0.506)
    d = v["ZL3b:all"]["delta"]
    ok("delta", round(d["delta"], 4) == 0.0019 and [round(c, 4) for c in d["ci95"]] == [0.0017, 0.0022]
       and round(lit["pools"]["ITA"]["delta"], 4) == 0.0015 and round(v["ZL3b:A"]["delta"]["delta"], 4) == 0.0068)
    ok("replication flags", lit["replication"] == {"E_to_S": True, "delta": True})
    ok("predictions 5/6, #1 missed", sum(p["hit"] for p in pr.values()) == 5 and not pr["1"]["hit"])
    print(f"{n} claims checked, all hold")


if __name__ == "__main__":
    main()
