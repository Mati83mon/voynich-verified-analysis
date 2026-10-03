# Wyniki negatywne serii 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`)

Publikowane równie szczegółowo jak pozytywne. Liczby: `results/series7/SUMMARY_S7.md` i pliki JSON obok niego.
Błędy implementacji: `IMPLEMENTATION_ERRORS_S7.md` w tym katalogu.

## NS7-1. Solver podstawieniowy nie daje na VMS wyniku „solve-like” w żadnej konfiguracji

22 konfiguracje (11 par wariant|język, które przeszły kalibrację × jednostki U1/U2), 5 ziaren × 3 restarty, ZL3b i IT2a.
Kryterium C1 (G_TEST ≥ τ w ≥ 4/5 ziaren): **0/22**. Mediany G_TEST (ZL3b), od najwyższej: V3·HEB·U2 0,513 i V3·HEB·U1 0,419
(τ = 0,681); V3·ITA·U1 0,329 (τ = 1,068); V2·DEU·U1 0,229 (τ = 0,858); pozostałe 18 ≤ 0,094, w tym 14 ujemnych
(tekst po zastosowaniu klucza solvera pasuje do modelu języka gorzej niż litery losowane z jego częstości). Kryterium C4 („VMS lepszy niż
wszystkie przebiegi zerowe”) formalnie spełnia 7 konfiguracji, ale w 5 z nich G jest ujemne i C4 wynika tylko z tego,
że przebiegi zerowe są jeszcze gorsze (np. V1·ITA: VMS −0,46 wobec maks. zerowego −0,48); pozostałe dwie to V2·DEU·U1
(0,229 wobec 0,158) i V3·HEB·U2 (0,513 wobec 0,456) — obie poniżej τ. Zgodność kluczy
między ziarnami bywa wysoka (np. V2·ARA 1,0) przy G ≈ 0 — stabilne, ale bezużyteczne klucze.

## NS7-2. Cztery pary nie przeszły kalibracji i nie zostały użyte na VMS

| para | powód | liczby |
|---|---|---|
| V2·LAT | (b) i (c): przebiegi zerowe wyżej niż prawdziwe szyfry | G zerowe do 3,285 (BANANA-V), K4 do 3,124; prawdziwe 0,936 |
| V3·LAT | (b) i (c) | G zerowe do 2,038 (NAI-R), K4 do 1,744; prawdziwe 0,935 |
| V3·DEU | (a): odzysk klucza | acc_TEST mediana 0,779 (1/5 ziaren ≥ 0,80) |
| V3·ARA | (a): odzysk klucza | acc_TEST mediana 0,037 (1/5 ziaren ≥ 0,80) |

Hipotezy „szyfr pozycyjny języka niemieckiego/arabskiego” i „szyfr homofoniczny/pozycyjny łaciny” pozostają więc
**nietestowane** tą metodą, a nie odrzucone.

## NS7-3. Miara G jest podatna na zdegenerowane klucze wiele-do-jednego

W przebiegu zerowym V2·LAT na tekście losowym solver przypisał wszystkie 23 jednostki literze `x`; tekst po zastosowaniu
klucza („xxxxxx xxxx xxxxx…”) dostaje G = 3,284 bita/symbol, bo korpus modelu (Pliniusz NH XVI w wydaniu drukowanym) zawiera liczby
rzymskie (`xxx`, `xxu`). To samo zjawisko podnosi przebiegi zerowe V3·LAT. Kalibracja wychwyciła to zgodnie z projektem
(próg τ z przebiegów zerowych), ale **wartość G sama w sobie nie jest miarą jakości odczytu**. Wariant V1 (zachowuje
multizbiór obrazów) jest na to odporny.

## NS7-4. „Zależność sąsiednia” w modelu HMM to współwystępowanie w wierszu, nie kolejność

Δ_dep (B1ind − B1) = 0,160 [0,124; 0,202] w ZL3b i 0,178 w IT2a, ale po przetasowaniu słów **w obrębie każdego wiersza**
(TRAIN i TEST) zostaje 0,105–0,146 we wszystkich 10 ziarnach (NULL-SHUF-10: 10/10, kontrola niezaliczona). Model z
przejściami wykorzystuje skupianie się podobnych klas — w wierszu, akapicie albo na stronie (przejście do początku
wiersza przekracza granicę wiersza, więc tasowanie w wierszach tych poziomów nie rozróżnia) — a nie kolejność słów w wierszu. Efekt zarejestrowany jako „zależność sąsiednia” — niewykryty.

## NS7-5. Sekcja nie zmienia wykrywalnie następstwa klas

Δ_sec = 0,022 [−0,008; 0,050], p_Holm = 0,076 (ZL3b); IT2a 0,023 [0,002; 0,046]. Warunek (i) niespełniony. Permutacja
etykiet sekcji: 10/10 ziaren z Δ ujemnym. W kontrolach z pseudo-sekcjami efekt jest ujemny.

## NS7-6. Klasy HMM są niestabilne; liczba klas oparła się o górną granicę siatki

