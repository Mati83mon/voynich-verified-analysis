"""Series 26 (R29): task design, annotation validation, shape features, decision rules, report."""
from __future__ import annotations

import json
from collections import Counter

import cv2
import numpy as np
import pytest

from analysis.paths import ROOT
from analysis import run_series26 as R
from methods import s26_annot as A
from methods import s26_glyphs as G
from methods import s26_shapes as S
from tools import make_report_s26 as MR
from tools import s26_build_annotator as B


@pytest.fixture(scope="module")
def des():
    return json.loads(G.design_json())


def test_design_hash_matches_registration():
    text = G.design_json()
    assert G.design_sha256(text) == G.REGISTERED_DESIGN_SHA256
    assert G.REGISTERED_DESIGN_SHA256 in (ROOT / "R29_SERIES26.md").read_text(encoding="utf-8")


def test_scan_hashes_match_registration():
    reg = (ROOT / "R29_SERIES26.md").read_text(encoding="utf-8")
    for page, (_, _, sha) in G.SCANS.items():
        assert f"{page} `{sha}`" in reg


def test_units():
    assert G.units("qokchdy") == ["q", "o", "k", "ch", "d", "y"]
    assert G.units("cthy") == ["cth", "y"]
    assert G.units("shckhey") == ["sh", "ckh", "e", "y"]
    assert G.units("aiin") == ["a", "i", "i", "n"]


def test_split_line_separators():
    items, seps = G.split_line("<%>kor,cholfy.shofchy.dal,m")
    assert items == ["kor", "cholfy", "shofchy", "dal", "m"]
    assert seps == [",", ".", ".", ",", "|"]


def test_instance_rules():
    lines = [G.Line("f58r", "f58r.x", ("ab", "okal", "dy", "o?l", "ykor", "qo"), (".", ".", ",", ".", ".", "|"))]
    inst = G.instances(lines)
    words = {x.word_index for x in inst}
    # word 0 and 5: line edges; word 2: comma after; word 3: '?'; word 1 and 4 eligible
    assert words == {1, 4}
    pos = [(x.glyph, x.position) for x in inst if x.word_index == 1]
    assert pos == [("o", "I"), ("k", "M"), ("a", "M"), ("l", "F")]


def test_quotas():
    q = G.quotas({"f58r": 3, "f58v": 50}, {"f58r": 40, "f58v": 2}, 60)
    assert q["f58r"] == 3 and q["f58v"] == 2 and sum(q.values()) == 5
    q = G.quotas({p: 100 for p in G.PAGES}, {p: 100 for p in G.PAGES}, 60)
    assert set(q.values()) == {10}


def test_design_page_matched_and_disjoint(des):
    inst = {t["iid"]: t for t in des["tasks"]}
    for name, c in des["comparisons"].items():
        assert len(set(c["a"])) == len(c["a"]) and len(set(c["b"])) == len(c["b"])
        assert not set(c["a"]) & set(c["b"])
        if c["kind"] != "negative":
            assert len(c["a"]) == len(c["b"]) == G.N_PER_CLASS
            pa = Counter(inst[i]["page"] for i in c["a"])
            pb = Counter(inst[i]["page"] for i in c["b"])
            assert pa == pb, name
            ga, gb = c["A"], c["B"]
            for i in c["a"]:
                t = inst[i]
                assert t["glyph"] == ga[0]
                n = len(t["units"])
                assert {"I": t["unit_index"] == 0, "F": t["unit_index"] == n - 1,
                        "M": 0 < t["unit_index"] < n - 1}[ga[1]]
            for i in c["b"]:
                assert inst[i]["glyph"] == gb[0]
        else:
            src = des["comparisons"][c["source"]]["b"]
            assert sorted(c["a"] + c["b"]) == sorted(src)
            assert abs(len(c["a"]) - len(c["b"])) <= len(G.PAGES)


def test_duplicates_hidden_in_second_half(des):
    tasks = des["tasks"]
    half = (len(tasks) - G.N_DUPLICATES) // 2
    dups = [k for k, t in enumerate(tasks) if t["dup_of_iid"]]
    assert len(dups) == G.N_DUPLICATES and min(dups) >= half
    first_pos = {t["iid"]: k for k, t in enumerate(tasks) if not t["dup_of_iid"]}
    for k in dups:
        assert first_pos[tasks[k]["iid"]] < half
    assert len(first_pos) == len(tasks) - G.N_DUPLICATES


