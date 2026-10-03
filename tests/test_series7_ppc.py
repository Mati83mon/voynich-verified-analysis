"""Series 7, part D: unit tests and synthetic control tests of features, the decision rule and the generators."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from analysis.controls import banana
from analysis.corpus import lines_from_token_lists
from methods import generators as G
from methods import ppc as P


def _positional_corpus(n_par=60, seed=0):
    """Lines of 4 tokens: first token starts with q, others with a; last ends with z, others with b."""
    rng = np.random.default_rng(seed)
    paras = []
    for p in range(n_par):
        lines = []
        for _ in range(5):
            mid = ["a" + "".join(rng.choice(list("cde"), size=2)) + "b" for _ in range(2)]
            lines.append(["q" + "".join(rng.choice(list("cde"), size=2)) + "b", *mid,
                          "a" + "".join(rng.choice(list("cde"), size=2)) + "z"])
        paras.append(lines)
    c = lines_from_token_lists("pos", paras, doc="d")
    from dataclasses import replace
    from analysis.corpus import Corpus
    return Corpus("pos", [replace(ln, section="H" if ln.para_id % 2 else "S", hand="1" if ln.para_id < 30 else "2")
                          for ln in c.lines])


def test_features_known_values():
    c = _positional_corpus()
    f = P.features(c, "t1")
    assert set(f) == set(P.FEATURES)
    assert f["F1"] == pytest.approx(4.0)
    assert f["F2"] == pytest.approx(0.0)
    assert f["F9"] == pytest.approx(1.0)
    assert f["F10"] == pytest.approx(1.0)
    assert 0.0 <= f["F8"] < 0.2
    assert 0.0 <= f["F15"] <= 1.0


def test_features_synthetic_control_banana():
    """Synthetic control: destroying positions (BANANA) removes the line-edge effects F9/F10."""
    c = _positional_corpus()
    b = banana(c, np.random.default_rng(1))
    f = P.features(b, "t2")
    assert f["F9"] < 0.05 and f["F10"] < 0.05


def test_features_reject_small_sample():
    c = lines_from_token_lists("x", [[["a", "b"]]], doc="d")
    with pytest.raises(ValueError):
        P.features(c, "t3")


def test_reproduced_rule():
    reps = list(np.linspace(0, 1, 41))
    assert P.reproduced(0.5, reps)
    assert not P.reproduced(1.5, reps)


def test_decision_rule():
    comp = {"A": 1, "B": 2, "C": 5}
    d = P.decide({"A": 14, "B": 11, "C": 10}, comp)
    assert d["winner"] == "A"
    d = P.decide({"A": 13, "B": 14, "C": 10}, comp)          # B better by 1 but more complex -> A preferred? no:
    assert d["winner"] == "A"                                 # |13-14| <= 1 and c_B > c_A, C behind by 3
    d = P.decide({"A": 13, "B": 13, "C": 10}, {"A": 2, "B": 2, "C": 5})
    assert d["winner"] is None and d["verdict"] == "nierozstrzygnięte"
    d = P.decide({"A": 12, "B": 5, "C": 3}, comp)
    assert d["winner"] is None and "13/16" in d["reason"]
    d = P.decide({"A": 13, "B": 15, "C": 3}, comp)
    assert d["winner"] == "B"


def test_similarity_substitution_and_units():
    rng = np.random.default_rng(2)
    seen = Counter(G._substitute("qokeedy", rng) for _ in range(300))
    assert all(w != "qokeedy" for w in seen)
    assert any("ch" in w for w in seen) and any("t" in w for w in seen)
    assert G.eva_units("qockhedy") == ["q", "o", "ckh", "e", "d", "y"]
    assert G._substitute("xxx", rng) == "xxx"


@pytest.fixture(scope="module")
def ctx():
    return G.Context()


def test_generators_shapes(ctx):
    for fam, lang in (("D0", None), ("D1/2", "LAT"), ("D3", "ITA"), ("D4", "LAT"), ("D5", "LAT"), ("D7", "ITA")):
        c = G.generate(fam, lang, 1, ctx)
        assert c.n_tokens() == ctx.n_test, fam
        assert {ln.section for ln in c.lines} <= {"H", "S", "B", "P", "O"}
    c = G.generate("D6", None, 1, ctx, {"p0": 0.1, "g_line": 0.2}, n=3000)
    assert c.n_tokens() == 3000
    ok, why = G.applicable("D5", "HEB", ctx)
    assert not ok and "Naibbe" in why


def test_self_citation_copies_locally(ctx):
    """Synthetic control: self-citation output has local copying (F16 < 0); a random block of Latin does not."""
    sc = G.generate("D6", None, 2, ctx, {"p0": 0.2, "g_line": 0.2})
    lat = G.generate("D1/2", "LAT", 2, ctx)
    assert P.features(sc, "sc")["F16"] < P.features(lat, "lat")["F16"]


def test_length_controlled_self_citation(ctx):
    """ES7-1 (post hoc): the length-controlled generator keeps tokens <= L95 (+1 for a prefix glyph) and stays shorter
    than the registered, drifting D6 (synthetic control of the drift fix)."""
    from methods import exploratory_s7 as X
    lmax = X.l95(ctx)
    c = X.generate_lc(ctx, 0.2, 0.3, lmax, 3000, "t-lc")
    lens = [len(t) for t in c.tokens()]
    assert max(lens) <= lmax + 1
    d6 = G.generate("D6", None, 3, ctx, {"p0": 0.2, "g_line": 0.3}, n=3000)
    assert np.mean(lens) < np.mean([len(t) for t in d6.tokens()])
