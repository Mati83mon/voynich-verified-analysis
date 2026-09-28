import numpy as np

from analysis.stats import debiased_mi, holm, mutual_information, perm_p, rng_for


def test_perm_p_bounds():
    null = np.arange(99)
    assert perm_p(1000, null) == 1 / 100
    assert perm_p(-1, null) == 1.0


def test_holm_monotone_and_capped():
    adj = holm({"a": 0.001, "b": 0.01, "c": 0.04})
    assert adj["a"] == 0.003 and abs(adj["b"] - 0.02) < 1e-12 and abs(adj["c"] - 0.04) < 1e-12
    assert holm({"a": 0.6, "b": 0.7})["b"] == 1.0


def test_mi_detects_dependence_and_not_independence():
    rng = rng_for("test-mi")
    x = rng.integers(0, 5, 5000)
    y_dep = (x + (rng.random(5000) < 0.2) * rng.integers(0, 5, 5000)) % 5
    y_ind = rng.integers(0, 5, 5000)
    assert mutual_information(x, y_dep) > 0.5
    d, raw, bias = debiased_mi(x, y_ind, rng, n_shuffle=50)
    assert abs(d) < 0.005 and bias > 0
    d2, _, _ = debiased_mi(x, y_dep, rng, n_shuffle=50)
    assert d2 > 0.5


def test_rng_is_deterministic_per_name():
    assert rng_for("x").integers(0, 10**9) == rng_for("x").integers(0, 10**9)
    assert rng_for("x").integers(0, 10**9) != rng_for("y").integers(0, 10**9)
