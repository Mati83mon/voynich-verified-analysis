"""Part C protocol (R11 §C.4–C.6): calibration runs, null runs, thresholds, VMS application and criteria C1–C6.

Every solver run is a pure function of its label; results are cached as JSON by the runner so an interrupted run resumes.
VMS UNK tokens (unreadable) are removed from the solver's word stream (deviation D3).
"""
from __future__ import annotations

import itertools
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from analysis.controls import control_split
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for
from calibration import ciphers as K
from controls import corpora_s7 as CS
from controls import languages as L
from methods import substitution_solver as S
from methods.charlm import CharLM, g_score, stream_from_words, train_kn
from methods.generators import eva_units

FAMILIES = ("K1", "K2", "K3")
MATCH = {"V1": "K1", "V2": "K2", "V3": "K3"}
ACC_MIN = {"V1": 0.90, "V2": 0.80, "V3": 0.80}
N_SEEDS = 5
MIN_SEEDS_OK = 4
NULLS = ("BANANA-V", "NAI-R", "NAI-L")
NAIBBE_LANGS = ("LAT", "ITA")
KEY_AGREE_MIN = 0.8
N_KEY_PERM = 100
N_C6_REPS = 40


def int_seed(label: str) -> int:
    return int(rng_for(label).integers(0, 2 ** 31 - 1))


def restart_seeds(label: str) -> list[int]:
    return [int_seed(f"{label}|{r}") for r in range(1, S.N_RESTARTS + 1)]


@lru_cache(maxsize=None)
def lm(lang: str, scrambled: bool = False) -> CharLM:
    words = list(L.lm_corpus(lang))
    if scrambled:
        rng = rng_for(f"R11|C|SCR|{lang}")
        out = []
        for w in words:
            ch = list(w)
            rng.shuffle(ch)
            out.append("".join(ch))
        words = out
    return train_kn(stream_from_words(L.encode(words, lang)), L.vocab_size(lang))


# ------------------------------------------------------------------------------------------------------------------
@dataclass
class CipherInput:
    train: list[list[str]]
    test: list[list[str]]
    truth_test: list[list[int]] | None      # plaintext symbol ids (calibration only)


@lru_cache(maxsize=None)
def naibbe_module():
    from tools.build_controls import load_naibbe_module
    return load_naibbe_module()


def calibration_input(lang: str, family: str, s: int) -> CipherInput:
    pt = L.calibration_plaintext(lang)
    alpha = L.alphabet(lang)
    rng = rng_for(f"R11|C|key|{lang}|{family}|{s}")
    if family == "K1":
        key = K.k1_key(alpha, rng)
        tr, te = K.encipher_k1(pt.train, key), K.encipher_k1(pt.test, key)
    elif family == "K2":
        key = K.k2_key(alpha, K.letter_freq(pt.train), rng)
        tr = K.encipher_k2(pt.train, key, rng_for(f"R11|C|homo|{lang}|{s}|train"))
        te = K.encipher_k2(pt.test, key, rng_for(f"R11|C|homo|{lang}|{s}|test"))
    elif family == "K3":
        key = K.k3_key(alpha, rng)
        tr, te = K.encipher_k3(pt.train, key), K.encipher_k3(pt.test, key)
    elif family == "K4":
        if lang not in NAIBBE_LANGS:
            raise ValueError("Naibbe is defined for Latin and Italian only")
        mod = naibbe_module()
        tr = K.encipher_k4(pt.train, mod, int_seed(f"R11|C|K4|{lang}|{s}|train"))
        te = K.encipher_k4(pt.test, mod, int_seed(f"R11|C|K4|{lang}|{s}|test"))
        return CipherInput(K.as_units(tr), K.as_units(te), None)
    else:
        raise ValueError(family)
    return CipherInput(K.as_units(tr), K.as_units(te), L.encode(pt.test, lang))


def corpus_words(c: Corpus, units: str = "U1") -> list[list[str]]:
    out = []
    for t in c.tokens():
        out.append(list(t) if units == "U1" else eva_units(t))
    return out


def null_input(name: str, s: int) -> CipherInput:
    if name == "BANANA-V":
        tr, te = CS.banana_v("train", s), CS.banana_v("test", s)
    elif name in ("NAI-R", "NAI-L"):
        tr, te = CS.control_part(name, "train"), CS.control_part(name, "test")
    else:
        raise ValueError(name)
    return CipherInput(corpus_words(tr), corpus_words(te), None)


