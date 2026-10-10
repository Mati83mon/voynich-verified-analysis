# Seria 9 (rejestracja R13) — podsumowanie liczbowe

Rejestracja `56890bd`, kod `b4df871`. Ostatnie uruchomienie etapów (przebiegi już policzone są czytane z cache): audit 14,7 s (HEAD `30159f0`), p1_cal 0,2 s (HEAD `30159f0`), p1_vms 0,8 s (HEAD `30159f0`), quire_train 393,9 s (HEAD `30159f0`), quire_test 316,5 s (HEAD `30159f0`), units_3a 0,1 s (HEAD `30159f0`), report 0,3 s (HEAD `68adbd2`). Suma czasów przebiegów zapisanych w cache (pierwsze obliczenie, CPU): A9 7447 s, m3 4714 s, p1 1709 s, u3a 26 s.

## A. Faza 0.5 — audyt domeny modeli języka

### (m1)–(m2) Entropia krzyżowa H i G prawdy

H = −log₂ P_LM / N [bit/symbol] na strumieniu G (kawałki 60 liter z separatorem); G prawdy = G niezaszyfrowanego tekstu (R12 §3.4). Litery = liczba liter tekstu.

| model | litery modelu | tekst | litery tekstu | H | G prawdy |
|---|---|---|---|---|---|
| LAT-P (Pliniusz, seria 8) | 52641 | GA (Gesta + Apicius, TEST R12) | 58890 | 3,590 | 0,432 |
| LAT-P (Pliniusz, seria 8) | 52641 | HM (odłożone: scholastyka/medycyna) | 43475 | 4,308 | −0,246 |
| LAT-P (Pliniusz, seria 8) | 52641 | HU (odłożone: komentarze łacińskie, kopie XV w.) | 43046 | 3,897 | 0,178 |
| LAT-D (łacina średniowieczna) | 259550 | GA (Gesta + Apicius, TEST R12) | 58890 | 3,511 | 0,525 |
| LAT-D (łacina średniowieczna) | 259550 | HM (odłożone: scholastyka/medycyna) | 43475 | 3,710 | 0,324 |
| LAT-D (łacina średniowieczna) | 259550 | HU (odłożone: komentarze łacińskie, kopie XV w.) | 43046 | 3,465 | 0,584 |
| LAT-DM (łacina medyczno-scholastyczna) | 89961 | GA (Gesta + Apicius, TEST R12) | 58890 | 3,788 | 0,263 |
| LAT-DM (łacina medyczno-scholastyczna) | 89961 | HM (odłożone: scholastyka/medycyna) | 43475 | 3,827 | 0,209 |
| LAT-DM (łacina medyczno-scholastyczna) | 89961 | HU (odłożone: komentarze łacińskie, kopie XV w.) | 43046 | 3,855 | 0,208 |
| ITA-V (Dante, seria 8) | 268869 | Paradiso (TEST R12) | 60587 | 2,939 | 1,135 |
| ITA-V (Dante, seria 8) | 268869 | IM (odłożone włoskie) | 24507 | 3,792 | 0,256 |
| ITA-D (włoski średniowieczny) | 43667 | Paradiso (TEST R12) | 60587 | 3,756 | 0,511 |
| ITA-D (włoski średniowieczny) | 43667 | IM (odłożone włoskie) | 24507 | 3,488 | 0,493 |
| DEU-0 (seria 8) | 884868 | DEU TEST R12 | 70560 | 3,068 | 1,063 |
| DEU-0 (seria 8) | 884868 | DM15 (odłożone XV w.) | 509427 | 3,145 | 0,994 |
| DEU-0-15 (XV w.) | 520260 | DEU TEST R12 | 70560 | 3,115 | 1,019 |
| DEU-0-15 (XV w.) | 520260 | DM15 (odłożone XV w.) | 509427 | 3,180 | 0,959 |
| HEB (seria 8) | 151695 | HEB TEST R12 | 50332 | 3,838 | 0,302 |
| ARA (seria 8) | 448380 | ARA TEST R12 | 56899 | 3,767 | 0,581 |

