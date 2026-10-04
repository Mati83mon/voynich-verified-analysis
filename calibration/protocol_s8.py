"""Series 8, method A protocol (R12 §3.5–3.6): calibration runs, null runs, thresholds, VMS application, V1–V5.

Every run is a pure function of its job tuple (inputs and seeds derive from the label); the runner caches results.
"""
from __future__ import annotations

from statistics import median

import numpy as np

from analysis.stats import rng_for
from calibration import verbose_ciphers as VC
from controls import corpora_s7 as CS
from controls import languages as L
from methods import verbose_decoder as VD

LANGS = L.LANGS
N_SEEDS = 5
CER_MAX = 0.20
MIN_SEEDS_OK = 4
BANANA_SEEDS = (1, 2, 3)
N_KEY_PERM = 100
AGREE_MIN = 0.8
TRANSLITS = ("ZL3b", "IT2a")


def families(lang: str) -> tuple[str, ...]:
    return ("K4", "K5") if lang in VC.K4_LANGS else ("K5",)


# ------------------------------------------------------------------------------------------------------------------
def null_specs(lang: str) -> list[tuple[str, int]]:
    """(what, seed) of the null runs of LM_lang (R12 §3.5)."""
    out = [("BANANA-V", s) for s in BANANA_SEEDS] + [("NAT", 1)]
    if lang != "LAT":
        out += [("NAI-R", 1), ("NAI-L", 1)]
    out += [(f"WL-K5-{o}", 1) for o in LANGS if o != lang]
    out += [(f"WL-K4-{o}", 1) for o in VC.K4_LANGS if o != lang]
    out += [("SCR-K5", 1)] + ([("SCR-K4", 1)] if lang in VC.K4_LANGS else [])
    return out


def positive_extra_specs(lang: str) -> list[tuple[str, int]]:
    """Descriptive positives: Naibbe of Latin (NAI-R, NAI-L) decoded with LM_LAT."""
    return [("NAI-R", 1), ("NAI-L", 1)] if lang == "LAT" else []


def calibration_jobs() -> list[tuple]:
    return [("cal", fam, lang, s) for lang in LANGS for fam in families(lang) for s in range(1, N_SEEDS + 1)]


def null_jobs() -> list[tuple]:
    jobs = [("null", what, lang, s) for lang in LANGS for what, s in null_specs(lang)]
    jobs += [("pos", what, lang, s) for lang in LANGS for what, s in positive_extra_specs(lang)]
    return jobs


def vms_jobs(langs: list[str]) -> list[tuple]:
    return [("vms", tr, lang, s) for lang in langs for tr in TRANSLITS for s in range(1, N_SEEDS + 1)]


def v5_jobs(langs: list[str]) -> list[tuple]:
    jobs = []
    for lang in langs:
        jobs.append(("vms_scr", "ZL3b", lang, 1))
        for what in ("BANANA-V", "NAI-R", "NAI-L"):
            jobs.append(("scrnull", what, lang, 1))
    return jobs


def job_label(job: tuple) -> str:
    kind, what, lang, s = job
    return f"R12|A|{kind}-{what}|{lang}|{s}"


# ------------------------------------------------------------------------------------------------------------------
def _null_input(what: str, lang: str, s: int) -> tuple[VC.VerboseInput, bool]:
    """Returns (input, scrambled_lm)."""
    if what == "BANANA-V":
        return VC.VerboseInput(CS.banana_v("train", s).tokens(), CS.banana_v("test", s).tokens(), None), False
    if what == "NAT":
        pt = L.calibration_plaintext(lang)
        tr = VC.word_tokens(lang, pt.train)[:VC.N_TRAIN]
        te = VC.word_tokens(lang, pt.test)[:VC.N_TEST]
        return VC.VerboseInput(tr, te, None), False
    if what in ("NAI-R", "NAI-L"):
        return VC.VerboseInput(CS.control_part(what, "train").tokens(), CS.control_part(what, "test").tokens(),
                               None), False
    if what.startswith("WL-"):
        _, fam, other = what.split("-")
        inp = VC.calibration_input(fam, other, s)
        return VC.VerboseInput(inp.train, inp.test, None), False
    if what.startswith("SCR-"):
        fam = what.split("-")[1]
        return VC.calibration_input(fam, lang, s), True
    raise ValueError(what)


