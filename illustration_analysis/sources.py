"""Image pools of R11 §E.1, built deterministically from institutional APIs/manifests (metadata only).

VMS-H       every page whose ZL3b section is H (Beinecke MS 408 manifest)
VMS-OTHER   30 random VMS pages from other sections (layout control)
EUR-MS      Heidelberg Cod. Pal. germ. 311 (range "Johannes Hartlieb, Kräuterbuch"), Cod. Pal. germ. 583 (range
            "Buch 1. Kräuter und Wurzen"), Wellcome images whose source title is "Livre des simples médecines, in French"
EUR-PRINT   Wellcome images whose source title matches ^(Ortus sanitatis|Hortus Sanitatis|Herbarius)
CHN         Wellcome images whose source title matches (Ming herbal|Chinese Materia Medica illustration|Bencao Gangmu)
MOD-BOT     Wellcome images from three queries whose title carries a Latin name in parentheses; label = genus
"""
from __future__ import annotations

import json
import re
import subprocess
import unicodedata
import urllib.parse

from analysis.corpus import load_ivtff
from analysis.stats import rng_for

BEINECKE_MANIFEST = "https://collections.library.yale.edu/manifests/2002046"
HEIDELBERG = {"cpg311": "Johannes Hartlieb, Kräuterbuch", "cpg583": "Buch 1. Kräuter und Wurzen"}
WELLCOME_API = "https://api.wellcomecollection.org/catalogue/v2/images"
CAP_LEVEL = 150
CAP_CALIB = 400
N_VMS_OTHER = 30
LATIN_RE = re.compile(r"\(([A-Z][a-z]+)( [a-z]+| sp\.)?\)")
POOL_QUERIES = {
    "EUR-MS": (["Livre des simples médecines"], re.compile(r"^Livre des simples médecines, in French$")),
    "EUR-PRINT": (["Ortus sanitatis", "Hortus sanitatis", "Herbarius"],
                  re.compile(r"^(Ortus sanitatis|Hortus Sanitatis|Herbarius)", re.I)),
    "CHN": (["Ming herbal", "Chinese Materia Medica", "Bencao Gangmu"],
            re.compile(r"(Ming herbal|Chinese Materia Medica illustration|Bencao Gangmu)", re.I)),
    "MOD-BOT": (["plant, coloured etching", "flowering plant coloured", "watercolour plant"], None),
}


def fetch_json(url: str) -> dict:
    out = subprocess.run(["curl", "-fsSL", "-m", "120", url], capture_output=True, check=True).stdout
    return json.loads(out)


def iiif_url(service: str, size: int = 512) -> str:
    return service.rstrip("/") + f"/full/!{size},{size}/0/default.jpg"


# ------------------------------------------------------------------------------------------------------------------
def vms_pages() -> tuple[list[dict], list[dict]]:
    full = load_ivtff("ZL3b-n.txt", units="P", corpus_name="VMS")
    section = {}
    for ln in full.lines:
        section.setdefault(ln.doc, ln.section)
    m = fetch_json(BEINECKE_MANIFEST)
    canvases = {}
    for i, c in enumerate(m["items"]):
        label = " ".join(sum(c["label"].values(), []))
        svc = c["items"][0]["items"][0]["body"]["service"][0]
        canvases[label] = {"canvas_index": i + 1, "service": svc.get("@id") or svc.get("id")}
    herb, other = [], []
    for doc, sec in section.items():
        lab = doc[1:] if doc.startswith("f") else doc
        if lab not in canvases:
            continue                                         # foldout sub-panels have no canvas of their own
        rec = {"pool": "VMS-H" if sec == "H" else "VMS-OTHER", "id": f"beinecke:{lab}", "doc": doc, "section": sec,
               "url": iiif_url(canvases[lab]["service"]), "source": "Beinecke MS 408", "title": f"MS 408 f. {lab}",
               "label": None}
        (herb if sec == "H" else other).append(rec)
    rng = rng_for("R11|E|VMS-OTHER")
    pick = sorted(int(i) for i in rng.choice(len(other), size=min(N_VMS_OTHER, len(other)), replace=False))
    return herb, [other[i] for i in pick]


