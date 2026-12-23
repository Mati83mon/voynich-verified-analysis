# SUMMARY_S20 — seria 20: turniej 11 rodzin z cechą F19 (generowane przez `tools/make_report_s20.py`)

Rejestracja `R24_SERIES20.md` (commit c7f8a5a) → kod (commit b0c9195). Etapy: check 2026-12-22T23:20:46+00:00, reps 2026-12-23T05:39:43+00:00, targets 2026-12-23T05:47:53+00:00, calibrate 2026-12-23T05:49:03+00:00, vms 2026-12-23T05:49:17+00:00.

**Decyzja główna (R24 §5, profil H20): ŻADNA Z BADANYCH RODZIN.** Uzupełniająca (profil W20): **ŻADNA Z BADANYCH RODZIN**. Seria 20 nie zawiera próby odczytu.

## 1. Turniej

Konfiguracji: 326 w 11 rodzinach; próbek replik: 19560; jednostek VMS TRAIN: 22; ciągów Σ: 314; celów C1: 110, C2: 150.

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

## 2a. Kalibracja — profil główny H20 (17 cech: F1–F12, F15–F19)

C1: trafienia 92/110 (0,836, CP [0,754; 0,900]); fałszywi zwycięzcy 1/110 (CP [2,3·10⁻4; 0,050]). C2: fałszywi zwycięzcy 1/150 (CP [1,7·10⁻4; 0,037]). **Kalibracja zaliczona: tak.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 8 | 10 | M1: 8, None: 2 |
| M2 | 10 | 10 | M2: 10 |
| M3 | 4 | 8 | M3: 4, None: 6 |
| M4 | 7 | 10 | M4: 7, None: 3 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 6 | 8 | M4: 1, None: 3, R1: 6 |
| R2 | 10 | 10 | R2: 10 |
| R3 | 7 | 9 | None: 3, R3: 7 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 25 |
| TRANS | None: 24, R2: 1 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 25 |

## 2b. Kalibracja — profil słowny W20 (13 cech: F1–F8, F15–F19)

C1: trafienia 91/110 (0,827, CP [0,743; 0,893]); fałszywi zwycięzcy 1/110 (CP [2,3·10⁻4; 0,050]). C2: fałszywi zwycięzcy 0/150 (CP [0,000; 0,024]). **Kalibracja zaliczona: tak.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 7 | 9 | M1: 7, None: 3 |
| M2 | 10 | 10 | M2: 10 |
| M3 | 4 | 8 | M3: 4, None: 6 |
| M4 | 8 | 9 | M4: 8, None: 1, R1: 1 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 7 | 8 | None: 3, R1: 7 |
| R2 | 8 | 10 | None: 2, R2: 8 |
| R3 | 7 | 10 | None: 3, R3: 7 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 25 |
| TRANS | None: 25 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 25 |

## 3a. VMS (ZL3b) — profil główny H20 (17 cech: F1–F12, F15–F19)

