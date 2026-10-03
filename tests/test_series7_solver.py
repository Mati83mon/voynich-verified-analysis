"""Series 7, part C: unit tests and synthetic control tests of the language model, ciphers, solver and protocol."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from analysis.run_series7 import conclusion_from
from calibration import ciphers as K
from calibration import protocol as CP
from controls import languages as L
from methods import substitution_solver as S
from methods.charlm import g_score, ngram_counts, stream_from_words, train_kn

ALPHA = list("abcdefghijklm")          # 13 letters -> V = 14


def _markov_words(n_words: int, seed: int) -> list[str]:
    rng = np.random.default_rng(seed)
    T = np.random.default_rng(99).dirichlet(np.full(len(ALPHA), 0.15), size=(len(ALPHA) + 1, len(ALPHA) + 1))
    out = []
    for _ in range(n_words):
        a = b = len(ALPHA)
        w = []
        for _ in range(int(rng.integers(2, 8))):
            c = int(rng.choice(len(ALPHA), p=T[a, b]))
            w.append(ALPHA[c])
            a, b = b, c
        out.append("".join(w))
    return out


def _enc(words):
    idx = {c: i + 1 for i, c in enumerate(ALPHA)}
    return [[idx[c] for c in w] for w in words]


@pytest.fixture(scope="module")
def lm():
    return train_kn(stream_from_words(_enc(_markov_words(6000, 1))), len(ALPHA) + 1)


def test_lm_normalised(lm):
    P = np.exp(lm.logp)
    rows = P.reshape(-1, lm.V).sum(axis=1)
    assert np.allclose(rows, 1.0, atol=1e-9)
    assert np.isclose(np.exp(lm.log_uni).sum(), 1.0, atol=1e-9)


def test_ngram_counts_padding():
    c = ngram_counts(np.array([0, 1, 2, 0]), 3, 2)
    assert c.sum() == 4 and c[0, 0] == 1 and c[0, 1] == 1 and c[1, 2] == 1 and c[2, 0] == 1


def test_g_positive_for_language_and_small_for_random(lm):
    real = _enc(_markov_words(1500, 2))
    rng = np.random.default_rng(3)
    rand = [[int(x) for x in rng.integers(1, len(ALPHA) + 1, size=len(w))] for w in real]
    assert g_score(lm, stream_from_words(real)) > 0.5
    assert g_score(lm, stream_from_words(rand)) < 0.1


def test_cipher_families_and_inverse():
    rng = np.random.default_rng(4)
    words = _markov_words(800, 5)
    k1 = K.k1_key(ALPHA, rng)
    assert len(set(k1.values())) == len(ALPHA)
    k2 = K.k2_key(ALPHA, K.letter_freq(words), rng)
    assert sum(len(v) for v in k2.values()) == 40 and all(len(v) >= 1 for v in k2.values())
    k3 = K.k3_key(ALPHA, rng)
    assert any(k3["I"][a] != k3["F"][a] for a in ALPHA)
    c3 = K.encipher_k3(words, k3)
    inv = {c: {v: a for a, v in k3[c].items()} for c in k3}
    back = ["".join(inv[S.pos_class(i, len(w))][ch] for i, ch in enumerate(w)) for w in c3]
    assert back == words
    counts = K.homophone_counts(ALPHA, Counter({"a": 100, "b": 1}), 20)
    assert sum(counts.values()) == 20 and counts["a"] > counts["b"]
    with pytest.raises(ValueError):
        K.homophone_counts(ALPHA, Counter({"a": 1}), 5)


@pytest.mark.parametrize("variant,family,min_acc", [("V1", "K1", 0.95), ("V2", "K2", 0.85), ("V3", "K3", 0.85)])
def test_solver_recovers_synthetic_key(lm, variant, family, min_acc):
    """Synthetic control: a key-known cipher of the LM's own language is recovered on held-out text."""
    rng = np.random.default_rng(6)
    tr, te = _markov_words(4000, 7), _markov_words(1500, 8)
    if family == "K1":
        key = K.k1_key(ALPHA, rng)
        ctr, cte = K.encipher_k1(tr, key), K.encipher_k1(te, key)
    elif family == "K2":
        key = K.k2_key(ALPHA, K.letter_freq(tr), rng)
        ctr, cte = K.encipher_k2(tr, key, rng), K.encipher_k2(te, key, rng)
    else:
        key = K.k3_key(ALPHA, rng)
        ctr, cte = K.encipher_k3(tr, key), K.encipher_k3(te, key)
    res = S.solve(K.as_units(ctr), lm, variant, [11, 12], n_iter=60_000)
    dec = S.decrypt(K.as_units(cte), res.key, variant, S.most_frequent_letter(lm))
    assert S.accuracy(dec, _enc(te)) >= min_acc
    assert g_score(lm, S.to_stream(dec)) > 0.5


def test_solver_on_random_text_is_not_solve_like(lm):
    """Synthetic negative control: random symbols get no sequential fit on held-out text."""
    rng = np.random.default_rng(9)
    syms = K.symbols(20)
    tr = ["".join(syms[int(i)] for i in rng.integers(0, 20, size=int(rng.integers(2, 8)))) for _ in range(4000)]
    te = ["".join(syms[int(i)] for i in rng.integers(0, 20, size=int(rng.integers(2, 8)))) for _ in range(1500)]
    res = S.solve(K.as_units(tr), lm, "V2", [13], n_iter=60_000)
    dec = S.decrypt(K.as_units(te), res.key, "V2", S.most_frequent_letter(lm))
    assert g_score(lm, S.to_stream(dec)) < 0.35


