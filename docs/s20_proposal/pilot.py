"""Series 20 pilot (before registration R24; no VMS feature is computed anywhere in this script).

C. Definedness first: one TEST-size sample of every one of the 326 configurations (REP pool); every candidate in
   methods.s20_features.CANDIDATES is computed; a candidate that fails on any configuration is excluded.
A. Choice of F19. In series 19 the main profile failed mostly because R1 (one key) was not recognised (0/10; 3 targets
   won by R3, positional keys). Fresh targets (seeds PILOT20): 25 R1 and 25 R3 C1-type targets on the TGT pool
   (configuration drawn from the family). Replicates: 40 TEST-size samples of each of the 10 R1 and 10 R3
   configurations (REP pool). For every target: is its value inside [min; max] of the opposite family's configuration
   with the same language and the same L? Rule fixed before the run: F19 = the defined candidate with the smallest mean
   of the two shares (R1 targets inside R3, R3 targets inside R1); ties in the order of CANDIDATES.
B. Adequacy thresholds for H20 = H18 + F19 (17) and W20 = W18 + F19 (13): 12 configurations, 40 replicates (REP) and
   8 targets (TGT) each; rule as in R21/R22: the largest threshold met by >= 90% of the targets.
Output: docs/s20_proposal/pilot.json. Run: PYTHONHASHSEED=0 python -m docs.s20_proposal.pilot  (from the repo root)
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
from methods import s18_features as F18  # noqa: E402
from methods import s20_features as F20  # noqa: E402

REP, TGT = "s17rep", "s17tgt"
R_CONFIGS = tuple(f"{f}|{lang}|-|CW=-|L={l}" for f in ("R1", "R3") for lang in M.ALL5 for l in (0, 1))
ADEQ_CONFIGS = ("R1|LAT|-|CW=-|L=0", "R1|DEU|-|CW=-|L=1", "R1|ITA|-|CW=-|L=1", "R2|LAT|-|CW=-|L=0",
                "R3|LAT|-|CW=-|L=0", "R3|ARA|-|CW=-|L=1", "M2|LAT|k=2,pa=1.0|CW=RAND|L=1",
                "M3|LAT|a=1,h=1|CW=RAND|L=0", "M4|ARA|N=CIPH,W=LETTER|CW=-|L=0", "M5|HEB|P=1,h=1|CW=SLOT|L=0",
                "M1|ITA|B=SYL,h=1|CW=RAND|L=0", "M6|-|R=36,T=VMS,ng=1|CW=-|L=1")
H18 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18))
W18 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18))
N_REP, N_TGT, N_RT = 40, 8, 25
_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        _CTX = M.Ctx16()
    return _CTX


def cands(c) -> dict:
    out = {}
    for k in F20.CANDIDATES:
        try:
            out["c_" + k] = F20.candidate(c, k)
        except ValueError as e:
            out["c_" + k] = f"ERROR: {e}"
    return out


def define_job(label):
    name = f"PILOT20|define|{label}"
    c = M.sample(M.by_label()[label], ctx(), "test", REP, rng_for(name), name)
    return label, cands(c)


def job(spec):
    kind, label, i, full = spec
    name = f"PILOT20|{kind}|{label}|{i}"
    rng = rng_for(name)
    B = M.by_label()
    if kind == "rep":
        c = M.sample(B[label], ctx(), "test", REP, rng, name)
    elif kind == "tgt":
        c = M.pseudo_pair(B[label], ctx(), rng, name, TGT)[1]
    else:
        raise ValueError(kind)
    f = cands(c)
    if full:
        f.update(F18.features(c, name))
    return spec, f


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    g = [c.label for c in M.grid()]
    rt = []
    for fam in ("R1", "R3"):
        cf = [lb for lb in g if lb.startswith(fam + "|")]
        rng = rng_for(f"PILOT20|targets|{fam}")
        rt += [("tgt", cf[int(rng.integers(len(cf)))], i, False) for i in range(N_RT)]
    specs = [("rep", lb, i, lb in ADEQ_CONFIGS) for lb in sorted(set(R_CONFIGS) | set(ADEQ_CONFIGS)) for i in range(N_REP)]
    specs += rt + [("tgt", lb, 100 + i, True) for lb in ADEQ_CONFIGS for i in range(N_TGT)]
    with mp.get_context("fork").Pool(2, maxtasksperchild=50) as pool:
        defined = list(pool.imap(define_job, g, chunksize=2))
        res = list(pool.imap(job, specs, chunksize=4))
    out = {"what": "series-20 pilot, no VMS features", "definedness": {}, "candidates": {}, "adequacy": {}}
    ok = []
    for k in F20.CANDIDATES:
        bad = [lb for lb, f in defined if isinstance(f["c_" + k], str)]
        out["definedness"][k] = {"n_configs": len(defined), "failed": bad}
        if not bad:
            ok.append(k)
    fs: dict = {}
    for (kind, lb, i, _full), f in res:
        fs.setdefault((kind, lb), []).append((i, f))
    score = {}
    for k in ok:
        key = "c_" + k
        rng_of = {lb: (min(f[key] for _i, f in fs[("rep", lb)]), max(f[key] for _i, f in fs[("rep", lb)]))
                  for lb in R_CONFIGS}
        inside = {}
        for fam, opp in (("R1", "R3"), ("R3", "R1")):
            hits = []
            for (kind, lb), rows in fs.items():
                if kind != "tgt" or not lb.startswith(fam + "|"):
                    continue
                for i, f in rows:
                    if i >= 100:
                        continue
                    o = opp + lb[2:]
                    hits.append(rng_of[o][0] <= f[key] <= rng_of[o][1])
            inside[fam] = float(np.mean(hits))
        score[k] = float(np.mean(list(inside.values())))
        out["candidates"][k] = {"replicate_ranges": {lb: list(v) for lb, v in rng_of.items()},
                                "share_inside_opposite": inside, "score": score[k]}
    if not ok:
        raise RuntimeError("no candidate is defined on every configuration")
    chosen = min(ok, key=lambda k: (score[k], F20.CANDIDATES.index(k)))
    out["chosen_F19"] = chosen
    for prof, keys in (("H20", H18 + ("F19",)), ("W20", W18 + ("F19",))):
        def vec(f):
            return np.array([f["c_" + chosen] if k == "F19" else f[k] for k in keys])
        allad = []
        out["adequacy"][prof] = {}
        for lb in ADEQ_CONFIGS:
            reps = np.array([vec(f) for _i, f in fs[("rep", lb)]])
            lo, hi = reps.min(axis=0), reps.max(axis=0)
            ad = [int(np.sum((vec(f) >= lo) & (vec(f) <= hi))) for i, f in fs[("tgt", lb)] if i >= 100]
            out["adequacy"][prof][lb] = ad
            allad += ad
        allad = np.array(allad)
        share = {str(t): float(np.mean(allad >= t)) for t in range(len(keys) - 8, len(keys) + 1)}
        out["adequacy"][prof]["_all"] = {"n": int(len(allad)), "share_ge": share,
                                         "threshold_rule_0.9": max(int(t) for t, s in share.items() if s >= 0.9)}
    (ROOT / "docs" / "s20_proposal" / "pilot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")
    print(json.dumps({"definedness": {k: len(v["failed"]) for k, v in out["definedness"].items()},
                      "chosen_F19": chosen, "scores": score,
                      "adequacy": {p: out["adequacy"][p]["_all"] for p in out["adequacy"]}}, indent=1))


if __name__ == "__main__":
    main()