def vms_input(translit: str) -> VC.VerboseInput:
    return VC.VerboseInput(CS.vms_part("train", translit).tokens(), CS.vms_part("test", translit).tokens(), None)


def run_job(job: tuple) -> dict:
    kind, what, lang, s = job
    label = job_label(job)
    scrambled = False
    if kind == "cal":
        inp = VC.calibration_input(what, lang, s)
    elif kind in ("null", "pos"):
        inp, scrambled = _null_input(what, lang, s)
    elif kind == "vms":
        inp = vms_input(what)
    elif kind == "vms_scr":
        inp, scrambled = vms_input(what), True
    elif kind == "scrnull":
        inp, _ = _null_input(what, lang, s)
        scrambled = True
    else:
        raise ValueError(kind)
    lm = VD.lm_s8(lang, scrambled)
    res = VD.run_vd(inp.train, inp.test, lm, label)
    out = {"job": list(job), "label": label, "kind": kind, "what": what, "lang": lang, "seed": s,
           "scrambled_lm": scrambled, "G_test": res.G_test, "G_train": res.G_train,
           "n_train": len(inp.train), "n_test": len(inp.test), "n_units": len(res.key), "log": res.log}
    if inp.truth_test is not None and not scrambled:
        out["CER_test"] = VD.cer(res.dec_test, inp.truth_test)
        out["CER_train"] = VD.cer(res.dec_train, inp.truth_train)
    if kind in ("vms",) or (kind == "cal" and s == 1):
        out["key"] = res.key
        out["seg"] = {t: v for t, v in res.seg.items()}
    if kind == "vms":
        out["dec_test"] = ["".join(chr(0x40 + x) for x in d) for d in res.dec_test]
        out["G_perm"] = _perm_g(inp, res, lm, label)
    return out


def _perm_g(inp: VC.VerboseInput, res: VD.VDResult, lm, label: str) -> list[float]:
    """V5(ii): G_TEST of TEST decoded with role-wise permutations of the found key (segmentation unchanged)."""
    units = VD.units_of(inp.test, res.segf)
    fb = res.log["fallback_letter"]
    rng = rng_for(f"{label}|perm")
    out = []
    for _ in range(N_KEY_PERM):
        out.append(VD.g_tokens(lm, VD.decode(units, VD.permuted_key(res.key, rng), fb)))
    return out


def decoded_from_json(strings: list[str]) -> list[list[int]]:
    return [[ord(c) - 0x40 for c in s] for s in strings]


