"""Series 4 (registration R8): formula detector, repetition density and the formula/continuation split test.
Synthetic texts only: a register whose entries open lines with a fixed formula (the reset is produced by the formula),
a text whose lines are independent units without any formula (reset without formula), and shuffled copies."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import formula_lines as fl
from analysis import p4b_reset as p4b
from analysis.controls import shuffle_within_lines
from analysis.corpus import Corpus, Line

FAST = {"n_marg": 300, "n_relabel": 200, "n_inner": 30}


def _corpus(rows, name, doc_size=20) -> Corpus:
    return Corpus(name, [Line(corpus=name, doc=f"f{j // doc_size + 1}r", line_id=f"{name}.{j}", tokens=tuple(t),
                              para_id=0, para_start=j == 0, para_end=False) for j, t in enumerate(rows)])


def _word(rng, prev, alphabet, p_copy):
    w = list(rng.choice(list(alphabet), size=int(rng.integers(2, 6))))
    if prev is not None and rng.random() < p_copy:
        w[0] = prev[-1]
    return "".join(w)


def register_text(seed=0, n_entries=500, alphabet="abcdefghiklmnoprstu", p_copy=0.7):
    """Every entry opens a new line with the formula 'Xtem'; the entry body is one continuous juncture stream that
    runs on across its own line breaks (continuation lines), so only entry-opening lines break the dependence."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n_entries):
        body, prev = ["Xtem"], "Xtem"
        for _ in range(int(rng.integers(6, 22))):
            prev = _word(rng, prev, alphabet, p_copy)
            body.append(prev)
        i = 0
        while i < len(body):
            k = int(rng.integers(5, 9))
            rows.append(body[i:i + k])
            i += k
    return _corpus(rows, "REG")


def unit_lines_text(seed=1, n_lines=1500, alphabet="abcdefghiklmnoprstu", p_copy=0.7):
    """Each line is its own juncture stream starting from a random word: a reset with no formula at all."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n_lines):
        prev, row = None, []
        for _ in range(int(rng.integers(5, 9))):
            prev = _word(rng, prev, alphabet, p_copy)
            row.append(prev)
        rows.append(row)
    return _corpus(rows, "UNIT")


def _mechanism(c, unit):
    prof = fl.formula_profile(c)
    f_init = set(prof["_F_init_raw"])
    run = p4b.run(c, "folio", B=100, n_half=20, shuffle="strat", unit=unit)
    fr = fl.across_frame(c, "folio")
    lab = np.array([t in f_init for t in fr["right_token"]], dtype=bool)
    split = fl.split_test(fr, lab, run["adj_w"], unit, **FAST)
    nc = fl.split_test(fr, fr["right_line"] % 2 == 1, run["adj_w"], unit + "|NC-S", **FAST)
    return prof, run, split, nc


def test_formula_register_reset_is_attributed_to_the_formula():
    c = register_text()
    prof, run, split, nc = _mechanism(c, "REG")
    assert prof["F_init"][0]["token"] == "Xtem" and prof["phi_init"] > 0.3 and prof["n_formula_types_init"] == 1
    assert split["evaluated"] and split["A_F"]["adj_marg"] == pytest.approx(0.0, abs=1e-12)   # constant Y
    assert split["A_C"]["adj_marg"] > 0.3 and split["D"] > 0 and split["p_D"] < fl.ALPHA
    assert split["A_C"]["rho_star"] >= fl.RHO_STAR and split["A_F"]["rho_star"] < fl.RHO_STAR
    assert nc["evaluated"] and nc["p_D"] > 0.01                     # the parity split finds nothing
    assert fl.decide(prof, split, nc) == fl.FORMULA_EXPLAINS
    sub = fl.subset_p4bs(fl.across_frame(c, "folio"),
                         np.array([t == "Xtem" for t in fl.across_frame(c, "folio")["right_token"]]), "REG", B=50)
    assert sub["A_C"]["adj_a"] > sub["A_F"]["adj_a"]


def test_reset_without_formula_is_not_attributed_to_a_formula():
    c = unit_lines_text()
    prof, run, split, nc = _mechanism(c, "UNIT")
    assert run["reset"]                                            # the line break does reset the dependence here
    assert prof["phi_init"] < 0.05 and prof["n_formula_types_init"] == 0
    assert not split["evaluated"] and abs(split["all"]["adj_marg"]) < 0.02
    assert fl.decide(prof, split, nc) == fl.NO_FORMULA


def test_detector_sees_no_formula_after_shuffling_inside_lines():
    c = register_text(seed=3)
    assert fl.formula_profile(c)["phi_init"] > 0.3
    for i in range(5):
        cp = shuffle_within_lines(c, np.random.default_rng(i), "s")
        assert fl.formula_profile(cp)["phi_init"] <= 0.05


def test_formula_set_thresholds():
    other = [[f"w{j}", "gh", "ij"] for j in range(196)]                 # every other line opens with a new word
    rows = [["Xtem", "ab", "cd"]] * 4 + other                           # 'Xtem' opens only 4 lines (< 5)
    assert fl.formula_profile(_corpus(rows, "T"))["n_formula_types_init"] == 0
    rows = [["Xtem", "ab", "cd"]] * 10 + [[f"w{j}", "Xtem", "ij"] for j in range(190)]   # 5 % of lines, common inside
    assert fl.formula_profile(_corpus(rows, "T2"))["n_formula_types_init"] == 0
    rows = [["Xtem", "ab", "cd"]] * 10 + other[:190]
    p = fl.formula_profile(_corpus(rows, "T3"))
    assert p["n_formula_types_init"] == 1 and p["F_init"][0]["token"] == "Xtem"
    assert p["phi_init"] == pytest.approx(0.05)


def test_repetition_density_sees_repeated_phrases():
    rng = np.random.default_rng(4)
    alph = list("abcdefghiklmnop")
    rand_rows = [["".join(rng.choice(alph, 4)) for _ in range(6)] for _ in range(300)]
    rep_rows = [r[:3] + ["vnd", "ich", "hab"] for r in rand_rows]
    r_rand = fl.repetition_density(_corpus(rand_rows, "R"), "R")
    r_rep = fl.repetition_density(_corpus(rep_rows, "P"), "P")
    assert r_rand["R3"] < 0.02 and r_rep["R3"] > 0.45
    assert not fl.repetition_density(_corpus(rand_rows[:100], "S"), "S")["evaluated"]


def test_series4_gate(tmp_path, monkeypatch):
    from analysis import run_series4 as rs
    reg = tmp_path / "PRE_REGISTRATIONS.md"
    reg.write_text("# SERIA 3\n")
    monkeypatch.setattr(rs, "PREREG", reg)
    with pytest.raises(RuntimeError, match="registration R8 missing"):
        rs.check_gate()
