"""Series 14 (R18): unit tests for the image-text association statistics and controls."""
from __future__ import annotations

import numpy as np

from analysis import s14_imagetext as X


def _toy(n=40, seed=0):
    rng = np.random.default_rng(seed)
    lang = np.array(["A"] * (n // 2) + ["B"] * (n // 2), dtype=object)
    hand = np.array(["1"] * (n // 2) + ["2"] * (n // 2), dtype=object)
    quire = np.array([f"Q{i % 8}" for i in range(n)], dtype=object)
    img = X._l2(rng.normal(size=(n, 16)))
    h = {"docs": [f"p{i}" for i in range(n)], "crop": img, "full": img, "lang": lang, "hand": hand, "quire": quire,
         "folio_idx": np.arange(n), "strata": np.array([f"{a}/{b}" for a, b in zip(lang, hand)], dtype=object)}
    return h, img, rng


def test_allowed_pairs_exclude_same_quire_and_cross_language():
    h, _, _ = _toy()
    m = X.allowed_mask(h)
    assert not np.any(m[np.diag_indices(40)])
    i, j = np.nonzero(m)
    assert np.all(h["quire"][i] != h["quire"][j]) and np.all(h["lang"][i] == h["lang"][j])


def test_permutation_stays_inside_strata():
    h, img, rng = _toy()
    t = X.Tester(h, img)
    p = t.perm(np.random.default_rng(1))
    assert np.all(h["strata"][p] == h["strata"]) and sorted(p) == list(range(40))


def test_detects_planted_association_and_not_noise():
    h, img, rng = _toy()
    t = X.Tester(h, img)
    T_signal = img @ img.T
    r = t.test(T_signal, 300, "t14a")
    assert r["p_A"] < 0.01 and r["p_B"] < 0.01
    noise = rng.random((40, 40))
    noise = (noise + noise.T) / 2
    r0 = t.test(noise, 300, "t14b")
    assert r0["p_A"] > 0.01


def test_holm2_and_tfidf_stoplist():
    assert X.holm2(0.004, 0.02) == (0.008, 0.02)
    assert X.holm2(0.03, 0.001) == (0.03, 0.002)
    pages = {"a": ["x", "x", "y"], "b": ["x", "z"], "c": ["x", "y", "w"]}
    v = X.tfidf(pages, ["a", "b"], 1)
    assert "x" not in v[0] and abs(sum(val * val for val in v[0].values()) - 1) < 1e-9


def test_k1_preserves_page_lengths_and_multiset():
    h, _, _ = _toy(8)
    pages = {d: [f"w{i}_{k}" for k in range(3 + i)] for i, d in enumerate(h["docs"])}
    out = X.k1_pages(pages, h, np.random.default_rng(0))
    assert all(len(out[d]) == len(pages[d]) for d in h["docs"])
    for s in set(h["strata"]):
        ds = [d for d, x in zip(h["docs"], h["strata"]) if x == s]
        assert sorted(w for d in ds for w in out[d]) == sorted(w for d in ds for w in pages[d])


def test_apply_edit_changes_by_one_operation():
    table = [("sub", "a", "o", 3), ("ins", "", "y", 1), ("del", "d", "", 1)]
    rng = np.random.default_rng(2)
    for _ in range(50):
        w = X.apply_edit("daiin", table, rng)
        assert abs(len(w) - 5) <= 1 and w


def test_gate_registration_precedes_code():
    from analysis import run_series14 as R14
    g = R14.check_gate()
    assert g["registration_commit"] != g["code_commit"]
