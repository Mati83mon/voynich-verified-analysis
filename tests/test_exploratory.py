"""Exploratory post-TEST analyses must also react to planted effects and to random input."""
import numpy as np

from analysis import exploratory as ex
from analysis import h5_prefixation as h5
from tests.synthetic import make_corpus, split_docs


def test_banana_sweep_is_roughly_uniform_on_null_and_detects_nothing():
    c = make_corpus(41, prefix_y=0.6, n_paras=120)
    r = ex.banana_seed_sweep(c, "H1a", n_seeds=20, n_perm=300)
    assert r["frac_p_below_0.01"] <= 0.15 and 0.1 < r["p_median"] < 0.9


def test_s_prefix_without_sh_detects_planted_s_prefix():
    base = make_corpus(42, n_paras=300)
    new = []
    rng = np.random.default_rng(0)
    for ln in base.lines:
        t = list(ln.tokens)
        if not ln.para_start and rng.random() < 0.6 and t[0][0] != "h":
            t[0] = "s" + t[0]
        new.append(tuple(t))
    planted = base.with_tokens(new, "S")
    tr, te = split_docs(planted)
    r = ex.s_prefix_without_sh(te, h5.interior_vocabulary(tr))
    assert r["RR"] > 2 and r["p"] < 0.01
    tr0, te0 = split_docs(base)
    r0 = ex.s_prefix_without_sh(te0, h5.interior_vocabulary(tr0))
    assert r0["p"] > 0.01


def test_h8_artefact_unknown_tokens_gain_without_positional_structure():
    # large vocabulary, no positional effect: many unseen TEST words
    tr, te = split_docs(make_corpus(43, vocab_size=6000, n_paras=200))
    r = ex.h8_in_vocabulary(tr, te, n_perm=300)
    assert r["share_unknown"] > 0.1
    assert r["G_unknown_tokens"] > 0.2          # the artefact: unseen words look "positional"
    # ... and the mass comes from known words, which lose: the known-token G is not positive and not significant
    assert r["G_known_tokens"] < 0.02 and r["p_known"] > 0.01
    # with a real positional vocabulary the known-token gain is positive
    tr2, te2 = split_docs(make_corpus(44, positional_vocab=0.6, n_paras=300))
    r2 = ex.h8_in_vocabulary(tr2, te2, n_perm=300)
    assert r2["G_known_tokens"] > 0.05 and r2["p_known"] < 0.01
