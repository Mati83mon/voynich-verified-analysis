# A5 — Entropy / n-gram profile (windows of 7000 tokens, mean over up to 5 windows)

| text | h1 | h2 | h2_over_h1 | wlen | wlen_sd | ttr | hapax | Hw | Hw_cond | MI_excess | zipf_s | zipf_r2 | top1 | rep |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VMS ZL3b (all) | 3.847 | 2.078 | 0.540 | 4.996 | 0.203 | 0.323 | 0.697 | 9.546 | 3.021 | 0.089 | 0.807 | 0.911 | 0.029 | 0.008 |
| VMS Currier A | 3.812 | 2.091 | 0.548 | 4.682 | 0.000 | 0.306 | 0.693 | 9.294 | 3.235 | 0.059 | 0.813 | 0.914 | 0.052 | 0.010 |
| VMS Currier B | 3.861 | 1.980 | 0.513 | 5.087 | 0.155 | 0.295 | 0.688 | 9.347 | 3.203 | 0.103 | 0.847 | 0.915 | 0.022 | 0.009 |
| VMS IT2a (all) | 3.849 | 2.086 | 0.542 | 5.068 | 0.196 | 0.332 | 0.700 | 9.614 | 2.969 | 0.077 | 0.798 | 0.910 | 0.029 | 0.009 |
| Latin medieval prose | 3.952 | 3.294 | 0.834 | 5.698 | 0.072 | 0.388 | 0.711 | 9.878 | 2.535 | 0.236 | 0.697 | 0.905 | 0.054 | 0.000 |
| Latin Apicius (recipes) | 3.963 | 3.191 | 0.805 | 5.730 | 0.000 | 0.259 | 0.589 | 9.049 | 2.764 | 0.716 | 0.890 | 0.955 | 0.068 | 0.002 |
| Latin Pliny NH16 (botany) | 3.981 | 3.346 | 0.841 | 5.873 | 0.000 | 0.488 | 0.738 | 10.591 | 2.064 | 0.071 | 0.593 | 0.890 | 0.038 | 0.000 |
| Latin medieval stem5 (telegraphic proxy) | 3.917 | 3.306 | 0.844 | 4.174 | 0.026 | 0.255 | 0.521 | 9.311 | 3.033 | 0.274 | 0.900 | 0.960 | 0.054 | 0.001 |
| Italian Dante | 3.934 | 3.093 | 0.786 | 4.140 | 0.051 | 0.324 | 0.701 | 9.243 | 3.119 | 0.165 | 0.759 | 0.910 | 0.050 | 0.001 |
| Naibbe (Greshko) Pliny16 | 3.883 | 2.079 | 0.535 | 5.233 | 0.020 | 0.343 | 0.645 | 9.656 | 2.977 | 0.035 | 0.744 | 0.921 | 0.022 | 0.002 |
| Naibbe (audit) Latin medieval | 3.879 | 2.089 | 0.538 | 5.228 | 0.006 | 0.342 | 0.633 | 9.690 | 2.950 | 0.037 | 0.749 | 0.928 | 0.023 | 0.001 |
| Naibbe (audit) Apicius | 3.880 | 2.079 | 0.536 | 5.254 | 0.019 | 0.334 | 0.633 | 9.625 | 2.991 | 0.060 | 0.759 | 0.927 | 0.023 | 0.002 |
| Naibbe (audit) Dante | 3.879 | 2.090 | 0.539 | 5.195 | 0.026 | 0.335 | 0.629 | 9.600 | 3.021 | 0.044 | 0.751 | 0.926 | 0.022 | 0.002 |
| Random chars (VMS letter+length dist.) | 3.864 | 3.808 | 0.985 | 4.984 | 0.026 | 0.910 | 0.963 | 12.478 | 0.295 | 0.000 | 0.148 | 0.423 | 0.005 | 0.000 |
| Monkey typing, Li 1992 (VMS letters) | 3.903 | 3.861 | 0.989 | 5.996 | 0.019 | 0.710 | 0.937 | 11.321 | 1.424 | 0.001 | 0.286 | 0.531 | 0.022 | 0.002 |
| VMS word-shuffle (bag-of-words) | 3.869 | 2.136 | 0.552 | 4.989 | 0.012 | 0.346 | 0.710 | 9.788 | 2.923 | -0.002 | 0.780 | 0.905 | 0.022 | 0.003 |


## Standardized RMS distance to VMS ZL3b (all)

| text | character-level | word-level | all |
|---|---|---|---|
| VMS ZL3b (all) | 0.00 | 0.00 | 0.00 |
| VMS IT2a (all) | 0.08 | 0.07 | 0.07 |
| VMS Currier B | 0.37 | 0.22 | 0.28 |
| VMS word-shuffle (bag-of-words) | 1.30 | 0.63 | 0.89 |
| Naibbe (audit) Dante | 1.24 | 0.79 | 0.93 |
| VMS Currier A | 1.43 | 0.58 | 0.95 |
| Naibbe (Greshko) Pliny16 | 1.29 | 0.79 | 0.96 |
| Naibbe (audit) Apicius | 1.30 | 0.80 | 0.96 |
| Naibbe (audit) Latin medieval | 1.37 | 0.87 | 1.03 |
| Italian Dante | 1.79 | 1.01 | 1.29 |
| Latin medieval prose | 1.85 | 1.15 | 1.38 |
| Latin medieval stem5 (telegraphic proxy) | 1.92 | 1.25 | 1.45 |
| Latin Pliny NH16 (botany) | 2.34 | 1.23 | 1.67 |
| Latin Apicius (recipes) | 2.14 | 1.84 | 1.83 |
| Monkey typing, Li 1992 (VMS letters) | 2.30 | 1.78 | 2.11 |
| Random chars (VMS letter+length dist.) | 2.01 | 2.69 | 2.57 |


## Alphabet-independent shape distances to VMS ZL3b (word-length JSD; L1 between sorted char-bigram probability curves)

| text | wordlen_JSD_bits | sorted_char_bigram_L1 |
|---|---|---|
| VMS ZL3b (all) | 0.0000 | 0.000 |
| VMS word-shuffle (bag-of-words) | 0.0000 | 0.017 |
| Random chars (VMS letter+length dist.) | 0.0001 | 0.646 |
| VMS Currier B | 0.0014 | 0.101 |
| VMS IT2a (all) | 0.0017 | 0.014 |
| VMS Currier A | 0.0043 | 0.093 |
| Naibbe (audit) Dante | 0.0085 | 0.104 |
| Naibbe (Greshko) Pliny16 | 0.0133 | 0.104 |
| Naibbe (audit) Apicius | 0.0135 | 0.095 |
| Naibbe (audit) Latin medieval | 0.0138 | 0.098 |
| Italian Dante | 0.0758 | 0.516 |
| Latin Pliny NH16 (botany) | 0.0794 | 0.628 |
| Latin medieval prose | 0.0949 | 0.603 |
| Latin Apicius (recipes) | 0.1003 | 0.571 |
| Monkey typing, Li 1992 (VMS letters) | 0.2048 | 0.694 |
| Latin medieval stem5 (telegraphic proxy) | 0.2732 | 0.551 |