# ----------------------------------------------------------------------------------------------------------------
def _glyph(kind, rng):
    img = np.zeros((100, 100), np.uint8)
    cx, cy, r = 50 + int(rng.normal(0, 2)), 50 + int(rng.normal(0, 2)), int(10 + rng.normal(0, 0.6))
    cv2.circle(img, (cx, cy), r, 255, 2)
    if kind == "stroke":
        cv2.line(img, (cx + r, cy - r), (cx + r + 1, cy + r), 255, 2)
    return img


def _feats(kind, n, rng):
    box = {"x0": 10, "y0": 10, "x1": 90, "y1": 90}
    return np.array([S.features(S.glyph_mask(_glyph(kind, rng), box), 60.0) for _ in range(n)])


def test_features_shape_and_mask():
    rng = np.random.default_rng(0)
    f = _feats("o", 1, rng)[0]
    assert f.shape == (S.N_FEATURES,) and np.all(np.isfinite(f))
    assert S.glyph_mask(np.zeros((50, 50), np.uint8), {"x0": 1, "y0": 1, "x1": 40, "y1": 40}) is None
    speck = np.zeros((50, 50), np.uint8)
    speck[10:13, 10:13] = 255          # 9 px < MIN_COMPONENT
    assert S.glyph_mask(speck, {"x0": 0, "y0": 0, "x1": 50, "y1": 50}) is None


def test_classifier_detects_categorical_and_not_null():
    rng = np.random.default_rng(1)
    t = S.perm_test(_feats("o", 50, rng), _feats("stroke", 50, rng), np.random.default_rng(2), n_perm=29)
    assert t.auc > 0.95 and t.p == pytest.approx(1 / 30)
    t0 = S.perm_test(_feats("o", 50, rng), _feats("o", 50, rng), np.random.default_rng(3), n_perm=29)
    assert t0.auc < 0.8 and t0.p > 1 / 30


def test_holm():
    adj = S.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adj["a"] == pytest.approx(0.03) and adj["c"] == pytest.approx(0.06) and adj["b"] == pytest.approx(0.06)


def test_iou_and_line_height():
    assert S.iou({"x0": 0, "y0": 0, "x1": 10, "y1": 10}, {"x0": 0, "y0": 0, "x1": 10, "y1": 10}) == 1.0
    assert S.iou({"x0": 0, "y0": 0, "x1": 10, "y1": 10}, {"x0": 5, "y0": 0, "x1": 15, "y1": 10}) == pytest.approx(1 / 3)
    assert S.line_height([100 + 60 * i for i in range(12)]) == 60
    with pytest.raises(ValueError):
        S.line_height([100, 160, None, 280])


def test_decide_rules():
    tests = {"C1_o_IM": {"kind": "test", "auc": 0.95, "p": 0.001},
             "C2_y_IF": {"kind": "test", "auc": 0.70, "p": 0.001},
             "C3_d_IM": {"kind": "test", "auc": 0.55, "p": 0.4},
             "C4_l_IF": {"kind": "test"},
             "C5_a_IM": {"kind": "test", "auc": 0.6, "p": 0.2},
             "C6_ch_IM": {"kind": "test", "auc": 0.6, "p": 0.3},
             "KP_aM_oM": {"kind": "positive", "auc": 0.99, "p": 0.001}}
    d = R.decide(tests)
    assert d["C1_o_IM"]["decision"] == "KATEGORIALNA"
    assert d["C2_y_IF"]["decision"] == "STOPNIOWA"
    assert d["C3_d_IM"]["decision"] == "BRAK RÓŻNICY"
    assert d["C4_l_IF"]["decision"] == "NIEROZSTRZYGNIĘTE"
    assert "KP_aM_oM" not in d


# ----------------------------------------------------------------------------------------------------------------
def _complete(des, sha):
    return {"schema": A.SCHEMA, "design_sha256": sha,
            "line_starts": {ln["line_id"]: {"x": 300.0, "y": 300.0} for ln in des["lines"]},
            "boxes": {t["task"]: {"x0": 400.0, "y0": 400.0, "x1": 420.0, "y1": 430.0} for t in des["tasks"]}}


