"""Series 12 (registration R16): two-axis calibration status, criterion C, heterogeneous generator, full blocked-CV H12,
interval-coverage simulators, paired contrast with sign-flip randomisation, gate. Synthetic data only."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import h12_affix_models as h12
from analysis import s11_p4b as S
from analysis import s12_calibration as K2
from analysis import s12_core as C12
from analysis import s12_cv_h12 as CV
from analysis import s12_exclusion as EX
from analysis import s12_generators as G
from tests.synthetic import make_corpus, split_docs
from tests.test_series11 import _reset_text


def test_axes_categories_at_n1000():
    st = {a: [C12.axes(k, 1000, a) for k in range(0, 200)] for a in (0.01, 0.05)}
    z = st[0.05][70]                          # CP about [0.055, 0.088]
    assert z["nominal_axis"] == "NADWYŻKA NAD α WYKRYTA" and z["tolerance_axis"] == "SPEŁNIONA"
    assert z["strength"] == "OGRANICZONA"
    assert st[0.05][40]["strength"] == "ZWALIDOWANA"
    assert st[0.01][14]["strength"] == "NIEROZSTRZYGNIĘTA"
    assert st[0.01][25]["strength"] == "NIEWYSTARCZAJĄCA" and st[0.01][25]["tolerance_axis"] == "NIEROZSTRZYGNIĘTA"
    assert st[0.01][60]["tolerance_axis"] == "PRZEKROCZONA"
    assert C12.worst_strength("ZWALIDOWANA", "OGRANICZONA") == "OGRANICZONA"


def test_criterion_c_uses_joint_replicates():
    c = _reset_text(7, 500)
    r = S.run(c, "folio", B=100, n_half=60, b_inner=10, unit="C")
    d = C12.decide(r, "N")
    assert d["C"] == pytest.approx(r["adj_a"] - 0.5 * r["adj_w"])
    reps = np.asarray(r["reps"]["adj_a"]) - 0.5 * np.asarray(r["reps"]["adj_w"])
    assert d["bounds"]["C"] == list(S.interval(d["C"], reps, "N"))
    assert d["reset_C"] == bool(d["c1"] and d["c2"] and d["bounds"]["C"][1] < 0)
    assert d["reset_R72"] == S.decide(r, "N")["reset"]


def test_het_generator_structure_and_phrases():
    c = make_corpus(31, n_paras=120)
    tr, te = split_docs(c)
    g = G.HetGenerator(tr, phrases=True)
    out = g.generate(te, 1.0, 0.0, np.random.default_rng(0), "H")
    assert [len(a.tokens) for a in out.lines] == [len(b.tokens) for b in te.lines]
    assert len(g.phrases) == min(G.N_PHRASES, len(g.phrases))
    planted = sum(1 for ln in out.lines if len(ln.tokens) >= 4 and (ln.tokens[1], ln.tokens[2]) in set(g.phrases))
    assert planted > 0


def test_cv_original_path_equals_h12_run():
    c = make_corpus(41, n_paras=200)
    tr, te = split_docs(c)
    old = h12.run(tr, te, "F", n_boot=200)
    new = CV.run(tr, te, "F", n_boot=200)
    assert new["original"]["dLL"] == old["dLL"] and list(new["original"]["dLL_ci"]) == list(old["dLL_ci"])
    assert new["b_both"] == old["b_both"] and new["b_voc"] == old["b_voc"]
    assert new["b_voc_cv"] in h12.B_GRID and new["b_both_cv"] in h12.B_GRID
    assert new["cv"]["n_scored"] == new["n_train_edge"]


def test_exclusion_rr_and_ll_small():
    des = {"n_A_f": np.full(60, 8), "n_B_f": np.full(60, 20), "rate_B": 0.2, "n_folios": 60}
    old = EX.R_SIM
    EX.R_SIM = 60
    try:
        r = EX.rr_sim(des, 1.5, 0.0)
        assert r["false_exclusion"]["n"] == 60 and 0 <= r["upper"]["rate"] <= 1
        rng = np.random.default_rng(1)
        tok = {"d_nested": list(rng.normal(0.1, 1, 600)), "group": [f"p{i // 20}" for i in range(600)]}
        ll = EX.ll_sim(EX.ll_design(tok), 0.188, "T", 0.188)
        assert "false_exclusion" in ll and ll["two_sided"]["n"] == 60
    finally:
        EX.R_SIM = old
    a, b = EX.rr_params(0.2, 1.5, 0.5)
    assert a > b


def test_d_stats_sign_flip_and_unique_ids():
    rng = np.random.default_rng(3)
    diff = rng.normal(0.5, 0.1, 400)
    grp = np.array([f"p{i // 10}" for i in range(400)], dtype=object)
    s = K2.d_stats(diff, grp, 200, 500, np.random.default_rng(1), np.random.default_rng(2))
    assert s["p_rand"] < 0.01 and s["D_ci"][0] > 0
    s0 = K2.d_stats(diff - diff.mean(), grp, 200, 500, np.random.default_rng(1), np.random.default_rng(2))
    assert s0["p_rand"] > 0.05
    with pytest.raises(RuntimeError):
        K2.unique_ids(["a", "b", "a"], "x")


def test_gate_registration_precedes_code():
    from analysis import run_series12 as R12
    g = R12.check_gate()
    assert g["registration_commit"] != g["code_commit"]
