"""Series 11 (registration R15): replicas of P4b / P4b-S, interval methods, coverage generator, nested-LOO H12,
calibration status rule, H5-H7 folio-stratified tests and the gate. Synthetic data only (no VMS statistics)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from analysis import collocations as co
from analysis import h12_affix_models as h12
from analysis import p4b_reset as p4b
from analysis import s11_calibration as K
from analysis import s11_coverage as COV
from analysis import s11_h12 as H
from analysis import s11_h5 as E
from analysis import s11_p4b as S
from analysis.corpus import UNK, Corpus, Line
from analysis.stats import rng_for
from tests.synthetic import make_corpus, split_docs

ALPH = list("abcdefghiklmnoprstuy")


def _corpus(rows, name, doc_size=20, para_every=0) -> Corpus:
    lines = []
    for j, t in enumerate(rows):
        pid = j // para_every if para_every else 0
        start = (j % para_every == 0) if para_every else j == 0
        lines.append(Line(corpus=name, doc=f"f{j // doc_size + 1}r", line_id=f"{name}.{j}", tokens=tuple(t),
                          para_id=pid, para_start=start, para_end=False))
    return Corpus(name, lines)


def _reset_text(seed=0, n_lines=800):
    """Inside lines the next word starts with the glyph that ended the previous word; across lines nothing."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n_lines):
        row, prev = [], None
        for _ in range(int(rng.integers(4, 8))):
            w = "".join(rng.choice(ALPH, size=int(rng.integers(2, 6))))
            if prev is not None and rng.random() < 0.7:
                w = prev[-1] + w[1:]
            row.append(w)
            prev = w
        rows.append(row)
    return _corpus(rows, "RST")


# ----------------------------------------------------------------------------------------------------------------
# replicas
# ----------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("shuffle", ["line", "strat"])
def test_run_reproduces_p4b_exactly(shuffle):
    c = _reset_text(1, 400)
    old = p4b.run(c, "folio", B=60, n_half=40, b_inner=8, unit="T", shuffle=shuffle)
    new = S.run(c, "folio", B=60, n_half=40, b_inner=8, unit="T", shuffle=shuffle)
    assert old["evaluated"] and new["evaluated"]
    assert S.compare_to_stored(new, old, 0.0) == []
    assert len(new["reps"]["delta"]) == new["n_half_used"]


def test_run_masked_reproduces_collocations_exactly():
    c = _reset_text(2, 400)
    pf = p4b.PairFrame(c, "folio", 2)
    rng = np.random.default_rng(5)
    kw = rng.random(pf.w_left.size) > 0.2
    ka = np.ones(pf.a_left.size, dtype=bool)
    old = co.run_masked(pf, kw, ka, rng_for("t-mask"), B=50, n_half=30, b_inner=6)
    new = S.run_masked(pf, kw, ka, rng_for("t-mask"), B=50, n_half=30, b_inner=6)
    assert S.compare_to_stored(new, old, 0.0) == []


def test_compare_detects_mismatch():
    c = _reset_text(3, 300)
    a = S.run(c, "folio", B=30, n_half=20, b_inner=5, unit="A")
    b = dict(a, delta=a["delta"] + 1e-9)
    assert S.compare_to_stored(b, a, 1e-12) == ["delta"]


# ----------------------------------------------------------------------------------------------------------------
# interval methods
# ----------------------------------------------------------------------------------------------------------------
def test_interval_methods_on_known_replicates():
    reps = np.linspace(1.0, 3.0, 401)          # median 2, q2.5 = 1.05, q97.5 = 2.95
    theta = 1.5
    q = S.interval(theta, reps, "Q")
    assert q == pytest.approx((1.05, 2.95))
    assert S.interval(theta, reps, "P") == pytest.approx((1.5 - 0.95, 1.5 + 0.95))
    assert S.interval(theta, reps, "B") == pytest.approx((1.5 - 0.95, 1.5 + 0.95))
    lo, hi = S.interval(theta, reps, "N")
    assert hi - theta == pytest.approx(theta - lo)
    assert S.interval(theta, reps, "BC") == pytest.approx((1.0 - 0.95, 1.0 + 0.95))
    skew = np.concatenate([np.full(300, 0.0), np.linspace(0, 10, 101)])
    p, b = S.interval(0.0, skew, "P"), S.interval(0.0, skew, "B")
    assert p[1] > 5 and b[0] < -5                       # reflection moves the long tail to the other side


