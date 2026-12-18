"""Series 15 runner (registration R19, R19_SERIES15.md): text-free plant images vs page text.

    python -m analysis.run_series15 --stage images     # download (IIIF 1024 px), masks, QC sheets, DINOv2 vectors
    python -m analysis.run_series15 --stage qc         # needs committed data/s15_qc/qc_labels.json -> exclusions
    python -m analysis.run_series15 --stage vcheck     # V-CHECK triplets + sheets; key SHA-256 only (key stays local)
    python -m analysis.run_series15 --stage vreveal    # needs committed ratings -> V-CHECK result
    python -m analysis.run_series15 --stage check      # pages after QC, blocks, arrangements, K-SS model
    python -m analysis.run_series15 --stage calibrate  # K1, K-SS, K2, K3 variants (null N-CS)
    python -m analysis.run_series15 --stage vms        # decision on VMS (needs committed calibration) + auxiliaries
    python -m analysis.run_series15 --stage report

Gate: the commit that introduced R19_SERIES15.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact.
Downloaded images (data/illustrations_cache/) and the QC / V-CHECK sheets (results/series15/sheets/) are not committed.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402

import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis import s12_core as C12  # noqa: E402
from analysis import s13_codicology as K  # noqa: E402
from analysis import s14_imagetext as X  # noqa: E402
from analysis import s15_imagetext as Y  # noqa: E402
from analysis.paths import DATA, RESULTS, ROOT, sha256, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import rng_for  # noqa: E402

PREREG = ROOT / "R19_SERIES15.md"
OUT = RESULTS / "series15"
CACHE = OUT / "cache"
SHEETS = OUT / "sheets"
IMG_DIR = OUT / "images"
QC_LABELS = DATA / "s15_qc" / "qc_labels.json"
VC_DIR = DATA / "s15_vcheck"
VC_KEY = VC_DIR / "key.json"
VC_RATINGS = VC_DIR / "ratings.json"
STAGES = ("images", "qc", "vcheck", "vreveal", "check", "calibrate", "vms", "report")
N_PERM_VMS = 10_000
N_PERM_CAL = 1000
N_SEEDS = 1000
CHUNK = 25
N_VCHECK = 40
MAX_EXCLUDED = 23
SHEET_ROWS = 4
TILE = 360


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series15.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def cached(sub: str, label: str, fn):
    p = CACHE / sub / (re.sub(r"[^A-Za-z0-9._-]+", "_", label) + ".json")
    if p.exists():
        return R8.load(p)
    res = fn()
    R8.dump(p, res)
    return res


def _pool_map(fn, jobs, workers: int):
    if workers <= 1 or len(jobs) <= 1:
        return [fn(j) for j in jobs]
    with mp.get_context("fork").Pool(workers) as pool:
        return list(pool.imap(fn, jobs, chunksize=1))


# ==================================================================================================================
# images
# ==================================================================================================================
def _records() -> list[dict]:
    if sha256(X.FEATURES_META) != X.SHA_META or sha256(X.FEATURES) != X.SHA_FEATURES:
        raise RuntimeError("series-7 image metadata differ from the registered hashes")
    meta = json.loads(X.FEATURES_META.read_text(encoding="utf-8"))
    recs = [r for r in meta["records"] if r["pool"] == "VMS-H"]
    if len(recs) != 119:
        raise RuntimeError(f"expected 119 herbal records, found {len(recs)}")
    for r in recs:
        if "!512,512" not in r["url"]:
            raise RuntimeError(f"unexpected IIIF url {r['url']}")
    return recs


def _label(img: np.ndarray, text: str) -> np.ndarray:
    import cv2
    out = img.copy()
    cv2.putText(out, text, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(out, text, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1, cv2.LINE_AA)
    return out


def _fit_h(img: np.ndarray, h: int) -> np.ndarray:
    import cv2
    w = int(round(img.shape[1] * h / img.shape[0]))
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)


def _sheet(rows: list[list[np.ndarray]], path) -> None:
    from PIL import Image
    widths = [sum(t.shape[1] for t in r) + 8 * (len(r) - 1) for r in rows]
    W, H = max(widths), sum(r[0].shape[0] for r in rows) + 8 * (len(rows) - 1)
    can = np.full((H, W, 3), 255, np.uint8)
    y = 0
    for r in rows:
        x = 0
        for t in r:
            can[y:y + t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1] + 8
        y += r[0].shape[0] + 8
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(can).save(path)


def stage_images(workers: int) -> dict:
    from illustration_analysis import embed as E
    from illustration_analysis import images as I
    from illustration_analysis import s15_mask as M
    recs = _records()
    P_img, B_img, meta, tiles = [], [], [], []
    for r in recs:
        url = r["url"].replace("!512,512", "!1024,1024")
        path = I.download(url)
        img = I.load_rgb(path)
        m = M.plant_mask(img)
        p = M.render_p(img, m)
        b = M.render_b(img, m)
        status = "ok" if p is not None else "mask_empty"
        P_img.append(p if p is not None else np.full((M.SIZE, M.SIZE, 3), M.FILL, np.uint8))
        B_img.append(b)
        meta.append({"doc": r["doc"], "url": url, "sha256": sha256(path), "shape": list(img.shape), "status": status,
                     "box": M.plant_box(m), "stats": m["stats"], "parchment_lab": m["parchment_lab"]})
        prev = M.render_p(img, m, TILE) if p is not None else np.full((TILE, TILE, 3), M.FILL, np.uint8)
        tiles.append([_label(_fit_h(img, TILE), r["doc"]), _label(prev, "IMG-P"),
                      _label(_fit_h(b, TILE), "IMG-B")])
        log(f"images: {r['doc']} {status} plant {m['stats']['plant_share']:.3f} text {m['stats']['text_share']:.3f}")
    rev = X.MODEL_REVISION
    dino = E.Dino(rev)
    P = dino(P_img)
    B = dino(B_img)
    for k, mt in enumerate(meta):
        if mt["status"] != "ok":
            P[k] = np.nan
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(IMG_DIR / "vectors.npz", docs=np.array([m["doc"] for m in meta]), P=P.astype(np.float32),
             B=B.astype(np.float32))
    for i in range(0, len(tiles), SHEET_ROWS):
        _sheet(tiles[i:i + SHEET_ROWS], SHEETS / "qc" / f"qc_{i // SHEET_ROWS + 1:02d}.png")
    out = {"n_pages": len(meta), "model_revision": rev, "n_mask_empty": sum(m["status"] != "ok" for m in meta),
           "pages": meta, "vectors_sha256": sha256(IMG_DIR / "vectors.npz"),
           "n_qc_sheets": (len(tiles) + SHEET_ROWS - 1) // SHEET_ROWS}
    R8.dump(IMG_DIR / "images.json", out)
    log(f"images: {out['n_pages']} pages, {out['n_mask_empty']} empty masks, {out['n_qc_sheets']} QC sheets")
    return out


# ==================================================================================================================
# QC
# ==================================================================================================================
def _vectors() -> dict:
    require_committed("results/series15/images/vectors.npz", "series-15 image vectors")
    z = np.load(IMG_DIR / "vectors.npz")
    return {"docs": [str(d) for d in z["docs"]], "P": z["P"].astype(float), "B": z["B"].astype(float)}


def stage_qc(workers: int) -> dict:
    require_committed("results/series15/images/images.json", "images stage")
    require_committed("data/s15_qc/qc_labels.json", "QC labels")
    im = R8.load(IMG_DIR / "images.json")
    lab = json.loads(QC_LABELS.read_text(encoding="utf-8"))
    docs = [p["doc"] for p in im["pages"]]
    if sorted(lab["labels"]) != sorted(docs):
        raise RuntimeError("QC labels do not cover exactly the 119 pages")
    allowed = {"text": {0, 1, 2}, "plant": {0, 1, 2}, "edge": {0, 1}, "multi": {1, 2}}
    for d, v in lab["labels"].items():
        for key, ok in allowed.items():
            if v.get(key) not in ok:
                raise RuntimeError(f"QC label {key} of {d} invalid: {v.get(key)}")
    status = {p["doc"]: p["status"] for p in im["pages"]}
    for d, s in status.items():
        if s != "ok" and lab["labels"][d]["plant"] != 2:
            raise RuntimeError(f"{d}: empty mask must be labelled plant = 2")
    excl = sorted((d for d, v in lab["labels"].items() if v["text"] == 2 or v["plant"] == 2), key=docs.index)
    keep = [d for d in docs if d not in excl]
    keep_strict = [d for d in keep if lab["labels"][d]["plant"] == 0]
    cnt = {k: dict(Counter(v[k] for v in lab["labels"].values())) for k in allowed}
    out = {"n_pages": len(docs), "excluded": excl, "n_excluded": len(excl), "keep": keep, "n_keep": len(keep),
           "keep_strict": keep_strict, "n_keep_strict": len(keep_strict), "label_counts": cnt,
           "input_adequate": len(excl) <= MAX_EXCLUDED, "labels_sha256": sha256(QC_LABELS)}
    R8.dump(OUT / "qc.json", out)
    log(f"qc: excluded {len(excl)} ({excl}); adequate {out['input_adequate']}")
    return out


# ==================================================================================================================
# data for the association stages
# ==================================================================================================================
_D = None


def _data(strict: bool = False) -> dict:
    global _D
    key = "strict" if strict else "main"
    if _D is None:
        _D = {}
    if key not in _D:
        from analysis.controls import vms
        c = vms("all")
        u = K.units(c)
        h0 = X.herbal_pages(c, u)
        v = _vectors()
        if v["docs"] != h0["docs"]:
            raise RuntimeError("vector order differs from the herbal page order")
        qc = R8.load(OUT / "qc.json")
        h = Y.subset(h0, qc["keep_strict"] if strict else qc["keep"], {"P": v["P"], "B": v["B"], "F": h0["full"]})
        if np.isnan(h["P"]).any():
            raise RuntimeError("kept page without IMG-P vector")
        _D[key] = {"corpus": c, "h": h, "pages": X.page_tokens(c)}
    return _D[key]


# ==================================================================================================================
# V-CHECK
# ==================================================================================================================
def stage_vcheck(workers: int) -> dict:
    require_committed("results/series15/qc.json", "QC stage")
    from illustration_analysis import images as I
    from illustration_analysis import s15_mask as M
    d = _data()
    h = d["h"]
    mask = X.allowed_mask(h)
    S = h["P"] @ h["P"].T
    rng = rng_for("S15-VCHECK")
    cand = [k for k in range(len(h["docs"])) if mask[k].sum() >= 2]
    pick = [cand[int(i)] for i in rng.choice(len(cand), size=N_VCHECK, replace=False)]
    trip, key, rows = [], {}, []
    im = {p["doc"]: p for p in R8.load(IMG_DIR / "images.json")["pages"]}
    prev_cache: dict[str, np.ndarray] = {}

    def prev(doc):
        if doc not in prev_cache:
            img = I.load_rgb(I.download(im[doc]["url"]))
            prev_cache[doc] = M.render_p(img, M.plant_mask(img), TILE)
        return prev_cache[doc]
    for n, a in enumerate(pick, 1):
        part = np.where(mask[a])[0]
        nn = int(part[np.argmax(S[a, part])])
        others = [j for j in part if j != nn]
        rnd = int(others[int(rng.integers(0, len(others)))])
        if rng.random() < 0.5:
            A, B, nn_side = nn, rnd, "A"
        else:
            A, B, nn_side = rnd, nn, "B"
        trip.append({"i": n, "anchor": h["docs"][a], "A": h["docs"][A], "B": h["docs"][B]})
        key[str(n)] = nn_side
        rows.append([_label(prev(h["docs"][a]), f"#{n} anchor"), _label(prev(h["docs"][A]), "A"),
                     _label(prev(h["docs"][B]), "B")])
    for i in range(0, len(rows), SHEET_ROWS):
        _sheet(rows[i:i + SHEET_ROWS], SHEETS / "vcheck" / f"vcheck_{i // SHEET_ROWS + 1:02d}.png")
    VC_DIR.mkdir(parents=True, exist_ok=True)
    blob = json.dumps({"key": key}, sort_keys=True).encode()
    VC_KEY.write_bytes(blob)
    out = {"n": len(trip), "triplets": trip, "key_sha256": hashlib.sha256(blob).hexdigest(),
           "instruction": "Wybierz kandydata (A albo B) botanicznie bardziej podobnego do kotwicy: kształt liści, "
                          "korzeń, kwiaty, pokrój. Nie otwieraj pliku klucza przed commitem ocen."}
    R8.dump(OUT / "vcheck.json", out)
    log(f"vcheck: {len(trip)} triplets; key sha256 {out['key_sha256']} (key file not printed)")
    return out


def stage_vreveal(workers: int) -> dict:
    require_committed("results/series15/vcheck.json", "V-CHECK triplets")
    require_committed("data/s15_vcheck/ratings.json", "V-CHECK ratings")
    vc = R8.load(OUT / "vcheck.json")
    blob = VC_KEY.read_bytes()
    if hashlib.sha256(blob).hexdigest() != vc["key_sha256"]:
        raise RuntimeError("V-CHECK key differs from the committed hash")
    key = json.loads(blob)["key"]
    rt = json.loads(VC_RATINGS.read_text(encoding="utf-8"))["ratings"]
    if sorted(rt) != sorted(key):
        raise RuntimeError("ratings do not cover all triplets")
    hits = sum(1 for k in key if rt[k] == key[k])
    from scipy.stats import binomtest
    lo, hi = C12.clopper_pearson(hits, len(key))
    out = {"n": len(key), "nn_chosen": hits, "share": hits / len(key), "cp_lo": lo, "cp_hi": hi,
           "p_one_sided": float(binomtest(hits, len(key), 0.5, alternative="greater").pvalue),
           "key": key, "ratings": rt, "ratings_sha256": sha256(VC_RATINGS)}
    R8.dump(OUT / "vcheck_result.json", out)
    log(f"vreveal: NN chosen {hits}/{len(key)}")
    return out


# ==================================================================================================================
# check
# ==================================================================================================================
def stage_check(workers: int) -> dict:
    require_committed("results/series15/qc.json", "QC stage")
    require_committed("results/series15/vcheck_result.json", "V-CHECK result")
    qc = R8.load(OUT / "qc.json")
    d = _data()
    h = d["h"]
    tst = Y.Tester(h, h["P"], "CS")
    model = Y.kss_model(h, h["P"])
    lab = Y.k3_groups(h["P"], rng_for("S15-CHECK-K3"))
    out = {"n_pages": len(h["docs"]), "input_adequate": qc["input_adequate"], "blocks": Y.block_report(h),
           "strata": dict(Counter(h["strata"])), "n_allowed_pairs": int(X.allowed_mask(h).sum() // 2),
           "n_rows_B": int(tst.rows.size),
           "kss": {"phi": model["phi"], "explained_variance_20pc": model["explained"],
                   "n_quires": len(model["mu"])},
           "k3_cross_quire_groups_example": Y.cross_quire_groups(h, lab),
           "passes": bool(len(h["docs"]) >= 2 * Y.K3_K)}
    R8.dump(OUT / "check.json", out)
    log(f"check: {out}")
    if not out["passes"]:
        raise RuntimeError("check failed")
    return out


def require_check() -> None:
    require_committed("results/series15/check.json", "check stage")
    if not R8.load(OUT / "check.json")["passes"]:
        raise RuntimeError("check did not pass")


# ==================================================================================================================
# calibrate
# ==================================================================================================================
def _row(i, r):
    return {"i": i, "p_A": r["p_A"], "p_B": r["p_B"], "p_holm_A": r["p_holm_A"], "p_holm_B": r["p_holm_B"]}


def _k1_job(start):
    def run():
        d = _data()
        h = d["h"]
        tst = Y.Tester(h, h["P"], "CS")
        res = []
        for i in range(start, min(N_SEEDS, start + CHUNK)):
            pg = Y.k1_pages(d["pages"], h, rng_for(f"S15-K1|{i}"))
            res.append(_row(i, tst.test(X.text_sim(pg, h["docs"]), N_PERM_CAL, f"S15-K1-PERM|{i}")))
        return res
    return cached("k1", str(start), run)


def _kss_job(start):
    def run():
        d = _data()
        h = d["h"]
        model = Y.kss_model(h, h["P"])
        T1 = X.text_sim(d["pages"], h["docs"])
        res = []
        for i in range(start, min(N_SEEDS, start + CHUNK)):
            V = Y.kss_vectors(h, model, rng_for(f"S15-KSS|{i}"))
            res.append(_row(i, Y.Tester(h, V, "CS").test(T1, N_PERM_CAL, f"S15-KSS-PERM|{i}")))
        return res
    return cached("kss", str(start), run)


_TAB = None


def _table():
    global _TAB
    if _TAB is None:
        _TAB = X.edit_table(_data()["corpus"])
    return _TAB


def _k2_job(start):
    def run():
        d = _data()
        h = d["h"]
        tst = Y.Tester(h, h["P"], "CS")
        res = []
        for i in range(start, min(N_SEEDS, start + CHUNK)):
            g = X.k2_corpus(d["corpus"], _table(), rng_for(f"S15-K2|{i}"), f"VMS-K2-{i}")
            res.append(_row(i, tst.test(X.text_sim(X.page_tokens(g), h["docs"]), N_PERM_CAL, f"S15-K2-PERM|{i}")))
        return res
    return cached("k2", str(start), run)


def _k3_job(spec):
    variant, start = spec

    def run():
        d = _data()
        h = d["h"]
        tst = Y.Tester(h, h["P"], "CS")
        res = []
        for i in range(start, min(N_SEEDS, start + CHUNK)):
            pg, ncq = Y.k3_pages(d["pages"], h, h["P"], variant, _table(), rng_for(f"S15-K3|{variant}|{i}"))
            r = tst.test(X.text_sim(pg, h["docs"]), N_PERM_CAL, f"S15-K3-PERM|{variant}|{i}")
            res.append({**_row(i, r), "cross_quire_groups": ncq})
        return res
    return cached("k3", f"{variant}|{start}", run)


def _axes(rows: list[dict], key: str) -> dict:
    return C12.axes(sum(1 for r in rows if r[key] < 0.01), len(rows), 0.01)


def _control_summary(rows: list[dict]) -> dict:
    ok = {"OGRANICZONA", "ZWALIDOWANA"}
    out = {"n": len(rows), "S_A": _axes(rows, "p_A"), "S_B": _axes(rows, "p_B"),
           "rule_alarms": sum(1 for r in rows if r["p_holm_A"] < 0.01 and r["p_holm_B"] < 0.01)}
    out["passes"] = out["S_A"]["strength"] in ok and out["S_B"]["strength"] in ok
    return out


def stage_calibrate(workers: int) -> dict:
    require_check()
    starts = list(range(0, N_SEEDS, CHUNK))
    k1 = [r for ch in _pool_map(_k1_job, starts, workers) for r in ch]
    log("calibrate: K1 done")
    kss = [r for ch in _pool_map(_kss_job, starts, workers) for r in ch]
    log("calibrate: K-SS done")
    k2 = [r for ch in _pool_map(_k2_job, starts, workers) for r in ch]
    log("calibrate: K2 done")
    jobs = [(v, s) for v in Y.K3_VARIANTS for s in starts]
    by: dict = {}
    for (v, s), ch in zip(jobs, _pool_map(_k3_job, jobs, workers)):
        by.setdefault(v, []).extend(ch)
    k3 = {}
    for v, rows in by.items():
        n = len(rows)
        k3[v] = {"n": n, "power_rule": sum(1 for r in rows if r["p_holm_A"] < 0.01 and r["p_holm_B"] < 0.01) / n,
                 "power_A": sum(1 for r in rows if r["p_holm_A"] < 0.01) / n,
                 "power_B": sum(1 for r in rows if r["p_holm_B"] < 0.01) / n,
                 "cross_quire_groups_median": float(np.median([r["cross_quire_groups"] for r in rows]))}
    log("calibrate: K3 done")
    out = {"K1": _control_summary(k1), "K-SS": _control_summary(kss), "K2": _control_summary(k2), "K3": k3}
    out["controls_pass"] = all(out[c]["passes"] for c in ("K1", "K-SS", "K2"))
    out["power_exact2"] = k3["EXACT2"]["power_rule"]
    R8.dump(OUT / "calibration.json", out)
    log(f"calibrate: K1 {out['K1']['passes']} K-SS {out['K-SS']['passes']} K2 {out['K2']['passes']} "
        f"power EXACT2 {out['power_exact2']}")
    return out


# ==================================================================================================================
# vms
# ==================================================================================================================
def stage_vms(workers: int) -> dict:
    require_check()
    require_committed("results/series15/calibration.json", "calibration results")
    cal = R8.load(OUT / "calibration.json")
    qc = R8.load(OUT / "qc.json")
    d = _data()
    h, c = d["h"], d["corpus"]
    docs = h["docs"]
    T1 = X.text_sim(d["pages"], docs)
    main = Y.Tester(h, h["P"], "CS").test(T1, N_PERM_VMS, "S15-PERM|T1|P|CS")
    T2 = X.jaccard_matrix([X.para_first(c).get(p, set()) for p in docs])
    T2p = Y.t2p_matrix(c, docs)
    T3 = X.cos_matrix(X.tfidf(X.bigrams(d["pages"]), docs, 0))
    aux = {}
    for name, T, img, null in (("T1|B|CS", T1, "B", "CS"), ("T1|F|CS", T1, "F", "CS"), ("T1|P|Q", T1, "P", "Q"),
                               ("T1|P|S14", T1, "P", "S14"), ("T2|P|CS", T2, "P", "CS"), ("T2p|P|CS", T2p, "P", "CS"),
                               ("T3|P|CS", T3, "P", "CS"), ("T3|B|CS", T3, "B", "CS")):
        aux[name] = Y.Tester(h, h[img], null).test(T, N_PERM_VMS, f"S15-PERM|{name}")
        log(f"vms aux {name}: S_A {aux[name]['S_A']:.4f} p {aux[name]['p_A']:.4f}; S_B {aux[name]['S_B']:.4f} "
            f"p {aux[name]['p_B']:.4f}")
    ds = _data(strict=True)
    hs = ds["h"]
    strict = Y.Tester(hs, hs["P"], "CS").test(X.text_sim(ds["pages"], hs["docs"]), N_PERM_VMS, "S15-PERM|T1|P|CS|strict")
    sens = {"strict_plant0": strict, "partial_control_B": Y.partial_sa(h, h["P"], h["B"], T1),
            "T2_zero_jaccard_share": Y.zero_share(T2, h), "T2p_zero_share": Y.zero_share(T2p, h)}
    det = main["p_holm_A"] < 0.01 and main["p_holm_B"] < 0.01
    ok = cal["controls_pass"]
    if not qc["input_adequate"]:
        decision = "NIEROZSTRZYGNIĘTE"
    elif det and ok:
        decision = "WYKRYTA ZGODNOŚĆ"
    elif not det and ok and cal["power_exact2"] >= 0.8:
        decision = "NIEWYKRYTA"
    else:
        decision = "NIEROZSTRZYGNIĘTE"
    top = []
    if det:
        from scipy.stats import rankdata
        tst = Y.Tester(h, h["P"], "CS")
        iu, sel = tst.iu, tst.pairs
        ri, rt = rankdata(tst.I[iu][sel]), rankdata(T1[iu][sel])
        ii, jj = iu[0][sel], iu[1][sel]
        for k in np.argsort(-(ri * rt))[:20]:
            a, b = docs[ii[k]], docs[jj[k]]
            top.append({"pages": [a, b], "image_sim": float(tst.I[ii[k], jj[k]]), "text_sim": float(T1[ii[k], jj[k]]),
                        "common_types": sorted(set(d["pages"][a]) & set(d["pages"][b]))[:30]})
    out = {"T1_P_CS": main, "auxiliary": aux, "sensitivity": sens, "decision": decision,
           "controls_pass": ok, "power_exact2": cal["power_exact2"], "input_adequate": qc["input_adequate"],
           "candidate_pairs": top}
    R8.dump(OUT / "vms.json", out)
    log(f"vms: S_A={main['S_A']:.4f} p={main['p_A']:.4f}; S_B={main['S_B']:.4f} p={main['p_B']:.4f}; {decision}")
    return out


def stage_report(workers: int) -> dict:
    for f in ("images/images.json", "qc.json", "vcheck.json", "vcheck_result.json", "check.json", "calibration.json",
              "vms.json"):
        require_committed(f"results/series15/{f}", f"{f}")
    subprocess.run([sys.executable, "-m", "tools.make_report_s15"], cwd=ROOT, check=True)
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series15", *sys.argv[1:]])
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=STAGES, required=True)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"images": stage_images, "qc": stage_qc, "vcheck": stage_vcheck, "vreveal": stage_vreveal,
           "check": stage_check, "calibrate": stage_calibrate, "vms": stage_vms, "report": stage_report}
    t0 = time.time()
    head = git("rev-parse", "HEAD")
    log(f"=== stage {a.stage}")
    fns[a.stage](a.workers)
    entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
    if a.stage in man["stages"]:
        man.setdefault("history", []).append({"stage": a.stage, **man["stages"][a.stage]})
    man["stages"][a.stage] = entry
    R8.dump(man_path, man)


if __name__ == "__main__":
    main()
