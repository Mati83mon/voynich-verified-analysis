"""Sanity tests for the audit. Run after `python3 run_all.py` (needs VOYNICH_REPO)."""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit.common import RESULTS, extract_llm_tokens, load_ivtff  # noqa: E402


@pytest.fixture(scope="session")
def zl():
    return load_ivtff("ZL3b-n.txt")


@pytest.fixture(scope="session")
def it():
    return load_ivtff("IT2a-n.txt")


def res(name):
    p = RESULTS / name
    if not p.exists():
        raise FileNotFoundError(f"{p} missing - run run_all.py first")
    return json.loads(p.read_text())


def test_parser_sizes(zl, it):
    assert 37000 < len(zl.tokens()) < 39000
    assert 37000 < len(it.tokens()) < 39000
    assert len(zl.folios) >= 225


def test_known_frequencies_agree_between_transcribers(zl, it):
    zc, ic = Counter(zl.tokens()), Counter(it.tokens())
    assert zc.most_common(1)[0][0] == ic.most_common(1)[0][0] == "daiin"
    assert zc["ytedy"] == ic["ytedy"] == 24
    assert zc["yshedy"] < 15 and ic["yshedy"] < 15


def test_folio_mapping(zl):
    assert set(zl.folios_matching("67v")) == {"f67v1", "f67v2"}
    assert zl.folios_matching("108r") == ["f108r"]


def test_llm_extractor(tmp_path):
    p = tmp_path / "x_raw.txt"
    p.write_text("VOYNICH MANUSCRIPT - PAGE 1r\nRaw Voynichese text extracted by Claude Vision API\n"
                 "=== TEXT ===\n★ daiin ytedy qokedy\n[left side, near plant]\nThis is the text of the page with notes\n")
    assert extract_llm_tokens(p) == ["daiin", "ytedy", "qokedy"]


def test_6421_is_llm_artifact():
    a2 = res("a2_frequency_claims.json")
    row = next(r for r in a2["claims"] if r["claim"] == "ytedy tokens (whole MS)")
    assert row["claimed"] == 6421 == row["LLM files 108r-116v"]
    assert row["ZL3b"] == 24


def test_semantic_test_has_power():
    a4 = res("a4_semantic_tests.json")
    assert a4["S1_positive_control"]["top_frequency_keys_correct100"]["z"] > 3
    assert a4["S1_positive_control"]["rank_spread_keys_correct100"]["z"] > 3


def test_controls_separate():
    s = res("a1_transcription_fidelity.json")["summary"]
    assert s["positive_control_IT2a"]["cos"] > 0.8
    assert s["llm"]["cos"] < s["negative_control_other_folio"]["cos"]


def test_all_transcribers_zero_ytedy_on_recipe_pages():
    v2 = res("v2_interlinear.json")
    for folio in ("f108r", "f111v", "f112v", "f114v", "f115r", "f115v"):
        for src, s in v2["per_folio"][folio].items():
            if src != "LLM raw (repo)":
                assert s["ytedy"] == 0, (folio, src)


def test_image_word_counts_track_zl3b_not_llm():
    v6 = res("v6_visual_table.json")
    for folio in ("f108r", "f112v", "f114v", "f115r", "f115v"):
        r = v6[folio]
        assert abs(r["image_word_blobs"] - r["ZL3b_tokens"]) / r["ZL3b_tokens"] < 0.30
        assert r["raw_tokens"] > 2 * r["image_word_blobs"]
        assert r["raw_ytedy"] > 0.6 * r["image_word_blobs"] or folio == "f108r"
