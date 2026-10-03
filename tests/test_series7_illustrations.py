"""Series 7, part E: unit tests and synthetic control tests of the illustration module (no network)."""
from __future__ import annotations

import importlib.util

import numpy as np
import pytest

from illustration_analysis import analysis as A
from illustration_analysis import embed as E
from illustration_analysis import images as I
from illustration_analysis import sources as SRC


def test_plant_crop_finds_coloured_object():
    img = np.full((400, 300, 3), 250, dtype=np.uint8)
    img[100:300, 80:200] = (40, 160, 40)
    c, info = I.plant_crop(img)
    assert info["cropped"]
    x0, y0, x1, y1 = info["box"]
    assert 70 <= x0 <= 80 and 190 <= x1 <= 215 and 85 <= y0 <= 100 and 300 <= y1 <= 315


def test_plant_crop_falls_back_without_colour():
    img = np.full((200, 200, 3), 255, dtype=np.uint8)
    img[50:60, 50:150] = 0
    c, info = I.plant_crop(img)
    assert not info["cropped"] and c.shape == img.shape


def test_pad_square_and_classical_features():
    img = np.zeros((100, 50, 3), dtype=np.uint8)
    sq = I.pad_square(img)
    assert sq.shape == (224, 224, 3) and sq[0, 0, 0] == 255
    v = E.classical(sq)
    assert v.ndim == 1 and np.isclose(np.linalg.norm(v), 1.0)


def _clustered(n_labels=20, per=4, dim=32, noise=0.3, seed=0):
    rng = np.random.default_rng(seed)
    centers = rng.normal(size=(n_labels, dim))
    X, labels, works = [], [], []
    for l in range(n_labels):
        for k in range(per):
            X.append(centers[l] + noise * rng.normal(size=dim))
            labels.append(f"g{l}")
            works.append(f"w{l}_{k}")
    X = np.array(X)
    return X / np.linalg.norm(X, axis=1, keepdims=True), labels, works


def test_calibration_passes_on_structured_and_fails_on_random():
    """Synthetic control: same-label retrieval works on clustered features and not on random ones."""
    X, lab, wk = _clustered()
    r = A.retrieval_calibration(X, lab, wk, "syn", np.random.default_rng(1), min_queries=30)
    assert r["passes"] and r["recall_at_10"] > 0.9 and np.isfinite(r["t_precision_0.5"])
    Xr = np.random.default_rng(2).normal(size=X.shape)
    Xr /= np.linalg.norm(Xr, axis=1, keepdims=True)
    r2 = A.retrieval_calibration(Xr, lab, wk, "rand", np.random.default_rng(3), min_queries=30)
    assert not r2["passes"]
    r3 = A.retrieval_calibration(X[:20], lab[:20], wk[:20], "few", np.random.default_rng(4), min_queries=30)
    assert not r3["feasible"] and not r3["passes"]


def test_level1_assigns_to_nearest_pool_and_controls():
    rng = np.random.default_rng(5)
    dim = 16
    cA, cB = rng.normal(size=dim), rng.normal(size=dim)

    def around(c, n):
        X = c + 0.2 * rng.normal(size=(n, dim))
        return X / np.linalg.norm(X, axis=1, keepdims=True)
    X_ref = np.vstack([around(cA, 40), around(cB, 40)])
    pools = ["EUR-MS", "MOD-BOT"]
    pool_of = ["EUR-MS"] * 40 + ["MOD-BOT"] * 40
    res = A.level1(around(cA, 30), X_ref, pool_of, pools, rng, around(cB, 20), around(cB, 10))
    assert res["top_pool"] == "EUR-MS" and res["significant"] and res["positive_control_passes"]
    assert res["claim_allowed"]
    # the originally registered statistic (share of pages in the top pool) has very low power for homogeneous queries:
    # under permuted pool labels similar pages often still fall into one pool (reason for deviation D8)
    assert res["p_registered_share_statistic"] > 0.01


