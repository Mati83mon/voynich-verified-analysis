# SUMMARY_S18 — seria 18: turniej z rodzinami złożonymi i rodzinami lokalnego podobieństwa (generowane przez `tools/make_report_s18.py`)

Rejestracja `R22_SERIES18.md` (commit 9fec0f1) → kod (commit dd6376c). Etapy: check 2026-12-19T19:29:15+00:00, reps 2026-12-19T23:52:00+00:00, targets 2026-12-19T23:59:57+00:00, calibrate 2026-12-20T00:02:17+00:00, vms 2026-12-20T00:02:33+00:00.

**Decyzja główna (R22 §5, profil H18): NIEROZSTRZYGNIĘTE.** Uzupełniająca (profil W18): **NIEROZSTRZYGNIĘTE**. Seria 18 nie zawiera próby odczytu.

## 1. Turniej

Konfiguracji: 486 w 16 rodzinach; próbek replik: 24300; jednostek VMS TRAIN: 22; ciągów Σ: 314; celów C1: 160, C2: 150.

| rodzina | opis | konfiguracji |
|---|---|---|
| M1 | SYL — kod sylabiczny | 48 |
| M2 | ABBR — skróty pisarskie łaciny | 16 |
| M3 | CODE — kod tachygraficzny / jednoczęściowy | 48 |
| M4 | NUM — zapis liczbowy liter | 60 |
| M5 | POLY — szyfr słowny z tablic | 80 |
| M6 | GRILLE — tabela i kratka (bez treści) | 16 |
| M7 | SELFCIT — samokopiowanie (bez treści) | 24 |
| R1 | MONO — podstawienie jednoalfabetowe | 10 |
| R2 | HOMO — podstawienie homofoniczne | 10 |
| R3 | POS — klucze pozycyjne | 10 |
| R4 | NAIBBE — szyfr rozwlekły | 4 |
| X1 | ABBR+HOMO — skróty łacińskie + homofonia | 16 |
| X2 | NOMEN — nomenklator (kody słów częstych + szyfr liter) | 32 |
| S1 | VARSIM — kod z wariantami wybieranymi przez podobieństwo do poprzedniego słowa | 48 |
| S2 | HOMOSIM — homofonia z wyborem homofonu podobnego do poprzedniego słowa | 40 |
| S3 | NULLCIT — kod z pustymi słowami będącymi przeróbkami słów sąsiednich | 24 |

## 2a. Kalibracja — profil główny H18 (16 cech: F1–F12, F15–F18)

C1: trafienia 119/160 (0,744, CP [0,669; 0,809]); fałszywi zwycięzcy 7/160 (CP [0,018; 0,088]). C2: fałszywi zwycięzcy 11/150 (CP [0,037; 0,127]). **Kalibracja zaliczona: nie.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 8 | 8 | M1: 8, None: 2 |
| M2 | 9 | 9 | M2: 9, X1: 1 |
| M3 | 5 | 9 | M3: 5, None: 4, S1: 1 |
| M4 | 10 | 10 | M4: 10 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 6 | 9 | None: 3, R1: 6, X2: 1 |
| R2 | 4 | 8 | None: 6, R2: 4 |
| R3 | 3 | 5 | None: 4, R1: 1, R3: 3, X2: 2 |
| R4 | 10 | 10 | R4: 10 |
| X1 | 8 | 8 | None: 2, X1: 8 |
| X2 | 7 | 8 | None: 2, R3: 1, X2: 7 |
| S1 | 5 | 8 | None: 5, S1: 5 |
| S2 | 9 | 9 | None: 1, S2: 9 |
| S3 | 5 | 9 | None: 5, S3: 5 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 17, S2: 1, X1: 7 |
| TRANS | None: 25 |
| BANANA | None: 25 |
| AUTO | None: 23, X1: 2 |
| TRANSH | None: 24, X1: 1 |

## 2b. Kalibracja — profil słowny W18 (12 cech: F1–F8, F15–F18)

