"""Series 8, method A: unit tests and synthetic control tests of the verbose ciphers, the MDL segmentation, the search
kernels, the decoder VD, the metrics and the protocol."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from analysis.run_series8 import conclusion_from
from calibration import protocol_s8 as P
from calibration import verbose_ciphers as VC
from methods import substitution_solver as S
from methods import verbose_decoder as VD
from methods.charlm import stream_from_words, train_kn

ALPHA = list("abcdefghijklm")
GLYPHS = list("qwrtpsdfgzxcvbn")


def _markov_text(n_letters: int, seed: int) -> str:
    rng = np.random.default_rng(seed)
    T = np.random.default_rng(99).dirichlet(np.full(len(ALPHA), 0.12), size=(len(ALPHA), len(ALPHA)))
    a, b = 0, 1
    out = []
    for _ in range(n_letters):
        c = int(rng.choice(len(ALPHA), p=T[a, b]))
        out.append(ALPHA[c])
        a, b = b, c
    return "".join(out)


def _lm(text: str):
    idx = {c: i + 1 for i, c in enumerate(ALPHA)}
    ids = [idx[c] for c in text]
    return train_kn(stream_from_words([ids[i:i + 90] for i in range(0, len(ids), 90)]), len(ALPHA) + 1)


def _synthetic_tables(rng):
    """Small Naibbe-like tables over GLYPHS: 3 tables x 13 letters per role, unambiguous unigrams."""
    def strings(lo, hi, n, forbid=set()):
        out, seen = [], set(forbid)
        while len(out) < n:
            x = "".join(rng.choice(GLYPHS, size=int(rng.integers(lo, hi + 1))))
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    n = 3 * len(ALPHA)
    P_, S_ = strings(1, 2, n), strings(1, 3, n)
    U_ = strings(3, 5, n)
    tab = {}
    for role, lst in (("U", U_), ("P", P_), ("S", S_)):
        for i, a in enumerate(ALPHA):
            for t in range(3):
                tab[(role, t, a)] = lst[i * 3 + t]
    return tab


def _encrypt(letters, tab, rng):
    uni = {v for (r, _, _), v in tab.items() if r == "U"}
    toks, truth = [], []
    i = 0
    while i < len(letters):
        if i == len(letters) - 1 or rng.random() < 0.47:
            toks.append(tab[("U", int(rng.integers(3)), letters[i])])
            truth.append(letters[i])
            i += 1
        else:
            while True:
                w = tab[("P", int(rng.integers(3)), letters[i])] + tab[("S", int(rng.integers(3)), letters[i + 1])]
                if w not in uni:
                    break
            toks.append(w)
            truth.append(letters[i:i + 2])
            i += 2
    return toks, truth


# ------------------------------------------------------------------------------------------------------------------
def test_k4_truth_alignment_and_split():
    letters = VC.letters_of("LAT", ["gallia", "est", "omnis", "diuisa", "in", "partes", "tres"] * 20)
    toks, chunks = VC.k4_encrypt(letters, 5)
    assert "".join(chunks) == letters and len(toks) == len(chunks)
    assert all(1 <= len(c) <= 2 for c in chunks)
    for t, c in zip(toks[:60], chunks[:60]):
        parts = VC.k4_split(t, c)
        assert "".join(m for _, m, _ in parts) == t and "".join(l for *_, l in parts) == c


def test_k5_tables_and_encryption():
    from analysis.stats import rng_for
    for lang in ("LAT", "ARA"):
        alpha = VC.alphabet(lang)
        tab = VC.k5_tables(alpha, rng_for(f"test|{lang}"))
        for role in "UPS":
            vals = [tab[(role, t, a)] for a in alpha for t in range(6)]
            assert len(vals) == 6 * len(alpha) and len(set(vals)) == len(vals)
        rng = rng_for(f"test|enc|{lang}")
        letters = "".join(rng.choice(alpha, size=400))
        toks, truth = VC.k5_encrypt(letters, tab, rng)
        assert "".join(truth) == letters
        uni = {tab[("U", t, a)] for a in alpha for t in range(6)}
        for tk, tr in zip(toks, truth):
            assert (tk in uni) == (len(tr) == 1)


def test_letters_of_rejects_foreign_letters():
    with pytest.raises(ValueError):
        VC.letters_of("HEB", ["abc"])
    assert VC.letters_of("DEU", ["Kühe", "Wald"]) == "cuheuuald"


def test_mdl_local_optimum_and_recovery():
    rng = np.random.default_rng(3)
    tab = _synthetic_tables(rng)
    toks, truth = _encrypt(_markov_text(30_000, 1), tab, rng)
    m = VD.MDLSeg(Counter(toks))
    seg = m.fit(7)
    assert m.history[-1] == 0 or len(m.history) == VD.MDL_EPOCHS
    for t in list(seg)[:200]:                         # every type sits at its cheapest option given the others
        m._add(t, seg[t], -1)
        assert m.best(t) == seg[t]
        m._add(t, seg[t], +1)
    true_seg = {}
    inv = {(r, v) for (r, _, _), v in tab.items()}
    for t, c in zip(toks, truth):
        if len(c) == 1:
            true_seg[t] = "U"
        else:
            true_seg[t] = next(k for k in range(1, len(t)) if ("P", t[:k]) in inv and ("S", t[k:]) in inv)
    acc = sum(seg[t] == true_seg[t] for t in toks) / len(toks)
    assert acc >= 0.8


def test_kernels_bookkeeping_matches_objective():
    rng = np.random.default_rng(4)
    tab = _synthetic_tables(rng)
    lm = _lm(_markov_text(40_000, 2))
    toks, truth = _encrypt(_markov_text(6000, 3), tab, rng)
    seg = {t: ("U" if len(c) == 1 else None) for t, c in zip(toks, truth)}
    inv = {(r, v) for (r, _, _), v in tab.items()}
    for t, c in zip(toks, truth):
        if len(c) == 2:
            seg[t] = next(k for k in range(1, len(t)) if ("P", t[:k]) in inv and ("S", t[k:]) in inv)
    prob = S.build_problem(VD.chunked(VD.units_of(toks, lambda t: seg[t])), lm.order)
    uw, powv, flat, logpu = VD._solver_args(prob, lm)
    for beta in (1.0, 2.0):
        k, best, _ = VD.anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                                  S.initial_key(prob, lm), flat, lm.V, lm.order, 20_000, 100, 5, prob.unit_freq, logpu,
                                  beta, 1.0)
        assert VD.objective(prob, k, lm, beta) == pytest.approx(best, rel=1e-6, abs=1e-2)
        k, best, _, _ = VD.ptemper(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw,
                                   powv, S.initial_key(prob, lm), flat, lm.V, lm.order, 4, 20, 500, 0.5, 0.02, 6,
                                   prob.unit_freq, logpu, beta)
        assert VD.objective(prob, k, lm, beta) == pytest.approx(best, rel=1e-6, abs=1e-2)
    key = VD.greedy_freq_key(prob, lm)
    assert key[1:].min() >= 1 and key.shape[0] == prob.U + 1


@pytest.fixture
def fast_vd(monkeypatch):
    monkeypatch.setattr(VD, "N_ITER", 150_000)
    monkeypatch.setattr(VD, "GRID", [("rank", 2.0, 0.3)] * 3 + [("greedy", 3.0, 1.0)] + [("rank", 1.0, 1.0)])
    monkeypatch.setattr(VD, "PT_RUNS", 1)
    monkeypatch.setattr(VD, "PT", {"n_rep": 6, "n_epochs": 150, "moves": 1000, "t_hi_x": 0.5, "t_ratio": 0.02,
                                   "beta": 1.0})


def test_vd_recovers_synthetic_verbose_cipher_and_rejects_random(fast_vd):
    """Synthetic control: a Naibbe-like cipher of the LM's own language is recovered on held-out text;
    random tokens of the same lengths get no sequential fit."""
    rng = np.random.default_rng(8)
    tab = _synthetic_tables(rng)
    lm = _lm(_markov_text(60_000, 11))
    tr, _ = _encrypt(_markov_text(14_000, 12), tab, rng)
    te, te_truth = _encrypt(_markov_text(6_000, 13), tab, rng)
    idx = {c: i + 1 for i, c in enumerate(ALPHA)}
    res = VD.run_vd(tr, te, lm, "test|vd")
    truth_ids = [[idx[c] for c in ch] for ch in te_truth]
    assert VD.cer(res.dec_test, truth_ids) <= 0.2
    g_truth = VD.g_tokens(lm, truth_ids)
    assert res.G_test > 0.5 * g_truth
    rnd = ["".join(rng.choice(GLYPHS, size=len(t))) for t in tr + te]
    res0 = VD.run_vd(rnd[:len(tr)], rnd[len(tr):], lm, "test|vd|random")
    assert res0.G_test < 0.25 * g_truth


def test_metrics_and_key_permutation():
    assert VD.lev([1, 2, 3], [1, 3]) == 1 and VD.lev([], [1, 2]) == 2
    assert VD.cer([[1, 2], [3]], [[1, 2], [4]]) == pytest.approx(1 / 3)
    assert VD.cer([[1], [3, 3]], [[1, 2], [3]]) == pytest.approx(2 / 3)
    assert VD.agreement([[1, 2], [3]], [[1, 2], [3]]) == 1.0
    assert VD.agreement([[1, 2]], [[2, 1]]) == pytest.approx(0.0)
    key = {"U:a": 1, "U:b": 2, "U:c": 2, "P:x": 3, "P:y": 4, "S:z": 5}
    pk = VD.permuted_key(key, np.random.default_rng(1))
    for role in "UPS":
        assert sorted(v for k, v in key.items() if k[0] == role) == sorted(v for k, v in pk.items() if k[0] == role)


def test_protocol_jobs_and_nulls():
    labels = [P.job_label(j) for j in P.calibration_jobs() + P.null_jobs()]
    assert len(labels) == len(set(labels)) == 40 + 70
    assert len(P.null_specs("LAT")) == 12 and all(len(P.null_specs(l)) == 14 for l in ("ITA", "DEU", "HEB", "ARA"))
    assert ("NAI-R", 1) not in P.null_specs("LAT") and P.positive_extra_specs("LAT")
    assert P.families("HEB") == ("K5",) and P.families("DEU") == ("K4", "K5")


def _rows(cer_by, g_true=0.6, g_null=0.1):
    rows = []
    for lang in P.LANGS:
        for fam in P.families(lang):
            for s in range(1, 6):
                c = cer_by(lang, fam, s)
                rows.append({"kind": "cal", "what": fam, "lang": lang, "seed": s, "CER_test": c,
                             "G_test": g_true if c <= 0.2 else -0.1})
        for what, s in P.null_specs(lang):
            rows.append({"kind": "null", "what": what, "lang": lang, "seed": s, "G_test": g_null})
    return rows


def test_evaluate_calibration_rules():
    def cer_by(lang, fam, s):
        if lang == "HEB":
            return 0.9
        if lang == "DEU" and fam == "K5" and s <= 2:
            return 0.8                                  # only 3/5 seeds recover the key
        return 0.05
    ev = P.evaluate_calibration(_rows(cer_by))
    assert ev["ITA"]["passes"] and ev["ITA"]["applied_to_vms"] and ev["ITA"]["tau"] == pytest.approx(0.35)
    assert not ev["DEU"]["a_recovery"] and not ev["DEU"]["applied_to_vms"]
    assert not ev["HEB"]["passes"] and ev["HEB"]["min_G_true_success"] is None
    ev2 = P.evaluate_calibration(_rows(lambda l, f, s: 0.9 if l in ("LAT", "ITA") else 0.05))
    assert ev2["ARA"]["passes"] and not ev2["ARA"]["applied_to_vms"]          # LAT or ITA is mandatory
    ev3 = P.evaluate_calibration(_rows(lambda l, f, s: 0.05, g_true=0.2, g_null=0.3))
    assert not ev3["LAT"]["b_separation"] and ev3["LAT"]["tau"] is None


def test_conclusion_rule():
    cal = {"ITA": {"applied_to_vms": True}, "LAT": {"applied_to_vms": False}}
    assert conclusion_from(cal, {"per_language": {"ITA": {"V1": False}}}, {"H-K2": {"passing_lists": []}})[
        "conclusion_number"] == 2
    full = {"ITA": {k: True for k in ("V1", "V2", "V3", "V4", "V5")}}
    cr = {"H-K2": {"passing_lists": []}, "H-K3": {"results": {"ITA": {"positive": True}}}}
    assert conclusion_from(cal, {"per_language": full}, cr)["conclusion_number"] == 3
    cr_neg = {"H-K2": {"passing_lists": []}, "H-K3": {"results": {"ITA": {"positive": False}}}}
    assert conclusion_from(cal, {"per_language": full}, cr_neg)["conclusion_number"] == 2
    none = {"LAT": {"applied_to_vms": False}}
    assert conclusion_from(none, {"per_language": {}}, {"H-K2": {"passing_lists": []}})["conclusion_number"] == 1
    assert conclusion_from(none, {"per_language": {}}, {"H-K2": {"passing_lists": ["LAT-S"]}})[
        "conclusion_number"] == 2
