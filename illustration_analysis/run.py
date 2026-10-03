"""Part E runner (R11 §6).

    python -m illustration_analysis.run --all

Same gate as the text runner (registration commit strictly before the commit that added this file; registration text
intact; clean code). Needs network (IIIF / Wellcome API / Hugging Face) and CPU torch + transformers.
Writes results/series7/illustrations/: pools.json (metadata), features.npz (vectors), results.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time

import numpy as np

from analysis.paths import RESULTS
from analysis.run_all import git, log
from analysis.run_series7 import check_gate, dump, load
from analysis.stats import rng_for
from illustration_analysis import analysis as A
from illustration_analysis import embed as E
from illustration_analysis import images as I
from illustration_analysis import sources as SRC

OUT = RESULTS / "series7" / "illustrations"
LEVEL_POOLS = ["EUR-MS", "EUR-PRINT", "CHN", "MOD-BOT"]


def build_features(records: list[dict], revision: str) -> dict:
    dino = E.Dino(revision)
    full, crop, meta = [], [], []
    for i, r in enumerate(records):
        p = I.download(r["url"])
        img = I.load_rgb(p)
        c, info = I.plant_crop(img)
        full.append(I.pad_square(img))
        crop.append(I.pad_square(c))
        meta.append({**r, "crop": info, "w": int(img.shape[1]), "h": int(img.shape[0])})
        if (i + 1) % 100 == 0:
            log(f"   images {i + 1}/{len(records)}")
    feats = {"dino_full": dino(full), "dino_crop": dino(crop),
             "cls_full": np.stack([E.classical(x) for x in full]), "cls_crop": np.stack([E.classical(x) for x in crop])}
    return {"meta": meta, **feats}


def run_statistics(F: dict, meta: list[dict], pools: dict, kind: str) -> dict:
    idx = {m["id"]: i for i, m in enumerate(meta)}

    def X(ids, which):
        return F[f"{kind}_{which}"][[idx[i] for i in ids]]
    out = {}
    cal = {}
    for name, pool, minq in (("E-CAL-1", "MOD-BOT", 0), ("E-CAL-2", "CHN", A.MIN_QUERIES_CAL2)):
        recs = pools["calibration"][pool]
        ids = [r["id"] for r in recs]
        cal[name] = A.retrieval_calibration(X(ids, "crop"), [r["label"] for r in recs],
                                            [r["source_id"] or r["id"] for r in recs], name,
                                            rng_for(f"R11|E|{name}|{kind}"), min_queries=minq)
    out["calibration"] = cal
    ref_ids = [r["id"] for p in LEVEL_POOLS for r in pools["level"][p]]
    pool_of = [p for p in LEVEL_POOLS for _r in pools["level"][p]]
    vms_ids = [r["id"] for r in pools["VMS-H"]]
    out["level1"] = A.level1(X(vms_ids, "full"), X(ref_ids, "full"), pool_of, LEVEL_POOLS, rng_for(f"R11|E|L1|{kind}"),
                             X([r["id"] for r in pools["modbot_holdout"]], "full"),
                             X([r["id"] for r in pools["VMS-OTHER"]], "full"))
    gate_ok = bool(cal["E-CAL-1"]["passes"] and cal["E-CAL-2"]["passes"])
    if gate_ok:
        ref2 = [r for p in ("EUR-MS", "EUR-PRINT", "CHN") for r in pools["level"][p]]
        mb = pools["calibration"]["MOD-BOT"]
        t05 = max(cal["E-CAL-1"]["t_precision_0.5"], cal["E-CAL-2"]["t_precision_0.5"])
        out["level2"] = A.level2(X(vms_ids, "crop"), X([r["id"] for r in ref2], "crop"), X([r["id"] for r in mb], "crop"),
                                 t05, rng_for(f"R11|E|L2|{kind}"), ref2, pools["VMS-H"])
        out["level2"]["t05"] = t05
        out["level2"]["status"] = "wykonany"
    else:
        why = []
        for name in ("E-CAL-1", "E-CAL-2"):
            c = cal[name]
            if not c["feasible"]:
                why.append(f"{name} niewykonalna ({c['n_queries']} zapytań z parą dodatnią)")
            elif not c["passes"]:
                why.append(f"{name} niezaliczona")
        out["level2"] = {"status": "zablokowany — " + "; ".join(why), "candidates": []}
    out["level3"] = {"status": "niewykonywany w tej serii (R11 §E.4)"}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", required=True)
    ap.parse_args()
    gate = check_gate(code_file="illustration_analysis/run.py")
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pp = OUT / "pools.json"
    if pp.exists():
        pools = load(pp)
    else:
        log("E: building pools from manifests/APIs")
        pools = SRC.build_pools()
        dump(pp, pools)
    records = SRC.all_records(pools)
    fp = OUT / "features.npz"
    mp_ = OUT / "features_meta.json"
    if fp.exists() and mp_.exists():
        z = np.load(fp)
        F = {k: z[k] for k in z.files}
        fmeta = load(mp_)
    else:
        rev = E.resolve_revision()
        log(f"E: {len(records)} images, {E.MODEL_ID}@{rev[:10]}")
        b = build_features(records, rev)
        fmeta = {"model": E.MODEL_ID, "revision": rev, "records": b.pop("meta")}
        np.savez_compressed(fp, **b)
        dump(mp_, fmeta)
        F = b
    meta = fmeta["records"]
    res = {"primary_dino": run_statistics(F, meta, pools, "dino"),
           "auxiliary_classical": run_statistics(F, meta, pools, "cls"),
           "counts": {"VMS-H": len(pools["VMS-H"]), "VMS-OTHER": len(pools["VMS-OTHER"]),
                      "level": {k: len(v) for k, v in pools["level"].items()},
                      "calibration": {k: len(v) for k, v in pools["calibration"].items()},
                      "modbot_holdout": len(pools["modbot_holdout"]), "full": pools["full_counts"],
                      "cropped_share": float(np.mean([m["crop"]["cropped"] for m in meta]))},
           "model": {"id": fmeta["model"], "revision": fmeta["revision"]},
           **gate, "git_head_at_run": git("rev-parse", "HEAD"),
           "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "runtime_s": round(time.time() - t0, 1)}
    dump(OUT / "results.json", res)
    log(json.dumps({k: res["primary_dino"]["calibration"][k].get("passes") for k in ("E-CAL-1", "E-CAL-2")}))


if __name__ == "__main__":
    main()
