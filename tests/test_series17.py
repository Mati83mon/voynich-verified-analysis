"""Series 17 (R21): unit tests for the plaintext pools, F17 and the series-17 tournament profiles."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import s17_tournament as T
from analysis.corpus import lines_from_token_lists
from controls import languages as L
from methods import s16_mechanisms as M
from methods import s17_features as F
from methods import s17_plaintext as P


@pytest.mark.parametrize("lang", L.LANGS)
def test_pools_are_disjoint_and_large_enough(lang):
    sp = P.split(lang)
    assert not set(sp["s17rep"]) & set(sp["s17tgt"])
    docs = P.documents(lang)
    assert set(sp["s17rep"]) | set(sp["s17tgt"]) == set(docs)
    assert sum(len(docs[d]) for d in sp["s17tgt"]) >= P.TARGET_MIN_WORDS
    assert sum(len(docs[d]) for d in sp["s17rep"]) >= P.REP_MIN_WORDS
    for g in P.groups(lang):                          # copies of one text never straddle the pools
        assert set(g) <= set(sp["s17rep"]) or set(g) <= set(sp["s17tgt"])


def test_block_wraps_once_without_repeating():
    rng = np.random.default_rng(0)
    n = len(P.pool_words("ITA", "s17tgt"))
    b = P.block("ITA", "s17tgt", 1000, rng)
    assert len(b) == n
    with pytest.raises(ValueError):
        P.block("ITA", "s17tgt", n + 1, rng)
    with pytest.raises(ValueError):
        P.block("ITA", "rep", 10, rng)


def test_s16_sources_unchanged_by_the_hooks():
    rng1, rng2 = np.random.default_rng(5), np.random.default_rng(5)
    w = M.source_words("LAT", "rep")
    b = M.block("LAT", "rep", 1000, rng1)
    s = int(rng2.integers(0, len(w) - 1000 + 1))
    assert b == list(w[s:])


def _corpus(tokens, per_line=10):
    lines = [tokens[i:i + per_line] for i in range(0, len(tokens), per_line)]
    return lines_from_token_lists("t", [lines], doc="d")


def test_f17_detects_periodicity():
    rng = np.random.default_rng(1)
    alpha = list("abcdefghiklmnopq")
    rand = ["".join(alpha[int(i)] for i in rng.integers(0, len(alpha), size=5)) for _ in range(600)]
    period = [a for a in "".join(rand)]
    shifted = "".join(alpha[(alpha.index(c) + [0, 3, 7, 1, 9, 4, 12][i % 7]) % len(alpha)] for i, c in enumerate(period))
    per = [shifted[i:i + 5] for i in range(0, len(shifted), 5)]
    skew = ["".join(alpha[int(i)] for i in rng.choice(len(alpha), size=5, p=np.r_[[0.3], np.full(15, 0.7 / 15)]))
            for _ in range(600)]
    plain_skew = "".join(skew)
    vig = "".join(alpha[(alpha.index(c) + [0, 3, 7, 1, 9, 4, 12][i % 7]) % len(alpha)] for i, c in enumerate(plain_skew))
    f_plain = F.periodicity(_corpus(skew))
    f_vig = F.periodicity(_corpus([vig[i:i + 5] for i in range(0, len(vig), 5)]))
    assert f_vig > 3 * f_plain
    assert np.isfinite(F.periodicity(_corpus(per)))


def test_profiles_and_thresholds():
    assert len(T.PROFILES["H17"]) == 15 and len(T.PROFILES["W17"]) == 11
    assert T.MIN_ADEQ == {"H17": 12, "W17": 8}
    assert "F17" in T.PROFILES["H17"] and "F13" not in T.PROFILES["H17"]


def test_gate_registration_before_code():
    from analysis import run_series17 as R
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]
