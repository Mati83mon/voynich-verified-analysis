"""Series 19 (R23): the restricted grid, seeds and profiles of the registered replication."""
from __future__ import annotations

from collections import Counter

from analysis import run_series19 as R
from analysis import s18_tournament as T
from methods import s16_mechanisms as M16
from methods import s18_mechanisms as M


def test_grid_is_the_series17_grid():
    g = R.grid19()
    assert [c.label for c in g] == [c.label for c in M16.grid()]
    assert set(Counter(c.family for c in g)) == set(M.OLD_FAMILIES)
    assert len(R.by_label19()) == 326


def test_targets_and_seeds():
    c1, c2 = R.c1_specs(), R.c2_specs()
    assert len(c1) == 110 and len(c2) == 150
    assert {s[1] for s in c2} == {"BABBLE", "VIG", "TRANS", "BANANA", "AUTO", "TRANSH"}
    assert all(R.by_label19()[s[3]].family == s[1] for s in c1)
    src = open(R.__file__, encoding="utf-8").read()
    assert '"R22|' not in src and 'f"R22|' not in src and 'f"R23|' in src


def test_profiles_and_thresholds_as_r22():
    assert T.MIN_ADEQ == {"H18": 12, "W18": 8}
    assert len(T.PROFILES["H18"]) == 16 and len(T.PROFILES["W18"]) == 12


def test_gate_registration_before_code():
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]
