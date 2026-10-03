"""Series 7: controls (corpora_s7) and the part-B pipeline helpers (structure_eval)."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from analysis.corpus import UNK, lines_from_token_lists
from controls import corpora_s7 as CS
from methods import hmm_structure as H
from methods import structure_eval as SE


def _corpus(n_par=40, seed=0):
    rng = np.random.default_rng(seed)
    paras = [[[("".join(rng.choice(list("abc"), size=3))) for _ in range(5)] for _ in range(3)] for _ in range(n_par)]
    return lines_from_token_lists("c", paras, doc="d")


def test_truncate_whole_paragraphs():
    c = _corpus()
    t = CS.truncate(c, 100, "t")
    assert t.n_tokens() >= 100 and t.n_tokens() - 100 < 15
    assert len({ln.para_id for ln in t.lines}) == int(np.ceil(100 / 15))


def test_pseudo_groups_contiguous_and_proportional():
    c = CS.assign_pseudo_groups(_corpus(), {"H": 0.5, "S": 0.3, "B": 0.2}, "section")
    seq = [ln.section for ln in c.lines]
    changes = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
    assert changes == 2
    share = Counter(seq)
    assert abs(share["H"] / len(seq) - 0.5) < 0.05


def test_permute_page_labels_keeps_counts():
    from dataclasses import replace
    from analysis.corpus import Corpus
    base = _corpus()
    c = Corpus("c", [replace(ln, doc=f"p{ln.para_id}", section="H" if ln.para_id % 3 else "S") for ln in base.lines])
    p = CS.permute_page_labels(c, "section", "x")
    before = Counter({ln.doc: ln.section for ln in c.lines}.values())
    after = Counter({ln.doc: ln.section for ln in p.lines}.values())
    assert before == after


def test_mono_permutation_bijective():
    m = CS.mono_permutation(list("abcdef"), "y")
    assert sorted(m.values()) == list("abcdef")
    c = CS.apply_mono(lines_from_token_lists("z", [[["ab", UNK, "fe"]]], doc="d"), m, "z2")
    assert c.lines[0].tokens[1] == UNK and len(c.lines[0].tokens[0]) == 2


def test_shuffle_lines_keeps_multiset():
    c = _corpus()
    s = CS.shuffle_lines(c, "s")
    assert all(sorted(a.tokens) == sorted(b.tokens) for a, b in zip(c.lines, s.lines))


def test_bootstrap_deltas_and_decision():
    rng = np.random.default_rng(5)
    n_seq = 50
    ll_a = rng.normal(-100, 5, n_seq)
    tl = {"ll": {"B0": ll_a - 10, "B1": ll_a, "M0": ll_a - 0.01 * rng.random(n_seq)},
          "n_obs": np.full(n_seq, 20), "units": np.array([f"p{i // 2}" for i in range(n_seq)], dtype=object)}
    d = SE.deltas_with_bootstrap(tl, "lab", which=("pos", "class"))
    assert d["deltas"]["pos"]["delta"] > 0 and d["deltas"]["pos"]["lower_gt0"]
    assert d["deltas"]["pos"]["p"] < 0.01
    fake = {"deltas": {k: {"p_holm": 0.001, "lower_gt0": True} for k in SE.DELTAS},
            "stability": {"ARI_seed_median": 0.7, "ARI_half": 0.6}}
    hits = {"NULL-SHUF-10": {"pos": 0, "dep": 2}, "BANANA-10": {"class": 1},
            "LABEL-PERM-10-section": {"sec": 0}, "LABEL-PERM-10-hand": {"hand": 0}}
    dec = SE.decide(fake, fake, hits, 0.5, {"ARI_seed_median": 0.1, "ARI_half": 0.1, "ARI_translit": 0.1})
    assert dec["deltas"]["pos"]["detected"] and not dec["deltas"]["dep"]["detected"]
    assert dec["classes_stable"] and dec["positional_roles_reportable"]


def test_ari_requires_common_types():
    with pytest.raises(ValueError):
        SE.ari({"a": 1}, {"a": 1})
    a, n = SE.ari({str(i): i % 3 for i in range(30)}, {str(i): (i + 1) % 3 for i in range(30)})
    assert a == pytest.approx(1.0) and n == 30


def test_select_k_and_stability_on_synthetic_classes():
    """Synthetic control: two word classes with alternating transitions -> K >= 2 chosen, stable classes."""
    rng = np.random.default_rng(7)

    def w(c):
        return "".join(rng.choice(list("abc" if c == 0 else "xyz"), size=int(rng.integers(1, 4))))
    paras = []
    for _ in range(200):
        lines = []
        for _l in range(3):
            c, toks = int(rng.integers(2)), []
            for _t in range(6):
                toks.append(w(c))
                c = 1 - c
            lines.append(toks)
        paras.append(lines)
    from dataclasses import replace
    from analysis.corpus import Corpus
    base = lines_from_token_lists("syn", paras, doc="d")
    c = Corpus("syn", [replace(ln, doc=f"pg{ln.para_id // 4}") for ln in base.lines])
    ks = SE.select_k(c, "page", "syn")
    assert ks["K"] >= 2
    fit = SE.fit_all(c, "page", 2, "syn", n_restarts=5)
    st = SE.stability(c, "page", 2, "syn", fit["models"]["B1"], fit["b1_all"])
    # EM restarts may stop in a poor local optimum (this is what ARI_seed measures); the best model must be exact
    assert max(st["ARI_seed_pairs"]) == pytest.approx(1.0) and st["ARI_half"] > 0.9
    cls = fit["models"]["B1"].type_classes(H.corpus_to_seqs(c, unit="page"))
    from sklearn.metrics import adjusted_rand_score
    assert adjusted_rand_score([0 if k[0] in "abc" else 1 for k in cls], list(cls.values())) == pytest.approx(1.0)
    desc = SE.describe_classes(fit["models"]["B1"], c, "page")
    assert len(desc) == 2 and all(abs(sum(d["position_share"].values()) - 1) < 1e-9 for d in desc)
    assert isinstance(H.POS_NAMES, tuple)
