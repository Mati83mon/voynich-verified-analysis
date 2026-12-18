# SUMMARY_S16 — seria 16: turniej historycznych mechanizmów zapisu (generowane przez `tools/make_report_s16.py`)

Rejestracja `R20_SERIES16.md` (commit dcf5954) → kod (commit 9aaca0d). Etapy: check 2026-12-18T15:35:30+00:00, reps 2026-12-18T19:06:24+00:00, targets 2026-12-18T19:14:54+00:00, calibrate 2026-12-18T19:16:12+00:00, vms 2026-12-18T19:16:35+00:00.

**Decyzja główna (R20 §7, profil H): NIEROZSTRZYGNIĘTE.** Uzupełniająca (profil W): **NIEROZSTRZYGNIĘTE**. Seria 16 nie zawiera próby odczytu.

## 1. Turniej

Konfiguracji: 326 w 11 rodzinach; próbek replik: 16300; jednostek VMS TRAIN: 22; ciągów Σ: 314; celów C1: 110, C2: 100.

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

## 2a. Kalibracja — profil główny H (14 cech: F1–F12, F15, F16)

C1: trafienia 56/110 (0,509, CP [0,412; 0,606]); fałszywi zwycięzcy 2/110 (CP [0,002; 0,064]). C2: fałszywi zwycięzcy 7/100 (CP [0,029; 0,139]). **Kalibracja zaliczona: nie.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 5 | 9 | M1: 5, None: 5 |
| M2 | 0 | 5 | None: 10 |
| M3 | 3 | 8 | M3: 3, None: 7 |
| M4 | 5 | 10 | M4: 5, None: 5 |
| M5 | 8 | 10 | M5: 8, None: 2 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 9 | 10 | M7: 9, None: 1 |
| R1 | 3 | 8 | None: 7, R1: 3 |
| R2 | 4 | 9 | None: 6, R2: 4 |
| R3 | 3 | 6 | None: 5, R1: 2, R3: 3 |
| R4 | 6 | 10 | None: 4, R4: 6 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 18, R2: 7 |
| TRANS | None: 25 |
| BANANA | None: 25 |

## 2b. Kalibracja — profil słowny W (10 cech: F1–F8, F15, F16)

C1: trafienia 42/110 (0,382, CP [0,291; 0,479]); fałszywi zwycięzcy 0/110 (CP [0,000; 0,033]). C2: fałszywi zwycięzcy 2/100 (CP [0,002; 0,070]). **Kalibracja zaliczona: nie.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 4 | 10 | M1: 4, None: 6 |
| M2 | 0 | 6 | None: 10 |
| M3 | 3 | 7 | M3: 3, None: 7 |
| M4 | 2 | 9 | M4: 2, None: 8 |
| M5 | 6 | 10 | M5: 6, None: 4 |
| M6 | 8 | 10 | M6: 8, None: 2 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 2 | 6 | None: 8, R1: 2 |
| R2 | 2 | 10 | None: 8, R2: 2 |
| R3 | 1 | 4 | None: 9, R3: 1 |
| R4 | 4 | 10 | None: 6, R4: 4 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | M1: 1, None: 23, R2: 1 |
| TRANS | None: 25 |
| BANANA | None: 25 |

## 3a. VMS (ZL3b) — profil główny H (14 cech: F1–F12, F15, F16)

