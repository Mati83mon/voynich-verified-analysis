# Przegląd własny przed rejestracją R22 (seria 18, 2026-12-19)

Seria 18 rozszerza turniej serii 17 o trzy kierunki zapisane w `CONCLUSIONS_S17.md` §7:
- cechę F18, która rozdziela przestawienie od homofonii;
- dwie rodziny złożone;
- trzy rodziny z regułą lokalnego podobieństwa.

Lista kontrolna wynika z błędów serii 14–17. Każdy punkt ma wynik sprawdzenia wykonanego **przed** rejestracją. Żadne
sprawdzenie nie liczyło cech VMS, a F18 nie była liczona na VMS nigdy.

| nr | sprawdzenie (skąd) | wynik | skutek dla R22 |
|---|---|---|---|
| S1 | dane wejściowe sprawdzone na danych (ES14-1) | pule tekstów jawnych serii 17 policzone obecnym kodem są identyczne z `results/series17/check.json` (opis pul i wspólne 8-gramy) | etap `check` serii 18 przerywa, gdy pule różnią się od serii 17 |
| S2 | rozłączność puli replik i celów (I1 S17) | bez zmian względem serii 17 (te same pule) | — |
| S3 | rozdzielczość kontroli policzona przed rejestracją (I1 S14) | C1: 16 rodzin × 10 = 160 celów; C2: 6 typów × 25 = 150. Próg C2 ≤ 0,05 oznacza ≤ 7/150 (CP 95% przy 7/150: 0,019–0,094); próg błędnych zwycięzców C1 ≤ 0,05 oznacza ≤ 8/160 | progi bez zmian, liczby w R22 §5 |
| S4 | pilot progu adekwatności z nowymi rodzinami (I4 S16) | `docs/s18_proposal/pilot.py` → `pilot.json`; 12 konfiguracji (7 z pilotu s17 i po jednej z każdej nowej rodziny), 40 replik i 8 celów na konfigurację. H18 (16 cech): ≥ 12 w 94,8% celów; W18 (12 cech): ≥ 8 w 95,8% | progi H18 ≥ 12/16, W18 ≥ 8/12 (reguła z R21: największy próg spełniony przez ≥ 90% celów) |
| S5 | wybór F18 w pilocie, na celach niewidzianych w serii 17 (C2 S17) | **Pierwsze podejście nie zadziałało.** (a) Kandydat lag3 (MI wewnątrz tokenu na odstępie 3) jest nieokreślony dla M4 z jedną liczbą na literę (tokeny ≤ 2 jednostki); odrzucony przed porównaniem. (b) Pierwszy przebieg pilotu (ziarna PILOT18, `pilot_run1.json`; liczony wcześniejszą wersją kodu — przed wydzieleniem reguł S1–S3 do funkcji — więc zachowany jako zapis, nie do odtworzenia bieżącym kodem bez zmian): kandydaci fin i ini (entropia końcowej / początkowej jednostki minus entropia wszystkich) dali wynik 1,0 — każdy cel TRANS leżał w zakresie replik jakiejś konfiguracji R2 i R1, bo losowy klucz zmienia entropie jednostek. (c) Dodałem lag2: MI jednostek odległych o 2 w ciągu wiersza minus bazowa permutacyjna. Przy inwentarzu ciągów serii 16 (jednostki i bigramy jednostek) takie dwie jednostki zawsze pochodzą z różnych liter, więc szyfr mieszający kolejność liter daje ~0 przy każdym kluczu. Drugi przebieg (nowe ziarna PILOT18B): lag2 TRANS 0,000–0,022, R2 0,025–0,177, R1 0,049–0,407; 0/25 celów TRANS w zakresie R1 lub R2 | F18 = lag2. Najmniejszy odstęp jest między TRANS (łacina, maks. 0,022) a R2 HEB (min. 0,025). F18 nie oddziela Vigenère'a (0,057–0,089); to robi F17. Żeby sprawdzić, czy F18 nie jest dopasowana do jednego typu, C2 dostaje dwa typy niewidziane w pilocie: AUTO (autokey) i TRANSH (przestawienie kolumnowe szerokości 11 + homofonia) |
| S6 | przegląd generacji wszystkich nowych konfiguracji na obu pulach (D1 S17) | 160 konfiguracji × (próbka TRAIN i TEST z puli REP, para C1 z puli TGT) oraz AUTO i TRANSH: 322 zadania, 0 błędów, w obu przebiegach pilotu; najwolniejsze S1 DEU h = 6 (do 13,5 s na parę próbek) | bez zmian w generatorach |
| S7 | deterministyczność plików wynikowych (I6 S16) | runner serii 18 to kopia runnera serii 17 bez czasów w plikach wynikowych | — |
| S8 | zgodność reguł rejestracji i kodu (I1 S16) | 12 testów w `tests/test_series18.py`: rozmiary siatki, złożoność, wybór najbliższego wariantu (S1, λ = 1 zawsze najbliższy), ponowne użycie homofonu (S2), częstość pustych słów (S3), odszyfrowanie autokey, permutacja kolumnowa, F18 ≈ 0 dla liter pomieszanych i > 0 dla zależnych, profile i progi, zgodność starych rodzin z cache serii 17 | testy w commicie kodu |
| S9 | wpływ nowego kodu na wyniki serii 16–17 | `methods/s16_mechanisms.py`, `methods/s17_*.py` bez zmian; nowe rodziny są w `methods/s18_mechanisms.py`, stare są delegowane. Pierwsza replika TEST konfiguracji M7, R4, M3 DEU SLOT L = 1 i M6 policzona przez moduł serii 18 z ziarnem serii 17 daje cechy identyczne z cache serii 17 | wyniki serii 16–17 bez zmian |
| S10 | **ryzyko: projekt nowych rodzin po obejrzeniu cech VMS** (nowe) | Rodziny S1–S3 i X1–X2 projektowałem, znając wynik serii 17: VMS poza zakresem replik w F16, F2, F4, F8 i F12. Zbiór VMS TEST nie jest więc „czysty” dla nowych rodzin | R22 §5: wynik ZGODNY Z PROFILEM dla nowej rodziny dostaje dopisek „wymaga niezależnego potwierdzenia”. Wynik negatywny (żadna, mimo projektu pod VMS) jest mocniejszy niż w serii 17 |
| S11 | ryzyko pomyłek między rodziną złożoną a jej składnikami (nowe) | X1 vs M2/R2, X2 vs R1/R2/M3, S1 vs M3, S2 vs R2, S3 vs M3/M7 — więcej rodzin to mniejsze przewagi ℓ i możliwe błędne zwycięstwa w C1. Pilot tego nie mierzy (potrzebny pełny turniej) | ryzyko zapisane; decyduje zarejestrowana kalibracja |
| S12 | koszt obliczeń | seria 17: 14 180 s CPU na 326 konfiguracji; nowe rodziny generują się wolniej (S1 DEU) — szacunek 25 000–32 000 s CPU, 3,5–4,5 h na 2 rdzeniach | wykonalne w środowisku; bez skracania siatki |
| S13 | liczby we wnioskach (I4 S17: twierdzenie o F17 napisane przed sprawdzeniem) | — | przed commitem wniosków `tools/s18_check_conclusions.py` sprawdza każde twierdzenie liczbowe z wniosków na plikach JSON (asercje) |

Pilot, kod generatorów i F18 powstały przed rejestracją. Do repozytorium wchodzą tak:
- w commicie rejestracji: `pilot.py`, `pilot.json`, `pilot_run1.json` i ten przegląd;
- moduły `methods/s18_*.py`, turniej, runner i testy — w commicie kodu, po rejestracji.
