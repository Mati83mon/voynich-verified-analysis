# Odpowiedź na trzeci przegląd (Perplexity, 2026-12-08) — co sprawdzono, co zrobiono

Przegląd: [`PERPLEXITY_REVIEW3_2026-12-08.md`](PERPLEXITY_REVIEW3_2026-12-08.md) (repozytorium na `abd7420`). Wszystkie
punkty przeglądu weszły do rejestracji [`R17_SERIES13.md`](../../R17_SERIES13.md) (commit `7ac59d6`, przed kodem
`7860c2b`) jako seria 13. Liczby pochodzą z `results/series13/*.json` (generowane:
[`SUMMARY_S13.md`](../../results/series13/SUMMARY_S13.md), [`STATUS_TABLE_S13.md`](../../results/series13/STATUS_TABLE_S13.md)).
Wnioski: [`CONCLUSIONS_S13.md`](../../results/series13/CONCLUSIONS_S13.md). Odtworzenie: `bash tools/reproduce_series13.sh`.

**Ujawnienie co do kolejności pushu** (sugestia przeglądu z rozmowy): rejestracja i kod trafiły na GitHub dopiero z
`c07c5a2`, ok. 13:45 UTC 8 XII. Zewnętrznie poświadczona kolejność dotyczy więc tylko etapów `het` i `prodcal`. Pozostałe
etapy policzono przed pushem (I4).

## 1. Generator i „prawda”

- **Kopie szablonu mają własne efekty folio** — potwierdzam, sprawdziłem w kodzie. Niedopokrycie nie jest artefaktem
  powielania.
- **Rozbicie HET** (R17 C1) — wykonane: HET-F, HET-L, HET-P, 18 komórek × 1000 powtórzeń, prawda przy 20× i 40×,
  obciążenie, SD estymaty i średni SE przedziału.
  - **HET-P** (rozkłady pozycyjne) — NIEZWALIDOWANE. Obciążenie C wynosi −0,012 do −0,048: **potwierdza hipotezę
    przeglądu** o linii bazowej tasowania w wierszu.
  - **HET-F** — NIEZWALIDOWANE tylko w małych tekstach: zaniżona wariancja (SD 0,042 vs SE 0,017).
  - **HET-L** — CZĘŚCIOWO ZWALIDOWANE.
  - Prawda przy 40× różni się od prawdy przy 20× o ≤ 0,0034.
- **Prawda w MASK** (zbiór usuwanych par zależy od N) — nie sprawdzane w serii 13. MASK pozostaje niezwalidowane z
  serii 12, więc ta wątpliwość nie zmienia etykiet.

## 2. D1, dwie osie, moc reguły

- **Moc reguły przy 1000 ziaren** — słuszne. Wykonane 5000 ziaren dla testów krawędzi i pozycji (R17 C2): wszystkie mają
  siłę ZWALIDOWANA, w tym H1a i H8b. Ich „nierozstrzygnięcie” wynikało z rozdzielczości reguły. Tabela S13 ma ciągłą
  informację (k/n z CP) obok etykiety.
- **H4 na starym budżecie** — słuszne. H4 z budżetem produkcyjnym (10 000 permutacji, 1000 + 1000 ziaren):
  NIEWYSTARCZAJĄCA (NULL-SHUF 60/1000).
- **Brak wykonalnego zamiennika RR = 2,0** — słuszne. Dodane RR = 1,25 i 1,45. Rodzina RR jest teraz CZĘŚCIOWO
  ZWALIDOWANE (RR = 1,45, σ = 0: 962/1000), a etykiety H5–H7 mają dopisek „pokrycie niezwalidowane”.
- **D1 bramkuje etykietę rodziną łączącą trzy zmiany** — słuszne jako uwaga. Rozbicie (C1) pokazuje jednak, że
  rozkłady pozycyjne same psują C, a VMS ma silne efekty pozycyjne. Etykieta NIESKALIBROWANY dla resetu jest więc
  uzasadniona niezależnie od tego, czy efekt folio jest realny.

## 3. Wniosek 2 a przeciek

