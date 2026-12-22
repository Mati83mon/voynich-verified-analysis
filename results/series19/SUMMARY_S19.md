# SUMMARY_S19 — seria 19: powtórka turnieju 11 rodzin z F18 na nowych ziarnach (generowane przez `tools/make_report_s19.py`)

Rejestracja `R23_SERIES19.md` (commit 1f030c4) → kod (commit 7ed05b1). Etapy: check 2026-12-22T08:43:26+00:00, reps 2026-12-22T10:53:50+00:00, targets 2026-12-22T11:00:08+00:00, calibrate 2026-12-22T11:00:16+00:00, vms 2026-12-22T11:00:29+00:00.

**Decyzja główna (R23 §5, profil H18): NIEROZSTRZYGNIĘTE.** Uzupełniająca (profil W18): **ŻADNA Z BADANYCH RODZIN**. Seria 19 nie zawiera próby odczytu.

## 1. Turniej

Konfiguracji: 326 w 11 rodzinach; próbek replik: 16300; jednostek VMS TRAIN: 22; ciągów Σ: 314; celów C1: 110, C2: 150.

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

## 2a. Kalibracja — profil główny H18 (16 cech: F1–F12, F15–F18)

C1: trafienia 82/110 (0,745, CP [0,654; 0,824]); fałszywi zwycięzcy 6/110 (CP [0,020; 0,115]). C2: fałszywi zwycięzcy 0/150 (CP [0,000; 0,024]). **Kalibracja zaliczona: nie.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 5 | 9 | M1: 5, None: 4, R3: 1 |
| M2 | 8 | 10 | M2: 8, None: 2 |
| M3 | 7 | 8 | M3: 7, None: 3 |
| M4 | 9 | 10 | M4: 9, None: 1 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 0 | 4 | M4: 1, None: 6, R3: 3 |
| R2 | 9 | 10 | None: 1, R2: 9 |
| R3 | 4 | 8 | M4: 1, None: 5, R3: 4 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 25 |
| TRANS | None: 25 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 25 |

## 2b. Kalibracja — profil słowny W18 (12 cech: F1–F8, F15–F18)

C1: trafienia 84/110 (0,764, CP [0,673; 0,839]); fałszywi zwycięzcy 5/110 (CP [0,015; 0,103]). C2: fałszywi zwycięzcy 6/150 (CP [0,015; 0,085]). **Kalibracja zaliczona: tak.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 5 | 8 | M1: 5, None: 4, R3: 1 |
| M2 | 7 | 9 | M2: 7, None: 3 |
| M3 | 7 | 8 | M3: 7, None: 3 |
| M4 | 9 | 10 | M4: 9, None: 1 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 2 | 4 | None: 5, R1: 2, R3: 3 |
| R2 | 10 | 10 | R2: 10 |
| R3 | 4 | 7 | None: 5, R1: 1, R3: 4 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | M3: 2, None: 22, R3: 1 |
| TRANS | None: 23, R1: 1, R2: 1 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 24, R2: 1 |

## 3a. VMS (ZL3b) — profil główny H18 (16 cech: F1–F12, F15–F18)

