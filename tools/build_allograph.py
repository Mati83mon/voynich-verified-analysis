"""Build the series-6 control corpora in scripts with positional allography (Hebrew, Arabic).

    python -m tools.build_allograph --rasam DIR --biblia ZIP --shaping FILE

Sources (pinned; `bash tools/fetch_allograph.sh DIR` downloads them and runs this script):
  RASAM 1+2   https://github.com/calfa-co/rasam-dataset, commit RASAM_COMMIT, PAGE XML (Apache-2.0) - Maghribi Arabic
              manuscripts (BULAC); only regions typed 'text' or 'MainZone' (margins, catchwords, tables, titles and
              stamps are excluded).
  BiblIA      Zenodo record 5167263, BiblIA_dataset.zip (md5 BIBLIA_MD5), ALTO 4.2 (CC-BY-NC-SA 4.0) - medieval Hebrew
              manuscripts (BnF, BAV); only TextBlocks tagged 'Main'.
  ArabicShaping.txt  Unicode 15.1.0 joining types (copied to data/controls/allograph/ArabicShaping.txt).

Outputs (data/controls/allograph/):
  lines.tsv          one row per text line in reading order: script, ms, page, page_idx, block_idx, line_idx,
                     para_start (first line of a text block), text (the transcription exactly as given, tabs and
                     control characters removed)
  manuscripts.tsv    one row per manuscript: script, ms, shelfmark, pages, lines, and catalogue metadata
  ArabicShaping.txt  vendored joining-type table
  build_summary.json descriptive counts only (lines, pages, manuscripts) - no positional statistics
Token variants (letters only, final forms merged, Arabic positional forms ...) are derived in
analysis/allograph_text.py, not here.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from analysis.paths import CONTROLS

OUT = CONTROLS / "allograph"
RASAM_COMMIT = "c670eb6e6b3292899873d8b98c6575b8defce96f"
BIBLIA_MD5 = "8cef38c1e501afd628d245a72f49bf05"
SHAPING_VERSION = "# ArabicShaping-15.1.0.txt"
RASAM_MAIN = {"structure {type:text;}", "structure {type:MainZone;}"}
PAGE_NS = "{http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15}"
ALTO_NS = "{http://www.loc.gov/standards/alto/ns-v4#}"
_CTRL = re.compile(r"[\t\r\n‎‏‪-‮⁦-⁩]")


def natural_key(s: str):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def clean(text: str) -> str:
    return re.sub(r" {2,}", " ", _CTRL.sub(" ", text)).strip()


def _md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rasam_lines(root: Path) -> tuple[list[dict], list[dict]]:
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    if head.stdout.strip() != RASAM_COMMIT:
        raise RuntimeError(f"RASAM clone is at {head.stdout.strip()}, expected {RASAM_COMMIT}")
    files = sorted((root / "page").glob("rasam*/*.xml"), key=lambda p: natural_key(p.name))
    if len(files) != 547:
        raise RuntimeError(f"expected 547 RASAM PAGE files, found {len(files)}")
    by_ms: dict[str, list[Path]] = {}
    for f in files:
        m = re.match(r"(.+)_(\d+[a-z]?)\.xml$", f.name)
        if not m:
            raise RuntimeError(f"unexpected RASAM file name {f.name}")
        by_ms.setdefault(m.group(1), []).append(f)
    rows, mss = [], []
    for ms, pages in sorted(by_ms.items()):
        n_lines = 0
        for pi, f in enumerate(sorted(pages, key=lambda p: natural_key(p.name))):
            root_el = ET.parse(f).getroot()
            bi = 0
            for reg in root_el.iter(f"{PAGE_NS}TextRegion"):
                if (reg.get("custom") or "") not in RASAM_MAIN:
                    continue
                li = 0
                for ln in reg.findall(f"{PAGE_NS}TextLine"):
                    u = ln.find(f"{PAGE_NS}TextEquiv/{PAGE_NS}Unicode")
                    text = clean(u.text or "") if u is not None else ""
                    if not text:
                        continue
                    rows.append({"script": "ARA", "ms": ms, "page": f.stem, "page_idx": pi, "block_idx": bi,
                                 "line_idx": li, "para_start": int(li == 0), "text": text})
                    li += 1
                    n_lines += 1
                bi += 1
        mss.append({"script": "ARA", "ms": ms, "shelfmark": ms.replace("BULAC_MS_ARA_", "BULAC MS.ARA."),
                    "pages": len(pages), "lines": n_lines, "script_type": "Maghribi", "genre": "", "date": "",
                    "source": f"RASAM (calfa-co/rasam-dataset@{RASAM_COMMIT[:7]})", "license": "Apache-2.0"})
    return rows, mss


def biblia_lines(zip_path: Path) -> tuple[list[dict], list[dict]]:
    if _md5(zip_path) != BIBLIA_MD5:
        raise RuntimeError(f"{zip_path} md5 does not match the Zenodo record ({BIBLIA_MD5})")
    z = zipfile.ZipFile(zip_path)
    cat = list(csv.DictReader(z.read("BiblIA_dataset/catalogue.txt").decode("utf-8").splitlines(), delimiter="\t"))
    meta = {r["filename"]: r for r in cat}
    xmls = {n.split("/")[-1]: n for n in z.namelist() if n.endswith(".xml")}
    if set(meta) != set(xmls):
        raise RuntimeError("BiblIA catalogue and XML files differ")
    by_ms: dict[str, list[str]] = {}
    for fn, r in meta.items():
        by_ms.setdefault(r["Shelfmark"], []).append(fn)
    rows, mss = [], []
    for ms, pages in sorted(by_ms.items()):
        n_lines = 0
        for pi, fn in enumerate(sorted(pages, key=natural_key)):
            root_el = ET.fromstring(z.read(xmls[fn]))
            labels = {t.get("ID"): t.get("LABEL") for t in root_el.iter(f"{ALTO_NS}OtherTag")}
            bi = 0
            for blk in root_el.iter(f"{ALTO_NS}TextBlock"):
                tags = [labels.get(x, x) for x in (blk.get("TAGREFS") or "").split()]
                if tags != ["Main"]:
                    continue
                li = 0
                for ln in blk.findall(f"{ALTO_NS}TextLine"):
                    text = clean(" ".join(s.get("CONTENT") or "" for s in ln.findall(f"{ALTO_NS}String")))
                    if not text:
                        continue
                    rows.append({"script": "HEB", "ms": ms, "page": fn[:-4], "page_idx": pi, "block_idx": bi,
                                 "line_idx": li, "para_start": int(li == 0), "text": text})
                    li += 1
                    n_lines += 1
                bi += 1
        r0 = meta[sorted(pages)[0]]
        shelf = ms if ms.startswith(r0["library"]) else f"{r0['library']} {ms}"
        mss.append({"script": "HEB", "ms": ms, "shelfmark": shelf, "pages": len(pages),
                    "lines": n_lines, "script_type": r0["script_type"], "genre": r0["Biblical_or_Rabbinic"],
                    "date": r0["Date"], "source": "BiblIA (Zenodo 5167263)", "license": "CC-BY-NC-SA-4.0"})
    return rows, mss


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rasam", type=Path, required=True)
    ap.add_argument("--biblia", type=Path, required=True)
    ap.add_argument("--shaping", type=Path, required=True)
    a = ap.parse_args()
    if not a.shaping.read_text(encoding="utf-8").startswith(SHAPING_VERSION):
        raise RuntimeError(f"{a.shaping} is not {SHAPING_VERSION}")
    ara, ara_ms = rasam_lines(a.rasam)
    heb, heb_ms = biblia_lines(a.biblia)
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["script", "ms", "page", "page_idx", "block_idx", "line_idx", "para_start", "text"]
    with open(OUT / "lines.tsv", "w", encoding="utf-8", newline="") as fh:
        fh.write("# series-6 allography controls; built by tools/build_allograph.py; text exactly as transcribed\n")
        w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar=None)
        w.writeheader()
        for r in ara + heb:
            if "\t" in r["text"]:
                raise RuntimeError("tab in text")
            w.writerow(r)
    mcols = ["script", "ms", "shelfmark", "pages", "lines", "script_type", "genre", "date", "source", "license"]
    with open(OUT / "manuscripts.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, mcols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in ara_ms + heb_ms:
            w.writerow(r)
    shutil.copyfile(a.shaping, OUT / "ArabicShaping.txt")
    summary = {s: {"manuscripts": len(m), "pages": sum(x["pages"] for x in m), "lines": len(r),
                   "lines_per_ms": dict(Counter(x["ms"] for x in r))}
               for s, r, m in (("ARA", ara, ara_ms), ("HEB", heb, heb_ms))}
    summary["sources"] = {"RASAM_commit": RASAM_COMMIT, "BiblIA_md5": BIBLIA_MD5, "ArabicShaping": SHAPING_VERSION}
    (OUT / "build_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ARA {len(ara)} lines / {len(ara_ms)} MSS; HEB {len(heb)} lines / {len(heb_ms)} MSS -> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
