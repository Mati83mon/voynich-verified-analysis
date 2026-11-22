# A1 — Fidelity of the repository's LLM 'raw' transcriptions vs ZL3b

| folio | model | n_tokens | n_ref | attested | prec | cos | rank | best_match | wer | ytedy_llm | ytedy_real |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 001r | Claude Vision API | 266 | 208 | 0.82 | 0.20 | 0.17 | 74 | f105v | 1.23 | 8 | 0 |
| 001v | Claude Vision API | 147 | 92 | 0.67 | 0.14 | 0.07 | 66 | f19v | 1.57 | 6 | 0 |
| 002r | Claude Vision API | 152 | 105 | 0.56 | 0.04 | 0.04 | 184 | f19v | 1.42 | 2 | 0 |
| 003r | Claude Vision API | 131 | 114 | 0.55 | 0.09 | 0.04 | 150 | f19v | 1.12 | 1 | 0 |
| 004r | Claude Vision API | 83 | 63 | 0.37 | 0.10 | 0.13 | 29 | f37v | 1.24 | 1 | 0 |
| 016r | Claude Vision API | 131 | 84 | 0.75 | 0.19 | 0.20 | 102 | f37v | 1.50 | 1 | 0 |
| 026r | Claude Vision API | 183 | 89 | 0.88 | 0.34 | 0.27 | 1 | f26r | 1.97 | 48 | 4 |
| 041r | Claude Vision API | 189 | 97 | 0.93 | 0.58 | 0.08 | 11 | f26r | 1.94 | 101 | 1 |
| 046r | Claude Vision API | 294 | 162 | 0.95 | 0.59 | 0.10 | 9 | f26r | 1.76 | 145 | 1 |
| 051r | Claude Vision API | 107 | 89 | 0.75 | 0.06 | 0.08 | 140 | f33r | 1.18 | 10 | 0 |
| 082r | Claude Vision API | 450 | 291 | 0.58 | 0.20 | 0.04 | 161 | f18r | 1.52 | 58 | 0 |
| 108r | Claude Vision API | 1124 | 493 | 0.92 | 0.22 | 0.07 | 147 | f26r | 2.21 | 298 | 0 |
| 108v | Claude Vision API | 1190 | 580 | 0.99 | 0.26 | 0.04 | 135 | f26r | 2.00 | 530 | 0 |
| 111r | Claude Vision API | 1091 | 620 | 0.98 | 0.27 | 0.02 | 177 | f26r | 1.73 | 525 | 0 |
| 111v | Claude Vision API | 1084 | 565 | 0.98 | 0.11 | 0.01 | 183 | f26r | 1.89 | 585 | 0 |
| 112r | Claude Vision API | 1080 | 397 | 0.98 | 0.05 | 0.01 | 154 | f26r | 2.70 | 667 | 0 |
| 112v | Claude Vision API | 1074 | 418 | 1.00 | 0.00 | 0.00 | 161 | f26r | 2.57 | 842 | 0 |
| 113r | Claude Vision API | 838 | 528 | 0.97 | 0.54 | 0.23 | 58 | f78v | 1.53 | 4 | 0 |
| 113v | Claude Vision API | 896 | 499 | 0.97 | 0.73 | 0.25 | 51 | f78v | 1.72 | 3 | 0 |
| 114r | Claude Vision API | 839 | 455 | 0.97 | 0.60 | 0.34 | 32 | f78v | 1.76 | 3 | 0 |
| 114v | Claude Vision API | 1440 | 373 | 0.99 | 0.12 | 0.01 | 108 | f26r | 3.83 | 993 | 0 |
| 115r | Claude Vision API | 1291 | 460 | 0.99 | 0.07 | 0.01 | 55 | f26r | 2.79 | 1014 | 0 |
| 115v | Claude Vision API | 1214 | 408 | 0.99 | 0.01 | 0.00 | 173 | f26r | 2.97 | 954 | 0 |
| 116r | Claude Vision API | 883 | 545 | 0.95 | 0.62 | 0.48 | 20 | f78v | 1.51 | 3 | 0 |
| 116v | Claude Vision API | 42 | 2 | 0.90 | 0.00 | 0.00 | 224 | f75v | 21.00 | 0 | 0 |
| 1r | Claude Vision API | 2 | 208 | 0.50 | 0.00 | 0.00 | 15 | f38v | 1.00 | 0 | 0 |
| 33v | Claude Vision API | 89 | 114 | 0.45 | 0.20 | 0.27 | 11 | f86v6 | 0.96 | 0 | 0 |
| 57v | LLM (unlabelled) | 50 | 177 | 0.08 | 0.00 | 0.00 | 103 | f83v | 1.00 | 1 | 0 |
| 58r | LLM (unlabelled) | 418 | 377 | 0.23 | 0.12 | 0.10 | 60 | f85r2 | 1.10 | 0 | 0 |
| 1r | Perplexity | 147 | 208 | 0.21 | 0.07 | 0.06 | 76 | f57v | 0.99 | 0 | 0 |
| 058r | LLM (unlabelled) | 570 | 377 | 0.86 | 0.38 | 0.25 | 90 | f81r | 1.46 | 0 | 0 |
| 058v | LLM (unlabelled) | 466 | 373 | 0.86 | 0.34 | 0.30 | 59 | f81v | 1.20 | 0 | 0 |
| 065r | LLM (unlabelled) | 4 | 3 | 0.75 | 0.00 | 0.00 | 167 | f14v | 1.33 | 0 | 0 |
| 065v | LLM (unlabelled) | 101 | 45 | 0.81 | 0.14 | 0.12 | 171 | f81v | 2.16 | 0 | 0 |
| 066r | LLM (unlabelled) | 484 | 345 | 0.80 | 0.54 | 0.23 | 55 | f69r | 1.35 | 0 | 0 |
| 066v | LLM (unlabelled) | 407 | 114 | 0.73 | 0.27 | 0.11 | 88 | f69r | 3.50 | 0 | 0 |
| 067r | LLM (unlabelled) | 181 | 357 | 0.81 | 0.48 | 0.33 | 6 | f58r | 0.95 | 0 | 0 |
| 067v | LLM (unlabelled) | 64 | 132 | 0.77 | 0.25 | 0.14 | 55 | f113v | 0.98 | 0 | 0 |
| 068r | LLM (unlabelled) | 196 | 247 | 0.80 | 0.31 | 0.11 | 111 | f69r | 0.98 | 0 | 0 |
| 068v | LLM (unlabelled) | 235 | 365 | 0.77 | 0.56 | 0.16 | 51 | f69r | 0.96 | 0 | 0 |
| 69r | LLM (unlabelled) | 133 | 157 | 0.64 | 0.19 | 0.09 | 172 | f66r | 0.99 | 0 | 0 |
| 69v+70r | LLM (unlabelled) | 152 | 493 | 0.77 | 0.40 | 0.24 | 29 | f36v | 0.96 | 0 | 0 |
| 70v | LLM (unlabelled) | 87 | 212 | 0.97 | 0.11 | 0.07 | 194 | f84r | 0.98 | 0 | 0 |
| 71r | LLM (unlabelled) | 67 | 90 | 0.90 | 0.07 | 0.02 | 218 | f84r | 0.99 | 0 | 0 |
| 71v+72r | LLM (unlabelled) | 14 | 475 | 1.00 | 0.21 | 0.05 | 76 | f76r | 1.00 | 0 | 0 |
| 72v | LLM (unlabelled) | 54 | 321 | 1.00 | 0.65 | 0.21 | 34 | f76r | 0.97 | 0 | 0 |
| 73r | LLM (unlabelled) | 43 | 95 | 1.00 | 0.16 | 0.04 | 193 | f73v | 0.98 | 0 | 0 |
| 73v | LLM (unlabelled) | 47 | 98 | 0.96 | 0.53 | 0.33 | 1 | f73v | 0.93 | 0 | 0 |
| 75r | LLM (unlabelled) | 97 | 418 | 0.81 | 0.39 | 0.25 | 12 | f77r | 0.96 | 0 | 0 |
| 75v | LLM (unlabelled) | 127 | 359 | 0.79 | 0.41 | 0.21 | 43 | f77r | 0.96 | 0 | 1 |
| 76r | LLM (unlabelled) | 105 | 569 | 0.83 | 0.41 | 0.31 | 7 | f77r | 0.96 | 0 | 0 |
| 76v | LLM (unlabelled) | 180 | 398 | 0.79 | 0.46 | 0.40 | 2 | f77r | 0.93 | 0 | 0 |
| 77r | LLM (unlabelled) | 147 | 332 | 0.81 | 0.50 | 0.40 | 1 | f77r | 0.92 | 0 | 0 |
| 77v | LLM (unlabelled) | 143 | 331 | 0.83 | 0.33 | 0.32 | 8 | f77r | 0.93 | 0 | 0 |
| 78r | LLM (unlabelled) | 339 | 295 | 0.97 | 0.44 | 0.36 | 18 | f76r | 1.10 | 0 | 1 |
| 78v | LLM (unlabelled) | 342 | 293 | 0.94 | 0.55 | 0.60 | 2 | f81r | 1.08 | 1 | 1 |
| 79r | LLM (unlabelled) | 640 | 382 | 0.92 | 0.44 | 0.34 | 3 | f78v | 1.57 | 6 | 0 |
| 79v | LLM (unlabelled) | 676 | 355 | 0.92 | 0.12 | 0.06 | 21 | f19v | 1.85 | 0 | 0 |
| 103r | Claude Vision API | 681 | 523 | 1.00 | 0.83 | 0.37 | 19 | f77v | 1.20 | 0 | 0 |
| 67v | LLM (unlabelled) | 94 | 132 | 0.30 | 0.06 | 0.02 | 103 | f76v | 0.99 | 0 | 0 |


