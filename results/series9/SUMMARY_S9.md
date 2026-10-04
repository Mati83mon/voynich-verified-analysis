# Seria 9 (rejestracja R13) — podsumowanie liczbowe

## A. Faza 0.5 — audyt domeny modeli języka

### (m1)–(m2) Entropia krzyżowa H i G prawdy

H = −log₂ P_LM / N [bit/symbol] na strumieniu G (kawałki 60 liter z separatorem); G prawdy = G niezaszyfrowanego tekstu (R12 §3.4). Litery = liczba liter tekstu.

| model | litery modelu | tekst | litery tekstu | H | G prawdy |
|---|---|---|---|---|---|
| LAT-P (Pliniusz, seria 8) | 52641 | GA (Gesta + Apicius, TEST R12) | 58890 | 3,590 | 0,432 |
| LAT-P (Pliniusz, seria 8) | 52641 | HM (odłożone: scholastyka/medycyna) | 43475 | 4,308 | −0,246 |
| LAT-P (Pliniusz, seria 8) | 52641 | HU (odłożone: łacina literacka XV w.) | 43046 | 3,897 | 0,178 |
| LAT-D (łacina średniowieczna) | 259550 | GA (Gesta + Apicius, TEST R12) | 58890 | 3,511 | 0,525 |
| LAT-D (łacina średniowieczna) | 259550 | HM (odłożone: scholastyka/medycyna) | 43475 | 3,710 | 0,324 |
| LAT-D (łacina średniowieczna) | 259550 | HU (odłożone: łacina literacka XV w.) | 43046 | 3,465 | 0,584 |
| LAT-DM (łacina medyczno-scholastyczna) | 89961 | GA (Gesta + Apicius, TEST R12) | 58890 | 3,788 | 0,263 |
| LAT-DM (łacina medyczno-scholastyczna) | 89961 | HM (odłożone: scholastyka/medycyna) | 43475 | 3,827 | 0,209 |
| LAT-DM (łacina medyczno-scholastyczna) | 89961 | HU (odłożone: łacina literacka XV w.) | 43046 | 3,855 | 0,208 |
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
| K4 | HU (odłożone: łacina literacka XV w.) | LAT-D (łacina średniowieczna) | 0,964 | nie | 0,051 | 0,614 | 19136/9082 | 430 |
| K5 | HU (odłożone: łacina literacka XV w.) | LAT-D (łacina średniowieczna) | 0,039 | tak | 0,477 | 0,611 | 19136/9035 | 395 |
| K4 | GA (Gesta + Apicius, TEST R12) | LAT-DM (łacina medyczno-scholastyczna) | 0,846 | nie | 0,035 | 0,300 | 19136/15690 | 364 |
| K5 | GA (Gesta + Apicius, TEST R12) | LAT-DM (łacina medyczno-scholastyczna) | 0,842 | nie | 0,042 | 0,300 | 19136/15690 | 391 |
| K4 | HM (odłożone: scholastyka/medycyna) | LAT-DM (łacina medyczno-scholastyczna) | 0,816 | nie | −0,014 | 0,311 | 19136/9289 | 351 |
| K5 | HM (odłożone: scholastyka/medycyna) | LAT-DM (łacina medyczno-scholastyczna) | 0,868 | nie | −0,053 | 0,310 | 19136/9411 | 362 |
| K4 | HU (odłożone: łacina literacka XV w.) | LAT-DM (łacina medyczno-scholastyczna) | 0,867 | nie | −0,001 | 0,154 | 19136/9082 | 372 |
| K5 | HU (odłożone: łacina literacka XV w.) | LAT-DM (łacina medyczno-scholastyczna) | 0,811 | nie | −0,005 | 0,153 | 19136/9035 | 366 |
| K4 | GA (Gesta + Apicius, TEST R12) | LAT-P (Pliniusz, seria 8) | 0,070 | tak | 0,212 | 0,451 | 19136/15690 | 373 |
| K5 | GA (Gesta + Apicius, TEST R12) | LAT-P (Pliniusz, seria 8) | 0,034 | tak | 0,334 | 0,451 | 19136/15690 | 364 |
| K4 | HM (odłożone: scholastyka/medycyna) | LAT-P (Pliniusz, seria 8) | 0,863 | nie | −0,289 | 0,029 | 19136/9289 | 389 |
| K5 | HM (odłożone: scholastyka/medycyna) | LAT-P (Pliniusz, seria 8) | 0,867 | nie | −0,294 | 0,033 | 19136/9411 | 363 |
| K4 | HU (odłożone: łacina literacka XV w.) | LAT-P (Pliniusz, seria 8) | 0,105 | tak | −0,033 | 0,216 | 19136/9082 | 365 |
| K5 | HU (odłożone: łacina literacka XV w.) | LAT-P (Pliniusz, seria 8) | 0,064 | tak | 0,046 | 0,217 | 19136/9035 | 370 |

Najgorzej odzyskiwany tekst łaciński (średni CER z K4 i K5) przy każdym modelu: LAT-P: HM; LAT-D: HM; LAT-DM: GA.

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

