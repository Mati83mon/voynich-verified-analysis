"""Series 17 pilot (before registration R21; no VMS feature is computed anywhere in this script).

Questions:
 1. With multi-document plaintext pools, how many profile features (H17 = F1-F12, F15, F16, F17) of a target generated
    by a known configuration on the TARGET pool fall inside [min; max] of 40 TEST replicates of the same configuration
    generated on the REPLICATE pool? (In series 16, with one plaintext per language, 48/110 true-family targets fell
    below 12/14.) The same with the series-16 sources (single text 'rep' vs 'held') as reference.
 2. Does F17 separate Vigenere ciphertext from homophonic replicates (the series-16 C2 confusion VIG -> R2)?
Output: docs/s17_proposal/pilot.json. Run: PYTHONHASHSEED=0 python -m docs.s17_proposal.pilot  (from the repo root)
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from analysis.stats import rng_for  # noqa: E402
from methods import s16_mechanisms as M  # noqa: E402
from methods import s17_features as F  # noqa: E402

CONFIGS = ("R1|LAT|-|CW=-|L=0", "R1|DEU|-|CW=-|L=1", "R2|LAT|-|CW=-|L=0", "M3|LAT|a=1,h=1|CW=RAND|L=0",
           "M5|HEB|P=1,h=1|CW=SLOT|L=0", "M1|ITA|B=SYL,h=1|CW=RAND|L=0", "M4|ARA|N=CIPH,W=LETTER|CW=-|L=0")
H17 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17))
W17 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17))
PROFILES = {"H17": H17, "W17": W17}
N_REP, N_TGT, N_VIG = 40, 8, 10
SCHEMES = {"s17": ("s17rep", "s17tgt"), "s16": ("rep", "held")}
_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        _CTX = M.Ctx16()
    return _CTX


def job(spec):
    kind, scheme, label, i = spec
    B = M.by_label()
    rep_src, tgt_src = SCHEMES[scheme]
    name = f"PILOT17|{kind}|{scheme}|{label}|{i}"
    rng = rng_for(name)
    if kind == "rep":
        c = M.sample(B[label], ctx(), "test", rep_src, rng, name)
    elif kind == "tgt":
        c = M.pseudo_pair(B[label], ctx(), rng, name, tgt_src)[1]
    elif kind == "vig":
        c = M.c2_pair("VIG", ctx(), rng, name, tgt_src)[1]
    else:
        raise ValueError(kind)
    return spec, F.features(c, name)


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    specs = [("rep", s, lb, i) for s in SCHEMES for lb in CONFIGS for i in range(N_REP)]
    specs += [("tgt", s, lb, i) for s in SCHEMES for lb in CONFIGS for i in range(N_TGT)]
    specs += [("vig", "s17", "-", i) for i in range(N_VIG)]
    with mp.get_context("fork").Pool(2) as pool:
        res = list(pool.imap(job, specs, chunksize=4))
    feats: dict = {}
    for (kind, s, lb, i), f in res:
        feats.setdefault((kind, s, lb), []).append(f)
    out = {"what": "series-17 pilot, no VMS features", "configs": CONFIGS, "profiles": PROFILES, "adequacy": {},
           "F17": {}}
    for prof, keys in PROFILES.items():
        out["adequacy"][prof] = {}
        for s in SCHEMES:
            out["adequacy"][prof][s] = {}
            for lb in CONFIGS:
                reps = np.array([[f[k] for k in keys] for f in feats[("rep", s, lb)]])
                lo, hi = reps.min(axis=0), reps.max(axis=0)
                ad = []
                for f in feats[("tgt", s, lb)]:
                    x = np.array([f[k] for k in keys])
                    ad.append(int(np.sum((x >= lo) & (x <= hi))))
                out["adequacy"][prof][s][lb] = ad
            allad = np.array([a for v in out["adequacy"][prof][s].values() for a in v])
            out["adequacy"][prof][s]["_all"] = {"n": int(len(allad)),
                                               "quantiles_0_10_25_50": np.quantile(allad, [0, .1, .25, .5]).tolist(),
                                               "share_ge": {str(t): float(np.mean(allad >= t))
                                                            for t in range(len(keys) - 6, len(keys) + 1)}}
    r2 = [f["F17"] for f in feats[("rep", "s17", "R2|LAT|-|CW=-|L=0")]]
    r1 = [f["F17"] for f in feats[("rep", "s17", "R1|LAT|-|CW=-|L=0")]]
    vg = [f["F17"] for f in feats[("vig", "s17", "-")]]
    out["F17"] = {"R2_LAT_reps": [min(r2), float(np.median(r2)), max(r2)], "R1_LAT_reps": [min(r1), float(np.median(r1)), max(r1)],
                  "VIG_targets": [min(vg), float(np.median(vg)), max(vg)]}
    (ROOT / "docs" / "s17_proposal" / "pilot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")
    print(json.dumps({"adequacy_all": {p: {s: out["adequacy"][p][s]["_all"] for s in SCHEMES} for p in PROFILES},
                      "F17": out["F17"]}, indent=1))


if __name__ == "__main__":
    main()
