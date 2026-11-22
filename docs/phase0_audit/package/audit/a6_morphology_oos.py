"""A6. Out-of-sample validation of the morphological rules.

Rules as stated in the repository (morphological_analysis.py lines 393-414 are hard-coded prose,
not computed; COMPLETE_VOYNICH_DICTIONARY_v4.json 'morphemes'):
  R1  prefixes ch- qo- yt- sh- ot- ok- of- are productive; yt- 'extremely common', of- 'very common', cz- exists
  R2  suffixes -edy -ol -aiin -ain -ar -or are productive (case / verb markers)
  R3  ytedy is 'by far the most common word in the recipe section'
  R4  yt- = procedural marker 'deinde' -> should open procedural steps (line-initial enrichment)
  R5  yshedy is an 'instruction initiator' found in 90 % of cases at the start of sequences

Samples
  LLM-in     the repository's own LLM 'raw' files (what the rules were built on)
  real-in    ZL3b text of the same folios
  real-out   ZL3b text of every other folio (never used by the project)
  naibbe     Naibbe-cipher ciphertext of medieval Latin (a cipher with no morphemic meaning)
A rule 'generalizes' if its statistic in real-out is close to LLM-in; a rule that also holds for
Naibbe ciphertext cannot discriminate a morphemic-Latin reading from a verbose cipher.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.a1_transcription_fidelity import raw_file_index  # noqa: E402
from audit.a4_semantic_tests import IN_SAMPLE_STEMS  # noqa: E402
from audit.common import (extract_llm_tokens, load_ivtff, load_naibbe, md_table, repo_root,  # noqa: E402
                          write_json, RESULTS)

PREFIXES = ["ch", "qo", "yt", "sh", "ot", "ok", "of", "cz"]
SUFFIXES = ["edy", "ol", "aiin", "ain", "ar", "or"]


def affix_profile(tokens: list[str]) -> dict:
    n = len(tokens)
    prof = {f"{p}-": sum(1 for t in tokens if t.startswith(p)) / n for p in PREFIXES}
    prof.update({f"-{s}": sum(1 for t in tokens if t.endswith(s)) / n for s in SUFFIXES})
    prof["any claimed prefix"] = sum(1 for t in tokens if t.startswith(tuple(PREFIXES))) / n
    prof["any claimed suffix"] = sum(1 for t in tokens if t.endswith(tuple(SUFFIXES))) / n
    prof["prefix+suffix parse"] = sum(1 for t in tokens if t.startswith(tuple(PREFIXES)) and t.endswith(tuple(SUFFIXES))) / n
    c = Counter(tokens)
    prof["ytedy share"] = c["ytedy"] / n
    prof["ytedy rank"] = ([w for w, _ in c.most_common()].index("ytedy") + 1) if c["ytedy"] else None
    prof["n_tokens"] = n
    return prof


def line_initial(lines, pred) -> dict:
    tot = ini = n_first = 0
    for ln in lines:
        if not ln.is_paragraph or not ln.tokens:
            continue
        n_first += 1
        for i, t in enumerate(ln.tokens):
            if pred(t):
                tot += 1
                if i == 0:
                    ini += 1
    all_tokens = sum(len(ln.tokens) for ln in lines if ln.is_paragraph)
    base = n_first / all_tokens if all_tokens else float("nan")
    return {"occurrences_in_paragraph_lines": tot, "line_initial": ini,
            "line_initial_rate": ini / tot if tot else float("nan"), "baseline_rate": base,
            "enrichment": (ini / tot) / base if tot and base else float("nan")}


def main() -> dict:
    repo = repo_root()
    zl = load_ivtff("ZL3b-n.txt")
    in_folios = {f for s in IN_SAMPLE_STEMS for f in zl.folios_matching(s)}
    llm_in = []
    for rel, _, _ in raw_file_index(repo):
        for r in rel.split("+"):
            llm_in.extend(extract_llm_tokens(repo / r))
    real_in = [t for f in zl.folios if f in in_folios for t in zl.folios[f]]
    real_out = [t for f in zl.folios if f not in in_folios for t in zl.folios[f]]
    naibbe = load_naibbe("naibbe_audit_latin_medieval.txt")[:len(real_out)]
    recipe_real = [t for f in zl.folios if zl.section(f) == "S" for t in zl.folios[f]]
    recipe_real_out = [t for f in zl.folios if zl.section(f) == "S" and f not in in_folios for t in zl.folios[f]]

    profiles = {"LLM-in (repo raw files)": affix_profile(llm_in), "real-in (ZL3b same folios)": affix_profile(real_in),
                "real-out (ZL3b other folios)": affix_profile(real_out), "Naibbe ciphertext (Latin)": affix_profile(naibbe),
                "real recipe section S (all)": affix_profile(recipe_real),
                "real recipe section S (out-of-sample)": affix_profile(recipe_real_out)}
    lines_in = [ln for ln in zl.lines if ln.folio in in_folios]
    lines_out = [ln for ln in zl.lines if ln.folio not in in_folios]
    pos = {}
    for name, pred in [("yt- words", lambda t: t.startswith("yt")), ("ytedy", lambda t: t == "ytedy"),
                       ("yshedy", lambda t: t == "yshedy"), ("y- words (control)", lambda t: t.startswith("y")),
                       ("qo- words (control)", lambda t: t.startswith("qo")), ("ch- words (control)", lambda t: t.startswith("ch"))]:
        pos[name] = {"in": line_initial(lines_in, pred), "out": line_initial(lines_out, pred), "all": line_initial(zl.lines, pred)}
    # layout-conditioned word forms (a 1:1 word code of Latin predicts none)
    P = [ln for ln in zl.lines if ln.is_paragraph and ln.tokens]
    ptok = sum(len(ln.tokens) for ln in P)
    m_all = sum(1 for ln in P for t in ln.tokens if t.endswith("m"))
    m_fin = sum(1 for ln in P if ln.tokens[-1].endswith("m"))
    para = [ln for ln in zl.lines if ln.unit == "@P" and ln.tokens]
    gal_para = sum(1 for ln in para if ln.tokens[0][:1] in "ptkf")
    gal_all = sum(1 for ln in P for t in ln.tokens if t[:1] in "ptkf")
    layout = {"-m tokens": m_all, "-m line-final": m_fin, "-m line-final share": m_fin / m_all,
              "baseline line-final share": len(P) / ptok, "-m line-final enrichment": (m_fin / m_all) / (len(P) / ptok),
              "paragraph-initial words starting with gallows p/t/k/f": f"{gal_para}/{len(para)}",
              "paragraph-initial gallows share": gal_para / len(para), "gallows-initial share of all words": gal_all / ptok,
              "adjacent identical-word repeats (VMS)": sum(1 for ln in P for a, b in zip(ln.tokens, ln.tokens[1:]) if a == b) / ptok}
    # R3 in real recipe section
    rc = Counter(recipe_real)
    out = {"profiles": profiles, "line_initial": pos, "layout_effects": layout, "recipe_top10_real": rc.most_common(10),
           "recipe_ytedy_real": rc["ytedy"], "recipe_tokens_real": len(recipe_real)}
    write_json(out, "a6_morphology_oos.json")

    keys = [k for k in profiles["real-out (ZL3b other folios)"] if k not in ("n_tokens",)]
    rows = [{"statistic": k, **{name: (f"{100*v:.2f}%" if isinstance(v, float) and k != "ytedy rank" else v)
                                 for name, prof in profiles.items() for v in [prof[k]]}} for k in keys]
    md = "# A6 — Out-of-sample check of the morphological rules\n\n"
    md += md_table(rows, ["statistic"] + list(profiles))
    md += "\n\n## Line-initial position (paragraph lines only)\n\n"
    prow = []
    for name, d in pos.items():
        for part in ("in", "out", "all"):
            prow.append({"item": name, "sample": part, **d[part]})
    md += md_table(prow, ["item", "sample", "occurrences_in_paragraph_lines", "line_initial", "line_initial_rate", "baseline_rate", "enrichment"],
                   {"line_initial_rate": ".3f", "baseline_rate": ".3f", "enrichment": ".2f"})
    md += "\n\n## Layout-conditioned word forms\n\n" + "\n".join(f"- {k}: {v:.3f}" if isinstance(v, float) else f"- {k}: {v}" for k, v in layout.items())
    md += f"\n\nReal recipe section (ZL3b, S): {len(recipe_real)} tokens; ytedy = {rc['ytedy']}; top-10 = {rc.most_common(10)}\n"
    (RESULTS / "a6_morphology_oos.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
    print((RESULTS / "a6_morphology_oos.md").read_text())