Najwyższe ℓ: M2; przewaga nad drugą rodziną 22,42 (próg ln 100 = 4,61); adekwatność najlepszej: 7/16; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 16) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,715 | −68,3 | 7 | 7 | F2 (poniżej), F3 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej) |
| 2 | M4 | M4/DEU/N=CIPH,W=WORD/CW=-/L=1 | 2,939 | −90,7 | 8 | 8 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej) |
| 3 | M5 | M5/DEU/P=1,h=1/CW=RAND/L=1 | 2,168 | −113,4 | 11 | 9 | F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 4 | M6 | M6/-/R=36,T=VMS,ng=1/CW=-/L=1 | 2,978 | −205,9 | 5 | 4 | F2 (powyżej), F4 (poniżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (poniżej), F12 (poniżej), F16 (poniżej), F18 (poniżej) |
| 5 | R1 | R1/DEU/-/CW=-/L=1 | 2,966 | −229,7 | 5 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 6 | M3 | M3/DEU/a=1,h=1/CW=RAND/L=1 | 3,069 | −246,7 | 6 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F18 (powyżej) |
| 7 | R3 | R3/LAT/-/CW=-/L=1 | 3,183 | −549,4 | 3 | 5 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 8 | M7 | M7/-/p0=0.3,g=0.2/CW=-/L=1 | 3,788 | −614,4 | 3 | 2 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (powyżej), F18 (powyżej) |
| 9 | R2 | R2/ITA/-/CW=-/L=1 | 4,109 | −2391,4 | 3 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 10 | R4 | R4/LAT/-/CW=-/L=1 | 4,012 | −2912,5 | 2 | 2 | F1 (poniżej), F2 (powyżej), F3 (poniżej), F4 (poniżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 11 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=0 | 3,740 | −5804,8 | 4 | 4 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |

## 3b. VMS (ZL3b) — profil słowny W18 (12 cech: F1–F8, F15–F18)

Najwyższe ℓ: M2; przewaga nad drugą rodziną 26,41 (próg ln 100 = 4,61); adekwatność najlepszej: 6/12; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 12) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,586 | −30,5 | 6 | 7 | F2 (poniżej), F3 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 2 | M4 | M4/LAT/N=CIPH,W=WORD/CW=-/L=0 | 2,847 | −56,9 | 5 | 4 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej) |
| 3 | M5 | M5/DEU/P=1,h=1/CW=RAND/L=1 | 2,661 | −164,9 | 7 | 9 | F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 4 | R1 | R1/DEU/-/CW=-/L=1 | 2,877 | −249,5 | 4 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 5 | M3 | M3/ITA/a=1,h=1/CW=SLOT/L=0 | 2,741 | −327,9 | 6 | 6 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej) |
| 6 | M7 | M7/-/p0=0.3,g=0.2/CW=-/L=1 | 3,385 | −398,0 | 3 | 2 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F15 (powyżej), F16 (powyżej), F18 (powyżej) |
| 7 | M6 | M6/-/R=120,T=VMS,ng=3/CW=-/L=1 | 3,074 | −744,5 | 5 | 5 | F2 (powyżej), F4 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F18 (powyżej) |
| 8 | R3 | R3/LAT/-/CW=-/L=0 | 2,987 | −795,9 | 4 | 6 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 9 | R4 | R4/LAT/-/CW=-/L=1 | 3,682 | −1427,2 | 2 | 2 | F1 (poniżej), F2 (powyżej), F3 (poniżej), F4 (poniżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 10 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=0 | 3,320 | −2009,5 | 4 | 4 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |
| 11 | R2 | R2/LAT/-/CW=-/L=0 | 3,837 | −2185,8 | 2 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej) |

## 4. IT2a (opis, bez decyzji)

| profil | najwyższe ℓ | przewaga | adekwatność najlepszej | zwycięzca |
|---|---|---|---|---|
| H18 | M2 | 49,56 | 7 | brak |
| W18 | M4 | 35,12 | 5 | brak |

## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)

| cecha | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 | F18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wartość | 4,9620 | 1,7959 | 3,8633 | 2,0536 | −0,9419 | 0,2884 | 0,6724 | 0,0096 | 0,1923 | 0,0920 | 0,1813 | 0,1911 | 0,3783 | 0,4012 | 1,0000 | −0,0724 | 0,2764 | 0,6317 |


## 6. Przewidywania R23 §7

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | H18: kalibracja zaliczona | C1 82/110, błędni 6, C2 0/150 | chybione |
| 2 | W18: kalibracja zaliczona (≈ 0,55) | C1 84/110, błędni 5, C2 6/150 | trafione |
| 3 | C2 (H18): TRANS 0/25, VIG ≤ 1/25 | TRANS 0/25, VIG 0/25 | trafione |
| 4 | VMS (H18): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 11/16 | NIEROZSTRZYGNIĘTE; max A = 11/16 | chybione |
| 5 | VMS (W18): ŻADNA Z BADANYCH RODZIN | ŻADNA Z BADANYCH RODZIN | trafione |
| 6 | ES19-1 (H18): ta sama konfiguracja w ≥ 8/11 rodzin i /ΔA/ ≤ 1 w ≥ 8/11 | ta sama konfiguracja 6/11; /ΔA/ ≤ 1 9/11 | chybione |
