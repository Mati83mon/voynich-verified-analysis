"""Series 9, plan 1 (R13 §B): calibration texts, fixed null texts, VMS texts and the decision rules of the column-IC
periodicity test (`methods.periodicity`).

Jobs:
  ("cipher", <cipher>, <lang>)  20 replicates of one calibration cipher on the relined R12 TEST plaintext of <lang>
  ("fixed", <text>)            one fixed null text (U1 and U2, variants C and W)
  ("vms", <translit>, <units>, <variant>)
"""
from __future__ import annotations

from functools import lru_cache

from analysis.controls import reline, vms_length_distributions
from analysis.stats import holm, rng_for
from calibration import verbose_ciphers as VC
from controls import corpora_s7 as CS
from controls import languages as L
from methods import periodicity as PD

LANGS = ("LAT", "ITA", "DEU", "HEB", "ARA")
N_REP = 20
POWER_MIN = 18
FP_MAX = 1
FIXED = ("BANANA-V-1", "BANANA-V-2", "BANANA-V-3", "NAI-R", "NAI-L", "K4-LAT", "K4-ITA")
REQUIRED = {"C": ("C-VIG-3", "C-VIG-7", "C-VIG-13", "C-VIG-26"), "W": ("C-ALB-W",)}
TRANSLITS = ("ZL3b", "IT2a")
P_HOLM_ZL = 0.01
P_IT = 0.05


@lru_cache(maxsize=None)
def _vms_test_dists() -> tuple[list[int], list[int]]:
    return vms_length_distributions(CS.vms_part("test"))


def _relined(tokens: list[str], label: str) -> list[list[list[str]]]:
    ll, ps = _vms_test_dists()
    return PD.corpus_paragraphs(reline(list(tokens), ll, ps, rng_for(label), name=label, doc_prefix="p1"))


@lru_cache(maxsize=None)
def plaintext_paragraphs(lang: str) -> tuple:
    """R12 TEST plaintext of `lang` in the R12 alphabet, cut into VMS-TEST-sized lines and paragraphs."""
    toks = VC.word_tokens(lang, L.calibration_plaintext(lang).test)
    alpha = set(VC.alphabet(lang))
    bad = {c for t in toks for c in t if c not in alpha}
    if bad:
        raise ValueError(f"{lang}: letters outside the alphabet {sorted(bad)[:10]}")
    paras = _relined(toks, f"R13|P1|reline|{lang}")
    return tuple(tuple(tuple(line) for line in p) for p in paras)


def _as_lists(paras) -> list[list[list[str]]]:
    return [[list(line) for line in p] for p in paras]


def fixed_paragraphs(text: str) -> list[list[list[str]]]:
    if text.startswith("BANANA-V-"):
        return PD.corpus_paragraphs(CS.banana_v("test", int(text.rsplit("-", 1)[1])))
    if text in ("NAI-R", "NAI-L"):
        return PD.corpus_paragraphs(CS.control_part(text, "test"))
    if text.startswith("K4-"):
        lang = text.split("-")[1]
        return _relined(VC.calibration_input("K4", lang, 1).test, f"R13|P1|reline|{text}")
    raise ValueError(text)


def vms_paragraphs(translit: str) -> list[list[list[str]]]:
    return PD.corpus_paragraphs(CS.vms_part("test", translit))


def null_label(text: str, units: str, variant: str) -> str:
    return f"R13|P1|null|{text}|{units}|{variant}"


def cipher_jobs() -> list[tuple]:
    jobs = [("cipher", c, lang) for c in PD.CIPHERS for lang in LANGS]
    jobs += [("cipher", c, lang) for c in PD.CIPHERS_X for lang in LANGS]
    jobs += [("fixed", t) for t in FIXED]
    return jobs


def vms_jobs(passing: list[tuple[str, str]]) -> list[tuple]:
    return [("vms", tr, u, v) for tr in TRANSLITS for v, u in passing]


def job_label(job: tuple) -> str:
    return "R13|P1|" + "|".join(str(x) for x in job)


