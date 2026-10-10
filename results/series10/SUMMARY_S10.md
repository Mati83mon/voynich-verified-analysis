# Seria 10 (rejestracja R14) — podsumowanie liczbowe

Rejestracja `fa6072d`, kod `7f2994e`. Ostatnie uruchomienie etapów: calibrate 14,1 s (HEAD `9d2b1e8`), vms 11,8 s (HEAD `b01d7ff`), report 0,9 s (HEAD `301167e`). Próbki w cache: 2486, czas jednej (generacja + cechy): mediana 2,9 s.

## 1. Kalibracja procedury porównania (R14 §5, przed VMS)

Pseudo-VMS = próbka długości VMS TEST z repliką 41 (poza 40 replikami porównania). Liczba cech F1–F16 w przedziale 2,5–97,5% 40 replik.

| pseudo-VMS | K1: prawdziwa konfiguracja | K2: najlepsza rodzina serii 7 (max) |
|---|---|---|
| DIPL-15 ITA · H32-q0.05-N64-p1 | 16/16 | 5/16 (D0) |
| DIPL-15 ITA · H42-q0.2-N256-p0.5 | 15/16 | 4/16 (D1/2 · DEU) |
| DIPL-15 LAT · H32-q0.05-N64-p1 | 15/16 | 8/16 (D1/2 · DEU) |
| DIPL-15 LAT · H42-q0.2-N256-p0.5 | 13/16 | 8/16 (D1/2 · DEU) |

| pseudo-VMS (generator serii 7) | K3: najlepsza konfiguracja DIPL-15 (max z 48) |
|---|---|
| D3 · LAT | 7/16 (LAT · H21-q0.2-N256-p0.5) |
| D7 · DEU | 5/16 (LAT · H32-q0.2-N64-p0.5) |

K4 (cechy VMS TEST zgodne z serią 7 w tolerancji 10⁻¹², odchylenie D2; bitowo — osobno): ZL3b tak (bitowo nie; max |różnica| 5,6·10⁻¹⁷), IT2a tak (bitowo nie; max |różnica| 1,4·10⁻¹⁷).

K1 ≥ 13/16 dla wszystkich: tak (min 13); K2 < 13: tak (max 8); K3 < 13: tak (max 7); K4: tak.

**Kalibracja zaliczona: tak.** Replik: 1920 (48 konfiguracji × 40).

## 2. Porównanie z VMS TEST (R14 §4)

Rodziny odniesienia serii 7 (zamrożone; najlepszy język): D0 3/16 (—), D1/2 3/16 (LAT), D3 3/16 (DEU), D4 3/16 (LAT), D5 2/16 (LAT), D5L 2/16 (LAT), D7 4/16 (DEU); najlepsza: 4/16.

