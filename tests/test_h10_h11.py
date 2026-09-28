"""Stalnecker grammar laws (H10) and the blind word -> section dictionary test (H11)."""
import numpy as np

from analysis import h10_stalnecker_laws as h10
from analysis import h11_section_lexicon as h11
from analysis.controls import shuffle_within_lines
from tests.synthetic import make_corpus, split_docs


def test_h10_port_reproduces_published_ratios_exactly():
    cal = h10.calibration()
    for law in h10.LAWS:
        assert cal[law]["matches_published"], (law, cal[law])


def test_h10_permutation_detects_planted_line_final_am_and_loses_it_after_shuffle():
    c = make_corpus(31, final_m=0.5)
    c = c.with_tokens([tuple(t[:-1] + (t[-1][:-1] + "am" if t[-1].endswith("m") else t[-1],)) for t in
                       (ln.tokens for ln in c.lines)], "AM")
    r = h10.ratio_with_null(c, "GL32", n_perm=300)
    assert r["ratio"] > 3.5 and r["p"] < 0.01
    s = h10.ratio_with_null(shuffle_within_lines(c, np.random.default_rng(0)), "GL32", n_perm=300)
    assert s["p"] > 0.05


def test_h10_depletion_direction():
    c = make_corpus(32)
    # make line-initial tokens never start with 'ch' and interior ones often
    new = []
    for ln in c.lines:
        t = list(ln.tokens)
        t[0] = "o" + t[0]
        t[1:-1] = ["ch" + w if i % 2 == 0 else w for i, w in enumerate(t[1:-1])]
        new.append(tuple(t))
    c = c.with_tokens(new, "CH")
    r = h10.ratio_with_null(c, "GL85", n_perm=300)
    assert r["ratio"] < 0.5 and r["p"] < 0.01


def test_h11_section_vocabulary_beats_random_dictionaries():
    tr, te = split_docs(make_corpus(33, section_signal=0.3, n_paras=360))
    r = h11.run(tr, te, n_random=200)
    assert r["test_accuracy"] - r["test_random_mean"] > 0.2 and r["p_vs_random"] < 0.01
    assert r["p_vs_label_perm"] < 0.01


def test_h11_no_section_signal_no_effect():
    tr, te = split_docs(make_corpus(34, n_paras=360))
    r = h11.run(tr, te, n_random=200)
    assert r["p_vs_random"] > 0.05 or r["test_accuracy"] - r["test_random_mean"] < 0.1
