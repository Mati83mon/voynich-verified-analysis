"""Build the series-2 diplomatic control corpora from local clones of the source datasets.

    python -m tools.build_diplomatic --sources /path/to/clones

`--sources` must contain one directory per entry of tools/diplomatic_registry.SOURCES (names in the `dir`
field), checked out at the pinned commit (verified with git; the ReF release is verified by file hashes written
to data/controls/diplomatic/source_files.tsv).

Outputs (data/controls/diplomatic/):
  lines.tsv          one row per manuscript text line, in reading order
  manuscripts.csv    registry of every manuscript considered, with inclusion flags and reasons
  source_files.tsv   SHA-256 of every source XML file that contributed lines
  build_summary.json descriptive counts only (lines, tokens, pages per manuscript) - no positional statistics

Line selection (ALTO): TextLines of type DefaultLine (or untyped / 'default') inside blocks tagged MainZone*, or
inside untagged blocks with >= 5 lines (CIHAM Liber leaves its main text blocks untagged). HeadingLine,
InterlinearLine, DropCapitalLine, MusicLine and every other zone (margins, running titles, numbering...) are
excluded. Reading order = order of blocks and lines in the file.
Paragraph starts (ALTO): (a) line beginning with a pilcrow; (b) first DefaultLine after a HeadingLine (within the
manuscript, reading order); (c) the main line next to a DropCapitalZone (topmost main line overlapping the zone
vertically, starting right of the zone's left edge, within 3 zone widths of its right edge). If the zone has a
transcribed DropCapitalLine, its letters are prefixed to the first token of that line; if not, the first token is
replaced by the placeholder '?' (initial letter unknown) - its position is kept, its glyphs are not counted.
Mid-line pilcrows start a new paragraph (para_id increments) without making the line paragraph-initial.
Each page starts a new para_id (no paragraph-start flag: medieval text runs on across pages).
ReF (CorA-XML): tok_dipl/@utf in the manuscript line ranges of <layoutinfo>; lines whose tokens all lie inside a
<title> shifttag are headings (excluded; next line paragraph-initial); a line whose first diplomatic token is an
initial (trans starts with '*{') is paragraph-initial. At most REF_MAX_LINES lines per text (whole pages, in order).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from analysis.diplomatic_text import UNK, tokenize
from analysis.paths import CONTROLS, ROOT
from tools.diplomatic_registry import ALTO_MANUSCRIPTS, REF_EXCLUDE, REF_MAX_LINES, REF_MED, SOURCES

OUT = CONTROLS / "diplomatic"
MAIN_LINE_TYPES = {"DefaultLine", "default", None}
DROPCAP_MAX_LETTERS = 3      # a DropCapitalLine with more letters is a mislabelled text line


def _n_letters(text: str) -> int:
    return sum(1 for ch in text if ch.isalpha())
HEADING_LINE_TYPES = {"HeadingLine", "HeadingLine:rubric"}


def natural_key(s: str):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def git_head(repo: Path) -> str:
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{repo} is not a git checkout: {r.stderr.strip()}")
    return r.stdout.strip()


# ------------------------------------------------------------------------------------------------------------
# ALTO
# ------------------------------------------------------------------------------------------------------------
def _box(el, ns: str) -> tuple[float, float, float, float] | None:
    """(x, y, w, h) from the ALTO attributes, else from the polygon, else None."""
    if all(el.get(a) is not None for a in ("HPOS", "VPOS", "WIDTH", "HEIGHT")):
        return (float(el.get("HPOS")), float(el.get("VPOS")), float(el.get("WIDTH")), float(el.get("HEIGHT")))
    poly = el.find(f"{{{ns}}}Shape/{{{ns}}}Polygon")
    if poly is not None and poly.get("POINTS"):
        v = [float(x) for x in re.split(r"[\s,]+", poly.get("POINTS").strip()) if x]
        xs, ys = v[0::2], v[1::2]
        return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    return None


def parse_alto_page(path: Path) -> dict:
    root = ET.parse(path).getroot()
    ns = root.tag.split("}")[0].strip("{")
    if "alto" not in ns:
        raise ValueError(f"not an ALTO file: {path}")
    q = lambda t: f"{{{ns}}}{t}"  # noqa: E731
    tags = {t.get("ID"): t.get("LABEL") for t in root.iter(q("OtherTag"))}
    blocks = []
    for b in root.iter(q("TextBlock")):
        label = tags.get(b.get("TAGREFS")) if b.get("TAGREFS") else None
        lines = []
        for ln in b.iter(q("TextLine")):
            ltype = tags.get(ln.get("TAGREFS")) if ln.get("TAGREFS") else None
            strings = ln.findall(q("String"))
            text = " ".join(s.get("CONTENT", "") for s in strings)
            lines.append({"type": ltype, "text": text, "box": _box(ln, ns), "id": ln.get("ID")})
        blocks.append({"label": label, "box": _box(b, ns), "lines": lines})
    return {"blocks": blocks}


def _is_main_block(b: dict) -> bool:
    lab = b["label"]
    if lab is not None and lab.startswith("MainZone"):
        return True
    if lab is None:
        return sum(1 for ln in b["lines"] if ln["type"] in MAIN_LINE_TYPES) >= 5
    return False


def alto_manuscript_lines(ms: dict, repo: Path, stats: Counter, files_out: list) -> list[dict]:
    folder = repo / "data" / ms["folder"]
    if not folder.is_dir():
        raise FileNotFoundError(f"{folder} missing")
    pages = sorted(folder.glob("*.chocomufin.xml"), key=lambda p: natural_key(p.name))
    if not pages:
        raise FileNotFoundError(f"no .chocomufin.xml pages in {folder}")
    out: list[dict] = []
    para = -1
    heading_pending = False
    page_idx = 0
    for p in pages:
        if p.name.startswith("METS"):
            stats["skipped_mets_files"] += 1
            continue
        page = parse_alto_page(p)
        seq = []   # reading-order sequence of ('main'|'heading', line)
        for b in page["blocks"]:
            if not _is_main_block(b):
                continue
            for ln in b["lines"]:
                if ln["type"] in MAIN_LINE_TYPES:
                    seq.append(("main", ln))
                elif ln["type"] == "DropCapitalLine" and _n_letters(ln["text"]) > DROPCAP_MAX_LETTERS:
                    seq.append(("main", ln))            # full text line mislabelled as DropCapitalLine
                    stats["relabelled_DropCapitalLine_as_text"] += 1
                elif ln["type"] == "DropCapitalLine":
                    pass                                # a real drop capital inside the main zone (handled below)
                elif ln["type"] in HEADING_LINE_TYPES:
                    seq.append(("heading", ln))
                else:
                    stats[f"excluded_linetype:{ln['type']}"] += 1
        main_lines = [ln for kind, ln in seq if kind == "main"]
        # drop capitals: DropCapitalZone blocks, and DropCapitalLine lines written inside a main block
        dc_start: dict[str, str | None] = {}
        dropcaps = [(b["box"], "".join(ln["text"] for ln in b["lines"])) for b in page["blocks"]
                    if b["label"] == "DropCapitalZone"]
        dropcaps += [(ln["box"], ln["text"]) for b in page["blocks"] if _is_main_block(b) for ln in b["lines"]
                     if ln["type"] == "DropCapitalLine" and _n_letters(ln["text"]) <= DROPCAP_MAX_LETTERS]
        for box, dc_text in dropcaps:
            stats["dropcap_zones"] += 1
            if box is None:
                stats["dropcap_without_geometry"] += 1
                continue
            x, y, w, h = box
            cands = []
            for ln in main_lines:
                if ln["box"] is None:
                    continue
                lx, ly, lw, lh = ln["box"]
                if ly + lh < y or ly > y + h:
                    continue
                if lx < x - 0.1 * w or lx > x + w + 3 * max(w, 1.0):
                    continue
                cands.append((ly, ln["id"]))
            if not cands:
                stats["dropcap_unmatched"] += 1
                continue
            letters = "".join(ch for ch in dc_text if ch.isalpha())
            if len(letters) > DROPCAP_MAX_LETTERS:
                stats["dropcap_text_too_long_ignored"] += 1
                letters = ""
            target = min(cands)[1]
            dc_start[target] = letters or None
            stats["dropcap_matched"] += 1
            stats["dropcap_with_text" if letters else "dropcap_without_text"] += 1
        para += 1           # new page -> new paragraph id (no start flag)
        page_lines = 0
        for kind, ln in seq:
            if kind == "heading":
                heading_pending = True
                stats["heading_lines"] += 1
                continue
            tl = tokenize(ln["text"])
            toks = list(tl.tokens)
            if not toks:
                stats["empty_lines"] += 1
                continue
            is_dc = ln["id"] in dc_start
            start = tl.starts_paragraph or heading_pending or is_dc
            reason = ("pilcrow" if tl.starts_paragraph else "heading" if heading_pending else
                      "dropcap" if is_dc else "")
            if is_dc:
                letters = dc_start[ln["id"]]
                if letters is None:
                    toks[0] = UNK
                    stats["first_token_unknown_dropcap"] += 1
                else:
                    merged = tokenize(letters + toks[0]).tokens
                    if len(merged) != 1:
                        raise ValueError(f"drop-cap merge produced {merged!r} in {p}")
                    toks[0] = merged[0]
            if start:
                para += 1
                stats[f"para_start:{reason}"] += 1
            heading_pending = False
            # mid-line pilcrow: tokens after the break belong to a new paragraph; the line keeps the id of its
            # last paragraph (the across-line pair with the next line is then inside that paragraph)
            para_first = para
            for _ in tl.breaks_before:
                para += 1
            out.append({"ms": ms["ms"], "lang": ms["lang"], "page": p.name.replace(".chocomufin.xml", ""),
                        "page_idx": page_idx, "para_id": para, "para_id_first": para_first,
                        "para_start": int(start), "start_reason": reason if start else "",
                        "hyphen_end": int(tl.hyphen_end), "midline_breaks": ",".join(map(str, tl.breaks_before)),
                        "tokens": toks})
            page_lines += 1
        if page_lines:
            files_out.append((p, page_lines))
            page_idx += 1
        stats["pages"] += 1
    for i, r in enumerate(out):
        r["line_idx"] = i
    return out


# ------------------------------------------------------------------------------------------------------------
# ReF (CorA-XML)
# ------------------------------------------------------------------------------------------------------------
def ref_header(path: Path) -> dict:
    s = path.read_text(encoding="utf-8")
    m = re.search(r"<header>(.*?)</header>", s, re.S)
    if not m:
        return {}
    d = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep:
            d[k.strip()] = v.strip()
    return d


def _expand_range(rng: str, order: dict[str, int], ids: list[str]) -> list[str]:
    if ".." in rng:
        a, b = rng.split("..")
    else:
        a = b = rng
    return ids[order[a]:order[b] + 1]


def ref_manuscript_lines(path: Path, ms_id: str, stats: Counter) -> tuple[list[dict], int]:
    root = ET.parse(path).getroot()
    dipl_ids: list[str] = []
    dipl_utf: dict[str, str] = {}
    dipl_trans: dict[str, str] = {}
    dipl_tok: dict[str, str] = {}
    tok_ids: list[str] = []
    for tok in root.iter("token"):
        tid = tok.get("id")
        tok_ids.append(tid)
        for d in tok.findall("tok_dipl"):
            did = d.get("id")
            dipl_ids.append(did)
            dipl_utf[did] = d.get("utf", "")
            dipl_trans[did] = d.get("trans", "")
            dipl_tok[did] = tid
    order = {d: i for i, d in enumerate(dipl_ids)}
    tok_order = {t: i for i, t in enumerate(tok_ids)}
    title_tokens: set[str] = set()
    st = root.find("shifttags")
    if st is not None:
        for t in st.findall("title"):
            title_tokens.update(_expand_range(t.get("range"), tok_order, tok_ids))
    lay = root.find("layoutinfo")
    if lay is None:
        raise ValueError(f"{path}: no layoutinfo")
    lines_by_id = {ln.get("id"): ln for ln in lay.findall("line")}
    cols_by_id = {c.get("id"): c for c in lay.findall("column")}
    lid_order = [ln.get("id") for ln in lay.findall("line")]
    lid_pos = {l: i for i, l in enumerate(lid_order)}
    col_ids = [c.get("id") for c in lay.findall("column")]
    col_pos = {c: i for i, c in enumerate(col_ids)}
    out: list[dict] = []
    para = -1
    heading_pending = False
    page_idx = 0
    for page in lay.findall("page"):
        if len(out) >= REF_MAX_LINES:
            stats["ref_pages_capped"] += 1
            continue
        pname = f"{page.get('no')}{page.get('side') or ''}"
        cols = [c for c in _expand_ids(page.get("range"), col_pos, col_ids)]
        para += 1
        page_lines = 0
        for cid in cols:
            col = cols_by_id[cid]
            for lid in _expand_ids(col.get("range"), lid_pos, lid_order):
                ln = lines_by_id[lid]
                dids = _expand_range(ln.get("range"), order, dipl_ids)
                if not dids:
                    continue
                if all(dipl_tok[d] in title_tokens for d in dids):
                    heading_pending = True
                    stats["ref_heading_lines"] += 1
                    continue
                text = " ".join(dipl_utf[d] for d in dids if dipl_tok[d] not in title_tokens)
                tl = tokenize(text)
                if not tl.tokens:
                    stats["empty_lines"] += 1
                    continue
                initial = dipl_trans[dids[0]].startswith("*{")
                start = heading_pending or initial or tl.starts_paragraph
                if start:
                    para += 1
                    stats["ref_para_start:" + ("initial" if initial else "heading" if heading_pending
                                               else "pilcrow")] += 1
                heading_pending = False
                para_first = para
                for _ in tl.breaks_before:
                    para += 1
                out.append({"ms": ms_id, "lang": "deu", "page": pname, "page_idx": page_idx, "para_id": para,
                            "para_id_first": para_first, "para_start": int(start),
                            "start_reason": ("initial" if initial else "heading" if start and not tl.starts_paragraph
                                             else "pilcrow" if start else ""),
                            "hyphen_end": int(tl.hyphen_end), "midline_breaks": ",".join(map(str, tl.breaks_before)),
                            "tokens": list(tl.tokens)})
                page_lines += 1
        if page_lines:
            page_idx += 1
    for i, r in enumerate(out):
        r["line_idx"] = i
    return out, page_idx


def _expand_ids(rng: str, pos: dict[str, int], ids: list[str]) -> list[str]:
    if ".." in rng:
        a, b = rng.split("..")
    else:
        a = b = rng
    return ids[pos[a]:pos[b] + 1]


# ------------------------------------------------------------------------------------------------------------
def build(sources: Path) -> dict:
    stats: Counter = Counter()
    all_lines: list[dict] = []
    registry: list[dict] = []
    files: list[tuple[Path, int]] = []
    for key, src in SOURCES.items():
        repo = sources / src["dir"]
        if not repo.is_dir():
            raise FileNotFoundError(f"source {key}: {repo} missing")
        if key != "ReF":
            head = git_head(repo)
            if head != src["commit"]:
                raise RuntimeError(f"source {key}: checkout at {head}, registry pins {src['commit']}")
    for ms in ALTO_MANUSCRIPTS:
        src = SOURCES[ms["source"]]
        in_primary = ms["prose"] and ms["century"] in (14, 15)
        in_med = ms["prose"] and ms["med"]
        row = {k: ms[k] for k in ("ms", "source", "folder", "lang", "shelfmark", "century", "date", "type", "genre",
                                  "content", "link")}
        row.update({"license": src["license"], "source_url": src["url"], "source_commit": src["commit"],
                    "prose": int(ms["prose"]), "primary_1415": int(in_primary), "med": int(in_med)})
        if not (in_primary or in_med):
            row.update({"included": 0, "reason": "not prose by the pre-registered rule" if not ms["prose"]
                        else "outside 14th-15th c. and not in the MED set", "lines": 0, "pages": 0})
            registry.append(row)
            continue
        lines = alto_manuscript_lines(ms, sources / src["dir"], stats, files)
        row.update({"included": 1, "reason": "", "lines": len(lines),
                    "pages": len({r["page"] for r in lines})})
        registry.append(row)
        all_lines.extend(lines)
    # ReF
    ref_dir = sources / SOURCES["ReF"]["dir"]
    for path in sorted(ref_dir.glob("ref-*/F*.xml"), key=lambda p: p.stem):
        h = ref_header(path)
        if not h:
            continue
        sig = path.stem
        time_ = h.get("time", "")
        cent = time_.split(",")[0]
        if h.get("medium") != "Handschrift" or cent not in ("14", "15"):
            continue
        src = SOURCES["ReF"]
        row = {"ms": f"deu-ref-{sig}", "source": "ReF", "folder": f"{path.parent.name}/{path.name}", "lang": "deu",
               "shelfmark": f"{h.get('library', '')}, {h.get('library-shelfmark', '')}".strip(", "),
               "century": int(cent), "date": h.get("date", ""), "type": {"P": "prose", "V": "verse"}.get(h.get("genre"), h.get("genre", "")),
               "genre": h.get("text-type", ""), "content": h.get("text", ""), "link": "",
               "license": src["license"], "source_url": src["url"], "source_commit": src["commit"],
               "prose": int(h.get("genre") == "P"), "primary_1415": 0, "med": 0}
        if h.get("genre") != "P":
            row.update({"included": 0, "reason": "ReF header genre V (verse)", "lines": 0, "pages": 0})
        elif sig in REF_EXCLUDE:
            row.update({"prose": 1, "included": 0, "reason": REF_EXCLUDE[sig], "lines": 0, "pages": 0})
        else:
            lines, npages = ref_manuscript_lines(path, row["ms"], stats)
            row.update({"primary_1415": 1, "med": int(sig in REF_MED), "included": 1, "reason": "",
                        "lines": len(lines), "pages": npages})
            if sig in REF_MED:
                row["content"] += f" [{REF_MED[sig]}]"
            all_lines.extend(lines)
            files.append((path, len(lines)))
        registry.append(row)
    return {"lines": all_lines, "registry": registry, "files": files, "stats": stats}


def write(result: dict, sources: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["ms", "lang", "page", "page_idx", "line_idx", "para_id", "para_id_first", "para_start", "start_reason",
            "hyphen_end", "midline_breaks", "tokens"]
    with open(OUT / "lines.tsv", "w", encoding="utf-8", newline="") as fh:
        fh.write("# series-2 diplomatic control corpus; built by tools/build_diplomatic.py; see DATA_PROVENANCE.md\n")
        fh.write("\t".join(cols) + "\n")
        for r in result["lines"]:
            vals = [str(r[c]) if c != "tokens" else " ".join(r["tokens"]) for c in cols]
            if any("\t" in v or "\n" in v for v in vals):
                raise ValueError(f"tab/newline inside a field: {r['ms']} {r['page']}")
            fh.write("\t".join(vals) + "\n")
    reg_cols = ["ms", "included", "reason", "lang", "shelfmark", "century", "date", "type", "genre", "content",
                "prose", "primary_1415", "med", "lines", "pages", "source", "folder", "license", "source_url",
                "source_commit", "link"]
    with open(OUT / "manuscripts.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=reg_cols)
        w.writeheader()
        for r in result["registry"]:
            w.writerow({c: r.get(c, "") for c in reg_cols})
    with open(OUT / "source_files.tsv", "w", encoding="utf-8") as fh:
        fh.write("sha256\tlines_used\tpath_relative_to_sources\n")
        for p, n in result["files"]:
            fh.write(f"{sha256_file(p)}\t{n}\t{p.relative_to(sources)}\n")
    per_ms = Counter(r["ms"] for r in result["lines"])
    tok = Counter()
    for r in result["lines"]:
        tok[r["ms"]] += sum(1 for t in r["tokens"] if t != UNK)
    summary = {"stats": dict(result["stats"]), "n_lines": len(result["lines"]),
               "n_manuscripts": len(per_ms),
               "per_manuscript": {m: {"lines": per_ms[m], "tokens": tok[m]} for m in sorted(per_ms)}}
    (OUT / "build_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", required=True, type=Path)
    args = ap.parse_args()
    res = build(args.sources.resolve())
    write(res, args.sources.resolve())
    print(json.dumps(dict(res["stats"]), indent=1, ensure_ascii=False))
    print(f"lines: {len(res['lines'])}, manuscripts included: "
          f"{sum(r['included'] for r in res['registry'])} of {len(res['registry'])}")


if __name__ == "__main__":
    sys.exit(main())
