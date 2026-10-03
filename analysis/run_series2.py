"""Series 2 runner (registration R5).

    python -m analysis.run_series2 --stage train [--workers 2]
    python -m analysis.run_series2 --stage test  [--workers 2]

The test stage refuses to run unless results/series2/train/manifest.json exists, was produced from the same
PRE_REGISTRATIONS.md (SHA-256) and is committed in git. Outputs: results/series2/<stage>/*.json.
The TRAIN stage evaluates every model on the data it was fitted on (report only, as in series 1); decisions are
taken on TEST only. BANANA-50 is run at the TEST stage only (R5.6).
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
import multiprocessing as mp
import platform
import sys
import time

import numpy as np
import scipy

from analysis import banana_multi as b50
from analysis import diplomatic as D
from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h8b_backoff_lm as h8b
from analysis import h12_affix_models as h12
from analysis import naibbe_l as nl
from analysis import s2_units as su
from analysis.controls import CONTROL_FILES, control_split, load_control, shuffle_within_lines, vms
from analysis.corpus import describe
from analysis.paths import RESULTS, ROOT, registration_intact, sha256, verify_hashes, write_json
from analysis.run_all import git, log
from analysis.stats import N_PERM_PRIMARY, N_PERM_SECONDARY, rng_for

PREREG = ROOT / "PRE_REGISTRATIONS.md"
OUT = RESULTS / "series2"
POOLED = ("LAT-DIPL", "ITA-DIPL", "IBR-DIPL", "FRA-DIPL", "DEU-DIPL", "ALL-DIPL", "MED-DIPL")
REF_ALL_POOLED = ("LAT-DIPL", "ITA-DIPL", "IBR-DIPL", "FRA-DIPL", "DEU-DIPL", "ALL-DIPL")


def ident(c: str) -> str:
    return c


def check_train_stage_done() -> dict:
    import json
    man_path = OUT / "train" / "manifest.json"
    if not man_path.exists():
        raise RuntimeError("results/series2/train/manifest.json missing: run --stage train and commit it first")
    man = json.loads(man_path.read_text(encoding="utf-8"))
    if not registration_intact(PREREG, man["prereg_sha256"]):
        raise RuntimeError("PRE_REGISTRATIONS.md changed after the series-2 train stage")
    if git("status", "--porcelain", "--", "results/series2/train"):
        raise RuntimeError("results/series2/train has uncommitted changes")
    if not git("log", "--format=%H", "--", "results/series2/train/manifest.json"):
        raise RuntimeError("series-2 TRAIN results are not committed")
    return man


# ------------------------------------------------------------------------------------------------------------
def _unit_job(spec: tuple) -> tuple[str, dict]:
    kind, name, stage = spec
    t0 = time.time()
    if kind == "vms":
        res = su.unit_analysis(vms("train"), vms(stage), "vms", ident)
    elif kind == "pooled":
        res = su.unit_analysis(D.corpus(name, "train"), D.corpus(name, stage), "pooled", D.grapheme_label)
    else:
        res = su.unit_analysis(D.ms_corpus(name, "train"), D.ms_corpus(name, stage), "ms", D.grapheme_label)
    res["runtime_s"] = round(time.time() - t0, 1)
    return name, res


def unit_specs(stage: str) -> list[tuple]:
    specs = [("vms", "VMS", stage)] + [("pooled", c, stage) for c in POOLED]
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    specs += [("ms", m, stage) for m in ms_all if D.eligible(m)]
    return specs


def run_h8b(stage: str) -> dict:
    tr, te = vms("train"), vms(stage)
    rng = rng_for(f"H8b-null|{stage}")
    res = {"VMS": h8b.run(tr, te, N_PERM_PRIMARY, "folio"),
           "NULL-SHUF": h8b.run(shuffle_within_lines(tr, rng, "VMS_TRAIN+SHUF"),
                                shuffle_within_lines(te, rng, "VMS+SHUF"), N_PERM_SECONDARY, "folio")}
    for code in CONTROL_FILES:
        full = load_control(code)
        res[code] = h8b.run(control_split(full, "train"), control_split(full, stage), N_PERM_SECONDARY, "para")
    res["LAT-DIPL"] = h8b.run(D.corpus("LAT-DIPL", "train"), D.corpus("LAT-DIPL", stage), N_PERM_SECONDARY, "page")
    return res


def run_naibbe_l(stage: str) -> dict:
    vtr = vms("train")
    rules = nl.fit_edge_rules(vtr)
    nai_r = load_control("NAI-R")
    nai_l = nl.build(nai_r, rules)
    tr, te = control_split(nai_l, "train"), control_split(nai_l, stage)
    out = {"rules_from_VMS_TRAIN": {k: {"n_edge": v["n_edge"], **v["summary"]} for k, v in rules.items()},
           "corpus": describe(nai_l)}
    out["H1"] = {hyp: h1.run_spec(te, hyp, N_PERM_PRIMARY, f"NAI-L-{stage}") for hyp in ("H1a", "H1b", "H1c")}
    out["H3"] = {w: h3.full_test(te, w) for w in ("first", "last")}
    out["H4"] = h4.run(te, N_PERM_PRIMARY, n_rep=1000, group_by="para")
    out["H12"] = {k: h12.run(tr, te, e) for e, k in (("F", "H12a"), ("L", "H12b"))}
    base_stats = nl.global_stats(nai_r)
    mod_stats = nl.global_stats(nai_l)
    out["global_stats"] = {"NAI-R": base_stats, "NAI-L": mod_stats,
                           "VMS (paragraph text, all folios)": nl.global_stats(vms("all"))}
    out["fit_preserved"] = nl.fit_preserved(base_stats, mod_stats)
    return out


def run_banana50(pool) -> dict:
    return {"VMS": b50.run(vms("train"), vms("test"), "vms", "folio", True, pool=pool),
            "LAT-DIPL": b50.run(D.corpus("LAT-DIPL", "train"), D.corpus("LAT-DIPL", "test"), "pooled", "page", False,
                                pool=pool)}


# ------------------------------------------------------------------------------------------------------------
def _positive(unit: dict, key: str, banana: dict | None) -> bool:
    v = unit["tests"][key]
    if "undefined" in v or not v["positive_wo_banana"]:
        return False
    if banana is None:
        return True
    b = banana.get(key)
    return bool(b and b["passes"])


def classify(vms_unit: dict, refs: list[tuple[str, dict, dict | None]]) -> dict:
    out = {}
    for key in su.TESTS:
        v = vms_unit["tests"][key]
        s_vms = su.strength(key, v)
        rows = []
        for name, u, ban in refs:
            uv = u["tests"].get(key, {"undefined": "missing"})
            if "undefined" in uv:
                continue
            rows.append({"unit": name, "point": su.strength(key, uv), "bound": su.strength_bound(key, uv),
                         "positive": _positive(u, key, ban)})
        if math.isnan(s_vms) or not rows:
            out[key] = {"class": "NIEROZSTRZYGNIĘTY", "reason": "undefined for VMS or no reference unit", "S_VMS": s_vms}
            continue
        stronger_pos = [r for r in rows if r["point"] >= s_vms and r["positive"]]
        exc = all(s_vms > r["bound"] for r in rows)
        cls = "NIEWYJĄTKOWY" if stronger_pos else "WYJĄTKOWY" if exc else "NIEROZSTRZYGNIĘTY"
        best = max(rows, key=lambda r: (r["point"] if not math.isnan(r["point"]) else -math.inf))
        out[key] = {"class": cls, "S_VMS": s_vms, "n_reference_units": len(rows),
                    "units_at_least_as_strong_and_positive": [r["unit"] for r in stronger_pos],
                    "units_with_bound_reaching_VMS": [r["unit"] for r in rows if not s_vms > r["bound"]],
                    "strongest_reference": best,
                    "reference_points_quantiles": [float(np.nanquantile([r["point"] for r in rows], q, method="nearest"))
                                                   for q in (0.0, 0.5, 1.0)]}
    n_exc = sum(1 for v in out.values() if v["class"] == "WYJĄTKOWY")
    n_not = sum(1 for v in out.values() if v["class"] == "NIEWYJĄTKOWY")
    verdict = ("wyjątkowe" if n_exc >= 5 and n_not == 0 else "niewyjątkowe" if n_not >= 5 else "mieszane")
    return {"per_test": out, "n_WYJĄTKOWY": n_exc, "n_NIEWYJĄTKOWY": n_not,
            "n_NIEROZSTRZYGNIĘTY": len(out) - n_exc - n_not, "verdict": verdict}


def decide(units: dict, h8r: dict, nlr: dict, ban: dict) -> dict:
    Dd: dict = {"per_corpus": {}}
    for name in ("VMS",) + POOLED:
        u = units[name]
        bn = ban.get(name)
        Dd["per_corpus"][name] = {k: {"positive": _positive(u, k, bn),
                                      "positive_without_banana50": u["tests"][k].get("positive_wo_banana", False),
                                      "banana50_passes": (bn[k]["passes"] if bn and k in bn else None)}
                                  for k in su.TESTS}
    lat_ms = [m for m in D.members("LAT-DIPL") if m in units]
    all_ms = [m for m in D.members("ALL-DIPL") if m in units]
    ref_lat = [(m, units[m], None) for m in lat_ms] + [("LAT-DIPL", units["LAT-DIPL"], ban.get("LAT-DIPL"))]
    ref_all = [(m, units[m], None) for m in all_ms] + [(c, units[c], ban.get(c)) for c in REF_ALL_POOLED]
    Dd["REF-LAT"] = classify(units["VMS"], _p2_filter(ref_lat))
    Dd["REF-ALL"] = classify(units["VMS"], _p2_filter(ref_all))
    Dd["REF-LAT"]["units"] = [r[0] for r in ref_lat]
    Dd["REF-ALL"]["units"] = [r[0] for r in ref_all]
    # H8b
    v = h8r["VMS"]
    gmax = max(h8r[c]["G"] for c in ("LAT-P", "NAI-P", "NAI-R"))
    bpass = ban["VMS"]["H8b"]["passes"]
    Dd["H8b"] = {"G": v["G"], "G_ci": v["G_ci"], "p": v["p"], "max_control_G": gmax,
                 "NULL-SHUF_p": h8r["NULL-SHUF"]["p"], "banana50_passes": bpass,
                 "positive": bool(v["G"] >= 0.05 and v["G_ci"][0] > 0 and v["p"] < 0.01 and v["G"] >= 2 * gmax
                                  and h8r["NULL-SHUF"]["p"] > 0.05 and bpass)}
    # Naibbe-L
    r = nlr
    rep = {"H1b": r["H1"]["H1b"]["E"] >= 3 and r["H1"]["H1b"]["p"] < 0.01,
           "H1c": r["H1"]["H1c"]["E"] >= 3 and r["H1"]["H1c"]["p"] < 0.01,
           "H4": (r["H4"]["R"] < 0.5 and r["H4"]["R_ci"][1] < 0.8 and r["H4"]["p"] < 0.01
                  and r["H4"]["mi_within"] >= 0.05),
           "H12a": r["H12"]["H12a"]["dLL"] > 0 and r["H12"]["H12a"]["dLL_ci"][0] > 0 and r["H12"]["H12a"]["p"] < 0.01,
           "H12b": r["H12"]["H12b"]["dLL"] > 0 and r["H12"]["H12b"]["dLL_ci"][0] > 0 and r["H12"]["H12b"]["p"] < 0.01}
    Dd["Naibbe-L"] = {"reproduces": {k: bool(x) for k, x in rep.items()},
                      "fit_preserved": r["fit_preserved"]["all_ok"]}
    # H1a post hoc (R5.6)
    Dd["H1a_post_hoc"] = {"banana50": ban["VMS"]["H1a"], "note": "rule adopted after seeing E1 of series 1 - post hoc"}
    return Dd


def _p2_filter(refs: list[tuple[str, dict, dict | None]]) -> list[tuple[str, dict, dict | None]]:
    """P2 is compared only with units that met the paragraph threshold (the unit analysis marks the others
    'undefined', so they drop out automatically); nothing else to filter."""
    return refs


# ------------------------------------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["train", "test"], required=True)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    stage = args.stage
    verify_hashes()
    man_train = check_train_stage_done() if stage == "test" else None
    out_dir = OUT / stage
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    D.registry()                      # load and cache before forking
    specs = unit_specs(stage)
    write_json({"units": [s[1] for s in specs],
                "corpora": {c: describe(D.corpus(c, stage)) for c in POOLED},
                "manuscripts": {m: {"lang": D.registry()[m].lang, "shelfmark": D.registry()[m].shelfmark,
                                    "century": D.registry()[m].century,
                                    "eligible": D.eligible(m), "eligible_P2": D.eligible(m, True)}
                                for m in sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))}},
               out_dir / "units_manifest.json")
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        units = {}
        # longest jobs first
        order = sorted(specs, key=lambda s: {"pooled": 0, "vms": 1, "ms": 2}[s[0]])
        for name, res in pool.imap_unordered(_unit_job, order):
            units[name] = res
            log(f"{stage} unit {name} done in {res['runtime_s']}s ({len(units)}/{len(specs)})")
        write_json(units, out_dir / "units.json")
        h8r = run_h8b(stage)
        write_json(h8r, out_dir / "H8b.json")
        log(f"{stage} H8b done")
        nlr = run_naibbe_l(stage)
        write_json(nlr, out_dir / "NaibbeL.json")
        log(f"{stage} Naibbe-L done")
        ban = {}
        if stage == "test":
            ban = run_banana50(pool)
            write_json(ban, out_dir / "BANANA50.json")
            log("test BANANA-50 done")
    manifest = {"stage": stage, "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prereg_sha256": sha256(PREREG), "git_head_at_run": git("rev-parse", "HEAD"),
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "runtime_s": round(time.time() - t0, 1), "n_units": len(specs)}
    if stage == "test":
        manifest["train_manifest"] = man_train
        write_json(decide(units, h8r, nlr, ban), out_dir / "decisions.json")
    write_json(manifest, out_dir / "manifest.json")
    log(f"{stage} series 2 finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
