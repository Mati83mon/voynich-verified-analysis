"""Series 10 (R14): structural and synthetic tests of the DIPL-15 generator and the series-10 runner helpers.
No VMS TEST statistic is computed here (VMS TRAIN only for the unit inventory and the line/paragraph context)."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from analysis import run_series10 as R10
from methods import dipl15 as D


def test_grid_and_ids():
    g = D.grid()
    assert len(g) == 24 and len({v.vid for v in g}) == 24
    for v in g:
        assert D.parse_vid(v.vid) == v
    r = D.Variant(3, 2, 0.05, 64, 1.0, True)
    assert r.vid.endswith("-R") and D.parse_vid(r.vid) == r
    assert {v.vid for v in g} >= set(R10.K1_CONFIGS)


def test_card_structure_counts():
    c = D.card()
    assert len(c["layer_A_alphabet"]["letters"]) == 22
    assert c["layer_A_alphabet"]["homophones"] == {**c["layer_A_alphabet"]["homophones"], "per_letter_or_sign": 2,
                                                   "per_vowel": 3}
    assert len(c["layer_B_doubles"]["pairs"]) == 12 and c["layer_C_nulls"]["count"] == 8
    assert len(c["layer_D_syllables_words"]["syllables"]) == 4 and len(c["layer_D_syllables_words"]["words"]) == 11
    e = c["layer_E_vowel_consonant_pairs"]
    assert len(e["consonants"]) * len(e["vowels"]) == e["count"] == 65


@pytest.mark.parametrize("lang", D.LANGS)
def test_plaintext_alphabet_and_length(lang):
    w = D.plaintext(lang)
    letters = set(D.card()["layer_A_alphabet"]["letters"])
    assert "v" not in letters and all(set(x) <= letters for x in w)
    assert len(w) >= 19_136 + 1000
    assert len(D.d_words(lang)) == 11 and len(set(D.d_words(lang))) == 11
    nom = D.nomenclator_words(lang, 256)
    assert len(nom) == 256 and not set(nom) & set(D.d_words(lang)) and all(len(x) >= 4 for x in nom)


def test_units_inventory_from_vms_train():
    u = D.units_vms()
    assert len(u) == len(set(u)) >= 15 and "ch" in u and "o" in u


@pytest.mark.parametrize("v", [D.Variant(3, 2, 0.05, 64, 1.0), D.Variant(4, 2, 0.2, 256, 0.5),
                               D.Variant(2, 1, 0.2, 64, 0.5)])
def test_key_structure(v):
    units = set(D.units_vms())
    k = D.build_key("ITA", v, np.random.default_rng(1))
    vowels = set(D.card()["layer_A_alphabet"]["vowels"])
    for a, hs in k.alpha.items():
        assert len(hs) == (v.hv if a in vowels else v.hc)
    assert len(k.amp) == len(k.con) == v.hc and len(k.doubles) == 12 and len(k.nulls) == 8
    assert len(k.qu) == 4 and len(k.words) == 11
    nonsys = [c for hs in k.alpha.values() for c in hs] + k.amp + k.con + list(k.doubles.values()) + k.nulls \
        + list(k.qu.values()) + list(k.words.values())
    assert len(nonsys) == len(set(nonsys))                                   # all non-systematic codes distinct
    assert sum(1 for c in nonsys if c in units) == len(units)                # |A_U| signs get one unit
    for c in nonsys:                                                         # codes are 1 or 2 units of A_U
        assert c in units or any(c == a + b for a in units for b in units)
    for pair, c in k.vc.items():                                             # base + vowel mark
        assert c == k.vc_base[pair[1]] + k.vc_mark[pair[0]]
    assert len(k.vc) == 65 and len(k.nom) == v.n_nom
    names = D.nomenclator_words("ITA", v.n_nom)
    for cat, (elem, pos) in k.nom_shared.items():
        members = names[cat * D.CATEGORY_SIZE:(cat + 1) * D.CATEGORY_SIZE]
        codes = [k.nom[w] for w in members]
        assert len(set(codes)) == len(codes)
        assert all(c.startswith(elem) if pos == "prefix" else c.endswith(elem) for c in codes)


def test_random_code_control_keeps_lengths_breaks_structure():
    v = D.Variant(3, 2, 0.05, 64, 1.0)
    vr = D.Variant(3, 2, 0.05, 64, 1.0, True)
    k = D.build_key("LAT", v, np.random.default_rng(2))
    kr = D.build_key("LAT", vr, np.random.default_rng(2))
    assert not kr.vc_base and not kr.nom_shared and len(kr.vc) == 65 and len(set(kr.vc.values())) == 65
    cons = D.card()["layer_E_vowel_consonant_pairs"]["consonants"]
    vows = D.card()["layer_E_vowel_consonant_pairs"]["vowels"]
    real_bases = sum(len({k.vc[vw + cs][:len(k.vc_base[cs])] for vw in vows}) for cs in cons)
    rand_bases = sum(len({kr.vc[vw + cs][0] for vw in vows}) for cs in cons)
    assert real_bases == len(cons) and rand_bases > len(cons)               # no common consonant base in -R
    names = D.nomenclator_words("LAT", 64)
    for cat in range(0, 64, D.CATEGORY_SIZE):
        lens = {len(kr.nom[w]) for w in names[cat:cat + D.CATEGORY_SIZE]}
        assert all(2 <= x <= 9 for x in lens)


def test_encipher_word_layers():
    v = D.Variant(3, 2, 0.0, 64, 1.0)
    k = D.build_key("ITA", v, np.random.default_rng(3))
    rng = np.random.default_rng(4)
    codes, lay = D.encipher_word("che", k, v, "ITA", rng)
    assert codes == [k.words["che"]] and lay == ["D"]
    codes, lay = D.encipher_word("e", k, v, "ITA", rng)
    assert lay == ["D&"] and codes[0] in k.amp
    nom_w = D.nomenclator_words("ITA", 64)[0]
    assert D.encipher_word(nom_w, k, v, "ITA", rng) == ([k.nom[nom_w]], ["F"])
    free = [w for w in sorted(set(D.plaintext("ITA"))) if w not in k.nom and w not in k.words and w not in ("e", "et")]
    w_qu = next(w for w in free if w.startswith("que"))
    codes, lay = D.encipher_word(w_qu, k, v, "ITA", rng)
    assert lay[0] == "Dq" and codes[0] == k.qu["que"]
    w_con = next(w for w in free if w.startswith("con"))
    codes, lay = D.encipher_word(w_con, k, v, "ITA", rng)
    assert lay[0] == "D9" and codes[0] in k.con
    w_rr = next(w for w in free if "rr" in w and not w.startswith(("qu", "con", "com")))
    codes, lay = D.encipher_word(w_rr, k, v, "ITA", rng)
    assert "B" in lay and k.doubles["rr"] in codes and "C" not in lay


def test_null_rate_and_determinism():
    v = D.Variant(3, 2, 0.2, 64, 0.5)
    k = D.build_key("LAT", v, np.random.default_rng(5))
    words = list(D.plaintext("LAT")[:4000])
    toks, used = D.encipher(words, k, v, "LAT", np.random.default_rng(6))
    real = sum(n for lay, n in used.items() if lay != "C")
    assert abs(used["C"] / real - 0.2) < 0.02
    toks2, _ = D.encipher(words, k, v, "LAT", np.random.default_rng(6))
    assert toks == toks2 and len(toks) == len(words) and all(toks)


def test_generate_sample_shape_and_determinism():
    ctx = R10.ctx()
    v = D.Variant(3, 2, 0.05, 64, 1.0)
    c1, m1 = D.generate("ITA", v, 999, ctx)
    c2, m2 = D.generate("ITA", v, 999, ctx)
    assert c1.n_tokens() == ctx.n_test and m1 == m2
    assert [ln.tokens for ln in c1.lines] == [ln.tokens for ln in c2.lines]
    assert abs(sum(m1["layer_share"].values()) - 1) < 1e-9
    assert {ln.section for ln in c1.lines} - {"-"} and {ln.hand for ln in c1.lines} - {"-"}


def test_e_features_on_synthetic_tokens():
    rng = np.random.default_rng(0)
    toks = ["".join(rng.choice(list("abcde"), size=int(rng.integers(2, 6)))) for _ in range(3000)]
    f = {"F4": 1.0, "F5": -1.0}
    e = R10.e_features(toks, f, "test")
    assert e["E1"] == 5 and e["E2"] > 0 and e["E3"] == 1.0 and e["E4"] == -1.0 and 0 < e["E5"] <= 1


def test_count_reproduced_interval_rule():
    reps = [{"F1": float(x)} for x in range(1, 41)]
    assert R10.count_reproduced({"F1": 20.0}, reps, ["F1"])["n_reproduced"] == 1
    assert R10.count_reproduced({"F1": 0.5}, reps, ["F1"])["n_reproduced"] == 0
    assert R10.count_reproduced({"F1": 40.5}, reps, ["F1"])["n_reproduced"] == 0
