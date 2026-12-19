# SUMMARY_S17 — seria 17: turniej mechanizmów zapisu z pulami tekstów jawnych (generowane przez `tools/make_report_s16.py`)

Rejestracja `R21_SERIES17.md` (commit bc67d84) → kod (commit ad00cc3). Etapy: check 2026-12-18T23:56:59+00:00, reps 2026-12-19T01:59:29+00:00, targets 2026-12-19T02:05:02+00:00, calibrate 2026-12-19T02:05:10+00:00, vms 2026-12-19T02:05:25+00:00.

**Decyzja główna (R21 §5, profil H): NIEROZSTRZYGNIĘTE.** Uzupełniająca (profil W17): **ŻADNA Z BADANYCH RODZIN**. Seria 16 nie zawiera próby odczytu.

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

## 2a. Kalibracja — profil główny H17 (15 cech: F1–F12, F15, F16, F17)

C1: trafienia 89/110 (0,809, CP [0,723; 0,878]); fałszywi zwycięzcy 0/110 (CP [0,000; 0,033]). C2: fałszywi zwycięzcy 6/100 (CP [0,022; 0,126]). **Kalibracja zaliczona: nie.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 3 | 7 | M1: 3, None: 7 |
| M2 | 8 | 9 | M2: 8, None: 2 |
| M3 | 9 | 9 | M3: 9, None: 1 |
| M4 | 9 | 10 | M4: 9, None: 1 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 5 | 7 | None: 5, R1: 5 |
| R2 | 9 | 10 | None: 1, R2: 9 |
| R3 | 6 | 10 | None: 4, R3: 6 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | None: 25 |
| TRANS | None: 19, R2: 6 |
| BANANA | None: 25 |

## 2b. Kalibracja — profil słowny W17 (11 cech: F1–F8, F15, F16, F17)

C1: trafienia 86/110 (0,782, CP [0,693; 0,855]); fałszywi zwycięzcy 4/110 (CP [0,010; 0,090]). C2: fałszywi zwycięzcy 3/100 (CP [0,006; 0,085]). **Kalibracja zaliczona: tak.**

| rodzina celu | trafienia (z 10) | najwyższe ℓ = prawdziwa | zwycięzcy (rozkład) |
|---|---|---|---|
| M1 | 3 | 5 | M1: 3, None: 5, R2: 1, R3: 1 |
| M2 | 8 | 9 | M2: 8, None: 2 |
| M3 | 7 | 9 | M3: 7, None: 3 |
| M4 | 10 | 10 | M4: 10 |
| M5 | 10 | 10 | M5: 10 |
| M6 | 10 | 10 | M6: 10 |
| M7 | 10 | 10 | M7: 10 |
| R1 | 4 | 7 | M4: 2, None: 4, R1: 4 |
| R2 | 9 | 10 | None: 1, R2: 9 |
| R3 | 5 | 8 | None: 5, R3: 5 |
| R4 | 10 | 10 | R4: 10 |


| typ C2 | zwycięzcy (rozkład) |
|---|---|
| BABBLE | None: 25 |
| VIG | M3: 2, None: 23 |
| TRANS | None: 24, R1: 1 |
| BANANA | None: 25 |

## 3a. VMS (ZL3b) — profil główny H17 (15 cech: F1–F12, F15, F16, F17)