Najwyższe ℓ: M2; przewaga nad drugą rodziną 5,48 (próg ln 100 = 4,61); adekwatność najlepszej: 8/17; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 17) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,675 | −128,0 | 8 | 7 | F2 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F19 (powyżej) |
| 2 | M6 | M6/-/R=36,T=VMS,ng=3/CW=-/L=1 | 2,831 | −133,5 | 7 | 4 | F2 (powyżej), F4 (poniżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (poniżej), F12 (poniżej), F16 (poniżej) |
| 3 | M5 | M5/DEU/P=1,h=1/CW=SLOT/L=1 | 2,215 | −160,3 | 9 | 5 | F1 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F12 (powyżej), F16 (poniżej) |
| 4 | M4 | M4/ITA/N=CIPH,W=LETTER/CW=-/L=1 | 2,933 | −221,5 | 7 | 4 | F1 (powyżej), F2 (powyżej), F3 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F12 (powyżej), F16 (poniżej) |
| 5 | R1 | R1/ARA/-/CW=-/L=1 | 3,232 | −358,3 | 3 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 6 | M3 | M3/DEU/a=1,h=1/CW=SLOT/L=1 | 3,211 | −525,5 | 4 | 6 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 7 | R3 | R3/ITA/-/CW=-/L=1 | 3,306 | −570,0 | 3 | 5 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 8 | R2 | R2/ITA/-/CW=-/L=1 | 3,890 | −1617,9 | 3 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 9 | M7 | M7/-/p0=0.3,g=0.1/CW=-/L=1 | 3,918 | −2015,8 | 3 | 1 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (powyżej), F18 (powyżej), F19 (powyżej) |
| 10 | M1 | M1/ITA/B=WORD,h=1/CW=RAND/L=1 | 3,734 | −6553,0 | 4 | 5 | F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 11 | R4 | R4/LAT/-/CW=-/L=0 | 3,935 | −30719,2 | 3 | 3 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |

## 3b. VMS (ZL3b) — profil słowny W20 (13 cech: F1–F8, F15–F19)

Najwyższe ℓ: M4; przewaga nad drugą rodziną 12,80 (próg ln 100 = 4,61); adekwatność najlepszej: 5/13; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 13) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M4 | M4/LAT/N=CIPH,W=WORD/CW=-/L=0 | 2,795 | −51,8 | 5 | 2 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F19 (powyżej) |
| 2 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,568 | −64,6 | 7 | 7 | F2 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F19 (powyżej) |
| 3 | M5 | M5/DEU/P=1,h=1/CW=SLOT/L=1 | 2,408 | −213,5 | 6 | 5 | F1 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 4 | M3 | M3/DEU/a=1,h=1/CW=SLOT/L=1 | 2,805 | −299,2 | 4 | 6 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 5 | R3 | R3/DEU/-/CW=-/L=1 | 3,332 | −299,9 | 4 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 6 | R1 | R1/ITA/-/CW=-/L=0 | 2,990 | −491,8 | 6 | 7 | F2 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 7 | M6 | M6/-/R=36,T=VMS,ng=1/CW=-/L=0 | 2,921 | −509,9 | 5 | 3 | F2 (powyżej), F5 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F18 (poniżej) |
| 8 | M7 | M7/-/p0=0.3,g=0.1/CW=-/L=1 | 3,585 | −1589,6 | 3 | 1 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F15 (powyżej), F16 (powyżej), F18 (powyżej), F19 (powyżej) |
| 9 | R4 | R4/LAT/-/CW=-/L=0 | 3,608 | −1621,9 | 3 | 3 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 10 | R2 | R2/LAT/-/CW=-/L=0 | 3,949 | −2820,4 | 2 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 11 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=0 | 3,480 | −5089,3 | 4 | 6 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |

## 4. IT2a (opis, bez decyzji)

| profil | najwyższe ℓ | przewaga | adekwatność najlepszej | zwycięzca |
|---|---|---|---|---|
| H20 | M2 | 13,20 | 8 | brak |
| W20 | M4 | 94,83 | 5 | brak |

## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)

| cecha | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 | F18 | F19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wartość | 4,9620 | 1,7959 | 3,8633 | 2,0536 | −0,9419 | 0,2884 | 0,6724 | 0,0096 | 0,1923 | 0,0920 | 0,1814 | 0,1906 | 0,3783 | 0,4012 | 1,0000 | −0,0723 | 0,2764 | 0,6314 | 0,5161 |


## 6. Przewidywania R24 §7

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | H20: R1 rozpoznane w ≥ 5/10 celów C1 | 6/10 | trafione |
| 2 | H20: kalibracja zaliczona | C1 92/110, błędni 1, C2 1/150 | trafione |
| 3 | W20: kalibracja zaliczona | C1 91/110, błędni 1, C2 0/150 | trafione |
| 4 | VMS (H20 i W20): brak zwycięzcy | H20: ŻADNA Z BADANYCH RODZIN; W20: ŻADNA Z BADANYCH RODZIN | trafione |
| 5 | F19 VMS powyżej zakresu replik wybranej konfiguracji R1 (H20) | F19 VMS 0,516; R1 [0,089; 0,220] | trafione |
| 6 | C2 (H20): ≤ 2/150 fałszywych zwycięzców | 1/150 | trafione |
