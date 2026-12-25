"""Series 26 runner (registration R29, R29_SERIES26.md): positional glyph shapes from hand-drawn boxes on six scans.

    python -m analysis.run_series26 --stage design                     # rebuild the task design, check its SHA-256
    python -m analysis.run_series26 --stage dryrun  --scans DIR        # random boxes on the real scans (R29 §7)
    python -m analysis.run_series26 --stage analyse --scans DIR        # needs data/s26/annotations.json (committed)
    python -m analysis.run_series26 --stage report

Gate: the commit that introduced R29_SERIES26.md must be a strict ancestor of the commit that added this file; the
registration text must still be a byte prefix of the current file; no uncommitted code; data hashes intact. The scans
are not in the repository: --scans points to a directory with <page>.jpg (tools/s26_fetch_scans.py), and every file
must have the SHA-256 registered in R29 §2.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import skimage  # noqa: E402
import sklearn  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import rng_for  # noqa: E402
from methods import s26_annot as A  # noqa: E402
from methods import s26_glyphs as G  # noqa: E402
from methods import s26_shapes as S  # noqa: E402

PREREG = ROOT / "R29_SERIES26.md"
OUT = RESULTS / "series26"
ANNOT = "data/s26/annotations.json"
STAGES = ("design", "dryrun", "analyse", "report")
MIN_VALID_SHARE = 0.75   # R29 §6 (45 of 60), deviation D2 for the halves of the negative controls
G1_AUC, ALPHA, G2_P, G3_MIN_PAIRS, G3_IOU = 0.90, 0.05, 0.01, 30, 0.50
CAT_AUC = 0.90
N_DRY_PERM = 199
DRY_TRIES = 50
_PAGES: dict = {}


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series26.py", PREREG)


def design() -> tuple[dict, str]:
    text = G.design_json()
    sha = G.design_sha256(text)
    if sha != G.REGISTERED_DESIGN_SHA256:
        raise RuntimeError(f"design SHA-256 {sha} differs from the registered {G.REGISTERED_DESIGN_SHA256}")
    return json.loads(text), sha


def load_scans(scans: Path) -> dict[str, np.ndarray]:
    out = {}
    for page in G.PAGES:
        path = scans / f"{page}.jpg"
        if not path.exists():
            raise FileNotFoundError(path)
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != G.SCANS[page][2]:
            raise RuntimeError(f"{path}: SHA-256 {got} differs from the registered {G.SCANS[page][2]}")
        grey = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        w, h = G.SCANS[page][1]
        if grey is None or grey.shape != (h, w):
            raise RuntimeError(f"{path}: unreadable or wrong size")
        out[page] = S.ink_page(grey)
    return out


# ------------------------------------------------------------------------------------------------------------------
# comparisons (shared by dryrun and analyse)
# ------------------------------------------------------------------------------------------------------------------
def _perm_job(job):
    name, Xa, Xb, label, n_perm = job
    t = S.perm_test(np.asarray(Xa), np.asarray(Xb), rng_for(label), n_perm=n_perm)
    return name, {"auc": t.auc, "p": t.p, "n_a": t.n_a, "n_b": t.n_b, "perm_mean": t.perm_mean,
                  "perm_q95": t.perm_q95}


def min_valid(n_drawn: int) -> int:
    """R29 §6 with deviation D2: at least 75% of the drawn instances of a class must be valid (45 of 60)."""
    return math.ceil(MIN_VALID_SHARE * n_drawn)


def run_tests(feats: dict[str, np.ndarray], des: dict, prefix: str, n_perm: int, workers: int) -> dict:
    jobs, out = [], {}
    for name, c in des["comparisons"].items():
        a = [feats[i] for i in c["a"] if i in feats]
        b = [feats[i] for i in c["b"] if i in feats]
        need_a, need_b = min_valid(len(c["a"])), min_valid(len(c["b"]))
        out[name] = {"kind": c["kind"], "n_valid_a": len(a), "n_valid_b": len(b), "min_valid": [need_a, need_b]}
        if len(a) < need_a or len(b) < need_b:
            out[name]["status"] = "za mało ważnych instancji"
            continue
        jobs.append((name, np.array(a).tolist(), np.array(b).tolist(), f"R29|{prefix}|{name}", n_perm))
    if workers <= 1:
        res = map(_perm_job, jobs)
    else:
        pool = mp.get_context("fork").Pool(workers)
        res = pool.imap_unordered(_perm_job, jobs)
    for name, r in res:
        out[name].update(r)
        log(f"  {name}: AUC {r['auc']:.3f} p {r['p']:.4f}")
    if workers > 1:
        pool.close()
        pool.join()
    return out


def decide(tests: dict) -> dict:
    """R29 §6."""
    ps = {k: (v["p"] if "p" in v else 1.0) for k, v in tests.items() if v["kind"] == "test"}
    adj = S.holm(ps)
    out = {}
    for k in sorted(ps):
        v = tests[k]
        if "p" not in v:
            lab = "NIEROZSTRZYGNIĘTE"
        elif adj[k] < ALPHA:
            lab = "KATEGORIALNA" if v["auc"] >= CAT_AUC else "STOPNIOWA"
        else:
            lab = "BRAK RÓŻNICY"
        out[k] = {"p_holm": adj[k], "decision": lab}
    return out


# ==================================================================================================================
def stage_design(scans: Path | None, workers: int) -> dict:
    des, sha = design()
    (OUT / "design.json").write_text(G.design_json(), encoding="utf-8")
    summ = {"design_sha256": sha, "lines": len(des["lines"]), "tasks": len(des["tasks"]),
            "duplicates": sum(1 for t in des["tasks"] if t["dup_of_iid"]),
            "unique_instances": len({t["iid"] for t in des["tasks"]}),
            "comparisons": {k: {"kind": c["kind"], "A": c["A"], "B": c["B"], "n_a": len(c["a"]), "n_b": len(c["b"]),
                                "quotas": c.get("quotas")} for k, c in des["comparisons"].items()},
            "availability": G.availability(), "cell_counts": G.cell_counts()}
    R8.dump(OUT / "design_summary.json", summ)
    return summ


def stage_dryrun(scans: Path | None, workers: int) -> dict:
    """R29 §7: random boxes (seed R29|DRY) on the real scans, fixed line height 60 px, 199 permutations."""
    if scans is None:
        raise SystemExit("--scans is required")
    des, sha = design()
    ink = load_scans(scans)
    rng = rng_for("R29|DRY")
    feats, empty = {}, 0
    for iid in sorted({t["iid"] for t in des["tasks"]}):
        page = iid.split(".")[0]
        w, h = G.SCANS[page][1]
        for _ in range(DRY_TRIES):              # R29 deviation D1: redraw until the box holds ink
            bw, bh = rng.uniform(15, 35), rng.uniform(20, 45)
            x0, y0 = rng.uniform(0.12 * w, 0.92 * w - bw), rng.uniform(0.03 * h, 0.97 * h - bh)
            m = S.glyph_mask(ink[page], {"x0": x0, "y0": y0, "x1": x0 + bw, "y1": y0 + bh})
            if m is not None:
                break
            empty += 1
        else:
            raise RuntimeError(f"{iid}: {DRY_TRIES} random boxes without ink")
        feats[iid] = S.features(m, 60.0)
    tests = run_tests(feats, des, "DRYPERM", N_DRY_PERM, workers)
    p_test = [v["p"] for v in tests.values() if v["kind"] == "test" and "p" in v]
    out = {"what": "R29 §7 dry run: random boxes, no annotations; not a result about the VMS",
           "design_sha256": sha, "n_instances": len(feats), "redrawn_empty_boxes": empty, "n_perm": N_DRY_PERM,
           "tests": tests, "decision_if_real": decide(tests),
           "n_test_p_below_005": sum(p < 0.05 for p in p_test)}
    R8.dump(OUT / "dryrun.json", out)
    return out


def stage_analyse(scans: Path | None, workers: int) -> dict:
    if scans is None:
        raise SystemExit("--scans is required")
    path = ROOT / ANNOT
    sums = (ROOT / "data" / "SHA256SUMS").read_text(encoding="utf-8")
    if ANNOT not in sums:
        raise RuntimeError(f"{ANNOT} is not listed in data/SHA256SUMS")
    if not git("log", "--format=%H", "--", ANNOT) or git("status", "--porcelain", "--", ANNOT).strip():
        raise RuntimeError(f"{ANNOT} is not committed or has uncommitted changes")
    des, sha = design()
    ann = A.load(path, des, sha, strict=True)
    ink = load_scans(scans)
    lines_of = {p: [ln["line_id"] for ln in des["lines"] if ln["page"] == p] for p in G.PAGES}

    # G4: line height per page
    hpage, g4_fail = {}, []
    for p in G.PAGES:
        ys = [None if ann.line_starts[l].get("skip") else ann.line_starts[l]["y"] for l in lines_of[p]]
        try:
            hpage[p] = S.line_height(ys)
        except ValueError as e:
            g4_fail.append(f"{p}: {e}")
    if g4_fail:
        out = {"design_sha256": sha, "gates": {"G4": {"passed": False, "detail": g4_fail}},
               "series_decision": "NIEROZSTRZYGNIĘTE (narzędzie)"}
        R8.dump(OUT / "analysis.json", out)
        return out

    # instances: first annotation of each instance; duplicates for agreement only
    first: dict[str, dict] = {}
    dup_pairs = []
    for t in des["tasks"]:
        a = ann.boxes[t["task"]]
        if t["dup_of_iid"] is None:
            first[t["iid"]] = {"task": t["task"], "ann": a, "page": t["page"]}
    for t in des["tasks"]:
        if t["dup_of_iid"] is not None:
            dup_pairs.append((first[t["iid"]]["ann"], ann.boxes[t["task"]], first[t["iid"]]["task"], t["task"]))
    feats, box_area, scal_only, skip_reason, empty, times = {}, {}, {}, {}, [], []
    for iid, rec in first.items():
        a = rec["ann"]
        times.append(a.get("ms"))
        if "skip" in a:
            skip_reason[iid] = a["skip"]
            continue
        m = S.glyph_mask(ink[rec["page"]], a)
        if m is None:
            empty.append(iid)
            continue
        h = hpage[rec["page"]]
        feats[iid] = S.features(m, h)
        box_area[iid] = (a["x1"] - a["x0"]) * (a["y1"] - a["y0"]) / h ** 2

    tests = run_tests(feats, des, "PERM", S.N_PERM, workers)
    dec = decide(tests)

    ious = [S.iou(x, y) for x, y, _, _ in dup_pairs if "skip" not in x and "skip" not in y]
    gates = {
        "G1": {"auc": tests["KP_aM_oM"].get("auc"), "p": tests["KP_aM_oM"].get("p"),
               "passed": bool("p" in tests["KP_aM_oM"] and tests["KP_aM_oM"]["auc"] >= G1_AUC
                              and tests["KP_aM_oM"]["p"] < ALPHA)},
        "G2": {k: {"auc": tests[k].get("auc"), "p": tests[k].get("p")} for k in G.NEGATIVE},
        "G3": {"pairs_both_boxed": len(ious), "median_iou": float(np.median(ious)) if ious else None},
        "G4": {"passed": True, "line_height_px": hpage},
    }
    gates["G2"]["passed"] = all("p" in tests[k] and tests[k]["p"] >= G2_P for k in G.NEGATIVE)
    gates["G3"]["passed"] = bool(len(ious) >= G3_MIN_PAIRS and np.median(ious) >= G3_IOU)
    instrument_ok = all(gates[g]["passed"] for g in ("G1", "G2", "G3", "G4"))

    # ES26-1, ES26-2, ES26-4
    es1, es2, es4 = {}, {}, {}
    for name, c in des["comparisons"].items():
        a = [i for i in c["a"] if i in feats]
        b = [i for i in c["b"] if i in feats]
        if min(len(a), len(b)) < 2:
            continue
        Xa, Xb = np.array([feats[i] for i in a]), np.array([feats[i] for i in b])
        es1[name] = {S.SCALAR_NAMES[j]: S.cohen_d(Xa[:, j], Xb[:, j]) for j in range(6)}
        es1[name]["means_a"] = {S.SCALAR_NAMES[j]: float(Xa[:, j].mean()) for j in range(6)}
        es1[name]["means_b"] = {S.SCALAR_NAMES[j]: float(Xb[:, j].mean()) for j in range(6)}
        es2[name] = {"d_box_area_h2": S.cohen_d(np.array([box_area[i] for i in a]), np.array([box_area[i] for i in b])),
                     "mean_a": float(np.mean([box_area[i] for i in a])),
                     "mean_b": float(np.mean([box_area[i] for i in b]))}
        if len(a) >= min_valid(len(c["a"])) and len(b) >= min_valid(len(c["b"])):
            y = np.r_[np.zeros(len(a), int), np.ones(len(b), int)]
            X = np.vstack([Xa, Xb])
            es4[name] = {"auc_scalars": S.cv_auc(X[:, :13], y), "auc_hog": S.cv_auc(X[:, 13:], y)}
    # ES26-3
    es3 = {"skips_total": len(skip_reason), "empty_masks": len(empty),
           "skip_reasons": {str(r): sum(v == r for v in skip_reason.values()) for r in A.SKIP_REASONS},
           "per_comparison": {}, "median_ms_per_task": float(np.median([t for t in times if t is not None])),
           "iou_quantiles": {q: float(np.quantile(ious, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)} if ious else None}
    for name, c in des["comparisons"].items():
        es3["per_comparison"][name] = {cls: {"n": len(c[cls]), "skipped": sum(i in skip_reason for i in c[cls]),
                                             "empty": sum(i in empty for i in c[cls]),
                                             "valid": sum(i in feats for i in c[cls])} for cls in ("a", "b")}

    labels = [d["decision"] for d in dec.values()]
    preds = {
        "1_G1": gates["G1"]["passed"], "2_G2": gates["G2"]["passed"], "3_G3": gates["G3"]["passed"],
        "4_C2_significant": dec["C2_y_IF"]["decision"] in ("STOPNIOWA", "KATEGORIALNA"),
        "5_at_least_3_significant": sum(lab in ("STOPNIOWA", "KATEGORIALNA") for lab in labels) >= 3,
        "6_at_most_1_categorical": sum(lab == "KATEGORIALNA" for lab in labels) <= 1,
    }
    out = {"design_sha256": sha, "annotations_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
           "n_valid_instances": len(feats), "tests": tests, "decisions": dec, "gates": gates,
           "instrument_ok": instrument_ok,
           "series_decision": ("ROZSTRZYGNIĘTE" if instrument_ok else "NIEROZSTRZYGNIĘTE (narzędzie)"),
           "counts": {lab: labels.count(lab) for lab in ("KATEGORIALNA", "STOPNIOWA", "BRAK RÓŻNICY",
                                                          "NIEROZSTRZYGNIĘTE")},
           "ES26_1": es1, "ES26_2": es2, "ES26_3": es3, "ES26_4": es4,
           "predictions": preds, "predictions_hit": sum(preds.values()),
           "versions": {"opencv": cv2.__version__, "scikit-image": skimage.__version__,
                        "scikit-learn": sklearn.__version__}}
    R8.dump(OUT / "analysis.json", out)
    return out


def stage_report(scans: Path | None, workers: int) -> dict:
    from tools.make_report_s26 import write_report
    return write_report()


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series26", *sys.argv[1:]])
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=STAGES, required=True)
    ap.add_argument("--scans", type=Path)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"design": stage_design, "dryrun": stage_dryrun, "analyse": stage_analyse, "report": stage_report}
    t0 = time.time()
    head = git("rev-parse", "HEAD")
    log(f"=== stage {a.stage}")
    fns[a.stage](a.scans, a.workers)
    entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
    if a.stage in man["stages"]:
        man.setdefault("history", []).append({"stage": a.stage, **man["stages"][a.stage]})
    man["stages"][a.stage] = entry
    R8.dump(man_path, man)


if __name__ == "__main__":
    main()
