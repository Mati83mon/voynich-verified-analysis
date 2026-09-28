# SUMMARY — wszystkie liczby (generowane przez `tools/make_report.py`)

TRAIN: 2026-09-28T17:55:32+00:00, commit kodu `66b9af5`; TEST: 2026-09-28T17:59:13+00:00, commit kodu `f82357e`; SHA-256 PRE_REGISTRATIONS.md `88d0bad59efa…` (ten sam w obu etapach: tak).

## 1. Rozstrzygnięcia pre-rejestrowane (TEST)

| hipoteza | wynik | próg efektu spełniony | kontrola negatywna OK | p (Holm) |
|---|---|---|---|---|
| H1a | negatywny | tak | nie | 0.0006 |
| H1b | POZYTYWNY | tak | tak | 0.0006 |
| H1c | POZYTYWNY | tak | tak | 0.0006 |
| H4 | POZYTYWNY | tak | tak | 0.0006 |
| H5a | negatywny | nie | tak | 0.2430 |
| H8 | negatywny | nie | tak | 0.0006 |
| H3-first | POZYTYWNY | tak | tak | 0.0050 |
| H3-last | POZYTYWNY | tak | tak | 0.0050 |
| H5b-d | negatywny | nie | tak | 0.2286 |
| H5b-s | POZYTYWNY | tak | tak | 5.8e-61 |
| H5b-o | negatywny | nie | tak | 1.0000 |
| H5b-q | negatywny | nie | tak | 1.0000 |
| H6 | negatywny | nie | tak | 1.0000 |
| H7 | negatywny | nie | tak | 1.0000 |
| H11 | POZYTYWNY | tak | tak | 0.0080 |
| H12a | POZYTYWNY | tak | tak | 0.0080 |
| H12b | POZYTYWNY | tak | tak | 0.0080 |

H2 (czy Naibbe odtwarza H1a–c): H1a: odtwarzają żadna kontrola, niewyjaśniony przez Naibbe = nie; H1b: odtwarzają żadna kontrola, niewyjaśniony przez Naibbe = tak; H1c: odtwarzają żadna kontrola, niewyjaśniony przez Naibbe = tak

H9 (odporność H1a/H1b): tak — {"H1a": {"IT2a": true, "hands": true, "no_gap": true, "comma_joined": true}, "H1b": {"IT2a": true, "hands": true, "no_gap": true, "comma_joined": true}}

H10 kalibracja portu Stalneckera: tak; GL13: replikuje na TEST = tak, odtwarza Naibbe = nie; GL32: replikuje na TEST = tak, odtwarza Naibbe = nie; GL54: replikuje na TEST = tak, odtwarza Naibbe = nie; GL57: replikuje na TEST = tak, odtwarza Naibbe = nie; GL85: replikuje na TEST = tak, odtwarza Naibbe = nie

## 2. H1 — wzbogacenie glifów na krawędziach wiersza (TRAIN i TEST)

| hip. | etap | E (VMS) | k/n na pozycji | p | E NULL-SHUF | p | E BANANA | p |
|---|---|---|---|---|---|---|---|---|
| H1a | TRAIN | 4.708 | 321/1751 | 1.0e-04 | 1.216 | 0.166 | 0.942 | 0.833 |
| H1a | TEST | 4.991 | 258/1536 | 1.0e-04 | 0.970 | 0.815 | 1.189 | 0.021 |
| H1b | TRAIN | 21.174 | 369/2144 | 1.0e-04 | 0.958 | 0.680 | 0.898 | 0.641 |
| H1b | TEST | 12.358 | 257/1852 | 1.0e-04 | 0.849 | 0.865 | 1.243 | 0.275 |
| H1c | TRAIN | 10.677 | 326/390 | 1.0e-04 | 0.871 | 0.903 | 1.033 | 0.464 |
| H1c | TEST | 10.312 | 283/316 | 1.0e-04 | 1.141 | 0.173 | 1.024 | 0.427 |

Długość tokenu (TEST, wiersze ≥ 4 tokeny): pos1 5.40 (n=1784), pos2 4.89 (n=1799), interior 4.96 (n=10066), last 4.75 (n=1784)