def test_interval_infinite_rho():
    reps = [0.1] * 150 + [math.inf] * 50
    assert S.interval(0.2, reps, "Q")[1] == math.inf
    assert S.interval(0.2, reps, "P")[1] == math.inf
    assert S.interval(0.2, reps, "N") == (-math.inf, math.inf)
    assert S.interval(0.2, [math.inf] * 200, "BC") == (-math.inf, math.inf)
    assert S.interval(math.inf, reps, "P") == (-math.inf, math.inf)


def test_decide_with_q_matches_stored_criterion():
    c = _reset_text(4, 500)
    r = S.run(c, "folio", B=100, n_half=60, b_inner=10, unit="D")
    d = S.decide(r, "Q")
    assert d["reset"] == r["reset"] and d["crit_rho"] == r["crit_rho"]
    assert set(d["bounds"]) == set(S.QUANTITIES)


# ----------------------------------------------------------------------------------------------------------------
# coverage generator
# ----------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def gen_and_template():
    c = make_corpus(11, n_paras=120)
    tr, te = split_docs(c)
    return COV.Generator(tr), te


def test_generator_keeps_structure(gen_and_template):
    gen, te = gen_and_template
    g = gen.generate(te, 1.0, 0.0, np.random.default_rng(0), "G")
    assert len(g.lines) == len(te.lines)
    for a, b in zip(g.lines, te.lines):
        assert len(a.tokens) == len(b.tokens)
        assert [t == UNK for t in a.tokens] == [t == UNK for t in b.tokens]
        assert (a.doc, a.para_id, a.para_start) == (b.doc, b.para_id, b.para_start)
    assert np.all(np.abs(gen.S) <= COV.S_CLIP)


def test_generator_dependence_follows_lambdas(gen_and_template):
    gen, te = gen_and_template
    big = COV.replicate_template(te, 6)
    r0 = S.run(gen.generate(big, 0.0, 0.0, np.random.default_rng(1), "Z"), "folio", B=40, unit="Z", point_only=True)
    r1 = S.run(gen.generate(big, 3.0, 0.0, np.random.default_rng(2), "R"), "folio", B=40, unit="R", point_only=True)
    r2 = S.run(gen.generate(big, 3.0, 3.0, np.random.default_rng(3), "N"), "folio", B=40, unit="N", point_only=True)
    assert abs(r0["adj_w"]) < 0.02 and abs(r0["adj_a"]) < 0.05
    assert r1["adj_w"] > 0.05 and r1["adj_a"] < 0.5 * r1["adj_w"]
    assert r2["adj_a"] > 0.5 * r2["adj_w"]


def test_small_template_and_replicate():
    c = make_corpus(12, n_paras=60)
    s = COV.small_template(c)
    folios = []
    for ln in c.lines:
        if ln.folio not in folios:
            folios.append(ln.folio)
    assert {ln.folio for ln in s.lines} == {f for i, f in enumerate(folios) if i % 5 == 0}
    rep = COV.replicate_template(s, 3)
    assert len(rep.lines) == 3 * len(s.lines)
    assert len({ln.doc for ln in rep.lines}) == 3 * len({ln.doc for ln in s.lines})


def test_select_method_rule():
    def cell(cov_w, cov_r, margin):
        return {"methods": {m: {"one_sided_adj_w_lower": cov_w[m], "one_sided_rho_upper": cov_r[m],
                                "mean_rho_upper_margin": margin[m]} for m in S.METHODS}}
    good = {m: 0.97 for m in S.METHODS}
    bad_q = dict(good, Q=0.90)
    margin = {"Q": 0.1, "P": 0.3, "B": 0.25, "N": 0.4, "BC": 0.2}
    sel = COV.select_method({"a": cell(good, bad_q, margin)})
    assert sel["M_star"] == "BC" and "Q" not in sel["admissible"] and sel["interval_status"] == "SKALIBROWANY"
    none = COV.select_method({"a": cell(dict({m: 0.9 for m in S.METHODS}, P=0.94), dict(bad_q, P=0.93), margin)})
    assert none["interval_status"] == "NIESKALIBROWANY" and none["M_star"] == "P"


