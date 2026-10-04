"""Series 8, method B: unit tests and synthetic control tests of the crib inventory, H-K1, H-K2 and H-K3."""
from __future__ import annotations

import itertools

import numpy as np
import pytest

from analysis.stats import rng_for
from calibration import ciphers as K
from controls import languages as L
from cribs import hk3 as H3
from cribs import isomorph as I
from cribs import labels as LB
from cribs import zodiac as Z
from cribs.lists import CRIB_LISTS, LATIN_ORDINALS, SIGNS, SYNTH_PAGE_SIZES


def test_zodiac_layout():
    for tr in ("ZL3b", "IT2a"):
        labs = Z.labels(tr)
        assert len(labs) == 299
        assert {s for s, *_ in labs} == set(SIGNS)
        st = Z.sign_tokens(tr)
        assert all(len(st[s]) > 50 for s in SIGNS)
    assert tuple(len(Z.sign_tokens("ZL3b")[s]) for s in SIGNS) == SYNTH_PAGE_SIZES
    assert len(LATIN_ORDINALS) == 30 and all(len(v) == 10 for v in CRIB_LISTS.values())


def test_crib_lists_normalised():
    for name in ("HEB-S", "HEB-M"):
        for vs in CRIB_LISTS[name]:
            assert not any(c in "ךםןףץ" for v in vs for c in v)
    assert CRIB_LISTS["HEB-S"][3] == ("תאומימ",)


def test_s1_and_s2():
    g = {"A": ["x", "y"], "B": ["x", "z"], "C": ["w"]}
    assert LB.s1(g) == pytest.approx(2 / 5)
    assert LB.s1({"A": ["x", "x"], "B": ["y"]}) == 0.0                   # repeats on the same sign do not count
    a = [f"l{i}" for i in range(30)]
    b = a[5:] + a[:5]
    r = LB.s2({"A": a, "B": b, "C": ["q"]})
    assert r["signs"] == ["A", "B"] and r["total"] == 30
    assert LB.decide(0.1, 0.2) == "ODRZUCONA" and LB.decide(0.9, 0.85) == "ZGODNA"
    assert LB.decide(0.6, 0.3) == "NIEROZSTRZYGNIĘTA"


def test_background_null_and_pool():
    pool = LB.Pool(["ab", "cd", "ab", "efg"])
    with pytest.raises(KeyError):
        pool.draw(9, np.random.default_rng(1))
    g = {"A": ["ab.efg", "cd"], "B": ["ab"]}
    null = LB.null_s1(g, pool, "test|null", 200)
    assert null.shape == (200,) and 0.0 <= null.min() <= null.max() <= 1.0


def test_mechanism_map_deterministic_code_recurs():
    m = LB.mechanism_map({"A": 30, "B": 30, "C": 15}, n_rep=2)
    assert m["K1"]["min"] == 1.0
    assert m["K2"]["mean"] < m["K1"]["mean"]


def test_pattern_candidates_compatibility():
    assert I.pattern("anna") == (0, 1, 1, 0) and I.pattern(("ch", "o", "ch")) == (0, 1, 0)
    c = I.candidates(("abba",), [tuple("xyyx"), tuple("xyyz"), tuple("qwwq")])
    assert len(c) == 2 and all(set(m) == {"a", "b"} for m in c)
    assert I.compatible({"a": "x"}, {"b": "y"}) and not I.compatible({"a": "x"}, {"a": "y"})
    assert not I.compatible({"a": "x"}, {"b": "x"})                           # not injective
    assert I.units_of("cheol", "U2") == ("ch", "e", "o", "l")


def _brute(cands):
    best = 0
    idx = [i for i, c in enumerate(cands) if c]
    for r in range(len(idx), 0, -1):
        for sub in itertools.combinations(idx, r):
            for choice in itertools.product(*[cands[i] for i in sub]):
                merged, ok = {}, True
                for m in choice:
                    if not I.compatible(merged, m):
                        ok = False
                        break
                    merged.update(m)
                if ok:
                    return r
    return best


