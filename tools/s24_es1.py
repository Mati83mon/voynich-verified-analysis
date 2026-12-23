"""ES24-1 (registered in R28 §5, descriptive, no effect on the decision): VMS TEST adequacy (profile features inside
the TEST replicate range) of every one of the 406 configurations, without configuration selection; the best
configuration of every language and the VMS features outside its range. Output: results/series24/es24_1.json."""
from __future__ import annotations

import json

from analysis import run_series24 as R
from analysis import s20_tournament as T
from analysis.paths import ROOT
from methods import s24_languages as M

OUT = ROOT / "results" / "series24"


def main() -> None:
    vms = json.loads((OUT / "vms.json").read_text(encoding="utf-8"))
    x = vms["features"]["ZL3b"]["test"]
    per = {}
    for c in M.grid():
        rows = json.loads(R.rep_path(c.label).read_text(encoding="utf-8"))["test"]
        rng = {k: (min(r[k] for r in rows), max(r[k] for r in rows)) for k in T.PROFILES["H20"]}
        per[c.label] = {"lang": c.lang or "-", "family": c.family,
                        "adequacy": {p: sum(rng[k][0] <= x[k] <= rng[k][1] for k in T.PROFILES[p]) for p in T.PROFILES},
                        "outside_H20": [k for k in T.PROFILES["H20"] if not rng[k][0] <= x[k] <= rng[k][1]]}
    langs = sorted({v["lang"] for v in per.values()})
    best = {}
    for lang in langs:
        cands = [lb for lb, v in per.items() if v["lang"] == lang]
        lb = max(cands, key=lambda b: (per[b]["adequacy"]["H20"], per[b]["adequacy"]["W20"], b))
        best[lang] = {"config": lb, **per[lb]}
    f2 = [lb for lb, v in per.items() if v["lang"] in ("VIE", "ZHO") and "F2" not in v["outside_H20"]]
    res = {"what": "ES24-1 (R28 §5), registered description", "configs": per, "best_per_language": best,
           "max_adequacy_H20_new": max(v["adequacy"]["H20"] for v in per.values() if v["lang"] in M.NEW_LANGS),
           "max_adequacy_H20_old": max(v["adequacy"]["H20"] for v in per.values() if v["lang"] not in M.NEW_LANGS),
           "best_new_language": max(M.NEW_LANGS, key=lambda g: (best[g]["adequacy"]["H20"], best[g]["adequacy"]["W20"])),
           "F2_inside_VIE_ZHO": f2}
    (OUT / "es24_1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "configs"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