| konfiguracja | ZL3b | IT2a | wynik TRAIN (10 próbek) | E2 mediana replik | udział warstw (A/B/C/D/E/F, średnio) |
|---|---|---|---|---|---|
| LAT · H21-q0.05-N256-p0.5 | 5 | 5 | 2 | 6270 | 0,76/8,6·10⁻³/0,05/0,02/0,15/0,02 |
| LAT · H21-q0.05-N64-p0.5 | 5 | 5 | 4 | 6144 | 0,77/8,6·10⁻³/0,05/0,02/0,15/8,0·10⁻³ |
| LAT · H21-q0.2-N64-p1 | 5 | 4 | 4 | 7584 | 0,65/7,5·10⁻³/0,17/0,04/0,13/0,01 |
| LAT · H42-q0.05-N256-p1 | 5 | 4 | 3 | 7252 | 0,73/8,4·10⁻³/0,05/0,04/0,14/0,03 |
| LAT · H42-q0.2-N256-p1 | 5 | 5 | 4 | 8885 | 0,64/7,3·10⁻³/0,17/0,03/0,12/0,03 |
| LAT · H21-q0.05-N256-p1 | 4 | 4 | 4 | 6060 | 0,73/8,3·10⁻³/0,05/0,04/0,14/0,03 |
| LAT · H21-q0.2-N256-p0.5 | 4 | 4 | 2 | 7692 | 0,67/7,6·10⁻³/0,17/0,02/0,13/0,01 |
| LAT · H21-q0.2-N256-p1 | 4 | 4 | 3 | 7172 | 0,64/7,4·10⁻³/0,17/0,04/0,12/0,03 |
| LAT · H21-q0.2-N64-p0.5 | 4 | 5 | 3 | 7954 | 0,67/7,5·10⁻³/0,17/0,02/0,13/6,8·10⁻³ |
| LAT · H32-q0.05-N64-p0.5 | 4 | 4 | 3 | 7892 | 0,77/8,4·10⁻³/0,05/0,02/0,15/7,8·10⁻³ |
| LAT · H32-q0.2-N256-p0.5 | 4 | 4 | 2 | 8942 | 0,66/7,2·10⁻³/0,17/0,02/0,13/0,01 |
| LAT · H32-q0.2-N256-p1 | 4 | 4 | 3 | 8134 | 0,63/7,4·10⁻³/0,17/0,04/0,12/0,03 |
| LAT · H32-q0.2-N64-p0.5 | 4 | 5 | 3 | 9348 | 0,67/7,3·10⁻³/0,17/0,02/0,13/6,8·10⁻³ |
| LAT · H42-q0.05-N64-p0.5 | 4 | 4 | 2 | 8040 | 0,77/8,4·10⁻³/0,05/0,02/0,15/7,7·10⁻³ |
| LAT · H42-q0.2-N64-p0.5 | 4 | 4 | 3 | 9444 | 0,67/7,5·10⁻³/0,17/0,02/0,13/7,0·10⁻³ |
| ITA · H21-q0.05-N256-p1 | 3 | 3 | 3 | 4768 | 0,73/0,01/0,05/0,05/0,10/0,06 |
| ITA · H21-q0.2-N256-p0.5 | 3 | 3 | 1 | 6578 | 0,69/0,01/0,17/0,02/0,09/0,02 |
| ITA · H21-q0.2-N256-p1 | 3 | 3 | 1 | 5838 | 0,64/0,01/0,17/0,05/0,08/0,05 |
| ITA · H32-q0.05-N256-p0.5 | 3 | 3 | 1 | 6500 | 0,78/0,01/0,05/0,03/0,10/0,03 |
| ITA · H32-q0.05-N256-p1 | 3 | 3 | 3 | 5726 | 0,73/0,01/0,05/0,05/0,10/0,06 |
| ITA · H32-q0.2-N64-p0.5 | 3 | 3 | 0 | 8049 | 0,69/0,01/0,17/0,02/0,09/0,01 |
| ITA · H42-q0.05-N256-p1 | 3 | 3 | 1 | 5969 | 0,73/0,01/0,05/0,05/0,10/0,06 |
| ITA · H42-q0.05-N64-p0.5 | 3 | 2 | 2 | 7090 | 0,79/0,02/0,05/0,03/0,10/0,01 |
| LAT · H21-q0.05-N64-p1 | 3 | 3 | 4 | 6072 | 0,74/8,3·10⁻³/0,05/0,04/0,14/0,02 |
| LAT · H32-q0.05-N256-p0.5 | 3 | 3 | 3 | 7600 | 0,76/8,5·10⁻³/0,05/0,02/0,15/0,02 |
| LAT · H32-q0.05-N256-p1 | 3 | 3 | 3 | 7028 | 0,73/8,4·10⁻³/0,05/0,04/0,14/0,03 |
| LAT · H32-q0.05-N64-p1 | 3 | 3 | 3 | 7600 | 0,74/8,4·10⁻³/0,05/0,04/0,14/0,02 |
| LAT · H42-q0.05-N256-p0.5 | 3 | 4 | 2 | 7800 | 0,76/8,6·10⁻³/0,05/0,02/0,15/0,02 |
| LAT · H42-q0.05-N64-p1 | 3 | 3 | 3 | 7752 | 0,74/8,3·10⁻³/0,05/0,04/0,14/0,02 |
| LAT · H42-q0.2-N256-p0.5 | 3 | 3 | 3 | 9222 | 0,66/7,4·10⁻³/0,17/0,02/0,13/0,01 |
| ITA · H21-q0.05-N256-p0.5 | 2 | 2 | 0 | 5168 | 0,78/0,02/0,05/0,03/0,10/0,03 |
| ITA · H21-q0.05-N64-p0.5 | 2 | 2 | 1 | 5256 | 0,79/0,02/0,05/0,03/0,11/0,01 |
| ITA · H21-q0.05-N64-p1 | 2 | 2 | 1 | 5018 | 0,76/0,02/0,05/0,05/0,10/0,03 |
| ITA · H21-q0.2-N64-p0.5 | 2 | 2 | 2 | 6900 | 0,69/0,01/0,17/0,02/0,09/0,01 |
| ITA · H21-q0.2-N64-p1 | 2 | 2 | 1 | 6490 | 0,66/0,01/0,17/0,05/0,09/0,02 |
| ITA · H32-q0.05-N64-p0.5 | 2 | 2 | 2 | 6741 | 0,79/0,02/0,05/0,03/0,10/0,01 |
| ITA · H32-q0.05-N64-p1 | 2 | 2 | 1 | 6348 | 0,76/0,02/0,05/0,05/0,10/0,03 |
| ITA · H32-q0.2-N256-p0.5 | 2 | 2 | 1 | 7555 | 0,69/0,01/0,17/0,02/0,09/0,02 |
| ITA · H32-q0.2-N64-p1 | 2 | 2 | 0 | 7425 | 0,66/0,01/0,17/0,05/0,09/0,02 |
| ITA · H42-q0.05-N256-p0.5 | 2 | 3 | 1 | 6796 | 0,78/0,02/0,05/0,03/0,10/0,03 |
| ITA · H42-q0.2-N256-p0.5 | 2 | 2 | 1 | 7824 | 0,68/0,01/0,17/0,02/0,09/0,02 |
| ITA · H42-q0.2-N256-p1 | 2 | 2 | 1 | 6727 | 0,64/0,01/0,17/0,05/0,08/0,05 |
| LAT · H32-q0.2-N64-p1 | 2 | 2 | 4 | 8612 | 0,65/7,2·10⁻³/0,17/0,03/0,13/0,01 |
| LAT · H42-q0.2-N64-p1 | 2 | 2 | 3 | 9346 | 0,65/7,1·10⁻³/0,17/0,03/0,13/0,01 |
| ITA · H32-q0.2-N256-p1 | 1 | 1 | 2 | 6496 | 0,64/0,01/0,17/0,05/0,08/0,05 |
| ITA · H42-q0.05-N64-p1 | 1 | 1 | 1 | 6644 | 0,76/0,02/0,05/0,05/0,10/0,03 |
| ITA · H42-q0.2-N64-p0.5 | 1 | 1 | 1 | 8278 | 0,69/0,01/0,17/0,02/0,09/0,01 |
| ITA · H42-q0.2-N64-p1 | 1 | 1 | 2 | 7651 | 0,66/0,01/0,17/0,05/0,09/0,02 |

