"""Series 2: tokeniser, diplomatic parser, P1-sel/P2-sel, H8b, Naibbe-L, BANANA-50, unit analysis and the
exceptionality classification. Every statistic is shown to (a) find a planted effect and (b) lose it on shuffled or
BANANA input."""
from __future__ import annotations

import textwrap

import numpy as np
import pytest

from analysis import banana_multi as b50
from analysis import h8b_backoff_lm as h8b
from analysis import h12_affix_models as h12
from analysis import naibbe_l as nl
from analysis import s2_markers as mk
from analysis import s2_units as su
from analysis.controls import shuffle_within_lines
from analysis.corpus import Corpus, Line
from analysis.diplomatic_text import GraphemeCodec, graphemes, is_abbreviated_grapheme, tokenize
from analysis.run_series2 import classify
from tests.synthetic import banana_corpus, make_corpus, split_docs


# ---------------------------------------------------------------------------------------------------------------
# tokenizer
# ---------------------------------------------------------------------------------------------------------------
def test_tokenize_punctuation_pilcrow_hyphen_and_abbreviations():
    tl = tokenize("¶Et q̃ uidit.dominũ q; -")
    assert tl.tokens == ("Et", "q̃", "uidit", "dominũ", "q;")
    assert tl.starts_paragraph and tl.hyphen_end
    tl2 = tokenize("a libius purpurio. ¶La te")
    assert tl2.tokens == ("a", "libius", "purpurio", "La", "te") and tl2.breaks_before == (3,)
    assert not tl2.starts_paragraph
    assert tokenize("Di‍z ⁊ .uii. ꝙͣ").tokens == ("Diz", "⁊", "uii", "ꝙͣ")
    assert tokenize("̃abc").tokens == ("abc",)          # orphan combining mark dropped
    assert tokenize("kom=").hyphen_end and tokenize("kom=").tokens == ("kom",)
    assert tokenize("uer: sed").tokens == ("uer", "sed")       # ':' after r is punctuation


def test_graphemes_codec_and_abbreviation_classes():
    assert graphemes("ꝙͣdã") == ["ꝙͣ", "d", "ã"]
    cdc = GraphemeCodec.from_tokens(["ꝙͣdã", "dominus", "?"])
    enc = cdc.encode("ꝙͣdã")
    assert len(enc) == 3 and cdc.decode(enc) == "ꝙͣdã"
    assert cdc.encode("?") == "?"
    for g in ("ã", "ꝰ", "ꝑ", "⁊", "ᵃ", "③", ";", "q̃"):
        assert is_abbreviated_grapheme(g), g
    for g in ("a", "m", "Q", "1"):
        assert not is_abbreviated_grapheme(g), g


