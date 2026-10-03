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
