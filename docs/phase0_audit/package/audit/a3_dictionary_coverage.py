"""A3. Dictionary coverage on the real manuscript text (ZL3b), with null models.

Question asked: what share of the manuscript's tokens / unique types really map onto dictionary
entries, and what share is 'forced'?  Categories per dictionary entry:
  phantom      key never occurs in ZL3b nor IT2a (entry for a word that is not in the manuscript)
  placeholder  key occurs, value is '???', '[uncertain]', '*_variant', 'verb_form' ...
  composite    key occurs, value is a multi-word / bracketed / '+'-joined gloss (speculative composition)
  direct       key occurs, value is a single word

Null models (coverage is a property of *which* words are listed, not of whether glosses are right):
  uniform      same number of attested keys drawn uniformly from ZL3b types
  freq-matched each attested key replaced by a random type of near-identical frequency (+-15% rank band)
  top-K        the K most frequent types (upper bound)
"""
from __future__ import annotations

import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import (is_placeholder, load_dictionary, load_ivtff, md_table, repo_root,  # noqa: E402
                          write_json, RESULTS, SECTION_NAMES)

DICTS = {
    "moj_slownik_bazowy (README 'MASTER DICTIONARY')": "moj_slownik_bazowy.json",
    "FINAL_MAPPING_v2.0": "data/v2/dictionaries/FINAL_MAPPING_v2.0.json",
    "VOYNICH_UNIFIED_CLEAN_COMPLETE (.csv; .json has git conflict markers)": "VOYNICH_UNIFIED_CLEAN_COMPLETE.csv",
    "COMPLETE_VOYNICH_DICTIONARY_v4": "COMPLETE_VOYNICH_DICTIONARY_v4.json",
    "VOYNICH_MERGED_1380_ULTIMATE (archived)": "data/dictionaries/archived/VOYNICH_MERGED_1380_ULTIMATE.json",
}
N_NULL = 2000


def categorize(value: str) -> str:
    if is_placeholder(value):
        return "placeholder"
    if re.search(r"[\s+\[\]/]", value.strip()):
        return "composite"
    return "direct"


