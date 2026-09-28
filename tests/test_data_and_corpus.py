"""Data integrity, IVTFF parsing, split and control transformations."""
from collections import Counter

import numpy as np
import pytest

from analysis.controls import banana, reline, shuffle_within_lines
from analysis.corpus import UNK, load_ivtff, parse_ivtff_text
from analysis.paths import verify_hashes
from analysis.split import load_split, split_corpus
from tests.synthetic import make_corpus


def test_hashes_match_provenance():
    listed = verify_hashes()
    assert "data/raw/ZL3b-n.txt" in listed and "data/raw/IT2a-n.txt" in listed


def test_unreadable_token_keeps_its_position():
    toks, flags = parse_ivtff_text("<%>pchedal.shdy.?lshey.qo[t:k]eey.@192;chy.d{ck}y<$>")
    assert toks == ["pchedal", "shdy", UNK, "qoteey", UNK, "dcky"]
    assert flags["para_start"] and flags["para_end"] and not flags["has_gap"]


def test_uncertain_space_modes():
    assert parse_ivtff_text("or,y.kair")[0] == ["or", "y", "kair"]
    assert parse_ivtff_text("or,y.kair", uncertain_space="join")[0] == ["ory", "kair"]
    with pytest.raises(ValueError):
        parse_ivtff_text("a.b", uncertain_space="maybe")


def test_drawing_gap_flag_and_split():
    toks, flags = parse_ivtff_text("okal.dar<->shey.dy")
    assert toks == ["okal", "dar", "shey", "dy"] and flags["has_gap"]


def test_zl3b_loads_paragraph_text_only():
    zl = load_ivtff("ZL3b-n.txt")
    assert len(zl.lines) > 4000
    assert all(ln.line_id.count(".") == 1 for ln in zl.lines)
    first = zl.lines[0]
    assert first.line_id == "f1r.1" and first.para_start and first.tokens[0] == "fachys"


def test_split_is_disjoint_and_complete():
    s = load_split()
    assert not set(s["train"]) & set(s["test"])
    zl = load_ivtff("ZL3b-n.txt")
    assert set(zl.folios()) == set(s["train"]) | set(s["test"])
    tr, te = split_corpus(zl, "train"), split_corpus(zl, "test")
    assert len(tr.lines) + len(te.lines) == len(zl.lines)


def test_shuffle_within_lines_keeps_line_multisets_and_changes_order():
    c = make_corpus(1, n_paras=40)
    s = shuffle_within_lines(c, np.random.default_rng(0))
    assert all(Counter(a.tokens) == Counter(b.tokens) for a, b in zip(c.lines, s.lines))
    assert sum(a.tokens != b.tokens for a, b in zip(c.lines, s.lines)) > len(c.lines) // 2


def test_banana_keeps_lengths_and_destroys_tokens():
    c = make_corpus(2, n_paras=40)
    b = banana(c, np.random.default_rng(0))
    assert all([len(t) for t in x.tokens] == [len(t) for t in y.tokens] for x, y in zip(c.lines, b.lines))
    same = sum(t1 == t2 for x, y in zip(c.lines, b.lines) for t1, t2 in zip(x.tokens, y.tokens))
    assert same / c.n_tokens() < 0.05


def test_reline_preserves_stream():
    stream = [f"w{i}" for i in range(1000)]
    c = reline(stream, [3, 5, 9], [2, 4], np.random.default_rng(0), "R")
    assert [t for ln in c.lines for t in ln.tokens] == stream
    assert {len(ln.tokens) for ln in c.lines[:-1]} <= {3, 5, 9}
