# SUMMARY_S4 — seria 4: formuły w wierszach a mechanizm resetu (wygenerowane przez `tools/make_report_s4.py`)

Uruchomienie: 2026-10-03T13:23:22+00:00, commit `9158b6c`, SHA-256 rejestracji `c03c8f6ffe5b…`, czas 1170.1 s. Rejestracja R8 w `PRE_REGISTRATIONS.md`.

## 1. Miary formułowości (R8.1)

Φ_init / Φ_fin — udział wierszy otwieranych / zamykanych formułą pozycyjną (typ tokenu w ≥ 5 wierszach, ≥ 2% wierszy, ≥ 3× częstszy na krawędzi niż we wnętrzu; w nawiasie liczba typów); R3 — udział tokenów objętych trigramem powtórzonym ≥ 3 razy w próbie 120 wierszy (średnia z 20 losowań, zakres 2,5–97,5%).

| jednostka | część | wierszy | Φ_init | formuły początkowe (udział wierszy, wzbogacenie) | Φ_fin | formuły końcowe | Top1 początku | R3 |
|---|---|---|---|---|---|---|---|---|
| Runtingerbuch (F002) | TEST | 474 | **0,468** (2) | `It̄` 42,0% (×∞); `ſvma` 4,9% (×27,3) | 0,234 (5) | `R③` 9,5% (×5,5); `tag` 5,5% (×7,0); `helb` 3,8% (×5,0) | `It̄` 42,0% | 0,117 [0,088; 0,153] |
| Runtingerbuch (F002) | TRAIN | 526 | **0,568** (2) | `It̄` 36,5% (×∞); `vnd` 20,3% (×6,9) | 0,255 (4) | `R③` 14,6% (×13,2); `helb` 5,3% (×5,4); `tukat` 3,0% (×7,5) | `It̄` 36,5% | 0,078 [0,056; 0,121] |
| Algorismus (F007) | TEST | 517 | **0,070** (1) | `Itm̄` 7,0% (×39,4) | 0,000 (0) | — | `Itm̄` 7,0% | 0,007 [0,000; 0,023] |
| Algorismus (F007) | TRAIN | 493 | **0,077** (1) | `Itm̄` 7,7% (×133,5) | 0,000 (0) | — | `Itm̄` 7,7% | 0,003 [0,000; 0,014] |
| Landregister Sorau (F281) | TEST | 490 | **0,424** (3) | `Jt̄` 37,6% (×146,0); `welch` 2,7% (×82,5); `Jtem` 2,2% (×7,0) | 0,190 (5) | `Jtem` 6,1% (×19,0); `hirſchaft` 4,5% (×7,0); `doͤrffe` 3,7% (×57,1) | `Jt̄` 37,6% | 0,055 [0,026; 0,091] |
| Landregister Sorau (F281) | TRAIN | 537 | **0,300** (3) | `Jt̄` 25,3% (×228,1); `das` 2,6% (×10,4); `Man` 2,0% (×10,5) | 0,250 (7) | `Jtem` 6,3% (×10,9); `hirſchaft` 4,3% (×5,3); `doͤrffe` 3,5% (×127,4) | `Jt̄` 25,3% | 0,076 [0,046; 0,106] |
| VMS | TEST | 1856 | **0,000** (0) | — | 0,000 (0) | — | `daiin` 4,3% | 0,000 [0,000; 0,000] |
| VMS | TRAIN | 2155 | **0,000** (0) | — | 0,023 (1) | `dy` 2,3% (×4,2) | `daiin` 3,7% | 0,000 [0,000; 0,000] |
| VMS zielnik A (H/A) | TEST | 607 | **0,000** (0) | — | 0,000 (0) | — | `daiin` 3,1% | 0,000 [0,000; 0,000] |
| VMS zielnik A (H/A) | TRAIN | 586 | **0,000** (0) | — | 0,020 (1) | `dam` 2,0% (×7,3) | `daiin` 3,9% | 0,000 [0,000; 0,000] |
| VMS zielnik B (H/B) | TEST | 206 | **0,049** (2) | `saiin` 2,4% (×18,3); `tar` 2,4% (×18,3) | 0,044 (1) | `okam` 4,4% (×32,9) | `daiin` 4,9% | 0,000 [0,000; 0,000] |
| VMS zielnik B (H/B) | TRAIN | 168 | **0,000** (0) | — | 0,101 (3) | `dam` 3,6% (×10,8); `am` 3,6% (×∞); `otam` 3,0% (×∞) | `daiin` 4,2% | 0,000 [0,000; 0,000] |
| VMS receptury (S/B) | TEST | 493 | **0,138** (4) | `daiin` 5,1% (×5,0); `saiin` 3,9% (×38,7); `y` 2,8% (×6,3) | 0,020 (1) | `am` 2,0% (×16,3) | `daiin` 5,1% | 0,000 [0,000; 0,000] |
| VMS receptury (S/B) | TRAIN | 567 | **0,069** (2) | `daiin` 4,1% (×7,6); `y` 2,8% (×8,2) | 0,021 (1) | `am` 2,1% (×99,0) | `daiin` 4,1% | 0,000 [0,000; 0,000] |
| VMS balneologia (B/B) | TEST | 336 | **0,110** (4) | `daiin` 3,6% (×3,1); `sol` 3,0% (×10,3); `dshedy` 2,4% (×∞) | 0,107 (4) | `qoky` 3,3% (×3,8); `oly` 2,7% (×27,7); `lol` 2,7% (×27,7) | `daiin` 3,6% | 7,2·10⁻⁴ [0,000; 0,007] |
| VMS balneologia (B/B) | TRAIN | 384 | **0,062** (2) | `sol` 3,4% (×11,5); `y` 2,9% (×3,7) | 0,065 (2) | `oly` 3,6% (×49,3); `dy` 2,9% (×4,8) | `sol` 3,4% | 4,1·10⁻⁴ [0,000; 0,004] |
| VMS farmacja (P/A) | TEST | 116 | **0,000** (0) | — | 0,043 (1) | `dy` 4,3% (×21,3) | `dar` 3,4% | 0,000 [0,000; 0,000] |
| VMS farmacja (P/A) | TRAIN | 99 | **0,000** (0) | — | 0,000 (0) | — | `daiin` 9,1% | — |
| LAT-R | TEST | 1341 | **0,000** (0) | — | 0,000 (0) | — | `et` 6,0% | 0,004 [0,000; 0,017] |
| LAT-R | TRAIN | 1370 | **0,000** (0) | — | 0,000 (0) | — | `et` 4,7% | 0,004 [0,000; 0,017] |
| NAI-R | TEST | 4694 | **0,000** (0) | — | 0,000 (0) | — | `chedy` 2,1% | 0,000 [0,000; 0,000] |
| NAI-R | TRAIN | 4795 | **0,000** (0) | — | 0,000 (0) | — | `shedy` 2,3% | 0,000 [0,000; 0,000] |
| ITA-V | TEST | 2994 | **0,022** (1) | `ma` 2,2% (×13,0) | 0,000 (0) | — | `e` 11,1% | 5,3·10⁻⁴ [0,000; 0,006] |
| ITA-V | TRAIN | 3006 | **0,025** (1) | `ma` 2,5% (×10,5) | 0,000 (0) | — | `e` 11,2% | 0,001 [0,000; 0,010] |
| LAT-P | TEST | 497 | **0,000** (0) | — | 0,000 (0) | — | `in` 1,4% | 0,000 [0,000; 0,000] |
| LAT-P | TRAIN | 504 | **0,000** (0) | — | 0,000 (0) | — | `in` 2,0% | 0,000 [0,000; 0,000] |
| NAI-P | TEST | 554 | **0,000** (0) | — | 0,153 (5) | `qokeey` 4,9% (×3,8); `qokar` 3,2% (×3,7); `sheey` 2,5% (×4,8) | `qokeey` 2,2% | 0,000 [0,000; 0,000] |
| NAI-P | TRAIN | 503 | **0,000** (0) | — | 0,060 (2) | `qokar` 3,2% (×3,6); `sain` 2,8% (×7,5) | `chey` 2,2% | 0,000 [0,000; 0,000] |
| NAI-V | TEST | 1192 | **0,032** (1) | `chey` 3,2% (×3,2) | 0,453 (11) | `aiin` 7,4% (×3,8); `ol` 6,4% (×3,3); `dar` 5,7% (×3,4) | `chey` 3,2% | 0,000 [0,000; 0,000] |
| NAI-V | TRAIN | 1208 | **0,000** (0) | — | 0,454 (10) | `ol` 7,1% (×4,0); `aiin` 7,0% (×4,0); `chedy` 6,5% (×3,2) | `chedy` 3,1% | 0,000 [0,000; 0,000] |

