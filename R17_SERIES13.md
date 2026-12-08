# Rejestracja R17 — seria 13: podział bez przecieku między kartami, test kolejności bifoliów (singuliony), domknięcie serii 12

Data: 2026-12-08. Rejestracja przed kodem serii 13; bramka jak w seriach 8–12 (commit rejestracji jest przodkiem commitu
kodu, tekst zarejestrowany jest bajtowym prefiksem pliku, czyste katalogi kodu na starcie etapu, skróty danych).
Wejście: trzeci przegląd zewnętrzny (`docs/s13_review/PERPLEXITY_REVIEW3_2026-12-08.md`), projekt
`docs/s13_proposal/R17_DRAFT.md`, decyzja właściciela repozytorium („A + B + C”, 2026-12-08). Seria 13 nie zawiera próby
odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- Wszystkie wyniki serii 1–12 na TEST (podział stron, ziarno 1912) są znane. Projekt jest sekwencyjny.
- Podział 1912 rozdziela recto i verso 46 z 99 kart (`results/series12/exploratory/leaf_split_leakage.json`).
- Struktura kodykologiczna jest w już zahashowanym pliku `data/raw/ZL3b-n.txt` (zmienne strony IVTFF): `$Q` — składka,
  `$B` — numer bifolium w składce, `$F` — karta w składce, `$P` — strona w składce, `$H` — ręka wg Davis. Sprawdzone przed
  rejestracją (jedno zapytanie, bez testów): 52 bifolia, `$Q`/`$B` spójne dla wszystkich stron o tym samym rdzeniu,
  dwa bifolia z mieszaną ręką (H1 = 57|66; T2 = 104|115, gdzie 115r nie ma `$H`). Składka M (f75–f84) — 5 bifoliów,
  20 stron z tekstem, 6821 tokenów; składka T (f103–f116) — 6 bifoliów, 23 strony z tekstem, 10 893 tokeny.
- Layfield i Davis, „Singulion Structure and the Voynich Manuscript”, *Digital Medievalist* 19 (2026). Przeczytany
  tekst PDF (kopia: `https://ic.unicamp.br/~stolfi/EXPORT/papers/by-tag/papers/voynich/general/projects/voynich/docs/2026-layfield-davis-2331.pdf`),
  Tabele 5, 14, 15 i §§ 9, 16, 46, 50–54. Proponowane kolejności bifoliów (tylko bifolia, bez odwracania):
  składka 13 (= M): 77|82, 78|81, 75|84, 76|83, 79|80 (średnia „facing” 0,461 → 0,517, „+12,1%”); druga najlepsza
  76|83, 77|82, 79|80, 75|84, 78|81 (0,494); składka 20 (= T): 105|114, 104|115, 106|113, 107|112, 108|111, 103|116
  (0,438 → 0,526, „+20%”). Kolejności wybrano jako maksimum po wszystkich 120 / 720 permutacjach bifoliów, bez rozkładu
  zerowego. Reprezentacja: ZL 2a, dokumenty ~40 słów, TF-IDF, LSA k = 75, kosinus, heurystyczne słowa funkcyjne.
  Kolejność czytania w singulionie (§ 16): „folio 1v would be followed by its conjoint, folio 8r”.
- Rodríguez Morales, preprint Zenodo 23688173 (27 X 2026). PDF jest **nieczytelny** dla narzędzia pobierania (zwraca dane
  binarne). Znam tylko stronę rekordu: procedura odtwarza znaną kolejność, gdy tekst jest ciągły; TF-IDF i Jaccard działają
  równie dobrze; „+12,1%” i „+20%” leżą między 9. a 14. percentylem zera bez ciągłości; rozkładu przy źle oprawionych
  singulionach z ciągłością nie zbudowano. Kodeksów kontrolnych (Auchinleck, AM 619 4to) **nie mam** i nie zdobędę ich w tej
  sesji (brak tekstów i kolacji w dostępnych źródłach). Zamiast nich — kolacja syntetyczna z tekstów o znanej kolejności,
  zapisana niżej jako słabsza forma walidacji.
- Seria 12: N niezwalidowane w HET/MASK; HET łączy trzy zmiany (efekt folio, modele A/B, rozkłady pozycyjne π_F/π_P/π_L).

## 1. Dane

