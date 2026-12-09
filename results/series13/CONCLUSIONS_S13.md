# Wnioski — seria 13 (R17): podział bez przecieku między kartami, kolejność bifoliów, domknięcie serii 12

Liczby pochodzą z `results/series13/*.json`. Tabele generowane: [`SUMMARY_S13.md`](SUMMARY_S13.md),
[`STATUS_TABLE_S13.md`](STATUS_TABLE_S13.md). Rejestracja: [`R17_SERIES13.md`](../../R17_SERIES13.md) (commit 7ac59d6,
przed kodem 7860c2b). Seria 13 nie zawiera próby odczytu. Błędy i zdarzenia:
[`IMPLEMENTATION_ERRORS_S13.md`](../../negative_results/IMPLEMENTATION_ERRORS_S13.md) (I1–I4).

## Wniosek końcowy (R17 §6): **2** — metoda wykrywa strukturę/statystykę, ale nie daje odczytu

Na **podziale po bifoliach** (żadna karta ani bifolium nie leży po obu stronach podziału) 7 testów ma etykietę
WYKRYTY z siłą ZWALIDOWANA W BADANYCH KONTROLACH: H1b, H1c, P1-sel, P2-sel, P3-last, H8b, P5b. Siła pochodzi z 1000
ziaren NULL-SHUF i 1000 BANANA na tym podziale, z budżetem produkcyjnym. To **4 z 5 zjawisk** (R17 A6):

| zjawisko | wykrycia ZWALIDOWANA na podziale bifoliów |
|---|---|
| E1 — glif krawędzi wiersza | H1b (`m` na końcu wiersza), H1c (galgant na początku akapitu), P1-sel, P2-sel |
| E2 — informacja glif–pozycja | P3-last (P3-first: kryterium spełnione, siła nierozstrzygnięta, BANANA 13/1000) |
| E3 — przekształcenie krawędzi | P5b (ΔLL 0,354 [0,280; 0,437]; na podziale 1912: 0,256) |
| E4 — model z pozycją | H8b (G 0,054) |
| E5 — słownictwo a sekcja | — (H11: kontrola NULL-SHUF nieodpowiednia, I3) |

Wszystkie 11 testów spełnia kryterium efektu i Holma na podziale bifoliów. Na podziale po kartach spełnia je 10 z 11:
H8b ma tam G = 0,046, poniżej progu 0,05. Pięć fałd po bifoliach: 10 z 11 testów spełnia kryterium z p < 0,01 w 5/5
fałdach, H8b w 4/5. **Struktura krawędzi wiersza nie jest artefaktem przecieku między stronami jednej karty.**

## Część A — przeciek

- Podział 1912 rozdzielał karty (średnio 47,9 kart po obu stronach w 200 losowych podziałach stron). Podział bifoliów: 0.
- Badanie przecieku (200 + 200 losowych podziałów; średnie efekty, strony − bifolia, bootstrap po podziałach):
  - **P1-sel, P2-sel, H8b — „przeciek zaniża”**: przy podziale stron efekty są *mniejsze* (P1-sel 24,0 vs 26,1;
    P2-sel 25,3 vs 27,2; H8b 0,048 vs 0,050). Przeciek nie tworzy tych wyników.
  - **H11, P5a, P5b — „przeciek zawyża”**: przy podziale stron efekty są *większe* (H11 Δ 0,298 vs 0,259; P5a 0,386 vs
    0,357; P5b 0,282 vs 0,264). Różnice są małe względem samych efektów: na podziale bifoliów P5b i H11 nadal spełniają
    kryterium. Dlaczego zarejestrowany podział bifoliów daje P5b *większe* (0,354) niż średnia 200 podziałów bifoliów
    (0,264): to zmienność między podziałami. Pięć fałd daje P5b od 0,234 do 0,305.
- Przewidywanie 2 (kierunki przecieku) — **chybione**: przewidziałem odwrotny kierunek dla P1/P2 i brak różnicy dla P5.

## Część B — kolejność bifoliów (singuliony): NIEROZSTRZYGNIĘTE, metoda bez mocy

- Składka T: moja niezależna miara (TF-IDF całych stron, bez 50 najczęstszych słów) daje **dokładnie tę samą najlepszą
  kolejność** co Layfield i Davis (105|114, 104|115, 106|113, 107|112, 108|111, 103|116; ranga 1 z 720). W składce M
  kolejność L-D ma rangę 4 ze 120 (odległość Kendalla od najlepszej: 5).
- Wynik nie odróżnia się jednak od zer bez ciągłości: dla S1 p = 0,81 (N1, VMS), 0,93 (N2), 0,85 (N3) w M; w T 0,11,
  0,63, 0,28. p_Holm wynosi 1,0 w obu składkach.
- **Moc metody na kolacji syntetycznej z prawdziwą ciągłością wynosi 0,06 (M) i 0,08 (T)**. Odtworzenie prawdziwej
  kolejności: 0,2–61% zależnie od tekstu (szyfrogram Naibbe 0,2–1,5%, Dante 2–3%, rękopisy niemieckie 3–59%, Gesta
  61% — tylko w M). Podobieństwo stron na
  przejściach między bifoliami prawie nie odróżnia tekstu ciągłego od bloków bez ciągłości z tego samego tekstu.
