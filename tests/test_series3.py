"""Series 3 (registration R7): P4b reset metric and the multi-seed NULL-SHUF control.
Each statistic is shown to find a planted effect, to stay silent on shuffled / structureless input, and - the reason
for P4b - to stay calibrated on text whose lines differ in glyph inventory, where the H4 label permutation is not."""
from __future__ import annotations

import json

import numpy as np
import pytest

from analysis import h4_boundary_dependency as h4
from analysis import nullshuf50 as ns
from analysis import p4b_reset as p4b
from analysis.controls import shuffle_within_lines
from analysis.corpus import Corpus, Line
from tests.synthetic import make_corpus, split_docs


def _lines_corpus(rows, name="X", doc_of=lambda j: f"f{j // 20 + 1}r") -> Corpus:
    lines = []
    for j, toks in enumerate(rows):
        lines.append(Line(corpus=name, doc=doc_of(j), line_id=f"{name}.{j}", tokens=tuple(toks), para_id=0,
                          para_start=j == 0, para_end=False))
    return Corpus(name, lines)


def _juncture_stream(rng, n_tokens, alphabet="abcdefghiklmnoprstu", p_copy=0.7):
    toks, prev = [], None
    for _ in range(n_tokens):
        n = int(rng.integers(2, 6))
        w = list(rng.choice(list(alphabet), size=n))
        if prev is not None and rng.random() < p_copy:
            w[0] = prev[-1]
        toks.append("".join(w))
        prev = toks[-1]
    return toks


def test_p4b_detects_reset_and_not_continuous_text():
    tr, te = split_docs(make_corpus(51, juncture=True, n_paras=300))
    r = p4b.run(te, "folio", B=200, n_half=100)
    assert r["reset"] and r["adj_w"] > 0.1 and r["rho"] < 0.2
    # continuous dependence cut into lines: the line break resets nothing
    rng = np.random.default_rng(3)
    stream = _juncture_stream(rng, 6000)
    rows, i = [], 0
    while i < len(stream):
        k = int(rng.integers(4, 12))
        rows.append(stream[i:i + k])
        i += k
    c = _lines_corpus(rows, "CONT")
    rc = p4b.run(c, "folio", B=200, n_half=100)
    assert rc["adj_w"] > 0.1 and not rc["reset"] and rc["rho"] > 0.5
    # shuffled: no dependence to reset
    rs = p4b.run(shuffle_within_lines(te, np.random.default_rng(1), "s"), "folio", B=200, n_half=100)
    assert not rs["reset"] and rs["p_w"] > 0.01


