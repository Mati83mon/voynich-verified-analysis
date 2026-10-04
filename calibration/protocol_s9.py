"""Series 9, phase 0.5 (R13 §A.2 m4–m5, §A.3): full R12 calibration and VMS stage for the new Latin models.

Ciphers, null inputs and criteria are those of R12 (`calibration.protocol_s8`); only the language model changes.
Job = (kind, what, lang, seed, model); decoder seeds derive from the R13 label.
"""
from __future__ import annotations

from statistics import median

import numpy as np

from analysis.stats import rng_for
from calibration import protocol_s8 as P8
from calibration import verbose_ciphers as VC
from methods import lm_audit as A
from methods import verbose_decoder as VD

LANG = "LAT"


def job_label(job: tuple) -> str:
    kind, what, lang, s, model = job
    return f"R13|A|{model}|{kind}-{what}|{lang}|{s}"


def calibration_jobs(model: str) -> list[tuple]:
    jobs = [("cal", fam, LANG, s, model) for fam in P8.families(LANG) for s in range(1, P8.N_SEEDS + 1)]
    jobs += [("null", what, LANG, s, model) for what, s in P8.null_specs(LANG)]
    jobs += [("pos", what, LANG, s, model) for what, s in P8.positive_extra_specs(LANG)]
    return jobs


def vms_jobs(model: str) -> list[tuple]:
    return [("vms", tr, LANG, s, model) for tr in P8.TRANSLITS for s in range(1, P8.N_SEEDS + 1)]


def v5_jobs(model: str) -> list[tuple]:
    return [("vms_scr", "ZL3b", LANG, 1, model)] + [("scrnull", w, LANG, 1, model) for w in ("BANANA-V", "NAI-R", "NAI-L")]


def run_job(job: tuple) -> dict:
    kind, what, lang, s, model = job
    label = job_label(job)
    scrambled = False
    if kind == "cal":
        inp = VC.calibration_input(what, lang, s)
    elif kind in ("null", "pos"):
        inp, scrambled = P8._null_input(what, lang, s)
    elif kind == "vms":
        inp = P8.vms_input(what)
    elif kind == "vms_scr":
        inp, scrambled = P8.vms_input(what), True
    elif kind == "scrnull":
        inp, _ = P8._null_input(what, lang, s)
        scrambled = True
    else:
        raise ValueError(kind)
    lm = A.lm_by_name(model, scrambled)
    res = VD.run_vd(inp.train, inp.test, lm, label)
    out = {"job": list(job), "label": label, "kind": kind, "what": what, "lang": lang, "seed": s, "model": model,
           "scrambled_lm": scrambled, "G_test": res.G_test, "G_train": res.G_train, "n_train": len(inp.train),
           "n_test": len(inp.test), "n_units": len(res.key), "log": res.log}
    if inp.truth_test is not None and not scrambled:
        out["CER_test"] = VD.cer(res.dec_test, inp.truth_test)
        out["CER_train"] = VD.cer(res.dec_train, inp.truth_train)
    if kind == "vms" or (kind == "cal" and s == 1):
        out["key"] = res.key
        out["seg"] = dict(res.seg)
    if kind == "vms":
        out["dec_test"] = ["".join(chr(0x40 + x) for x in d) for d in res.dec_test]
        units = VD.units_of(inp.test, res.segf)
        rng = rng_for(f"{label}|perm")
        out["G_perm"] = [VD.g_tokens(lm, VD.decode(units, VD.permuted_key(res.key, rng), res.log["fallback_letter"]))
                         for _ in range(P8.N_KEY_PERM)]
    return out


def evaluate_model(rows: list[dict]) -> dict:
    """R12 §3.5 (a), (b), tau for LAT with one model (rows of that model only)."""
    by = {}
    for r in rows:
        by.setdefault((r["kind"], r["what"]), []).append(r)
    fam_res, ok_runs = {}, []
    for fam in P8.families(LANG):
        rr = sorted(by.get(("cal", fam), []), key=lambda r: r["seed"])
        if len(rr) != P8.N_SEEDS:
            raise RuntimeError(f"missing calibration runs for {fam}")
        good = [r for r in rr if r["CER_test"] <= P8.CER_MAX]
        ok_runs += good
        fam_res[fam] = {"CER_test": [r["CER_test"] for r in rr], "G_test": [r["G_test"] for r in rr],
                        "n_success": len(good), "a_ok": len(good) >= P8.MIN_SEEDS_OK}
    nulls = [r for (k, _), rr in by.items() if k == "null" for r in rr]
    if len(nulls) != len(P8.null_specs(LANG)):
        raise RuntimeError(f"missing null runs: {len(nulls)}")
    max_null = max(r["G_test"] for r in nulls)
    min_true = min(r["G_test"] for r in ok_runs) if ok_runs else None
    a_ok = all(v["a_ok"] for v in fam_res.values())
    b_ok = bool(min_true is not None and min_true > max_null)
    pos = {r["what"]: r["G_test"] for (k, _), rr in by.items() if k == "pos" for r in rr}
    return {"families": fam_res, "a_recovery": a_ok, "min_G_true_success": min_true, "max_G_null": max_null,
            "null_G": {f"{r['what']}|{r['seed']}": r["G_test"] for r in nulls}, "positive_descriptive_G": pos,
            "b_separation": b_ok, "tau": (min_true + max_null) / 2 if b_ok else None, "passes": bool(a_ok and b_ok),
            "applied_to_vms": bool(a_ok and b_ok)}


def evaluate_vms_model(cal_model: dict, rows: list[dict]) -> dict:
    """V1–V5 of R12 §3.6 for one model (the evaluator of series 8 with this model's rows and threshold)."""
    return P8.evaluate_vms({LANG: cal_model}, rows).get(LANG, {})


def guard(vms_eval: dict, all_null_max: float) -> dict:
    """R13 §A.3 rule 2: median G_TEST VMS (ZL3b) above the null maximum of all Latin models."""
    if not vms_eval:
        return {"applies": False}
    med = float(median(vms_eval["G_test_ZL3b"]))
    return {"applies": True, "median_G_vms_ZL3b": med, "all_lat_null_max": all_null_max, "ok": med > all_null_max}