def run_job(job: tuple) -> dict:
    kind = job[0]
    if kind == "cipher":
        _, cipher, lang = job
        variants = ("C",) if cipher.endswith("-X") else PD.VARIANTS
        alpha = VC.alphabet(lang)
        reps = []
        for r in range(1, N_REP + 1):
            paras = PD.encipher(_as_lists(plaintext_paragraphs(lang)), alpha, cipher,
                                rng_for(f"R13|P1|{cipher}|{lang}|{r}"))
            ps = PD.build_stream(paras, "U1")
            text = f"{cipher}-{lang}-{r}"
            reps.append({"r": r, **{v: PD.test_stream(ps, v, null_label(text, "U1", v), keep_profile=(r == 1))
                                    for v in variants}})
        return {"job": list(job), "label": job_label(job), "kind": kind, "cipher": cipher, "lang": lang,
                "variants": list(variants), "reps": reps}
    if kind == "fixed":
        _, text = job
        paras = fixed_paragraphs(text)
        out = {"job": list(job), "label": job_label(job), "kind": kind, "text": text}
        for u in PD.UNITS:
            ps = PD.build_stream(paras, u)
            out[u] = {v: PD.test_stream(ps, v, null_label(text, u, v)) for v in PD.VARIANTS}
            out[u]["describe"] = PD.describe(ps)
        return out
    if kind == "vms":
        _, tr, u, v = job
        ps = PD.build_stream(vms_paragraphs(tr), u)
        return {"job": list(job), "label": job_label(job), "kind": kind, "translit": tr, "units": u, "variant": v,
                **PD.test_stream(ps, v, null_label(f"VMS-{tr}", u, v)), "describe": PD.describe(ps)}
    raise ValueError(kind)


def evaluate_calibration(rows: list[dict]) -> dict:
    """R13 §B.2: (variant, units) passes when the registered power, false-positive and fixed-null rules hold."""
    det: dict = {}
    for r in rows:
        if r["kind"] != "cipher":
            continue
        for v in r["variants"]:
            det.setdefault(v, {}).setdefault(r["cipher"], {})[r["lang"]] = sum(x[v]["detected"] for x in r["reps"])
    fixed = {r["text"]: r for r in rows if r["kind"] == "fixed"}
    if set(fixed) != set(FIXED):
        raise RuntimeError(f"missing fixed null texts: {sorted(set(FIXED) - set(fixed))}")
    out = {"detections": det, "n_rep": N_REP, "per_pair": {}}
    for v in PD.VARIANTS:
        if any(len(det[v].get(c, {})) != len(LANGS) for c in REQUIRED[v] + ("C-MONO",)):
            raise RuntimeError(f"missing cipher runs for variant {v}")
        power_ok = all(det[v][c][lang] >= POWER_MIN for c in REQUIRED[v] for lang in LANGS)
        fp_ok = all(det[v]["C-MONO"][lang] <= FP_MAX for lang in LANGS)
        for u in PD.UNITS:
            nulls = {t: fixed[t][u][v]["detected"] for t in FIXED}
            n_null = sum(nulls.values())
            out["per_pair"][f"{v}|{u}"] = {
                "variant": v, "units": u, "power_ok": power_ok, "fp_ok": fp_ok,
                "fixed_null_detections": n_null, "fixed_null_detected": nulls,
                "fixed_null_p": {t: fixed[t][u][v]["p_value"] for t in FIXED},
                "passes": bool(power_ok and fp_ok and n_null == 0)}
    out["passing_pairs"] = [(p["variant"], p["units"]) for p in out["per_pair"].values() if p["passes"]]
    return out


def evaluate_vms(cal: dict, rows: list[dict]) -> dict:
    """R13 §B.3: Holm over the passing pairs on ZL3b; H-P positive when p_Holm < 0.01 (ZL3b) and p < 0.05 (IT2a)."""
    passing = [tuple(x) for x in cal["passing_pairs"]]
    if not passing:
        return {"applied": False, "H-P_positive": False}
    by = {(r["translit"], r["variant"], r["units"]): r for r in rows if r["kind"] == "vms"}
    pz = {f"{v}|{u}": by[("ZL3b", v, u)]["p_value"] for v, u in passing}
    ph = holm(pz)
    pairs = {}
    for v, u in passing:
        k = f"{v}|{u}"
        pi = by[("IT2a", v, u)]["p_value"]
        pairs[k] = {"p_ZL3b": pz[k], "p_Holm_ZL3b": ph[k], "p_IT2a": pi,
                    "positive": bool(ph[k] < P_HOLM_ZL and pi < P_IT)}
    return {"applied": True, "pairs": pairs, "H-P_positive": any(p["positive"] for p in pairs.values())}