Profil H1d (TEST, E i p Holma w profilu): pierwszy glif na F — p 8.28 (0.006), y 4.99 (0.006), t 4.28 (0.006), d 2.22 (0.006), s 1.56 (0.006), q 1.01 (1.000), o 0.77 (1.000), l 0.46 (1.000), k 0.24 (1.000), r 0.23 (1.000), c 0.16 (1.000), a 0.06 (1.000), e 0.00 (1.000); ostatni glif na L — g 22.30 (0.007), m 12.36 (0.007), d 1.87 (0.007), a 1.21 (1.000), s 1.12 (1.000), n 0.97 (1.000), y 0.95 (1.000), l 0.70 (1.000), r 0.58 (1.000), t 0.52 (1.000), o 0.34 (1.000), h 0.32 (1.000), e 0.17 (1.000), k 0.00 (1.000)

### H2 — te same statystyki na kontrolach (pełne korpusy)

| korpus | rola | H1a | H1b | H1c |
|---|---|---|---|---|
| NAI-P | pre-registered Naibbe control | 0.94 (p=0.6703) | 0.67 (p=0.9855) | 0.37 (p=0.9987) |
| NAI-V | pre-registered Naibbe control | 0.66 (p=1.0000) | 1.28 (p=0.0094) | 0.58 (p=0.9995) |
| NAI-R | pre-registered Naibbe control | 0.99 (p=0.5566) | 0.94 (p=0.9046) | 0.89 (p=0.8835) |
| LAT-R | descriptive only | 6.82 (p=0.2775) | 0.94 (p=0.8960) | 1.17 (p=0.0779) |
| LAT-P | descriptive only | nieokr. | 0.94 (p=0.7828) | 1.14 (p=0.2599) |
| ITA-V | descriptive only | nieokr. | 0.00 (p=1.0000) | 0.87 (p=0.9929) |

## 3. H3 — U = zdebiasowane MI(pozycja; glif)/H(glif), 485 wierszy na korpus (TEST)

| korpus | U pierwszy glif | 2,5–97,5% | U ostatni glif | 2,5–97,5% |
|---|---|---|---|---|
| VMS | 0.060 | [0.051; 0.067] | 0.034 | [0.025; 0.042] |
| ITA-V | 0.024 | [0.018; 0.030] | 0.051 | [0.043; 0.056] |
| LAT-P | 0.002 | [3.9e-04; 0.003] | 9.3e-04 | [9.2e-05; 0.003] |
| LAT-R | -1.2e-04 | [-0.002; 0.002] | 1.7e-04 | [-0.001; 0.003] |
| NAI-P | 0.005 | [0.003; 0.007] | 0.002 | [1.6e-04; 0.005] |
| NAI-R | -2.8e-04 | [-0.002; 0.002] | -2.6e-04 | [-0.002; 0.002] |
| NAI-V | 0.023 | [0.018; 0.030] | 0.004 | [0.001; 0.008] |

Pełny VMS TEST: VMS|first: U=0.0603, p=0.0005, VMS|last: U=0.0331, p=0.0005, NULL-SHUF|first: U=-0.0001, p=0.5887, NULL-SHUF|last: U=0.0004, p=0.1474, BANANA|first: U=-0.0001, p=0.5722, BANANA|last: U=0.0002, p=0.2519

## 4. H4 — zależność glifów na styku słów: wewnątrz wiersza vs przez granicę wiersza (TEST)

| korpus | par wewn. | par gran. | MI wewn. [bit] | MI gran. [bit] | D | R | przedział R (50% podpróbki) | p |
|---|---|---|---|---|---|---|---|---|
| VMS | 13746 | 1550 | 0.182 | -0.009 | 0.192 | -0.052 | [-0.145; 0.074] | 1.0e-04 |
| NULL-SHUF | 13725 | 1556 | 0.006 | 0.009 | -0.003 | 1.585 | [-2.661; 21.344] | 0.547 |
| BANANA | 13746 | 1550 | -6.4e-04 | 0.005 | -0.006 | nieokr. | [-23.827; 44.767] | 0.757 |
| LAT-R | 10468 | 1107 | 0.030 | 0.022 | 0.008 | 0.729 | [-0.634; 2.650] | 0.366 |
| LAT-P | 3937 | 413 | 0.010 | 0.017 | -0.007 | 1.689 | [-21.969; 29.344] | 0.431 |
| ITA-V | 18662 | 1980 | 0.145 | 0.013 | 0.132 | 0.090 | [-0.017; 0.245] | 5.0e-04 |
| NAI-P | 17823 | 445 | -0.002 | 0.021 | -0.023 | nieokr. | [-7.869; 69.456] | 0.326 |
| NAI-V | 21174 | 786 | 0.004 | 0.005 | -3.8e-04 | 1.086 | [-10.003; 34.408] | 0.025 |
| NAI-R | 36199 | 3819 | 0.002 | -0.001 | 0.003 | -0.693 | [-14.100; 11.364] | 0.182 |