### (m3) Odzysk dekoderem VD (K4, K5 ziarno 1)

CER_TEST ≤ 0,20 = odzysk (kryterium (a) R12). G_TEST — G odszyfrowania; G prawdy TEST — G niezaszyfrowanego TEST pod tym samym modelem.

| szyfr | tekst | model | CER_TEST | odzysk | G_TEST | G prawdy TEST | tokeny TRAIN/TEST | morfy |
|---|---|---|---|---|---|---|---|---|
| K4 | DEU TEST R12 | DEU-0 (seria 8) | 0,809 | nie | 0,017 | 1,069 | 19136/15690 | 421 |
| K5 | DEU TEST R12 | DEU-0 (seria 8) | 0,831 | nie | −0,004 | 1,068 | 19136/15690 | 435 |
| K4 | DEU TEST R12 | DEU-0-15 (XV w.) | 0,907 | nie | −0,031 | 1,053 | 19136/15690 | 400 |
| K5 | DEU TEST R12 | DEU-0-15 (XV w.) | 0,827 | nie | 0,022 | 1,052 | 19136/15690 | 433 |
| K4 | Paradiso (TEST R12) | ITA-D (włoski średniowieczny) | 0,106 | tak | 0,258 | 0,510 | 19136/15690 | 382 |
| K5 | Paradiso (TEST R12) | ITA-D (włoski średniowieczny) | 0,048 | tak | 0,447 | 0,511 | 19136/15690 | 366 |
| K4 | Paradiso (TEST R12) | ITA-V (Dante, seria 8) | 0,069 | tak | 0,732 | 1,129 | 19136/15690 | 377 |
| K5 | Paradiso (TEST R12) | ITA-V (Dante, seria 8) | 0,016 | tak | 1,015 | 1,129 | 19136/15690 | 361 |
| K4 | GA (Gesta + Apicius, TEST R12) | LAT-D (łacina średniowieczna) | 0,059 | tak | 0,448 | 0,631 | 19136/15690 | 348 |
| K5 | GA (Gesta + Apicius, TEST R12) | LAT-D (łacina średniowieczna) | 0,026 | tak | 0,550 | 0,632 | 19136/15690 | 363 |
| K4 | HM (odłożone: scholastyka/medycyna) | LAT-D (łacina średniowieczna) | 0,916 | nie | 0,042 | 0,491 | 19136/9289 | 385 |
| K5 | HM (odłożone: scholastyka/medycyna) | LAT-D (łacina średniowieczna) | 0,877 | nie | 0,047 | 0,488 | 19136/9411 | 365 |
| K4 | HU (odłożone: komentarze łacińskie, kopie XV w.) | LAT-D (łacina średniowieczna) | 0,964 | nie | 0,051 | 0,614 | 19136/9082 | 430 |
| K5 | HU (odłożone: komentarze łacińskie, kopie XV w.) | LAT-D (łacina średniowieczna) | 0,039 | tak | 0,477 | 0,611 | 19136/9035 | 395 |
| K4 | GA (Gesta + Apicius, TEST R12) | LAT-DM (łacina medyczno-scholastyczna) | 0,846 | nie | 0,035 | 0,300 | 19136/15690 | 364 |
| K5 | GA (Gesta + Apicius, TEST R12) | LAT-DM (łacina medyczno-scholastyczna) | 0,842 | nie | 0,042 | 0,300 | 19136/15690 | 391 |
| K4 | HM (odłożone: scholastyka/medycyna) | LAT-DM (łacina medyczno-scholastyczna) | 0,816 | nie | −0,014 | 0,311 | 19136/9289 | 351 |
| K5 | HM (odłożone: scholastyka/medycyna) | LAT-DM (łacina medyczno-scholastyczna) | 0,868 | nie | −0,053 | 0,310 | 19136/9411 | 362 |
| K4 | HU (odłożone: komentarze łacińskie, kopie XV w.) | LAT-DM (łacina medyczno-scholastyczna) | 0,867 | nie | −0,001 | 0,154 | 19136/9082 | 372 |
| K5 | HU (odłożone: komentarze łacińskie, kopie XV w.) | LAT-DM (łacina medyczno-scholastyczna) | 0,811 | nie | −0,005 | 0,153 | 19136/9035 | 366 |
| K4 | GA (Gesta + Apicius, TEST R12) | LAT-P (Pliniusz, seria 8) | 0,070 | tak | 0,212 | 0,451 | 19136/15690 | 373 |
| K5 | GA (Gesta + Apicius, TEST R12) | LAT-P (Pliniusz, seria 8) | 0,034 | tak | 0,334 | 0,451 | 19136/15690 | 364 |
| K4 | HM (odłożone: scholastyka/medycyna) | LAT-P (Pliniusz, seria 8) | 0,863 | nie | −0,289 | 0,029 | 19136/9289 | 389 |
| K5 | HM (odłożone: scholastyka/medycyna) | LAT-P (Pliniusz, seria 8) | 0,867 | nie | −0,294 | 0,033 | 19136/9411 | 363 |
| K4 | HU (odłożone: komentarze łacińskie, kopie XV w.) | LAT-P (Pliniusz, seria 8) | 0,105 | tak | −0,033 | 0,216 | 19136/9082 | 365 |
| K5 | HU (odłożone: komentarze łacińskie, kopie XV w.) | LAT-P (Pliniusz, seria 8) | 0,064 | tak | 0,046 | 0,217 | 19136/9035 | 370 |