**96 rękopisów (TEST):** Φ_init — kwantyle 0/25/50/75/90/100%: 0,000 / 0,000 / 0,000 / 0,021 / 0,035 / 0,468; Φ_init > 0 w 26, ≥ 0,2 w 2. Najwyższe: deu-ref-F002 0,468, deu-ref-F281 0,424, deu-ref-F092 0,182, ita-bodl-canon-ital-260 0,086, deu-ref-F007 0,070, deu-ref-F113 0,062, deu-ref-F283 0,060, fra-bnf-fr-619 0,056.
R3 (oceniane w 84): kwantyle 0/50/90/100%: 0,000 / 0,002 / 0,021 / 0,117.

**Pozycja w populacji 96 rękopisów (TEST):**

| jednostka | Φ_init | percentyl Φ_init | „wysoki” (≥ 90. percentyl = 0,035) | R3 | percentyl R3 |
|---|---|---|---|---|---|
| Runtingerbuch (F002) | 0,468 | 1,000 | **tak** | 0,117 | 1,000 |
| Algorismus (F007) | 0,070 | 0,958 | **tak** | 0,007 | 0,714 |
| Landregister Sorau (F281) | 0,424 | 0,990 | **tak** | 0,055 | 0,952 |
| VMS | 0,000 | 0,729 | nie | 0,000 | 0,286 |
| VMS zielnik A (H/A) | 0,000 | 0,729 | nie | 0,000 | 0,286 |
| VMS zielnik B (H/B) | 0,049 | 0,917 | **tak** | 0,000 | 0,286 |
| VMS receptury (S/B) | 0,138 | 0,969 | **tak** | 0,000 | 0,286 |
| VMS balneologia (B/B) | 0,110 | 0,969 | **tak** | 7,2·10⁻⁴ | 0,357 |
| VMS farmacja (P/A) | 0,000 | 0,729 | nie | 0,000 | 0,286 |