## 5. H5–H7 — czy tokeny krawędzi to zwykłe słowa z dodanym/zmienionym glifem

| test | etap | trafienia A (krawędź) | trafienia B (wnętrze) | RR | p Fishera |
|---|---|---|---|---|---|
| H5a | TRAIN (w próbie) | 191/286 | 318/492 | 1.033 | 0.299 |
| H5a | TEST | 156/228 | 204/313 | 1.050 | 0.243 |
| H5b-d | TRAIN (w próbie) | 275/322 | 762/909 | 1.019 | 0.284 |
| H5b-d | TEST | 246/280 | 707/847 | 1.053 | 0.046 |
| H5b-s | TRAIN (w próbie) | 165/309 | 153/1736 | 6.059 | 3.8e-68 |
| H5b-s | TEST | 138/251 | 97/1262 | 7.153 | 5.3e-62 |
| H5b-o | TRAIN (w próbie) | 120/218 | 1711/2637 | 0.848 | 0.998 |
| H5b-o | TEST | 119/200 | 1287/2070 | 0.957 | 0.794 |
| H5b-q | TRAIN (w próbie) | 177/242 | 1896/2484 | 0.958 | 0.882 |
| H5b-q | TEST | 172/241 | 1434/1908 | 0.950 | 0.911 |
| H6 | TRAIN (w próbie) | 142/324 | 499/899 | 0.790 | 1.000 |
| H6 | TEST | 138/282 | 427/723 | 0.829 | 0.999 |
| H7 | TRAIN (w próbie) | 223/365 | 80/120 | 0.916 | 0.886 |
| H7 | TEST | 161/256 | 100/133 | 0.836 | 0.995 |

| H5a na kontroli | RR | p |
|---|---|---|
| NULL-SHUF | 1.136 | 0.100 |
| BANANA | 2.040 | 0.455 |
| NAI-P | 1.384 | 0.105 |
| NAI-V | 0.471 | 0.994 |
| NAI-R | 1.056 | 0.225 |

## 6. H8 — informacja niesiona przez pozycję (bity/token, model uczony na TRAIN, oceniany na TEST)

| korpus | tokenów | odsetek nieznanych | G | 95% CI | p | G tylko znane tokeny (E3, eksploracyjne) |
|---|---|---|---|---|---|---|
| VMS | 15637 | 0.167 | 0.185 | [0.173; 0.197] | 1.0e-04 | 0.073 |
| NULL-SHUF | 15637 | 0.167 | 0.035 | [0.024; 0.045] | 0.438 | — |
| LAT-R | 11773 | 0.200 | 0.047 | [0.038; 0.057] | 0.020 | -0.061 |
| LAT-P | 4410 | 0.421 | 0.136 | [0.122; 0.151] | 5.0e-04 | -0.050 |
| ITA-V | 21656 | 0.141 | 0.204 | [0.199; 0.209] | 5.0e-04 | 0.099 |
| NAI-P | 18369 | 0.125 | 0.004 | [0.001; 0.008] | 0.152 | -0.016 |
| NAI-V | 22366 | 0.086 | 0.023 | [0.020; 0.026] | 5.0e-04 | 0.008 |
| NAI-R | 40743 | 0.047 | -0.003 | [-0.006; -3.8e-04] | 0.169 | -0.032 |

## 7. H9 — odporność H1a/H1b (TEST)