Najgorzej odzyskiwany tekst łaciński (średni CER z K4 i K5) przy każdym modelu: LAT-D: HM; LAT-DM: GA; LAT-P: HM.

### (m4) Pełna kalibracja R12 dla nowych modeli łaciny

Odniesienie — LAT-P (seria 8): τ = 0,071, max G zerowych = −0,056, min G udanych = 0,199.

| model | rodzina | CER_TEST (ziarna 1–5) | udane | G_TEST (ziarna 1–5) |
|---|---|---|---|---|
| LAT-D | K4 | 0,052, 0,063, 0,067, 0,052, 0,056 | 5/5 | 0,462, 0,446, 0,424, 0,478, 0,478 |
| LAT-D | K5 | 0,025, 0,023, 0,023, 0,030, 0,026 | 5/5 | 0,559, 0,554, 0,558, 0,542, 0,543 |
| LAT-DM | K4 | 0,868, 0,963, 0,859, 0,843, 0,851 | 0/5 | 0,041, 0,053, 4,3·10⁻⁴, 0,017, 0,057 |
| LAT-DM | K5 | 0,841, 0,843, 0,150, 0,846, 0,820 | 1/5 | 0,050, 5,7·10⁻⁴, 0,101, 0,024, 0,015 |

| model | (a) | min G udanych | max G zerowych | (b) | τ | zalicza | NAI-R / NAI-L (opisowo) |
|---|---|---|---|---|---|---|---|
| LAT-D | tak | 0,424 | 0,126 | tak | 0,275 | tak | 0,484 / 0,225 |
| LAT-DM | nie | 0,101 | 0,056 | tak | 0,078 | nie | 0,014 / 0,009 |

Przebiegi zerowe (G_TEST):

