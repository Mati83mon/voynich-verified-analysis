"""Series 18 (R22): unit tests for the new families, the new C2 mechanisms, F18 and the series-18 profiles."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest
from rapidfuzz.distance import Levenshtein

from analysis import s18_tournament as T
from analysis.corpus import lines_from_token_lists
from controls import languages as L
from methods import s16_mechanisms as M16
from methods import s18_features as F
from methods import s18_mechanisms as S


def test_grid_sizes_and_old_labels_unchanged():
    g = S.grid()
    assert len(g) == 486
    assert Counter(c.family for c in S.new_grid()) == {"X1": 16, "X2": 32, "S1": 48, "S2": 40, "S3": 24}
    assert [c.label for c in g[:326]] == [c.label for c in M16.grid()]
    assert S.FAMILIES == M16.FAMILIES + ("X1", "X2", "S1", "S2", "S3")


def test_complexity():
    b = S.by_label()
    assert b["S3|LAT|a=0,q=0.6|CW=SLOT|L=1"].complexity == 5 + 1 + 3
    assert b["R1|LAT|-|CW=-|L=0"].complexity == 1
    assert b["X2|ITA|K=300,C=HOMO|CW=RAND|L=0"].complexity == 4


def test_closest_returns_exact_match_and_breaks_ties_at_random():
    rng = np.random.default_rng(0)
    assert S._closest(["qokedy", "chedy", "daiin"], "chedy", rng) == "chedy"
    picks = {S._closest(["ab", "ba"], "xy", np.random.default_rng(i)) for i in range(40)}
    assert picks == {"ab", "ba"}


def _mean_adjacent_distance(toks):
    return float(np.mean([Levenshtein.normalized_distance(a, b) for a, b in zip(toks, toks[1:])]))


def test_varsim_lambda_raises_local_similarity():
    rng = np.random.default_rng(1)
    variants = {w: ["".join(rng.choice(list("acdehiklnoqrsty"), size=int(rng.integers(3, 8)))) for _ in range(6)]
                for w in "abcdefghij"}
    words = [str(x) for x in rng.choice(list("abcdefghij"), size=3000)]
    lo = S.varsim(words, lambda w: variants[w], 0.0, 3000, np.random.default_rng(2), "t")
    hi = S.varsim(words, lambda w: variants[w], 1.0, 3000, np.random.default_rng(2), "t")
    assert _mean_adjacent_distance(hi) < _mean_adjacent_distance(lo) - 0.05
    for prev, cur, w in zip(hi, hi[1:], words[1:]):            # lam = 1: always a closest variant
        d = [Levenshtein.normalized_distance(v, prev) for v in variants[w]]
        assert Levenshtein.normalized_distance(cur, prev) == min(d)
    with pytest.raises(ValueError):
        S.varsim(words[:10], lambda w: variants[w], 0.5, 11, np.random.default_rng(3), "t")


def test_homosim_reuses_the_previous_homophone_for_the_same_letter_at_the_same_position():
    key = {"a": ["ch", "sh", "qo"], "b": ["dy", "ol"], "c": ["k", "t"]}
    toks = S.homosim(["ab", "ac", "ab"], key, 1.0, 3, np.random.default_rng(4), "t")
    assert toks[1][:2] == toks[0][:2] and toks[2][:2] == toks[0][:2]


def test_nullcit_inserts_nulls_at_rate_q():
    words = [f"w{i}" for i in range(4000)]
    calls = []

    def code(w):
        calls.append(w)
        return "qokedy"
    out = S.nullcit(words, code, 0.6, 6000, 15, np.random.default_rng(5), "t")
    nulls = len(out) - len(calls)
    assert calls == words[:len(calls)]                           # code words in plaintext order, none skipped
    assert 0.55 < nulls / (len(calls) - 1) < 0.85                # q = 0.6; ops II/V may extend or split a null
    zero = S.nullcit(words, code, 0.0, 3000, 15, np.random.default_rng(5), "t")
    assert len(zero) == 3000 and len(calls) == len(out) - nulls + 3000


def test_autokey_decrypts():
    alpha = L.alphabet("LAT")
    rng = np.random.default_rng(6)
    perm = rng.permutation(len(alpha))
    key = {a: alpha[int(perm[i])] for i, a in enumerate(alpha)}
    inv = {v: k for k, v in key.items()}
    words = ["gallia", "est", "omnis", "diuisa", "in", "partes", "tres"]
    primer = [3, 1, 4, 1, 5]
    ct = S.autokey(words, alpha, key, primer)
    ks, plain = list(primer), []
    for w in ct:
        s = ""
        for ch in w:
            c = alpha[(alpha.index(inv[ch]) - ks.pop(0)) % len(alpha)]
            s += c
            ks.append(alpha.index(c))
        plain.append(s)
    assert plain == words


def test_columnar_is_a_permutation():
    s = "abcdefghijklmnopqrstuvwxyz" * 3
    m = S.columnar(s, 11, np.random.default_rng(7).permutation(11))
    assert sorted(m) == sorted(s) and m != s


def _corpus(tokens, per_line=10):
    lines = [tokens[i:i + per_line] for i in range(0, len(tokens), per_line)]
    return lines_from_token_lists("t", [lines], doc="d")


def test_f18_lag2_is_zero_for_scrambled_letters_and_positive_for_dependent_ones():
    rng = np.random.default_rng(8)
    units = list("acdehiklnoqrst")
    scrambled = ["".join(rng.choice(units, size=5)) for _ in range(1500)]
    walk, state = [], 0
    for _ in range(7500):                                        # strongly dependent unit sequence (step +1 / +2)
        state = (state + int(rng.integers(1, 3))) % len(units)
        walk.append(units[state])
    dependent = ["".join(walk[i:i + 5]) for i in range(0, len(walk), 5)]
    z = F.candidate(_corpus(scrambled), "lag2", "a")
    p = F.candidate(_corpus(dependent), "lag2", "b")
    assert abs(z) < 0.01 and p > 0.5
    ends = ["".join(rng.choice(units, size=3)) + "y" for _ in range(800)]
    assert F.candidate(_corpus(ends), "fin", "c") < F.candidate(_corpus(scrambled), "fin", "d") - 1.0


def test_profiles_and_thresholds_registered():
    assert T.PROFILES["H18"] == tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18))
    assert T.PROFILES["W18"] == tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18))
    assert T.MIN_ADEQ == T.REGISTERED_MIN_ADEQ
    assert F.F18_CANDIDATE == "lag2"


def test_gate_registration_before_code():
    from analysis import run_series18 as R
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]


def test_old_families_reproduce_the_series17_cache():
    import json
    import re

    from analysis.paths import ROOT
    from analysis.stats import rng_for
    from methods import s17_features as F17
    lb = "R1|LAT|-|CW=-|L=0"
    cached = json.loads((ROOT / "results" / "series17" / "cache" / "reps" /
                         (re.sub(r"[^A-Za-z0-9._-]+", "_", lb) + ".json")).read_text(encoding="utf-8"))["test"][0]
    name = f"R21|{lb}|test|0"
    c = S.sample(S.by_label()[lb], M16.Ctx16(), "test", "s17rep", rng_for(name), name)
    assert F17.features(c, name) == cached
