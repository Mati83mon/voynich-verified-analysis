"""Series 20 (R24): F19 candidates, profiles, thresholds and replicate counts."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import run_series20 as R
from analysis import s20_tournament as T
from analysis.corpus import lines_from_token_lists
from methods import s20_features as F


def _corpus(tokens, per_line=10):
    lines = [tokens[i:i + per_line] for i in range(0, len(tokens), per_line)]
    return lines_from_token_lists("t", [lines], doc="d")


def test_edgemid_separates_one_key_from_positional_keys():
    rng = np.random.default_rng(3)
    units = list("acdehiklnoqrst")
    p = 1.0 / np.arange(1, len(units) + 1)                      # skewed letter frequencies, no positional effect
    plain = ["".join(rng.choice(units, size=int(rng.integers(2, 7)), p=p / p.sum())) for _ in range(3000)]
    perm = {a: b for a, b in zip(units, rng.permutation(units))}
    first = {a: b for a, b in zip(units, rng.permutation(units))}
    last = {a: b for a, b in zip(units, rng.permutation(units))}
    one = ["".join(perm[c] for c in w) for w in plain]
    pos = ["".join(first[c] if i == 0 else last[c] if i == len(w) - 1 else perm[c] for i, c in enumerate(w))
           for w in plain]
    assert F.candidate(_corpus(pos), "edgemid") > F.candidate(_corpus(one), "edgemid")
    assert F.candidate(_corpus(one), "edgemid") < 0.05


def test_too_few_long_tokens_is_an_error():
    with pytest.raises(ValueError):
        F.candidate(_corpus(["a"] * 2000), "edgemid")


def test_profiles_thresholds_and_replicates():
    assert F.F19_CANDIDATE == "edgemid"
    assert len(T.PROFILES["H20"]) == 17 and len(T.PROFILES["W20"]) == 13
    assert T.MIN_ADEQ == {"H20": 13, "W20": 10}
    assert (T.Reps.N_TRAIN, T.Reps.N_TEST) == (20, 40)
    from analysis import s16_tournament as T16
    assert (T16.Reps.N_TRAIN, T16.Reps.N_TEST) == (10, 40)


def test_grid_and_seeds():
    assert len(R.grid19()) == 326
    src = open(R.__file__, encoding="utf-8").read()
    assert 'f"R24|' in src and 'f"R23|' not in src


def test_gate_registration_before_code():
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]