`data/raw/ZL3b-n.txt` (zmienne stron), korpusy kontrolne z `data/controls/` (już zahashowane). Nowy plik danych:
`data/codicology/layfield_davis_2026.json` — kolejności z Tabel 5, 14, 15 artykułu, z adresem i numerami paragrafów;
dopisany do `data/SHA256SUMS` w commicie rejestracji. Nowe pliki podziałów (`data/split/bifolium_split.json`,
`data/split/leaf_split.json`) powstają deterministycznie z ZL3b i ziaren zapisanych niżej, w etapie `splits`, i są
commitowane przed etapem `test`.

Jednostki: **karta** = rdzeń numeru folio (f67r1, f67v2 → f67); **bifolium** = (`$Q`, `$B`); ręka bifolium = najczęstsza
`$H` jego stron; warstwa = (`$I`, `$L`) pierwszej strony bifolium z tekstem (jak w 1912, ale dla bifolium).

## 2. Część A — wyniki bez przecieku między kartami

A1. **Podział główny po bifoliach** (ziarno 2027, `random.Random`): w każdej warstwie bifolia sortowane po (składka,
numer), tasowane, pierwsze ⌊n/2⌋ do TEST. **Podział po kartach** (ziarno 2028) — to samo dla kart.
A2. **Testy** (budżety produkcyjne serii 12; TRAIN/TEST z A1, bifolia): H1a, H1b, H1c (E, permutacja 10 000);
P1-sel, P2-sel (wybór markera na TRAIN, permutacja 10 000 na TEST); P3-first, P3-last (U, 2000); H8b (G, 10 000, grupy
folio); H11 (trafność − średnia losowych słowników, 1000 słowników, p wobec losowych); P5a, P5b (ΔLL z pełnym blokowym CV
serii 12, bootstrap 1000). Kryteria efektu jak w seriach 1–3 i 12: H1 E ≥ progu R1 (2/3/3); P1/P2 E ≥ progu R5; P3 U ≥
progu R5; H8b G ≥ 0,05, dolna granica > 0 i G ≥ 2 × max G kontroli z serii 2 (wartość zapisana); H11 Δ ≥ 0,10; P5 ΔLL > 0
i dolna granica > 0. Rodzina Holma: 11 testów, α = 0,01.
A3. **Kalibracja na podziale A1**: 1000 ziaren NULL-SHUF (tasowanie w wierszu TRAIN i TEST, `S13-BNS|i`) i 1000 BANANA
(`S13-BBAN|i`, wybór markerów na TRAIN kontroli), wszystkie 11 testów z budżetem z A2. Siła wnioskowania wg R16 A1 (dwie
osie, α = 0,01, gorsza z kontroli); obok każda liczba k/n z CP (ciągła kolumna). Etykiety wg R16 A2.
A4. **Pięciokrotna walidacja po bifoliach** (warstwowa, ziarno 2029) i **ręka wyłączona** (TEST = bifolia ręki h, h = 1…5;
testy wymagające obu części — tylko gdy są dane): te same testy z budżetem A2. Opisowo: rozrzut efektów, liczba fałd z
kryterium i p < 0,01. Bez kalibracji (opis, nie decyzja).
A5. **Badanie przecieku**: 200 losowych podziałów stron (procedura 1912, ziarna `S13-PG|i`) i 200 losowych podziałów
bifoliów (procedura A1, `S13-BG|i`); dla testów zależnych od TRAIN — E (P1-sel, P2-sel), G (H8b), Δ (H11, 100 losowych
słowników), ΔLL (P5a, P5b; pełne CV, bez bootstrapu) — średnia różnica (strony − bifolia) z przedziałem bootstrapu po
podziałach (2000). Werdykt: „przeciek zawyża” (dolna > 0), „przeciek zaniża” (górna < 0), „różnicy nie wykryto”.
A6. **Zjawiska**: E1 glif krawędzi wiersza (H1a, H1b, H1c, P1-sel, P2-sel), E2 informacja glif–pozycja (P3-first,
P3-last), E3 przekształcenie krawędzi (P5a, P5b), E4 model z pozycją (H8b), E5 słownictwo a sekcja (H11). Raport podaje
liczbę zjawisk z co najmniej jednym wykryciem o sile ZWALIDOWANA — osobno od liczby wierszy i analiz.
A7. P4b/kryterium C **nie wchodzi** do części A (seria 12: metoda niezwalidowana).

## 3. Część B — kolejność bifoliów w składkach M i T

