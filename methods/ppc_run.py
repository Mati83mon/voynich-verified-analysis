"""Part D pipeline (R11 §5): D6 fit on TRAIN, replicate generation, feature PPC, decision."""
from __future__ import annotations

import numpy as np

from controls import corpora_s7 as CS
from controls import languages as L
from methods import generators as G
from methods import ppc as P

N_REPS = 40
FAMILY_LANGS = {"D0": [None], "D1/2": list(L.LANGS), "D3": list(L.LANGS), "D4": list(L.LANGS),
                "D5": list(G.NAIBBE_LANGS), "D5L": list(G.NAIBBE_LANGS), "D6": [None], "D7": list(L.LANGS)}


def fit_d6(ctx: G.Context) -> dict:
    vms_train = P.features(ctx.train, "VMS-TRAIN")
    n = ctx.train.n_tokens()
    rows = []
    for p0, g in G.D6_GRID:
        reps = []
        for r in range(1, G.D6_FIT_REPS + 1):
            c = G.generate("D6", None, r, ctx, {"p0": p0, "g_line": g}, n=n, label=f"R11|D|D6fit|{p0}|{g}|{r}")
            reps.append(P.features(c, f"D6fit|{p0}|{g}|{r}"))
        z2 = 0.0
        detail = {}
        for f in G.D6_FIT_FEATURES:
            vals = np.array([x[f] for x in reps])
            sd = max(float(vals.std(ddof=1)), 1e-3 * abs(vms_train[f]), 1e-9)
            z = (float(vals.mean()) - vms_train[f]) / sd
            z2 += z * z
            detail[f] = {"mean": float(vals.mean()), "sd": sd, "vms_train": vms_train[f], "z": z}
        rows.append({"p0": p0, "g_line": g, "sum_z2": z2, "detail": detail})
    best = min(rows, key=lambda r: r["sum_z2"])
    return {"grid": rows, "chosen": {"p0": best["p0"], "g_line": best["g_line"]}, "vms_train_features": vms_train}


def replicate_jobs(ctx: G.Context) -> tuple[list[tuple], dict]:
    jobs, skipped = [], {}
    for fam, langs in FAMILY_LANGS.items():
        for lang in langs:
            if lang is not None:
                ok, why = G.applicable(fam, lang, ctx)
                if not ok:
                    skipped[f"{fam}|{lang}"] = why
                    continue
            for r in range(1, N_REPS + 1):
                jobs.append((fam, lang, r))
    return jobs, skipped


def evaluate(vms_f: dict, reps: dict[str, list[dict]]) -> dict:
    per = {}
    for key, rows in reps.items():
        fam, lang = key.split("|")
        rep = {}
        for f in P.FEATURES:
            vals = [x[f] for x in rows]
            lo, hi = np.quantile(vals, [0.025, 0.975])
            rep[f] = {"vms": vms_f[f], "q025": float(lo), "q975": float(hi), "median": float(np.median(vals)),
                      "reproduced": bool(lo <= vms_f[f] <= hi)}
        per[key] = {"family": fam, "lang": None if lang == "None" else lang, "n_reps": len(rows),
                    "n_reproduced": sum(1 for v in rep.values() if v["reproduced"]), "features": rep}
    scores, best_lang = {}, {}
    for key, v in per.items():
        fam = v["family"]
        if fam == "D0":
            continue
        if fam not in scores or v["n_reproduced"] > scores[fam]:
            scores[fam] = v["n_reproduced"]
            best_lang[fam] = v["lang"]
    comp = {f: G.COMPLEXITY[f] for f in scores}
    return {"per_config": per, "scores": scores, "best_lang": best_lang, "complexity": comp,
            "decision": P.decide(scores, comp)}


def vms_features() -> dict:
    return {"ZL3b": P.features(CS.vms_part("test", "ZL3b"), "VMS-TEST-ZL3b"),
            "IT2a": P.features(CS.vms_part("test", "IT2a"), "VMS-TEST-IT2a")}
