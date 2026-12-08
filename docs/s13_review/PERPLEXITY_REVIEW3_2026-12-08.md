# Trzeci przegląd zewnętrzny (Perplexity) — ocena serii 12 i projektu R17 — tekst źródłowy serii 13

Tekst przekazany przez właściciela repozytorium 2026-12-08 (repozytorium na `abd7420`): najpierw zapytanie właściciela
(tekst z `INSTRUKCJA_S12.md`), potem odpowiedź Perplexity, zapisane bez zmian treści (przypisy [1], [2] jak w oryginale).
Wejście rejestracji R17 (`R17_SERIES13.md`).

---

## Zapytanie

Seria 12 jest gotowa i zarejestrowana przed kodem (R16):
https://github.com/Mati83mon/voynich-verified-analysis
Zacznij od docs/s12_review/REVIEW_RESPONSE.md (odpowiedź na Twój drugi przegląd punkt po punkcie), potem results/series12/CONCLUSIONS_S12.md, results/series12/STATUS_TABLE_S12.md, results/series12/SUMMARY_S12.md, negative_results/NEGATIVE_RESULTS_S12.md, negative_results/IMPLEMENTATION_ERRORS_S12.md i R16_SERIES12.md (z odstępstwami D1 i D2 na końcu).
Najważniejsze: walidacja zamrożonej metody N na nowych ziarnach wypadła negatywnie przy heterogeniczności folio (rodziny HET i MASK), a kryterium C jest nieskalibrowane, więc reset VMS ma teraz etykietę NIESKALIBROWANY.
Zweryfikuj krytycznie:
(1) czy generator HET/MASK (analysis/s12_generators.py) i wyznaczanie „prawdy” z dużych prób (analysis/s12_validate.py) są poprawne — czy niedopokrycie C w HET to własność metody N, czy artefakt definicji prawdy (prawda liczona na 20× powielonym szablonie);
(2) czy reguła D1 (bramkowanie etykiet resetu) i dwie osie kalibracji są rozsądne;
(3) czy wniosek 2, oparty na 7 analizach efektów krawędzi/pozycji, jest uzasadniony, skoro podział TRAIN/TEST rozdziela recto i verso 46 z 99 kart (I4);
(4) oceń projekt serii 13 (docs/s13_proposal/R17_DRAFT.md: podział po kartach i bifoliach, test hipotezy singulionów Layfield–Davis z kontrolą ręki i rozkładem zerowym z tekstów o znanej kolejności) — czego brakuje, zanim zostanie zarejestrowany.
Rozdziel to, co sprawdziłeś w plikach, od przypuszczeń.

## Odpowiedź

Generator HET/MASK i definicja „prawdy” są w kodzie poprawne, więc niedopokrycie C w HET nie wygląda na artefakt powielonego szablonu. Wynika raczej z przesunięcia estymaty i zaniżonej zmienności w podpróbkach, czyli z własności metody N w tej rodzinie danych. Wniosek 2 się utrzymuje, ale opiera się na około trzech zjawiskach, nie na siedmiu niezależnych. Projekt R17 ma kilka luk, z których najpoważniejsza to krytyczna cyrkularność testowania kolejności z artykułu Layfielda i Davis.

### Zakres sprawdzenia

Przeczytałem: `REVIEW_RESPONSE.md`, `CONCLUSIONS_S12.md`, `R16_SERIES12.md` (z D1 i D2), `IMPLEMENTATION_ERRORS_S12.md`, `NEGATIVE_RESULTS_S12.md`, `R17_DRAFT.md`, `s12_generators.py`, `s12_validate.py`, `s12_core.py` oraz `corpus.py`. `SUMMARY_S12.md` i `STATUS_TABLE_S12.md` zostały ucięte przez narzędzie, więc nie widziałem późniejszych wierszy serii 5–10. Nie czytałem `coverage.json`, `leaf_split_leakage.json` ani `collocations.py`, nie sprawdzałem historii git serii 12 i niczego nie uruchamiałem na twoich danych. Przeliczyłem tylko własne rachunki pomocnicze (CP, moc reguły), opisane niżej.

### 1. Generator i „prawda”

Sprawdzone w plikach:
- W `corpus.py` `Line.folio` jest właściwością liczoną z `doc` wyrażeniem `^(f\d+[rv])\d*$`. Kopie szablonu mają `doc` w formie `f2v#c3`, które do wzorca nie pasuje, więc każda kopia dostaje własną etykietę folio i własne `m_f`. Hipoteza „wszystkie 20 kopii dzieli jeden efekt folio” jest więc fałszywa.
- Wrażliwość na prawdę ±2 SE nie zmienia statusu w żadnej z 22 granic HET (`wrażliwe: 0`). Szum w „prawdzie” nie tłumaczy porażki.
- W HET niedopokrycie dotyczy głównie górnej granicy C (0,86–0,91) i dolnej granicy adj_w przy małych tekstach. Dolna granica adj_w w dużych tekstach jest SPEŁNIONA (0,98–0,99).
- HET łączy trzy zmiany naraz: osobne modele języków A/B, rozkłady π_F/π_P/π_L dla pozycji brzegowych i efekt folio exp(N(0; 0,35²)). Dlatego nazwa „heterogeniczność folio” przypisuje porażkę jednej z trzech przyczyn bez dowodu.
- Prawda dla ZERO w HET ma adj_a ≈ −0,002 (HOM ≈ 0), co odpowiada zanotowanemu przesunięciu estymaty C w dół.

