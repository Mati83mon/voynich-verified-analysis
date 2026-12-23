# SUMMARY_S24 — seria 24: osiem dodatkowych języków naturalnych (generowane przez `tools/make_report_s24.py`)

Rejestracja `R28_SERIES24.md` (commit 613c6df) → kod (commit e769634). Etapy: check 2026-12-23T18:42:57+00:00, reps 2026-12-23T19:24:20+00:00, targets 2026-12-23T19:32:32+00:00, calibrate 2026-12-23T19:34:10+00:00, vms 2026-12-23T19:34:21+00:00.

**Decyzja główna (R28 §4, profil H20): ŻADNA Z BADANYCH RODZIN.** Uzupełniająca (profil W20): **ŻADNA Z BADANYCH RODZIN**. Seria 24 nie zawiera próby odczytu.

## 1. Turniej

Konfiguracji: 406 w 11 rodzinach; próbek replik: 24360; jednostek VMS TRAIN: 22; ciągów Σ: 314; celów C1: 110, C2: 150.

| rodzina | opis | konfiguracji |
|---|---|---|
| M1 | SYL — kod sylabiczny | 48 |
| M2 | ABBR — skróty pisarskie łaciny | 16 |
| M3 | CODE — kod tachygraficzny / jednoczęściowy | 80 |
| M4 | NUM — zapis liczbowy liter | 60 |
| M5 | POLY — szyfr słowny z tablic | 80 |
| M6 | GRILLE — tabela i kratka (bez treści) | 16 |
| M7 | SELFCIT — samokopiowanie (bez treści) | 24 |
| R1 | MONO — podstawienie jednoalfabetowe | 26 |
| R2 | HOMO — podstawienie homofoniczne | 26 |
| R3 | POS — klucze pozycyjne | 26 |
| R4 | NAIBBE — szyfr rozwlekły | 4 |

## 2a. Kalibracja — profil główny H20 (17 cech: F1–F12, F15–F19)

C1: trafienia 97/110 (0,882, CP [0,806; 0,936]); fałszywi zwycięzcy 3/110 (CP [0,006; 0,078]). C2: fałszywi zwycięzcy 2/150 (CP [0,002; 0,047]). **Kalibracja zaliczona: tak.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 9 | 9 | M1: 9, None: 1 |
| M2 | 8 | 10 | M2: 8, None: 2 |
| M3 | 8 | 9 | M3: 8, None: 2 |
| M4 | 9 | 10 | M4: 9, None: 1 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 4 | 6 | M4: 2, None: 3, R1: 4, R3: 1 |
| R2 | 10 | 10 | R2: 10 |
| R3 | 9 | 10 | None: 1, R3: 9 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 25 |
| TRANS | None: 23, R2: 2 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 25 |

## 2b. Kalibracja — profil słowny W20 (13 cech: F1–F8, F15–F19)

C1: trafienia 92/110 (0,836, CP [0,754; 0,900]); fałszywi zwycięzcy 2/110 (CP [0,002; 0,064]). C2: fałszywi zwycięzcy 1/150 (CP [1,7·10⁻4; 0,037]). **Kalibracja zaliczona: tak.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 8 | 8 | M1: 8, None: 2 |
| M2 | 7 | 9 | M2: 7, None: 3 |
| M3 | 7 | 8 | M3: 7, None: 3 |
| M4 | 8 | 10 | M4: 8, None: 2 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 9 | 10 | M7: 9, None: 1 |
| R1 | 6 | 7 | M4: 1, None: 2, R1: 6, R3: 1 |
| R2 | 9 | 10 | None: 1, R2: 9 |
| R3 | 8 | 9 | None: 2, R3: 8 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 25 |
| TRANS | None: 24, R2: 1 |
| BANANA | None: 25 |
| AUTO | None: 25 |
| TRANSH | None: 25 |

## 3a. VMS (ZL3b) — profil główny H20 (17 cech: F1–F12, F15–F19)

