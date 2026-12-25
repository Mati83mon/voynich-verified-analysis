"""Series 27 (R30): date parsing, glyph extraction, invented scripts, attribution rules, splits, report."""
from __future__ import annotations

import numpy as np
import pytest

from analysis import run_series27 as R
from methods import s27_glyphs as GL
from methods import s27_synth as Y
from tools import make_report_s27 as MR
from tools import s27_build_pool as B


@pytest.mark.parametrize("text,expect", [
    ("sec. XV", (1400, 1499)), ("sec. XIV-XV", (1300, 1499)), ("sec. XVII in.", (1600, 1699)),
    ("12-13th century [?]", (1100, 1299)), ("Late 14th century", (1300, 1399)), ("1329 (Mart. 1045)", (1329, 1329)),
    ('["um 1455/60"]', (1455, 1455)), ("secc. XV-XVI", (1400, 1599)), ("s.d.", None), ("928", (928, 928)),
])
def test_parse_date(text, expect):
    assert B.parse_date(text) == expect


def test_overlap_window():
    assert B.overlaps((1400, 1499), B.WINDOW) and not B.overlaps((900, 999), B.WINDOW)
    assert B.overlaps((1100, 1299), B.WINDOW)


def _text_page(seed=0, banner=False):
    rng = np.random.default_rng(seed)
    g = np.full((1200, 900), 200, np.uint8)
    for y in range(150, 850, 40):
        for x in range(100, 800, 30):
            g[y:y + 18, x:x + 3] = 40
            if rng.random() < 0.5:
                g[y + 8:y + 11, x:x + 12] = 40
    if banner:
        g[1080:, :] = 208
        g[1120:1140, 100:800:6] = 20          # banner "text"
    return g


def test_page_region_drops_bottom_banner():
    g = _text_page(banner=True)
    x0, y0, x1, y1 = GL.page_region(g)
    assert y1 <= int((1 - GL.EDGE_BOTTOM) * g.shape[0])
    pg = GL.page_glyphs(g)
    assert len(pg.crops) > 100
    assert (pg.boxes[:, 1] + pg.boxes[:, 3]).max() <= y1


def test_crop_canvas_and_size_kept():
    g = _text_page()
    pg = GL.page_glyphs(g, np.random.default_rng(1), 50)
    assert pg.crops.shape[1:] == (GL.CANVAS, GL.CANVAS) and pg.crops.dtype == np.uint8
    assert len(pg.crops) == 50
    assert (pg.crops < 128).any(axis=(1, 2)).all()


def test_prepare_never_enlarges():
    small = np.zeros((100, 80), np.uint8)
    assert GL.prepare(small).shape == (100, 80)
    assert max(GL.prepare(np.zeros((5000, 3000), np.uint8)).shape) == 2500


def test_invented_pages_deterministic_and_textlike():
    a, b = Y.page(3, 1), Y.page(3, 1)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, Y.page(4, 1))
    assert GL.text_stats(GL.prepare(a))["is_text"]


def test_attribute_rules():
    tau = {"A": 0.2, "B": 0.3}
    assert R.attribute({"A": 0.25, "B": 0.35}, tau, ["A", "B"]) == ("ŻADNA", [])
    assert R.attribute({"A": 0.19, "B": 0.25}, tau, ["A", "B"])[0] == "B"       # 0.83 < 0.95
    assert R.attribute({"A": 0.10, "B": 0.25}, tau, ["A", "B"])[0] == "A"
    assert R.attribute({"A": 0.10, "B": 0.25}, tau, ["B"])[0] == "B"


def test_nn_dist():
    ref = np.eye(3, dtype=np.float32)
    q = np.array([[1, 0, 0], [0.6, 0.8, 0]], np.float32)
    assert np.allclose(R.nn_dist(q, ref), [0.0, 0.2])


def _fake_pool():
    trad = {}
    for t in ("LAT", "GRC"):
        mss = []
        for i in range(16):
            lib = ("vat" if i < 8 else "hd") if t == "LAT" else "vat"
            mss.append({"shelfmark": f"{t}{i:02d}", "library": lib})
        trad[t] = {"status": "kept", "manuscripts": mss}
    trad["SAM"] = {"status": "dropped", "manuscripts": []}
    return {"traditions": trad}


def test_split_halves_and_library_strata():
    sp = R.split(_fake_pool())
    assert set(sp) == {"LAT", "GRC"}
    for t, v in sp.items():
        assert len(v["R"]) == len(v["Q"]) == 8 and not set(v["R"]) & set(v["Q"])
    lat_hd = [m for m in sp["LAT"]["R"] if int(m[3:]) >= 8]
    assert len(lat_hd) == 4
    assert R.split(_fake_pool()) == sp


def test_vms_groups_by_hand():
    from analysis.corpus import folio_metadata
    meta = folio_metadata("ZL3b-n.txt")
    docs = [d for d in meta if meta[d].get("H") in ("1", "2")][:40]
    groups = R.vms_groups({"vms": [{"doc": d} for d in docs]})
    assert len(groups) == 10 and all(len(g) == 4 for g in groups)
    mixed = sum(len({meta[d]["H"] for d in g}) > 1 for g in groups)
    assert mixed <= 1


def test_related_pairs():
    assert frozenset(("COP", "GRC")) in R.RELATED and frozenset(("LAT", "GRC")) not in R.RELATED


def test_report_renders():
    trads = ["LAT", "GRC"]
    chk = {"traditions": {t: {"n": 16, "R": 8, "Q": 8, "wide_date": 1} for t in trads}, "dropped": ["SAM"],
           "vms_pages": 40, "vms_groups": [["f1r"]] * 10}
    ext = {t: {"pages": 64, "crops": 19000, "h_med_median": 20.0} for t in trads + ["VMS", "SYN"]}
    cal = {"C1": {"rate": 0.8, "n": 16, "passed": True}, "C2a": {"rate": 0.0, "n": 16, "passed": True},
           "C2b": {"rate": 0.0, "n": 20, "passed": True}, "per_tradition_C1": {"LAT": 0.875, "GRC": 0.75},
           "ES27_4_library": {"vat": {"correct": 4, "n": 4}, "hd": {"correct": 3, "n": 4}}}
    groups = [{"pages": ["f1r"], "attributed": "ŻADNA", "ratios": {"LAT": 1.3, "GRC": 1.6}}] * 10
    vms = {"decision": "ŻADNA Z BADANYCH TRADYCJI", "groups": groups,
           "ES27_1": {"median_ratio": {"LAT": 1.3, "GRC": 1.6}, "ranking": ["LAT", "GRC"],
                      "knn_share": {"LAT": 0.7, "GRC": 0.3}}}
    sea = {"tau_vms": 0.2, "n_manuscripts": 32, "candidates": [], "invented_ratio_min": 1.5,
           "nearest_10": [{"manuscript": "x", "tradition": "LAT", "date": "sec. XV", "ratio": 1.2}]}
    gal = {"k": 40, "nearest_tradition_totals": {"LAT": 200, "GRC": 120}}
    text = MR.render(chk, ext, cal, vms, sea, gal)
    assert "ŻADNA Z BADANYCH TRADYCJI" in text and "80,0%" in text and "**0**" in text