Percentyl = odsetek rękopisów z wartością ≤ wartości jednostki; Φ_init = 0 ma 70 z 96 rękopisów, więc jednostka z Φ_init = 0 dostaje percentyl 0,729 (remis na zerze, nie „więcej formuł niż 70 rękopisów”). To samo dotyczy R3 = 0.

**Kontrola detektora (NC-D):** 50 kopii z tokenami przetasowanymi w wierszu; zaliczona, gdy Φ_init ≤ 0,05 w ≥ 45 kopiach.

- Runtingerbuch (F002): Φ_init ≤ 0,05 w 50/50 (max 0,000) → zaliczona.
- Algorismus (F007): Φ_init ≤ 0,05 w 50/50 (max 0,000) → zaliczona.
- Landregister Sorau (F281): Φ_init ≤ 0,05 w 50/50 (max 0,031) → zaliczona.
- VMS: Φ_init ≤ 0,05 w 50/50 (max 0,000) → zaliczona.
- LAT-R (wiersze cięte arbitralnie): Φ_init = 0,000 → zgodne z oczekiwaniem.
- NAI-R (wiersze cięte arbitralnie): Φ_init = 0,000 → zgodne z oczekiwaniem.

## 2. Test mechanizmu (R8.2): pary przez granicę „formułowe” (A_F) i „kontynuacje” (A_C)

adj′_a — zależność ostatni glif → pierwszy glif następnego wiersza ponad niezależność przy rozkładach brzegowych podzbioru (2000 permutacji Y); adj_w — P4b-S w wierszu; ρ* = adj′_a / adj_w; D = adj′_a(A_C) − adj′_a(A_F), p_D z 1000 losowych przypisań; NC-S — ten sam test z podziałem po parzystości wiersza.

