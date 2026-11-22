# A4 — Does the dictionary carry meaning on the real text? (permutation tests)

| dictionary | test | n | observed | null_mean | z | p |
|---|---|---|---|---|---|---|
| VOYNICH_UNIFIED_CLEAN_COMPLETE.csv | S1 bigram-assoc all | 1496 | -0.621 | -0.715 | 0.97 | 0.165 |
| VOYNICH_UNIFIED_CLEAN_COMPLETE.csv | S1 bigram-assoc in_sample | 588 | -0.554 | -0.715 | 1.43 | 0.087 |
| VOYNICH_UNIFIED_CLEAN_COMPLETE.csv | S1 bigram-assoc out_of_sample | 908 | -0.664 | -0.715 | 0.51 | 0.278 |
| VOYNICH_UNIFIED_CLEAN_COMPLETE.csv | S2 section consistency | 61 | 0.499 | 0.556 | -0.95 | 0.824 |
| VOYNICH_UNIFIED_CLEAN_COMPLETE.csv | S3 freq-rank rho | 61 | -0.035 | 0.000 | nan | 0.595 |
| moj_slownik_bazowy.json | S1 bigram-assoc all | 447 | -0.986 | -0.826 | -1.55 | 0.991 |
| moj_slownik_bazowy.json | S1 bigram-assoc in_sample | 251 | -0.983 | -0.825 | -1.21 | 0.964 |
| moj_slownik_bazowy.json | S1 bigram-assoc out_of_sample | 196 | -0.991 | -0.820 | -1.69 | 0.994 |
| moj_slownik_bazowy.json | S2 section consistency | 46 | 0.434 | 0.563 | -1.04 | 0.849 |
| moj_slownik_bazowy.json | S3 freq-rank rho | 46 | 0.042 | 0.000 | nan | 0.407 |
| COMPLETE_VOYNICH_DICTIONARY_v4.json | S1 bigram-assoc all | 359 | -0.645 | -0.764 | 0.82 | 0.200 |
| COMPLETE_VOYNICH_DICTIONARY_v4.json | S1 bigram-assoc in_sample | 192 | -0.600 | -0.760 | 0.96 | 0.173 |
| COMPLETE_VOYNICH_DICTIONARY_v4.json | S1 bigram-assoc out_of_sample | 167 | -0.697 | -0.762 | 0.44 | 0.274 |
| COMPLETE_VOYNICH_DICTIONARY_v4.json | S2 section consistency | 21 | 0.510 | 0.577 | -0.57 | 0.686 |
| COMPLETE_VOYNICH_DICTIONARY_v4.json | S3 freq-rank rho | 21 | 0.205 | 0.000 | nan | 0.185 |


## S1 positive control (known-correct partial code on held-out Latin)

| case | n_pairs | obs | null_mean | z | p |
|---|---|---|---|---|---|
| top_frequency_keys_correct100 | 1524 | -0.194 | -0.686 | 4.95 | 0.000 |
| top_frequency_keys_correct30 | 1524 | -0.658 | -0.684 | 0.26 | 0.362 |
| rank_spread_keys_correct100 | 212 | -0.322 | -0.892 | 4.96 | 0.002 |
| rank_spread_keys_correct30 | 212 | -0.583 | -0.890 | 2.76 | 0.026 |


Latin reference top-20: [('et', 5741), ('in', 2506), ('est', 1823), ('non', 1420), ('ut', 1270), ('dixit', 1026), ('ad', 987), ('de', 959), ('cum', 948), ('qui', 907), ('quod', 758), ('enim', 722), ('ait', 720), ('si', 684), ('nam', 537), ('sed', 447), ('a', 443), ('quam', 442), ('nec', 425), ('per', 420)]

### VOYNICH_UNIFIED_CLEAN_COMPLETE.csv
S2 tags: {'None': 34, 'RECIPE': 25, 'BOTANIC': 1, 'THEOLOGY': 1}; theology-gloss tokens in MS: 24
Top keys (voynich, gloss, ZL3b count, Latin corpus freq of gloss): [('daiin', 'datis', 846, 0.0), ('ol', 'ego', 546, 74.0), ('chedy', 'coquere', 506, 1.0), ('shedy', 'sic', 434, 197.0), ('chol', 'coctum', 395, 12.0), ('or', 'vel', 377, 405.0), ('dar', 'dare', 322, 18.0), ('qokain', 'quomodo', 279, 76.0), ('dy', 'facere', 274, 114.0), ('qokedy', 'quomodo facere', 274, 95.0), ('okaiin', 'mutatis', 214, 0.0), ('chor', 'coquens', 211, 0.0), ('qokal', 'quomodo', 195, 76.0), ('o', 'o', 191, 65.0), ('shol', 'species', 185, 15.0)]

### moj_slownik_bazowy.json
S2 tags: {'None': 34, 'BOTANIC': 1, 'RECIPE': 10, 'ASTRO': 1}; theology-gloss tokens in MS: 0
Top keys (voynich, gloss, ZL3b count, Latin corpus freq of gloss): [('ol', 'ego', 546, 74.0), ('dar', 'dare', 322, 18.0), ('qokeedy', 'quomodo facere', 307, 95.0), ('qokeey', 'quomodo', 307, 76.0), ('shey', 'sic modo', 278, 143.0), ('qokedy', 'procedura quomodo', 274, 38.0), ('qokal', 'colligere', 195, 1.0), ('o', 'o', 191, 65.0), ('cheey', 'calidus', 185, 0.0), ('otedy', 'iterare', 156, 0.0), ('qoky', 'methodus', 146, 0.0), ('oky', 'oleum', 103, 76.0), ('cthy', 'cum illo', 103, 487.0), ('otain', 'iterare cum', 96, 474.0), ('qoty', 'extrahere', 88, 0.0)]

### COMPLETE_VOYNICH_DICTIONARY_v4.json
S2 tags: {'THEOLOGY': 1, 'None': 12, 'RECIPE': 7, 'BOTANIC': 1}; theology-gloss tokens in MS: 24
Top keys (voynich, gloss, ZL3b count, Latin corpus freq of gloss): [('daiin', 'datis', 846, 0.0), ('chedy', 'coquere', 506, 1.0), ('shedy', 'sic', 434, 197.0), ('dar', 'dare', 322, 18.0), ('qokain', 'quomodo', 279, 76.0), ('okaiin', 'mutatis', 214, 0.0), ('otar', 'ad', 146, 987.0), ('qol', 'quod', 142, 758.0), ('okedy', 'mutare', 115, 6.0), ('cheor', 'coquens', 94, 0.0), ('qotaiin', 'extractis', 79, 0.0), ('cheedy', 'decoquere', 59, 0.0), ('ytaiin', 'faciendum', 39, 2.0), ('otor', 'operator', 39, 0.0), ('ytedy', 'deinde', 24, 27.0)]