def test_max_consistent_exact_against_brute_force():
    rng = np.random.default_rng(5)
    letters, units = list("abcdef"), list("uvwxyz")
    for _ in range(40):
        cands = []
        for _s in range(5):
            cs = []
            for _c in range(int(rng.integers(0, 4))):
                ls = rng.choice(letters, size=int(rng.integers(1, 4)), replace=False)
                us = rng.choice(units, size=len(ls), replace=False)
                cs.append(dict(zip(ls, us)))
            cands.append(cs)
        m, _ = I.max_consistent(cands)
        assert m == _brute(cands)
    assert I.max_consistent([[{"a": "x"}]] * 3, node_cap=1)[0] is None


def test_clique_index_equals_reference_search():
    """D9: the bitset clique search returns exactly the reference M for the observed and deranged assignments."""
    rng = np.random.default_rng(11)
    letters, units = list("abcdefg"), list("tuvwxyz")
    for _ in range(25):
        n = 6
        C = []
        for j in range(n):
            row = []
            for i in range(n):
                cs = []
                for _c in range(int(rng.integers(0, 4))):
                    ls = rng.choice(letters, size=int(rng.integers(1, 4)), replace=False)
                    us = rng.choice(units, size=len(ls), replace=False)
                    cs.append(dict(zip(ls, us)))
                row.append(cs)
            C.append(row)
        idx = I.CliqueIndex(C)
        for _d in range(5):
            d = rng.permutation(n)
            ref, _ = I.max_consistent([C[int(d[i])][i] for i in range(n)])
            fast, _ = idx.max_signs([idx.cell[int(d[i])][i] for i in range(n)])
            assert fast == ref


def _pages_with_crib(seed, insert=True):
    words = list(L.lm_corpus("LAT"))
    rng = np.random.default_rng(seed)
    cribs = [v[0] for v in CRIB_LISTS["LAT-S"]]
    pages = []
    for i, n in enumerate(SYNTH_PAGE_SIZES):
        a = int(rng.integers(0, len(words) - n))
        pg = list(words[a:a + n])
        if insert:
            pg[int(rng.integers(0, n))] = cribs[i]
        pages.append(pg)
    alpha = sorted({c for pg in pages for w in pg for c in w})
    key = K.k1_key(alpha, rng_for(f"test|k1|{seed}"))
    return [[tuple(t) for t in K.encipher_k1(pg, key)] for pg in pages]


def test_isomorph_test_detects_planted_cribs_and_not_absent_ones():
    pos = I.test(CRIB_LISTS["LAT-S"], _pages_with_crib(1), "test|pos", n_null=300)
    assert pos["M"] >= 8 and pos["p"] < 0.01
    neg = I.test(CRIB_LISTS["LAT-S"], _pages_with_crib(2, insert=False), "test|neg", n_null=300)
    assert neg["p"] > 0.01 or neg["M"] < I.M_MIN


def test_decide_vms_holm_and_replication():
    zl = {("A", "U1"): {"M": 6, "p": 0.0001}, ("B", "U1"): {"M": 2, "p": 0.5}}
    it = {("A", "U1"): {"M": 5, "p": 0.01}, ("B", "U1"): {"M": 2, "p": 0.6}}
    d = I.decide_vms(zl, it)
    assert d["A|U1"]["positive"] and not d["B|U1"]["positive"]
    it_bad = {("A", "U1"): {"M": 5, "p": 0.2}, ("B", "U1"): {"M": 2, "p": 0.6}}
    assert not I.decide_vms(zl, it_bad)["A|U1"]["positive"]


def test_semiglobal_and_hk3():
    assert H3.semiglobal_distance("leo", "xxleoxx") == 0
    assert H3.semiglobal_distance("taurus", "aataurusbb") == 0
    assert H3.semiglobal_distance("taurus", "aatourusbb") == 1
    assert H3.allowed("leo") == 0 and H3.allowed("sagittarius") == 2
    names = H3.names_for("LAT")
    assert len(names) == 10 and "pisces" in names[0] and "martius" in names[0] and "mars" in names[0]
    rng = np.random.default_rng(3)
    texts = ["".join(rng.choice(list("bdfhkqwz"), size=300)) for _ in range(10)]
    planted = [t[:100] + names[i][0] + t[100:] for i, t in enumerate(texts)]
    assert H3.test(names, planted, "test|hk3", 500)["positive"]
    assert not H3.test(names, texts, "test|hk3n", 500)["positive"]
