# Błędy implementacji i projektu — seria 14

Publikowane w całości, jak w seriach 8–13. Każdy wpis podaje, co się stało, kiedy (względem wyników) i co zmieniono.

## I1 — kontrola K2 na 200 ziarnach nie mogła osiągnąć siły ZWALIDOWANA (błąd projektu rejestracji R18 §4)

- **Co:** R18 §4 wymaga siły co najmniej OGRANICZONA na obu osiach kalibracji (CP lo > α nominalnie, CP hi ≤ 2α
  tolerancyjnie). Przy n = 200 górna granica CP dla 1/200 wynosi 0,0275 > 0,02, a dla 2/200 0,036. K2 mogła więc
  zaliczyć tylko przy 0/200, czyli przy częstości fałszywych alarmów wyraźnie poniżej nominalnej. K1 i K3 mają po 1000
  ziaren i tego problemu nie mają. Wybrałem 200 ziaren dla K2 ze względu na czas generatora i nie sprawdziłem
  rozdzielczości osi tolerancyjnej.
- **Kiedy wykryty:** po etapie `calibrate` (K2 S-B 2/200, NIEROZSTRZYGNIĘTA), **przed** etapem `vms`.
- **Zmiana:** odstępstwo D1 dopisane na końcu `R18_SERIES14.md` (commit d9ace41) przed uruchomieniem `vms`. Decyzja
  główna zostaje według §5 z zarejestrowaną K2 (wynik: NIEROZSTRZYGNIĘTE). Dodatkowo decyzja uzupełniająca z K2
  rozszerzoną do 1000 ziaren (ziarna 200–999, ten sam generator; ziarna 0–199 z cache), oznaczona „wg D1”.
- **Skutek:** decyzja główna NIEROZSTRZYGNIĘTE wynika z tego błędu, nie z danych VMS.

## I2 — etap `k2ext` przerwany limitem czasu polecenia

- **Co:** pierwszy przebieg `k2ext` uruchomiłem w trybie pierwszoplanowym; po 10 minutach powłoka zakończyła proces
  (kod 143) po 32 z 40 paczek po 25 ziaren.
- **Zmiana:** wznowienie w tle (`nohup`) z cache; 32 zakończone paczki odczytane z `results/series14/cache/k2/`, 8
  policzonych. Ziarna wyznacza indeks paczki, więc wynik jest identyczny z nieprzerwanym przebiegiem (sprawdzone w
  odtworzeniu: `results/series14/reproduction_check.json`).
- **Skutek:** brak wpływu na liczby.

## I3 — próbne przebiegi przed commitem kodu (ujawnienie)

- **Co:** przed commitem kodu (78becef) uruchomiłem testy dymne K1, K2 i K3 z 200 permutacjami, żeby sprawdzić, czy
  funkcje działają i ile trwają. Test dymny K3 wstawia „nazwy” do **prawdziwego tekstu VMS**; jeden taki przebieg dał
  p ≈ 0,005 (sygnał wstawiony). Nie uruchamiałem testu na VMS bez wstawienia ani statystyk S-A/S-B na czystym VMS
  przed rejestracją i kodem.
- **Ryzyko:** test dymny K3 nie ujawnia wyniku dla VMS bez wstawienia (sygnał wstawiony dominuje), ale formalnie dotykał
  tekstu VMS przed commitem kodu. Ujawniam to dla kompletności.
- **Zmiana:** żadna; parametry rejestracji i kodu nie zmieniły się po testach dymnych.

## I4 — ograniczenie konstrukcji K3 (ujawnienie, nie błąd kodu)

- **Co:** grupy K3 to KMeans na tych samych wektorach `dino_crop`, którymi mierzy test, a słowa są wstawiane do
  prawdziwego tekstu VMS. Moc K3 jest więc górnym oszacowaniem mocy wobec prawdziwego związku „gatunek ↔ nazwa”,
  który DINOv2 oddaje tylko częściowo (seria 7, E-CAL-1). Opis i skutki: `results/series14/CONCLUSIONS_S14.md` §5.3.

## I5 — drobne poprawki generatora raportu przed pierwszym commitem raportu

- **Co:** pierwsza wersja `tools/make_report_s14.py` nie pokazywała K2 na 1000 ziarnach ani decyzji wg D1, pomijała
  numer sekcji 4 przy braku par kandydackich i miała f-string bez pól (pyflakes). Poprawione w dwóch commitach przed
  zacommitowaniem `SUMMARY_S14.md`; liczby pochodzą z tych samych JSON-ów.
