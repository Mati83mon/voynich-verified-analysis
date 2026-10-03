# Błędy implementacji serii 7 (R11) — publikowane tak samo jak wyniki

Każdy błąd wykryty w kodzie serii 7 jest tu opisany: kiedy, czego dotyczył, czy wpłynął na jakąkolwiek liczbę.

## E1 — tytuły Wellcome w NFD (moduł ilustracji, `illustration_analysis/sources.py`)

- **Wykryty:** 2026-10-03, podczas pierwszego uruchomienia `python -m illustration_analysis.run --all` (commit `4b1dace`),
  po zbudowaniu pul, w trakcie liczenia cech obrazów — **przed** policzeniem jakiejkolwiek statystyki E.
- **Objaw:** pula EUR-MS miała 242 obrazy (tylko Heidelberg), a powinna mieć też 11 obrazów Wellcome
  „Livre des simples médecines, in French”.
- **Przyczyna:** API Wellcome zwraca ten tytuł w normalizacji Unicode NFD (é = e + U+0301); wyrażenie regularne puli
  zapisane w NFC nie pasowało.
- **Naprawa:** normalizacja NFC tytułów w `_wellcome_record`; test regresyjny
  `test_wellcome_titles_are_nfc_normalised`; usunięte `pools.json`; przebieg od nowa. Odchylenie D9 w `R10_AI_DECIPHERMENT.md`.
- **Wpływ na wyniki:** żaden opublikowany wynik nie pochodzi z wadliwej puli.

## E2 — manifest zapisywał HEAD z końca etapu, nie z początku (`analysis/run_series7.py`)

- **Wykryty:** 2026-10-03 przy czytaniu `results/series7/manifest.json` po etapie `report`.
- **Objaw:** etap `calibrate` ma w manifeście `head = 1ca8c69`, choć ruszył o 20:18:34 UTC przy HEAD `cd25481`
  (commit kodu z 20:18:23). W trakcie jego trwania powstały commity `4b1dace` (generator raportu), `3adac99` (naprawa E1
  w module obrazów) i `1ca8c69` (README katalogów).
- **Wpływ:** żaden na liczby — `git diff --stat cd25481 1ca8c69` obejmuje wyłącznie `tools/make_report_s7.py`,
  `illustration_analysis/sources.py`, test modułu obrazów, `R10_AI_DECIPHERMENT.md` (odchylenie D9),
  `negative_results/IMPLEMENTATION_ERRORS_S7.md` i pliki README; żaden plik używany przez etap `calibrate`. Etapy
  `structure`, `solve`, `ppc` ruszyły przy HEAD `1ca8c69` (zgodnie z manifestem).
- **Naprawa:** runner zapisuje teraz także `head_at_start`; manifest pozostawiony bez ręcznej edycji, ta notatka jest
  jego erratą.

## Pozycje wykryte przez niezależną weryfikację faktów (2026-10-03, po obliczeniach)

### E3 — kryterium (b) kalibracji było w kodzie sprzężone z (a)

`calibration/protocol.py` liczył `b_ok = a_ok and min_true > max_null`, choć R11 §C.5(b) definiuje separację niezależnie
od (a). **Wpływ na decyzje: żaden** — „zalicza” wymaga (a) i (b) jednocześnie. Zmieniły się tylko pola `b_separation`
i `tau` dla V3·DEU (1,521 > 0,642) i V3·ARA (1,137 > 0,411), które teraz pokazują separację „tak” przy (a) „nie”.
Naprawione; `calibration.json` przeliczony z zapisanych przebiegów (`results/series7/cache/C/`, bez ponownego liczenia
solvera); poprzedni wpis etapu jest w `manifest.json` → `history`. Test: `test_evaluate_calibration_criteria`.

### E4 — pula VMS-H ma 119 stron, nie „wszystkie strony z sekcją H” (R11 §E.1)

ZL3b ma 129 nagłówków stron z `$I=H`. Pominięte: f65r i f94v (brak tekstu akapitowego, więc `load_ivtff(units="P")`
ich nie zwraca) oraz 8 podpanelów foliałów rozkładanych f90r1, f90r2, f90v1, f90v2, f95r1, f95r2, f95v1, f95v2 (w manifeście
Beinecke nie mają osobnych płócien). Ten sam filtr wyznacza ramę losowania VMS-OTHER. Nie naprawiane (zmiana pul po
obliczeniach) — ujawnione.

### E5 — D0 losuje glify z rozkładu wylosowanego bloku, nie całego VMS TRAIN (R11 §D.1)

`methods/generators.py` wywołuje `banana()` na bloku wierszy wielkości TEST, więc rozkład unigramów glifów pochodzi z
tego bloku (ok. 80% TRAIN). Wpływ: D0 jest odniesieniem i nie startuje w rozstrzygnięciu. Nie naprawiane — ujawnione.

### E6 — C7 i `--all`

C7 (odtwarzalność jednym poleceniem) był ustawiany automatycznie na wartość „wszystkie C1–C6”; wyniki powstały z
osobnych wywołań etapów oraz osobnych przebiegów E i ES7-1, a `--all` z zimnego stanu nie mógł dojść do raportu (raport
wymaga wyników E i ES7-1). Wpływ: żaden (C1 = 0/22, C7 nie był rozstrzygający). Naprawione: `--all` = etapy tekstowe,
pełne odtworzenie — `bash tools/reproduce_series7.sh`; C7 wskazuje ten skrypt tylko dla kandydata spełniającego C1–C6.

### E7 — drobne niezgodności z zapisem rejestracji (kosmetyczne)

- Etykiety ziaren: rejestracja podaje `R11|C|SA|<wejście>|<V>|<ℓ>|<U>|<s>|<r>`, kod używa `R11|C|SA|<rodzaj>-<wejście>|<V>|<ℓ>|-|<s>`
  (+ `|<r>` dla restartów; U jest częścią „wejścia” dla VMS); NULL-SHUF dodaje `train|`/`test|`. Ziarna są nadal
  deterministyczne i jednoznaczne.
- Generator raportu wypisywał stan manifestu sprzed zapisu etapu `report` (stary czas i HEAD) — naprawione (wpis
  manifestu przed generowaniem raportu).
