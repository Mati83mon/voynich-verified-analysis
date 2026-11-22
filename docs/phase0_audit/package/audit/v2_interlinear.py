"""V2. Does every independent human transcriber agree with ZL3b on ytedy / yshedy and on
immediate word repetitions?  Source: Landini-Stolfi interlinear archive (LSI_ivtff_0d.txt,
release 1.6e6): C = Currier (+list), F = First Study Group (Friedman), H = Takahashi,
U = Stolfi, V = Grove, plus partial transcribers. Compared with ZL3b and IT2a and with the
repository's LLM 'raw' files for the same folios."""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.a1_transcription_fidelity import raw_file_index  # noqa: E402
from audit.common import (TRANSLIT, extract_llm_tokens, load_ivtff, md_table, repo_root,  # noqa: E402
                          write_json, RESULTS)

LOC = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([^;>]*);([A-Z])>\s*(.*)$")
NAMES = {"C": "Currier (+list)", "F": "First Study Group (Friedman)", "H": "Takahashi", "U": "Stolfi",
         "V": "Grove", "T": "Tiltman", "L": "Latham", "R": "Roe", "N": "Landini", "K": "Kluge", "Z": "Zandbergen"}
TARGETS = ["f26r", "f67v1", "f67v2", "f103r", "f108r", "f108v", "f111r", "f111v", "f112r", "f112v", "f113r",
           "f114v", "f115r", "f115v", "f116r"]


def clean(txt: str) -> list[list[str]]:
    """Return tokens as lists; illegible tokens are kept as None so that line length is preserved."""
    txt = re.sub(r"<![^>]*>", "", txt)
    txt = re.sub(r"<[^>]*>", ".", txt)
    txt = txt.replace("!", "")                     # alignment filler in the interlinear file
    txt = re.sub(r"\{[^}]*\}", "", txt)
    txt = txt.replace(",", ".")
    out = []
    for t in re.split(r"[.\s]+", txt):
        if not t:
            continue
        out.append(None if re.search(r"[?*%@&]", t) else re.sub(r"[^a-z]", "", t) or None)
    return out


def load_lsi() -> dict[str, dict[str, list]]:
    """transcriber -> folio -> list of lines (each a token list)."""
    data: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    with open(TRANSLIT / "LSI_ivtff_0d.txt", encoding="latin-1") as fh:
        for raw in fh:
            m = LOC.match(raw.rstrip("\n"))
            if m:
                folio, _, _, who, txt = m.groups()
                data[who][folio].append(clean(txt))
    return data


def stats(lines: list[list]) -> dict:
    toks = [t for ln in lines for t in ln]
    legible = [t for t in toks if t]
    reps = sum(1 for ln in lines for a, b in zip(ln, ln[1:]) if a and a == b)
    return {"tokens": len(toks), "legible": len(legible), "lines": len(lines),
            "ytedy": legible.count("ytedy"), "yshedy": legible.count("yshedy"),
            "yt_words": sum(1 for t in legible if t.startswith("yt")),
            "y_gallows_words": sum(1 for t in legible if re.match(r"^y(t|k|p|f|ch?t|ck|cth|ckh)", t)),
            "immediate_repeats": reps,
            "ytedy_ytedy": sum(1 for ln in lines for a, b in zip(ln, ln[1:]) if a == b == "ytedy")}


def main() -> dict:
    repo = repo_root()
    lsi = load_lsi()
    zl, it = load_ivtff("ZL3b-n.txt"), load_ivtff("IT2a-n.txt")

    def ivtff_lines(T, folio):
        return [ln.tokens for ln in T.lines if ln.folio == folio]

    # LLM files per folio stem
    llm = {}
    for rel, stems, who in raw_file_index(repo):
        if len(stems) == 1:
            toks = []
            for r in rel.split("+"):
                toks.extend(extract_llm_tokens(repo / r))
            llm.setdefault(stems[0].lstrip("0"), []).append(toks)

    def llm_stats(stem: str) -> dict | None:
        files = llm.get(stem)
        if not files:
            return None
        toks = max(files, key=len)                     # the file used in the repo's statistics
        # repetition in LLM text: consecutive identical tokens in the flattened stream
        return {"tokens": len(toks), "ytedy": toks.count("ytedy"), "yshedy": toks.count("yshedy"),
                "immediate_repeats": sum(1 for a, b in zip(toks, toks[1:]) if a == b),
                "ytedy_ytedy": sum(1 for a, b in zip(toks, toks[1:]) if a == b == "ytedy")}

    rows = []
    per_folio = {}
    for folio in TARGETS:
        entry = {"ZL3b": stats(ivtff_lines(zl, folio)), "IT2a": stats(ivtff_lines(it, folio))}
        for who in ("C", "F", "H", "U", "V", "T", "L", "R", "N"):
            if folio in lsi.get(who, {}):
                entry[f"LSI-{who}"] = stats(lsi[who][folio])
        stem = re.sub(r"^f", "", re.sub(r"(\d+[rv])\d+$", r"\1", folio))
        ls = llm_stats(stem)
        if ls:
            entry["LLM raw (repo)"] = ls
        per_folio[folio] = entry
        for src, s in entry.items():
            rows.append({"folio": folio, "source": src, **{k: s.get(k, "") for k in ("tokens", "lines", "ytedy", "yshedy", "yt_words", "immediate_repeats", "ytedy_ytedy")}})

    # whole-manuscript totals per complete-ish transcriber
    totals = {}
    for who in ("C", "F", "H", "U", "V"):
        lines = [ln for f in lsi[who] for ln in lsi[who][f]]
        s = stats(lines)
        s["folios"] = len(lsi[who])
        totals[f"LSI-{who} {NAMES[who]}"] = s
    totals["ZL3b"] = stats([ln.tokens for ln in zl.lines]) | {"folios": len(zl.folios)}
    totals["IT2a"] = stats([ln.tokens for ln in it.lines]) | {"folios": len(it.folios)}

    out = {"per_folio": per_folio, "totals": totals, "transcriber_names": NAMES}
    write_json(out, "v2_interlinear.json")
    md = "# V2 — ytedy / yshedy / repetitions across independent transcribers\n\n"
    md += md_table(rows, ["folio", "source", "tokens", "lines", "ytedy", "yshedy", "yt_words", "immediate_repeats", "ytedy_ytedy"])
    md += "\n\n## Whole-manuscript totals\n\n"
    md += md_table([{"source": k, **v} for k, v in totals.items()],
                   ["source", "folios", "tokens", "legible", "ytedy", "yshedy", "yt_words", "immediate_repeats", "ytedy_ytedy"])
    (RESULTS / "v2_interlinear.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
    print((RESULTS / "v2_interlinear.md").read_text())