B1. **Kolejność czytania singulionu** X|Y (X < Y): Xr, Xv, Yr, Yv (strony bez tekstu w ZL3b pomijane). **Przejście** między
kolejnymi bifoliami k → k+1: ostatnia strona z tekstem bifolium k i pierwsza strona z tekstem bifolium k+1. Bez
odwracania bifoliów (jak u Layfielda i Davis). Wynik kolejności S(o) = średnia podobieństw K − 1 przejść.
B2. **Miary**: S1 (główna) — kosinus wektorów TF-IDF typów słów całej strony, po usunięciu 50 najczęstszych typów korpusu
(VMS: wszystkie strony VMS; kontrola: wszystkie strony danego tekstu), IDF = log(N stron / df) w tym korpusie; S2 —
Jaccard zbiorów typów po tym samym usunięciu.
B3. **Statystyka**: Z_gap = (max_o S(o) − średnia_o S(o)) / sd_o S(o) po wszystkich K! kolejnościach (120 dla M, 720 dla T),
czyli **cała optymalizacja powtarzana w każdej replice zera**. Opisowo: ranga kolejności obecnej (bifolia według
zewnętrznego folio), ranga kolejności L-D, odległość Kendalla najlepszej kolejności od L-D.
B4. **Zera (brak ciągłości między bifoliami), 1000 replik każde:**
- N1 — VMS: K losowych bifoliów (bez zwracania) z bifoliów języka B spoza badanej składki, każde z ≥ 2 stronami tekstu
  (te same strony, ten sam alfabet i ten sam rejestr, brak ciągłości przez konstrukcję);
- N2 — ten sam tekst, bloki rozłączne: K bloków po 4 strony, każdy z losowego miejsca tekstu kontrolnego, odstęp między
  kolejnymi blokami w tekście ≥ 1 blok (spójność tematyczna bez ciągłości strona–strona);
- N3 — różne teksty tego samego języka: każde bifolium = 4 kolejne prawdziwe strony innego rękopisu niemieckiego korpusu
  dyplomatycznego (rękopisy `deu` z ≥ 4 stronami), losowy początek (kontrola „ten sam rejestr, różne teksty”).