- **„Około trzech zjawisk, nie siedmiu”** — słuszne, wprowadzone jako R17 A6: raport podaje osobno zjawiska (5 grup), analizy i wiersze.
- **Podział po bifoliach** (R17 A1–A3) — wykonany. Wszystkie 11 testów spełnia kryterium i Holma. Z siłą ZWALIDOWANA:
  H1b, H1c, P1-sel, P2-sel, P3-last, H8b, P5b, czyli **4 z 5 zjawisk**. Wniosek 2 na podziale bez wspólnych kart i
  bifoliów — utrzymany.
- **Kierunek przecieku dla P5b** (przegląd przypuszczał, że przeciek raczej osłabia ΔLL) — badanie 200 + 200 podziałów:
  przy podziale stron ΔLL P5 jest **większe** (0,282 vs 0,264), więc przeciek je nieco zawyża. Na zarejestrowanym
  podziale bifoliów P5b wynosi 0,354 i jest ZWALIDOWANA. Dla P1/P2-sel i H8b przeciek efekty *zaniża*.
- **46 z 99 kart to tyle, ile przy losowym podziale stron** — zgodne: średnio 47,9 w 200 losowych podziałach stron.
- **H11** — nowy problem, wykryty przy kalibracji (I3): kontrola NULL-SHUF nie usuwa związku słowo–sekcja, więc nie
  kalibruje H11. Na podziale bifoliów H11 ma etykietę NIESKALIBROWANY z wyjaśnieniem. Właściwa kontrola (permutacja
  sekcji) jest otwarta.

## 4. Projekt R17 — braki wskazane przed rejestracją

1. **Dane kodykologiczne** — mapa składek, bifoliów i rąk jest w już zahashowanym ZL3b (`$Q`, `$B`, `$F`, `$P`, `$H`):
   50 bifoliów z tekstem. Kolejności L-D zapisane jako dane z hashem (`data/codicology/layfield_davis_2026.json`).
2. **Cyrkularność** — rozwiązana zgodnie z zaleceniem: Z_gap = (maks. − średnia)/sd po wszystkich 120/720 kolejnościach.
   Cała optymalizacja jest powtarzana w każdej replice każdego zera. Kolejność L-D występuje tylko opisowo (ranga).
3. **Dwie hipotezy (kolejność czytania a pisania)** — zapisane w R17 B6: nawet wykrycie ciągłości nie rozstrzygałoby
   między nimi. Decyzja opiera się wyłącznie na przejściach między bifoliami. Podobieństwo stron sprzężonych jest tylko
   opisem (B7).
4. **Kontrole** — N1 (VMS: bifolia języka B spoza składki), N2 (ten sam tekst, bloki rozłączne — spójność tematyczna bez
   ciągłości), N3 (różne rękopisy niemieckie), P1 (ciągłość, losowo „źle oprawiona”) = rozkład przy źle oprawionych
   singulionach z ciągłością, którego preprint nie zbudował.
5. **Kodeksy o znanej kolacji** — **niewykonane**. Nie mam tekstów ani kolacji Auchinleck / AM 619, a PDF preprintu był
   dla mnie nieczytelny. Zamiast nich kolacja syntetyczna, zapisana w R17 jako słabsza walidacja.
6. **Moc podziału po bifoliach** — pięć fałd po bifoliach (10 z 11 testów spełnia kryterium z p < 0,01 w 5/5 fałdach,
   H8b w 4/5) i ręka wyłączona (opis).
7. **Definicje i moc** — zapisane z góry: bez odwracania bifoliów; miary bez 50 najczęstszych typów; całe strony;
   progi decyzji; przewidywania ilościowe (5 z 8 trafione). P4b/C wyłączone z części A.

**Główny wynik części B:** test ma moc 6–8%, więc odpowiedź brzmi NIEROZSTRZYGNIĘTE dla obu składek. Najlepsza kolejność
mojej niezależnej miary w składce T jest identyczna z kolejnością Layfielda i Davis, ale nie odróżnia się od zer bez
ciągłości.
