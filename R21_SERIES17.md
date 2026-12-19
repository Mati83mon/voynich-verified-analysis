# Rejestracja R21 — seria 17: turniej mechanizmów zapisu z pulami tekstów jawnych

Data: 2026-12-18. Rejestracja przed commitem kodu serii 17. Bramka jak w seriach 8–16.

Wejście:
- wynik serii 16 (kalibracja niezaliczona, I4: repliki z jednym tekstem jawnym na język);
- przegląd własny `docs/s17_proposal/SELF_REVIEW.md` (S1–S10);
- pilot `docs/s17_proposal/pilot.py` → `pilot.json`;
- decyzja właściciela repozytorium („ok kontynuuj”, 2026-12-18).

Seria 17 nie zawiera próby odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- **Seria 16:**
  - wszystkie wyniki są znane, w tym cechy F1–F16 VMS na podziale po bifoliach;
  - na VMS najwyższa gęstość przypadła R1, z adekwatnością 6/14; najlepsza adekwatność to 9/14;
  - cechy VMS poza zakresem replik u większości rodzin: F8, F16, F2, F1, F9, F11, F12.
- **Pilot (bez VMS):** 7 konfiguracji serii 16, 40 replik TEST i 8 celów na konfigurację, z pulami serii 17 i ze
  źródłami serii 16.
  - Adekwatność prawdziwej konfiguracji (H17, 15 cech): ≥ 12 w 93% celów z pulami s17, w 45% ze źródłami s16.
  - W17 (11 cech): ≥ 8 w 93% z pulami s17.
  - F17 dla replik R1/R2 (LAT) wynosi 0,013–0,076, dla celów Vigenère'a 0,217–0,531.
- **Pule** (`methods/s17_plaintext.py`):
  - podział dokumentów na pulę replik (REP) i pulę celów (TGT): LAT 22/10 dokumentów, ITA 7/4, DEU 46/6, HEB 32/62,
    ARA 16/2;
  - liczba słów REP/TGT: LAT 74 017 / 40 523, ITA 76 250 / 40 332, DEU 350 944 / 41 025, HEB 26 199 / 42 595,
    ARA 78 127 / 63 059;
  - wspólne 8-gramy słów REP–TGT: LAT 0, ITA 0, DEU 0, HEB 16, ARA 2.
- **Kod** pul, F17 i haków źródeł w `methods/s16_mechanisms.py` powstał przed rejestracją. Wchodzi do repozytorium w
  commicie po niej. Wyniki serii 16 policzone nowym kodem są identyczne (S9).

## 1. Pytanie

To samo co w R20. Czy któraś z 11 rodzin mechanizmów zapisu (326 konfiguracji serii 16, M7 z limitem D2) odtwarza
profil VMS wyraźnie lepiej niż pozostałe i adekwatnie? Zmiany względem R20:
- repliki i cele pochodzą z pul wielu dokumentów;
- profil ma dodatkową cechę F17;
- progi adekwatności ustalono pilotem.

## 2. Dane (zamrożone)

- **VMS:** jak w R20 — ZL3b (główna), IT2a (tylko opis), podział po bifoliach.
- **Dokumenty na język** (`methods/s17_plaintext.documents`):
  - LAT: Gesta Romanorum, Apicius, Pliniusz NH 16 oraz 29 rękopisów łacińskich korpusu dyplomatycznego;
  - ITA: Inferno, Purgatorio, Paradiso oraz 8 rękopisów włoskich;
  - DEU: 52 rękopisy niemieckie;
  - HEB: 94 rękopisy hebrajskie korpusu alografów;
  - ARA: 18 rękopisów arabskich.
  - Normalizacja: `controls.languages.words_of`.
- **Grupy:** dokumenty mające ≥ 20 wspólnych 8-gramów słów należą do jednej grupy (spójne składowe).
- **Podział na pule:** grupy w losowej kolejności (ziarno `R21|POOL|<język>`) trafiają do puli celów TGT, dopóki ta nie
  ma ≥ 40 000 słów; reszta trafia do puli replik REP. Pula REP musi mieć ≥ 25 000 słów, a TGT ≥ 40 000; w przeciwnym
  razie błąd.
- **Próbka:** dokumenty puli w losowej kolejności, start w losowym miejscu, najwyżej jedno zawinięcie. Statystyki
  książek kodowych (sylaby, rdzenie, litery, znaki skrótów) liczone są z całej puli.
- **Teksty:** repliki biorą pulę REP; cele C1 oraz teksty jawne VIG i TRANS w C2 biorą pulę TGT (VIG i TRANS: łacina).

