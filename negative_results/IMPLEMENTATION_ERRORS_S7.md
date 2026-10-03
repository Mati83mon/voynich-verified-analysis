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
