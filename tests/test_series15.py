"""Series 15 (R19): unit tests for the text-free plant mask, the structure-preserving null and the controls."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import s14_imagetext as X
from analysis import s15_imagetext as Y


def _toy(n=48, seed=0):
    rng = np.random.default_rng(seed)
    lang = np.array(["A"] * (n // 2) + ["B"] * (n // 2), dtype=object)
    hand = np.array(["1"] * (n // 2) + ["2"] * (n // 2), dtype=object)
    quire = np.array([f"Q{(i // 6) % 8}" for i in range(n)], dtype=object)
    img = X._l2(rng.normal(size=(n, 24)))
    h0 = {"docs": [f"p{i}" for i in range(n)], "crop": img, "full": img, "lang": lang, "hand": hand,
          "quire": quire, "folio_idx": np.arange(n),
          "strata": np.array([f"{a}/{b}" for a, b in zip(lang, hand)], dtype=object)}
    return h0, img, rng


def _h(n=48, seed=0):
    h0, img, rng = _toy(n, seed)
    return Y.subset(h0, h0["docs"], {"P": img, "B": img, "F": img}), rng


def test_blocks_are_quire_language_hand_in_folio_order():
    h, _ = _h()
    for g in Y.blocks(h):
        assert len({h["block"][k] for k in g}) == 1
        assert list(h["folio_idx"][g]) == sorted(h["folio_idx"][g])
    rep = Y.block_report(h)
    assert sum(rep["sizes"].values()) == len(h["docs"])


def test_cyclic_shift_null_keeps_blocks_and_order_structure():
    h, _ = _h()
    t = Y.Tester(h, h["P"], "CS")
    for s in range(20):
        p = t.perm(np.random.default_rng(s))
        assert sorted(p) == list(range(len(p)))
        assert np.all(h["block"][p] == h["block"])
        for g in Y.blocks(h):
            if len(g) >= 3:
                seq = list(p[g])
                pos = [list(g).index(x) for x in seq]
                diffs = {(b - a) % len(g) for a, b in zip(pos, pos[1:])}
                assert diffs <= {1, len(g) - 1} and len(diffs) == 1


def test_q_and_s14_nulls():
    h, _ = _h()
    tq = Y.Tester(h, h["P"], "Q")
    p = tq.perm(np.random.default_rng(3))
    assert np.all(h["block"][p] == h["block"])
    ts = Y.Tester(h, h["P"], "S14")
    p = ts.perm(np.random.default_rng(3))
    assert np.all(h["strata"][p] == h["strata"])
    with pytest.raises(ValueError):
        Y.Tester(h, h["P"], "XX")


def test_detects_planted_signal_under_cs():
    h, rng = _h(96, 1)
    t = Y.Tester(h, h["P"], "CS")
    r = t.test(h["P"] @ h["P"].T, 400, "t15a")
    assert r["p_A"] < 0.01 and r["p_B"] < 0.01


def test_k1_shuffles_inside_blocks_only():
    h, _ = _h()
    pages = {d: [f"{d}_{k}" for k in range(3 + i % 4)] for i, d in enumerate(h["docs"])}
    out = Y.k1_pages(pages, h, np.random.default_rng(0))
    for g in Y.blocks(h):
        ds = [h["docs"][k] for k in g]
        assert sorted(w for d in ds for w in out[d]) == sorted(w for d in ds for w in pages[d])
        assert all(len(out[d]) == len(pages[d]) for d in ds)


def test_kss_model_and_vectors():
    h, _ = _h()
    m = Y.kss_model(h, h["P"])
    assert -1 < m["phi"] < 1 and m["comp"].shape == (Y.KSS_DIM, h["P"].shape[1])
    V = Y.kss_vectors(h, m, np.random.default_rng(0))
    assert V.shape == h["P"].shape and np.allclose(np.linalg.norm(V, axis=1), 1.0)


def test_k3_variants_insert_tokens():
    h, _ = _h()
    pages = {d: ["a", "b", "c"] for d in h["docs"]}
    table = [("a", "b", "sub", 1)]
    for v in Y.K3_VARIANTS:
        out, ncq = Y.k3_pages(pages, h, h["P"], v, table, np.random.default_rng(5))
        added = sum(len(out[d]) - 3 for d in h["docs"])
        m = 1 if v == "EXACT1" else 2
        if v == "PARTIAL2":
            assert 0 < added < m * len(h["docs"])
        else:
            assert added == m * len(h["docs"])
        assert 0 <= ncq <= Y.K3_K
    with pytest.raises(ValueError):
        Y.k3_pages(pages, h, h["P"], "BAD", table, np.random.default_rng(5))


def test_mask_on_synthetic_page():
    from illustration_analysis import s15_mask as M
    img = np.zeros((1024, 760, 3), np.uint8)
    img[40:990, 40:720] = (220, 205, 170)                       # parchment leaf on a dark background
    img[300:700, 300:420] = (60, 140, 60)                       # green paint (plant)
    img[700:720, 355:365] = (70, 55, 40)                        # ink stem touching the paint
    for y in range(120, 260, 30):                               # script lines far from the plant
        img[y:y + 6, 120:640:12] = (70, 55, 40)
    m = M.plant_mask(img)
    assert m["plant"][500, 350] and not m["plant"][122, 120]
    assert m["text"][122:128, 120:640].any()
    p = M.render_p(img, m)
    b = M.render_b(img, m)
    assert p.shape == (M.SIZE, M.SIZE, 3) and b.shape == (M.SIZE, M.SIZE, 3)
    with pytest.raises(ValueError):
        M.plant_mask(np.zeros((500, 300, 3), np.uint8))


def test_gate_registration_before_code():
    from analysis import run_series15 as R
    g = R.check_gate()
    assert g["registration_commit"] != g["code_commit"]