C1: trafienia 107/160 (0,669, CP [0,590; 0,741]); fałszywi zwycięzcy 10/160 (CP [0,030; 0,112]). C2: fałszywi zwycięzcy 6/150 (CP [0,015; 0,085]). **Kalibracja zaliczona: nie.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 4 | 6 | M1: 4, M3: 1, None: 4, X1: 1 |
| M2 | 8 | 8 | M2: 8, None: 1, X1: 1 |
| M3 | 3 | 9 | M3: 3, None: 7 |
| M4 | 10 | 10 | M4: 10 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 5 | 8 | None: 3, R1: 5, R3: 1, X2: 1 |
| R2 | 3 | 7 | None: 7, R2: 3 |
| R3 | 3 | 6 | M3: 1, None: 4, R1: 1, R3: 3, X2: 1 |
| R4 | 10 | 10 | R4: 10 |
| X1 | 8 | 10 | None: 2, X1: 8 |
| X2 | 6 | 8 | None: 3, R3: 1, X2: 6 |
| S1 | 4 | 7 | None: 6, S1: 4 |
| S2 | 8 | 8 | None: 1, R2: 1, S2: 8 |
| S3 | 5 | 8 | None: 5, S3: 5 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 20, S2: 1, X1: 4 |
| TRANS | None: 24, R1: 1 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 25 |

## 3a. VMS (ZL3b) — profil główny H18 (16 cech: F1–F12, F15–F18)