| model | przebieg zerowy | G_TEST |
|---|---|---|
| LAT-D | WL-K5-ITA (ziarno 1) | 0,126 |
| LAT-D | WL-K4-ITA (ziarno 1) | 0,112 |
| LAT-D | WL-K5-DEU (ziarno 1) | 0,022 |
| LAT-D | SCR-K4 (ziarno 1) | 0,020 |
| LAT-D | SCR-K5 (ziarno 1) | 0,020 |
| LAT-D | WL-K4-DEU (ziarno 1) | −0,010 |
| LAT-D | WL-K5-HEB (ziarno 1) | −0,043 |
| LAT-D | WL-K5-ARA (ziarno 1) | −0,154 |
| LAT-D | BANANA-V (ziarno 2) | −0,382 |
| LAT-D | NAT (ziarno 1) | −0,601 |
| LAT-D | BANANA-V (ziarno 1) | −0,681 |
| LAT-D | BANANA-V (ziarno 3) | −0,696 |
| LAT-DM | WL-K4-ITA (ziarno 1) | 0,056 |
| LAT-DM | WL-K5-ITA (ziarno 1) | 0,032 |
| LAT-DM | WL-K4-DEU (ziarno 1) | 8,1·10⁻⁴ |
| LAT-DM | WL-K5-DEU (ziarno 1) | −0,012 |
| LAT-DM | SCR-K4 (ziarno 1) | −0,025 |
| LAT-DM | SCR-K5 (ziarno 1) | −0,042 |
| LAT-DM | WL-K5-HEB (ziarno 1) | −0,046 |
| LAT-DM | WL-K5-ARA (ziarno 1) | −0,065 |
| LAT-DM | BANANA-V (ziarno 1) | −0,403 |
| LAT-DM | BANANA-V (ziarno 3) | −0,757 |
| LAT-DM | BANANA-V (ziarno 2) | −0,759 |
| LAT-DM | NAT (ziarno 1) | −0,785 |

Maksimum G_TEST przebiegów zerowych wszystkich modeli łaciny (strażnik A.3): 0,126.

### (m5) VMS z nowymi modelami łaciny

- **LAT-D:** G_TEST ZL3b = −0,030, −0,074, −0,056, −0,032, −0,052; IT2a = −0,049, −0,051, −0,040, −0,070, −0,025; V1 nie, V2 nie (zgodność 0,369), V3 nie, V4 nie, V5 —; strażnik: mediana ZL3b −0,052 vs 0,126 → nie; H-K3: nieliczony (V1–V5 lub strażnik niespełnione); kandydat: nie.
  Morfy VMS (ZL3b, IT2a): 1462–1487.
- LAT-DM: niezastosowany (kalibracja niezaliczona).

Czas jednego przebiegu VD: mediana 177 s (min 27, max 201).

## B. Plan 1 — szyfr polialfabetyczny (okresowość IC kolumn)

### Kalibracja (20 replik na szyfr i język; wykrycie = p < 0,01, 200 replik zerowych)

Liczba wykryć / 20. Wymagane: wariant C — C-VIG-{3, 7, 13, 26} ≥ 18/20 w każdym języku; wariant W — C-ALB-W ≥ 18/20 w każdym języku; C-MONO ≤ 1/20; 0 wykryć na przebiegach zerowych stałych. C-ALB-n, C-ALB-IRR i C-VIG-p-X — zasięg mocy (ślepe plamki), nie kryterium.

| szyfr | wariant | LAT | ITA | DEU | HEB | ARA |
|---|---|---|---|---|---|---|
| C-ALB-15 | C | 20 | 20 | 20 | 20 | 20 |
| C-ALB-5 | C | 20 | 20 | 20 | 20 | 20 |
| C-ALB-IRR | C | 0 | 0 | 1 | 0 | 0 |
| C-ALB-W | C | 20 | 20 | 20 | 20 | 20 |
| C-MONO | C | 0 | 0 | 0 | 0 | 0 |
| C-VIG-13-X | C | 20 | 20 | 15 | 20 | 20 |
| C-VIG-13 | C | 20 | 20 | 20 | 20 | 20 |
| C-VIG-26-X | C | 20 | 20 | 20 | 18 | 20 |
| C-VIG-26 | C | 20 | 20 | 20 | 20 | 20 |
| C-VIG-3-X | C | 20 | 0 | 20 | 7 | 0 |
| C-VIG-3 | C | 20 | 20 | 18 | 20 | 20 |
| C-VIG-7-X | C | 20 | 4 | 5 | 14 | 20 |
| C-VIG-7 | C | 20 | 20 | 20 | 20 | 20 |
| C-ALB-15 | W | 19 | 20 | 19 | 20 | 20 |
| C-ALB-5 | W | 20 | 20 | 20 | 20 | 20 |
| C-ALB-IRR | W | 1 | 0 | 0 | 1 | 0 |
| C-ALB-W | W | 20 | 20 | 20 | 20 | 20 |
| C-MONO | W | 0 | 2 | 0 | 0 | 0 |
| C-VIG-13 | W | 20 | 20 | 20 | 20 | 20 |
| C-VIG-26 | W | 20 | 20 | 20 | 20 | 20 |
| C-VIG-3 | W | 20 | 20 | 18 | 20 | 20 |
| C-VIG-7 | W | 20 | 20 | 20 | 20 | 20 |

