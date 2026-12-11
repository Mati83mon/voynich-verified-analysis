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

## I6 — „wycinek rośliny” był całą stroną (błąd danych wejściowych, wykryty po serii, po przeglądzie)

- **Co:** rejestracja R18 i cała seria 14 traktowały `dino_crop` z serii 7 jako wektor wycinka rośliny. Wycinek serii 7
  (`illustration_analysis/images.py`: piksele o nasyceniu > 0,25 i jasności > 0,15, domknięcie, największy składnik,
  prostokąt) obejmuje w 118 ze 119 stron zielnika ≥ 90% strony (mediana 100%; wyjątek f94r, 54%). Wektory `dino_crop` i
  `dino_full` są identyczne (kosinus ≥ 0,9999) w 118 stronach. Prawdopodobnie pergamin ma nasycenie powyżej progu.
- **Kiedy wykryty:** 2026-12-11, po wypchnięciu serii 14, po uwadze przeglądu Perplexity, że wycinek może zawierać pismo.
  Sprawdzenie opisowe ES14-1 (`tools/s14_crop_check.py` → `results/series14/crop_check.json`), bez liczenia żadnej
  statystyki związku.
- **Dlaczego przeoczyłem:** opisałem pole na podstawie nazwy (`crop`) i rejestracji serii 7, bez sprawdzenia prostokątów.
  Seria 7 zanotowała, że sąsiedztwo VMS w przestrzeni DINOv2 odzwierciedla układ strony, ale nie połączyłem tego z serią 14.
- **Skutek:** liczby i decyzje bez zmian, ale dotyczą obrazu całej strony z pismem. Wynik nie mówi nic o związku rysunku
  rośliny z tekstem; słaby trend może być artefaktem pisma na obrazie. Erraty: `results/series14/CONCLUSIONS_S14.md` §0,
  `NEGATIVE_RESULTS_S14.md`, README. Odpowiedź na przegląd: `docs/s14_review/REVIEW_RESPONSE.md`.

