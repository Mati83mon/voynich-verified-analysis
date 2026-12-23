# Rejestracja R28 — seria 24: osiem dodatkowych języków naturalnych (język w nieznanym piśmie)

Data: 2026-12-23. Rejestracja przed commitem kodu serii 24. Bramka jak w seriach 8–23. Wejście: przegląd własny
`docs/s24_proposal/SELF_REVIEW.md` (S1–S8), pilot generacji `docs/s24_proposal/pilot.py` → `pilot.json`, dane
`data/controls/ud24/` (`tools/build_ud24.py`). Seria 24 nie zawiera próby odczytu.

## 0. Ujawnienie

SELF_REVIEW S1. Kod (`methods/s24_languages.py`, narzędzie danych) powstał przed rejestracją; moduł wchodzi w commicie
kodu po niej.

## 1. Pytanie

Czy któryś z ośmiu dodatkowych języków, zapisany jednym kluczem (R1), homofonicznie (R2), kluczami pozycyjnymi (R3) albo
jednym słowem kodu na słowo (M3), odtwarza profil VMS w turnieju serii 20 poszerzonym o te języki?

## 2. Dane

- VMS jak w R24.
- Języki: CES, TUR, FIN, EUS, FRO, ORV, VIE (sylaby), ZHO (pinyin, sylaby) — `methods/s24_languages.py`.
- Pule: TGT ≥ 40 000 słów, REP ≥ 20 000 (ziarno `R28|POOL|<język>`).

## 3. Turniej

- 11 rodzin serii 20 (326 konfiguracji; repliki z `results/series20/cache`, ziarna R24, bez zmian) plus 80 nowych
  konfiguracji: dla każdego języka R1, R2, R3 (L = 0, 1) i M3 (a = 0, h = 1, CW = RAND/SLOT, L = 0, 1).
- Nowe repliki: 20 TRAIN + 40 TEST, ziarna `R28|<etykieta>|<część>|<r>`.
- Profile H20 i W20, progi 13/17 i 10/13, reguła zwycięzcy jak w R24 §4.

## 4. Kalibracja i decyzja

Jak w R24 §5:
- C1: 110 celów, po 10 na rodzinę, konfiguracja losowana z poszerzonej siatki rodziny, ziarna `R28|C1|…`;
- C2: 150 celów, ziarna `R28|C2|…`;
- decyzje ZGODNY Z PROFILEM / ŻADNA Z BADANYCH RODZIN / NIEROZSTRZYGNIĘTE.

Decyzja główna H20, uzupełniająca W20. IT2a opisowo.

## 5. Opis zarejestrowany z góry (ES24-1, bez wpływu na decyzję)

Dla każdej z 406 konfiguracji: adekwatność VMS TEST (cechy H20 i W20 w zakresie replik TEST), bez wyboru konfiguracji.
Najlepsza konfiguracja każdego języka; cechy VMS poza zakresem.

## 6. Przewidywania

1. Kalibracja H20 zaliczona.
2. Kalibracja W20 zaliczona.
3. VMS: brak zwycięzcy w obu profilach.
4. ES24-1: żadna konfiguracja nowego języka nie osiąga 13/17 (H20).
5. ES24-1: najwyższą adekwatność H20 wśród nowych języków ma VIE albo ZHO.
6. ES24-1: F2 VMS w zakresie replik co najmniej jednej konfiguracji VIE albo ZHO.

## 7. Kolejność

`check` → `reps` → `targets` → `calibrate` → `vms` → `report`; każdy etap commitowany przed następnym.
