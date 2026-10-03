"""Series 5 (registration R9): phrase sets, masked P4b-S and the removal decision. Synthetic texts only:
(a) a reset produced by repeated phrases inside lines (removing the phrases must kill it, random removal must not),
(b) a reset produced by glyph junctures with no repeated phrases (phrase removal must not kill it)."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import collocations as co
from analysis import p4b_reset as p4b
from analysis.corpus import Corpus, Line
from analysis.stats import rng_for

ALPH = list("abcdefghiklmnoprstu")


def _corpus(rows, name, doc_size=20) -> Corpus:
    return Corpus(name, [Line(corpus=name, doc=f"f{j // doc_size + 1}r", line_id=f"{name}.{j}", tokens=tuple(t),
                              para_id=0, para_start=j == 0, para_end=False) for j, t in enumerate(rows)])


def _rand_word(rng):
    return "".join(rng.choice(ALPH, size=int(rng.integers(2, 6))))


def phrase_text(seed=0, n_lines=1200):
    """Independent random words, plus fixed phrases inside 60 % of the lines: all within-line dependence comes from
    the phrases, line starts are random words, so the line break 'resets' a dependence that only phrases create."""
    rng = np.random.default_rng(seed)
    phrases = [("vnd", "ich", "hab"), ("an", "dem", "tag"), ("zu", "der", "zeit")]
    rows = []
    for _ in range(n_lines):
        row = [_rand_word(rng) for _ in range(int(rng.integers(4, 8)))]
        if rng.random() < 0.6:
            ph = phrases[int(rng.integers(0, len(phrases)))]
            k = int(rng.integers(1, len(row)))
            row = row[:k] + list(ph) + row[k:]
        rows.append(row)
    return _corpus(rows, "PHR")


def juncture_text(seed=1, n_lines=1500, p_copy=0.7):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n_lines):
        prev, row = None, []
        for _ in range(int(rng.integers(5, 9))):
            w = list(rng.choice(ALPH, size=int(rng.integers(2, 6))))
            if prev is not None and rng.random() < p_copy:
                w[0] = prev[-1]
            prev = "".join(w)
            row.append(prev)
        rows.append(row)
    return _corpus(rows, "JUN")


def test_run_masked_reproduces_p4b_strat():
    c = juncture_text(n_lines=400)
    pf = p4b.PairFrame(c, "folio", 2)
    allw, alla = np.ones(pf.w_left.size, bool), np.ones(pf.a_left.size, bool)
    a = co.run_masked(pf, allw, alla, rng_for("P4bS|JUN:test|2"), B=60, n_half=20, b_inner=5)
    b = p4b.run(c, "folio", B=60, n_half=20, b_inner=5, unit="JUN:test", shuffle="strat")
    for k in ("adj_w", "adj_a", "delta", "rho", "p_w", "p_delta", "reset"):
        assert a[k] == b[k], k
    assert list(a["delta_ci"]) == list(b["delta_ci"])


def test_phrase_sets_threshold_scales_with_size():
    rows = [["vnd", "ich", "hab", "x1"]] * 10 + [[f"w{j}", f"v{j}", f"u{j}"] for j in range(470)]
    ps = co.phrase_sets(_corpus(rows, "T"))
    assert ps["theta3"] == 12 and ps["N3"] == 480                 # ceil(3 * 480 / 120)
    assert ps["T"] == set()                                       # 10 occurrences < 12
    ps2 = co.phrase_sets(_corpus(rows[:10] + rows[10:110], "T2"))
    assert ps2["theta3"] == 3 and ("vnd", "ich", "hab") in ps2["T"]
    pf = p4b.PairFrame(_corpus(rows[:10] + rows[10:110], "T2"), "folio", 2)
    m = co.removal_masks(_corpus(rows[:10] + rows[10:110], "T2"), pf, ps2, "C1")
    mw, _ = co.usable_masks(pf)
    # 'vnd ich hab' and 'ich hab x1' both repeat 10 times: their joints (vnd,ich), (ich,hab), (hab,x1) in 10 lines
    assert ("ich", "hab", "x1") in ps2["T"] and int((mw & ~m["keep_w"]).sum()) == 30


def _decide(c, unit, variant):
    pf = p4b.PairFrame(c, "folio", 2)
    ps = co.phrase_sets(c)
    mw, _ = co.usable_masks(pf)
    allw, alla = np.ones(pf.w_left.size, bool), np.ones(pf.a_left.size, bool)
    full = co.run_masked(pf, allw, alla, rng_for(f"{unit}|full"), B=100, n_half=40, b_inner=8)
    m = co.removal_masks(c, pf, ps, variant)
    after = co.run_masked(pf, m["keep_w"], m["keep_a"], rng_for(f"{unit}|{variant}"), B=100, n_half=40, b_inner=8)
    share = float((mw & ~m["keep_w"]).sum() / mw.sum())
    cells = co.freq_cells(c, pf)
    draws = {k: [] for k in ("NCR", "NCF")}
    short = []
    for kind in draws:
        for i in range(30):
            kw, s = co.control_keep_w(kind, mw, m["keep_w"], cells, rng_for(f"{unit}|{kind}|{i}"))
            draws[kind].append(co.run_masked(pf, kw, alla, rng_for(f"{unit}|{kind}run|{i}"), B=100, n_half=20,
                                             b_inner=4))       # B >= 100: p = 1/101 < 0.01 makes a reset possible
            if kind == "NCF":
                short.append(s)
    ncr = co.specific(after, draws["NCR"])
    ncf = co.specific(after, draws["NCF"])
    n_rem = int((mw & ~m["keep_w"]).sum())
    ncf["assessed"] = bool(n_rem and np.mean(short) / n_rem <= co.NCF_MAX_SHORTFALL)
    return full, after, share, ncr, ncf, co.decide(full, after, share, ncr, ncf)


def test_phrase_driven_reset_is_liquidated_specifically():
    full, after, share, ncr, ncf, cls = _decide(phrase_text(), "PHR", "C1")
    assert full["reset"] and share > 0.15
    assert not after["reset"] and after["adj_w"] < 0.25 * full["adj_w"]
    assert ncr["share_draws_reset"] > 0.9                         # random removal of as many pairs keeps the reset
    assert cls == co.LIQ_SPECIFIC


def test_juncture_reset_survives_phrase_removal():
    c = juncture_text()
    full, after, share, ncr, ncf, cls = _decide(c, "JUN", "C1")
    assert full["reset"] and share < co.MIN_INFORMATIVE and cls == co.UNINFORMATIVE
    full2, after2, share2, _, _, cls2 = _decide(c, "JUN2", "C2")
    assert after2["reset"] and cls2 in (co.NO_EFFECT, co.WEAKENS, co.UNINFORMATIVE)


def test_control_masks():
    c = phrase_text(n_lines=300)
    pf = p4b.PairFrame(c, "folio", 2)
    ps = co.phrase_sets(c)
    mw, _ = co.usable_masks(pf)
    m = co.removal_masks(c, pf, ps, "C2")
    cells = co.freq_cells(c, pf)
    r = int((mw & ~m["keep_w"]).sum())
    kw, s = co.control_keep_w("NCR", mw, m["keep_w"], cells, np.random.default_rng(0))
    assert int((mw & ~kw).sum()) == r and s == 0
    kw, s = co.control_keep_w("NCF", mw, m["keep_w"], cells, np.random.default_rng(1))
    removed = mw & ~kw
    assert not np.any(removed & ~m["keep_w"])                     # never a phrase pair
    assert int(removed.sum()) + s == r
    with pytest.raises(ValueError):
        co.control_keep_w("XX", mw, m["keep_w"], cells, np.random.default_rng(2))


def test_answer_rule():
    L, W, N, U = co.LIQ_SPECIFIC, co.WEAKENS, co.NO_EFFECT, co.UNINFORMATIVE
    d = {"deu-ref-F002": {"C1": L, "C2": L}, "deu-ref-F281": {"C1": L, "C2": W}, "VMS": {"C1": U, "C2": N}}
    assert co.answer(d)["verdict"] == "POTWIERDZONA"
    d["deu-ref-F281"]["C1"] = W
    assert co.answer(d)["verdict"] == "CZĘŚCIOWO POTWIERDZONA"
    d = {"deu-ref-F002": {"C1": W, "C2": N}, "deu-ref-F281": {"C1": N, "C2": W}, "VMS": {"C1": U, "C2": N}}
    assert co.answer(d)["verdict"] == "NIEPOTWIERDZONA"
    d = {"deu-ref-F002": {"C1": L, "C2": L}, "deu-ref-F281": {"C1": L, "C2": L},
         "VMS": {"C1": U, "C2": co.LIQ_UNSPECIFIC}}
    a = co.answer(d)
    assert a["verdict"].startswith("POZA REGUŁĄ") and a["vms_reset_depends_on_frequent_bigrams"]


def test_series5_gate_requires_registration(tmp_path, monkeypatch):
    from analysis import run_series5 as rs
    reg = tmp_path / "PRE_REGISTRATIONS.md"
    reg.write_text("# SERIA 4\n")
    monkeypatch.setattr(rs, "PREREG", reg)
    with pytest.raises(RuntimeError, match="registration R9 missing"):
        rs.check_gate()