| para (wariant, jednostki) | moc | fałszywie dodatnie C-MONO | wykrycia na zerowych stałych | zalicza |
|---|---|---|---|---|
| C|U1 | tak | tak | 1 | nie |
| C|U2 | tak | tak | 1 | nie |
| W|U1 | tak | nie | 0 | nie |
| W|U2 | tak | nie | 0 | nie |

p-wartości przebiegów zerowych stałych (wariant|jednostki):

| tekst | C|U1 | C|U2 | W|U1 | W|U2 |
|---|---|---|---|---|
| BANANA-V-1 | 0,49751 | 0,77114 | 0,71144 | 0,83582 |
| BANANA-V-2 | 0,80100 | 0,95522 | 0,92537 | 0,89552 |
| BANANA-V-3 | 0,36816 | 0,66169 | 0,59204 | 0,16915 |
| NAI-R | 0,04975 | 0,30348 | 0,89552 | 0,99502 |
| NAI-L | 0,00995 | 0,00498 | 0,83085 | 1,00000 |
| K4-LAT | 0,76617 | 0,13930 | 0,18905 | 0,70647 |
| K4-ITA | 0,86070 | 0,40796 | 0,89552 | 0,97512 |

Znormalizowane IC F = IC·A (mediana 20 replik, wariant C nie wpływa na F): C-ALB-W: ARA 1,008, DEU 1,002, HEB 1,001, ITA 1,003, LAT 1,001; C-MONO: ARA 2,666, DEU 1,624, HEB 1,516, ITA 1,518, LAT 1,630; C-VIG-7: ARA 1,294, DEU 1,076, HEB 1,070, ITA 1,111, LAT 1,085.

Pary zaliczone: żadna.

### VMS

Test nie zastosowany do VMS (żadna para nie zaliczyła kalibracji).

Opis VMS TEST (bez p-wartości dla par niezaliczonych):

| tekst | A | N | F | D (C) / p* | D (W) / p* | TTR | udział 20 typów | Kasiski max (p) |
|---|---|---|---|---|---|---|---|---|
| ZL3b|U1 | 25 | 78316 | 1,912 | 1,0045 / 30 | 1,0491 / 27 | 0,259 | 0,207 | 1,031 (6) |
| ZL3b|U2 | 31 | 70049 | 2,493 | 1,0050 / 28 | 1,0456 / 28 | 0,259 | 0,207 | 1,016 (7) |
| IT2a|U1 | 21 | 78608 | 1,608 | 1,0054 / 30 | 1,0493 / 27 | 0,264 | 0,204 | 1,018 (7) |
| IT2a|U2 | 27 | 70297 | 2,176 | 1,0057 / 30 | 1,0472 / 28 | 0,264 | 0,204 | 1,031 (6) |

## C. Plan 5 — podział po składkach

Składki TRAIN: N, I, D, J, C, S, O, Q, E, G, B, H, A, F, M; TEST: T; udział tokenów TRAIN 0,689 (`data/split/quire_split.json`). Etap TRAIN: N, I, D, J, C, S, O, Q, E, G, B, H, A, F, M (ten sam podział).

