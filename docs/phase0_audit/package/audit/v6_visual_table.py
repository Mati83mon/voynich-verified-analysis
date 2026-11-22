"""V6. Final per-page table: repository LLM raw file vs ZL3b (+ other human transcribers) vs the
image (objective glyph-agnostic measurements from V3 + the auditor's manual visual reading).

MANUAL holds the auditor's visual observations on Beinecke IIIF full-resolution scans, strip by
strip (results/visual/strips/*), recorded before looking up the page in ZL3b unless marked
blind=False. The auditor is itself a vision model: these counts are an independent but fallible
reading and are reported together with their agreement with ZL3b on the same page.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import load_ivtff, md_table, write_json, RESULTS  # noqa: E402

REPO_PAGE = {"f108r": "page-194.jpg", "f112v": "page-199.jpg", "f114v": "page-203.jpg", "f115r": "page-204.jpg",
             "f115v": "page-205.jpg", "f26r": "page-052.jpg", "f67v": "page-123.jpg", "f81v": "page-149.jpg",
             "f75r": "page-136.jpg"}

MANUAL = {
    # y_gallows: words whose first glyph is EVA y followed by a gallows (upper bound for ytedy)
    # ytedy / yshedy: word shapes confirmed as such; repeats_seen: adjacent identical pairs noticed
    # longest_run: longest run of identical adjacent words noticed
    "f108r": {"blind": True, "y_gallows": 12, "ytedy": 0, "yshedy": 0, "repeats_seen": 3, "longest_run": 2,
              "note": "7 strips; y+gallows shapes mostly y+k; no 5-glyph y-t-e-d-y word confirmed"},
    "f112v": {"blind": False, "y_gallows": 0, "ytedy": 0, "yshedy": 0, "repeats_seen": 3, "longest_run": 2,
              "note": "first page read = calibration: first pass missed all 6 y+k words (read 'y' as 'g'); 1 of 3 flagged repeats real"},
    "f114v": {"blind": True, "y_gallows": 7, "ytedy": 0, "yshedy": 0, "repeats_seen": 1, "longest_run": 2,
              "note": "6 strips; near-forms yteedy / ytedshedy present per ZL3b; flagged repeat likely false positive"},
    "f115r": {"blind": True, "y_gallows": 3, "ytedy": 0, "yshedy": 0, "repeats_seen": 4, "longest_run": 2,
              "note": "6 strips; repeats daiin daiin, qokain qokain, qokchedy qokchedy seen"},
    "f115v": {"blind": True, "y_gallows": 11, "ytedy": 0, "yshedy": 1, "repeats_seen": 4, "longest_run": 2,
              "note": "7 strips; yshedy at line 19 confirmed on zoom (zoom made after ZL3b lookup)"},
    "f26r": {"blind": False, "y_gallows": 7, "ytedy": 4, "yshedy": 0, "repeats_seen": 2, "longest_run": 2,
             "note": "positive control: 4 ytedy visible at ZL3b lines 2, 4 (x2), 8"},
    "f67v": {"blind": True, "y_gallows": 3, "ytedy": 0, "yshedy": 0, "repeats_seen": 0, "longest_run": 1,
             "note": "foldout, 6 crops of radial/ring/label text; no y-sh-e-d-y word"},
    "f81v": {"blind": False, "y_gallows": None, "ytedy": 3, "yshedy": 0, "repeats_seen": 1, "longest_run": 2,
             "note": "positive control, only lines 11-14 inspected: ytedy at line 12 and the manuscript's only 'ytedy ytedy' (line 13) are visible and are in ZL3b/IT2a"},
    "f75r": {"blind": False, "y_gallows": None, "ytedy": None, "yshedy": None, "repeats_seen": 1, "longest_run": 4,
             "note": "positive control, only lines ~10-16 inspected: 'qokedy x4' (line 13, split by the drawing) visible and in ZL3b/IT2a"},
}


def zl_counts(T, folio_prefix: str) -> dict:
    lines = [ln for ln in T.lines if re.fullmatch(re.escape(folio_prefix) + r"\d*", ln.folio)]
    toks = [t for ln in lines for t in ln.tokens]
    best = 1
    for ln in lines:
        cur = 1
        for a, b in zip(ln.tokens, ln.tokens[1:]):
            cur = cur + 1 if a == b else 1
            best = max(best, cur)
    return {"tokens": len(toks), "ytedy": toks.count("ytedy"), "yshedy": toks.count("yshedy"),
            "y_gallows": sum(1 for t in toks if re.match(r"^y[tkpf]", t)),
            "repeats": sum(1 for ln in lines for a, b in zip(ln.tokens, ln.tokens[1:]) if a == b), "longest_run": best}


def main() -> dict:
    zl, it = load_ivtff("ZL3b-n.txt"), load_ivtff("IT2a-n.txt")
    v2 = json.loads((RESULTS / "v2_interlinear.json").read_text())
    v3 = json.loads((RESULTS / "v3_image_metrics.json").read_text())
    a1 = json.loads((RESULTS / "a1_transcription_fidelity.json").read_text())
    llm_by_folio = {}
    for r in a1["files"]:
        if r.get("n_tokens"):
            key = "f" + r["folio"].lstrip("0")
            if key not in llm_by_folio or r["n_tokens"] > llm_by_folio[key]["n_tokens"]:
                llm_by_folio[key] = r
    rows, out = [], {}
    for f, man in MANUAL.items():
        z, i = zl_counts(zl, f), zl_counts(it, f)
        v2f = {k: v for k, v in v2["per_folio"].items() if re.fullmatch(re.escape(f) + r"\d*", k)}
        llm = next((v2f[k]["LLM raw (repo)"] for k in v2f if "LLM raw (repo)" in v2f[k]), None)
        if llm is None and f in llm_by_folio:
            r = llm_by_folio[f]
            llm = {"tokens": r["n_tokens"], "ytedy": r["ytedy_llm"], "yshedy": r["yshedy_llm"], "immediate_repeats": None}
        others = sorted({src for k in v2f for src in v2f[k] if src.startswith("LSI-")})
        others_ytedy = {src: sum(v2f[k][src]["ytedy"] for k in v2f if src in v2f[k]) for src in others}
        img = v3["pages"].get(f)
        row = {
            "folio": f, "repo_image": REPO_PAGE[f],
            "raw_ytedy": llm["ytedy"] if llm else "—", "ZL3b_ytedy": z["ytedy"], "IT2a_ytedy": i["ytedy"],
            "other_transcribers_ytedy": ", ".join(f"{k[4:]}={v}" for k, v in others_ytedy.items()) or "—",
            "image_ytedy": man["ytedy"],
            "raw_yshedy": llm["yshedy"] if llm else "—", "ZL3b_yshedy": z["yshedy"], "image_yshedy": man["yshedy"],
            "ZL3b_y_gallows": z["y_gallows"], "image_y_gallows": man["y_gallows"],
            "raw_repeats": llm.get("immediate_repeats") if llm else "—", "ZL3b_repeats": z["repeats"],
            "image_repeats_seen": man["repeats_seen"], "ZL3b_longest_run": z["longest_run"], "image_longest_run": man["longest_run"],
            "raw_tokens": llm["tokens"] if llm else "—", "ZL3b_tokens": z["tokens"],
            "image_word_blobs": img["words"] if img else "—", "image_lines": img["lines"] if img else "—",
            "blind": man["blind"], "note": man["note"],
        }
        rows.append(row)
        out[f] = row
    write_json(out, "v6_visual_table.json")
    md = "# V6 — ytedy / yshedy: repository LLM file vs human transliterations vs image\n\n"
    md += md_table(rows, ["folio", "repo_image", "raw_ytedy", "ZL3b_ytedy", "IT2a_ytedy", "other_transcribers_ytedy", "image_ytedy",
                          "raw_yshedy", "ZL3b_yshedy", "image_yshedy", "ZL3b_y_gallows", "image_y_gallows",
                          "raw_repeats", "ZL3b_repeats", "image_repeats_seen", "ZL3b_longest_run", "image_longest_run",
                          "raw_tokens", "ZL3b_tokens", "image_word_blobs", "blind"])
    md += "\n\nNotes:\n" + "\n".join(f"- {r['folio']}: {r['note']}" for r in rows) + "\n"
    (RESULTS / "v6_visual_table.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
    print((RESULTS / "v6_visual_table.md").read_text())
