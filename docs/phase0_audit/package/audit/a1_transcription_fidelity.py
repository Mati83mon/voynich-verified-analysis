"""A1. Are the repository's `*_raw.txt` "transcriptions" (produced by Claude Vision / Gemini /
Perplexity according to their own headers) faithful to the manuscript?

Reference: ZL3b (Zandbergen-Landini IVTFF, v3b 2025). Positive control: IT2a (Takahashi),
an independent human transliteration of the same folios. Negative control: ZL3b text of a
*different* folio of the same illustration section.

Metrics per file
  attested   share of tokens whose word type exists anywhere in ZL3b (is it Voynichese at all?)
  prec       share of tokens whose type occurs on the claimed folio
  cos        cosine similarity of token-frequency vectors, claimed folio
  rank       rank of the claimed folio among all 226 ZL3b folios by cosine (1 = best)
  wer        word error rate (token Levenshtein / len(reference))
"""
from __future__ import annotations

import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import (extract_llm_tokens, load_ivtff, md_table, repo_root, write_json, RESULTS)  # noqa: E402

FME = "data/v2/transcriptions/full_manuscript_extraction"


def cosine(a: Counter, b: Counter) -> float:
    num = sum(a[k] * b[k] for k in a.keys() & b.keys())
    den = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return num / den if den else 0.0


def raw_file_index(repo: Path) -> list[tuple[str, list[str], str]]:
    """(relative path, claimed folio stems, extractor/LLM named in header)."""
    items: list[tuple[str, list[str], str]] = []
    base = repo / FME
    for p in sorted(base.glob("voynich_*_raw.txt")):
        m = re.match(r"voynich_(\d+[rv])_raw\.txt", p.name)
        items.append((str(p.relative_to(repo)), [m.group(1)], ""))
    for name, fol in [("page_001r_raw.txt", ["1r"]), ("page_033v_raw.txt", ["33v"]),
                      ("57v_raw.txt", ["57v"]), ("58r_raw.txt", ["58r"]),
                      ("Odczyty_Perplexity/strona_001r_raw.txt", ["1r"])]:
        items.append((f"{FME}/{name}", fol, ""))
    astro = base / "ASTRONOMICAL_SECTION"
    grouped: dict[tuple[str, ...], list[str]] = {}
    for p in sorted(astro.glob("*_RAW.txt")):
        stem = p.name.replace("_RAW.txt", "")
        stem = re.sub(r"_part\d+", "", stem)
        fols = tuple(stem.split("_"))
        grouped.setdefault(fols, []).append(str(p.relative_to(repo)))
    for fols, paths in grouped.items():
        items.append(("+".join(paths), list(fols), ""))
    items.append(("voynich_103r_raw.txt", ["103r"], ""))
    items.append(("voynich_67v_raw.txt", ["67v"], ""))
    # label the producing model from the header
    out = []
    for rel, fols, _ in items:
        head = " ".join((repo / r).read_text(encoding="utf-8", errors="replace")[:600] for r in rel.split("+"))
        who = ("Claude Vision API" if "Claude Vision" in head else
               "Gemini" if "Gemini" in head else
               "Perplexity" if "Perplexity" in rel else "LLM (unlabelled)")
        out.append((rel, fols, who))
    return out


def evaluate(tokens: list[str], ref_folios: list[str], zl, vocab_all: set[str], tf_by_folio: dict[str, Counter]) -> dict:
    ref = [t for f in ref_folios for t in zl.folios[f]]
    ref_types = set(ref)
    tf = Counter(tokens)
    claimed = Counter(ref)
    sims = sorted(((cosine(tf, c), f) for f, c in tf_by_folio.items()), reverse=True)
    claimed_cos = cosine(tf, claimed)
    # rank of claimed folio(s): treat multi-part folio as one merged unit
    rank = 1 + sum(1 for s, f in sims if f not in ref_folios and s > claimed_cos)
    wer = Levenshtein.distance(tokens, ref) / max(1, len(ref))
    return {
        "n_tokens": len(tokens), "n_ref": len(ref),
        "attested": sum(1 for t in tokens if t in vocab_all) / max(1, len(tokens)),
        "prec": sum(1 for t in tokens if t in ref_types) / max(1, len(tokens)),
        "cos": claimed_cos, "rank": rank, "best_match": sims[0][1], "best_cos": sims[0][0],
        "wer": wer,
        "ytedy_llm": tf["ytedy"], "ytedy_real": claimed["ytedy"],
        "yshedy_llm": tf["yshedy"], "yshedy_real": claimed["yshedy"],
    }


