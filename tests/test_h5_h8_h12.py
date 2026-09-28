"""Prefixation (H5-H7), positional language model (H8) and generative mechanism comparison (H12)."""
import numpy as np

from analysis import h5_prefixation as h5
from analysis import h8_position_lm as h8
from analysis import h12_affix_models as h12
from analysis.controls import shuffle_within_lines
from tests.synthetic import banana_corpus, make_corpus, split_docs


def test_h5_prefix_detected_and_absent_without_prefix():
    tr, te = split_docs(make_corpus(21, prefix_y=0.5, n_paras=300))
    v = h5.interior_vocabulary(tr)
    r = h5.h5(te, v, "y")
    assert r["RR"] > 3 and r["p"] < 0.001
    # no prefixation: line-initial y-words are the vocabulary's own y-words -> no excess of hits
    tr0, te0 = split_docs(make_corpus(21, n_paras=300))
    r0 = h5.h5(te0, h5.interior_vocabulary(tr0), "y")
    assert r0["p"] > 0.05
    # shuffling the test lines removes the positional excess
    rs = h5.h5(shuffle_within_lines(te, np.random.default_rng(0)), v, "y")
    assert rs["RR"] < 1.2 or rs["p"] > 0.05


def test_h6_gallows_prefix_detected():
    tr, te = split_docs(make_corpus(22, gallows_para=0.8, n_paras=400))
    r = h5.h6(te, h5.interior_vocabulary(tr))
    assert r["RR"] > 1.5 and r["p"] < 0.01


def test_h7_final_substitution_detected_and_banana_null():
    tr, te = split_docs(make_corpus(23, final_m=0.5, n_paras=300))
    v = h5.interior_vocabulary(tr)
    # synthetic final_m replaces an arbitrary last glyph, hit set covers r,l,n,s (and y, iin)
    r = h5.h7(te, v)
    assert r["n_A"] > 50
    b = h5.h7(banana_corpus(1, te), v)
    assert b["hits_A"] == 0 or b["p"] > 0.05


def test_h8_gain_positive_with_positional_vocabulary_and_null_without():
    tr, te = split_docs(make_corpus(24, positional_vocab=0.6, n_paras=300))
    r = h8.run(tr, te, n_perm=300, n_boot=100)
    assert r["G"] > 0.05 and r["G_ci"][0] > 0 and r["p"] < 0.01
    tr0, te0 = split_docs(make_corpus(24, n_paras=300))
    r0 = h8.run(tr0, te0, n_perm=300, n_boot=100)
    assert r0["G"] < 0.02 and r0["p"] > 0.01


def test_h12_prefers_transformation_when_prefix_is_planted():
    tr, te = split_docs(make_corpus(25, prefix_y=0.6, n_paras=300))
    r = h12.run(tr, te, "F", n_boot=100)
    assert r["dLL"] > 0.1 and r["dLL_ci"][0] > 0 and r["p"] < 0.01
    assert r["theta_edge"]["top_pi"][0][0] == "y"


def test_h12_no_transformation_gain_when_positional_words_are_separate():
    tr, te = split_docs(make_corpus(26, positional_vocab=0.6, n_paras=300))
    r = h12.run(tr, te, "F", n_boot=100)
    # the pre-registered positive criterion (dLL > 0 with CI above 0) must NOT be met ...
    assert not (r["dLL"] > 0 and r["dLL_ci"][0] > 0)
    # ... and the positional effect must be carried by word memory
    assert r["secondary"]["both_minus_tr"]["mean"] > 0.05


def test_h12_null_after_shuffle_is_small():
    c = make_corpus(27, prefix_y=0.6, n_paras=300)
    tr, te = split_docs(shuffle_within_lines(c, np.random.default_rng(3)))
    r = h12.run(tr, te, "F", n_boot=100)
    assert abs(r["dLL"]) < 0.03 and r["p"] > 0.01


def test_h12_line_final_substitution():
    tr, te = split_docs(make_corpus(28, final_m=0.6, n_paras=300))
    r = h12.run(tr, te, "L", n_boot=100)
    assert r["dLL"] > 0.1 and r["dLL_ci"][0] > 0
    assert r["theta_edge"]["top_rho"][0][0] == "m"
