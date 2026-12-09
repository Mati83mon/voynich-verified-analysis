"""Series 13 (R17): unit tests for the codicological units, splits, order statistics, HET variants and helpers."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import s13_order as O
from analysis import s13_tests as T


@pytest.fixture(scope="module")
def units():
    from analysis import s13_codicology as K
    from analysis.controls import vms
    return K, K.units(vms("all"))


def test_bifolia_from_zl3b(units):
    K, u = units
    assert len(u["bifolia"]) == 50
    m1 = u["bifolia"]["M1"]
    assert m1.leaves == (75, 84) and m1.pages == ("f75r", "f75v", "f84r", "f84v")
    assert [u["bifolia"][f"T{i}"].label for i in range(1, 7)] == ["103|116", "104|115", "105|114", "106|113",
                                                                  "107|112", "108|111"]


def test_splits_have_no_cross_unit_leakage(units):
    K, u = units
    b = K.split(u, "bifolium", K.SEED_BIFOLIUM)
    assert K.leaves_split_across(b["train"], b["test"], u, "bifolium") == 0
    assert K.leaves_split_across(b["train"], b["test"], u, "leaf") == 0
    lf = K.split(u, "leaf", K.SEED_LEAF)
    assert K.leaves_split_across(lf["train"], lf["test"], u, "leaf") == 0
    folds = K.folds(u)
    allp = sorted(p for f in folds for p in f["test"])
    assert allp == sorted(u["first_meta"]) and len(set(allp)) == len(allp)
    assert K.split(u, "page", "S13-PG|0") == K.split(u, "page", "S13-PG|0")


def test_ld_orders_match_zl3b(units):
    K, u = units
    o = O.ld_orders(u)
    assert o["M"]["current"] == ["M1", "M2", "M3", "M4", "M5"]
    assert o["M"]["proposed_best"] == ["M3", "M4", "M1", "M2", "M5"]
    assert o["T"]["proposed_best"] == ["T3", "T2", "T4", "T5", "T6", "T1"]


def test_order_statistics_on_planted_chain():
    T_ = np.full((5, 5), 0.1)
    np.fill_diagonal(T_, 0.0)
    for i in range(4):
        T_[i, i + 1] = 0.9
    d = O.describe(T_, (0, 1, 2, 3, 4), {"rev": [4, 3, 2, 1, 0]})
    assert d["best"] == [0, 1, 2, 3, 4] and d["current_rank"] == 1 and d["rev_kendall_to_best"] == 10
    assert O.z_gap(T_) > O.z_gap(np.where(np.eye(5) == 1, 0.0, 0.5))
    assert O.kendall_distance([0, 1, 2], [0, 1, 2]) == 0
    assert O.p_upper([0.0, 1.0, 2.0], 1.0) == 0.75 and O.power([3.0, 3.0], [0.0, 1.0, 2.0]) == 1.0


def test_streams_and_similarity():
    s = O.Stream("DANTE", [[300, 300, 300, 300]] * 5)
    assert s.eligible()
    rng = np.random.default_rng(0)
    blocks = s.disjoint(rng)
    assert len(blocks) == 5 and all(len(b) == 4 for b in blocks)
    v = s.space.vec(blocks[0][0])
    assert abs(O.cosine(v, v) - 1.0) < 1e-9
    assert O.jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3)


def test_het_variant_with_all_components_equals_series12_generator():
    from analysis import s12_generators as G
    from analysis import s13_het as HT
    from analysis.controls import vms
    from analysis.stats import rng_for
    tr, te = vms("train"), vms("test")
    a = HT.VariantGenerator(tr, True, True, True).generate(te, 1.0, 0.5, rng_for("t13"), "a")
    b = G.HetGenerator(tr).generate(te, 1.0, 0.5, rng_for("t13"), "b")
    assert [ln.tokens for ln in a.lines] == [ln.tokens for ln in b.lines]


def test_leakage_ci_and_phenomena():
    r = T.mean_diff_ci([1.0, 1.1, 0.9, 1.0], [0.0, 0.1, -0.1, 0.0], 500, np.random.default_rng(0))
    assert r["verdict"] == "przeciek zawyża"
    ph = T.phenomena({"H1b": "WYKRYTY", "P3-first": "NIESKALIBROWANY"})
    assert ph["E1"] == ["H1b"] and ph["E2"] == []


def test_gate_registration_precedes_code():
    from analysis import run_series13 as R13
    g = R13.check_gate()
    assert g["registration_commit"] != g["code_commit"]


def test_place_respects_gaps_and_is_uniform_over_orders():
    rng = np.random.default_rng(5)
    seen = set()
    for _ in range(300):
        st = O.place([10, 20, 30], 100, 15, rng)
        iv = sorted((s, s + z) for s, z in zip(st, [10, 20, 30]))
        assert iv[0][0] >= 0 and iv[-1][1] <= 100
        assert all(iv[i + 1][0] - iv[i][1] >= 15 for i in range(2))
        seen.add(tuple(np.argsort(st)))
    assert len(seen) == 6
    with pytest.raises(ValueError):
        O.place([50, 50], 100, 1, rng)


def test_status13_conclusion_rule():
    from analysis import s13_status as ST
    rows = [{"id": "S1-H1b", "label": ST.L_DET, "strength": "ZWALIDOWANA"},
            {"id": "S13-A-H1b", "label": ST.L_CRIT, "strength": "NIEROZSTRZYGNIĘTA"}]
    assert ST.conclusion_number(rows) == 1
    rows.append({"id": "S13-A-P3-last", "label": ST.L_DET, "strength": "ZWALIDOWANA"})
    assert ST.conclusion_number(rows) == 2
