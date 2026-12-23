"""Series 24 (R28): new-language pools, grid and replicate routing."""
from __future__ import annotations

from collections import Counter

from analysis import run_series24 as R
from methods import s16_mechanisms as M16
from methods import s24_languages as M


def test_pools_disjoint_and_large_enough():
    for lang in M.NEW_LANGS:
        sp = M.split(lang)
        assert not set(sp["rep"]) & set(sp["tgt"])
        assert len(M.pool_words(lang, "tgt")) >= M.TARGET_MIN_WORDS
        assert len(M.pool_words(lang, "rep")) >= M.REP_MIN_WORDS
        assert all(ch in set(M.alphabet(lang)) for w in M.pool_words(lang, "rep")[:2000] for ch in w)


def test_grid_and_routing():
    g = M.grid()
    assert len(g) == 406 and [c.label for c in g[:326]] == [c.label for c in M16.grid()]
    assert Counter(c.family for c in M.new_grid()) == {"R1": 16, "R2": 16, "R3": 16, "M3": 32}
    assert "series20" in str(R.rep_path("R1|LAT|-|CW=-|L=0")) and "series24" in str(R.rep_path("R1|CES|-|CW=-|L=0"))


def test_gate_registration_before_code():
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]
