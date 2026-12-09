# Wnioski — seria 12 (R16): domknięcie warstwy wnioskowania po drugim przeglądzie

> **Dopisek po serii 13 (2026-12-09):** obowiązuje [`results/series13/STATUS_TABLE_S13.md`](../../results/series13/STATUS_TABLE_S13.md)
> i [`results/series13/CONCLUSIONS_S13.md`](../../results/series13/CONCLUSIONS_S13.md). Przy 5000 ziarnach H1a i H8b mają
> siłę „zwalidowana”. Efekty krawędzi wiersza przetrwały podział po bifoliach. Przyczyną niepowodzenia metody N są
> rozkłady pozycyjne (obciążenie C) i efekt folio (wariancja w małych tekstach); rodzina pokrycia RR jest tylko
> częściowo zwalidowana.

Liczby pochodzą z `results/series12/*.json`; tabele generowane: [`SUMMARY_S12.md`](SUMMARY_S12.md),
[`STATUS_TABLE_S12.md`](STATUS_TABLE_S12.md). Rejestracja: [`R16_SERIES12.md`](../../R16_SERIES12.md) (commit 5275bd2;
odstępstwa D1, D2 dopisane przed wynikami, których dotyczą). Seria 12 nie zawiera próby odczytu.

## Wniosek końcowy (R16 §12): **2** — metoda wykrywa strukturę/statystykę, ale nie daje odczytu

Reguła §12 jest spełniona, bo 10 wierszy tabeli (**7 różnych analiz**) ma etykietę WYKRYTY z siłą ZWALIDOWANA W BADANYCH
KONTROLACH (budżet produkcyjny, 1000 ziaren NULL-SHUF i 1000 BANANA, α = 0,01):

| analiza | wiersze | wynik VMS TEST |
|---|---|---|
| H1b | S1-H1b | pozycyjny efekt glifu na krawędzi wiersza |
| H1c | S1-H1c | jw. |
| P1-sel | S2-P1-sel | marker krawędzi wybrany na TRAIN, sprawdzony na TEST |
| P2-sel | S2-P2-sel | jw. |
| P3-first (= H3-first) | S1-H3-first, S2-P3-first | glif a pozycja w wierszu |
| P3-last (= H3-last) | S1-H3-last, S2-P3-last | jw. |
| P5b (= H12b) | S1-H12b, S2-P5b | przewaga modelu z regułą przekształcenia końca wiersza (ΔLL 0,256 [0,188; 0,334] po pełnym blokowym CV) |

Wszystkie siedem to **efekty krawędzi/pozycji w wierszu**. Nie ma wśród nich żadnego wyniku o zależności przez granicę
wiersza („reset”). Nie ma też żadnego wyniku o treści.

**Ograniczenie ujawnione w trakcie serii 12, nieuwzględnione w regule §12:** zamrożony podział TRAIN/TEST ma jednostkę
„strona”. Recto i verso **46 z 99 kart** są w różnych częściach (`results/series12/exploratory/leaf_split_leakage.json`;
policzone po etapie `report`, eksploracyjnie). Testy liczone wyłącznie na TEST (H1, P3) to nie narusza. Dla testów z
modelem lub wyborem na TRAIN (P1/P2-sel, H12/P5, H8b, H11) „TRAIN → TEST” nie jest niezależne na poziomie karty. Ta sama
ręka i często ten sam temat są po obu stronach. Projekt serii 13: `docs/s13_proposal/R17_DRAFT.md`.

## Co się zmieniło względem serii 11 (najważniejsze)

1. **„Reset” na granicy wiersza w VMS — WYKRYTY → NIESKALIBROWANY.** Na danych kryterium C jest spełnione
   (C = adj_a − 0,5·adj_w = −0,101, przedział N [−0,126; −0,076]). Jednak niezależna walidacja zamrożonej metody N na
   nowych ziarnach wykazała:
   - rodzina HOM (tekst jednorodny): CZĘŚCIOWO ZWALIDOWANE. Jedno nominalne niedopokrycie (adj_w, NONE, LARGE:
     961/1000), 8 granic wrażliwych na niepewność „prawdy” ±2 SE;
   - rodzina HET (losowy efekt folio, modele A/B): **NIEZWALIDOWANE**. 15 z 22 granic ma przekroczoną tolerancję:
     jednostronne pokrycie górnej granicy C 0,86–0,91, dolnej granicy adj_w przy małych tekstach 0,79–0,82;
   - rodzina MASK (HET + wplecione zwroty, usuwanie C2): **NIEZWALIDOWANE**, 6 z 8 granic przekroczonych;
   - kryterium C **nieskalibrowane**: fałszywy „reset C” przy prawdziwym ρ ≈ 0,49 w HET wynosi 109/1000 (LARGE) i
     142/1000 (SMALL) przy limicie CP górna ≤ 0,05; w HOM mieści się w limicie we wszystkich komórkach.
   Reguła D1 (zapisana przed wynikami) daje więc NIESKALIBROWANY. Diagnoza eksploracyjna (średnie z cache walidacji,
   nie rejestrowana): w HET estymata C jest systematycznie niższa niż wartość z dużych prób (np. NONE/LARGE: średnia
   0,020 vs 0,032), a przy małych tekstach z grupowaniem po wierszach przedział nie oddaje zmienności między foliami
   (sd estymaty adj_w 0,042 vs średni błąd z przedziału 0,017). Ta sama heterogeniczność między foliami występuje w
   prawdziwych rękopisach, więc niepowodzenie dotyczy zastosowań, nie tylko symulacji.
