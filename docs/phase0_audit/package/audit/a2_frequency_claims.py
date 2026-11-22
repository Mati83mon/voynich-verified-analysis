"""A2. Every numeric frequency claim in the repository vs. two independent human
transliterations (ZL3b, IT2a), plus a trace of where the repository's numbers came from
(the LLM-generated 'raw' files for folios 108r-116v)."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import (extract_llm_tokens, load_dictionary, load_ivtff, md_table, repo_root,  # noqa: E402
                          write_json, RESULTS)

FME = "data/v2/transcriptions/full_manuscript_extraction"
ASTRO = {"A", "Z", "C"}


def count(tokens, pred) -> int:
    return sum(1 for t in tokens if pred(t))


def main() -> dict:
    repo = repo_root()
    zl, it = load_ivtff("ZL3b-n.txt"), load_ivtff("IT2a-n.txt")
    zt, itt = zl.tokens(), it.tokens()
    zc, ic = Counter(zt), Counter(itt)
    z_astro = [t for f in zl.folios if zl.section(f) in ASTRO for t in zl.folios[f]]
    i_astro = [t for f in it.folios if it.section(f) in ASTRO for t in it.folios[f]]
    z_zod = [t for f in zl.folios if zl.section(f) == "Z" for t in zl.folios[f]]
    z_rec = [t for f in zl.folios if zl.section(f) == "S" for t in zl.folios[f]]

    # LLM files that the repository's statistics were computed from
    llm_recipe_files = sorted((repo / FME).glob("voynich_1*_raw.txt"))
    llm_recipe = [t for p in llm_recipe_files for t in extract_llm_tokens(p)]
    lc = Counter(llm_recipe)

    def bigram(tokens, a, b):
        return sum(1 for x, y in zip(tokens, tokens[1:]) if x == a and y == b)

    claims = [
        # (claim id, claimed value, source, zl3b value, it2a value, llm-file value)
        ("ytedy tokens (whole MS)", 6421, "README.md l.17; VOYNICH_MANUSCRIPT_ARXIV_PAPER_FINAL.md l.18,127", zc["ytedy"], ic["ytedy"], lc["ytedy"]),
        ("ytedy share of all tokens (%)", 41.3, "VOYNICH_MANUSCRIPT_ARXIV_PAPER_FINAL.md l.127", round(100 * zc["ytedy"] / len(zt), 3), round(100 * ic["ytedy"] / len(itt), 3), round(100 * lc["ytedy"] / len(llm_recipe), 1)),
        ("chedy tokens", 1306, "PAPER l.127, l.515", zc["chedy"], ic["chedy"], lc["chedy"]),
        ("ytol tokens", 1495, "COMPLETE_VOYNICH_DICTIONARY_v4.json", zc["ytol"], ic["ytol"], lc["ytol"]),
        ("dar tokens", 819, "COMPLETE_VOYNICH_DICTIONARY_v4.json", zc["dar"], ic["dar"], lc["dar"]),
        ("ytair tokens", 127, "PAPER l.206, l.496, l.505", zc["ytair"], ic["ytair"], lc["ytair"]),
        ("ytar tokens", 94, "PAPER l.505", zc["ytar"], ic["ytar"], lc["ytar"]),
        ("ytain tokens", 67, "PAPER l.505", zc["ytain"], ic["ytain"], lc["ytain"]),
        ("yteol tokens", 28, "PAPER l.505", zc["yteol"], ic["yteol"], lc["yteol"]),
        ("ytor tokens", 19, "PAPER l.505", zc["ytor"], ic["ytor"], lc["ytor"]),
        ("yt- prefixed tokens", 848, "README.md l.74, l.155", count(zt, lambda t: t.startswith("yt")), count(itt, lambda t: t.startswith("yt")), count(llm_recipe, lambda t: t.startswith("yt"))),
        ("yt- prefixed tokens (dictionary v4 morpheme table)", 8200, "COMPLETE_VOYNICH_DICTIONARY_v4.json morphemes[yt-]", count(zt, lambda t: t.startswith("yt")), count(itt, lambda t: t.startswith("yt")), count(llm_recipe, lambda t: t.startswith("yt"))),
        ("ar tokens in astronomical sections (A+Z+C)", 372, "README.md l.72", z_astro.count("ar"), i_astro.count("ar"), None),
        ("ytain tokens in astro section", 290, f"{FME}/Odczyty_Perplexity/analiza.md l.1523", z_astro.count("ytain"), i_astro.count("ytain"), None),
        ("ytol tokens in astro section", 224, f"{FME}/Odczyty_Perplexity/analiza.md l.1523", z_astro.count("ytol"), i_astro.count("ytol"), None),
        ("ytchedy tokens in astro section", 137, f"{FME}/Odczyty_Perplexity/analiza.md l.1523", z_astro.count("ytchedy"), i_astro.count("ytchedy"), None),
        ("ytaiin tokens in astro section", 106, f"{FME}/Odczyty_Perplexity/analiza.md l.1523", z_astro.count("ytaiin"), i_astro.count("ytaiin"), None),
        ("yshedy tokens in zodiac section", 54, "YSHEDY_ULTIMATE_SUMMARY.md l.49", z_zod.count("yshedy"), sum(it.folios[f].count("yshedy") for f in it.folios if it.section(f) == "Z"), None),
        ("yshedy-family tokens in zodiac (yshed*, oyshed*, ysh*)", 54, "YSHEDY_ULTIMATE_SUMMARY.md variants table", count(z_zod, lambda t: t.startswith(("ysh", "oysh"))), count([t for f in it.folios if it.section(f) == "Z" for t in it.folios[f]], lambda t: t.startswith(("ysh", "oysh"))), None),
        ("yshedy tokens (whole MS, 'approx. 200')", 200, "YSHEDY_ULTIMATE_SUMMARY.md l.60", zc["yshedy"], ic["yshedy"], None),
        ("bigram 'othey yshedy'", 17, "YSHEDY_ULTIMATE_SUMMARY.md l.134", bigram(zt, "othey", "yshedy"), bigram(itt, "othey", "yshedy"), None),
        ("tokens containing 'sand' (Petla Sandaraki: sandara/sandar/sand)", 3, "README.md 'Physical Proof'; PAPER l.167-169", count(zt, lambda t: "sand" in t), count(itt, lambda t: "sand" in t), None),
        ("unique word types in manuscript (coverage denominator)", 948, "PAPER l.18 '806/948 unique words'", len(zc), len(ic), len(lc)),
        ("ytedy tokens in recipe section S (claimed dominant)", None, "morphological_analysis.py l.410 'ytedy is by far the most common word in the recipe section'", z_rec.count("ytedy"), sum(it.folios[f].count("ytedy") for f in it.folios if it.section(f) == "S"), lc["ytedy"]),
    ]
    rows = []
    for cid, claimed, src, z, i, l in claims:
        rows.append({"claim": cid, "claimed": claimed, "ZL3b": z, "IT2a": i, "LLM files 108r-116v": l, "source": src,
                     "ratio_claim_to_ZL3b": (round(claimed / z, 1) if (claimed and z) else ("inf" if claimed and not z else ""))})

    # dictionary v4: claimed per-word frequencies vs real vs LLM-file counts
    v4 = json.loads((repo / "COMPLETE_VOYNICH_DICTIONARY_v4.json").read_text(encoding="utf-8"))
    v4rows = []
    for w in v4["words"]:
        v = w["voynich"]
        v4rows.append({"voynich": v, "latin": w["latin"], "claimed": w["frequency"], "ZL3b": zc[v], "IT2a": ic[v], "LLM_108r_116v": lc[v]})
    exact_llm = sum(1 for r in v4rows if r["claimed"] == r["LLM_108r_116v"])
    exact_real = sum(1 for r in v4rows if r["claimed"] == r["ZL3b"])

    # Spearman correlation claimed vs LLM-file counts and vs real counts
    from scipy.stats import spearmanr
    rho_llm = spearmanr([r["claimed"] for r in v4rows], [r["LLM_108r_116v"] for r in v4rows]).statistic
    rho_real = spearmanr([r["claimed"] for r in v4rows], [r["ZL3b"] for r in v4rows]).statistic

    real_top = zc.most_common(15)
    llm_top = lc.most_common(15)
    out = {
        "totals": {"ZL3b_tokens": len(zt), "ZL3b_types": len(zc), "IT2a_tokens": len(itt), "IT2a_types": len(ic),
                   "LLM_recipe_files": [p.name for p in llm_recipe_files], "LLM_recipe_tokens": len(llm_recipe)},
        "claims": rows, "dictionary_v4": v4rows,
        "dictionary_v4_exact_matches_with_LLM_files": exact_llm,
        "dictionary_v4_exact_matches_with_ZL3b": exact_real,
        "spearman_claimed_vs_LLMfiles": rho_llm, "spearman_claimed_vs_ZL3b": rho_real,
        "ZL3b_top15": real_top, "LLM_recipe_top15": llm_top,
        "real_ytedy_by_section": dict(Counter(zl.section(f) for f in zl.folios for t in zl.folios[f] if t == "ytedy")),
        "real_yshedy_by_section": dict(Counter(zl.section(f) for f in zl.folios for t in zl.folios[f] if t == "yshedy")),
    }
    write_json(out, "a2_frequency_claims.json")
    md = "# A2 — Numeric claims vs independent transliterations\n\n"
    md += md_table(rows, ["claim", "claimed", "ZL3b", "IT2a", "LLM files 108r-116v", "ratio_claim_to_ZL3b", "source"])
    md += "\n\n## Dictionary v4 word frequencies\n\n"
    md += md_table(v4rows, ["voynich", "latin", "claimed", "ZL3b", "IT2a", "LLM_108r_116v"])
    md += (f"\n\nExact matches claimed==LLM-file count: {exact_llm}/30; claimed==ZL3b: {exact_real}/30. "
           f"Spearman(claimed, LLM files) = {rho_llm:.3f}; Spearman(claimed, ZL3b) = {rho_real:.3f}\n")
    md += f"\nZL3b top-15: {real_top}\n\nLLM recipe files top-15: {llm_top}\n"
    (RESULTS / "a2_frequency_claims.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    r = main()
    for row in r["claims"]:
        print(row)
    print("exact LLM", r["dictionary_v4_exact_matches_with_LLM_files"], "exact real", r["dictionary_v4_exact_matches_with_ZL3b"],
          "rho_llm", r["spearman_claimed_vs_LLMfiles"], "rho_real", r["spearman_claimed_vs_ZL3b"])
    print(r["ZL3b_top15"]); print(r["LLM_recipe_top15"])