## Summary

```
{
  "n_files": 60,
  "n_evaluated": 60,
  "llm": {
    "attested": 0.7990916513240359,
    "prec": 0.28414069979828377,
    "cos": 0.15900457350088368,
    "wer": 1.7964778136911717,
    "rank": 81.31666666666666
  },
  "llm_rank1_share": 0.05,
  "llm_top10_share": 0.16666666666666666,
  "positive_control_IT2a": {
    "attested": 0.9395735186587989,
    "prec": 0.8820554037588217,
    "cos": 0.9123497844089866,
    "wer": 0.18898019204143612,
    "rank": 1.0
  },
  "positive_rank1_share": 1.0,
  "negative_control_other_folio": {
    "attested": 1.0,
    "prec": 0.31712717724460826,
    "cos": 0.3394728653283013,
    "wer": 4.272298137562818,
    "rank": 62.81666666666667
  },
  "ytedy_total_llm_files": 6810,
  "ytedy_total_real_same_folios": 9,
  "yshedy_total_llm_files": 11,
  "yshedy_total_real_same_folios": 4,
  "unlabelled_raw_pages": {
    "n": 17,
    "mean_attested": 0.13044682482595898,
    "mean_best_cos": 0.035476236224288804,
    "mean_g_share": 0.1985223064531389
  },
  "zl3b_g_share": 0.0007716859500661445,
  "zodiac_json": {
    "n_pages": 9,
    "tokens": 489,
    "yshedy_llm": 26,
    "yshedy_family_llm": 54,
    "yshedy_real": 0,
    "mean_cos": 0.025198188039411356,
    "mean_rank": 78.55555555555556,
    "mean_prec": 0.07560559634332405,
    "mean_attested": 0.24377433632926612
  }
}
```
