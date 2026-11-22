# A7 — Zipf test and Bayesian re-computation

## Zipf (same N as VMS)

| text | tokens | slope_top50 | R2_top50 | slope_all | R2_all |
|---|---|---|---|---|---|
| VMS ZL3b (real) | 38189 | 0.509 | 0.9591 | 0.916 | 0.9152 |
| Latin (Albertanus) | 38189 | 0.839 | 0.9849 | 0.784 | 0.9151 |
| Italian (Dante) | 38189 | 0.860 | 0.9849 | 0.925 | 0.9520 |
| Naibbe ciphertext | 38189 | 0.560 | 0.9706 | 0.990 | 0.9659 |
| VMS word-shuffle | 38189 | 0.509 | 0.9591 | 0.916 | 0.9152 |
| Monkey typing (Li 1992) | 38189 | 1.042 | 0.9056 | 0.291 | 0.5277 |


Repository figure data (Claude_Arxiv/generate_figure1_zipf.py; ranks 21-50 'extrapolated'): R2 = 0.9671, slope = 1.653; first 20 ranks only: R2 = 0.9276

## Bayes

```
{
  "prior": 0.05,
  "lrs_claimed": {
    "ytedy=deinde": 8,
    "La Testa d'Oro": 6,
    "Baccanelli": 12,
    "Statistical": 4
  },
  "lrs_with_grok": {
    "ytedy=deinde": 8,
    "La Testa d'Oro": 6,
    "Baccanelli": 12,
    "Statistical": 4,
    "GROK AI confirmation": 2
  },
  "repo_arithmetic": {
    "claimed_before": 0.98,
    "claimed_after": 0.998,
    "repo_product_before": 115.2,
    "repo_product_after": 230.4
  },
  "correct_odds_form_before": 0.991820921222557,
  "correct_odds_form_after": 0.9958936676031986,
  "sensitivity_if_all_LR_1": 0.05000000000000001,
  "lr_honest": {
    "ytedy=deinde (premise false: 24 tokens, 1 in recipes)": 1.0,
    "La Testa d'Oro (not about MS 408)": 1.0,
    "Baccanelli triad (not about MS 408; 'sandara' absent from MS)": 1.0,
    "Statistical/Zipf (non-discriminative)": 1.0,
    "GROK/Perplexity agreement": 1.0
  },
  "posterior_if_LR_ytedy_0.5": 0.02564102564102564,
  "note": "LRs in the repository are asserted, not estimated; items are not conditionally independent."
}
```