def heidelberg_pool() -> list[dict]:
    out = []
    for cod, rng_label in HEIDELBERG.items():
        m = fetch_json(f"https://digi.ub.uni-heidelberg.de/diglit/iiif/{cod}/manifest.json")
        canv = {c["@id"]: c for c in m["sequences"][0]["canvases"]}
        rngs = [s for s in m.get("structures", []) if s.get("label") == rng_label]
        if len(rngs) != 1:
            raise RuntimeError(f"{cod}: range {rng_label!r} not found exactly once")
        for cid in rngs[0]["canvases"]:
            c = canv[cid]
            svc = c["images"][0]["resource"]["service"]["@id"]
            out.append({"pool": "EUR-MS", "id": f"heidelberg:{cod}:{c.get('label')}", "url": iiif_url(svc),
                        "source": f"Heidelberg Cod. Pal. germ. {cod[3:]}", "source_id": cod,
                        "title": f"{cod} {c.get('label')}", "label": None})
    return out


def wellcome_query(query: str, max_pages: int = 20) -> list[dict]:
    out = []
    for page in range(1, max_pages + 1):
        url = WELLCOME_API + "?" + urllib.parse.urlencode({"query": query, "pageSize": 100, "page": page})
        d = fetch_json(url)
        out.extend(d.get("results", []))
        if page >= d.get("totalPages", 1):
            break
    return out


def _wellcome_record(r: dict, pool: str) -> dict | None:
    locs = r.get("locations") or []
    info = next((l.get("url") for l in locs if (l.get("url") or "").endswith("info.json")), None)
    if not info:
        return None
    src = r.get("source") or {}
    return {"pool": pool, "id": f"wellcome:{r['id']}", "url": iiif_url(info[: -len("/info.json")]),
            "source": "Wellcome Collection", "source_id": src.get("id"),
            "title": unicodedata.normalize("NFC", src.get("title") or ""),          # the API returns some titles in NFD
            "label": None}


def wellcome_pool(pool: str) -> list[dict]:
    queries, title_re = POOL_QUERIES[pool]
    seen, out = set(), []
    for q in queries:
        for r in wellcome_query(q):
            rec = _wellcome_record(r, pool)
            if rec is None or rec["id"] in seen:
                continue
            t = rec["title"]
            if pool == "MOD-BOT":
                m = LATIN_RE.search(t)
                if not m:
                    continue
                rec["label"] = m.group(1).lower()
            elif not title_re.search(t):
                continue
            if pool == "CHN":
                rec["label"] = chn_label(t)
            seen.add(rec["id"])
            out.append(rec)
    return out


def chn_label(title: str) -> str | None:
    if ":" not in title:
        return None
    lab = re.sub(r"[^\w\s]", " ", title.rsplit(":", 1)[1].lower())
    lab = re.sub(r"\s+", " ", lab).strip()
    return lab or None


def cap(records: list[dict], n: int, label: str) -> list[dict]:
    if len(records) <= n:
        return list(records)
    rng = rng_for(label)
    idx = sorted(int(i) for i in rng.choice(len(records), size=n, replace=False))
    return [records[i] for i in idx]


def build_pools() -> dict:
    herb, other = vms_pages()
    eur_ms = heidelberg_pool() + wellcome_pool("EUR-MS")
    pools_full = {"EUR-MS": eur_ms, "EUR-PRINT": wellcome_pool("EUR-PRINT"), "CHN": wellcome_pool("CHN"),
                  "MOD-BOT": wellcome_pool("MOD-BOT")}
    level = {k: cap(v, CAP_LEVEL, f"R11|E|{k}") for k, v in pools_full.items()}
    calib = {k: cap(pools_full[k], CAP_CALIB, f"R11|E|calib|{k}") for k in ("CHN", "MOD-BOT")}
    level_ids = {r["id"] for r in level["MOD-BOT"]}
    held_out = [r for r in pools_full["MOD-BOT"] if r["id"] not in level_ids]
    pos_ctrl = cap(held_out, 50, "R11|E|MOD-BOT-holdout")
    return {"VMS-H": herb, "VMS-OTHER": other, "level": level, "calibration": calib, "modbot_holdout": pos_ctrl,
            "full_counts": {k: len(v) for k, v in pools_full.items()}}


def all_records(pools: dict) -> list[dict]:
    recs = {}
    for r in pools["VMS-H"] + pools["VMS-OTHER"] + pools["modbot_holdout"]:
        recs[r["id"]] = r
    for grp in ("level", "calibration"):
        for v in pools[grp].values():
            for r in v:
                recs[r["id"]] = r
    return list(recs.values())