Najwyższe ℓ: R3; przewaga nad drugą rodziną 4,50 (próg ln 100 = 4,61); adekwatność najlepszej: 9/17; zwycięzca: brak (przewaga < ln 100).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 17) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | R3 | R3/ZHO/-/CW=-/L=1 | 3,066 | −129,0 | 9 | 5 | F1 (poniżej), F5 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej) |
| 2 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,675 | −133,5 | 8 | 7 | F2 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F19 (powyżej) |
| 3 | M6 | M6/-/R=36,T=VMS,ng=3/CW=-/L=1 | 2,830 | −135,9 | 7 | 4 | F2 (powyżej), F4 (poniżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F11 (poniżej), F12 (poniżej), F16 (poniżej) |
| 4 | M5 | M5/DEU/P=1,h=1/CW=SLOT/L=1 | 2,217 | −170,6 | 9 | 5 | F1 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F12 (powyżej), F16 (poniżej) |
| 5 | R1 | R1/ZHO/-/CW=-/L=1 | 2,821 | −182,1 | 9 | 5 | F1 (poniżej), F5 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej) |
| 6 | M4 | M4/ITA/N=CIPH,W=LETTER/CW=-/L=1 | 2,935 | −225,0 | 7 | 4 | F1 (powyżej), F2 (powyżej), F3 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F12 (powyżej), F16 (poniżej) |
| 7 | M3 | M3/DEU/a=1,h=1/CW=SLOT/L=1 | 3,211 | −521,9 | 4 | 6 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 8 | R2 | R2/ZHO/-/CW=-/L=1 | 3,843 | −879,4 | 3 | 2 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 9 | M7 | M7/-/p0=0.3,g=0.1/CW=-/L=1 | 3,918 | −1963,0 | 3 | 1 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (powyżej), F18 (powyżej), F19 (powyżej) |
| 10 | M1 | M1/ITA/B=WORD,h=1/CW=RAND/L=1 | 3,734 | −6835,3 | 4 | 5 | F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 11 | R4 | R4/LAT/-/CW=-/L=0 | 3,935 | −30153,5 | 3 | 3 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |

## 3b. VMS (ZL3b) — profil słowny W20 (13 cech: F1–F8, F15–F19)

Najwyższe ℓ: M4; przewaga nad drugą rodziną 11,46 (próg ln 100 = 4,61); adekwatność najlepszej: 5/13; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 13) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M4 | M4/LAT/N=CIPH,W=WORD/CW=-/L=0 | 2,795 | −52,0 | 5 | 2 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F19 (powyżej) |
| 2 | M2 | M2/LAT/k=2,pa=1.0/CW=RAND/L=1 | 2,568 | −63,4 | 7 | 7 | F2 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F19 (powyżej) |
| 3 | R1 | R1/ZHO/-/CW=-/L=1 | 2,606 | −218,3 | 7 | 5 | F1 (poniżej), F5 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 4 | M5 | M5/DEU/P=1,h=1/CW=SLOT/L=1 | 2,408 | −225,1 | 6 | 5 | F1 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 5 | M3 | M3/DEU/a=1,h=1/CW=SLOT/L=1 | 2,805 | −292,9 | 4 | 6 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 6 | R3 | R3/ZHO/-/CW=-/L=0 | 2,875 | −347,0 | 7 | 2 | F1 (poniżej), F5 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 7 | M6 | M6/-/R=36,T=VMS,ng=1/CW=-/L=0 | 2,921 | −502,4 | 5 | 3 | F2 (powyżej), F5 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F18 (poniżej) |
| 8 | M7 | M7/-/p0=0.3,g=0.1/CW=-/L=1 | 3,585 | −1509,5 | 3 | 1 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F15 (powyżej), F16 (powyżej), F18 (powyżej), F19 (powyżej) |
| 9 | R4 | R4/LAT/-/CW=-/L=0 | 3,608 | −1653,1 | 3 | 3 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 10 | R2 | R2/LAT/-/CW=-/L=0 | 3,949 | −2962,6 | 2 | 3 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |
| 11 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=0 | 3,480 | −5813,6 | 4 | 6 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej), F18 (powyżej), F19 (powyżej) |

## 4. IT2a (opis, bez decyzji)

| profil | najwyższe ℓ | przewaga | adekwatność najlepszej | zwycięzca |
|---|---|---|---|---|
| H20 | R3 | 6,95 | 9 | brak |
| W20 | M4 | 90,46 | 5 | brak |

## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)

| cecha | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 | F18 | F19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wartość | 4,9620 | 1,7959 | 3,8633 | 2,0536 | −0,9419 | 0,2884 | 0,6724 | 0,0096 | 0,1923 | 0,0920 | 0,1807 | 0,1904 | 0,3783 | 0,4012 | 1,0000 | −0,0723 | 0,2764 | 0,6314 | 0,5161 |


## 6. Przewidywania R28 §6

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | kalibracja H20 zaliczona | C1 97/110, błędni 3, C2 2/150 | trafione |
| 2 | kalibracja W20 zaliczona | C1 92/110, błędni 2, C2 1/150 | trafione |
| 3 | VMS: brak zwycięzcy w obu profilach | H20: ŻADNA Z BADANYCH RODZIN; W20: ŻADNA Z BADANYCH RODZIN | trafione |
| 4 | ES24-1: żadna konfiguracja nowego języka nie osiąga 13/17 | maks. 9/17 | trafione |
| 5 | ES24-1: najwyższa adekwatność wśród nowych języków: VIE albo ZHO | ZHO | trafione |
| 6 | ES24-1: F2 VMS w zakresie co najmniej jednej konfiguracji VIE albo ZHO | 5 konfiguracji | trafione |