ARI_seed 0,481 (próg 0,5; BANANA-V 0,367), ARI_half 0,275 (próg 0,4; BANANA-V 0,044), ARI_translit 0,544 (próg 0,4;
dwie BANANA-V 0,062). Z sześciu warunków stabilności niespełnione są trzy: ARI_seed < 0,5, ARI_half < 0,4 oraz przewaga
ARI_seed nad BANANA-V 0,114 < 0,2 → klasy nie mogą być opisywane jako role pozycyjne (opisy klas w `structure.json`
nie są wynikiem tej serii). EM z losowej inicjalizacji kończy w różnych maksimach lokalnych (cele TRAIN 5 restartów B1
dla ZL3b: od −154 686 do −154 190), co obniża ARI_seed niezależnie od danych. K = 16 = górna granica siatki we wszystkich korpusach poza
losowym; krzywa walidacji krzyżowej VMS dalej spadała (11,551 → 11,514 bita/token).

## NS7-7. Żadna rodzina mechanizmów nie odtwarza VMS (część D)

Najlepsze wyniki: D7·DEU 4/16; D1/2·LAT, D3·DEU, D3·HEB, D4·LAT, D4·DEU, D7·LAT i odniesienie losowe D0 po 3/16; Naibbe 2/16;
Naibbe-L 2/16; self-citation (D6) 1/16. Rozstrzygnięcie: **nierozstrzygnięte** (próg 13/16). Cechy, których nie odtworzyła
**żadna** z 26 konfiguracji: F2 (rozrzut długości słów), F8 (powtórzenia sąsiednie), F9 i F10 (efekty początku i końca
wiersza), F12 (reset zależności na granicy wiersza), F16 (lokalne podobieństwo słów). Uwagi do implementacji:
- **D6** dryfuje (średnia długość tokenu na TEST w przedziale replikacji 11–302 glifów zamiast 5) — wada mojej minimalnej
  implementacji reguł Timma 2014; wersja z kontrolą długości (ES7-1, post hoc) odtwarza 2/16 (F1, F3).
- **D7** dokłada do tekstu zapisanego symbolami prywatnymi glify EVA z reguł krawędzi, które przez to są idealnymi
  znacznikami: F9 0,32 i F10 0,18–0,19 wobec 0,188 i 0,077 w VMS — przeszacowanie wynikające z mieszania alfabetów.
- Odniesienie losowe D0 odtwarza 3 cechy (F1, F3, F15) — tyle samo co język naturalny; F15 (gęstość wariantów = 1,0)
  odtwarzają też homofonia i Naibbe, więc nie odróżnia mechanizmów.

## NS7-8. Ilustracje: poziom 2 zablokowany, poziom 1 tylko po zmianie statystyki i z zastrzeżeniem układu strony

- **E-CAL-2 niewykonalna:** pula przednowoczesna z podpisami (Wellcome, bencao) ma 60 obrazów, 52 z etykietą, żadna etykieta
  nie powtarza się w dwóch dziełach (wymagane ≥ 30 zapytań). Dlatego poziom 2 (konkretna roślina) jest zablokowany — nie
  raportuję żadnych kandydatów.
- **E-CAL-1 zaliczona** (ryciny XVIII–XIX w., rodzaj z podpisu): recall@10 0,508 wobec 0,054 przy permutacji, p = 0,001 —
  metoda rozpoznaje ten sam rodzaj w przedstawieniach naturalistycznych; to nie mówi nic o stylizowanych rysunkach VMS.
- **Poziom 1:** istotny tylko przy statystyce marginesu (odchylenie D8): p = 0,002; zarejestrowana pierwotnie statystyka
  odsetka daje p = 0,360; cechy pomocnicze HSV + HOG — p = 0,255 (najbliższa pula MOD-BOT). EUR-MS jest jedyną pulą stron
  rękopisów (pozostałe to druki, malowidła i ryciny); 30 losowych stron VMS spoza sekcji zielnikowej jest przydzielanych
  do EUR-MS w 100% (strony zielnikowe w 73%) — wynik opisuje podobieństwo układu strony rękopisu, nie roślin.
- **Pula CHN nie jest czysto botaniczna:** ok. 20 z 52 podpisów dotyczy ptaków, zwierząt i minerałów („Owl”, „Horse”,
  „Cinnabar”, „Dragon bone” …); jest też strona przedmowy. Dotyczy to zarówno kalibracji E-CAL-2, jak i puli poziomu 1.
- **Pula VMS-H:** 119 ze 129 stron sekcji H (błąd E4: pominięte f65r, f94v bez tekstu akapitowego i 8 podpaneli
  foliałów rozkładanych f90/f95).
- **Niedostępne z tej sesji:** BL Egerton 747, BnF lat. 6823 (Gallica), Leiden VLQ 9 i Or. 289 — porównania z
  najważniejszymi zielnikami (Tractatus de herbis, Pseudo-Apuleius, Dioskurides arabski) nie zostały wykonane.
- Pula EUR-MS: pełna 253 obrazy (173 Hartlieb ok. 1455/60 + 69 Frauenlob 1482–86 + 11 Wellcome); próba poziomu 1 —
  150 (100 + 41 + 9).

## NS7-9. Metody z przeglądu niewdrożone (zadanie A) — dlaczego

CipherGAN / CycleGAN dla danych dyskretnych, seq2seq i „decipherment as regression”, metody języków zaginionych z językiem
pokrewnym, PCFG, VAE/MLM — niewdrożone zgodnie z regułą „maksymalnie dwie metody”; uzasadnienie dla każdej w
`methods/REVIEW.md` §1–3 (wymóg GPU lub milionów przykładów syntetycznych, założona rodzina szyfru lub język pokrewny,
brak granic zdań, brak przewagi nad HMM w predykcji TEST).