Przypuszczenia (do sprawdzenia):
- Pozycyjne rozkłady π_F i π_L są bardziej skoncentrowane niż rozkład wnętrza. Tasowanie w wierszu zastępuje je rozkładem wnętrza, więc linia bazowa dla par międzywierszowych ma inne obciążenie niż obserwacja. To dałoby ujemne adj_a bez żadnej zależności i obniżałoby C. Prawdziwy VMS ma jeszcze silniejsze efekty brzegowe (g, m), więc jego ujemne adj_a (−0,023) może po części wynikać z tego samego mechanizmu.
- Prawda w MASK jest definicyjnie słabsza, bo `phrase_sets` jest wyprowadzane z danych każdej wygenerowanej próby, a próg zależy od N. Zbiór usuwanych par przy 20× większym tekście nie jest tym samym zbiorem co przy 1×. Tego nie sprawdziłem, bo nie czytałem `collocations.py`.

Co zrobić: rozbić HET na warianty (tylko efekt folio, tylko modele języków, tylko π_F/π_L, wszystko) i dla każdej komórki podać trzy liczby. Pierwsza to obciążenie, czyli średnia estymaty minus prawda. Druga to rzeczywiste SD estymaty obok średniego błędu z podpróbek (dla SMALL podajesz 0,042 wobec 0,017). Trzecia to prawda przy 20× i 40×, żeby sprawdzić stabilność. Wtedy będzie wiadomo, czy winna jest strukturalna różnica linii bazowej, czy zaniżona wariancja.

### 2. Reguła D1 i dwie osie

Dwie osie (nominalna i tolerancji 2α) są lepsze od kategorii B3 z serii 11, bo przestają mieszać dwa pytania. D1 jest rozsądne jako reguła konserwatywna, zapisana przed wynikami. Jej słabością jest bramkowanie całej etykiety resetu wynikiem rodziny, która łączy trzy zmiany naraz.

Przeliczyłem własność reguły siły dla α = 0,01 przy n = 1000:

| Prawdziwy odsetek alarmów | P(ZWALIDOWANA, k ≤ 11) | P(NIEROZSTRZYGNIĘTA, k 12–17) | P(nadwyżka wykryta, k ≥ 18) |
|---|---|---|---|
| 0,010 (idealnie skalibrowany) | 0,70 | 0,29 | 0,01 |
| 0,015 | 0,18 | 0,57 | 0,25 |
| 0,020 | 0,01 | 0,29 | 0,71 |

Test dokładnie skalibrowany na poziomie nominalnym dostaje więc etykietę NIEROZSTRZYGNIĘTA w około 29% przypadków. H1a (12/1000) i H8b (13/1000) nie da się odróżnić od testów poprawnych, a H1b (11/1000) wygląda lepiej tylko dzięki jednemu alarmowi. Przy 1000 ziaren reguła ma niską moc, bo nadwyżkę 1,5× wykrywa z prawdopodobieństwem 25%, a 2× z 70%. Moje oszacowanie z rozkładu dwumianowego: żeby ZWALIDOWANA była stabilna, trzeba kilku tysięcy ziaren albo sekwencyjnego zatrzymania. Przydałaby się też ciągła kolumna z odsetkiem i CP obok etykiety.

Dwie dalsze uwagi:
- W tabeli S12 H4 i P4 nadal wskazują na kalibrację z serii 11 („budżet kalibracyjny”), nie z serii 12. Jest to zaznaczone w komórce, ale wniosek `NIESKALIBROWANY` dla H4 stoi więc na starszym budżecie.
- D2 (scenariusz RR = 2,0 niewykonalny) jest uczciwie opisane, ale zastąpienie go wykonalnym scenariuszem pozostało niewykonane. Zakres „zwalidowanego pokrycia” obejmuje więc tylko RR ∈ {1,0; 1,5}.

### 3. Wniosek 2 a przeciek podziału

Sprawdzone: wniosek 2 spełnia regułę §12, bo co najmniej jedna analiza ma etykietę WYKRYTY z siłą ZWALIDOWANA. Siedem analiz to H1b, H1c, P1-sel, P2-sel, P3-first, P3-last i P5b. Liczba kart rozdzielonych (46 z 99) pochodzi z twojego raportu (plik `leaf_split_leakage.json` nie był czytany).

