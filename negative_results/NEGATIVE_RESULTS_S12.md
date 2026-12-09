# Seria 12 — wyniki negatywne (NS12-1…NS12-9)

> **Dopisek po serii 13 (2026-12-09):** obowiązuje [`results/series13/STATUS_TABLE_S13.md`](../results/series13/STATUS_TABLE_S13.md)
> i [`results/series13/CONCLUSIONS_S13.md`](../results/series13/CONCLUSIONS_S13.md). Przy 5000 ziarnach H1a i H8b mają
> siłę „zwalidowana”. Efekty krawędzi wiersza przetrwały podział po bifoliach. Przyczyną niepowodzenia metody N są
> rozkłady pozycyjne (obciążenie C) i efekt folio (wariancja w małych tekstach); rodzina pokrycia RR jest tylko
> częściowo zwalidowana.

Liczby z `results/series12/*.json`; omówienie: `results/series12/CONCLUSIONS_S12.md`; tabele: `results/series12/SUMMARY_S12.md`.

- **NS12-1 — metoda przedziału N (P4b) nie przechodzi niezależnej walidacji przy heterogeniczności folio.** Rodzina HET:
  15 z 22 granic jednostronnych z przekroczoną tolerancją (górna granica C: pokrycie 0,86–0,91; dolna granica adj_w przy
  małych tekstach: 0,79–0,82). Rodzina MASK: 6 z 8. Rodzina HOM tylko częściowo: 1 nominalne niedopokrycie, 8 granic
  wrażliwych na niepewność „prawdy”.
- **NS12-2 — kryterium C nie jest skalibrowane.** Fałszywy „reset C” przy prawdziwym ρ ≈ 0,49 (HET): 109/1000 (duże
  teksty) i 142/1000 (małe), przy ρ ≈ 0,66 (HET, małe): 38/1000 (CP górna 0,052). W HOM mieści się w limicie.
- **NS12-3 — „reset” VMS: z WYKRYTY na NIESKALIBROWANY** (reguła D1, skutek NS12-1 i NS12-2). Estymata spełnia kryterium
  C (−0,101 [−0,126; −0,076]), ale metoda nie ma zwalidowanego pokrycia w warunkach podobnych do rękopisów.
- **NS12-4 — reset nie jest unikatowy dla VMS** także według kryterium C: deu-ref-F002 i deu-ref-F281 (2 z 96).
- **NS12-5 — H1a i H8b przy budżecie produkcyjnym: siła NIEROZSTRZYGNIĘTA** (NULL-SHUF 12/1000 i 13/1000 przy α = 0,01;
  CP górna 0,021 i 0,022 > 2α). W serii 11 oba miały POTWIERDZONA.
- **NS12-6 — H12a/P5a pozostaje nieskalibrowany po pełnym blokowym CV** (NULL-SHUF 31/1000 przy α = 0,01). Pełne CV nie
  zmieniło b ani b′ w VMS (ΔLL bez zmian).
- **NS12-7 — kontrast D serii 6 dla hebrajskiego jest nieskalibrowany** także z p randomizacyjnym (HEB F 98/1000, L
  26/1000 przy α = 0,01). Arabski: ZWALIDOWANA.
- **NS12-8 — P4b na LAT-DIPL z B = 400: p_Δ pod BANANA nadal liberalne** (68/1000 przy α = 0,01). Fałszywe resety
  rzadkie (C: 2/1000; R7.2: 1/1000).
- **NS12-9 — przewidywania R16 §10: chybione 4 z 7** (1, 2, 4, 7). Zbyt optymistyczne co do walidacji N, kryterium C,
  stabilności sił i kalibracji D.

Wyniki „pozytywne dla procedury” (nie dla hipotez o VMS) zapisane dla kompletności: pokrycie górnych granic RR
zwalidowane (fałszywe wykluczenie 30/1000 i 36/1000 przy RR = 1,5); pokrycie ΔLL częściowo zwalidowane; regresja 598
rekordów bez niezgodności; pełne odtworzenie bajtowo identyczne.