Najwyższe ℓ: M2; przewaga nad drugą rodziną 23,84 (próg ln 100 = 4,61); adekwatność najlepszej: 8/16; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 16) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,585 | −87,8 | 8 | 8 | F2 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej) |
| 2 | M6 | M6/-/R=36,T=VMS,ng=1/CW=-/L=1 | 3,064 | −111,6 | 6 | 4 | F2 (powyżej), F4 (poniżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F9 (powyżej), F11 (poniżej), F12 (poniżej), F16 (poniżej), F18 (poniżej) |
| 3 | M5 | M5/DEU/P=1,h=1/CW=RAND/L=1 | 2,330 | −170,1 | 11 | 9 | F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 4 | R1 | R1/DEU/-/CW=-/L=1 | 3,201 | −199,9 | 6 | 7 | F1 (poniżej), F2 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 5 | M3 | M3/DEU/a=1,h=1/CW=RAND/L=1 | 2,969 | −326,6 | 7 | 6 | F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F18 (powyżej) |
| 6 | X1 | X1/LAT/k=2,pa=1.0/CW=RAND/L=1 | 3,290 | −341,7 | 6 | 3 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej) |
| 7 | R3 | R3/DEU/-/CW=-/L=1 | 3,154 | −421,8 | 5 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 8 | S3 | S3/ITA/a=1,q=0.3/CW=SLOT/L=1 | 3,421 | −506,3 | 3 | 5 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (powyżej), F17 (powyżej), F18 (powyżej) |
| 9 | M4 | M4/ARA/N=CIPH,W=WORD/CW=-/L=1 | 3,070 | −572,2 | 3 | 4 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 10 | X2 | X2/ITA/K=300,C=MONO/CW=RAND/L=1 | 3,630 | −891,6 | 3 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 11 | M7 | M7/-/p0=0.3,g=0.3/CW=-/L=1 | 3,990 | −954,1 | 2 | 1 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (powyżej), F18 (powyżej) |
| 12 | S2 | S2/LAT/m=1.5,lam=1.0/CW=-/L=1 | 3,894 | −1435,4 | 3 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 13 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=1 | 3,614 | −2202,0 | 4 | 5 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 14 | R2 | R2/ITA/-/CW=-/L=1 | 3,971 | −2744,3 | 3 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 15 | S1 | S1/DEU/a=0,h=3,lam=0.5/CW=SLOT/L=0 | 3,421 | −10108,5 | 4 | 6 | F1 (powyżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 16 | R4 | R4/LAT/-/CW=-/L=0 | 3,967 | −26744,7 | 3 | 2 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |

## 3b. VMS (ZL3b) — profil słowny W18 (12 cech: F1–F8, F15–F18)

Najwyższe ℓ: M2; przewaga nad drugą rodziną 21,79 (próg ln 100 = 4,61); adekwatność najlepszej: 7/12; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 12) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,443 | −25,1 | 7 | 8 | F2 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 2 | M4 | M4/LAT/N=CIPH,W=WORD/CW=-/L=0 | 2,926 | −46,9 | 5 | 5 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej) |
| 3 | X1 | X1/LAT/k=2,pa=1.0/CW=RAND/L=0 | 2,977 | −133,5 | 6 | 4 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 4 | S3 | S3/ITA/a=1,q=0.3/CW=SLOT/L=1 | 3,074 | −199,1 | 3 | 5 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F16 (powyżej), F17 (powyżej), F18 (powyżej) |
| 5 | R1 | R1/DEU/-/CW=-/L=0 | 2,978 | −205,1 | 5 | 7 | F1 (poniżej), F2 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 6 | M3 | M3/DEU/a=1,h=1/CW=RAND/L=1 | 2,663 | −212,3 | 6 | 6 | F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F18 (powyżej) |
| 7 | M5 | M5/ITA/P=1,h=1/CW=RAND/L=1 | 2,770 | −375,8 | 6 | 8 | F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej), F18 (poniżej) |
| 8 | R3 | R3/DEU/-/CW=-/L=1 | 2,932 | −441,2 | 4 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 9 | M6 | M6/-/R=36,T=VMS,ng=3/CW=-/L=1 | 3,018 | −457,4 | 5 | 4 | F2 (powyżej), F4 (poniżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 10 | X2 | X2/LAT/K=300,C=MONO/CW=SLOT/L=0 | 3,400 | −530,6 | 3 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 11 | M7 | M7/-/p0=0.3,g=0.3/CW=-/L=1 | 3,653 | −719,1 | 2 | 1 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F15 (powyżej), F16 (powyżej), F18 (powyżej) |
| 12 | R2 | R2/DEU/-/CW=-/L=0 | 4,066 | −1179,7 | 1 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 13 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=0 | 3,478 | −1752,4 | 4 | 6 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 14 | R4 | R4/LAT/-/CW=-/L=0 | 3,623 | −1817,9 | 3 | 2 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 15 | S2 | S2/LAT/m=1.5,lam=1.0/CW=-/L=0 | 3,856 | −1844,8 | 1 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 16 | S1 | S1/DEU/a=0,h=3,lam=0.5/CW=SLOT/L=0 | 2,894 | −2920,2 | 4 | 6 | F1 (powyżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |

## 4. IT2a (opis, bez decyzji)

| profil | najwyższe ℓ | przewaga | adekwatność najlepszej | zwycięzca |
|---|---|---|---|---|
| H18 | M2 | 32,01 | 8 | brak |
| W18 | M4 | 8,93 | 5 | brak |

## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)

| cecha | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 | F18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wartość | 4,9620 | 1,7959 | 3,8633 | 2,0536 | −0,9419 | 0,2884 | 0,6724 | 0,0096 | 0,1923 | 0,0920 | 0,1812 | 0,1906 | 0,3783 | 0,4012 | 1,0000 | −0,0705 | 0,2764 | 0,6314 |


## 6. Przewidywania R22 §6

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | C2 (H18): 0/25 TRANS i 0/25 TRANSH wygrywa; łącznie ≤ 7/150 | TRANS 0/25, TRANSH 1/25; łącznie 11/150 | chybione |
| 2 | C1 (H18 i W18): trafienia ≥ 0,75 i błędni zwycięzcy ≤ 8/160; kalibracja zaliczona w obu profilach | H18: 119/160, błędni 7, zaliczona nie; W18: 107/160, błędni 10, zaliczona nie | chybione |
| 3 | VMS (H18): ŻADNA Z BADANYCH RODZIN | NIEROZSTRZYGNIĘTE | chybione |
| 4 | VMS (W18): ŻADNA Z BADANYCH RODZIN | NIEROZSTRZYGNIĘTE | chybione |
| 5 | F16 VMS w zakresie replik co najmniej jednej z rodzin S1–S3 (H18) | żadna | chybione |
| 6 | najlepsza adekwatność VMS wśród nowych rodzin wyższa niż wśród starych (H18) | nowe 6/16, stare 11/16 | chybione |