Rozumowanie, nie sprawdzone w danych:
- H1b, H1c i P3 to testy permutacyjne wyłącznie na TEST. Przeciek TRAIN→TEST ich ważności nie narusza, bo nie używają modelu uczonego na TRAIN.
- P1-sel i P2-sel wybierają marker na TRAIN, ale p liczy się permutacją na TEST. Permutacja w obrębie wiersza pozostaje poprawna niezależnie od tego, jak marker wybrano, więc przeciek osłabia tylko interpretację „odtworzone na nowych kartach”.
- Tylko P5b (H12b) opiera się na modelu dopasowanym do TRAIN. Mój kierunkowy przypuszczalny argument: pamięć słów z kart-sióstr pomaga obu modelom (z regułą i bez), więc przeciek raczej osłabia ΔLL, niż go zawyża. To wymaga potwierdzenia testem podziału po kartach.
- Wniosek 2 jest więc odporny na przeciek, ale „siedem analiz” zawyża liczbę niezależnych dowodów. H1b, H1c, P1-sel i P2-sel opisują ten sam efekt krawędzi wiersza (g/m na końcu, galgant na początku akapitu), P3 jego informacyjną postać, a P5b przekształcenie końca wiersza. To około trzech zjawisk.

Obserwacja: 46 rozdzielonych z 99 kart to dokładnie tyle, ile przy losowym przydziale stron bez uwzględniania kart (oczekiwane 49,5 ± 5,0). Podział ignorował więc kartę w ogóle. Wnioskuję (nie mierzyłem), że przeciek przez bifolia jest co najmniej tak duży, bo według Davis 50 z 52 bifoliów pisała jedna ręka .

### 4. Projekt R17: czego brakuje przed rejestracją

1. **Zbiór danych kodykologicznych.** Draft sam zapisuje, że nie ma mapy składek, bifoliów i rąk. IVTFF zawiera zmienną `$Q`, ale parowanie bifoliów trzeba wziąć z opisu kodykologicznego i zahashować.
2. **Cyrkularność testu kolejności.** Kolejności Layfielda i Davis dla składek 13 (5 bifoliów) i 20 (6) wybrano przez maksymalizację podobieństwa LSA. Test miarą Jaccarda skorelowaną z LSA na tym samym tekście jest wtedy zawyżony nawet bez ciągłości. Rozkład zerowy musi powtarzać tę samą maksymalizację po wszystkich 120 i 720 układach, jak to zrobił Rodríguez Morales. Statystyka nie może też porównywać stałej kolejności z artykułu z permutacjami bez uwzględnienia selekcji.[1][2]
3. **Dwie różne hipotezy.** Podobieństwo kart sprzężonych tłumaczy też produkcja arkusza jako jednostki (jedna ręka, jedna sesja, kopiowanie z ostatniej ukończonej karty, jak zauważył Timm). Dlatego granica wewnątrz bifolium nie rozstrzyga. Rozstrzygać mogą tylko granice między bifoliami w proponowanej kolejności, a ciągłość lokalnego podobieństwa wskazuje kolejność pisania, nie czytania.
4. **Kontrole B5 nie testują pomyłkowego oprawienia.** Plan odróżnia ciągły tekst od tekstów rozłączonych, ale nie od tekstu singulionowego poprawnie ciągłego, rozłożonego następnie w złej kolejności. Rodríguez Morales zaznacza, że takiego rozkładu nie zbudowano. Potrzebne są też kontrole z silną spójnością tematyczną sekcji bez ciągłości strona-do-strony oraz kontrole z tą samą ręką dla różnych tekstów.[2]
5. **Znana kolejność wymaga prawdziwego układu składek.** Pocięcie rękopisów dyplomatycznych na „strony” w repo nie daje fizycznych bifoliów. Do testu zagnieżdżone vs singuliony trzeba kodeksów ze znaną kolacją, jak Auchinleck i AM 619 w preprincie.[2]
6. **Podział po bifoliach potrzebuje mocy.** Przy około 52 bifoliach TEST będzie mały. Zamiast jednego ziarna użyj K-krotnej walidacji po bifoliach i dodatkowo „ręka wyłączona” (leave-one-hand-out), z rozrzutem między podziałami.
7. **Definicje i moc.** Ustal z góry: orientację bifoliów (czy dopuszczasz odwrócenie), miarę wolną od wag częstych słów (daiin, chol), długość okna n, test mocy dla granic między bifoliami, progi „zmiany etykiety” z przedziałami, i przewidywania ilościowe. Część A powinna odejść od P4b/C, dopóki nie przejdzie walidacji. Warto zamiast niej użyć testu niezależności par przez granicę z zachowanymi marginesami oraz bootstrapu blokowego po foliach.

Żaden z tych punktów nie podważa decyzji o rejestracji przed kodem. Po rozbiciu HET, powiększeniu kalibracji i poprawieniu punktów 2–4 R17 będzie solidniejsza niż seria 12.

Citations:
[1] Does page similarity reveal quire structure? A controlled test of the ... https://zenodo.org/records/23688173/files/RodriguezMorales_2026_page_similarity_preprint.pdf?download=1
[2] Is the Voynich Manuscript in the Wrong Order? The New Singulion Hypothesis https://elenigmavoynich.com/en/blog/voynich-manuscript-singulions-page-order-layfield-davis