# ----------------------------------------------------------------------------------------------------------------
# nested-LOO H12
# ----------------------------------------------------------------------------------------------------------------
def _h12_corpora():
    c = make_corpus(21, n_paras=200)
    return split_docs(c)


def test_em_on_features_equals_transform_model():
    tr, _ = _h12_corpora()
    col = h12.collect(tr, "F")
    base = h12.InteriorModel(col["int_even"])
    tm = h12.TransformModel(base, "F").fit(col["edge"])
    p0, add, sub, g = h12.TransformModel(base, "F")._features(col["edge"])
    lam, pi, rho = H._em(p0, add, sub, g, len(base.alphabet))
    assert np.array_equal(H._probs(lam, pi, rho, p0, add, sub, g), tm.probs(col["edge"]))


def test_nested_run_reproduces_original_and_differs_only_in_b():
    tr, te = _h12_corpora()
    old = h12.run(tr, te, "L", n_boot=200)
    new = H.run(tr, te, "L", n_boot=200)
    assert new["original"]["dLL"] == old["dLL"] and new["original"]["dLL_ci"] == old["dLL_ci"]
    assert new["original"]["p"] == old["p"] and new["b_both"] == old["b_both"] and new["b_voc"] == old["b_voc"]
    assert new["folds"]["k_folds"] == min(10, len(set(h12.collect(tr, "L")["group"])))
    assert sum(new["folds"]["fold_sizes"]) == new["n_train_edge"]
    assert len(new["tokens"]["d_nested"]) == new["n_test_edge"]


def test_oof_backoff_does_not_see_its_block():
    tr, _ = _h12_corpora()
    col = h12.collect(tr, "F")
    base = h12.InteriorModel(col["int_even"])
    oof, info = H.oof_backoff(base, "F", col["edge"], col["group"])
    fold, k = H.fold_of(col["group"])
    tm = h12.TransformModel(base, "F")
    p0, add, sub, g = tm._features(col["edge"])
    held = fold == 0
    lam, pi, rho = H._em(p0[~held], add[~held], sub[~held], g[~held], len(base.alphabet))
    assert np.allclose(oof[held], H._probs(lam, pi, rho, p0[held], add[held], sub[held], g[held]), rtol=0, atol=0)
    assert info["k_folds"] == k


def test_fold_of_rule():
    f, k = H.fold_of(["b", "a", "c", "a", "d"], 3)
    assert k == 3 and list(f) == [1, 0, 2, 0, 0]
    with pytest.raises(ValueError):
        H.fold_of(["a", "a"], 10)


def test_paired_contrast_sign():
    ra = {"tokens": {"line_id": ["x1", "x2", "x3", "x4"], "group": ["p1", "p1", "p2", "p2"],
                     "d_nested": [0.5, 0.6, 0.4, 0.5]}}
    rz = {"tokens": {"line_id": ["x1", "x2", "x3", "x5"], "d_nested": [0.0, 0.1, 0.0, 9.0]}}
    d = H.paired_contrast(ra, rz, "page", 200, np.random.default_rng(0))
    assert d["n_paired"] == 3 and d["D"] == pytest.approx((0.5 + 0.5 + 0.4) / 3)
    assert d["D_ci"][0] > 0 and d["p"] < 0.01


# ----------------------------------------------------------------------------------------------------------------
# calibration status
# ----------------------------------------------------------------------------------------------------------------
def test_clopper_pearson_and_status():
    lo, hi = K.clopper_pearson(5, 50)
    assert lo == pytest.approx(0.0333, abs=1e-3) and hi == pytest.approx(0.2181, abs=1e-3)
    assert K.status(40, 1000, 0.05)["status"] == "POTWIERDZONA"
    s80 = K.status(80, 1000, 0.05)                      # CP [0.064, 0.099]: within 2 alpha, but above alpha
    assert s80["status"] == "POTWIERDZONA" and s80["rate_significantly_above_alpha"]
    assert K.status(120, 1000, 0.05)["status"] == "LIBERALNA"
    assert K.status(14, 1000, 0.01)["status"] == "NIEROZSTRZYGNIĘTA"
    assert K.status(0, 1000, 0.01)["status"] == "POTWIERDZONA"
    assert K.worst("POTWIERDZONA", "LIBERALNA", "NIEROZSTRZYGNIĘTA") == "LIBERALNA"


