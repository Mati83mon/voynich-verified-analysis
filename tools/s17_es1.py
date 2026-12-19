"""ES17-1 (post hoc, descriptive, after the series-17 VMS stage): how unusual is the VMS adequacy compared with the
adequacy of the true family on C1 targets (TGT pools), per profile, and how often each feature lies outside the
replicate range of the selected configurations on VMS; kappa(p) of the VMS TEST glyph-unit stream (what drives F17).
Output: results/series17/es17_1.json. No decision changes."""
from __future__ import annotations

import json
from collections import Counter

from analysis import s17_tournament as T
from analysis.paths import ROOT

OUT = ROOT / "results" / "series17"


def main() -> None:
    cal = json.loads((OUT / "calibration.json").read_text(encoding="utf-8"))
    vms = json.loads((OUT / "vms.json").read_text(encoding="utf-8"))
    res = {"what": "ES17-1, post hoc description"}
    for prof in T.PROFILES:
        c1 = [x for x in cal[prof]["rows"] if x["kind"] == "C1"]
        ad = [x["true_adequacy"] for x in c1]
        fam = vms["results"]["ZL3b"][prof]["families"]
        vb = max(v["adequacy"] for v in fam.values())
        cnt = Counter(k for v in fam.values() for k in v["outside"])
        res[prof] = {"true_adequacy_distribution": {str(k): v for k, v in sorted(Counter(ad).items())},
                     "vms_best_adequacy": vb, "n_C1": len(c1),
                     "n_true_adequacy_le_vms_best": sum(a <= vb for a in ad),
                     "share_true_adequacy_le_vms_best": sum(a <= vb for a in ad) / len(c1),
                     "outside_count_per_feature": {k: cnt.get(k, 0) for k in T.PROFILES[prof]}}
    import numpy as np
    from analysis import s13_codicology as K
    from analysis.controls import vms as load_vms
    from analysis.corpus import UNK
    from methods import s17_features as F
    from methods.s16_mechanisms import SPLIT, units
    sp = json.loads(SPLIT.read_text(encoding="utf-8"))
    c = K.subcorpus(load_vms("all", "ZL3b-n.txt"), sp["test"], "VMS:test")
    seq = [u for ln in c.lines for t in ln.tokens if t != UNK for u in units(t)]
    ix = {u: i for i, u in enumerate(sorted(set(seq)))}
    a = np.array([ix[u] for u in seq])
    kap = {str(p): float(np.mean(a[:-p] == a[p:])) for p in F.LAGS}
    res["VMS_test_kappa"] = {"kappa": kap, "argmax_lag": int(max(kap, key=kap.get)),
                             "mean_units_per_token": float(np.mean([len(units(t)) for t in c.tokens() if t != UNK]))}
    (OUT / "es17_1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
