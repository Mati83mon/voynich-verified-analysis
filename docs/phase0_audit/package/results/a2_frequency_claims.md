# A2 — Numeric claims vs independent transliterations

| claim | claimed | ZL3b | IT2a | LLM files 108r-116v | ratio_claim_to_ZL3b | source |
|---|---|---|---|---|---|---|
| ytedy tokens (whole MS) | 6421 | 24 | 24 | 6421 | 267.5 | README.md l.17; VOYNICH_MANUSCRIPT_ARXIV_PAPER_FINAL.md l.18,127 |
| ytedy share of all tokens (%) | 41.3 | 0.063 | 0.064 | 45.6 | 655.6 | VOYNICH_MANUSCRIPT_ARXIV_PAPER_FINAL.md l.127 |
| chedy tokens | 1306 | 506 | 501 | 316 | 2.6 | PAPER l.127, l.515 |
| ytol tokens | 1495 | 15 | 12 | 1495 | 99.7 | COMPLETE_VOYNICH_DICTIONARY_v4.json |
| dar tokens | 819 | 322 | 318 | 819 | 2.5 | COMPLETE_VOYNICH_DICTIONARY_v4.json |
| ytair tokens | 127 | 4 | 3 | 2 | 31.8 | PAPER l.206, l.496, l.505 |
| ytar tokens | 94 | 23 | 26 | 21 | 4.1 | PAPER l.505 |
| ytain tokens | 67 | 13 | 13 | 124 | 5.2 | PAPER l.505 |
| yteol tokens | 28 | 5 | 6 | 0 | 5.6 | PAPER l.505 |
| ytor tokens | 19 | 14 | 14 | 8 | 1.4 | PAPER l.505 |
| yt- prefixed tokens | 848 | 508 | 526 | 8394 | 1.7 | README.md l.74, l.155 |
| yt- prefixed tokens (dictionary v4 morpheme table) | 8200 | 508 | 526 | 8394 | 16.1 | COMPLETE_VOYNICH_DICTIONARY_v4.json morphemes[yt-] |
| ar tokens in astronomical sections (A+Z+C) | 372 | 80 | 72 | None | 4.7 | README.md l.72 |
| ytain tokens in astro section | 290 | 2 | 2 | None | 145.0 | data/v2/transcriptions/full_manuscript_extraction/Odczyty_Perplexity/analiza.md l.1523 |
| ytol tokens in astro section | 224 | 0 | 0 | None | inf | data/v2/transcriptions/full_manuscript_extraction/Odczyty_Perplexity/analiza.md l.1523 |
| ytchedy tokens in astro section | 137 | 1 | 0 | None | 137.0 | data/v2/transcriptions/full_manuscript_extraction/Odczyty_Perplexity/analiza.md l.1523 |
| ytaiin tokens in astro section | 106 | 5 | 5 | None | 21.2 | data/v2/transcriptions/full_manuscript_extraction/Odczyty_Perplexity/analiza.md l.1523 |
| yshedy tokens in zodiac section | 54 | 0 | 0 | None | inf | YSHEDY_ULTIMATE_SUMMARY.md l.49 |
| yshedy-family tokens in zodiac (yshed*, oyshed*, ysh*) | 54 | 0 | 0 | None | inf | YSHEDY_ULTIMATE_SUMMARY.md variants table |
| yshedy tokens (whole MS, 'approx. 200') | 200 | 7 | 10 | None | 28.6 | YSHEDY_ULTIMATE_SUMMARY.md l.60 |
| bigram 'othey yshedy' | 17 | 0 | 0 | None | inf | YSHEDY_ULTIMATE_SUMMARY.md l.134 |
| tokens containing 'sand' (Petla Sandaraki: sandara/sandar/sand) | 3 | 0 | 1 | None | inf | README.md 'Physical Proof'; PAPER l.167-169 |
| unique word types in manuscript (coverage denominator) | 948 | 7918 | 8026 | 348 | 0.1 | PAPER l.18 '806/948 unique words' |
| ytedy tokens in recipe section S (claimed dominant) | None | 1 | 1 | 6421 |  | morphological_analysis.py l.410 'ytedy is by far the most common word in the recipe section' |


## Dictionary v4 word frequencies

| voynich | latin | claimed | ZL3b | IT2a | LLM_108r_116v |
|---|---|---|---|---|---|
| ytedy | deinde | 6421 | 24 | 24 | 6421 |
| ytol | illud | 1495 | 15 | 12 | 1495 |
| dar | dare | 819 | 322 | 318 | 819 |
| daiin | datis | 376 | 846 | 863 | 376 |
| shedy | sic | 371 | 434 | 426 | 371 |
| qol | quod | 326 | 142 | 151 | 326 |
| chedy | coquere | 316 | 506 | 501 | 316 |
| qokain | quomodo | 296 | 279 | 279 | 296 |
| otar | ad | 270 | 146 | 141 | 216 |
| ytaiin | faciendum | 238 | 39 | 43 | 190 |
| goffedag | CIVITAS | 127 | 0 | 0 | 0 |
| go | LEX | 156 | 0 | 0 | 0 |
| lloc | REX | 98 | 0 | 0 | 0 |
| geagag | HUMANUS | 87 | 0 | 0 | 0 |
| ceadllag | ANIMA | 72 | 0 | 0 | 0 |
| cheog | RADIX | 85 | 2 | 0 | 0 |
| okaiin | mutatis | 194 | 214 | 212 | 122 |
| otor | operator | 188 | 39 | 46 | 118 |
| qotaiin | extractis | 168 | 79 | 79 | 167 |
| ofor | offerens | 136 | 1 | 2 | 0 |
| czor | [uncertain] | 133 | 0 | 0 | 3 |
| ytain | faciendo | 132 | 13 | 13 | 124 |
| okedy | mutare | 129 | 115 | 118 | 129 |
| cheor | coquens | 127 | 94 | 100 | 127 |
| aiin | [accusative marker] | 117 | 497 | 469 | 112 |
| ofol | oblatum | 106 | 1 | 1 | 93 |
| ofchedy | offerre coquere | 90 | 6 | 7 | 31 |
| ofedy | offerre | 82 | 0 | 0 | 80 |
| ofoledy | oblatum [verb] | 80 | 0 | 0 | 0 |
| cheedy | decoquere | 80 | 59 | 59 | 80 |


Exact matches claimed==LLM-file count: 11/30; claimed==ZL3b: 0/30. Spearman(claimed, LLM files) = 0.841; Spearman(claimed, ZL3b) = 0.619

ZL3b top-15: [('daiin', 846), ('ol', 546), ('chedy', 506), ('aiin', 497), ('shedy', 434), ('chol', 395), ('ar', 391), ('or', 377), ('chey', 352), ('s', 348), ('dar', 322), ('qokeey', 307), ('qokeedy', 307), ('y', 303), ('qokain', 279)]

LLM recipe files top-15: [('ytedy', 6421), ('ytol', 1495), ('dar', 819), ('daiin', 376), ('shedy', 371), ('qol', 326), ('chedy', 316), ('qokain', 296), ('ol', 228), ('otar', 216), ('ytaiin', 190), ('qotaiin', 167), ('okedy', 129), ('cheor', 127), ('ytain', 124)]
