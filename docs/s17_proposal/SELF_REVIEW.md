# Przegląd własny przed rejestracją R21 (seria 17, 2026-12-18)

Seria 17 powtarza turniej serii 16 z poprawionym projektem replik. Lista kontrolna wynika z błędów serii 14–16. Każdy
punkt ma wynik sprawdzenia wykonanego **przed** rejestracją. Żadne sprawdzenie nie liczyło cech VMS.

| nr | sprawdzenie (skąd) | wynik | skutek dla R21 |
|---|---|---|---|
| S1 | dane wejściowe sprawdzone na danych, nie z nazwy (ES14-1) | pule dokumentów: LAT 32 dokumenty, ITA 11, DEU 52, HEB 94, ARA 18 (`methods/s17_plaintext.py`, `describe`) | rozmiary w R21 §2 |
| S2 | brak wspólnego tekstu między pulą replik a pulą celów (nowe) | **pierwszy podział dał w HEB 1688 wspólnych 8-gramów słów** (kopie tych samych tekstów biblijnych w różnych rękopisach) | dokumenty mające ≥ 20 wspólnych 8-gramów łączone w grupy i przydzielane razem; po zmianie wspólnych 8-gramów: LAT 0, ITA 0, DEU 0, HEB 16, ARA 2 |
| S3 | rozdzielczość kontroli policzona przed rejestracją (I1 S14) | C1 110 celów, C2 100; próg C2 ≤ 5/100 (CP górna przy 5/100 = 0,113) | bez zmian względem R20 |
| S4 | pilot progu adekwatności przed rejestracją (I4 S16) | `docs/s17_proposal/pilot.py` → `pilot.json`; 7 konfiguracji, 40 replik, 8 celów na konfigurację. Profil H17 (15 cech): z pulami s17 adekwatność ≥ 12 w 93% celów, ze źródłami serii 16 tylko w 45% | próg H17 ≥ 12/15, W17 ≥ 8/11 (największy próg z udziałem ≥ 0,9 w pilocie) |
| S5 | kontrola pomyłki Vigenère → homofonia (C2 S16) | F17 (okresowość ciągu jednostek): repliki R2 LAT 0,013–0,043, R1 LAT 0,013–0,076, cele VIG 0,217–0,531 | F17 w obu profilach |
| S6 | pilot każdej rodziny na skrajnych parametrach (I2/I3 S16) | 326 konfiguracji przeszło w serii 16 (maks. 134 s na konfigurację, M7 z limitem D2); z pulami s17 najcięższe konfiguracje (M3 DEU a = 0, h = 3, SLOT; M1 DEU SYL h = 3; M5 ARA P = 24, h = 4) generują próbkę TRAIN w ≤ 2,1 s | bez zmian w generatorach |
| S7 | deterministyczność plików wynikowych (I6 S16) | `reps.json` bez czasów; czasy tylko w logach i plikach cache | zapisane w kodzie i w teście |
| S8 | zgodność reguł rejestracji i kodu (I1 S16) | testy jednostkowe pul (rozłączność, grupy razem), F17 (ciąg okresowy → wysokie F17), progów | testy w `tests/test_series17.py` |
| S9 | wpływ zmian kodu serii 16 na jej wyniki | do `methods/s16_mechanisms.py` dodałem źródła s17 i jawny parametr źródła w `pseudo_pair`/`c2_pair`; cele C1_M4_3 i C2_VIG_7 serii 16 policzone nowym kodem są identyczne z zacommitowanymi | wyniki serii 16 bez zmian |
| S10 | ryzyko, którego pilot nie obejmuje | szersze rozrzuty replik mogą zwiększyć liczbę fałszywych zwycięzców w C2 i zmniejszyć przewagi ℓ w C1; tego nie da się sprawdzić bez pełnego turnieju | ryzyko zapisane; decyduje zarejestrowana kalibracja |

Pilot, kod pul i F17 powstały przed rejestracją. Do repozytorium wchodzą tak:
- `pilot.py` i `pilot.json` w commicie rejestracji;
- moduły `methods/s17_*.py` w commicie kodu, po rejestracji.
