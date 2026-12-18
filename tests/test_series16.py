"""Series 16 (R20): unit tests for the mechanism generators and the tournament rule."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pytest

from analysis import s16_tournament as T
from methods import s16_mechanisms as M


def test_grid_is_the_registered_one():
    g = M.grid()
    assert len(g) == 326
    cnt = {f: sum(c.family == f for c in g) for f in M.FAMILIES}
    assert cnt == {"M1": 48, "M2": 16, "M3": 48, "M4": 60, "M5": 80, "M6": 16, "M7": 24, "R1": 10, "R2": 10,
                   "R3": 10, "R4": 4}
    c = M.by_label()["M1|LAT|B=WORD,h=3|CW=SLOT|L=1"]
    assert c.complexity == 3 + 1 + 3


def test_syllables_and_abbreviations():
    assert M.syllables("dominus", "LAT") == ["do", "mi", "nus"]
    assert M.syllables("patria", "LAT") == ["pa", "tria"]
    assert M.syllables("quoque", "LAT") == ["quo", "que"]
    assert M.abbreviate("dominorum", 2) == [("L", "do"), ("S", "SUSP"), ("S", "RUM")]
    assert M.abbreviate("propter", 3) == [("S", "PRO"), ("L", "pt"), ("S", "ER")]
    assert M.abbreviate("est", 2) == [("L", "est")]
    assert M.split_ending("dominus", "LAT") == ("domin", "us")
    assert M.split_ending("ung", "DEU") == ("ung", "")


def test_numerals():
    assert M.numeral(1234, "ADD") == ["ONE3", "ONE2", "ONE2", "ONE1", "ONE1", "ONE1", "ONE0", "ONE0", "ONE0", "ONE0"]
    assert M.numeral(706, "ADD") == ["FIVE2", "ONE2", "ONE2", "FIVE0", "ONE0"]
    assert M.numeral(706, "CIPH") == ["D2_7", "D0_6"]
    with pytest.raises(ValueError):
        M.numeral(100000, "ADD")
    assert M.letter_value("ת", "HEB") == 400 and M.letter_value("غ", "ARA") == 1000
    with pytest.raises(KeyError):
        M.letter_value("ػ", "ARA")


@pytest.fixture(scope="module")
def ctx():
    return M.Ctx16()


def test_code_pool_distinct_sorted(ctx):
    rng = np.random.default_rng(0)
    for mode in ("RAND", "SLOT"):
        pool = ctx.code_pool(500, mode, rng, {"o", "e"})
        assert len(pool) == len(set(pool)) == 500 and "o" not in pool
        lens = [len(M.units(p)) for p in pool]
        assert lens == sorted(lens)


def test_samples_have_the_vms_size(ctx):
    B = M.by_label()
    for lab in ("R1|LAT|-|CW=-|L=1", "M7|-|p0=0.2,g=0.3|CW=-|L=0", "M4|HEB|N=CIPH,W=LETTER|CW=-|L=0"):
        c = M.sample(B[lab], ctx, "test", "rep", np.random.default_rng(1), lab)
        assert c.n_tokens() == ctx.n["test"]
        assert {ln.section for ln in c.lines} <= set(ctx.shares["test"]["section"])
    a, b = M.pseudo_pair(B["M6|-|R=36,T=VMS,ng=1|CW=-|L=0"], ctx, np.random.default_rng(2), "t", "held")
    assert a.n_tokens() == ctx.n["train"] and b.n_tokens() == ctx.n["test"]


@dataclass(frozen=True)
class _Cfg:
    family: str
    complexity: int = 1
    L: int = 0


def _rows(mu, rng, n):
    return [{f"F{i}": float(mu[i - 1] + rng.normal(0, 1)) for i in range(1, 17)} for _ in range(n)]


def test_tournament_identifies_and_rejects():
    rng = np.random.default_rng(3)
    means = {"A": np.zeros(16), "B": np.full(16, 3.0), "C": np.full(16, -3.0)}
    reps, cfgs = {}, {}
    for f, mu in means.items():
        reps[f"{f}|x"] = {"train": _rows(mu, rng, T.N_TRAIN_REPS), "test": _rows(mu, rng, T.N_TEST_REPS)}
        cfgs[f"{f}|x"] = _Cfg(f)
    tour = T.Reps(reps, cfgs, "H")
    hit = tour.run(_rows(means["B"], rng, 1)[0], _rows(means["B"], rng, 1)[0])
    assert hit["winner"] == "B"
    far = tour.run(_rows(np.full(16, 30.0), rng, 1)[0], _rows(np.full(16, 30.0), rng, 1)[0])
    assert far["winner"] is None


def test_gate_registration_before_code():
    from analysis import run_series16 as R
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]


def test_m7_tokens_respect_the_length_cap(ctx):
    cfg = M.by_label()["M7|-|p0=0.05,g=0.2|CW=-|L=0"]
    c = M.sample(cfg, ctx, "test", "rep", np.random.default_rng(7), "cap")
    assert max(len(M.units(t)) for t in c.tokens()) <= ctx.max_units