- Decyzja wg R17 B6: **NIEROZSTRZYGNIĘTE (moc < 0,5)** w obu składkach. Zgodność z kolejnością L-D w T pokazuje, że
  wspólne słownictwo między bifoliami T jest strukturą danych, którą obie miary widzą. Nie pokazuje, że to ciągłość
  lektury.
- Opis (B7): strony sprzężone (Xv–Yr) są bardziej podobne niż strony naprzeciwległe między bifoliami tej samej ręki w
  6 z 8 składek (A, C, E, G, M, T; odwrotnie w B, D). To samo zaobserwowano w omówieniu artykułu L-D. Przegląd (pkt 3)
  słusznie zauważa, że wyjaśnia to także produkcja arkusza jako jednostki.
- Przewidywanie 3 trafione, 4 chybione (w T najlepsza kolejność = L-D).

## Część C — domknięcie serii 12

- **C1, co psuło metodę N:**
  - **HET-P** (rozkłady pozycyjne pierwszych i ostatnich słów) — NIEZWALIDOWANE. Estymata C jest obciążona w dół
    (−0,012 do −0,013 w dużych tekstach, −0,034 do −0,048 w małych), a górna granica C pokrywa prawdę w 0,88–0,92
    przypadków.
  - **HET-F** (efekt folio) — NIEZWALIDOWANE tylko w małych tekstach: SD estymaty adj_w 0,042 wobec średniego SE
    przedziału 0,017, przy pokryciu 0,79–0,81.
  - **HET-L** (modele A/B) — CZĘŚCIOWO ZWALIDOWANE, nie psuje metody.
  - Prawda przy 40× różni się od prawdy przy 20× o ≤ 0,0034 (C), więc to nie jest artefakt definicji prawdy.
  - Wniosek dla VMS: tekst ma silne efekty brzegowe (część A), więc C z linią bazową „tasowanie w wierszu” jest dla
    niego obciążony w dół. „Reset” zostaje NIESKALIBROWANY.
  - Eksploracyjnie, bez zmiany etykiety: obciążenie z HET-P w dużych tekstach (~−0,013) jest wyraźnie mniejsze niż odstęp
    górnej granicy C VMS od zera (−0,076). Nie wolno z tego wnioskować kalibracji, bo VMS może mieć silniejsze efekty
    pozycyjne niż generator.
- **C2, 5000 ziaren (podział 1912):** wszystkie testy krawędzi i pozycji mają siłę **ZWALIDOWANA**: H1a, H1b, H1c,
  P1-sel, P2-sel, P3-first, P3-last, H8b, P5b. Odsetki przy α = 0,01 wynoszą 0,0–1,26%, górne granice CP ≤ 0,016. H1a i
  H8b przechodzą z NIEROZSTRZYGNIĘTA na ZWALIDOWANA (przewidywanie 6 trafione). Ich „nierozstrzygnięcie” przy 1000
  ziarnach wynikało z rozdzielczości reguły, dokładnie jak wyliczył przegląd. P5a = H12a pozostaje NIEWYSTARCZAJĄCA
  (NULL-SHUF 144/5000). **H4 z budżetem produkcyjnym: NIEWYSTARCZAJĄCA** (NULL-SHUF 60/1000; przewidywanie 7 trafione).
- **C3:** rodzina RR (H5–H7) jest **CZĘŚCIOWO ZWALIDOWANE**, nie ZWALIDOWANE: w scenariuszu RR = 1,45 i σ = 0 pokrycie
  górnej granicy wynosi 962/1000, CP dolna 0,948 < 0,95. Etykiety H5–H7 dostają dopisek „pokrycie niezwalidowane”.
  Przewidywanie 8 chybione.

Przewidywania R17 §5: trafione 5 z 8 (1, 3, 5, 6, 7).

## Dopuszczalne sformułowania po serii 13

- „Efekty krawędzi wiersza i pozycji glifów w VMS (H1b, H1c, P1/P2-sel, P3-last, H8b, P5b) utrzymują się na podziale
  TRAIN/TEST bez wspólnych kart i bifoliów, z kalibracją zwalidowaną w badanych kontrolach (ten rękopis, te kontrole).”
- „Podobieństwo stron nie pozwala rozstrzygnąć kolejności bifoliów składek M i T: metoda ma moc ok. 6–8% na tekstach o
  znanej ciągłości. Zgodność z kolejnością Layfielda i Davis w składce T nie jest dowodem ciągłości.”
- **Niedopuszczalne:** „potwierdzono hipotezę singulionów”, „obalono hipotezę singulionów”, „reset wykazany”,
  „H11 nieskalibrowany” jako stwierdzenie o samym H11 (zob. I3).

## Otwarte (z powodem)

Kontrola na kodeksach o znanej kolacji fizycznej (Auchinleck, AM 619) — brak danych. Kontrola H11 przez permutację sekcji
na podziale bifoliów (I3). Metoda przedziału P4b z linią bazową odporną na efekty pozycyjne i folio — teraz wiadomo, co
poprawić (C1). Kalibracja solverów serii 7–9, reguła 13/16 z selekcją, łączny profil miar, walidacja H0 przez ludzi,
testy równoważności — bez zmian.