2. **„0 z N” z kryterium C:** kryterium spełniają też deu-ref-F002 i deu-ref-F281 (2 z 96; po Holmie 2). Zjawisko nie
   jest unikatowe dla VMS w badanym zbiorze, niezależnie od kalibracji.
3. **Seria 5:** wszystkie trzy wiersze OSŁABIA (F002 C1, C2; F281 C2) → NIESKALIBROWANY (D1: rodziny HET/MASK
   niezwalidowane). Dodatkowa kontrola NC-M (usuwanie dopasowane do długości lewego i prawego słowa, pozycji w wierszu i
   ostatniego glifu): swoistość potwierdzona w 3 z 3 wierszy OSŁABIA na TEST. Niedobór dopasowanych par jest jednak
   duży (0,205; 0,455; 0,133), a przy niedoborze > 0,10 kontrola nie spełnia warunku oceny. Odpowiedź R9.4:
   NIEPOTWIERDZONA (bez zmian).
4. **Budżet produkcyjny zmienił siłę ośmiu testów o więcej niż jeden stopień** (przewidywanie 4 chybione). W górę:
   H1c, H3/P3 ×4, P2-sel (NIEROZSTRZYGNIĘTA → ZWALIDOWANA). W dół: **H1a** (NULL-SHUF 12/1000, CP [0,006; 0,021]) i
   **H8b** (13/1000, [0,007; 0,022]) — ZWALIDOWANA → NIEROZSTRZYGNIĘTA, etykieta „KRYTERIUM SPEŁNIONE, KALIBRACJA
   NIEROZSTRZYGNIĘTA”. Przy 1000 ziarnach różnica między 11 a 12 alarmami zmienia kategorię. To granica rozdzielczości
   reguły, a nie wykryta nadwyżka nad α (oś nominalna: niewykryta w obu).
5. **P5a = H12a pozostaje NIESKALIBROWANY** także z pełnym blokowym CV (NULL-SHUF 31/1000 przy α = 0,01).
6. **Seria 6:** p randomizacyjne kontrastu D jest skalibrowane dla arabskiego (ARA F 5/1000, L 5/1000 — ZWALIDOWANA),
   ale **nie** dla hebrajskiego (HEB F 98/1000, L 26/1000 — NIEWYSTARCZAJĄCA). HEB P5a/P5b: NIESKALIBROWANY; ARA
   P5a/P5b: NIEWYKRYTY (D −0,003 i −0,011, p 0,84 i 0,99). Górne granice ΔLL_A są poniżej ustalonego progu R10.4,
   ale rodzina pokrycia ΔLL jest CZĘŚCIOWO ZWALIDOWANA (VMS-P5a, μ = 0: dwustronne 928/1000). Dlatego etykieta
   brzmi „pokrycie niezwalidowane”.
7. **H5–H7:** pokrycie górnej granicy RR (bootstrap po foliach) ZWALIDOWANE W BADANEJ RODZINIE przy RR ∈ {1,0; 1,5} ×
   σ ∈ {0; 0,5}. Fałszywe wykluczenie przy RR = 1,5: 30/1000 i 36/1000. Scenariusz RR = 2,0 był niewykonalny (D2, I1).
   Etykieta: „GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji)”.
8. **Seria 4:** „NIE DOTYCZY” → „NIE SPEŁNIONO WARUNKU WSTĘPNEGO (Φ_init < 0,2)”.

## Przewidywania R16 §10

Trafione 3 z 7 (3, 5, 6). Chybione: 1 (HET i MASK gorsze niż „częściowo”), 2 (w HET kryterium C daje 10,9% fałszywych
resetów przy ρ ≈ 0,5, a nie < 5%), 4 (zmiany o dwa stopnie), 7 (HEB nieskalibrowany). Pełna tabela: SUMMARY_S12 §11.

## Dopuszczalne sformułowania po serii 12

- „Na krawędziach wiersza VMS występują pozycyjne efekty glifów (H1b, H1c, P1/P2-sel, P3) — wykryte, z kalibracją
  zwalidowaną w badanych kontrolach (NULL-SHUF, BANANA; 1000 ziaren; ten korpus).”
- „Model z regułą przekształcenia końca wiersza przewiduje tokeny końca wiersza lepiej niż model słownika pozycji (P5b);
  to przewaga predykcyjna, nie identyfikacja historycznej operacji.”
- „Nadwyżka zależności glifów przez granicę wiersza jest w VMS mniejsza niż połowa nadwyżki w wierszu według estymaty
  punktowej i przedziału N, ale metoda przedziału nie przeszła walidacji przy heterogeniczności folio — wynik
  nieskalibrowany.” **Niedopuszczalne:** „zależność zeruje się”, „reset wykazany”, „reset unikatowy dla VMS”.

## Otwarte (z powodem)

Bez zmian względem R16 §11: pełna kalibracja solverów/dekoderów serii 7–9, reguła 13/16 z powtórzeniem selekcji, łączny
profil siedmiu miar, walidacja H0 przez dwóch ludzi, testy równoważności. Nowe:
- metoda przedziału dla P4b odporna na heterogeniczność folio (np. bootstrap blokowy po foliach z korektą obciążenia
  baseline'u tasowania) — wymaga nowej rejestracji i ponownej walidacji;
- podział po kartach i bifoliach oraz test hipotezy singulionów — projekt R17 (seria 13).