Najwyższe ℓ: M4; przewaga nad drugą rodziną 30,68 (próg ln 100 = 4,61); adekwatność najlepszej: 5/15; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 15) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M4 | M4/DEU/N=CIPH,W=LETTER/CW=-/L=1 | 3,042 | −124,5 | 5 | 4 | F1 (powyżej), F2 (powyżej), F3 (powyżej), F4 (powyżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F12 (powyżej), F16 (poniżej) |
| 2 | M2 | M2/LAT/k=2,pa=0.5/CW=RAND/L=1 | 2,628 | −155,2 | 6 | 7 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej) |
| 3 | M3 | M3/DEU/a=1,h=1/CW=RAND/L=1 | 3,212 | −211,0 | 7 | 7 | F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej) |
| 4 | M5 | M5/ITA/P=1,h=1/CW=RAND/L=1 | 2,201 | −226,9 | 10 | 9 | F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 5 | R1 | R1/DEU/-/CW=-/L=1 | 2,853 | −270,9 | 5 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 6 | M6 | M6/-/R=120,T=VMS,ng=3/CW=-/L=1 | 2,927 | −352,7 | 7 | 6 | F2 (powyżej), F4 (poniżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F16 (poniżej) |
| 7 | M7 | M7/-/p0=0.3,g=0.1/CW=-/L=1 | 3,876 | −414,2 | 3 | 2 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (powyżej) |
| 8 | R3 | R3/ITA/-/CW=-/L=1 | 3,105 | −490,6 | 3 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 9 | M1 | M1/DEU/B=WORD,h=1/CW=RAND/L=1 | 3,623 | −822,9 | 4 | 6 | F1 (powyżej), F2 (poniżej), F3 (poniżej), F4 (poniżej), F8 (powyżej), F9 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 10 | R2 | R2/ITA/-/CW=-/L=1 | 3,722 | −1237,4 | 4 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F11 (powyżej), F12 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 11 | R4 | R4/LAT/-/CW=-/L=0 | 4,002 | −34766,0 | 3 | 3 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F9 (powyżej), F10 (powyżej), F11 (powyżej), F12 (powyżej), F16 (poniżej), F17 (powyżej) |

## 3b. VMS (ZL3b) — profil słowny W17 (11 cech: F1–F8, F15, F16, F17)

Najwyższe ℓ: M4; przewaga nad drugą rodziną 44,19 (próg ln 100 = 4,61); adekwatność najlepszej: 4/11; zwycięzca: brak (brak adekwatności).

| miejsce | rodzina | wybrana konfiguracja (TRAIN) | D | ℓ (TEST) | A (z 11) | cechy w 95% (z 16) | cechy VMS poza [min; max] replik |
|---|---|---|---|---|---|---|---|
| 1 | M4 | M4/DEU/N=CIPH,W=WORD/CW=-/L=1 | 2,952 | −45,2 | 4 | 7 | F1 (poniżej), F2 (poniżej), F3 (powyżej), F4 (powyżej), F8 (powyżej), F15 (powyżej), F16 (poniżej) |
| 2 | M2 | M2/LAT/k=2,pa=0.5/CW=SLOT/L=0 | 1,979 | −89,4 | 6 | 7 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F16 (poniżej) |
| 3 | M3 | M3/DEU/a=1,h=1/CW=SLOT/L=1 | 2,727 | −155,7 | 5 | 6 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej) |
| 4 | M5 | M5/HEB/P=1,h=1/CW=RAND/L=1 | 2,624 | −178,7 | 6 | 7 | F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (poniżej), F16 (poniżej) |
| 5 | R1 | R1/DEU/-/CW=-/L=1 | 2,661 | −195,5 | 4 | 7 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 6 | M7 | M7/-/p0=0.3,g=0.1/CW=-/L=1 | 3,467 | −220,9 | 3 | 2 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F15 (powyżej), F16 (powyżej) |
| 7 | M1 | M1/LAT/B=WORD,h=1/CW=RAND/L=0 | 3,252 | −628,4 | 4 | 5 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 8 | R3 | R3/HEB/-/CW=-/L=0 | 3,072 | −718,6 | 2 | 3 | F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F15 (powyżej), F16 (poniżej), F17 (powyżej) |
| 9 | R2 | R2/LAT/-/CW=-/L=0 | 3,873 | −1122,2 | 2 | 4 | F1 (poniżej), F2 (poniżej), F4 (poniżej), F5 (poniżej), F6 (poniżej), F7 (poniżej), F8 (powyżej), F16 (poniżej), F17 (powyżej) |
| 10 | M6 | M6/-/R=120,T=RAND,ng=1/CW=-/L=1 | 3,015 | −1302,9 | 5 | 4 | F4 (poniżej), F5 (powyżej), F6 (powyżej), F7 (powyżej), F8 (powyżej), F16 (poniżej) |
| 11 | R4 | R4/LAT/-/CW=-/L=0 | 3,639 | −1475,5 | 3 | 3 | F1 (poniżej), F2 (powyżej), F4 (powyżej), F6 (poniżej), F7 (powyżej), F8 (powyżej), F16 (poniżej), F17 (powyżej) |

## 4. IT2a (opis, bez decyzji)

| profil | najwyższe ℓ | przewaga | adekwatność najlepszej | zwycięzca |
|---|---|---|---|---|
| H17 | M4 | 22,13 | 6 | brak |
| W17 | M4 | 47,60 | 4 | brak |

## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)

| cecha | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wartość | 4,9620 | 1,7959 | 3,8633 | 2,0536 | −0,9419 | 0,2884 | 0,6724 | 0,0096 | 0,1923 | 0,0920 | 0,1817 | 0,1922 | 0,3783 | 0,4012 | 1,0000 | −0,0728 | 0,2764 |


## 6. Przewidywania R21 §6

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | C1 (H17): trafienia ≥ 0,75 | 89/110 (0,809) | trafione |
| 2 | C2 (H17): fałszywi zwycięzcy ≤ 5/100; żaden VIG nie wygrywa jako R2 | 6/100; VIG → R2: 0 | chybione |
| 3 | VMS (H17): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 11/15 | NIEROZSTRZYGNIĘTE; max A = 10/15 | chybione |
| 4 | VMS (W17): ŻADNA Z BADANYCH RODZIN | ŻADNA Z BADANYCH RODZIN | trafione |
| 5 | F17 VMS w zakresie replik rodziny z najwyższym ℓ | M4: F17 w zakresie | trafione |
| 6 | F8 i F16 poza zakresem u ≥ 8 z 11 rodzin | F8: 10, F16: 11 | trafione |
