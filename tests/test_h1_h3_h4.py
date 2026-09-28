"""Positional enrichment (H1), position-glyph MI (H3), juncture dependence (H4):
each statistic must detect a planted effect and lose it on shuffled / banana input."""
import numpy as np

from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis.controls import reline, shuffle_within_lines
from tests.synthetic import banana_corpus, make_corpus

N = 500


def test_h1a_detects_planted_line_initial_y_and_not_after_shuffle():
    c = make_corpus(11, prefix_y=0.5)
    r = h1.run_spec(c, "H1a", N, "t")
    assert r["E"] > 3 and r["p"] < 0.01
    s = h1.run_spec(shuffle_within_lines(c, np.random.default_rng(1)), "H1a", N, "t")
    assert s["E"] < 1.5 and s["p"] > 0.05


def test_h1b_detects_planted_final_m_and_banana_kills_it():
    c = make_corpus(12, final_m=0.4)
    r = h1.run_spec(c, "H1b", N, "t")
    assert r["E"] > 5 and r["p"] < 0.01
    b = h1.run_spec(banana_corpus(3, c), "H1b", N, "t")
    assert b["p"] > 0.05


def test_h1c_detects_paragraph_initial_gallows():
    c = make_corpus(13, gallows_para=0.7)
    assert h1.run_spec(c, "H1c", N, "t")["p"] < 0.01
    n = make_corpus(13)
    assert h1.run_spec(n, "H1c", N, "t")["p"] > 0.05


def test_h1_null_corpus_is_not_significant():
    c = make_corpus(14)
    for hyp in ("H1a", "H1b"):
        assert h1.run_spec(c, hyp, N, "t")["p"] > 0.05


def test_h3_u_positive_with_effect_and_near_zero_after_shuffle():
    c = make_corpus(15, prefix_y=0.5, final_m=0.4)
    r = h3.full_test(c, "first", n_perm=300)
    assert r["U"] > 0.01 and r["p"] < 0.01
    s = h3.full_test(shuffle_within_lines(c, np.random.default_rng(2)), "first", n_perm=300)
    assert abs(s["U"]) < 0.005 and s["p"] > 0.05
    sub = h3.subsampled(c, "last", n_lines=300, reps=5, n_debias=30)
    assert sub["U_lo"] > 0


def test_h4_detects_within_line_only_dependence_and_accepts_arbitrary_breaks():
    c = make_corpus(16, juncture=True, n_paras=300)
    r = h4.run(c, n_perm=300, n_rep=30)
    assert r["mi_within"] > 0.1 and r["R"] < 0.3 and r["p"] < 0.01
    # the same token stream cut at arbitrary places: dependence continues across the breaks -> R ~ 1
    stream = [t for ln in c.lines for t in ln.tokens]
    rel = reline(stream, [len(ln.tokens) for ln in c.lines], [5], np.random.default_rng(0), "REL")
    rr = h4.run(rel, n_perm=300, n_rep=30, group_by="para")
    assert 0.6 < rr["R"] < 1.6 and rr["p"] > 0.01


def test_h4_interval_contains_point_estimate():
    """Guards against the resampling-with-replacement bias found on TRAIN (amendment R4)."""
    c = make_corpus(17, juncture=True, n_paras=300)
    r = h4.run(c, n_perm=100, n_rep=60)
    assert r["R_ci"][0] <= r["R"] <= r["R_ci"][1]
    assert r["D_ci"][0] <= r["D"] <= r["D_ci"][1]
    # banana input: no dependence anywhere -> the interval must cover 0 and the test must not fire
    # (a within-line shuffle is not a pure null here: in a chained synthetic line two random tokens of the
    # same line were originally adjacent with probability ~2/n, so some within-line MI survives)
    s = h4.run(banana_corpus(5, c), n_perm=100, n_rep=60)
    assert s["D_ci"][0] <= 0 <= s["D_ci"][1] and s["p"] > 0.05
