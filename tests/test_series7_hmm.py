"""Series 7, part B: unit tests and synthetic control tests of methods/hmm_structure.py."""
from __future__ import annotations

import itertools
import math

import numpy as np
import pytest
from sklearn.metrics import adjusted_rand_score

from analysis.corpus import UNK, lines_from_token_lists
from methods import hmm_structure as H


def _corpus(paragraphs, name="syn"):
    return lines_from_token_lists(name, paragraphs, doc="d0")


def _random_params(model: H.ClassHMM, seq: H.SeqData, rng):
    p = model.init_random(seq, rng)
    # perturb so that transitions are far from uniform
    A = rng.dirichlet(np.ones(model.K), size=p.A.shape[:2])
    if model.variant == "B1ind":
        A = np.repeat(A[:, :1, :], model.K, axis=1)
    pi = rng.dirichlet(np.ones(model.K), size=p.pi.shape[0])
    return H.Params(pi, A, p.logB, model.variant, model.K)


def _brute_force(model: H.ClassHMM, seq: H.SeqData, params: H.Params) -> float:
    """Sum over every class path of the joint probability (one sequence)."""
    type_ids = model.vocab.type_ids(seq.words)
    bigram = model.vocab.bigram_matrix()
    tl = np.asarray(bigram @ params.logB.T)
    init_id, mat_id, *_ = H.structure(model.variant, seq)
    a0, a1 = int(seq.seq_start[0]), int(seq.seq_end[0])
    total = 0.0
    for path in itertools.product(range(model.K), repeat=a1 - a0):
        lp = math.log(params.pi[init_id[a0], path[0]])
        for i, t in enumerate(range(a0, a1)):
            if i > 0:
                lp += math.log(params.A[mat_id[t], path[i - 1], path[i]])
            if type_ids[t] >= 0:
                lp += tl[type_ids[t], path[i]]
        total += math.exp(lp)
    return math.log(total)


@pytest.mark.parametrize("variant", ["B0", "B1", "B1ind", "B2s"])
def test_forward_matches_brute_force(variant):
    rng = np.random.default_rng(1)
    para = [[["ab", "ba", UNK, "abc"], ["c", "ab"]]]
    seq = H.corpus_to_seqs(_corpus(para), group_of=(lambda ln: "g1") if variant == "B2s" else None,
                           group_names=["g0", "g1"] if variant == "B2s" else None)
    vocab = H.Vocab(seq.words)
    m = H.ClassHMM(variant, 2, vocab)
    params = _random_params(m, seq, rng)
    got = float(m.seq_loglik(seq, params)[0])
    assert got == pytest.approx(_brute_force(m, seq, params), abs=1e-9)


def test_positions():
    seq = H.corpus_to_seqs(_corpus([[["a", "b", "c"], ["d"], ["e", "f"]], [["g", "h"]]]))
    assert [H.POS_NAMES[p] for p in seq.pos] == ["P", "M", "L", "F", "F", "L", "P", "L"]
    assert seq.seq_start.tolist() == [0, 6] and seq.seq_end.tolist() == [6, 8]


def _synthetic_two_class(rng, n_par=150, alternate=True):
    """Class 0 words over {a,b,c}, class 1 over {x,y,z}; classes alternate inside lines when `alternate`."""
    def word(c):
        al = "abc" if c == 0 else "xyz"
        return "".join(rng.choice(list(al), size=rng.integers(1, 4)))
    paras = []
    for _ in range(n_par):
        lines = []
        for _l in range(rng.integers(2, 5)):
            c = int(rng.integers(2))
            toks = []
            for _t in range(rng.integers(3, 8)):
                toks.append(word(c))
                c = 1 - c if alternate else int(rng.integers(2))
            lines.append(toks)
        paras.append(lines)
    return paras


def test_em_monotone_and_class_recovery():
    rng = np.random.default_rng(2)
    seq = H.corpus_to_seqs(_corpus(_synthetic_two_class(rng)))
    vocab = H.Vocab(seq.words)
    m = H.ClassHMM("B1", 2, vocab)
    m.fit(seq, m.init_random(seq, np.random.default_rng(3)))
    tr = np.array(m.trace)
    assert np.all(np.diff(tr) >= -1e-6 * np.abs(tr[:-1]))
    cls = m.type_classes(seq, min_count=3)
    truth = [0 if w[0] in "abc" else 1 for w in cls]
    assert adjusted_rand_score(truth, list(cls.values())) == pytest.approx(1.0)


def test_synthetic_dependency_detected_and_absent():
    """Synthetic control: alternating classes -> B1 beats B1ind on held-out data; independent classes -> no gain."""
    for alternate, expect_gain in ((True, True), (False, False)):
        rng = np.random.default_rng(4)
        train = H.corpus_to_seqs(_corpus(_synthetic_two_class(rng, alternate=alternate)))
        test = H.corpus_to_seqs(_corpus(_synthetic_two_class(rng, alternate=alternate), name="t"))
        vocab = H.Vocab(train.words)
        b1, _ = H.fit_best("B1", 2, train, vocab, [np.random.default_rng(5)])
        ind, _ = H.fit_best("B1ind", 2, train, vocab, [np.random.default_rng(6)], [H.init_from_b1("B1ind", b1, train)])
        n = test.n_obs()
        d = H.bits_per_token(ind.seq_loglik(test).sum(), n) - H.bits_per_token(b1.seq_loglik(test).sum(), n)
        if expect_gain:
            assert d > 0.5
        else:
            assert abs(d) < 0.02


def test_monoalphabetic_invariance():
    rng = np.random.default_rng(7)
    paras = _synthetic_two_class(rng, n_par=60)
    perm = dict(zip("abcxyz", "qrstuv"))
    paras2 = [[["".join(perm[c] for c in w) for w in ln] for ln in p] for p in paras]
    out = []
    for ps in (paras, paras2):
        seq = H.corpus_to_seqs(_corpus(ps))
        vocab = H.Vocab(seq.words)
        m = H.ClassHMM("B1", 3, vocab)
        m.fit(seq, m.init_random(seq, np.random.default_rng(8)))
        out.append(m.seq_loglik(seq).sum())
    assert out[0] == pytest.approx(out[1], abs=1e-6)


def test_init_from_b1_shapes():
    rng = np.random.default_rng(9)
    paras = _synthetic_two_class(rng, n_par=30)
    seq = H.corpus_to_seqs(_corpus(paras), group_of=lambda ln: "A" if ln.para_id % 2 else "B", group_names=["A", "B"])
    vocab = H.Vocab(seq.words)
    b1 = H.ClassHMM("B1", 2, vocab)
    b1.fit(seq, b1.init_random(seq, rng))
    for v in ("B0", "B1ind", "B2s"):
        p = H.init_from_b1(v, b1, seq)
        m = H.ClassHMM(v, 2, vocab)
        m.fit(seq, p)
        assert np.isfinite(m.trace[-1])
    with pytest.raises(ValueError):
        H.ClassHMM("M0", 2, vocab)