def main() -> dict:
    repo = repo_root()
    zl, it = load_ivtff("ZL3b-n.txt"), load_ivtff("IT2a-n.txt")
    zc, ic = Counter(zl.tokens()), Counter(it.tokens())
    N = sum(zc.values())
    types_sorted = [w for w, _ in zc.most_common()]
    rank = {w: i for i, w in enumerate(types_sorted)}
    rng = random.Random(1912)

    # the repository's JSON dictionary with merge-conflict markers
    unified_json = (repo / "VOYNICH_UNIFIED_CLEAN_COMPLETE.json").read_text(encoding="utf-8")
    conflict_markers = len(re.findall(r"^(<<<<<<<|=======|>>>>>>>)", unified_json, re.M))

    results = {}
    rows = []
    union_keys: dict[str, str] = {}
    for label, rel in DICTS.items():
        d = load_dictionary(repo / rel)
        union_keys.update(d)
        cats = Counter()
        for k, v in d.items():
            if zc[k] == 0 and ic[k] == 0:
                cats["phantom"] += 1
            else:
                cats[categorize(v)] += 1
        attested = [k for k in d if zc[k] > 0]
        tok_cov = sum(zc[k] for k in attested) / N
        tok_cov_direct = sum(zc[k] for k in attested if categorize(d[k]) == "direct") / N
        type_cov = len(attested) / len(zc)
        # per section / language
        by_sec = {}
        for s in SECTION_NAMES:
            toks = [t for f in zl.folios if zl.section(f) == s for t in zl.folios[f]]
            if toks:
                by_sec[s] = sum(1 for t in toks if t in d) / len(toks)
        by_lang = {}
        for L in ("A", "B"):
            toks = [t for f in zl.folios if zl.language(f) == L for t in zl.folios[f]]
            by_lang[L] = sum(1 for t in toks if t in d) / len(toks)

        # null models
        K = len(attested)
        uni = []
        fm = []
        for _ in range(N_NULL):
            uni.append(sum(zc[w] for w in rng.sample(types_sorted, K)) / N)
            chosen = set()
            for k in attested:
                r = rank[k]
                lo, hi = max(0, int(r * 0.85) - 1), min(len(types_sorted) - 1, int(r * 1.15) + 1)
                cand = types_sorted[lo:hi + 1]
                w = rng.choice(cand)
                tries = 0
                while w in chosen and tries < 20:
                    w = rng.choice(cand)
                    tries += 1
                chosen.add(w)
            fm.append(sum(zc[w] for w in chosen) / N)
        top_k = sum(c for _, c in zc.most_common(K)) / N
        uni, fm = np.array(uni), np.array(fm)
        res = {
            "file": rel, "n_entries": len(d), "categories": dict(cats),
            "attested_keys": K, "attested_share": K / len(d),
            "token_coverage": tok_cov, "token_coverage_direct_only": tok_cov_direct,
            "type_coverage": type_cov,
            "coverage_by_section": by_sec, "coverage_by_language": by_lang,
            "null_uniform_mean": float(uni.mean()), "null_uniform_p95": float(np.quantile(uni, 0.95)),
            "null_freqmatched_mean": float(fm.mean()), "null_freqmatched_sd": float(fm.std()),
            "null_freqmatched_p_ge_obs": float((fm >= tok_cov).mean()),
            "top_k_upper_bound": top_k,
            "top_attested": sorted(attested, key=lambda w: -zc[w])[:25],
        }
        results[label] = res
        rows.append({"dictionary": label, "entries": len(d), "phantom": cats["phantom"],
                     "placeholder": cats["placeholder"], "composite": cats["composite"], "direct": cats["direct"],
                     "token_cov_%": 100 * tok_cov, "token_cov_direct_%": 100 * tok_cov_direct,
                     "type_cov_%": 100 * type_cov,
                     "null_freqmatched_%": 100 * float(fm.mean()), "p(null>=obs)": float((fm >= tok_cov).mean()),
                     "topK_%": 100 * top_k})

    # union of all dictionaries
    att_u = [k for k in union_keys if zc[k] > 0]
    union = {"n_entries": len(union_keys), "attested": len(att_u),
             "token_coverage": sum(zc[k] for k in att_u) / N, "type_coverage": len(att_u) / len(zc)}
    # claimed coverage figures for comparison
    claimed = {"README 'Manuscript Coverage'": 0.85, "paper '806/948 unique words'": 806 / 948,
               "dictionary v4 metadata manuscript_total": 0.723}
    out = {"N_tokens_ZL3b": N, "N_types_ZL3b": len(zc), "dictionaries": results, "union": union,
           "claimed": claimed, "unified_json_conflict_marker_lines": conflict_markers}
    write_json(out, "a3_dictionary_coverage.json")
    md = "# A3 — Dictionary coverage on the real manuscript (ZL3b)\n\n"
    md += md_table(rows, list(rows[0].keys()), {k: ".2f" for k in rows[0] if k.endswith("%")} | {"p(null>=obs)": ".3f"})
    md += f"\n\nUnion of all dictionaries: {union}\n\nClaimed: {claimed}\n\n"
    md += f"VOYNICH_UNIFIED_CLEAN_COMPLETE.json contains {conflict_markers} unresolved git merge-conflict marker lines (invalid JSON).\n"
    for label, r in results.items():
        md += f"\n### {label}\ncoverage by section: " + ", ".join(f"{SECTION_NAMES[s]}={100*v:.1f}%" for s, v in r["coverage_by_section"].items())
        md += f"\ncoverage by Currier language: A={100*r['coverage_by_language']['A']:.1f}%, B={100*r['coverage_by_language']['B']:.1f}%\n"
    (RESULTS / "a3_dictionary_coverage.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    import json
    o = main()
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("top_attested", "coverage_by_section")} for k, v in o["dictionaries"].items()}, indent=1))
    print(o["union"], o["unified_json_conflict_marker_lines"])