def main() -> dict:
    repo = repo_root()
    zl = load_ivtff("ZL3b-n.txt")
    it = load_ivtff("IT2a-n.txt")
    vocab_all = set(zl.tokens())
    tf_by_folio = {f: Counter(t) for f, t in zl.folios.items() if t}
    rng = random.Random(408)

    rows, ctrl_pos, ctrl_neg = [], [], []
    for rel, stems, who in raw_file_index(repo):
        toks: list[str] = []
        for r in rel.split("+"):
            toks.extend(extract_llm_tokens(repo / r))
        ref_folios = [f for s in stems for f in zl.folios_matching(s)]
        if not ref_folios:
            raise RuntimeError(f"claimed folio {stems} not found in ZL3b")
        if not toks:
            rows.append({"file": rel, "folio": "+".join(stems), "model": who, "n_tokens": 0})
            continue
        r = evaluate(toks, ref_folios, zl, vocab_all, tf_by_folio)
        r.update({"file": rel, "folio": "+".join(stems), "model": who,
                  "section": zl.section(ref_folios[0])})
        rows.append(r)

        # positive control: IT2a transliteration of the same folio(s)
        it_folios = [f for s in stems for f in it.folios_matching(s)]
        it_toks = [t for f in it_folios for t in it.folios[f]]
        if it_toks:
            pc = evaluate(it_toks, ref_folios, zl, vocab_all, tf_by_folio)
            pc.update({"folio": "+".join(stems)})
            ctrl_pos.append(pc)
        # negative control: another folio of the same section, as if it were a transcription
        same_sec = [f for f in zl.folios if zl.section(f) == zl.section(ref_folios[0]) and f not in ref_folios and zl.folios[f]]
        other = rng.choice(same_sec)
        nc = evaluate(zl.folios[other], ref_folios, zl, vocab_all, tf_by_folio)
        nc.update({"folio": "+".join(stems), "stand_in": other})
        ctrl_neg.append(nc)

    # ZODIAC_SECTION_COMPLETE_RAW.json: the input of the YSHEDY 'Rosetta Stone' analysis
    import json as _json
    zod = _json.loads((repo / "ZODIAC_SECTION_COMPLETE_RAW.json").read_text(encoding="utf-8"))
    zod_rows = []
    for page in zod["pages"]:
        toks = re.findall(r"[a-z]+", page["raw_text"])
        stems = page["folio"].split("_")
        ref_folios = [f for s in stems for f in zl.folios_matching(s)]
        r = evaluate(toks, ref_folios, zl, vocab_all, tf_by_folio)
        r.update({"file": "ZODIAC_SECTION_COMPLETE_RAW.json", "folio": page["folio"], "model": "LLM (JSON)",
                  "section": zl.section(ref_folios[0])})
        zod_rows.append(r)

    # unlabelled-folio files: best match search only
    unl = []
    for p in sorted((repo / "data/v2/transcriptions/raw").glob("voynich_*_raw.txt")):
        toks = extract_llm_tokens(p)
        tf = Counter(toks)
        sims = sorted(((cosine(tf, c), f) for f, c in tf_by_folio.items()), reverse=True)
        unl.append({"file": str(p.relative_to(repo)), "n_tokens": len(toks),
                    "attested": sum(1 for t in toks if t in vocab_all) / max(1, len(toks)),
                    "best_match": sims[0][1], "best_cos": sims[0][0], "g_share": sum(t.count("g") for t in toks) / max(1, sum(map(len, toks)))})

    def agg(rs, key):
        v = [r[key] for r in rs if key in r]
        return sum(v) / len(v) if v else float("nan")

    evaluated = [r for r in rows if r.get("n_tokens")]
    summary = {
        "n_files": len(rows), "n_evaluated": len(evaluated),
        "llm": {k: agg(evaluated, k) for k in ["attested", "prec", "cos", "wer", "rank"]},
        "llm_rank1_share": sum(1 for r in evaluated if r["rank"] == 1) / len(evaluated),
        "llm_top10_share": sum(1 for r in evaluated if r["rank"] <= 10) / len(evaluated),
        "positive_control_IT2a": {k: agg(ctrl_pos, k) for k in ["attested", "prec", "cos", "wer", "rank"]},
        "positive_rank1_share": sum(1 for r in ctrl_pos if r["rank"] == 1) / len(ctrl_pos),
        "negative_control_other_folio": {k: agg(ctrl_neg, k) for k in ["attested", "prec", "cos", "wer", "rank"]},
        "ytedy_total_llm_files": sum(r.get("ytedy_llm", 0) for r in evaluated),
        "ytedy_total_real_same_folios": sum(r.get("ytedy_real", 0) for r in evaluated),
        "yshedy_total_llm_files": sum(r.get("yshedy_llm", 0) for r in evaluated),
        "yshedy_total_real_same_folios": sum(r.get("yshedy_real", 0) for r in evaluated),
        "unlabelled_raw_pages": {
            "n": len(unl), "mean_attested": agg(unl, "attested"), "mean_best_cos": agg(unl, "best_cos"),
            "mean_g_share": agg(unl, "g_share"),
        },
        "zl3b_g_share": sum(t.count("g") for t in zl.tokens()) / sum(len(t) for t in zl.tokens()),
        "zodiac_json": {"n_pages": len(zod_rows), "tokens": sum(r["n_tokens"] for r in zod_rows),
                        "yshedy_llm": sum(r["yshedy_llm"] for r in zod_rows),
                        "yshedy_family_llm": sum(len(re.findall(r"\bo?ysh[a-z]*", p["raw_text"])) for p in zod["pages"]),
                        "yshedy_real": sum(r["yshedy_real"] for r in zod_rows),
                        "mean_cos": agg(zod_rows, "cos"), "mean_rank": agg(zod_rows, "rank"),
                        "mean_prec": agg(zod_rows, "prec"), "mean_attested": agg(zod_rows, "attested")},
    }
    out = {"summary": summary, "files": rows, "positive_control": ctrl_pos, "negative_control": ctrl_neg,
           "unlabelled": unl, "zodiac_json": zod_rows}
    write_json(out, "a1_transcription_fidelity.json")

    cols = ["folio", "model", "n_tokens", "n_ref", "attested", "prec", "cos", "rank", "best_match", "wer", "ytedy_llm", "ytedy_real"]
    md = "# A1 — Fidelity of the repository's LLM 'raw' transcriptions vs ZL3b\n\n"
    md += md_table(evaluated, cols, {"attested": ".2f", "prec": ".2f", "cos": ".2f", "wer": ".2f"})
    md += "\n\n## Summary\n\n```\n" + __import__("json").dumps(summary, indent=2) + "\n```\n"
    (RESULTS / "a1_transcription_fidelity.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    res = main()
    import json
    print(json.dumps(res["summary"], indent=2))