def test_level2_unreliable_when_random_plants_equally_similar():
    """The registered control: if random unrelated plants are as similar as the references, no candidates."""
    rng = np.random.default_rng(6)
    X = rng.normal(size=(200, 16))
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    meta = [{"id": f"r{i}", "title": "t", "pool": "EUR-MS"} for i in range(80)]
    vms = [{"id": f"v{i}"} for i in range(40)]
    res = A.level2(X[:40], X[40:120], X[120:200], 0.0, rng, meta, vms)
    assert not res["method_reliable_for_vms"] and res["candidates"] == []


def test_level2_reports_candidates_only_above_thresholds():
    rng = np.random.default_rng(7)
    dim = 16
    c = rng.normal(size=dim)
    vms = c + 0.05 * rng.normal(size=(20, dim))
    ref = np.vstack([c + 0.05 * rng.normal(size=(10, dim)), rng.normal(size=(70, dim))])
    mb = rng.normal(size=(80, dim))
    for M in (vms, ref, mb):
        M /= np.linalg.norm(M, axis=1, keepdims=True)
    meta = [{"id": f"r{i}", "title": "t", "pool": "EUR-MS"} for i in range(80)]
    res = A.level2(vms, ref, mb, 0.5, rng, meta, [{"id": f"v{i}"} for i in range(20)])
    assert res["method_reliable_for_vms"] and res["candidates"]
    assert all(x["similarity"] >= 0.5 and "bez identyfikacji gatunku" in x["status"] for x in res["candidates"])


def test_wellcome_titles_are_nfc_normalised():
    """Regression test: the Wellcome API returns 'Livre des simples médecines' in NFD; the pool regex is NFC."""
    import unicodedata
    title = unicodedata.normalize("NFD", "Livre des simples médecines, in French")
    rec = SRC._wellcome_record({"id": "x", "locations": [{"url": "https://i/image/L1/info.json"}],
                                "source": {"id": "w", "title": title}}, "EUR-MS")
    assert SRC.POOL_QUERIES["EUR-MS"][1].search(rec["title"])


def test_source_helpers():
    assert SRC.chn_label("Chinese Materia Medica illustration, Ming: Oenanthe javanica") == "oenanthe javanica"
    assert SRC.chn_label("Bencao Gangmu -- shellfish") is None
    m = SRC.LATIN_RE.search("Plantain or ribwort (Plantago sp.): flowering plant")
    assert m and m.group(1) == "Plantago"
    assert SRC.iiif_url("https://x/iiif/abc/") == "https://x/iiif/abc/full/!512,512/0/default.jpg"
    recs = [{"id": str(i)} for i in range(10)]
    assert len(SRC.cap(recs, 4, "c")) == 4 and SRC.cap(recs, 4, "c") == SRC.cap(recs, 4, "c")


@pytest.mark.skipif(importlib.util.find_spec("transformers") is None, reason="transformers not installed")
def test_dino_embedding_unit_norm_if_model_cached():
    import json
    from analysis.paths import RESULTS
    from huggingface_hub import try_to_load_from_cache
    meta = RESULTS / "series7" / "illustrations" / "features_meta.json"
    if not meta.exists():
        pytest.skip("part E has not been run (no recorded model revision)")
    rev = json.loads(meta.read_text(encoding="utf-8"))["revision"]
    if not isinstance(try_to_load_from_cache(E.MODEL_ID, "config.json", revision=rev), str):
        pytest.skip("DINOv2 weights of the recorded revision are not in the local cache")
    d = E.Dino(rev)
    a = np.full((224, 224, 3), 200, dtype=np.uint8)
    b = a.copy()
    b[50:150, 50:150] = (30, 140, 30)
    v = d([a, a, b])
    assert v.shape[0] == 3 and np.allclose(np.linalg.norm(v, axis=1), 1.0, atol=1e-5)
    assert v[0] @ v[1] > v[0] @ v[2]