def vms_input(translit: str, units: str) -> CipherInput:
    tr, te = CS.vms_part("train", translit), CS.vms_part("test", translit)
    return CipherInput(corpus_words(tr, units), corpus_words(te, units), None)


# ------------------------------------------------------------------------------------------------------------------
def run_solver(inp: CipherInput, lang: str, variant: str, label: str, scrambled: bool = False) -> dict:
    model = lm(lang, scrambled)
    res = S.solve(inp.train, model, variant, restart_seeds(label))
    fb = S.most_frequent_letter(model)
    dec_te = S.decrypt(inp.test, res.key, variant, fb)
    dec_tr = S.decrypt(inp.train, res.key, variant, fb)
    out = {"label": label, "lang": lang, "variant": variant, "scrambled_lm": scrambled,
           "G_test": g_score(model, S.to_stream(dec_te)), "G_train": g_score(model, S.to_stream(dec_tr)),
           "train_score": res.train_score, "restarts": res.restarts, "key": res.key,
           "n_units": len(res.key), "n_train_words": len(inp.train), "n_test_words": len(inp.test)}
    if inp.truth_test is not None:
        out["acc_test"] = S.accuracy(dec_te, inp.truth_test)
    return out


def calibration_jobs() -> list[tuple]:
    jobs = []
    for lang in L.LANGS:
        for fam in FAMILIES:
            for s in range(1, N_SEEDS + 1):
                for v in S.VARIANTS:
                    jobs.append(("cal", lang, fam, s, v))
        if lang in NAIBBE_LANGS:
            for s in range(1, N_SEEDS + 1):
                for v in S.VARIANTS:
                    jobs.append(("cal", lang, "K4", s, v))
        for nul in NULLS:
            for s in range(1, N_SEEDS + 1):
                for v in S.VARIANTS:
                    jobs.append(("null", lang, nul, s, v))
    return jobs


def job_label(job: tuple) -> str:
    kind, lang, what, s, v = job[:5]
    extra = "|SCR" if len(job) > 5 and job[5] else ""
    return f"R11|C|SA|{kind}-{what}|{v}|{lang}|-|{s}{extra}"


def run_job(job: tuple) -> dict:
    kind, lang, what, s, v = job[:5]
    scrambled = bool(job[5]) if len(job) > 5 else False
    if kind == "cal":
        inp = calibration_input(lang, what, s)
    elif kind == "null":
        inp = null_input(what, s)
    elif kind == "vms":
        translit, units = what.split("/")
        inp = vms_input(translit, units)
    else:
        raise ValueError(kind)
    r = run_solver(inp, lang, v, job_label(job), scrambled)
    r.update({"kind": kind, "what": what, "seed": s})
    return r


# ------------------------------------------------------------------------------------------------------------------
def evaluate_calibration(results: list[dict]) -> dict:
    """Criteria (a)-(c) per (variant, language); thresholds tau."""
    by = {}
    for r in results:
        by.setdefault((r["kind"], r["what"], r["lang"], r["variant"]), []).append(r)
    out = {}
    for v in S.VARIANTS:
        for lang in L.LANGS:
            own = by.get(("cal", MATCH[v], lang, v), [])
            if len(own) != N_SEEDS:
                raise RuntimeError(f"missing calibration runs for {v} {lang}: {len(own)}")
            accs = [r["acc_test"] for r in own]
            ok_runs = [r for r in own if r["acc_test"] >= ACC_MIN[v]]
            a_ok = len(ok_runs) >= MIN_SEEDS_OK
            nulls = [r for nul in NULLS for r in by.get(("null", nul, lang, v), [])]
            if len(nulls) != len(NULLS) * N_SEEDS:
                raise RuntimeError(f"missing null runs for {v} {lang}")
            max_null = max(r["G_test"] for r in nulls)
            min_true = min(r["G_test"] for r in ok_runs) if ok_runs else None
            b_ok = bool(min_true is not None and min_true > max_null)      # R11 §C.5(b): separation of successful runs
            tau = (min_true + max_null) / 2 if b_ok else None
            c_ok = True
            k4 = []
            if lang in NAIBBE_LANGS:
                k4 = [r["G_test"] for r in by.get(("cal", "K4", lang, v), [])]
                if len(k4) != N_SEEDS:
                    raise RuntimeError(f"missing K4 runs for {v} {lang}")
                c_ok = bool(tau is not None and all(g < tau for g in k4))
            out[f"{v}|{lang}"] = {
                "variant": v, "lang": lang, "acc_test": accs, "a_recovery": a_ok, "min_G_true": min_true,
                "max_G_null": max_null, "null_G": {nul: [r["G_test"] for r in by[("null", nul, lang, v)]]
                                                   for nul in NULLS},
                "b_separation": b_ok, "tau": tau, "K4_G": k4, "c_no_naibbe_fp": c_ok if lang in NAIBBE_LANGS else None,
                "passes": bool(a_ok and b_ok and c_ok)}
    for v in S.VARIANTS:
        lat_ita = any(out[f"{v}|{l}"]["passes"] for l in NAIBBE_LANGS)
        for lang in L.LANGS:
            out[f"{v}|{lang}"]["applied_to_vms"] = bool(out[f"{v}|{lang}"]["passes"] and lat_ita)
    disc = {}
    for v in S.VARIANTS:
        for lang in L.LANGS:
            for fam in FAMILIES:
                rr = by.get(("cal", fam, lang, v), [])
                disc[f"{v}|{fam}|{lang}"] = {"acc_median": float(np.median([r["acc_test"] for r in rr])),
                                             "n_success": sum(1 for r in rr if r["acc_test"] >= ACC_MIN[v])}
    return {"per_variant_language": out, "family_discrimination": disc}


