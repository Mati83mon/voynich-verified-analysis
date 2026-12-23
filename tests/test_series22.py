"""Series 22: the P1 positional-form script (word writing, keys, grid)."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from controls import languages as L
from methods import s16_mechanisms as M16
from methods import s22_mechanisms as S


def _keys():
    alpha = list("abcdeilmnoprstu")
    return {pos: {a: f"{pos}{a}" for a in alpha} for pos in ("I", "M", "F", "S")}


def test_posform_word_positions_signs_and_abjad():
    k = _keys()
    assert S.posform_word("rosa", "LAT", k, {}, {}, "ALL") == "IrMoMsFa"
    assert S.posform_word("a", "LAT", k, {}, {}, "ALL") == "Sa"
    es = {"us": "Y"}
    assert S.posform_word("dominus", "LAT", k, es, {}, "ALL") == "IdMoMmMiMn" + "Y"
    ps = {"co": "Q"}
    assert S.posform_word("corpus", "LAT", k, es, ps, "ALL") == "Q" + "MrMp" + "Y"
    assert S.posform_word("dominus", "LAT", k, es, {}, "ABJ") == "IdMmMn" + "Y"
    assert S.posform_word("orare", "LAT", k, {}, {}, "ABJ") == "IoMrFr"


@pytest.mark.parametrize("r", [0, 1, 2])
def test_posform_keys_respect_the_specialisation(r):
    ctx = M16.Ctx16()
    alpha = L.alphabet("ITA")
    ends, pref = S.frequent_endings("ITA", "s17rep"), S.frequent_prefixes("ITA", "s17rep")
    for seed in range(20):
        keys, es, ps = S.posform_keys(ctx, alpha, ends, pref, r, np.random.default_rng(seed))
        signs = set(es.values()) | set(ps.values())
        assert len(signs) == len(ends) + len(pref) and all(x in ctx.units for x in signs)
        assert all(len(set(keys[p].values())) == len(alpha) for p in keys)
        if r == 1:
            assert not any(set(M16.units(x)) & signs for x in keys["M"].values())
        if r == 2:
            edge = {u for p in ("I", "F", "S") for x in keys[p].values() for u in M16.units(x)} | signs
            body = {u for x in keys["M"].values() for u in M16.units(x)}
            assert not edge & body


def test_grid():
    g = S.grid()
    assert len(g) == 398 and [c.label for c in g[:326]] == [c.label for c in M16.grid()]
    assert Counter(c.family for c in S.new_grid()) == {"P1": 72}
