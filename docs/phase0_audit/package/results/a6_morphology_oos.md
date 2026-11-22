# A6 — Out-of-sample check of the morphological rules

| statistic | LLM-in (repo raw files) | real-in (ZL3b same folios) | real-out (ZL3b other folios) | Naibbe ciphertext (Latin) | real recipe section S (all) | real recipe section S (out-of-sample) |
|---|---|---|---|---|---|---|
| ch- | 5.74% | 15.17% | 16.48% | 9.57% | 16.21% | 14.98% |
| qo- | 11.25% | 14.99% | 12.80% | 18.08% | 16.65% | 15.94% |
| yt- | 41.78% | 0.96% | 1.62% | 1.01% | 0.77% | 1.06% |
| sh- | 4.77% | 8.62% | 8.28% | 8.32% | 7.38% | 6.75% |
| ot- | 4.70% | 7.54% | 5.34% | 6.29% | 7.27% | 7.65% |
| ok- | 5.40% | 7.24% | 5.82% | 5.30% | 6.97% | 6.52% |
| of- | 3.36% | 0.24% | 0.20% | 0.31% | 0.16% | 0.13% |
| cz- | 1.59% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| -edy | 45.55% | 14.44% | 8.04% | 14.20% | 13.68% | 11.68% |
| -ol | 14.90% | 7.03% | 10.61% | 7.23% | 5.72% | 5.92% |
| -aiin | 8.47% | 8.21% | 11.49% | 10.11% | 11.44% | 14.45% |
| -ain | 5.14% | 5.36% | 3.54% | 6.86% | 6.44% | 4.93% |
| -ar | 10.52% | 7.60% | 6.73% | 8.78% | 8.61% | 8.43% |
| -or | 4.19% | 3.53% | 7.21% | 4.30% | 3.52% | 3.93% |
| any claimed prefix | 78.58% | 54.75% | 50.53% | 48.88% | 55.40% | 53.02% |
| any claimed suffix | 88.78% | 46.18% | 47.60% | 51.50% | 49.41% | 49.35% |
| prefix+suffix parse | 71.76% | 25.11% | 23.25% | 27.42% | 26.67% | 25.25% |
| ytedy share | 28.61% | 0.05% | 0.07% | 0.01% | 0.01% | 0.03% |
| ytedy rank | 1 | 259 | 234 | 1966 | 1662 | 921 |


## Line-initial position (paragraph lines only)

| item | sample | occurrences_in_paragraph_lines | line_initial | line_initial_rate | baseline_rate | enrichment |
|---|---|---|---|---|---|---|
| yt- words | in | 113 | 28 | 0.248 | 0.110 | 2.26 |
| yt- words | out | 342 | 81 | 0.237 | 0.124 | 1.91 |
| yt- words | all | 455 | 109 | 0.240 | 0.118 | 2.03 |
| ytedy | in | 8 | 1 | 0.125 | 0.110 | 1.14 |
| ytedy | out | 15 | 1 | 0.067 | 0.124 | 0.54 |
| ytedy | all | 23 | 2 | 0.087 | 0.118 | 0.74 |
| yshedy | in | 4 | 4 | 1.000 | 0.110 | 9.12 |
| yshedy | out | 3 | 3 | 1.000 | 0.124 | 8.07 |
| yshedy | all | 7 | 7 | 1.000 | 0.118 | 8.45 |
| y- words (control) | in | 519 | 207 | 0.399 | 0.110 | 3.64 |
| y- words (control) | out | 1221 | 400 | 0.328 | 0.124 | 2.65 |
| y- words (control) | all | 1740 | 607 | 0.349 | 0.118 | 2.95 |
| qo- words (control) | in | 2433 | 198 | 0.081 | 0.110 | 0.74 |
| qo- words (control) | out | 2755 | 326 | 0.118 | 0.124 | 0.96 |
| qo- words (control) | all | 5188 | 524 | 0.101 | 0.118 | 0.85 |
| ch- words (control) | in | 2103 | 49 | 0.023 | 0.110 | 0.21 |
| ch- words (control) | out | 3511 | 91 | 0.026 | 0.124 | 0.21 |
| ch- words (control) | all | 5614 | 140 | 0.025 | 0.118 | 0.21 |


## Layout-conditioned word forms

- -m tokens: 903
- -m line-final: 631
- -m line-final share: 0.699
- baseline line-final share: 0.118
- -m line-final enrichment: 5.908
- paragraph-initial words starting with gallows p/t/k/f: 200/260
- paragraph-initial gallows share: 0.769
- gallows-initial share of all words: 0.080
- adjacent identical-word repeats (VMS): 0.008

Real recipe section (ZL3b, S): 11586 tokens; ytedy = 1; top-10 = [('aiin', 216), ('chedy', 198), ('ar', 170), ('qokeey', 165), ('al', 145), ('qokeedy', 136), ('daiin', 129), ('chey', 127), ('qokaiin', 125), ('ol', 117)]