def test_delta_matches_full_rescoring(lm):
    words = K.as_units(K.encipher_k1(_markov_words(300, 10), K.k1_key(ALPHA, np.random.default_rng(1))))
    prob = S.build_problem(words, lm.order)
    key = S.initial_key(prob, lm)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    flat = lm.flat()
    base = S._total(prob.grams, prob.counts, key, flat, lm.V, lm.order)
    for u1, l1, u2 in ((1, 5, 0), (2, 0, 3), (4, 0, 1), (3, 13, 0)):
        d = S._delta(prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv, key, u1, l1, u2, flat, lm.V, lm.order)
        k2 = key.copy()
        if u2:
            k2[u1], k2[u2] = key[u2], key[u1]
        else:
            k2[u1] = l1
        full = S._total(prob.grams, prob.counts, k2, flat, lm.V, lm.order)
        assert d == pytest.approx(full - base, rel=1e-4, abs=1e-3)


def test_key_agreement_and_accuracy():
    words = [["a", "b"], ["b", "c", "a"]]
    assert S.key_agreement({"a": 1, "b": 2, "c": 3}, {"a": 1, "b": 2, "c": 4}, words, "V2", coverage=1.0) == \
        pytest.approx(2 / 3)
    assert S.accuracy([[1, 2], [3]], [[1, 2], [4]]) == pytest.approx(2 / 3)
    assert S.augment([["a", "b", "c"]], "V3") == [["a␟I", "b␟M", "c␟F"]]


def test_language_normalisation():
    assert L.words_of("Iulius ſub vjnea Æde", "LAT") == ["iulius", "sub", "uinea", "aede"]
    assert L.words_of("שלום [א/] (ו)ספר", "HEB") == ["שלומ", "וספר"]
    assert L.words_of("كَتَبَ #x ١٢ بـيت", "ARA") == ["كتب", "بيت"]
    assert L.vocab_size("HEB") == 23


def test_calibration_plaintext_rule():
    lat = L.calibration_plaintext("LAT")
    assert lat.rule == "55/45" and abs(len(lat.train) / (len(lat.train) + len(lat.test)) - 0.55) < 0.001
    deu = L.calibration_plaintext("DEU")
    assert deu.rule == "19136/15690" and len(deu.train) == 19_136 and len(deu.test) == 15_690
    assert len(L.lm_corpus("LAT")) > 5000


def test_conclusion_rule():
    cal = {"V1|LAT": {"applied_to_vms": True}, "V2|LAT": {"applied_to_vms": False}}
    assert conclusion_from(cal, {"candidates": {}})["conclusion_number"] == 2
    assert conclusion_from(cal, {"candidates": {"V1|LAT|U1": {"all_C1_C6": True}}})["conclusion_number"] == 3
    assert conclusion_from({"V1|LAT": {"applied_to_vms": False}}, {"candidates": {}})["conclusion_number"] == 1


def test_job_labels_unique():
    jobs = CP.calibration_jobs()
    labels = [CP.job_label(j) for j in jobs]
    assert len(labels) == len(set(labels))
    assert len(jobs) == 5 * 3 * 5 * 3 + 2 * 5 * 3 + 5 * 3 * 5 * 3


def test_evaluate_calibration_criteria():
    """(a) recovery, (b) separation of successful runs from null runs (independent of (a)), (c) Naibbe, application rule."""
    rows = []
    for v in S.VARIANTS:
        for lang in L.LANGS:
            for s in range(1, 6):
                ok = not (v == "V3" and lang == "DEU" and s > 1)          # V3·DEU: only 1/5 seeds recover the key
                rows.append({"kind": "cal", "what": CP.MATCH[v], "lang": lang, "variant": v, "seed": s,
                             "acc_test": 0.99 if ok else 0.3, "G_test": 1.5 if ok else 0.2})
                for fam in ("K1", "K2", "K3"):
                    if fam != CP.MATCH[v]:
                        rows.append({"kind": "cal", "what": fam, "lang": lang, "variant": v, "seed": s,
                                     "acc_test": 0.5, "G_test": 0.1})
                if lang in CP.NAIBBE_LANGS:
                    rows.append({"kind": "cal", "what": "K4", "lang": lang, "variant": v, "seed": s, "G_test":
                                 3.0 if (v == "V2" and lang == "LAT") else -0.2})
                for nul in CP.NULLS:
                    rows.append({"kind": "null", "what": nul, "lang": lang, "variant": v, "seed": s, "G_test": 0.4})
    ev = CP.evaluate_calibration(rows)["per_variant_language"]
    d = ev["V3|DEU"]
    assert not d["a_recovery"] and d["b_separation"] and not d["passes"] and not d["applied_to_vms"]
    lat = ev["V2|LAT"]
    assert lat["a_recovery"] and lat["b_separation"] and lat["c_no_naibbe_fp"] is False and not lat["passes"]
    assert ev["V2|ITA"]["passes"] and ev["V2|ITA"]["applied_to_vms"]
    assert ev["V1|HEB"]["tau"] == pytest.approx((1.5 + 0.4) / 2)
