"""Series 6 (registration R10): token variants for Hebrew and Arabic, the positional-form derivation, the planted
positive control and the specificity of P5 to line-level (not word-level) glyph changes. Synthetic data only."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import allograph_text as A
from analysis.corpus import UNK, Corpus, Line
from analysis.s2_units import run_h12

HEB_BASE = "אבגדהוזחטיכלמנסעפצקרשת"
FINAL_OF = {"כ": "ך", "מ": "ם", "נ": "ן", "פ": "ף", "צ": "ץ"}


def _forms(word):
    return [A.label(c).split(".")[1] for c in A.ara_tokens(word, "ARA-AL")[0]]


def test_arabic_positional_forms():
    assert _forms("بيت") == ["i", "m", "f"]
    assert _forms("دار") == ["s", "s", "s"]          # alif, dal, ra join only to the right
    assert _forms("كتاب") == ["i", "m", "f", "s"]
    assert _forms("سلام") == ["i", "m", "f", "s"]
    assert _forms("ء") == ["s"]
    assert A.ara_tokens("بيت", "ARA-0") == ("بيت",)


def test_arabic_cleaning_and_unk():
    assert A.ara_tokens("عَلها ال#رسول 594 قال،", "ARA-0") == ("علها", UNK, UNK, "قال")
    assert A.ara_tokens("ـ ٠٠٠مع", "ARA-0") == (UNK,)
    with pytest.raises(ValueError):
        A.ara_tokens("x", "HEB-L")


def test_hebrew_variants():
    line = "הכבד ואת שתי [הכ/] י(ו)שב שלום ׃"
    assert A.heb_tokens(line, "HEB-AL") == ("הכבד", "ואת", "שתי", "הכ/", "יושב", "שלום", ":")
    assert A.heb_tokens(line, "HEB-L") == ("הכבד", "ואת", "שתי", "יושב", "שלום")
    assert A.heb_tokens(line, "HEB-0") == ("הכבד", "ואת", "שתי", "יושב", "שלומ")
    assert A.heb_tokens("נחל ˙˙ [/]", "HEB-AL") == ("נחל", "˙˙", "/")
    assert A.heb_tokens("נחל ˙˙ [/]", "HEB-L") == ("נחל",)


def test_codec_is_one_char_per_glyph():
    seen = set()
    for ch in A.ARA_LETTERS:
        for fm in A.FORMS:
            c = A.ARA_CODEC.encode(ch, fm)
            assert len(c) == 1 and c not in seen and A.label(c) == f"{ch}.{fm}"
            seen.add(c)
    assert A.label("א") == "א"


def _heb_corpus(rng, name, n_pages=120, lines_per_page=12, final_forms=True):
    lines, para = [], -1
    for p in range(n_pages):
        for j in range(lines_per_page):
            words = []
            for _ in range(int(rng.integers(4, 9))):
                w = "".join(rng.choice(list(HEB_BASE), size=int(rng.integers(2, 6))))
                if final_forms and w[-1] in FINAL_OF:
                    w = w[:-1] + FINAL_OF[w[-1]]
                words.append(w)
            ps = j == 0
            para += int(ps)
            lines.append(Line(corpus=name, doc=f"ms|p{p}", line_id=f"{name}.{p}.{j}", tokens=tuple(words),
                              para_id=para, para_start=ps, para_end=False, page_idx=p))
    return Corpus(name, lines)


def test_word_level_allography_does_not_produce_p5_but_planted_line_allography_does():
    rng = np.random.default_rng(0)
    tr, te = _heb_corpus(rng, "SYN:train"), _heb_corpus(rng, "SYN:test")
    for edge in ("F", "L"):
        r = run_h12(tr, te, edge, "pooled", 200, A.label)
        assert r["dLL_ci"][0] <= 0 or r["p"] > 0.01, edge          # final forms everywhere: nothing at the line edge
    ptr, pte = (_plant(tr, "train"), _plant(te, "test"))
    for edge in ("F", "L"):
        r = run_h12(ptr, pte, edge, "pooled", 200, A.label)
        assert r["dLL"] > 0 and r["dLL_ci"][0] > 0 and r["p"] < 0.01, edge


def _plant(c, part):
    from analysis.run_series6 import plant
    return plant(c, "HEB-L", part)


def test_plant_rates_and_positions():
    from analysis.run_series6 import PC_P_END, PC_P_START, plant
    rng = np.random.default_rng(1)
    c = _heb_corpus(rng, "SYN2:train", n_pages=200)
    p = plant(c, "HEB-L", "train")
    ends = [(a.tokens[-1], b.tokens[-1]) for a, b in zip(c.lines, p.lines)]
    starts = [(a, b) for a, b in zip(c.lines, p.lines) if not a.para_start]
    ch_end = np.mean([x != y for x, y in ends])
    ch_start = np.mean([a.tokens[0] != b.tokens[0] for a, b in starts])
    assert abs(ch_end - PC_P_END) < 0.03 and abs(ch_start - PC_P_START) < 0.03
    assert all(b.tokens[-1].endswith("ם") for (a, b) in zip(c.lines, p.lines) if a.tokens[-1] != b.tokens[-1]
               and not a.tokens[-1].endswith("ם"))
    assert all(a.tokens[0] == b.tokens[0] for a, b in zip(c.lines, p.lines) if a.para_start)
    assert all(a.tokens[1:-1] == b.tokens[1:-1] for a, b in zip(c.lines, p.lines))


def test_series6_gate_requires_registration(tmp_path, monkeypatch):
    from analysis import run_series6 as rs
    reg = tmp_path / "PRE_REGISTRATIONS.md"
    reg.write_text("# SERIA 5\n")
    monkeypatch.setattr(rs, "PREREG", reg)
    with pytest.raises(RuntimeError, match="registration R10 missing"):
        rs.check_gate()
