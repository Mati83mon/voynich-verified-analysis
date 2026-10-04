"""Series 9, phase 0.5 (R13 §A): structural and synthetic tests of the language-model domain audit.

No test computes an audit statistic (H, G, CER) on a held-out manuscript or on the VMS; real data are used only for
structural checks (manuscript membership, sizes, cipher/truth alignment).
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np
import pytest

from calibration import protocol_s8 as P8
from calibration import protocol_s9 as P9
from calibration import verbose_ciphers as VC
from methods import lm_audit as A
from methods import verbose_decoder as VD


# ------------------------------------------------------------------------------------------------------------------
# held-out manuscripts never reach a model (R13 §A.1)
# ------------------------------------------------------------------------------------------------------------------
def test_heldout_manuscripts_exist_and_are_disjoint_from_models():
    meta = A.manuscripts()
    for ms in A.LAT_HM + A.LAT_HU + A.ITA_IM:
        assert ms in meta
    assert not set(A.LAT_HM) & set(A.LAT_HU)
    for model in ("LAT-D", "LAT-DM"):
        mss = set(A.model_manuscripts(model))
        assert mss and not mss & set(A.LAT_HM + A.LAT_HU)
        assert all(meta[m]["lang"] == "lat" for m in mss) if "lang" in next(iter(meta.values())) else True
    assert set(A.model_manuscripts("LAT-DM")) < set(A.model_manuscripts("LAT-D"))
    ita = set(A.model_manuscripts("ITA-D"))
    assert ita and not ita & set(A.ITA_IM)
    lat_all = set(A.dipl_words_by_ms("lat"))
    assert set(A.model_manuscripts("LAT-D")) | set(A.LAT_HM) | set(A.LAT_HU) == lat_all


def test_latdm_selection_rule():
    meta = A.manuscripts()
    for m in A.model_manuscripts("LAT-DM"):
        assert meta[m]["med"] == "1" or meta[m]["genre"] in ("Medic.", "Schol.")
    for m in set(A.model_manuscripts("LAT-D")) - set(A.model_manuscripts("LAT-DM")):
        assert not (meta[m]["med"] == "1" or meta[m]["genre"] in ("Medic.", "Schol."))


def test_deu15_model_is_subset_of_series8_model_and_disjoint_from_dm15():
    meta = A.manuscripts()
    mss = sorted(A.dipl_words_by_ms("deu"))
    even = {m for i, m in enumerate(mss) if i % 2 == 0}
    m15, t15 = set(A.model_manuscripts("DEU-0-15")), set(A.text_manuscripts("DM15"))
    assert m15 <= even and not t15 & even and not m15 & t15
    assert all(meta[m]["century"] == "15" for m in m15 | t15)
    # the series-8 model DEU-0 is built from the even manuscripts: its words contain those of DEU-0-15
    w0 = Counter(A.model_words("DEU-0"))
    w15 = A.model_words("DEU-0-15")
    if w15 is not None:
        c15 = Counter(w15)
        assert all(w0[w] >= n for w, n in c15.items())


def test_size_condition_returns_none(monkeypatch):
    A.model_words.cache_clear()
    A.text_words.cache_clear()
    try:
        monkeypatch.setattr(A, "MIN_DEU15_LM_LETTERS", 10 ** 9)
        monkeypatch.setattr(A, "MIN_DEU15_TEST_LETTERS", 10 ** 9)
        assert A.model_words("DEU-0-15") is None
        assert A.text_words("DM15") is None
        assert A.m3_job(("K5", "DEU-T", "DEU-0-15"))["computed"] is False
    finally:
        A.model_words.cache_clear()
        A.text_words.cache_clear()


def test_model_and_text_words_use_r12_alphabet():
    for name in ("LAT-D", "LAT-DM", "ITA-D"):
        w = A.model_words(name)
        assert w and VC.letters_of(A.MODEL_LANG[name], w)          # raises on letters outside the alphabet
    for name in ("HM", "HU", "IM"):
        w = A.text_words(name)
        assert w and VC.letters_of(A.TEXT_LANG[name], w)


# ------------------------------------------------------------------------------------------------------------------
# cross-entropy on synthetic text
# ------------------------------------------------------------------------------------------------------------------
def _markov_words(n_words: int, seed: int, alpha: list[str]) -> list[str]:
    rng = np.random.default_rng(seed)
    T = np.random.default_rng(7).dirichlet(np.full(len(alpha), 0.1), size=len(alpha))
    out = []
    for _ in range(n_words):
        a = int(rng.integers(0, len(alpha)))
        w = []
        for _ in range(int(rng.integers(3, 9))):
            a = int(rng.choice(len(alpha), p=T[a]))
            w.append(alpha[a])
        out.append("".join(w))
    return out


def test_cross_entropy_orders_matched_and_unmatched_text():
    alpha = VC.alphabet("LAT")
    train = _markov_words(6000, 1, alpha)
    same = _markov_words(2000, 2, alpha)
    rng = np.random.default_rng(3)
    rand = ["".join(rng.choice(alpha, size=6)) for _ in range(2000)]
    lm = VD.unspaced_lm("LAT", train, 4)
    h_same = A.cross_entropy(lm, "LAT", same)
    h_rand = A.cross_entropy(lm, "LAT", rand)
    assert 0 < h_same < h_rand
    assert h_rand < 2 * math.log2(len(alpha) + 1)
    # H is computed on the same stream as G: equal stream length for equal letter counts
    assert math.isfinite(VD.g_tokens(lm, A.letter_tokens("LAT", same)))


def test_scrambled_words_keep_letters_and_change_order():
    words = A.model_words("LAT-DM")[:3000]
    scr = A.scrambled_words("LAT-DM", words)
    assert len(scr) == len(words)
    assert all(sorted(a) == sorted(b) for a, b in zip(words, scr))
    assert sum(a != b for a, b in zip(words, scr)) > 0.5 * sum(len(w) > 2 for w in words)
    assert scr == A.scrambled_words("LAT-DM", words)                # deterministic


# ------------------------------------------------------------------------------------------------------------------
# register ciphers (m3): truth alignment and size rule
# ------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", ["K4", "K5"])
@pytest.mark.parametrize("text", ["HM", "HU"])
def test_register_cipher_truth_aligned(kind, text):
    inp = A.register_cipher(kind, text)
    assert inp is not None
    assert len(inp.train) == VC.N_TRAIN and len(inp.truth_train) == VC.N_TRAIN
    assert A.MIN_REGISTER_TEST_TOKENS <= len(inp.test) == len(inp.truth_test) <= VC.N_TEST
    inv = {i + 1: c for i, c in enumerate(VC.alphabet("LAT"))}
    decoded = "".join(inv[x] for t in inp.truth_train + inp.truth_test for x in t)
    assert VC.letters_of("LAT", A.text_words(text)).startswith(decoded)


def test_register_cipher_short_text_is_not_computed(monkeypatch):
    monkeypatch.setattr(A, "text_words", lambda name: tuple(["abcde"] * 6000))
    assert A.register_cipher("K5", "HM") is None


def test_register_cipher_ga_is_the_r12_seed1_cipher():
    a = A.register_cipher("K5", "GA")
    b = VC.calibration_input("K5", "LAT", 1)
    assert a.train == b.train and a.test == b.test and a.truth_test == b.truth_test


def test_m3_jobs_registered_grid():
    lat = [j for j in A.M3_JOBS if A.MODEL_LANG[j[2]] == "LAT"]
    assert len(lat) == 18 and {j[1] for j in lat} == {"GA", "HM", "HU"}
    assert len(A.M3_JOBS) == 26 and len(set(A.M3_JOBS)) == 26


# ------------------------------------------------------------------------------------------------------------------
# calibration protocol with a new model (m4) and the multiplicity guard
# ------------------------------------------------------------------------------------------------------------------
def test_calibration_jobs_and_labels():
    jobs = P9.calibration_jobs("LAT-D")
    n = len(P8.families("LAT")) * P8.N_SEEDS + len(P8.null_specs("LAT")) + len(P8.positive_extra_specs("LAT"))
    assert len(jobs) == n
    labels = [P9.job_label(j) for j in jobs]
    assert len(set(labels)) == n and all(lb.startswith("R13|A|LAT-D|") for lb in labels)
    assert not set(labels) & {P9.job_label(j) for j in P9.calibration_jobs("LAT-DM")}
    assert len(P9.vms_jobs("LAT-D")) == len(P8.TRANSLITS) * P8.N_SEEDS


def _rows(cer_ok: float, g_true: float, g_null: float) -> list[dict]:
    rows = []
    for fam in P8.families("LAT"):
        for s in range(1, P8.N_SEEDS + 1):
            rows.append({"kind": "cal", "what": fam, "seed": s, "CER_test": cer_ok, "G_test": g_true + 0.01 * s})
    for what, s in P8.null_specs("LAT"):
        rows.append({"kind": "null", "what": what, "seed": s, "G_test": g_null})
    for what, s in P8.positive_extra_specs("LAT"):
        rows.append({"kind": "pos", "what": what, "seed": s, "G_test": 0.0})
    return rows


def test_evaluate_model_pass_and_fail():
    ok = P9.evaluate_model(_rows(0.05, 0.30, -0.10))
    assert ok["passes"] and ok["applied_to_vms"]
    assert ok["tau"] == pytest.approx((0.31 + -0.10) / 2)
    bad_b = P9.evaluate_model(_rows(0.05, 0.30, 0.40))
    assert not bad_b["b_separation"] and not bad_b["passes"] and bad_b["tau"] is None
    bad_a = P9.evaluate_model(_rows(0.50, 0.30, -0.10))
    assert not bad_a["a_recovery"] and not bad_a["applied_to_vms"]
    with pytest.raises(RuntimeError):
        P9.evaluate_model(_rows(0.05, 0.3, -0.1)[1:])


def test_guard_uses_null_maximum_of_all_latin_models():
    ev = {"G_test_ZL3b": [0.1, 0.2, 0.3, 0.4, 0.5]}
    assert P9.guard(ev, 0.25)["ok"] and not P9.guard(ev, 0.3)["ok"]
    assert P9.guard({}, 0.0) == {"applies": False}
