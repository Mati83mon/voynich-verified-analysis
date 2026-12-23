"""Series 21 pilot (before registration R25; no VMS feature is computed anywhere in this script).

Mini-calibration of the new families (lesson I5 of series 18): the new families enter the registered tournament only
if a small tournament with them and all old families behaves.

1. Replicates of the 44 new configurations (S4, S5): 20 TRAIN + 40 TEST samples each on the REP pool, with the seeds
   the registered run will use (`R25|<label>|<part>|<r>`), written to results/series21/cache/reps/ in the runner's
   format. The registered `reps` stage finds them and does not recompute them (R25 §3 discloses this).
   Old families: the series-20 replicates (results/series20/cache/reps, seeds R24), unchanged.
2. Pilot targets (seeds PILOT21, never used again): C1 5 per family for the 13 families (65) and C2 10 per type for the
   6 types (60), TGT pool.
3. Tournament with profiles H20 / W20 (series-20 rule and thresholds) on all 370 configurations.
Rule fixed before the run: a new family is kept only if, in BOTH profiles,
  (a) no C2 target wins as that family, (b) no C1 target of another family wins as that family, and
  (c) the family wins at least 3 of its own 5 C1 targets.
Output: docs/s21_proposal/pilot.json. Run: PYTHONHASHSEED=0 python -m docs.s21_proposal.pilot  (from the repo root)
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from analysis import run_series8 as R8  # noqa: E402
from analysis import s20_tournament as T  # noqa: E402
from analysis.stats import rng_for  # noqa: E402
from methods import s20_features as F  # noqa: E402
from methods import s21_mechanisms as S  # noqa: E402

REP, TGT = "s17rep", "s17tgt"
CACHE21 = ROOT / "results" / "series21" / "cache" / "reps"
CACHE20 = ROOT / "results" / "series20" / "cache" / "reps"
N_C1, N_C2 = 5, 10
_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        _CTX = S.Ctx16()
    return _CTX


def cfile(d: Path, label: str) -> Path:
    return d / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")


def rep_job(label: str) -> str:
    p = cfile(CACHE21, label)
    if p.exists():
        return label
    cfg = S.by_label()[label]
    t0 = time.time()
    res = {"label": label, "train": [], "test": []}
    for part, n in (("train", T.N_TRAIN_REPS), ("test", T.N_TEST_REPS)):
        for r in range(n):
            name = f"R25|{label}|{part}|{r}"
            c = S.sample(cfg, ctx(), part, REP, rng_for(name), name)
            res[part].append(F.features(c, name))
    res["runtime_s"] = round(time.time() - t0, 1)
    R8.dump(p, res)
    return label


def target_job(spec):
    kind, fam, i, label = spec
    name = f"PILOT21|{kind}|{fam}|{i}"
    rng = rng_for(name)
    if kind == "C1":
        a, b = S.pseudo_pair(S.by_label()[label], ctx(), rng, name, TGT)
    else:
        a, b = S.c2_pair(fam, ctx(), rng, name, TGT)
    return {"kind": kind, "family": fam, "i": i, "config": label,
            "train": F.features(a, name + ":train"), "test": F.features(b, name + ":test")}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    CACHE21.mkdir(parents=True, exist_ok=True)
    g = S.grid()
    new = [c.label for c in S.new_grid()]
    specs = []
    for fam in S.FAMILIES:
        cf = [c.label for c in g if c.family == fam]
        rng = rng_for(f"PILOT21|C1|{fam}")
        specs += [("C1", fam, i, cf[int(rng.integers(len(cf)))]) for i in range(N_C1)]
    specs += [("C2", k, i, None) for k in S.C2_TYPES for i in range(N_C2)]
    with mp.get_context("fork").Pool(2, maxtasksperchild=10) as pool:
        list(pool.imap_unordered(rep_job, new, chunksize=1))
        targets = list(pool.imap(target_job, specs, chunksize=2))
    reps = {}
    for c in g:
        d = CACHE20 if c.family in S.OLD_FAMILIES else CACHE21
        r = R8.load(cfile(d, c.label))
        reps[c.label] = {"train": r["train"], "test": r["test"]}
    cfgs = S.by_label()
    out = {"what": "series-21 pilot mini-calibration, no VMS features", "n_targets": len(targets), "profiles": {}}
    keep = {f: True for f in S.NEW_FAMILIES}
    for prof in T.PROFILES:
        tour = T.Reps(reps, cfgs, prof)
        rows = []
        for t in targets:
            r = tour.run(t["train"], t["test"])
            rows.append({"kind": t["kind"], "family": t["family"], "winner": r["winner"], "best": r["best"]})
        c1 = [x for x in rows if x["kind"] == "C1"]
        c2 = [x for x in rows if x["kind"] == "C2"]
        per = {f: {"hits": sum(x["winner"] == f for x in c1 if x["family"] == f),
                   "winners": dict(Counter(str(x["winner"]) for x in c1 if x["family"] == f))} for f in S.FAMILIES}
        c2w = {k: dict(Counter(str(x["winner"]) for x in c2 if x["family"] == k)) for k in S.C2_TYPES}
        checks = {}
        for f in S.NEW_FAMILIES:
            a = sum(x["winner"] == f for x in c2)
            b = sum(x["winner"] == f for x in c1 if x["family"] != f)
            c = per[f]["hits"]
            checks[f] = {"C2_won_as_family": a, "other_C1_won_as_family": b, "own_hits": c,
                         "passes": a == 0 and b == 0 and c >= 3}
            keep[f] = keep[f] and checks[f]["passes"]
        out["profiles"][prof] = {
            "C1_hits": sum(x["winner"] == x["family"] for x in c1), "C1_n": len(c1),
            "C1_wrong": sum(x["winner"] is not None and x["winner"] != x["family"] for x in c1),
            "C2_false": sum(x["winner"] is not None for x in c2), "C2_n": len(c2),
            "per_family": per, "C2_winners": c2w, "new_family_checks": checks}
    out["keep"] = keep
    (ROOT / "docs" / "s21_proposal" / "pilot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")
    print(json.dumps({p: {k: v for k, v in out["profiles"][p].items() if k not in ("per_family", "C2_winners")}
                      for p in out["profiles"]} | {"keep": keep}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
