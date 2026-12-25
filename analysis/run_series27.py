"""Series 27 runner (registration R30, R30_SERIES27.md): VMS ink shapes against dated manuscripts of many scripts.

    python -m analysis.run_series27 --stage check     --images DIR --cache DIR
    python -m analysis.run_series27 --stage extract   --images DIR --cache DIR   # crops per page (pool, VMS, invented)
    python -m analysis.run_series27 --stage embed     --images DIR --cache DIR   # DINOv2-small embeddings
    python -m analysis.run_series27 --stage calibrate --images DIR --cache DIR   # C1, C2a, C2b; no VMS
    python -m analysis.run_series27 --stage vms       --images DIR --cache DIR   # needs committed calibration.json
    python -m analysis.run_series27 --stage search    --images DIR --cache DIR   # ES27-3 (needs committed vms.json)
    python -m analysis.run_series27 --stage gallery   --images DIR --cache DIR   # ES27-2
    python -m analysis.run_series27 --stage report

Gate as in series 8-26 (registration commit strict ancestor of this file's first commit, registration a byte prefix of
the current file, no uncommitted code, data hashes intact). Images and the crop/embedding cache live outside the
repository; every image is checked against its SHA-256 in data/s27/pool.json.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

import argparse  # noqa: E402
import base64  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import rng_for  # noqa: E402
from methods import s27_glyphs as GL  # noqa: E402

PREREG = ROOT / "R30_SERIES27.md"
OUT = RESULTS / "series27"
POOL = ROOT / "data" / "s27" / "pool.json"
STAGES = ("check", "extract", "embed", "calibrate", "vms", "search", "gallery", "report")
COMP_PER_PAGE = 300
N_REF_CAP = 9600
VMS_GROUPS = 10
C1_MIN, C2A_MAX, C2B_MAX = 0.75, 0.10, 0.05
VMS_MAJORITY = 8
RELATED = {frozenset(p) for p in (("GRC", "COP"), ("GRC", "SLA"), ("COP", "SLA"), ("ARA", "SYR"))}
KNN = 10
K_CLUSTERS = 40
CHUNK = 4096


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series27.py", PREREG)


def pool() -> dict:
    if not POOL.exists():
        raise FileNotFoundError(POOL)
    return json.loads(POOL.read_text(encoding="utf-8"))


def traditions(p: dict) -> list[str]:
    return [t for t, v in p["traditions"].items() if v["status"] == "kept"]


# ------------------------------------------------------------------------------------------------------------------
# units: pool manuscripts, VMS pseudo-manuscripts, invented scripts; every unit = list of page keys
# ------------------------------------------------------------------------------------------------------------------
def split(p: dict) -> dict[str, dict[str, list[str]]]:
    """R30 §3: per tradition half reference (R), half held out (Q); LAT stratified by library."""
    out = {}
    for t in traditions(p):
        mss = sorted(p["traditions"][t]["manuscripts"], key=lambda m: m["shelfmark"])
        groups = defaultdict(list)
        for m in mss:
            groups[m["library"] if t == "LAT" else "all"].append(m["shelfmark"])
        ref, held = [], []
        for lib, names in sorted(groups.items()):
            order = rng_for(f"R30|SPLIT|{t}|{lib}").permutation(len(names))
            k = len(names) // 2
            ref += [names[int(i)] for i in order[:k]]
            held += [names[int(i)] for i in order[k:]]
        out[t] = {"R": sorted(ref), "Q": sorted(held)}
    return out


def vms_groups(p: dict) -> list[list[str]]:
    """R30 §3: pages ordered by scribe (ZL3b $H, Davis' hands) and then by folio order in ZL3b; consecutive runs of
    4 pages form the 10 pseudo-manuscripts, so most groups hold one hand, like a real manuscript."""
    from analysis.corpus import folio_metadata
    meta = folio_metadata("ZL3b-n.txt")
    pos = {d: i for i, d in enumerate(meta)}
    docs = sorted((v["doc"] for v in p["vms"]), key=lambda d: (meta[d].get("H", "?"), pos[d]))
    per = len(docs) // VMS_GROUPS
    return [docs[g * per:(g + 1) * per] for g in range(VMS_GROUPS)]


def page_keys(p: dict) -> dict[str, dict]:
    """key -> {'kind', 'file' or synthetic id, 'sha256', 'unit'}."""
    keys = {}
    for t in traditions(p):
        for m in p["traditions"][t]["manuscripts"]:
            for pg in m["pages"]:
                keys[f"{t}|{m['shelfmark']}|{pg['canvas_index']}"] = {"kind": "pool", "file": pg["file"],
                                                                      "sha256": pg["sha256"], "unit": m["shelfmark"],
                                                                      "tradition": t}
    for v in p["vms"]:
        keys[f"VMS|{v['doc']}"] = {"kind": "vms", "file": v["file"], "sha256": v["sha256"], "unit": v["doc"],
                                   "tradition": "VMS"}
    from methods import s27_synth as Y
    for s in range(Y.N_SCRIPTS):
        for pg in range(Y.PAGES):
            keys[f"SYN|{s}|{pg}"] = {"kind": "syn", "script": s, "page": pg, "unit": f"SYN{s}", "tradition": "SYN"}
    return keys


def safe(key: str) -> str:
    return key.replace("|", "__").replace("/", "_")


def load_grey(info: dict, images: Path) -> np.ndarray:
    if info["kind"] == "syn":
        from methods import s27_synth as Y
        return Y.page(info["script"], info["page"])
    path = images / info["file"]
    if not path.exists():
        raise FileNotFoundError(path)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != info["sha256"]:
        raise RuntimeError(f"{path}: SHA-256 differs from data/s27/pool.json")
    grey = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if grey is None:
        raise RuntimeError(f"{path}: unreadable")
    return grey


# ------------------------------------------------------------------------------------------------------------------
def stage_check(a) -> dict:
    p = pool()
    sp = split(p)
    keys = page_keys(p)
    for k, info in keys.items():
        if info["kind"] != "syn":
            load_grey(info, a.images)
    from methods import s27_embed as E
    out = {"traditions": {t: {"n": len(p["traditions"][t]["manuscripts"]), "R": len(sp[t]["R"]),
                              "Q": len(sp[t]["Q"]),
                              "wide_date": sum(m["wide_date"] for m in p["traditions"][t]["manuscripts"])}
                          for t in traditions(p)},
           "dropped": [t for t, v in p["traditions"].items() if v["status"] != "kept"],
           "vms_pages": len(p["vms"]), "vms_groups": vms_groups(p), "pages": len(keys),
           "model_revision": E.revision(), "split": sp}
    R8.dump(OUT / "check.json", out)
    return out


def stage_extract(a) -> dict:
    p = pool()
    keys = page_keys(p)
    cdir = a.cache / "crops"
    cdir.mkdir(parents=True, exist_ok=True)
    summ = defaultdict(lambda: {"pages": 0, "crops": 0, "h_med": []})
    for i, (k, info) in enumerate(sorted(keys.items())):
        f = cdir / f"{safe(k)}.npz"
        if not f.exists():
            g = GL.prepare(load_grey(info, a.images))
            pg = GL.page_glyphs(g, rng_for(f"R30|COMP|{k}"), COMP_PER_PAGE)
            tmp = f.with_suffix(".tmp.npz")
            np.savez_compressed(tmp, crops=pg.crops, boxes=pg.boxes, h_med=np.array([pg.h_med]))
            tmp.replace(f)
        z = np.load(f)
        s = summ[info["tradition"]]
        s["pages"] += 1
        s["crops"] += int(len(z["crops"]))
        s["h_med"].append(float(z["h_med"][0]))
        if i % 100 == 0:
            log(f"  extract {i}/{len(keys)}")
    out = {t: {"pages": v["pages"], "crops": v["crops"], "h_med_median": float(np.median(v["h_med"]))}
           for t, v in summ.items()}
    R8.dump(OUT / "extract_summary.json", out)
    return out


def stage_embed(a) -> dict:
    from methods import s27_embed as E
    p = pool()
    keys = page_keys(p)
    edir = a.cache / "emb"
    edir.mkdir(parents=True, exist_ok=True)
    n, t0 = 0, time.time()
    for i, k in enumerate(sorted(keys)):
        f = edir / f"{safe(k)}.npy"
        if f.exists():
            continue
        z = np.load(a.cache / "crops" / f"{safe(k)}.npz")
        e = E.embed(z["crops"])
        tmp = f.with_suffix(".tmp.npy")
        np.save(tmp, e)
        tmp.replace(f)
        n += len(e)
        if i % 50 == 0:
            log(f"  embed {i}/{len(keys)} ({n} crops, {time.time() - t0:.0f} s)")
    out = {"model": E.MODEL, "revision": E.revision(), "pages": len(keys), "new_crops": n}
    R8.dump(OUT / "embed_summary.json", out)
    return out


# ------------------------------------------------------------------------------------------------------------------
class Data:
    def __init__(self, a):
        self.p = pool()
        self.keys = page_keys(self.p)
        self.sp = split(self.p)
        self.trads = traditions(self.p)
        self.cache = a.cache
        self._e: dict[str, np.ndarray] = {}

    def emb(self, key: str) -> np.ndarray:
        if key not in self._e:
            f = self.cache / "emb" / f"{safe(key)}.npy"
            if not f.exists():
                raise FileNotFoundError(f)
            self._e[key] = np.load(f)
        return self._e[key]

    def unit_keys(self, unit: str) -> list[str]:
        return sorted(k for k, v in self.keys.items() if v["unit"] == unit)

    def unit_emb(self, unit: str) -> np.ndarray:
        return np.vstack([self.emb(k) for k in self.unit_keys(unit)])

    def refs(self) -> dict[str, np.ndarray]:
        raw = {t: np.vstack([self.unit_emb(m) for m in self.sp[t]["R"]]) for t in self.trads}
        n = min(N_REF_CAP, min(len(v) for v in raw.values()))
        out = {}
        for t, v in raw.items():
            idx = np.sort(rng_for(f"R30|REF|{t}").choice(len(v), size=n, replace=False))
            out[t] = v[idx]
        return out


def nn_dist(q: np.ndarray, ref: np.ndarray) -> np.ndarray:
    out = np.empty(len(q), np.float32)
    for i in range(0, len(q), CHUNK):
        out[i:i + CHUNK] = 1.0 - (q[i:i + CHUNK] @ ref.T).max(axis=1)
    return out


def unit_dists(x: np.ndarray, refs: dict[str, np.ndarray]) -> dict[str, float]:
    return {t: float(np.median(nn_dist(x, r))) for t, r in refs.items()}


def attribute(d: dict[str, float], tau: dict[str, float], allowed: list[str]) -> tuple[str, list[str]]:
    acc = [t for t in allowed if d[t] <= tau[t]]
    if not acc:
        return "ŻADNA", []
    return min(acc, key=lambda t: (d[t] / tau[t], t)), acc


def stage_calibrate(a) -> dict:
    D = Data(a)
    refs = D.refs()
    dq = {t: {m: unit_dists(D.unit_emb(m), refs) for m in D.sp[t]["Q"]} for t in D.trads}
    tau = {t: max(dq[t][m][t] for m in dq[t]) for t in D.trads}
    c1, c2a, rows = [], [], []
    for t in D.trads:
        for m in D.sp[t]["Q"]:
            others = [x for x in dq[t] if x != m]
            tau_loo = dict(tau)
            tau_loo[t] = max(dq[t][x][t] for x in others)
            att, acc = attribute(dq[t][m], tau_loo, D.trads)
            c1.append(att == t)
            att2, acc2 = attribute(dq[t][m], tau, [x for x in D.trads if x != t])
            false = att2 != "ŻADNA" and frozenset((t, att2)) not in RELATED
            c2a.append(false)
            lib = next(mm["library"] for mm in D.p["traditions"][t]["manuscripts"] if mm["shelfmark"] == m)
            rows.append({"tradition": t, "manuscript": m, "library": lib, "attributed": att, "accepted": acc,
                         "loto_attributed": att2, "loto_accepted": acc2, "loto_false": false,
                         "ratios": {x: dq[t][m][x] / (tau_loo[x]) for x in D.trads}})
    from methods import s27_synth as Y
    syn = []
    for s in range(Y.N_SCRIPTS):
        d = unit_dists(D.unit_emb(f"SYN{s}"), refs)
        att, acc = attribute(d, tau, D.trads)
        syn.append({"script": s, "attributed": att, "accepted": acc, "ratios": {x: d[x] / tau[x] for x in D.trads}})
    c1r, c2ar = float(np.mean(c1)), float(np.mean(c2a))
    c2br = float(np.mean([r["attributed"] != "ŻADNA" for r in syn]))
    confusion = Counter((r["tradition"], r["attributed"]) for r in rows)
    lat_lib = {lib: [r["attributed"] == "LAT" for r in rows if r["tradition"] == "LAT" and r["library"] == lib]
               for lib in ("vat", "hd")}
    out = {"n_ref_per_tradition": int(len(next(iter(refs.values())))), "tau": tau,
           "C1": {"rate": c1r, "n": len(c1), "passed": c1r >= C1_MIN},
           "C2a": {"rate": c2ar, "n": len(c2a), "passed": c2ar <= C2A_MAX,
                   "related_pairs": sorted("-".join(sorted(p)) for p in RELATED)},
           "C2b": {"rate": c2br, "n": len(syn), "passed": c2br <= C2B_MAX},
           "gates_passed": bool(c1r >= C1_MIN and c2ar <= C2A_MAX and c2br <= C2B_MAX),
           "per_tradition_C1": {t: float(np.mean([r["attributed"] == t for r in rows if r["tradition"] == t]))
                                for t in D.trads},
           "confusion": {f"{a_}->{b_}": n for (a_, b_), n in sorted(confusion.items())},
           "ES27_4_library": {lib: {"correct": int(sum(v)), "n": len(v)} for lib, v in lat_lib.items()},
           "held_out": rows, "invented": syn, "distances_held_out": dq}
    R8.dump(OUT / "calibration.json", out)
    return out


def require_committed(rel: str) -> dict:
    path = ROOT / rel
    if not path.exists() or not git("log", "--format=%H", "--", rel) or git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{rel} must exist and be committed first")
    return json.loads(path.read_text(encoding="utf-8"))


def stage_vms(a) -> dict:
    cal = require_committed("results/series27/calibration.json")
    D = Data(a)
    refs = D.refs()
    tau = cal["tau"]
    groups = vms_groups(D.p)
    res, votes_all = [], Counter()
    allref = np.vstack([refs[t] for t in D.trads])
    lab = np.repeat(np.array(D.trads), [len(refs[t]) for t in D.trads])
    for g in groups:
        x = np.vstack([D.emb(f"VMS|{d}") for d in g])
        d = unit_dists(x, refs)
        att, acc = attribute(d, tau, D.trads)
        v = Counter()
        for i in range(0, len(x), 512):
            sims = x[i:i + 512] @ allref.T
            top = np.argpartition(-sims, KNN, axis=1)[:, :KNN]
            v.update(lab[top].ravel().tolist())
        votes_all.update(v)
        res.append({"pages": g, "attributed": att, "accepted": acc,
                    "ratios": {t: d[t] / tau[t] for t in D.trads},
                    "knn_share": {t: v[t] / (KNN * len(x)) for t in D.trads}})
    cnt = Counter(r["attributed"] for r in res)
    top, n_top = cnt.most_common(1)[0]
    if not cal["gates_passed"]:
        decision = "NIEROZSTRZYGNIĘTE (narzędzie)"
    elif top == "ŻADNA" and n_top >= VMS_MAJORITY:
        decision = "ŻADNA Z BADANYCH TRADYCJI"
    elif top != "ŻADNA" and n_top >= VMS_MAJORITY:
        decision = f"ZGODNY Z TRADYCJĄ {top}"
    else:
        decision = "NIEROZSTRZYGNIĘTE"
    med_ratio = {t: float(np.median([r["ratios"][t] for r in res])) for t in D.trads}
    tot = sum(votes_all.values())
    out = {"decision": decision, "counts": dict(cnt), "groups": res,
           "ES27_1": {"median_ratio": med_ratio, "ranking": sorted(med_ratio, key=med_ratio.get),
                      "knn_share": {t: votes_all[t] / tot for t in D.trads}}}
    R8.dump(OUT / "vms.json", out)
    return out


def stage_search(a) -> dict:
    require_committed("results/series27/vms.json")
    D = Data(a)
    groups = vms_groups(D.p)
    gx = [np.vstack([D.emb(f"VMS|{d}") for d in g]) for g in groups]
    self_d = []
    for i in range(len(gx)):
        ref = np.vstack([gx[j] for j in range(len(gx)) if j != i])
        self_d.append(float(np.median(nn_dist(gx[i], ref))))
    tau_v = max(self_d)
    vref = np.vstack(gx)
    rows = []
    for t in D.trads:
        for m in D.p["traditions"][t]["manuscripts"]:
            d = float(np.median(nn_dist(D.unit_emb(m["shelfmark"]), vref)))
            rows.append({"tradition": t, "manuscript": m["shelfmark"], "date": m["date_text"], "d_vms": d,
                         "ratio": d / tau_v, "candidate": d <= tau_v, "manifest": m["manifest"]})
    from methods import s27_synth as Y
    syn = [float(np.median(nn_dist(D.unit_emb(f"SYN{s}"), vref))) / tau_v for s in range(Y.N_SCRIPTS)]
    rows.sort(key=lambda r: r["ratio"])
    out = {"tau_vms": tau_v, "vms_self": self_d, "n_manuscripts": len(rows),
           "candidates": [r for r in rows if r["candidate"]], "nearest_10": rows[:10],
           "ratio_by_tradition": {t: float(np.median([r["ratio"] for r in rows if r["tradition"] == t]))
                                  for t in D.trads},
           "invented_ratio_min": min(syn), "invented_ratio_median": float(np.median(syn)), "all": rows}
    R8.dump(OUT / "search.json", out)
    return out


def _png(crop: np.ndarray) -> str:
    ok, enc = cv2.imencode(".png", crop)
    if not ok:
        raise RuntimeError("PNG encoding failed")
    return "data:image/png;base64," + base64.b64encode(enc.tobytes()).decode("ascii")


def stage_gallery(a) -> dict:
    from sklearn.cluster import KMeans
    require_committed("results/series27/vms.json")
    D = Data(a)
    refs = D.refs()
    vkeys = sorted(k for k, v in D.keys.items() if v["kind"] == "vms")
    X = np.vstack([D.emb(k) for k in vkeys])
    crops = np.vstack([np.load(a.cache / "crops" / f"{safe(k)}.npz")["crops"] for k in vkeys])
    km = KMeans(n_clusters=K_CLUSTERS, n_init=4, random_state=int(rng_for("R30|KMEANS").integers(2 ** 31))).fit(X)
    allref = np.vstack([refs[t] for t in D.trads])
    lab = np.repeat(np.array(D.trads), [len(refs[t]) for t in D.trads])
    ref_crops = {}
    # map reference rows back to crops: rebuild the same reference selection with crops
    for t in D.trads:
        keys_t = [k for m in D.sp[t]["R"] for k in D.unit_keys(m)]
        cr = np.vstack([np.load(a.cache / "crops" / f"{safe(k)}.npz")["crops"] for k in keys_t])
        src = np.concatenate([[k] * len(D.emb(k)) for k in keys_t])
        idx = np.sort(rng_for(f"R30|REF|{t}").choice(len(cr), size=len(refs[t]), replace=False))
        ref_crops[t] = (cr[idx], src[idx])
    ref_c = np.vstack([ref_crops[t][0] for t in D.trads])
    ref_src = np.concatenate([ref_crops[t][1] for t in D.trads])
    clusters, html = [], []
    order = np.argsort(-np.bincount(km.labels_, minlength=K_CLUSTERS))
    for c in order:
        mem = np.flatnonzero(km.labels_ == c)
        cen = km.cluster_centers_[c] / np.linalg.norm(km.cluster_centers_[c])
        near_v = mem[np.argsort(-(X[mem] @ cen))[:8]]
        sims = allref @ cen
        near_r = np.argsort(-sims)[:8]
        iso = float(np.median(nn_dist(X[mem], allref)))
        tr = Counter(lab[near_r].tolist())
        clusters.append({"cluster": int(c), "size": int(len(mem)), "median_nn_dist_to_pool": iso,
                         "nearest_traditions": dict(tr),
                         "nearest_sources": [str(ref_src[i]) for i in near_r]})
        html.append(f"<tr><td>{int(c)}<br><small>n={len(mem)}<br>d={iso:.3f}</small></td><td>"
                    + "".join(f'<img src="{_png(crops[i])}">' for i in near_v) + "</td><td>"
                    + "".join(f'<figure><img src="{_png(ref_c[i])}"><figcaption>{lab[i]}</figcaption></figure>'
                              for i in near_r) + "</td></tr>")
    page = ("<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><title>Seria 27 — galeria skupień VMS"
            "</title><style>body{font:13px system-ui;margin:16px}table{border-collapse:collapse}td{border:1px solid"
            " #ccc;padding:4px;vertical-align:top}img{width:56px;height:56px;margin:1px;image-rendering:pixelated}"
            "figure{display:inline-block;margin:1px;text-align:center}figcaption{font-size:10px}</style></head><body>"
            "<h1>Seria 27 — 40 skupień kształtów VMS i najbliższe kształty z puli</h1><p>Lewa kolumna: numer "
            "skupienia, liczność, mediana odległości do najbliższego kształtu puli. Środek: 8 kształtów VMS "
            "najbliższych środkowi skupienia. Prawa: 8 najbliższych kształtów z rękopisów referencyjnych z tradycją "
            "pisma. Podobieństwo kształtu nie oznacza tej samej wartości znaku (R30 §8).</p><table>"
            + "".join(html) + "</table></body></html>")
    (OUT / "gallery.html").write_text(page, encoding="utf-8")
    tradcount = Counter()
    for cl in clusters:
        tradcount.update(cl["nearest_traditions"])
    out = {"k": K_CLUSTERS, "clusters": clusters, "nearest_tradition_totals": dict(tradcount)}
    R8.dump(OUT / "gallery.json", out)
    return out


def stage_report(a) -> dict:
    from tools.make_report_s27 import write_report
    return write_report()


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series27", *sys.argv[1:]])
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=STAGES, required=True)
    ap.add_argument("--images", type=Path)
    ap.add_argument("--cache", type=Path)
    a = ap.parse_args()
    if a.stage != "report" and (a.images is None or a.cache is None):
        raise SystemExit("--images and --cache are required")
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"check": stage_check, "extract": stage_extract, "embed": stage_embed, "calibrate": stage_calibrate,
           "vms": stage_vms, "search": stage_search, "gallery": stage_gallery, "report": stage_report}
    t0 = time.time()
    head = git("rev-parse", "HEAD")
    log(f"=== stage {a.stage}")
    fns[a.stage](a)
    entry = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
    if a.stage in man["stages"]:
        man.setdefault("history", []).append({"stage": a.stage, **man["stages"][a.stage]})
    man["stages"][a.stage] = entry
    R8.dump(man_path, man)


if __name__ == "__main__":
    main()