| jednostka | część | par A_F / A_C | adj′_a A_F (p) | adj′_a A_C (p) | adj_w | ρ*_A_F | ρ*_A_C | ρ* wszystkie | D | p_D | NC-S p_D | **decyzja** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Runtingerbuch (F002) | TEST | 190 / 256 | 0,0446 (0,0380) | 0,1418 (0,0020) | 0,4519 | 0,099 | 0,314 | 0,381 | 0,0972 | 0,1329 | 0,9371 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| Runtingerbuch (F002) | TRAIN | 265 / 225 | 0,1359 (0,0005) | 0,0747 (0,0645) | 0,3418 | 0,398 | 0,219 | 0,700 | −0,0612 | 0,7642 | 0,8651 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| Algorismus (F007) | TEST | 24 / 399 | — | — | 0,2107 | — | — | 0,139 | — | — | 0,3247 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| Algorismus (F007) | TRAIN | 25 / 357 | — | — | 0,2618 | — | — | 0,274 | — | — | 0,1499 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| Landregister Sorau (F281) | TEST | 203 / 250 | 0,2624 (0,0005) | 0,1514 (0,0015) | 0,5256 | 0,499 | 0,288 | 0,602 | −0,1110 | 0,9091 | 0,8931 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| Landregister Sorau (F281) | TRAIN | 153 / 362 | 0,1153 (0,0015) | 0,2443 (0,0005) | 0,4799 | 0,240 | 0,509 | 0,621 | 0,1289 | 0,2218 | 0,6254 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| VMS | TEST | 0 / 1456 | — | — | 0,1572 | — | — | −0,056 | — | — | 0,4376 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| VMS | TRAIN | 0 / 1674 | — | — | 0,1707 | — | — | 0,035 | — | — | 0,1678 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| VMS receptury (S/B) | TEST | 50 / 291 | −0,0370 (0,7681) | −0,0135 (0,6872) | 0,2174 | −0,170 | −0,062 | −0,050 | 0,0235 | 0,4176 | 0,1678 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| VMS receptury (S/B) | TRAIN | 23 / 366 | — | — | 0,2397 | — | — | −0,059 | — | — | 0,8601 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| VMS zielnik A (H/A) | TEST | 0 / 482 | — | — | 0,0786 | — | — | −0,343 | — | — | 0,8711 | **BRAK MECHANIZMU FORMUŁOWEGO** |
| VMS zielnik A (H/A) | TRAIN | 0 / 476 | — | — | 0,0854 | — | — | 0,531 | — | — | 0,4276 | **BRAK MECHANIZMU FORMUŁOWEGO** |

Opisowo — adj_a w podzbiorach z linią bazową P4b-S (te same pozycje, B = 400):

| jednostka | część | adj_a A_F | adj_a A_C |
|---|---|---|---|
| Runtingerbuch (F002) | TEST | −1,3056 | −0,0073 |
| Runtingerbuch (F002) | TRAIN | −0,9557 | 0,0082 |
| Landregister Sorau (F281) | TEST | −0,9831 | 0,1432 |
| Landregister Sorau (F281) | TRAIN | −1,1079 | 0,1948 |
| VMS receptury (S/B) | TEST | −0,4900 | −0,0493 |

**Pozostałe rękopisy (opisowo, TEST):** test podziału oceniony w 3 z 96 (oba podzbiory ≥ 30 par); Φ_init ≥ 0,2 w 2 (deu-ref-F002, deu-ref-F281); D > 0 z p_D < 0,01 w 0 (—); NC-S p_D < 0,05 wśród tych 3: 0. Decyzje: BRAK MECHANIZMU FORMUŁOWEGO: 96.

**NC-S we wszystkich rękopisach, w których policzony (95):** p_D < 0,05 w 8 (deu-ref-F001, deu-ref-F089, deu-ref-F202, fra-bnf-ars-3346, fra-bnf-fr-13568, lat-biu-sante-5119, lat-laur-53-08, spa-bnf-esp-533), p_D < 0,01 w 0 (oczekiwane przy poprawnej kalibracji: ok. 4,8 i 1,0).