def test_summarise_p_counts_undefined():
    s = K.summarise_p([0.001, 0.2, None, 0.04], 4)
    assert s["n_undefined"] == 1 and s["levels"]["0.05"]["k"] == 2 and s["levels"]["0.01"]["k"] == 1


# ----------------------------------------------------------------------------------------------------------------
# H5-H7 robustness
# ----------------------------------------------------------------------------------------------------------------
def _h5_text(effect: bool, seed=0):
    rng = np.random.default_rng(seed)
    vocab = ["".join(rng.choice(ALPH, size=4)) for _ in range(40)]
    rows = []
    for j in range(900):
        row = [vocab[int(rng.integers(0, 40))] for _ in range(5)]
        p_hit_edge = 0.8 if effect else 0.2
        if rng.random() < 0.5:
            row[0] = "y" + (vocab[int(rng.integers(0, 40))] if rng.random() < p_hit_edge
                            else "".join(rng.choice(ALPH, size=4)))
        if rng.random() < 0.5:
            row[2] = "y" + (vocab[int(rng.integers(0, 40))] if rng.random() < 0.2 else "".join(rng.choice(ALPH, size=4)))
        rows.append(row)
    return _corpus(rows, "H5T", doc_size=30, para_every=10), frozenset(vocab)


def test_h5_stratified_effect_and_null():
    c, v = _h5_text(True)
    r = E.analyse(c, v, "H5a", n_perm=300, n_boot=200)
    assert r["RR"] > 3 and r["E1_p_strat"] < 0.01 and r["E2_RR_ci"][0] > 1.5
    c0, v0 = _h5_text(False, 1)
    r0 = E.analyse(c0, v0, "H5a", n_perm=300, n_boot=200)
    assert r0["E1_p_strat"] > 0.01 and r0["E2_RR_ci"][0] < 1 < r0["E2_RR_ci"][1] < 1.5


def test_h5_spec_matches_series1_compare():
    from analysis import h5_prefixation as h5
    c, v = _h5_text(True, 2)
    r = E.analyse(c, v, "H5a", n_perm=50, n_boot=50)
    o = h5.h5(c, v, "y")
    assert r["RR"] == pytest.approx(o["RR"]) and r["p_fisher"] == o["p"] and r["n_A"] == o["n_A"]


# ----------------------------------------------------------------------------------------------------------------
# gate
# ----------------------------------------------------------------------------------------------------------------
def test_gate_registration_precedes_code():
    from analysis import run_series11 as R11
    g = R11.check_gate()
    assert g["registration_commit"] != g["code_commit"]


def test_compare_ignores_fields_absent_from_stored_view():
    c = _reset_text(5, 300)
    a = S.run(c, "folio", B=30, n_half=20, b_inner=5, unit="V")
    view = {k: a[k] for k in ("evaluated", "adj_w", "delta", "rho", "rho_ci", "reset")}
    assert S.compare_to_stored(a, view, 0.0) == []
    assert S.compare_to_stored(a, dict(view, rho=a["rho"] + 1.0), 0.0) == ["rho"]


def test_fast_transform_model_is_bit_identical():
    tr, te = _h12_corpora()
    for edge in ("F", "L"):
        col = h12.collect(tr, edge)
        base = h12.InteriorModel(col["int_even"])
        slow = h12.TransformModel(base, edge).fit(col["edge"])
        fast = H.FastTransformModel(base, edge).fit(col["edge"])
        assert np.array_equal(slow.probs(col["int_odd"]), fast.probs(col["int_odd"]))
        assert all(slow._sub_cache[k] == fast._sub_cache[k] for k in slow._sub_cache)
    words = ["ab", "b", "abc"]
    base = h12.InteriorModel(["ab", "ba", "abc", "c"])
    assert np.array_equal(H.batch_base_prob(base, words), np.array([base.prob(w) for w in words]))
