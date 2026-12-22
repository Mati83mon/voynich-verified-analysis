# Rejestracja R24 — seria 20: turniej 11 rodzin z cechą F19 (jeden klucz vs klucze pozycyjne)

Data: 2026-12-22. Rejestracja przed commitem kodu serii 20. Bramka jak w seriach 8–19.

Wejście:
- wynik serii 19 (H18 niezaliczony: R1 0/10, 3 cele jako R3);
- przegląd własny `docs/s20_proposal/SELF_REVIEW.md` (S1–S9);
- pilot `docs/s20_proposal/pilot.py` → `pilot.json`;
- decyzja właściciela repozytorium („oba jeden po drugim”, 2026-12-22).

Seria 20 nie zawiera próby odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- Znam cechy F1–F18 VMS i wyniki serii 16–19 (W17 i W18 w serii 19: ŻADNA Z BADANYCH RODZIN; H18 w serii 19:
  NIEROZSTRZYGNIĘTE).
- Pilot (bez VMS): wszyscy trzej kandydaci określeni dla 326 konfiguracji; F19 = edgemid (rozdzielenie częściowe,
  SELF_REVIEW S3); progi H20 ≥ 13/17, W20 ≥ 10/13.
- Kod cechy (`methods/s20_features.py`) i zmiana atrybutów klasy w `analysis/s16_tournament.py` powstały przed
  rejestracją i wchodzą w commicie kodu po niej.

## 1. Pytanie

Czy turniej 11 rodzin serii 16–17 z profilem rozszerzonym o F19 przechodzi kalibrację? Jeśli tak, czy któraś rodzina
odtwarza profil VMS (H20 — z efektami wiersza, W20 — słowny)?

## 2. Dane

Jak w R23 §2 (VMS ZL3b główna, IT2a opisowo, podział po bifoliach; pule serii 17 bez zmian, sprawdzane w etapie `check`).

## 3. Rodziny i siatka

Jak w R23 §3: M1–M7, R1–R4, 326 konfiguracji, generatory bez zmian. Ziarna: repliki `R24|<etykieta>|<część>|<r>`,
cele `R24|C1|<rodzina>|<i>` i `R24|C2|<typ>|<i>`, wybór konfiguracji celów C1 `R24|C1|<rodzina>`.

## 4. Profil i reguła turnieju

- **Cechy:** F1–F18 jak w R22, plus F19 (`methods/s20_features.candidate(…, "edgemid")`).
  - Tokeny z co najmniej 2 jednostkami glifów; mniej niż 500 takich tokenów to błąd.
  - F19 = (JSD(pierwsza jednostka, jednostki niepierwsze) + JSD(ostatnia jednostka, jednostki nieostatnie)) / 2, w
    bitach.
- **Profile:** H20 = H18 + F19 (17 cech); W20 = W18 + F19 (13 cech).
- **Reguła jak w R22 §4,** z dwiema zmianami:
  - progi adekwatności ≥ 13/17 (H20) i ≥ 10/13 (W20);
  - **20 replik TRAIN** (zamiast 10) i 40 replik TEST na konfigurację.

## 5. Kalibracja i decyzja

Jak w R23 §5:
- **C1:** 110 celów, po 10 na rodzinę.
- **C2:** 150 celów, po 25 z typów BABBLE, VIG, TRANS, BANANA, AUTO, TRANSH.
- **Kalibracja zaliczona,** gdy trafienia C1 ≥ 0,75, błędni zwycięzcy C1 ≤ 0,05 i fałszywi zwycięzcy C2 ≤ 0,05.
- **Decyzje:**
  - ZGODNY Z PROFILEM: <rodzina> — jest zwycięzca, kalibracja zaliczona, a rodzina ma w C1 ≥ 7/10;
  - ŻADNA Z BADANYCH RODZIN — brak zwycięzcy przy zaliczonej kalibracji;
  - NIEROZSTRZYGNIĘTE w pozostałych przypadkach.
- Decyzja główna dotyczy profilu H20, uzupełniająca W20. IT2a opisowo.

## 6. Opis zarejestrowany z góry (ES20-1, bez wpływu na decyzję)

- macierz pomyłek R1 ↔ R3 w C1 (H20 i W20) obok serii 19;
- F19 VMS wobec zakresu replik wybranych konfiguracji R1 i R3;
- rozkład adekwatności prawdziwej rodziny w C1 wobec najlepszej adekwatności VMS (jak ES17-1).

## 7. Przewidywania

1. H20: R1 rozpoznane w ≥ 5/10 celów C1 (w serii 19: 0/10).
2. H20: kalibracja zaliczona.
3. W20: kalibracja zaliczona.
4. VMS (H20 i W20): brak zwycięzcy (ŻADNA Z BADANYCH RODZIN, jeśli kalibracja przejdzie).
5. F19 VMS jest wyższa niż górna granica replik wybranej konfiguracji R1 (H20).
6. C2 (H20): ≤ 2/150 fałszywych zwycięzców.

## 8. Kolejność etapów

`check` → `reps` → `targets` → `calibrate` → `vms` → `report`. Wynik każdego etapu commitowany przed następnym.