| hipoteza | seria 1 (podział po foliach) | podział po składkach | replikacja | w centrum |
|---|---|---|---|---|
| H1a | niedodatnia | dodatnia | nie | tak |
| H1b | dodatnia | dodatnia | tak | tak |
| H1c | dodatnia | dodatnia | tak | tak |
| H4 | dodatnia | dodatnia | tak | tak |
| H5a | niedodatnia | niedodatnia | tak | nie |
| H5b-d | niedodatnia | niedodatnia | tak | nie |
| H5b-s | dodatnia | dodatnia | tak | nie |
| H5b-o | niedodatnia | niedodatnia | tak | nie |
| H5b-q | niedodatnia | niedodatnia | tak | nie |
| H6 | niedodatnia | niedodatnia | tak | nie |
| H7 | niedodatnia | niedodatnia | tak | nie |
| H8 | niedodatnia | niedodatnia | tak | nie |
| H3-first | dodatnia | dodatnia | tak | nie |
| H3-last | dodatnia | dodatnia | tak | nie |
| H11 | dodatnia | nieobliczalna (R13 D3) | — | tak |
| H12a | dodatnia | niedodatnia | nie | tak |
| H12b | dodatnia | dodatnia | tak | tak |
| H9 | dodatnia | dodatnia | tak | nie |

Wielkości efektów hipotez w centrum (seria 1 → podział po składkach):

| hipoteza | seria 1 | składki |
|---|---|---|
| H1a | E = 4,991; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna nie | E = 11,674; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak |
| H1b | E = 12,358; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak | E = 39,008; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak |
| H1c | E = 10,312; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak | E = 9,406; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak |
| H4 | R = −0,052, R_ci = [−0,145; 0,074]; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak | R = −0,010, R_ci = [−0,126; 0,116]; p_Holm = 0,0006; kryterium efektu tak, kontrola ujemna tak |
| H12a | dLL = 0,364, dLL_ci = [0,300; 0,440]; p_Holm = 0,0080; kryterium efektu tak, kontrola ujemna tak | dLL = 0,372, dLL_ci = [0,272; 0,470]; p_Holm = 0,0080; kryterium efektu tak, kontrola ujemna nie |
| H12b | dLL = 0,256, dLL_ci = [0,188; 0,334]; p_Holm = 0,0080; kryterium efektu tak, kontrola ujemna tak | dLL = 0,286, dLL_ci = [0,205; 0,368]; p_Holm = 0,0080; kryterium efektu tak, kontrola ujemna tak |
| H11 | accuracy = 0,638, random_mean = 0,374; p_Holm = 0,0080; kryterium efektu tak, kontrola ujemna tak | nieobliczalna |

Hipotezy w centrum: replikacja 4/6 porównywalnych; nieobliczalne: H11.

Nieobliczalne na tym podziale (R13 D3): H11 — fewer than two sections available for hand=None.

H10 (prawa Stalneckera) — specyficzne dla VMS: GL13: seria 1 tak, składki tak; GL32: seria 1 tak, składki tak; GL54: seria 1 tak, składki tak; GL57: seria 1 tak, składki tak; GL85: seria 1 tak, składki tak.

H2 (efekt niewyjaśniony przez opublikowany Naibbe): H1a: seria 1 nie, składki tak; H1b: seria 1 tak, składki tak; H1c: seria 1 tak, składki tak.

## D. Plan 3 — inne jednostki niż glif EVA (etap 3a, bramka)

Liczba morfów MDL (|U| + |P| + |S|) na TRAIN; bramka: VMS (ZL3b i IT2a) ≤ 1,2 × maksimum szyfrogramów.

| inwentarz | K4-LAT | K4-ITA | K5-LAT | K5-ITA | K5-ARA | max szyfrów | limit | VMS ZL3b | VMS IT2a | VMS / max | otwiera 3b |
|---|---|---|---|---|---|---|---|---|---|---|---|
| U1 | 377 | 367 | 363 | 373 | 601 | 601 | 721,2 | 1494 | 1472 | 2,486 / 2,449 | nie |
| U2 | 359 | 378 | 366 | 395 | 611 | 611 | 733,2 | 1491 | 1449 | 2,440 / 2,372 | nie |
| U3 | 359 | 384 | 368 | 385 | 636 | 636 | 763,2 | 1474 | 1472 | 2,318 / 2,314 | nie |