**Strony kontrolne.** (i) Teksty ciągłe z `data/controls/sources/` (Dante, Gesta Romanorum, Apicius, Pliniusz NH 16,
szyfrogram Naibbe NH 16): słowa = ciągi liter (małe litery), strony o długościach stron badanej składki w kolejności
czytania. (ii) Rękopisy niemieckie korpusu dyplomatycznego: prawdziwe strony (`page_index`). Tekst wchodzi do N2 i P1 dla
składki, gdy mieści 2K − 1 bloków (teksty ciągłe: liczba słów; rękopisy: liczba stron ≥ 4(2K − 1)); z rękopisów niemieckich
— 10 o największej liczbie stron spełniających warunek. Teksty niespełniające warunku są wypisane z powodem.
B5. **Moc (kolacja syntetyczna z ciągłością)**: P1 — K kolejnych bloków (ciągły tekst) z losowego początku tekstu
kontrolnego, następnie losowo „źle oprawione”. Miary: odsetek replik z Z_gap powyżej 97,5. percentyla N2 tego samego tekstu
(moc), odsetek replik, w których najlepsza kolejność = prawdziwa (odtworzenie), średnia odległość Kendalla.
B6. **Decyzja** (S1, dla M i T): p_q = max(p_N1, p_N2, p_N3), gdzie p = (1 + #{zero ≥ obs}) / (1 + n), a p_N2 i p_N3 to
największe p po tekstach kontrolnych; Holm po dwóch składkach, α = 0,05. **CIĄGŁOŚĆ WYKRYTA**, gdy p_Holm < 0,05 i średnia
moc (B5) ≥ 0,5; **NIEWYKRYTA**, gdy p_Holm ≥ 0,05 i moc ≥ 0,5; **NIEROZSTRZYGNIĘTE (moc < 0,5)** w pozostałych
przypadkach. Nawet przy CIĄGŁOŚĆ WYKRYTA wynik nie rozstrzyga między singulionami czytanymi w innej kolejności a
kolejnością pisania arkuszy (uwaga z przeglądu, pkt 3); wnioskiem może być tylko „podobieństwo między bifoliami w
najlepszej kolejności jest większe niż bez ciągłości”.
B7. **Opis (bez decyzji)**: podobieństwo stron sprzężonych (Xv–Yr) vs stron naprzeciwległych między bifoliami w obecnej
oprawie, w obrębie ręki, dla każdej składki z ≥ 3 bifoliami; to samo na kolacji syntetycznej P1 i N2.

## 4. Część C — domknięcie serii 12

C1. **Rozbicie HET**: warianty HET-F (tylko efekt folio), HET-L (tylko modele języków A/B), HET-P (tylko rozkłady
pozycyjne π_F, π_P, π_L); komórki `line` × {RESET, PARTIAL, NONE} × {LARGE, SMALL}; R = 1000 (`S13-VAL|…`); prawda z 20
prób przy 20× i przy 40× (B = 200). Dla HET (wszystko) z serii 12 — prawda przy 40× w tych samych komórkach. Raport:
pokrycie (dolna adj_w, górna C) z CP, **obciążenie** (średnia estymaty − prawda 20×) dla adj_w, adj_a i C, **SD estymaty**
i **średni błąd z przedziału** (połowa szerokości / 1,96), **prawda 40× − prawda 20×** z SE. Status rodziny każdego wariantu
wg reguły B6 serii 12. Składnik „psuje N”, gdy rodzina jego wariantu jest NIEZWALIDOWANE.
C2. **Kalibracja produkcyjna 5000 ziaren** (podział 1912): H1a, H1b, H1c, P1-sel, P2-sel, P3-first, P3-last, H8b, P5a-CV,
P5b-CV — ziarna 1000–4999 w tych samych rodzinach co w serii 12 (`S12-PNS`, `S12-PBAN`; pierwsze 1000 z serii 12). Siła
z 5000 ziaren zastępuje siłę z 1000 dla tych wierszy. H4 z budżetem produkcyjnym (10 000 permutacji): 1000 ziaren
`S13-H4NS`, `S13-H4BAN`.
C3. **RR**: scenariusze wykonalne RR ∈ {1,25; 1,45} × σ ∈ {0; 0,5} (R = 1000, jak R16 E1); status rodziny RR na
{1,0; 1,25; 1,45; 1,5}.

## 5. Przewidywania (przed obliczeniem)

1. A: H1b, H1c, P1-sel, P3-first, P3-last i P5b mają kryterium spełnione na podziale bifoliów.
2. A5: przeciek zawyża Δ H11 i E P1/P2-sel; dla ΔLL P5 różnicy nie wykryto.
3. B: ciągłości nie wykryto w żadnej składce (S1); moc dla M < 0,5.
4. B: najlepsza kolejność S1 ≠ kolejność L-D w obu składkach.
5. C1: HET-P — NIEZWALIDOWANE; HET-F — NIEZWALIDOWANE tylko przez małe teksty; HET-L — co najmniej CZĘŚCIOWO.
6. C2: przy 5000 ziarnach H1a i H8b mają siłę ZWALIDOWANA.
7. C2: H4 z budżetem produkcyjnym — NIEWYSTARCZAJĄCA.
8. C3: rodzina RR pozostaje ZWALIDOWANE.

## 6. Wniosek końcowy (reguła)

Seria 13 nie zawiera próby odczytu. Wniosek projektu: **2**, jeśli co najmniej jeden efekt strukturalny VMS ma etykietę
WYKRYTY z siłą ZWALIDOWANA **na podziale po bifoliach** (A1–A3); w przeciwnym razie **1** dla warstwy strukturalnej.
Część B nie zmienia tej reguły (dotyczy kolejności, nie struktury tekstu).

## 7. Czego seria 13 nie zrobi (otwarte, z powodem)

Kontrola na kodeksach o znanej kolacji fizycznej (Auchinleck, AM 619 4to) — brak tekstów i kolacji w dostępnych źródłach;
odtworzenie LSA Layfielda i Davis (k = 75, listy słów funkcyjnych tylko jako obrazy w artykule); metoda przedziału P4b
odporna na heterogeniczność (wymaga wyniku C1); kalibracja solverów serii 7–9, reguła 13/16 z selekcją, łączny profil
miar, walidacja H0 przez ludzi, testy równoważności — jak w R16 §11.

## 8. Etapy, bramka, odtworzenie

`python -m analysis.run_series13 --stage <etap>`: `regress` (testy A2 na podziale 1912 odtwarzają wartości zapisane w
seriach 1–3 i 12: H1 E i p, P1/P2/P3 E/U, H8b G, H11 Δ, ΔLL pełnego CV) → `splits` (A1, A4; commit plików podziałów przed
`test`) → `test` (A2 na podziale bifoliów i kart) → `calibrate` (A3) → `folds` (A4) → `leakage` (A5) → `order` (B) →
`het` (C1) → `prodcal` (C2) → `rr` (C3) → `report`. Etap `report` wymaga zacommitowanych wyników wszystkich etapów.
`PYTHONHASHSEED=0`; cache w `results/series13/cache/`; `tools/reproduce_series13.sh`; pełny `pytest` przed oddaniem.

## Odstępstwa

(dopisywane poniżej)