# ------------------------------------------------------------------------------------------------------------------
def evaluate_calibration(rows: list[dict]) -> dict:
    by = {}
    for r in rows:
        by.setdefault((r["kind"], r["what"], r["lang"]), []).append(r)
    out = {}
    for lang in LANGS:
        fam_res = {}
        ok_runs = []
        for fam in families(lang):
            rr = by.get(("cal", fam, lang), [])
            if len(rr) != N_SEEDS:
                raise RuntimeError(f"missing calibration runs {fam} {lang}: {len(rr)}")
            good = [r for r in rr if r["CER_test"] <= CER_MAX]
            ok_runs += good
            fam_res[fam] = {"CER_test": [r["CER_test"] for r in sorted(rr, key=lambda r: r["seed"])],
                            "G_test": [r["G_test"] for r in sorted(rr, key=lambda r: r["seed"])],
                            "n_success": len(good), "a_ok": len(good) >= MIN_SEEDS_OK}
        nulls = [r for (k, w, l), rr in by.items() if k == "null" and l == lang for r in rr]
        if len(nulls) != len(null_specs(lang)):
            raise RuntimeError(f"missing null runs for {lang}: {len(nulls)} of {len(null_specs(lang))}")
        max_null = max(r["G_test"] for r in nulls)
        min_true = min(r["G_test"] for r in ok_runs) if ok_runs else None
        a_ok = all(v["a_ok"] for v in fam_res.values())
        b_ok = bool(min_true is not None and min_true > max_null)
        out[lang] = {"families": fam_res, "a_recovery": a_ok, "min_G_true_success": min_true, "max_G_null": max_null,
                     "null_G": {f"{r['what']}|{r['seed']}": r["G_test"] for r in nulls},
                     "b_separation": b_ok, "tau": (min_true + max_null) / 2 if b_ok else None,
                     "passes": bool(a_ok and b_ok)}
    native = any(out[l]["passes"] for l in ("LAT", "ITA"))
    for lang in LANGS:
        out[lang]["applied_to_vms"] = bool(out[lang]["passes"] and native)
    return out


def evaluate_vms(cal: dict, rows: list[dict]) -> dict:
    by = {}
    for r in rows:
        by.setdefault((r["kind"], r["what"], r["lang"]), []).append(r)
    out = {}
    for lang, c in cal.items():
        if not c["applied_to_vms"]:
            continue
        tau = c["tau"]
        res = {}
        zl = sorted(by.get(("vms", "ZL3b", lang), []), key=lambda r: r["seed"])
        it = sorted(by.get(("vms", "IT2a", lang), []), key=lambda r: r["seed"])
        if len(zl) != N_SEEDS or len(it) != N_SEEDS:
            raise RuntimeError(f"missing VMS runs for {lang}")
        gz = [r["G_test"] for r in zl]
        gi = [r["G_test"] for r in it]
        res["G_test_ZL3b"] = gz
        res["G_test_IT2a"] = gi
        res["V1"] = sum(g >= tau for g in gz) >= MIN_SEEDS_OK
        decs = [decoded_from_json(r["dec_test"]) for r in zl]
        agr = [VD.agreement(decs[i], decs[j]) for i in range(len(decs)) for j in range(i + 1, len(decs))]
        res["agreement_pairs"] = agr
        res["V2"] = float(np.mean(agr)) >= AGREE_MIN
        res["V3"] = sum(g >= tau for g in gi) >= MIN_SEEDS_OK
        res["V4"] = median(gz) > c["max_G_null"]
        if res["V1"]:
            scr = by.get(("vms_scr", "ZL3b", lang), [])
            nul_scr = {r["what"]: r for r in by.get(("scrnull", "BANANA-V", lang), []) +
                       by.get(("scrnull", "NAI-R", lang), []) + by.get(("scrnull", "NAI-L", lang), [])}
            if not scr or len(nul_scr) != 3:
                raise RuntimeError(f"missing V5 runs for {lang}")
            null_g = {}
            for what in ("BANANA-V", "NAI-R", "NAI-L"):
                kind = "pos" if (lang == "LAT" and what != "BANANA-V") else "null"
                rr = [r for r in by.get((kind, what, lang), []) if r["seed"] == 1]
                null_g[what] = rr[0]["G_test"] - nul_scr[what]["G_test"]
            best = max(zl, key=lambda r: r["G_test"])
            diff_vms = best["G_test"] - scr[0]["G_test"]
            res["V5_i"] = {"vms_diff": diff_vms, "null_diffs": null_g, "ok": diff_vms > max(null_g.values())}
            res["V5_ii"] = {"G_perm_max": max(best["G_perm"]), "ok": all(g < tau for g in best["G_perm"])}
            res["V5"] = res["V5_i"]["ok"] and res["V5_ii"]["ok"]
        else:
            res["V5"] = None
        out[lang] = res
    return out
