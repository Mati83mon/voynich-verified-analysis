"""Series 18 pilot (before registration R22; no VMS feature is computed anywhere in this script).

Second run (seeds PILOT18B). The first run (seeds PILOT18, candidates fin and ini; its output kept as
docs/s18_proposal/pilot_run1.json) found both candidates useless (score 1.0); lag2 was added and everything was
recomputed on new seeds. The selection rule did not change.
A. Choice of F18. Series 17 lost the calibration of H17 because 6/25 columnar-transposition targets (C2 TRANS) won as
   homophonic substitution (R2). For each candidate in methods.s18_features.CANDIDATES the pilot measures the share of
   fresh TRANS targets (seeds PILOT18B, never used in series 17) whose value lies inside [min; max] of the 40 TEST
   replicates of at least one R2 configuration, and the same for R1. Rule fixed before the run: F18 = the candidate
   with the smallest max(share inside R2, share inside R1); ties in the order of CANDIDATES. No feature of the new C2
   types AUTO and TRANSH is computed here (part C only generates them once to catch errors); they stay unseen until
   the registered calibration.
B. Adequacy thresholds for H18 = H17 + F18 and W18 = W17 + F18: 12 configurations (7 of the series-17 pilot, one of
   each new family), 40 replicates on the REP pool and 8 targets on the TGT pool each. Rule as in R21: the largest
   threshold met by >= 90% of the targets.
C. Generation sweep without features: every new configuration (160) once at TRAIN size and once at TEST size on the
   REP pool and once as a C1 pair on the TGT pool; AUTO and TRANSH once as C2 pairs. Fails on any error; records the
   slowest generation.
Output: docs/s18_proposal/pilot.json. Run: PYTHONHASHSEED=0 python -m docs.s18_proposal.pilot  (from the repo root)
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from analysis.stats import rng_for  # noqa: E402
from methods import s16_mechanisms as M  # noqa: E402
from methods import s17_features as F17  # noqa: E402
from methods import s18_features as F18  # noqa: E402
from methods import s18_mechanisms as S  # noqa: E402

R_CONFIGS = tuple(f"{f}|{lang}|-|CW=-|L={l}" for f in ("R1", "R2") for lang in M.ALL5 for l in (0, 1))
ADEQ_CONFIGS = ("R1|LAT|-|CW=-|L=0", "R1|DEU|-|CW=-|L=1", "R2|LAT|-|CW=-|L=0", "M3|LAT|a=1,h=1|CW=RAND|L=0",
                "M5|HEB|P=1,h=1|CW=SLOT|L=0", "M1|ITA|B=SYL,h=1|CW=RAND|L=0", "M4|ARA|N=CIPH,W=LETTER|CW=-|L=0",
                "X1|LAT|k=2,pa=1.0|CW=SLOT|L=0", "X2|ITA|K=300,C=HOMO|CW=RAND|L=1",
                "S1|DEU|a=1,h=6,lam=1.0|CW=SLOT|L=0", "S2|ARA|m=3.0,lam=1.0|CW=-|L=1", "S3|LAT|a=0,q=0.6|CW=SLOT|L=0")
H17 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17))
W17 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17))
N_REP, N_TGT, N_TRANS, N_VIG = 40, 8, 25, 10
REP, TGT = "s17rep", "s17tgt"
_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        _CTX = M.Ctx16()
    return _CTX


def feats(c, name) -> dict:
    f = F17.features(c, name)
    for k in F18.CANDIDATES:
        f["c_" + k] = F18.candidate(c, k, name)
    return f


def job(spec):
    kind, label, i = spec
    name = f"PILOT18B|{kind}|{label}|{i}"
    rng = rng_for(name)
    B = S.by_label()
    if kind == "rep":
        c = S.sample(B[label], ctx(), "test", REP, rng, name)
    elif kind == "tgt":
        c = S.pseudo_pair(B[label], ctx(), rng, name, TGT)[1]
    elif kind in ("TRANS", "VIG"):
        c = S.c2_pair(kind, ctx(), rng, name, TGT)[1]
    else:
        raise ValueError(kind)
    return spec, feats(c, name)


def sweep_job(spec):
    kind, label = spec
    t0 = time.time()
    name = f"PILOT18B|sweep|{kind}|{label}"
    rng = rng_for(name)
    if kind == "rep":
        cfg = S.by_label()[label]
        for part in ("train", "test"):
            S.sample(cfg, ctx(), part, REP, rng, name + "|" + part)
    elif kind == "tgt":
        S.pseudo_pair(S.by_label()[label], ctx(), rng, name, TGT)
    elif kind == "c2":
        S.c2_pair(label, ctx(), rng, name, TGT)
    else:
        raise ValueError(kind)
    return spec, round(time.time() - t0, 2)


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    labels = sorted(set(R_CONFIGS) | set(ADEQ_CONFIGS))
    specs = [("rep", lb, i) for lb in labels for i in range(N_REP)]
    specs += [("tgt", lb, i) for lb in ADEQ_CONFIGS for i in range(N_TGT)]
    specs += [("TRANS", "-", i) for i in range(N_TRANS)] + [("VIG", "-", i) for i in range(N_VIG)]
    sweep = [("rep", c.label) for c in S.new_grid()] + [("tgt", c.label) for c in S.new_grid()]
    sweep += [("c2", k) for k in ("AUTO", "TRANSH")]
    with mp.get_context("fork").Pool(2, maxtasksperchild=50) as pool:
        swept = list(pool.imap(sweep_job, sweep, chunksize=2))
        res = list(pool.imap(job, specs, chunksize=4))
    fs: dict = {}
    for (kind, lb, _i), f in res:
        fs.setdefault((kind, lb), []).append(f)
    out = {"what": "series-18 pilot, no VMS features", "rule_F18": "min over candidates of max(share TRANS inside R2, "
           "share TRANS inside R1); ties in the order of CANDIDATES", "candidates": {}, "adequacy": {}}
    # ---------------------------------------------------------------- A
    score = {}
    for cand in F18.CANDIDATES:
        key = "c_" + cand
        rng_of = {lb: (min(f[key] for f in fs[("rep", lb)]), max(f[key] for f in fs[("rep", lb)])) for lb in R_CONFIGS}
        tv = [f[key] for f in fs[("TRANS", "-")]]
        vv = [f[key] for f in fs[("VIG", "-")]]
        inside = {fam: float(np.mean([any(rng_of[lb][0] <= v <= rng_of[lb][1] for lb in R_CONFIGS
                                           if lb.startswith(fam)) for v in tv])) for fam in ("R1", "R2")}
        score[cand] = max(inside.values())
        out["candidates"][cand] = {"replicate_ranges": {lb: list(v) for lb, v in rng_of.items()},
                                   "TRANS_min_med_max": [min(tv), float(np.median(tv)), max(tv)],
                                   "VIG_min_med_max": [min(vv), float(np.median(vv)), max(vv)],
                                   "TRANS_share_inside": inside, "score": score[cand]}
    chosen = min(F18.CANDIDATES, key=lambda c: (score[c], F18.CANDIDATES.index(c)))
    out["chosen_F18"] = chosen
    # ---------------------------------------------------------------- B
    profiles = {"H18": H17 + ("F18",), "W18": W17 + ("F18",)}
    for prof, keys in profiles.items():
        out["adequacy"][prof] = {}
        allad = []
        for lb in ADEQ_CONFIGS:
            def vec(f):
                return np.array([f["c_" + chosen] if k == "F18" else f[k] for k in keys])
            reps = np.array([vec(f) for f in fs[("rep", lb)]])
            lo, hi = reps.min(axis=0), reps.max(axis=0)
            ad = [int(np.sum((vec(f) >= lo) & (vec(f) <= hi))) for f in fs[("tgt", lb)]]
            out["adequacy"][prof][lb] = ad
            allad += ad
        allad = np.array(allad)
        share = {str(t): float(np.mean(allad >= t)) for t in range(len(keys) - 8, len(keys) + 1)}
        out["adequacy"][prof]["_all"] = {"n": int(len(allad)), "quantiles_0_10_25_50":
                                         np.quantile(allad, [0, .1, .25, .5]).tolist(), "share_ge": share,
                                         "threshold_rule_0.9": max(int(t) for t, s in share.items() if s >= 0.9)}
    # ---------------------------------------------------------------- C
    out["sweep"] = {"n_jobs": len(swept), "errors": 0, "max_s": max(t for _s, t in swept),
                    "slowest": sorted(([f"{k}|{lb}", t] for (k, lb), t in swept), key=lambda x: -x[1])[:5]}
    (ROOT / "docs" / "s18_proposal" / "pilot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")
    print(json.dumps({"chosen_F18": chosen, "scores": score,
                      "adequacy": {p: out["adequacy"][p]["_all"] for p in profiles}, "sweep": out["sweep"]}, indent=1))


if __name__ == "__main__":
    main()