| wariant | E H1a | p | E H1b | p |
|---|---|---|---|---|
| IT2a | 5.066 | 1.0e-04 | 12.701 | 1.0e-04 |
| bez przerw rysunkowych | 5.782 | 5.0e-04 | 13.987 | 5.0e-04 |
| ',' jako brak spacji | 4.992 | 5.0e-04 | 12.058 | 5.0e-04 |
| ręka 1 | 4.028 | 5.0e-04 | 4.755 | 5.0e-04 |
| ręka 2 | 3.986 | 5.0e-04 | 15.315 | 5.0e-04 |
| ręka 3 | 8.142 | 5.0e-04 | 26.784 | 5.0e-04 |
| ręka 4 | pominięta | only 26 lines with >= 3 tokens (< 100) |  |  |
| ręka 5 | pominięta | only 43 lines with >= 3 tokens (< 100) |  |  |

## 8. H10 — prawa Stalneckera (iloraz jak w oryginale; p z permutacji wewnątrz wiersza)

| prawo | opublikowane | nasz port (pełny ZL3b) | VMS TEST | p | NAI-P | NAI-V | NAI-R |
|---|---|---|---|---|---|---|---|
| GL13 | 6.479 | 6.479 | 30.438 | 5.0e-04 | 0.000 | 0.992 | 0.719 |
| GL32 | 4.965 | 4.965 | 5.558 | 5.0e-04 | 0.456 | 0.664 | 0.908 |
| GL54 | 1.757 | 1.757 | 1.745 | 5.0e-04 | 0.772 | 0.868 | 0.945 |
| GL57 | 5.604 | 5.604 | 5.562 | 5.0e-04 | 0.513 | 0.697 | 0.905 |
| GL85 | 0.330 | 0.330 | 0.230 | 5.0e-04 | 1.093 | 1.341 | 0.960 |

## 9. H11 — słownik słowo → sekcja na ślepo (Currier B, sekcje H/B/S) vs losowe słowniki

| próba | trafność słownika | pokrytych tokenów | średnia 1000 losowych słowników | p vs losowe | średnia przy permutacji etykiet |
|---|---|---|---|---|---|
| TRAIN (w próbie) | 0.864 | 491 | 0.389 | — | — |
| TEST (folia nieużyte) | 0.638 | 370 | 0.374 | 1.0e-03 | 0.312 |

Rozmiar słownika: 46 ({'H': 10, 'S': 19, 'B': 17}); udział najliczniejszej sekcji wśród tokenów TEST: 0.518. Skład rąk (wiersze): {"H": {"2": 254, "5": 62, "3": 61}, "B": {"2": 745}, "S": {"3": 1039, "?": 45}}.

- w obrębie ręki 2 (sekcje ['H', 'B']): trafność 0.855 vs losowe 0.626, p=0.0020, słownik 70 haseł

- w obrębie ręki 3 (sekcje ['H', 'S']): trafność 0.844 vs losowe 0.849, p=0.6347, słownik 155 haseł

## 10. H12 — mechanizm: przekształcenie glifu krawędzi vs pamięć słownictwa pozycji (TEST)

| hip. | korpus | tokenów | LL M0 | LL M_voc | LL M_tr | LL M_both | ΔLL (M_both−M_voc) | 95% CI | p |
|---|---|---|---|---|---|---|---|---|---|
| H12a | VMS | 1536 | -13.068 | -12.361 | -12.414 | -11.997 | 0.364 | [0.300; 0.440] | 1.0e-03 |
| H12a | NULL-SHUF | 1537 | -11.508 | -11.437 | -11.506 | -11.437 | 2.1e-04 | [-0.012; 0.012] | 0.477 |
| H12a | NAI-P | 445 | -12.097 | -11.945 | -12.102 | -11.951 | -0.006 | [-0.033; 0.021] | 0.645 |
| H12a | NAI-V | 786 | -11.264 | -10.704 | -11.259 | -10.705 | -0.002 | [-0.016; 0.014] | 0.581 |
| H12a | NAI-R | 3741 | -10.976 | -10.881 | -10.982 | -10.887 | -0.006 | [-0.009; -0.003] | 1.000 |
| H12b | VMS | 1852 | -14.133 | -13.607 | -13.621 | -13.351 | 0.256 | [0.188; 0.334] | 1.0e-03 |
| H12b | NULL-SHUF | 1862 | -12.011 | -11.989 | -12.016 | -11.993 | -0.005 | [-0.011; 0.001] | 0.940 |
| H12b | NAI-P | 550 | -9.935 | -9.554 | -9.920 | -9.564 | -0.010 | [-0.025; 0.001] | 0.947 |
| H12b | NAI-V | 1192 | -9.415 | -8.347 | -9.410 | -8.381 | -0.035 | [-0.051; -0.019] | 1.000 |
| H12b | NAI-R | 4619 | -11.033 | -10.918 | -11.034 | -10.919 | -0.001 | [-0.003; 8.4e-04] | 0.867 |