Wybór na TRAIN (§4.2): LAT: LAT · H21-q0.05-N64-p0.5 → ZL3b 5/16, IT2a 5/16; ITA: ITA · H21-q0.05-N256-p1 → ZL3b 3/16, IT2a 3/16. Najlepsza z 48 na TEST (wynik optymistyczny): LAT · H21-q0.05-N64-p0.5 → ZL3b 5/16, IT2a 5/16.

DIPL-15-R (kody E i F losowe): ITA · H21-q0.05-N256-p1-R: ZL3b 2/16, IT2a 2/16; LAT · H21-q0.05-N64-p0.5-R: ZL3b 4/16, IT2a 4/16.

**Bramka Fazy 2 (§4.3) otwarta: nie**.

### Cechy — konfiguracja wybrana na TRAIN, LAT: LAT · H21-q0.05-N64-p0.5 (VMS ZL3b vs przedział 2,5–97,5% replik)

| cecha | VMS ZL3b | q2,5 | mediana | q97,5 | odtworzona |
|---|---|---|---|---|---|
| F1 średnia długość tokenu | 4,991 | 5,595 | 6,053 | 7,407 | nie |
| F2 odch. std. długości tokenu | 1,794 | 3,699 | 4,090 | 4,846 | nie |
| F3 h1 (entropia unigramów glifów) | 3,867 | 3,648 | 3,822 | 3,942 | tak |
| F4 h2 (entropia warunkowa glifu w słowie) | 2,068 | 2,787 | 3,074 | 3,287 | nie |
| F5 nachylenie Zipfa | −0,910 | −0,941 | −0,918 | −0,841 | tak |
| F6 TTR 10 000 tokenów | 0,284 | 0,532 | 0,556 | 0,690 | nie |
| F7 udział hapaksów | 0,684 | 0,851 | 0,868 | 0,882 | nie |
| F8 powtórzenia sąsiednie w wierszu | 0,009 | 7,0·10⁻⁵ | 9,4·10⁻⁴ | 0,002 | nie |
| F9 efekt początku wiersza (JSD) | 0,188 | 9,6·10⁻⁴ | 0,002 | 0,003 | nie |
| F10 efekt końca wiersza (JSD) | 0,077 | 7,9·10⁻⁴ | 0,002 | 0,003 | nie |
| F11 nadwyżkowa MI przez granicę słów w wierszu | 0,177 | 0,002 | 0,005 | 0,009 | nie |
| F12 F11 minus nadwyżkowa MI przez granicę wiersza (reset) | 0,183 | −0,015 | 5,0·10⁻⁴ | 0,016 | nie |
| F13 V Craméra sekcja × typ | 0,366 | 0,347 | 0,389 | 0,439 | tak |
| F14 V Craméra ręka × typ | 0,400 | 0,339 | 0,386 | 0,422 | tak |
| F15 gęstość wariantów (sąsiad Levenshtein = 1) | 1,000 | 0,965 | 0,985 | 1,000 | tak |
| F16 lokalne podobieństwo (kopiowanie) | −0,072 | −0,016 | −0,011 | −0,008 | nie |
| E1 liczba typów znaków EVA (opisowo) | 25 | 18,000 | 18,000 | 18,000 | nie |
| E2 liczba morfów MDL (opisowo) | 1306 | 5589,125 | 6144,000 | 7202,850 | nie |
| E3 entropia warunkowa znaku w słowie (= F4) (opisowo) | 2,068 | 2,787 | 3,074 | 3,287 | nie |
| E4 nachylenie Zipfa (= F5) (opisowo) | −0,910 | −0,941 | −0,918 | −0,841 | tak |
| E5 R² dopasowania Zipfa (opisowo) | 0,976 | 0,971 | 0,979 | 0,989 | tak |

