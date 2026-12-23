"""Series 23 (R27): surrogate models and literature metrics."""
from __future__ import annotations

import numpy as np

from methods import s23_models as A


def test_e_to_s_on_a_toy_corpus():
    w = lambda s: list(s)  # noqa: E731
    lines = [[w("qa"), w("qb"), w("qa"), w("qb")]] * 400
    r = A.e_to_s(lines)
    assert r["rate"] == 1.0 and r["n_start"] == 1 and r["n_end"] == 2


def test_delta_flips_sign_when_words_are_reversed():
    rng = np.random.default_rng(0)
    alpha = list("abcdefgh")
    words = []
    for _ in range(3000):                       # strong left-to-right structure: next symbol = previous + 1
        s = int(rng.integers(0, 8))
        words.append([alpha[(s + i) % 8] for i in range(int(rng.integers(2, 6)))] + [alpha[int(rng.integers(0, 8))]])
    d = A.delta_direction(words, 0, rng)["delta"]
    dr = A.delta_direction([x[::-1] for x in words], 0, rng)["delta"]
    assert abs(d + dr) < 1e-9 and d != 0


def test_surrogates_on_vms_train():
    from methods import s16_mechanisms as M
    s = A.Surrogates(M.Ctx16().train)
    rng = np.random.default_rng(1)
    vocab = set(s.words[0])
    for m in A.MODELS:
        toks = s.stream(m, 500, rng)
        assert len(toks) == 500 and all(toks)
        if m in ("A4", "A5"):
            assert set(toks) <= vocab


def test_gate_registration_before_code():
    from analysis import run_series23 as R
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]