| tekst | inwentarz | tokeny | typy | jednostek | U | P | S | udział typów dzielonych |
|---|---|---|---|---|---|---|---|---|
| K4-ITA | U1 | 19136 | 4216 | 19 | 94 | 152 | 121 | 0,978 |
| K4-ITA | U2 | 19136 | 4216 | 23 | 102 | 157 | 119 | 0,976 |
| K4-ITA | U3 | 19136 | 4216 | 30 | 100 | 160 | 124 | 0,976 |
| K4-LAT | U1 | 19136 | 4153 | 20 | 92 | 167 | 118 | 0,978 |
| K4-LAT | U2 | 19136 | 4153 | 23 | 92 | 147 | 120 | 0,978 |
| K4-LAT | U3 | 19136 | 4153 | 30 | 93 | 142 | 124 | 0,978 |
| K5-ARA | U1 | 19136 | 5539 | 20 | 175 | 217 | 209 | 0,968 |
| K5-ARA | U2 | 19136 | 5539 | 26 | 183 | 218 | 210 | 0,967 |
| K5-ARA | U3 | 19136 | 5539 | 33 | 186 | 242 | 208 | 0,966 |
| K5-ITA | U1 | 19136 | 4193 | 20 | 116 | 130 | 127 | 0,972 |
| K5-ITA | U2 | 19136 | 4193 | 24 | 120 | 147 | 128 | 0,971 |
| K5-ITA | U3 | 19136 | 4193 | 31 | 128 | 133 | 124 | 0,969 |
| K5-LAT | U1 | 19136 | 4163 | 20 | 114 | 125 | 124 | 0,973 |
| K5-LAT | U2 | 19136 | 4163 | 24 | 113 | 129 | 124 | 0,973 |
| K5-LAT | U3 | 19136 | 4163 | 31 | 119 | 124 | 125 | 0,971 |
| VMS-IT2a | U1 | 18891 | 4706 | 21 | 142 | 706 | 624 | 0,970 |
| VMS-IT2a | U2 | 18891 | 4706 | 27 | 137 | 763 | 549 | 0,971 |
| VMS-IT2a | U3 | 18891 | 4706 | 34 | 140 | 727 | 605 | 0,970 |
| VMS-ZL3b | U1 | 19136 | 4663 | 24 | 158 | 710 | 626 | 0,966 |
| VMS-ZL3b | U2 | 19136 | 4663 | 30 | 150 | 763 | 578 | 0,968 |
| VMS-ZL3b | U3 | 19136 | 4663 | 37 | 152 | 724 | 598 | 0,967 |

**Bramka otwarta dla: żadnego inwentarza** — etap 3b nieuruchamiany.

## E. Decyzja serii 9 (reguła R13 §E)

**Wniosek 2: „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Metody zastosowane do VMS (audyt LM i plan 1 — po zaliczonej kalibracji; plan 5 bez etapu kalibracji, liczony osobno wg §E): LM audit (m5): LAT-D; plan 5: series-1 pipeline on the quire split. Żaden kandydat nie spełnił kryteriów V (A.3 ze strażnikiem); 3b i dekoder polialfabetyczny nieuruchamiane (bramka 3a / brak dodatniej H-P).

### Prognozy zapisane przed obliczeniem a wyniki