| kontrola (TEST) | par A_F / A_C | ρ* wszystkie | D | p_D | decyzja |
|---|---|---|---|---|---|
| ITA-V | 41 / 1631 | 0,135 | 0,0161 | 0,4885 | BRAK MECHANIZMU FORMUŁOWEGO |
| LAT-R | 0 / 1090 | 0,687 | — | — | BRAK MECHANIZMU FORMUŁOWEGO |
| NAI-R | 0 / 3793 | −0,759 | — | — | BRAK MECHANIZMU FORMUŁOWEGO |

## 3. Sekcje VMS: P4b-S (R8.3)

| sekcja | część | par przez granicę | oceniana (≥ 150) | adj_w | adj_a | Δ | ρ | p_Δ | reset |
|---|---|---|---|---|---|---|---|---|---|
| VMS zielnik A (H/A) | TEST | 482 | tak | 0,0786 [0,046; 0,098] | −0,0616 [−0,119; −0,007] | 0,1402 [0,073; 0,190] | −0,784 [−1,835; −0,087] | 0,0025 | **RESET** |
| VMS zielnik A (H/A) | TRAIN | 476 | tak | 0,0854 [0,067; 0,102] | 0,0202 [−0,056; 0,050] | 0,0651 [0,031; 0,150] | 0,237 [−0,662; 0,602] | 0,0050 | **RESET** |
| VMS zielnik B (H/B) | TEST | 159 | tak | 0,1770 [0,132; 0,205] | 0,0918 [−0,026; 0,185] | 0,0853 [−0,025; 0,205] | 0,518 [−0,146; 1,169] | 0,0623 | nie |
| VMS zielnik B (H/B) | TRAIN | 133 | nie | 0,1421 [0,099; 0,167] | −0,0237 [−0,179; 0,137] | 0,1658 [−0,018; 0,341] | −0,167 [−1,312; 1,199] | 0,0050 | nie |
| VMS receptury (S/B) | TEST | 341 | tak | 0,2174 [0,196; 0,238] | −0,0467 [−0,134; 0,020] | 0,2641 [0,200; 0,350] | −0,215 [−0,618; 0,088] | 0,0025 | **RESET** |
| VMS receptury (S/B) | TRAIN | 389 | tak | 0,2397 [0,207; 0,270] | −0,0461 [−0,100; 0,003] | 0,2859 [0,218; 0,351] | −0,192 [−0,437; 0,013] | 0,0025 | **RESET** |
| VMS balneologia (B/B) | TEST | 298 | tak | 0,2598 [0,198; 0,296] | 0,0038 [−0,049; 0,091] | 0,2560 [0,122; 0,313] | 0,015 [−0,208; 0,426] | 0,0025 | **RESET** |
| VMS balneologia (B/B) | TRAIN | 319 | tak | 0,2470 [0,188; 0,292] | −0,0060 [−0,083; 0,104] | 0,2530 [0,121; 0,332] | −0,024 [−0,349; 0,454] | 0,0025 | **RESET** |
| VMS farmacja (P/A) | TEST | 91 | nie | 0,1007 [−0,002; 0,123] | 0,0195 [−0,133; 0,264] | 0,0812 [−0,234; 0,249] | 0,193 [−2,114; ∞] | 0,1521 | nie |
| VMS farmacja (P/A) | TRAIN | 78 | nie | 0,1049 [0,068; 0,119] | −0,0207 [−0,362; 0,313] | 0,1255 [−0,233; 0,470] | −0,197 [−3,370; 4,271] | 0,1172 | nie |

**Reguły interpretacji R8.3 (TEST):**

- (i) reset VMS wyjaśniany formułami: **nie** (decyzja VMS: BRAK MECHANIZMU FORMUŁOWEGO);
- (ii) listowość sekcji receptur nie jest warunkiem resetu: **tak** (sekcje z resetem: VMS zielnik A (H/A), VMS receptury (S/B), VMS balneologia (B/B));
- (iii) receptury bardziej formułowe niż zielnik A: **tak**.

## 4. Związek formułowości z Δ w populacji rękopisów (R8.4, opisowo)

- Spearman Φ_init vs Δ (P4b-S, TEST): ρ_S = 0,124, p = 0,3545 (n = 57 rękopisów spełniających kryterium (1) P4b).
- Spearman R3 vs Δ (P4b-S, TEST): ρ_S = 0,312, p = 0,0232 (n = 54 rękopisów spełniających kryterium (1) P4b).
