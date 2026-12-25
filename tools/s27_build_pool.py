"""Series 27 data (before registration R30): the pool of dated manuscripts per script tradition and the VMS pages.

    python -m tools.s27_build_pool --images /path/to/s27_images        # writes data/s27/pool.json

Sources reachable from the work environment (checked 2026-12-25): Biblioteca Apostolica Vaticana (DigiVatLib IIIF,
one fonds per script) and Universitätsbibliothek Heidelberg (Cod. Pal. germ., Latin script). British Library, Gallica,
e-codices and the Library of Congress were not reachable.

Rules (fixed in this file before any glyph comparison):
  - per tradition, candidates are visited in a seeded random order of shelfmark numbers (every number if the fonds
    bound is at most 250, otherwise 250 sampled numbers per fonds), seeds R30|POOL|<tradition>|<fonds>, fonds visited
    round-robin;
  - a manuscript qualifies if its manifest has a parsable date overlapping 1200-1700, at least 10 images, and 4 text
    pages (methods/s27_glyphs.py: 200-6000 valid components) among at most 12 images drawn from the middle 15-85% of
    the volume (seed R30|PAGES|<shelfmark>);
  - 16 manuscripts per tradition (LAT: 8 Vatican + 8 Heidelberg, library control); if a tradition cannot reach 16
    within the date window, qualifying manuscripts dated 1000-1900 fill the rest and are flagged "wide_date";
    if it still has fewer than 16, manuscripts without a parsable date fill the rest in the same visiting order and are
    flagged "undated" (the oriental fonds of DigiVatLib mostly carry no date in the manifest; rule added 2026-12-25
    after the first pass, before any glyph comparison); a tradition with fewer than 12 manuscripts in total is dropped;
  - VMS: 40 pages drawn (seed R30|POOL|VMS) from the pages with at least 250 paragraph words in ZL3b.
Images are stored outside the repository; pool.json keeps the URL and SHA-256 of every image.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from analysis.corpus import load_ivtff
from analysis.paths import ROOT
from analysis.stats import rng_for
from methods import s27_glyphs as GL

OUT = ROOT / "data" / "s27" / "pool.json"
VAT = "https://digi.vatlib.it/iiif/MSS_{}/manifest.json"
HD = "https://digi.ub.uni-heidelberg.de/diglit/iiif/{}/manifest.json"
BEINECKE = "https://collections.library.yale.edu/manifests/2002046"
N_PER_TRADITION = 16
MIN_TRADITION = 12
PAGES_PER_MS = 4
MAX_PAGE_TRIES = 12
PROBE_SAMPLE = 250
WINDOW = (1200, 1700)
WIDE = (1000, 1900)
MAX_SIDE = 2500
VMS_PAGES = 40
VMS_MIN_WORDS = 250

# tradition -> list of (library, fonds, upper bound of shelfmark numbers, quota or None)
TRADITIONS = {
    "LAT": [("vat", "Vat.lat", 15300, 8), ("vat", "Pal.lat", 1990, None), ("hd", "cpg", 848, 8)],
    "GRC": [("vat", "Vat.gr", 2660, None)],
    "HEB": [("vat", "Vat.ebr", 620, None)],
    "ARA": [("vat", "Vat.ar", 1480, None), ("vat", "Vat.pers", 130, None), ("vat", "Vat.turc", 400, None)],
    "SYR": [("vat", "Vat.sir", 650, None)],
    "ARM": [("vat", "Vat.arm", 120, None), ("vat", "Borg.arm", 100, None)],
    "KAT": [("vat", "Vat.iber", 40, None)],
    "ETH": [("vat", "Vat.et", 320, None), ("vat", "Borg.et", 50, None)],
    "COP": [("vat", "Vat.copt", 130, None)],
    "SLA": [("vat", "Vat.slav", 30, None), ("vat", "Borg.ill", 30, None)],
    "SAM": [("vat", "Vat.sam", 12, None)],
}
# Vatican "LAT" quota 8 is shared by Vat.lat and Pal.lat (both Vatican)
LIB_QUOTA = {"LAT": {"vat": 8, "hd": 8}}
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman(s: str) -> int:
    total, prev = 0, 0
    for ch in reversed(s):
        v = ROMAN[ch]
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    return total


def parse_date(text: str) -> tuple[int, int] | None:
    t = re.sub(r"\([^)]*\)", " ", text)
    cents = []
    for m in re.finditer(r"(?i:secc?|saec)\.?\s*([IVXLC]+)\b(?:\s*[-–/]\s*([IVXLC]+)\b)?", t):
        cents += [roman(m.group(1))] + ([roman(m.group(2))] if m.group(2) else [])
    for m in re.finditer(r"(\d{1,2})(?:st|nd|rd|th)?\s*[-–/]\s*(\d{1,2})(?:st|nd|rd|th)\s+cent", t, flags=re.I):
        cents += [int(m.group(1)), int(m.group(2))]
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)\s+cent", t, flags=re.I):
        cents.append(int(m.group(1)))
    if cents:
        return (min(cents) - 1) * 100, max(cents) * 100 - 1
    years = [int(y) for y in re.findall(r"(?<!\d)(\d{3,4})(?!\d)", t) if 500 <= int(y) <= 1999]
    if years:
        return min(years), max(years)
    return None


def overlaps(r: tuple[int, int], w: tuple[int, int]) -> bool:
    return r[0] <= w[1] and r[1] >= w[0]


def fetch(url: str, tries: int = 3) -> bytes | None:
    """None for HTTP 404/403/500 (missing item); raises after repeated network failures."""
    for k in range(tries):
        p = subprocess.run(["curl", "-sS", "-L", "-m", "120", "-w", "\n%{http_code}", url], capture_output=True)
        body, _, code = p.stdout.rpartition(b"\n")
        code = code.decode().strip()
        if code == "200":
            return body
        if code in ("404", "403", "410", "500", "400"):
            return None
        time.sleep(3 * (k + 1))
    raise RuntimeError(f"network failure for {url} (last code {code!r})")


def manifest_info(lib: str, shelf: str) -> dict | None:
    url = VAT.format(shelf) if lib == "vat" else HD.format(shelf)
    raw = fetch(url)
    if raw is None:
        return None
    try:
        m = json.loads(raw)
    except json.JSONDecodeError:
        return None
    md = {}
    for d in m.get("metadata", []):
        lab = d.get("label")
        lab = lab if isinstance(lab, str) else json.dumps(lab, ensure_ascii=False)
        val = d.get("value")
        md[lab] = val if isinstance(val, str) else json.dumps(val, ensure_ascii=False)
    canv = m["sequences"][0]["canvases"]
    pages = []
    for c in canv:
        res = c["images"][0]["resource"]
        svc = res["service"]["@id"] if isinstance(res.get("service"), dict) else res["service"][0]["@id"]
        pages.append({"label": c.get("label"), "service": svc, "width": c.get("width"), "height": c.get("height")})
    return {"manifest": url, "metadata": md, "date_text": md.get("Date", ""), "pages": pages}


def image_url(p: dict) -> str:
    big = max(p.get("width") or 0, p.get("height") or 0) > MAX_SIDE
    return p["service"].rstrip("/") + ("/full/!2500,2500/0/default.jpg" if big else "/full/full/0/default.jpg")


def get_page(p: dict, dest: Path) -> tuple[bytes, dict] | None:
    url = image_url(p)
    if dest.exists():
        data = dest.read_bytes()
    else:
        data = fetch(url)
        if data is None:
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(dest)
    grey = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if grey is None:
        return None
    try:
        st = GL.text_stats(GL.prepare(grey))
    except ValueError:
        st = {"h_med": None, "n_valid": 0, "is_text": False}
    return data, {"url": url, "sha256": hashlib.sha256(data).hexdigest(), "shape": list(grey.shape), **st}


def choose_pages(shelf: str, info: dict, images: Path, trad: str) -> tuple[list[dict], int]:
    n = len(info["pages"])
    lo, hi = int(0.15 * n), int(0.85 * n)
    order = rng_for(f"R30|PAGES|{shelf}").permutation(np.arange(lo, max(hi, lo + 1)))
    chosen, tried = [], 0
    for idx in order[:MAX_PAGE_TRIES]:
        tried += 1
        p = info["pages"][int(idx)]
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", f"{shelf}_{int(idx):04d}")
        got = get_page(p, images / trad / f"{safe}.jpg")
        if got is None:
            continue
        _, rec = got
        if rec["is_text"]:
            chosen.append({"canvas_index": int(idx), "label": p["label"], "file": f"{trad}/{safe}.jpg", **rec})
            if len(chosen) == PAGES_PER_MS:
                break
    return chosen, tried


def candidates(trad: str):
    """Round-robin over the fonds of a tradition, each in its seeded order."""
    iters = []
    for lib, fonds, bound, _ in TRADITIONS[trad]:
        rng = rng_for(f"R30|POOL|{trad}|{fonds}")
        nums = rng.permutation(np.arange(1, bound + 1)) if bound <= PROBE_SAMPLE else \
            rng.choice(np.arange(1, bound + 1), size=PROBE_SAMPLE, replace=False)
        iters.append((lib, fonds, iter(int(x) for x in nums)))
    while iters:
        for item in list(iters):
            lib, fonds, it = item
            try:
                yield lib, fonds, next(it)
            except StopIteration:
                iters.remove(item)


def shelfmark(lib: str, fonds: str, num: int) -> str:
    return f"{fonds}.{num}" if lib == "vat" else f"{fonds}{num}"


def build_tradition(trad: str, images: Path, log: list) -> dict:
    quota = LIB_QUOTA.get(trad)
    inside, wide, undated, rejected = [], [], [], Counter()
    probes = 0
    for lib, fonds, num in candidates(trad):
        if quota is not None:
            have = Counter(m["library"] for m in inside)
            if have[lib] >= quota[lib]:
                continue
        if len(inside) >= N_PER_TRADITION:
            break
        shelf = shelfmark(lib, fonds, num)
        probes += 1
        info = manifest_info(lib, shelf)
        if info is None:
            rejected["no manifest"] += 1
            continue
        rng_d = parse_date(info["date_text"])
        if rng_d is None:
            if len(info["pages"]) >= 10 and len(undated) < N_PER_TRADITION:
                undated.append((lib, fonds, shelf, info))
            rejected["no parsable date (kept as undated reserve)"] += 1
            continue
        if not overlaps(rng_d, WIDE):
            rejected["date outside 1000-1900"] += 1
            continue
        if len(info["pages"]) < 10:
            rejected["fewer than 10 images"] += 1
            continue
        in_window = overlaps(rng_d, WINDOW)
        if not in_window and len(wide) >= N_PER_TRADITION:
            rejected["wide-date reserve full"] += 1
            continue
        pages, tried = choose_pages(shelf, info, images, trad)
        if len(pages) < PAGES_PER_MS:
            rejected["fewer than 4 text pages"] += 1
            continue
        rec = {"tradition": trad, "library": lib, "fonds": fonds, "shelfmark": shelf, "manifest": info["manifest"],
               "date_text": info["date_text"], "date_range": list(rng_d), "wide_date": not in_window, "undated": False,
               "language": info["metadata"].get("Language", ""), "n_images": len(info["pages"]),
               "page_tries": tried, "pages": pages}
        (inside if in_window else wide).append(rec)
        log.append(f"{trad} {shelf} {info['date_text'][:40]} {'' if in_window else '(wide)'}")
        print(log[-1], flush=True)
    chosen = inside[:N_PER_TRADITION]
    if len(chosen) < N_PER_TRADITION and quota is None:
        chosen += wide[:N_PER_TRADITION - len(chosen)]
    n_undated = 0
    if len(chosen) < N_PER_TRADITION and quota is None:
        for lib, fonds, shelf, info in undated:
            if len(chosen) >= N_PER_TRADITION:
                break
            pages, tried = choose_pages(shelf, info, images, trad)
            if len(pages) < PAGES_PER_MS:
                rejected["undated: fewer than 4 text pages"] += 1
                continue
            chosen.append({"tradition": trad, "library": lib, "fonds": fonds, "shelfmark": shelf,
                           "manifest": info["manifest"], "date_text": info["date_text"], "date_range": None,
                           "wide_date": True, "undated": True, "language": info["metadata"].get("Language", ""),
                           "n_images": len(info["pages"]), "page_tries": tried, "pages": pages})
            n_undated += 1
            log.append(f"{trad} {shelf} (undated)")
            print(log[-1], flush=True)
    status = "kept" if len(chosen) >= MIN_TRADITION else "dropped"
    return {"status": status, "manuscripts": chosen, "probes": probes, "rejected": dict(rejected),
            "n_in_window": len(inside), "n_wide_seen": len(wide), "n_undated_used": n_undated}


def vms_pages(images: Path) -> list[dict]:
    corpus = load_ivtff("ZL3b-n.txt", units="P", corpus_name="VMS")
    words = Counter()
    for ln in corpus.lines:
        words[ln.doc] += len(ln.tokens)
    eligible = sorted(d for d, n in words.items() if n >= VMS_MIN_WORDS)
    raw = fetch(BEINECKE)
    m = json.loads(raw)
    canv = {}
    for i, c in enumerate(m["items"]):
        lab = " ".join(sum(c["label"].values(), []))
        body = c["items"][0]["items"][0]["body"]
        svc = body["service"][0]
        canv[lab] = {"service": svc.get("@id") or svc.get("id"), "width": body.get("width"),
                     "height": body.get("height"), "label": lab}
    eligible = [d for d in eligible if d[1:] in canv]
    pick = rng_for("R30|POOL|VMS").choice(len(eligible), size=VMS_PAGES, replace=False)
    out = []
    for i in sorted(int(x) for x in pick):
        doc = eligible[i]
        p = canv[doc[1:]]
        got = get_page(p, images / "VMS" / f"{doc}.jpg")
        if got is None:
            raise RuntimeError(f"VMS page {doc} not downloadable")
        _, rec = got
        out.append({"doc": doc, "words": words[doc], "file": f"VMS/{doc}.jpg", **rec})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True, type=Path)
    ap.add_argument("--only", nargs="*", help="build only these traditions (or VMS); several processes may run")
    ap.add_argument("--assemble", action="store_true", help="join the per-tradition parts into pool.json")
    a = ap.parse_args()
    part = ROOT / "data" / "s27" / "partial"
    part.mkdir(parents=True, exist_ok=True)
    if not a.assemble:
        log: list[str] = []
        for trad in [*TRADITIONS, "VMS"]:
            if a.only and trad not in a.only:
                continue
            f = part / f"{trad}.json"
            if f.exists():
                continue
            res = vms_pages(a.images) if trad == "VMS" else build_tradition(trad, a.images, log)
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
            tmp.replace(f)
        return
    missing = [t for t in [*TRADITIONS, "VMS"] if not (part / f"{t}.json").exists()]
    if missing:
        raise SystemExit(f"parts missing: {missing}")
    state = {"traditions": {t: json.loads((part / f"{t}.json").read_text(encoding="utf-8")) for t in TRADITIONS},
             "vms": json.loads((part / "VMS.json").read_text(encoding="utf-8"))}
    state["rules"] = {"n_per_tradition": N_PER_TRADITION, "min_tradition": MIN_TRADITION,
                      "pages_per_ms": PAGES_PER_MS, "window": WINDOW, "wide": WIDE, "max_side": MAX_SIDE,
                      "vms_pages": VMS_PAGES, "vms_min_words": VMS_MIN_WORDS,
                      "text_rule": [GL.MIN_TEXT_COMPONENTS, GL.MAX_COMPONENTS]}
    state["built_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    OUT.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({t: (v["status"], len(v["manuscripts"]), v["probes"]) for t, v in state["traditions"].items()}))


if __name__ == "__main__":
    main()