### Cechy — konfiguracja wybrana na TRAIN, ITA: ITA · H21-q0.05-N256-p1 (VMS ZL3b vs przedział 2,5–97,5% replik)

| cecha | VMS ZL3b | q2,5 | mediana | q97,5 | odtworzona |
|---|---|---|---|---|---|
| F1 średnia długość tokenu | 4,991 | 4,899 | 5,101 | 5,463 | tak |
| F2 odch. std. długości tokenu | 1,794 | 3,451 | 3,670 | 4,055 | nie |
| F3 h1 (entropia unigramów glifów) | 3,867 | 3,699 | 3,823 | 3,913 | tak |
| F4 h2 (entropia warunkowa glifu w słowie) | 2,068 | 2,777 | 3,014 | 3,117 | nie |
| F5 nachylenie Zipfa | −0,910 | −1,060 | −1,005 | −0,965 | nie |
| F6 TTR 10 000 tokenów | 0,284 | 0,398 | 0,406 | 0,414 | nie |
| F7 udział hapaksów | 0,684 | 0,859 | 0,864 | 0,870 | nie |
| F8 powtórzenia sąsiednie w wierszu | 0,009 | 1,4·10⁻⁴ | 4,3·10⁻⁴ | 8,0·10⁻⁴ | nie |
| F9 efekt początku wiersza (JSD) | 0,188 | 0,001 | 0,002 | 0,003 | nie |
| F10 efekt końca wiersza (JSD) | 0,077 | 9,3·10⁻⁴ | 0,002 | 0,003 | nie |
| F11 nadwyżkowa MI przez granicę słów w wierszu | 0,177 | 0,016 | 0,026 | 0,037 | nie |
| F12 F11 minus nadwyżkowa MI przez granicę wiersza (reset) | 0,183 | −0,030 | −0,003 | 0,024 | nie |
| F13 V Craméra sekcja × typ | 0,366 | 0,198 | 0,211 | 0,221 | nie |
| F14 V Craméra ręka × typ | 0,400 | 0,200 | 0,209 | 0,219 | nie |
| F15 gęstość wariantów (sąsiad Levenshtein = 1) | 1,000 | 0,970 | 0,990 | 1,000 | tak |
| F16 lokalne podobieństwo (kopiowanie) | −0,072 | 0,001 | 0,004 | 0,006 | nie |
| E1 liczba typów znaków EVA (opisowo) | 25 | 18,000 | 18,000 | 18,000 | nie |
| E2 liczba morfów MDL (opisowo) | 1306 | 4654,100 | 4768,000 | 4887,450 | nie |
| E3 entropia warunkowa znaku w słowie (= F4) (opisowo) | 2,068 | 2,777 | 3,014 | 3,117 | nie |
| E4 nachylenie Zipfa (= F5) (opisowo) | −0,910 | −1,060 | −1,005 | −0,965 | nie |
| E5 R² dopasowania Zipfa (opisowo) | 0,976 | 0,971 | 0,976 | 0,982 | tak |