def vms_jobs(passing: list[tuple[str, str]]) -> list[tuple]:
    jobs = []
    for v, lang in passing:
        for translit in ("ZL3b", "IT2a"):
            for units in ("U1", "U2"):
                for s in range(1, N_SEEDS + 1):
                    jobs.append(("vms", lang, f"{translit}/{units}", s, v))
    return jobs


def mean_pairwise_agreement(keys: list[dict], train_words, variant: str) -> float:
    vals = [S.key_agreement(a, b, train_words, variant) for a, b in itertools.combinations(keys, 2)]
    return float(np.mean(vals))


def key_permutation_control(run: dict, inp: CipherInput, tau: float, variant: str) -> dict:
    """C5(ii): random permutations of the found key's images among units must drop G_TEST below tau (100/100)."""
    model = lm(run["lang"])
    units = sorted(run["key"])
    imgs = [run["key"][u] for u in units]
    rng = rng_for(f"R11|C|KP|{run['label']}")
    below = 0
    gs = []
    for _ in range(N_KEY_PERM):
        perm = [imgs[int(i)] for i in rng.permutation(len(imgs))]
        key = dict(zip(units, perm))
        g = g_score(model, S.to_stream(S.decrypt(inp.test, key, variant, S.most_frequent_letter(model))))
        gs.append(g)
        below += int(g < tau)
    return {"n_below_tau": below, "max_G": float(max(gs)), "passes": below == N_KEY_PERM}


def inverse_cipher_corpus(run: dict, lang: str, variant: str, train_words, rng, ctx) -> Corpus:
    """C6 generator: plaintext lang -> cipher of the found type (inverse key, unit choice ∝ VMS TRAIN frequencies)."""
    freq = Counter(u for w in S.augment(train_words, variant) for u in w)
    inv: dict[int, list[tuple[str, int]]] = {}
    for u, letter in run["key"].items():
        inv.setdefault(letter, []).append((u, freq.get(u, 0)))
    alpha = L.alphabet(lang)
    ids = {c: i + 1 for i, c in enumerate(alpha)}

    def pick(cands):
        w = np.array([c for _, c in cands], dtype=float)
        if w.sum() <= 0:
            w = np.ones(len(cands))
        return cands[int(rng.choice(len(cands), p=w / w.sum()))][0]
    w_plain = L.plaintext_stream(lang)
    n = ctx.n_test
    start = int(rng.integers(0, len(w_plain)))
    out = []
    i_word = start
    while len(out) < n:
        if i_word - start >= 3 * len(w_plain):
            raise RuntimeError("the inverse key cannot produce enough tokens")
        w = w_plain[i_word % len(w_plain)]
        i_word += 1
        units = []
        for i, ch in enumerate(w):
            cands = inv.get(ids[ch], [])
            if variant == "V3":
                pc = S.pos_class(i, len(w))
                here = [(u, c) for u, c in cands if u.endswith("␟" + pc)]
                cands = here or cands
            if not cands:
                continue                                  # letter without any unit in the key: dropped
            u = pick(cands)
            units.append(u.split("␟")[0])
        if units:
            out.append("".join(units))
    return ctx.finish(out, rng, f"C6:{run['label']}")