## 3. Rodziny, generatory, siatka

Bez zmian względem R20 §3–§4 z odstępstwami D1 i D2 (326 konfiguracji, `methods/s16_mechanisms.py`). Ziarna:
repliki `R21|<etykieta>|<część>|<r>`, cele `R21|C1|<rodzina>|<i>` i `R21|C2|<typ>|<i>`, wybór konfiguracji celów C1
`R21|C1|<rodzina>`.

## 4. Profil i reguła turnieju

- **Cechy:** F1–F16 jak w R20, plus F17 (`methods/s17_features.periodicity`). Jednostki glifów wszystkich tokenów
  tworzą jeden ciąg u. κ(p) to udział pozycji z u[i] = u[i+p] dla p = 3…20. F17 = (max κ − mediana κ) / mediana κ.
- **Profile:** H17 = {F1–F12, F15, F16, F17} (15 cech) i W17 = {F1–F8, F15, F16, F17} (11 cech). F13 i F14 tylko
  opisowo.
- **Reguła jak w R20 §5:**
  - wybór konfiguracji na TRAIN przez D;
  - standaryzacja przez odchylenie wszystkich replik TEST;
  - gęstość Ledoita–Wolfa na 40 replikach TEST;
  - adekwatność = liczba cech w [min; max] replik.
- **Zwycięzca:** najwyższe ℓ, przy dwóch warunkach naraz:
  - przewaga ≥ ln 100;
  - adekwatność ≥ 12/15 (H17) albo ≥ 8/11 (W17). Progi z pilotu: największy próg, który w pilocie spełnia ≥ 90% celów.
- Repliki: 10 próbek TRAIN i 40 próbek TEST na konfigurację.

## 5. Kalibracja i decyzja

Jak w R20 §6–§7.

- **C1:** 10 celów na rodzinę (110), z puli TGT.
- **C2:** po 25 celów BABBLE, VIG, TRANS, BANANA (100).
- **Kalibracja zaliczona,** gdy spełnione są trzy warunki:
  - trafienia C1 ≥ 0,75;
  - fałszywi zwycięzcy C1 ≤ 0,05;
  - fałszywi zwycięzcy C2 ≤ 0,05.
- **Decyzja:**
  - ZGODNY Z PROFILEM: <rodzina> — jest zwycięzca, kalibracja zaliczona, a rodzina ma w C1 ≥ 7/10;
  - ŻADNA Z BADANYCH RODZIN — brak zwycięzcy przy zaliczonej kalibracji;
  - w pozostałych przypadkach NIEROZSTRZYGNIĘTE.
- Decyzja główna dotyczy profilu H17, uzupełniająca W17. IT2a tylko opisowo.

## 6. Przewidywania

1. C1 (H17): trafienia ≥ 0,75.
2. C2 (H17): fałszywi zwycięzcy ≤ 5/100; żaden cel VIG nie wygrywa jako R2.
3. VMS (H17): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 11/15.
4. VMS (W17): ŻADNA Z BADANYCH RODZIN.
5. Na VMS F17 leży w zakresie replik rodziny z najwyższym ℓ (brak okresowości).
6. Cechy VMS poza zakresem replik u ≥ 8 z 11 rodzin: F8 i F16.

## 7. Kolejność etapów

`check` (pule, kontrola wspólnych 8-gramów, alfabety; bez cech VMS) → `reps` → `targets` → `calibrate` → `vms` → `report`.
Wynik każdego etapu commitowany przed następnym. W żadnym pliku wynikowym nie ma czasów; czasy tylko w logach i cache.

## Odstępstwa

- **D1 (2026-12-19, w etapie `reps` po 321 z 326 konfiguracji, przed etapami `targets`, `calibrate` i `vms`; żadna cecha
  VMS nie była policzona):** R4 (Naibbe) bierze ⌈n / 2,5⌉ słów tekstu jawnego. Na łacińskiej puli REP (rękopisy z
  krótkimi, skróconymi słowami) dało to 18 538 tokenów zamiast 18 916 i etap się zatrzymał. Poprawka: gdy tokenów jest
  za mało, liczba słów rośnie ×1,25 (ten sam blok tekstu i ten sam klucz Naibbe), aż tokenów wystarczy albo skończy się
  pula (wtedy błąd). Gdy tokenów od razu wystarcza, zużycie losowości jest identyczne jak wcześniej, więc serie 16 i
  gotowe repliki serii 17 się nie zmieniają. Przegląd własny (S6) sprawdzał tylko 5 konfiguracji; przed wznowieniem
  sprawdzam generację wszystkich 326 konfiguracji na obu pulach (bez cech).
