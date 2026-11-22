"""A7. (a) Is 'Zipf R^2 = 0.9693' evidence of natural language?  (b) Re-computation of the
'99.8 %' Bayesian confidence (CONFIDENCE_CORRECTION_99_8_PERCENT.md)."""
from __future__ import annotations

import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.a5_entropy_ngrams import monkey_like  # noqa: E402
from audit.common import (load_corpus, load_ivtff, load_naibbe, md_table, write_json, RESULTS)  # noqa: E402

# Data hard-coded in the repository's Claude_Arxiv/generate_figure1_zipf.py (ranks 21-50 are
# 'extrapolated zgodnie z Zipf' according to the script's own comment).
REPO_FIGURE_DATA = [(1, 6421), (2, 1306), (3, 948), (4, 847), (5, 731), (6, 612), (7, 503), (8, 487), (9, 412),
                    (10, 372), (11, 318), (12, 287), (13, 214), (14, 198), (15, 156), (16, 127), (17, 94), (18, 87),
                    (19, 67), (20, 63), (21, 58), (22, 54), (23, 51), (24, 48), (25, 45), (26, 43), (27, 41), (28, 39),
                    (29, 37), (30, 35), (31, 33), (32, 31), (33, 29), (34, 28), (35, 26), (36, 25), (37, 24), (38, 23),
                    (39, 22), (40, 21), (41, 20), (42, 19), (43, 18), (44, 17), (45, 16), (46, 15), (47, 14), (48, 13),
                    (49, 12), (50, 11)]


def zipf_fit(freqs: list[int], top: int | None) -> tuple[float, float]:
    f = np.array(sorted(freqs, reverse=True)[:top] if top else sorted(freqs, reverse=True), dtype=float)
    r = np.arange(1, len(f) + 1, dtype=float)
    lx, ly = np.log10(r), np.log10(f)
    s, c = np.polyfit(lx, ly, 1)
    pred = s * lx + c
    r2 = 1 - ((ly - pred) ** 2).sum() / ((ly - ly.mean()) ** 2).sum()
    return float(-s), float(r2)


def odds_update(prior: float, lrs: list[float]) -> float:
    o = prior / (1 - prior)
    for lr in lrs:
        o *= lr
    return o / (1 + o)


def main() -> dict:
    rng = random.Random(7)
    zl = load_ivtff("ZL3b-n.txt")
    vms = zl.tokens()
    n = len(vms)
    lat = load_corpus("latin_albertanus.txt", True)[:n]
    ita = load_corpus("italian_dante_commedia.txt", False)[:n]
    nai = load_naibbe("naibbe_audit_latin_medieval.txt")[:n]
    shuf = vms[:]
    rng.shuffle(shuf)
    monkey = monkey_like(vms, n, rng)
    texts = {"VMS ZL3b (real)": vms, "Latin (Albertanus)": lat, "Italian (Dante)": ita,
             "Naibbe ciphertext": nai, "VMS word-shuffle": shuf, "Monkey typing (Li 1992)": monkey}
    rows = []
    for k, t in texts.items():
        c = Counter(t)
        s50, r50 = zipf_fit(list(c.values()), 50)
        sall, rall = zipf_fit(list(c.values()), None)
        rows.append({"text": k, "tokens": len(t), "slope_top50": s50, "R2_top50": r50, "slope_all": sall, "R2_all": rall})
    s_fig, r_fig = zipf_fit([f for _, f in REPO_FIGURE_DATA], None)
    s_fig20, r_fig20 = zipf_fit([f for _, f in REPO_FIGURE_DATA[:20]], None)
    zipf = {"rows": rows, "repo_figure_all50": {"slope": s_fig, "R2": r_fig},
            "repo_figure_first20_only(non-extrapolated)": {"slope": s_fig20, "R2": r_fig20}}

    # ---- Bayes
    prior = 0.05
    lrs_claimed = {"ytedy=deinde": 8, "La Testa d'Oro": 6, "Baccanelli": 12, "Statistical": 4}
    lrs_with_grok = dict(lrs_claimed, **{"GROK AI confirmation": 2})
    repo_arith = {"claimed_before": 0.98, "claimed_after": 0.998,
                  "repo_product_before": prior * np.prod(list(lrs_claimed.values())),
                  "repo_product_after": prior * np.prod(list(lrs_with_grok.values()))}
    correct_before = odds_update(prior, list(lrs_claimed.values()))
    correct_after = odds_update(prior, list(lrs_with_grok.values()))
    # Sensitivity: evidence that does not involve reading MS 408 has LR = 1 (it is equally expected
    # whether or not MS 408 is a Venetian pharmacy manual); 'AI agreement' has LR = 1; Zipf LR = 1
    # (holds equally for cipher / random text, see table). ytedy evidence: premise false (24 tokens,
    # 1 in recipe section) -> LR <= 1. Then posterior = prior.
    lr_honest = {"ytedy=deinde (premise false: 24 tokens, 1 in recipes)": 1.0, "La Testa d'Oro (not about MS 408)": 1.0,
                 "Baccanelli triad (not about MS 408; 'sandara' absent from MS)": 1.0, "Statistical/Zipf (non-discriminative)": 1.0,
                 "GROK/Perplexity agreement": 1.0}
    bayes = {"prior": prior, "lrs_claimed": lrs_claimed, "lrs_with_grok": lrs_with_grok, "repo_arithmetic": repo_arith,
             "correct_odds_form_before": correct_before, "correct_odds_form_after": correct_after,
             "sensitivity_if_all_LR_1": odds_update(prior, list(lr_honest.values())), "lr_honest": lr_honest,
             "posterior_if_LR_ytedy_0.5": odds_update(prior, [0.5]),
             "note": "LRs in the repository are asserted, not estimated; items are not conditionally independent."}
    out = {"zipf": zipf, "bayes": bayes}
    write_json(out, "a7_zipf_bayes.json")
    md = "# A7 — Zipf test and Bayesian re-computation\n\n## Zipf (same N as VMS)\n\n"
    md += md_table(rows, ["text", "tokens", "slope_top50", "R2_top50", "slope_all", "R2_all"],
                   {"slope_top50": ".3f", "R2_top50": ".4f", "slope_all": ".3f", "R2_all": ".4f"})
    md += (f"\n\nRepository figure data (Claude_Arxiv/generate_figure1_zipf.py; ranks 21-50 'extrapolated'): "
           f"R2 = {r_fig:.4f}, slope = {s_fig:.3f}; first 20 ranks only: R2 = {r_fig20:.4f}\n")
    md += "\n## Bayes\n\n```\n" + __import__("json").dumps(bayes, indent=2, default=float) + "\n```\n"
    (RESULTS / "a7_zipf_bayes.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
    print((RESULTS / "a7_zipf_bayes.md").read_text())