Najwyższe ℓ: R1; przewaga nad drugą rodziną 83,19 (próg ln 100 = 4,61); adekwatność najlepszej: 6/14; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 14) | cechy w 95% (z 16) |
|---|---|---|---|---|---|---|
| 1 | R1 | R1/DEU/-/CW=-/L=1 | 2,963 | −128,8 | 6 | 8 |
| 2 | R3 | R3/DEU/-/CW=-/L=1 | 2,851 | −212,0 | 5 | 7 |
| 3 | M5 | M5/DEU/P=1,h=1/CW=RAND/L=1 | 2,342 | −264,0 | 9 | 9 |
| 4 | M4 | M4/DEU/N=CIPH,W=LETTER/CW=-/L=1 | 3,108 | −285,1 | 5 | 4 |
| 5 | M2 | M2/LAT/k=2,pa=1.0/CW=SLOT/L=1 | 3,045 | −292,4 | 5 | 5 |
| 6 | M6 | M6/-/R=120,T=VMS,ng=3/CW=-/L=1 | 3,037 | −408,9 | 7 | 6 |
| 7 | M3 | M3/DEU/a=1,h=1/CW=RAND/L=1 | 3,238 | −484,2 | 5 | 7 |
| 8 | R2 | R2/DEU/-/CW=-/L=1 | 3,841 | −497,4 | 2 | 4 |
| 9 | M1 | M1/DEU/B=WORD,h=1/CW=RAND/L=1 | 3,584 | −833,1 | 3 | 4 |
| 10 | M7 | M7/-/p0=0.2,g=0.1/CW=-/L=0 | 4,072 | −1700,8 | 1 | 1 |
| 11 | R4 | R4/LAT/-/CW=-/L=0 | 3,955 | −32981,6 | 4 | 3 |

## 3b. VMS (ZL3b) — profil słowny W (10 cech: F1–F8, F15, F16)

Najwyższe ℓ: R1; przewaga nad drugą rodziną 69,44 (próg ln 100 = 4,61); adekwatność najlepszej: 3/10; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 10) | cechy w 95% (z 16) |
|---|---|---|---|---|---|---|
| 1 | R1 | R1/DEU/-/CW=-/L=0 | 2,761 | −154,0 | 3 | 5 |
| 2 | M6 | M6/-/R=36,T=VMS,ng=1/CW=-/L=1 | 3,155 | −223,4 | 5 | 4 |
| 3 | R3 | R3/DEU/-/CW=-/L=1 | 2,671 | −252,5 | 4 | 7 |
| 4 | M2 | M2/LAT/k=2,pa=1.0/CW=SLOT/L=1 | 3,022 | −272,1 | 4 | 5 |
| 5 | M7 | M7/-/p0=0.2,g=0.1/CW=-/L=0 | 3,700 | −467,1 | 1 | 1 |
| 6 | M5 | M5/DEU/P=1,h=1/CW=RAND/L=0 | 2,642 | −502,4 | 3 | 4 |
| 7 | M1 | M1/DEU/B=WORD,h=1/CW=SLOT/L=1 | 3,416 | −525,2 | 3 | 5 |
| 8 | R2 | R2/DEU/-/CW=-/L=1 | 4,117 | −557,0 | 1 | 4 |
| 9 | M3 | M3/DEU/a=0,h=1/CW=RAND/L=1 | 2,903 | −1044,9 | 5 | 7 |
| 10 | M4 | M4/ARA/N=CIPH,W=SUM/CW=-/L=0 | 2,982 | −1232,0 | 3 | 3 |
| 11 | R4 | R4/LAT/-/CW=-/L=0 | 3,536 | −1465,4 | 4 | 3 |

## 4. IT2a (opis, bez decyzji)

| profil | najwyższe ℓ | przewaga | adekwatność najlepszej | zwycięzca |
|---|---|---|---|---|
| H | R1 | 82,86 | 6 | brak |
| W | R1 | 62,89 | 3 | brak |

## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)

| cecha | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wartość | 4,9620 | 1,7959 | 3,8633 | 2,0536 | −0,9419 | 0,2884 | 0,6724 | 0,0096 | 0,1923 | 0,0920 | 0,1815 | 0,1902 | 0,3783 | 0,4012 | 1,0000 | −0,0721 |


## 6. Przewidywania R20 §8

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | C1 (H): trafienia ≥ 0,75 | 56/110 (0,509) | chybione |
| 2 | C2 (H): fałszywi zwycięzcy ≤ 5/100 | 7/100 | chybione |
| 3 | VMS (H): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 10/14 | NIEROZSTRZYGNIĘTE; max A = 9/14 | chybione |
| 4 | VMS (W): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 8/10 | NIEROZSTRZYGNIĘTE; max A = 5/10 | chybione |
| 5 | rodzina z najwyższym ℓ (H) ma L = 1 | R1: R1/DEU/-/CW=-/L=1 | trafione |
| 6 | opis porównawczy: najlepsza rodzina ≤ 8/16 (przedziały 95%) | max 9/16 | chybione |