def test_p4b_is_calibrated_on_heterogeneous_lines_where_h4_is_not():
    """Lines draw from different glyph inventories (script/abbreviation habits vary by line), no adjacency effect."""
    rng = np.random.default_rng(7)
    alphabets = ["abcde", "fghij", "klmno", "pqrst"]
    rows = []
    for j in range(1200):
        a = alphabets[(j // 3) % 4]
        rows.append(["".join(rng.choice(list(a), size=int(rng.integers(1, 4)))) for _ in range(int(rng.integers(4, 10)))])
    c = _lines_corpus(rows, "HET")
    old = h4.permutation_test(h4.pairs(c, "folio"), np.random.default_rng(0), 2000)
    assert old["p"] < 0.01                        # the label permutation of H4 sees a spurious "reset"
    new = p4b.run(c, "folio", B=200, n_half=100)
    assert new["p_w"] > 0.05 and abs(new["adj_w"]) < 0.02 and not new["reset"]


def test_p4b_two_glyph_filter_and_minimum():
    rows = [["a", "bc", "d", "ef", "g"] for _ in range(30)]
    c = _lines_corpus(rows, "F")
    pf2 = p4b.PairFrame(c, "folio", 2)
    x = pf2.pairs()
    assert int(x[2].sum()) == 30 * 0                # no adjacent pair of >= 2-glyph tokens inside these lines
    pf1 = p4b.PairFrame(c, "folio", 1)
    assert int(pf1.pairs()[2].sum()) == 30 * 4
    r = p4b.run(c, "folio", B=20, n_half=10)
    assert not r["evaluated"] and "across-line pairs" in r["reason"]


def test_shuffle_order_keeps_lines():
    tr, te = split_docs(make_corpus(52, n_paras=40))
    pf = p4b.PairFrame(te, "folio")
    o = pf.shuffle_order(np.random.default_rng(0))
    assert np.array_equal(pf.line_of[o], pf.line_of)
    assert sorted(o.tolist()) == list(range(len(o)))


def _edge_long_rows(rng, n_lines=900, alphabet="abcdefghiklmnop"):
    """No glyph dependence at all, but line-edge tokens are always >= 3 glyphs and inner tokens are often 1 glyph."""
    rows = []
    for _ in range(n_lines):
        k = int(rng.integers(5, 9))
        lens = [int(rng.integers(3, 6))] + [1 if rng.random() < 0.5 else int(rng.integers(2, 4)) for _ in range(k - 2)] \
            + [int(rng.integers(3, 6))]
        rows.append(["".join(rng.choice(list(alphabet), size=n)) for n in lens])
    return rows


def test_stratified_shuffle_keeps_pair_masks_and_removes_count_imbalance():
    rng = np.random.default_rng(11)
    c = _lines_corpus(_edge_long_rows(rng), "EDGE")
    pf = p4b.PairFrame(c, "folio", 2)
    o = pf.shuffle_order_strat(np.random.default_rng(0))
    assert np.array_equal(pf.line_of[o], pf.line_of) and np.array_equal(pf.ok[o], pf.ok)
    assert sorted(o.tolist()) == list(range(len(o)))
    obs = pf.pairs()
    sh = pf.pairs(o)
    assert np.array_equal(obs[2], sh[2]) and np.array_equal(obs[5], sh[5])
    imb = p4b.pair_count_imbalance(pf, np.random.default_rng(1), 50)
    assert imb["across_excess"] > 0.3                    # the plain shuffle loses usable across-line pairs
    r = p4b.run(c, "folio", B=100, n_half=20, shuffle="strat")
    assert r["shuffle"] == "strat" and not r["reset"] and r["p_w"] > 0.01
    pp = p4b.perm_p(c, "folio", 200, np.random.default_rng(2), "strat")
    assert 0 < pp["p_delta"] <= 1 and pp["n_across"] == r["n_across"]
    assert "shuffle" not in p4b.run(c, "folio", B=20, n_half=5)   # registered output unchanged


def test_e8e_marginal_adjusted_dependence():
    from analysis.exploratory_s3 import marginal_adjusted
    tr, te = split_docs(make_corpus(51, juncture=True, n_paras=300))
    r = marginal_adjusted(p4b.PairFrame(te, "folio"), np.random.default_rng(0), 300)
    assert r["adj_w_marg"] > 0.1 and r["p_w_marg"] < 0.01 and r["rho_marg"] < 0.3
    # formulaic line starts: every line begins with the same token -> no across-line dependence, plug-in bias removed
    rng = np.random.default_rng(5)
    rows = [["item"] + _juncture_stream(rng, int(rng.integers(4, 9))) for _ in range(800)]
    f = marginal_adjusted(p4b.PairFrame(_lines_corpus(rows, "FORM"), "folio"), np.random.default_rng(1), 300)
    assert f["share_top_line_initial_glyph_across"] == 1.0 and abs(f["adj_a_marg"]) < 1e-9 and f["adj_w_marg"] > 0.1
    # shuffled inside lines: the adjacency effect is gone; what remains is dependence through the shared line context,
    # which the marginal null does not remove (the reason E8e is only a bias check of adj_a, not an adjacency measure)
    s = marginal_adjusted(p4b.PairFrame(shuffle_within_lines(te, np.random.default_rng(2), "s"), "folio"),
                          np.random.default_rng(3), 300)
    assert s["adj_w_marg"] < 0.1 * r["adj_w_marg"] and s["p_a_marg"] > 0.05


def test_nullshuf50_rule_and_one_seed():
    per = [{"T": 0.01 if i < 6 else 0.5, "U": 0.3} for i in range(50)]
    s = ns.summarise(per)
    assert not s["T"]["passes"] and s["T"]["n_p_below_0.05"] == 6 and s["U"]["passes"]
    per[0]["U"] = None
    assert not ns.summarise(per)["U"]["passes"]          # a missing seed means the control is not established
    tr, te = split_docs(make_corpus(53, final_m=0.6, gallows_para=0.8, n_paras=200))
    marks = ns.markers(tr, ["P1-sel", "P2-sel"])
    assert marks["P1-sel"] == "m"
    r = ns.one_seed(tr, te, "vms", "SYN", ("H1b", "P1-sel", "H4", "P4", "H12b"), marks, 0)
    assert set(r) == {"H1b", "P1-sel", "H4", "P4", "H12b"} and r["H4"] == r["P4"]
    assert all(p is None or 0 < p <= 1 for p in r.values())
    assert r["H1b"] > 0.001 and r["P1-sel"] > 0.001     # the planted line-end marker is gone after shuffling


def test_series3_gate(tmp_path, monkeypatch):
    from analysis import run_series3 as rs
    monkeypatch.setattr(rs, "OUT", tmp_path)
    with pytest.raises(RuntimeError, match="manifest.json missing"):
        rs.check_train_stage_done()
    (tmp_path / "train").mkdir()
    (tmp_path / "train" / "manifest.json").write_text(json.dumps({"prereg_sha256": "0" * 64}))
    with pytest.raises(RuntimeError, match="PRE_REGISTRATIONS.md changed"):
        rs.check_train_stage_done()


def test_validity_summary_and_answer_logic():
    from analysis import diplomatic as D
    from analysis import run_series3 as rs
    good = [{"p_delta": 0.5, "reset": False, "evaluated": True}] * 50
    bad = [{"p_delta": 0.01, "reset": False, "evaluated": True}] * 10 + good[:40]
    p4 = {"LAT-R|2": {"reset": False, "evaluated": True}, "NAI-R|2": {"reset": False, "evaluated": True}}
    v = rs.validity_summary(p4, {"cal|VMS": good, "banana|VMS": good, "cal|LAT-DIPL": bad, "banana|LAT-DIPL": good})
    assert v["valid_VMS"] and not v["valid_LAT-DIPL"] and v["V1"]["passes"]
    elig = [m for m in sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL"))) if D.eligible(m)]
    fake = {f"{m}|2": {"evaluated": True, "reset": m == elig[0], "p_w": 0.002, "p_delta": 0.004,
                       "crit_within_dependence": True, "crit_delta": m == elig[0]} for m in elig}
    fake["VMS|2"] = {"reset": True}
    a = rs.p4b_answer(fake, {"valid_VMS": True, "valid_LAT-DIPL": True, "V1": {"passes": True}})
    assert a["n_reset"] == 1 and a["verdict_0_of_N"] == "nie utrzymuje się" and a["n_eligible"] == len(elig)