- H12a VMS: λ krawędzi [0.5615, 0.3364, 0.102] vs wnętrza [0.95, 0.0326, 0.0174]; dopisywany glif π [['y', 0.3043], ['d', 0.2932], ['s', 0.1404], ['t', 0.1118]]; glif podmieniający ρ [['s', 0.5502], ['y', 0.2633], ['o', 0.0858], ['t', 0.0491]]

- H12b VMS: λ krawędzi [0.683, 0.11, 0.2069] vs wnętrza [0.9573, 0.0064, 0.0363]; dopisywany glif π [['y', 0.6253], ['d', 0.1121], ['s', 0.0699], ['o', 0.0571]]; glif podmieniający ρ [['m', 0.7348], ['g', 0.0678], ['n', 0.0437], ['s', 0.0359]]

## 11. H0 — odczyt ze skanów Beinecke vs ZL3b (4 folia TEST)

| folio | wierszy odczytanych | wierszy ZL3b | zgodność: 1. glif = y | 1. glif = galgant | ostatni glif = m | 1. glif dokładnie | ostatni glif dokładnie |
|---|---|---|---|---|---|---|---|
| f2v | 8 | 8 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| f26r | 10 | 10 | 1.000 | 0.900 | 1.000 | 0.700 | 0.889 |
| f111r | 54 | 54 | 1.000 | 1.000 | 0.980 | 0.889 | 0.959 |
| f113r | 51 | 51 | 1.000 | 1.000 | 0.920 | 0.600 | 0.860 |
| razem | 123 | 123 | 1.000 | 0.992 | 0.957 | 0.762 | 0.914 |

Kryterium H0 (≥ 90% dla każdej cechy): tak. Pozytywy: first_is_y: odczyt 19, ZL3b 19, oba 19, first_is_gallows: odczyt 33, ZL3b 32, oba 32, last_is_m: odczyt 22, ZL3b 23, oba 20

## 12. Analizy eksploracyjne po TEST (nie zmieniają rozstrzygnięć)

E1 — ile razy kontrola BANANA daje p < 0,05 przy 50 różnych ziarnach: H1a: 0.02 (p<0,01: 0.00, min p 0.013), H1b: 0.06 (p<0,01: 0.00, min p 0.014), H1c: 0.04 (p<0,01: 0.00, min p 0.015)

E2 — H5b-s bez słów sh-: TRAIN: RR=0.999, p=0.558, udział sh- wśród s-słów na F 0.33 vs we wnętrzu 0.83, TEST: RR=1.053, p=0.246, udział sh- wśród s-słów na F 0.30 vs we wnętrzu 0.80

| korpus | odsetek nieznanych | G znane tokeny | średnia null (znane) | p | G nieznane tokeny |
|---|---|---|---|---|---|
| VMS | 0.167 | 0.073 | -0.075 | 5.0e-04 | 0.746 |
| LAT-R | 0.200 | -0.061 | -0.064 | 0.096 | 0.481 |
| LAT-P | 0.421 | -0.050 | -0.069 | 5.0e-04 | 0.393 |
| ITA-V | 0.141 | 0.099 | -0.090 | 5.0e-04 | 0.848 |
| NAI-P | 0.125 | -0.016 | -0.021 | 5.0e-04 | 0.144 |
| NAI-V | 0.086 | 0.008 | -0.033 | 5.0e-04 | 0.182 |
| NAI-R | 0.047 | -0.032 | -0.033 | 0.359 | 0.591 |