| # | prognoza (R13) | wynik (z JSON) | werdykt |
|---|---|---|---|
| 1 | (m1) LAT-D i LAT-DM: H niższa niż LAT-P na HM i HU o ≥ 0,2 bit; na GA LAT-D ≤ LAT-P | LAT-D HM: ΔH = 0,598; LAT-D HU: ΔH = 0,432; LAT-DM HM: ΔH = 0,481; LAT-DM HU: ΔH = 0,042; GA: LAT-D 3,511 vs LAT-P 3,590 | częściowo trafna |
| 2 | (m3) dla każdego modelu najgorzej odzyskiwany jest HM | LAT-P: HM, LAT-D: HM, LAT-DM: GA | częściowo trafna |
| 3 | (m4) LAT-D zalicza kalibrację; LAT-DM niepewne | LAT-D: tak (τ = 0,275); LAT-DM: nie | trafna (LAT-D); LAT-DM bez prognozy rozstrzygającej |
| 4 | (m5) V1 niespełnione dla każdego nowego modelu; wniosek 2 bez zmian | LAT-D: V1 nie | trafna |
| 5 | ITA: ITA-D niższa H na IM, ITA-V niższa na Paradiso; DEU-0-15: |ΔH| < 0,1 | IM: ITA-D 3,488 vs ITA-V 3,792; Paradiso: ITA-V 2,939 vs ITA-D 3,756; DEU |ΔH|: DEU-T 0,047, DM15 0,034 | trafna |
| 6 | (D2 v) wariant W nie zaliczy kalibracji (C-ALB-W w ARA: okres 41 > 30) | C-ALB-W (W): ARA 20/20, DEU 20/20, HEB 20/20, ITA 20/20, LAT 20/20; pary W zaliczone: nie (powód: C-MONO w W: ARA 0/20, DEU 0/20, HEB 0/20, ITA 2/20, LAT 0/20) | chybiona |
| 7 | (B.3) H-P niedodatnia w obu wariantach; dekoder nieuruchamiany | zastosowany do VMS: nie; H-P dodatnia: nie; pary zaliczone: żadna | trafna |
| 8 | (B.3) F VMS w zakresie tekstów jawnych/C-MONO, wyraźnie powyżej szyfrów polialfabetycznych | F VMS (U1): ZL3b|U1 1,912, IT2a|U1 1,608; C-MONO (5 języków, 100 replik) 1,516–2,666; C-VIG-p (5 języków) 1,008–1,867 | częściowo trafna (w zakresie C-MONO, ale nie powyżej wszystkich C-VIG) |
| 9 | (C.3) H1b, H1c, H12b replikują (dodatnie) | H1b: dodatnia, H1c: dodatnia, H12b: dodatnia | trafna |
| 10 | (C.3) H11 słabsza trafność, możliwa zmiana na niedodatnią | nieobliczalna: TEST podziału po składkach ma mniej niż dwie sekcje (R13 D3) | nierozstrzygalna |
| 11 | (C.3) H1a, H4, H12a — te same kategorie co w serii 1 | H1a: zmiana, H4: replikuje, H12a: zmiana | częściowo trafna |
| 12 | (D.3) bramka 3a nieotwarta dla żadnego inwentarza (VMS > 1200 morfów); 3b nieuruchomiony | U1: VMS 1494/1472, limit 721,2; U2: VMS 1491/1449, limit 733,2; U3: VMS 1474/1472, limit 763,2 | trafna |
| 13 | (E) wniosek 2 | wniosek 2 | trafna |

### Mapa warunków „Astra”

| warunek | Enigma MVUEH | ADFGVX 1918 | VMS po serii 9 |
|---|---|---|---|
| mechanizm znany (skończona przestrzeń kluczy, symulator) | tak (Enigma) | tak (ADFGVX) | nie: Naibbe (VD) — z nowym modelem LAT-D V1 nie; polialfabet okresowy (p ≤ 30): H-P dodatnia nie; inne jednostki: bramka 3a nieotwarta dla żadnego inwentarza |
| crib w znanym miejscu | ROSENOW ROSENOW | klucz z akt | nie: seria 9 nie dodała cribów (H-K1 odrzucona, H-K2 0/20 w serii 8) |
| weryfikator niezależny | jednoznaczny tekst niemiecki | dziennik HMS Canterbury | nie: brak zapisu zewnętrznego; H-K3 nieliczony |
| język tekstu jawnego znany | niemiecki | niemiecki | nie: model łaciny średniowiecznej (LAT-D) nie zmienił wyniku; tekst medyczno-scholastyczny HM nieodzyskiwany przez VD przy żadnym modelu (ślepa plamka) |
| metadane (data, nadawca, sieć) | tak | tak | częściowo: datowanie pergaminu, proweniencja, składki — bez treści |