# ---------------------------------------------------------------------------------------------------------------
# ALTO parser: drop capital, heading, mislabelled DropCapitalLine
# ---------------------------------------------------------------------------------------------------------------
ALTO = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <alto xmlns="http://www.loc.gov/standards/alto/ns-v4#"><Tags>
    <OtherTag ID="B1" LABEL="MainZone"/><OtherTag ID="B2" LABEL="DropCapitalZone"/>
    <OtherTag ID="L1" LABEL="DefaultLine"/><OtherTag ID="L2" LABEL="HeadingLine"/>
    <OtherTag ID="L3" LABEL="DropCapitalLine"/></Tags><Layout><Page><PrintSpace>
    <TextBlock ID="dc" TAGREFS="B2" HPOS="100" VPOS="100" WIDTH="50" HEIGHT="120">
      <TextLine ID="d1" TAGREFS="L3" HPOS="100" VPOS="100" WIDTH="50" HEIGHT="120"><String CONTENT="D"/></TextLine>
    </TextBlock>
    <TextBlock ID="m" TAGREFS="B1" HPOS="160" VPOS="100" WIDTH="800" HEIGHT="800">
      <TextLine ID="a" TAGREFS="L1" HPOS="160" VPOS="100" WIDTH="800" HEIGHT="50"><String CONTENT="e sancto petro ũ"/></TextLine>
      <TextLine ID="b" TAGREFS="L1" HPOS="160" VPOS="160" WIDTH="800" HEIGHT="50"><String CONTENT="martyre dicitur q̃"/></TextLine>
      <TextLine ID="c" TAGREFS="L2" HPOS="160" VPOS="220" WIDTH="800" HEIGHT="50"><String CONTENT="Incipit capitulum"/></TextLine>
      <TextLine ID="d" TAGREFS="L1" HPOS="160" VPOS="280" WIDTH="800" HEIGHT="50"><String CONTENT="Primo dicendum est ꝙ"/></TextLine>
      <TextLine ID="e" TAGREFS="L3" HPOS="160" VPOS="340" WIDTH="800" HEIGHT="50"><String CONTENT="tota linea male signata"/></TextLine>
      <TextLine ID="f" TAGREFS="L1" HPOS="160" VPOS="400" WIDTH="800" HEIGHT="50"><String CONTENT="et hic ¶ Alius sermo"/></TextLine>
    </TextBlock></PrintSpace></Page></Layout></alto>
    """)


def test_alto_parser_paragraphs(tmp_path):
    from collections import Counter
    from tools.build_diplomatic import alto_manuscript_lines
    folder = tmp_path / "data" / "ms1"
    folder.mkdir(parents=True)
    (folder / "p1.chocomufin.xml").write_text(ALTO, encoding="utf-8")
    ms = {"ms": "x", "lang": "lat", "folder": "ms1"}
    stats: Counter = Counter()
    rows = alto_manuscript_lines(ms, tmp_path, stats, [])
    toks = [r["tokens"] for r in rows]
    assert toks[0][0] == "De"                       # drop capital prefixed
    assert [r["para_start"] for r in rows] == [1, 0, 1, 0, 0]
    assert rows[2]["start_reason"] == "heading"
    assert toks[3] == ["tota", "linea", "male", "signata"]   # mislabelled DropCapitalLine kept as text
    assert rows[4]["para_id"] == rows[4]["para_id_first"] + 1  # mid-line pilcrow
    assert stats["heading_lines"] == 1


# ---------------------------------------------------------------------------------------------------------------
# P1-sel / P2-sel
# ---------------------------------------------------------------------------------------------------------------
def test_p1_sel_finds_planted_marker_and_loses_it_when_shuffled():
    tr, te = split_docs(make_corpus(31, final_m=0.6, n_paras=300))
    rng = np.random.default_rng(0)
    r = mk.run(tr, te, "P1", 2000, rng, "page", 200)
    assert r["marker"] == "m" and r["E"] > 3 and r["p"] < 0.001 and r["E_ci"][0] > 2
    s = mk.run(tr, shuffle_within_lines(te, rng), "P1", 2000, rng, "page", 200)
    assert s["p"] > 0.01 and s["E"] < 1.5
    b = mk.run(banana_corpus(3, tr), banana_corpus(4, te), "P1", 2000, rng, "page", 200)
    assert "undefined" in b or b["p"] > 0.01


def test_p2_sel_finds_paragraph_marker():
    tr, te = split_docs(make_corpus(32, gallows_para=0.9, n_paras=400))
    r = mk.run(tr, te, "P2", 2000, np.random.default_rng(1), "page", 200)
    assert r["marker"] in "ptkf" and r["E"] > 3 and r["p"] < 0.001
    tr0, te0 = split_docs(make_corpus(32, n_paras=400))
    r0 = mk.run(tr0, te0, "P2", 2000, np.random.default_rng(1), "page", 200)
    assert "undefined" in r0 or r0["p"] > 0.001


# ---------------------------------------------------------------------------------------------------------------
# H8b
# ---------------------------------------------------------------------------------------------------------------
def test_h8b_detects_positional_vocabulary_and_not_shuffled_or_unseen_words():
    tr, te = split_docs(make_corpus(33, positional_vocab=0.7, n_paras=300))
    r = h8b.run(tr, te, 1000, "folio", n_boot=200)
    assert r["G"] > 0.05 and r["p"] < 0.01 and r["G_ci"][0] > 0
    rng = np.random.default_rng(2)
    s = h8b.run(shuffle_within_lines(tr, rng, "trs"), shuffle_within_lines(te, rng, "tes"), 1000, "folio", n_boot=200)
    assert s["p"] > 0.01
    # the E3 artefact: no positional structure, many unseen words -> no gain (add-k gave a spurious gain here)
    from analysis import h8_position_lm as h8
    tr2, te2 = split_docs(make_corpus(34, vocab_size=6000, n_paras=200))
    a = h8b.run(tr2, te2, 1000, "folio", n_boot=200)
    old = h8.run(tr2, te2, 1000, n_boot=200)
    assert a["oov_rate_test"] > 0.15 and a["G"] <= 0.005 and a["p"] > 0.01
    assert old["G"] > 0.03          # the series-1 model shows the spurious gain on the same data


# ---------------------------------------------------------------------------------------------------------------
# H12 with a non-ASCII alphabet (series 2 path)
# ---------------------------------------------------------------------------------------------------------------
def _to_pua(c: Corpus) -> Corpus:
    new = [tuple("".join(chr(0xF0000 + ord(ch)) for ch in t) for t in ln.tokens) for ln in c.lines]
    return c.with_tokens(new, c.name + "+pua")


def test_h12_generalised_alphabet_is_invariant_to_relabelling():
    tr, te = split_docs(make_corpus(35, final_m=0.5, n_paras=250))
    al_a, keep_a = h12.rare_mapping(tr, 1)
    a = h12.run(h12.apply_mapping(tr, keep_a), h12.apply_mapping(te, keep_a), "L", n_boot=200, alphabet=al_a)
    ptr, pte = _to_pua(tr), _to_pua(te)
    al_b, keep_b = h12.rare_mapping(ptr, 1)
    b = h12.run(h12.apply_mapping(ptr, keep_b), h12.apply_mapping(pte, keep_b), "L", n_boot=200, alphabet=al_b)
    assert a["dLL"] > 0 and a["dLL_ci"][0] > 0
    assert abs(a["dLL"] - b["dLL"]) < 1e-9          # a bijective relabelling of glyphs changes nothing
    # collapsing glyphs below a threshold into RARE keeps the planted effect
    al_c, keep_c = h12.rare_mapping(tr, 400)
    assert len(al_c) < len(al_a)
    c = h12.run(h12.apply_mapping(tr, keep_c), h12.apply_mapping(te, keep_c), "L", n_boot=200, alphabet=al_c)
    assert c["dLL"] > 0 and c["dLL_ci"][0] > 0


# ---------------------------------------------------------------------------------------------------------------
# unit analysis and classification
# ---------------------------------------------------------------------------------------------------------------
def test_unit_analysis_flags_planted_effects_only():
    tr, te = split_docs(make_corpus(36, final_m=0.6, gallows_para=0.9, juncture=True, n_paras=260))
    tr.name, te.name = "SYN:train", "SYN:test"
    r = su.unit_analysis(_to_pua(tr), _to_pua(te), "pooled", descriptive=False)
    t = r["tests"]
    assert t["P1-sel"]["positive_wo_banana"] and t["P2-sel"]["positive_wo_banana"]
    assert t["P5b"]["dLL"] > 0
    btr, bte = banana_corpus(5, tr), banana_corpus(6, te)
    rb = su.unit_analysis(_to_pua(btr), _to_pua(bte), "pooled", descriptive=False)
    assert not any(v.get("positive_wo_banana") for v in rb["tests"].values())


def _fake_unit(vals: dict, positive: bool = True) -> dict:
    tests = {}
    for k, v in vals.items():
        if k in ("P1-sel", "P2-sel"):
            tests[k] = {"E": v[0], "E_ci": (v[1], v[2]), "positive_wo_banana": positive}
        elif k.startswith("P3"):
            tests[k] = {"U": v[0], "U_ci": (v[1], v[2]), "positive_wo_banana": positive}
        elif k == "P4":
            tests[k] = {"R": v[0], "R_ci": (v[1], v[2]), "positive_wo_banana": positive}
        else:
            tests[k] = {"dLL": v[0], "dLL_ci": (v[1], v[2]), "positive_wo_banana": positive}
    return {"tests": tests}


def test_classification_rules():
    vms = _fake_unit({"P1-sel": (12, 10, 14), "P2-sel": (10, 8, 12), "P3-first": (0.06, 0.05, 0.07),
                      "P3-last": (0.03, 0.02, 0.04), "P4": (-0.05, -0.15, 0.07), "P5a": (0.36, 0.3, 0.44),
                      "P5b": (0.26, 0.19, 0.33)})
    weak = _fake_unit({"P1-sel": (4, 3, 5), "P2-sel": (20, 15, 25), "P3-first": (0.01, 0.0, 0.02),
                       "P3-last": (0.02, 0.01, 0.05), "P4": (1.0, 0.8, 1.2), "P5a": (0.0, -0.1, 0.1),
                       "P5b": (0.1, 0.05, 0.15)})
    c = classify(vms, [("m1", weak, None)])["per_test"]
    assert c["P1-sel"]["class"] == "WYJĄTKOWY"
    assert c["P2-sel"]["class"] == "NIEWYJĄTKOWY"           # a positive unit at least as strong
    assert c["P3-last"]["class"] == "NIEROZSTRZYGNIĘTY"     # interval of the unit reaches the VMS value
    assert c["P4"]["class"] == "WYJĄTKOWY"
    notpos = _fake_unit({"P2-sel": (20, 15, 25)}, positive=False)
    c2 = classify(vms, [("m2", notpos, None)])["per_test"]
    assert c2["P2-sel"]["class"] == "NIEROZSTRZYGNIĘTY"     # stronger but not a positive effect


# ---------------------------------------------------------------------------------------------------------------
# Naibbe-L and BANANA-50
# ---------------------------------------------------------------------------------------------------------------
def test_naibbe_l_changes_only_edges_at_the_fitted_rates():
    base = make_corpus(37, n_paras=300)
    rules = {"F": {"lambda": [0.5, 0.5, 0.0], "pi": [1.0 if c == "y" else 0.0 for c in h12.ALPHABET],
                   "rho": [1 / 26] * 26},
             "P": {"lambda": [1.0, 0.0, 0.0], "pi": [1 / 26] * 26, "rho": [1 / 26] * 26},
             "L": {"lambda": [0.5, 0.0, 0.5], "pi": [1 / 26] * 26,
                   "rho": [1.0 if c == "m" else 0.0 for c in h12.ALPHABET]}}
    mod = nl.build(base, rules)
    f_changed = [a.tokens[0] != b.tokens[0] for a, b in zip(base.lines, mod.lines) if not a.para_start]
    assert 0.4 < np.mean(f_changed) < 0.6
    assert all(b.tokens[0] == "y" + a.tokens[0] for a, b in zip(base.lines, mod.lines)
               if not a.para_start and a.tokens[0] != b.tokens[0])
    assert all(a.tokens[1:-1] == b.tokens[1:-1] for a, b in zip(base.lines, mod.lines))
    assert all(a.tokens[0] == b.tokens[0] for a, b in zip(base.lines, mod.lines) if a.para_start)
    gs = nl.fit_preserved(nl.global_stats(base), nl.global_stats(base))
    assert gs["all_ok"]


def test_banana50_summary_rule(monkeypatch):
    calls = iter(range(100))

    def fake_seed(train, test, kind, i, h8_group, with_h1):
        k = next(calls)
        return {"P1-sel": 0.01 if k < 6 else 0.5, "P4": 0.5}
    monkeypatch.setattr(b50, "one_seed", fake_seed)
    s = b50.run(None, None, "vms", "folio", False, n_seeds=50)
    assert s["P1-sel"]["n_p_below_0.05"] == 6 and not s["P1-sel"]["passes"]
    assert s["P4"]["passes"]


def test_banana_pair_keeps_lengths_and_positions():
    tr, te = split_docs(make_corpus(38, n_paras=40))
    btr, bte = b50.banana_pair(tr, te, np.random.default_rng(1))
    assert [len(t) for ln in te.lines for t in ln.tokens] == [len(t) for ln in bte.lines for t in ln.tokens]
    assert [ln.para_start for ln in te.lines] == [ln.para_start for ln in bte.lines]
    assert set("".join(t for ln in bte.lines for t in ln.tokens)) <= set("".join(t for ln in te.lines + tr.lines
                                                                                  for t in ln.tokens))


# ---------------------------------------------------------------------------------------------------------------
# the real diplomatic data: integrity only (no statistic)
# ---------------------------------------------------------------------------------------------------------------
def test_diplomatic_loader_integrity():
    from analysis import diplomatic as D
    assert len(D.members("LAT-DIPL")) == 23 and len(D.members("ALL-DIPL")) == 105 and len(D.members("MED-DIPL")) == 15
    tr, te = D.ms_corpus("lat-biu-sante-5119", "train"), D.ms_corpus("lat-biu-sante-5119", "test")
    assert {ln.page_idx % 2 for ln in tr.lines} == {0} and {ln.page_idx % 2 for ln in te.lines} == {1}
    assert all(D.decode(t) != "" for ln in te.lines for t in ln.tokens)
    with pytest.raises(KeyError):
        D.members("XYZ")


def test_series2_test_stage_gate(tmp_path, monkeypatch):
    import json
    from analysis import run_series2 as rs
    monkeypatch.setattr(rs, "OUT", tmp_path)
    with pytest.raises(RuntimeError, match="manifest.json missing"):
        rs.check_train_stage_done()
    (tmp_path / "train").mkdir()
    (tmp_path / "train" / "manifest.json").write_text(json.dumps({"prereg_sha256": "0" * 64}))
    with pytest.raises(RuntimeError, match="PRE_REGISTRATIONS.md changed"):
        rs.check_train_stage_done()


def test_exploratory_s2_e5_e6_on_fake_units(monkeypatch):
    from analysis import diplomatic as D
    from analysis import exploratory_s2 as ex
    ms = {f"m{i}": D.Manuscript(f"m{i}", "lat", f"S {i}", 15, "Treatises", "", True, False, "CC BY 4.0", "")
          for i in range(3)}
    monkeypatch.setattr(ex.D, "registry", lambda: ms)

    def unit(e, u, r, mw, d):
        return {"tests": {"P1-sel": {"E": e, "E_ci": (e - 1, e + 1), "positive_wo_banana": True, "marker": "m"},
                          "P2-sel": {"undefined": "few paragraphs"},
                          "P3-first": {"U": u, "U_ci": (u, u), "positive_wo_banana": False},
                          "P3-last": {"U": u, "U_ci": (u, u), "positive_wo_banana": False},
                          "P4": {"R": r, "R_ci": (r - 0.1, r + 0.1), "mi_within": mw, "mi_across": mw * r,
                                 "n_across": 100, "p": 0.5, "positive_wo_banana": False},
                          "P5a": {"dLL": d, "dLL_ci": (d, d), "positive_wo_banana": False},
                          "P5b": {"dLL": d, "dLL_ci": (d, d), "positive_wo_banana": False}}}
    units = {"VMS": unit(20, 0.06, -0.05, 0.18, 0.3), "m0": unit(30, 0.01, 1.2, 0.08, 0.01),
             "m1": unit(2, 0.001, 0.3, 0.02, 0.0), "m2": unit(3, 0.07, 0.9, 0.06, 0.4)}
    e5 = ex.e5(units)
    assert e5["n_with_mi_within_ge_0.05"] == 2 and e5["n_R_below_0.5"] == 0
    e6 = ex.e6(units)
    assert e6["P1-sel"]["share_units_below_VMS"] == pytest.approx(2 / 3)
    assert e6["joint_profile"]["top"][0]["unit"] == "m2" and e6["joint_profile"]["top"][0]["n_tests_at_or_above_VMS"] == 4
    assert e6["P2-sel"]["n"] == 0