Liczba konfiguracji (z 48), w których cecha jest odtworzona na ZL3b: F1 1, F2 0, F3 48, F4 0, F5 19, F6 0, F7 0, F8 0, F9 0, F10 0, F11 0, F12 0, F13 21, F14 22, F15 31, F16 0.

VMS TEST (opisowo): ZL3b: E1 25, E2 1306, E3 2,068, E4 −0,910, E5 0,976; IT2a: E1 21, E2 1278, E3 2,080, E4 −0,896, E5 0,977.

## 3. Decyzja (R14 §6)

**Wniosek 2: „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Zastrzeżenie: generator, który odtwarza cechy statystyczne VMS, nie jest dowodem mechanizmu (R14). Faza 2 (kalibracja dekodera) zaplanowana: nie (bramka otwarta: nie).

### Prognozy zapisane przed obliczeniem a wyniki

| # | prognoza (R14 §7) | wynik (z JSON) | werdykt |
|---|---|---|---|
| 1 | najlepsza konfiguracja ≤ 6/16 cech na ZL3b (punktowo 4); bramka §4.3 nieotwarta | najlepsza: LAT · H21-q0.05-N64-p0.5 5/16; bramka otwarta: nie | trafna |
| 2 | nieodtworzone F1, F9, F10, F12, F13, F14 | liczba konfiguracji (z 48) odtwarzających: F1 1, F9 0, F10 0, F12 0, F13 21, F14 22; w konfiguracjach wybranych na TRAIN: F1 1, F9 0, F10 0, F12 0, F13 1, F14 1 | częściowo trafna |
| 3 | DIPL-15-R w granicach ±1 cechy od DIPL-15 | ITA · H21-q0.05-N256-p1: R 2 vs 3; LAT · H21-q0.05-N64-p0.5: R 4 vs 5 | trafna |
| 4 | E2 (morfy MDL) DIPL-15 poniżej VMS TEST; E1 w zakresie VMS | VMS ZL3b E2 = 1306; konfiguracji z q97,5 E2 < VMS: 0/48; E1 odtworzone: 0/48 | chybiona |
| 5 | K1 ≥ 13/16 dla 4 konfiguracji; K2, K3, K4 spełnione | K1 min 13; K2 max 8 (tak); K3 max 7 (tak); K4 tak | trafna |
| 6 | wniosek 2 | wniosek 2 | trafna |