def test_annotation_validation(des):
    sha = G.REGISTERED_DESIGN_SHA256
    ok = _complete(des, sha)
    A.validate(ok, des, sha)
    for mutate in (lambda d: d.update(schema="x"), lambda d: d.update(design_sha256="0" * 64),
                   lambda d: d["boxes"].pop(des["tasks"][0]["task"]),
                   lambda d: d["line_starts"].pop(des["lines"][0]["line_id"]),
                   lambda d: d["boxes"].update({des["tasks"][1]["task"]: {"skip": 7}}),
                   lambda d: d["boxes"].update({des["tasks"][2]["task"]: {"x0": 5, "y0": 5, "x1": 4, "y1": 9}}),
                   lambda d: d["boxes"].update({des["tasks"][3]["task"]: {"x0": 5, "y0": 5, "x1": 9e9, "y1": 9}}),
                   lambda d: d["boxes"].update({"T9999": {"skip": 1}})):
        bad = json.loads(json.dumps(ok))
        mutate(bad)
        with pytest.raises(ValueError):
            A.validate(bad, des, sha)
    part = json.loads(json.dumps(ok))
    part["boxes"].pop(des["tasks"][0]["task"])
    A.validate(part, des, sha, strict=False)


def test_builder_template_and_escaping():
    tpl = B.TEMPLATE.read_text(encoding="utf-8")
    assert tpl.count("/*__DESIGN__*/") == 1 and tpl.count("/*__SCANS__*/") == 1
    assert "</" not in B.safe_json({"a": "</script>"})


def test_report_renders(tmp_path, monkeypatch):
    names = list(MR.NAMES)
    tests = {k: {"kind": "test" if k.startswith("C") else ("positive" if k.startswith("KP") else "negative"),
                 "n_valid_a": 60, "n_valid_b": 58, "auc": 0.6, "p": 0.2} for k in names}
    an = {"annotations_sha256": "a" * 64, "n_valid_instances": 800, "series_decision": "ROZSTRZYGNIĘTE",
          "gates": {"G1": {"auc": 0.97, "p": 0.001, "passed": True},
                    "G2": {"KN1_oM_split": {"auc": 0.5, "p": 0.6}, "KN2_yF_split": {"auc": 0.45, "p": 0.8},
                           "passed": True},
                    "G3": {"pairs_both_boxed": 38, "median_iou": 0.8, "passed": True},
                    "G4": {"passed": True, "line_height_px": {p: 60.0 for p in G.PAGES}}},
          "tests": tests, "decisions": R.decide(tests),
          "counts": {"KATEGORIALNA": 0, "STOPNIOWA": 0, "BRAK RÓŻNICY": 6, "NIEROZSTRZYGNIĘTE": 0},
          "ES26_1": {k: {n: 0.1 for n in S.SCALAR_NAMES[:6]} for k in names},
          "ES26_2": {k: {"d_box_area_h2": 0.05} for k in names},
          "ES26_3": {"skips_total": 3, "empty_masks": 0, "skip_reasons": {"1": 1, "2": 1, "3": 1},
                     "median_ms_per_task": 4200.0},
          "ES26_4": {k: {"auc_scalars": 0.55, "auc_hog": 0.6} for k in names},
          "predictions": {"1_G1": True, "2_G2": True}, "predictions_hit": 2}
    dry = {"n_instances": 820, "n_perm": 199, "n_test_p_below_005": 0}
    des = {"design_sha256": "b" * 64, "tasks": 867, "unique_instances": 827, "duplicates": 40, "lines": 276}
    text = MR.render(an, dry, des)
    assert "BRAK RÓŻNICY" in text and "0,970" in text and "Trafione 2 z 2" in text


def test_min_valid_rule_d2(des):
    assert R.min_valid(60) == 45
    for name in G.NEGATIVE:
        c = des["comparisons"][name]
        assert R.min_valid(len(c["a"])) <= len(c["a"]) and R.min_valid(len(c["b"])) <= len(c["b"])
        assert R.min_valid(len(c["a"])) >= 0.75 * len(c["a"])
