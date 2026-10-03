# Seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`) — wnioski

Wszystkie liczby: [`SUMMARY_S7.md`](SUMMARY_S7.md) (generowane z JSON). Rejestracja `48fab9e` (18:36 UTC) → kod `cd25481`
(20:18 UTC) → obliczenia (od 20:18:34 UTC). Odchylenia D1–D9 zapisane przed obliczeniami, których dotyczą; analiza
ES7-1 jest post hoc i oznaczona. Błędy implementacji: [`negative_results/IMPLEMENTATION_ERRORS_S7.md`](../../negative_results/IMPLEMENTATION_ERRORS_S7.md).

## Wniosek końcowy (reguła R11 §8)

**2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Solver podstawieniowy przeszedł kalibrację dla 11 par (wariant|język) i został zastosowany do VMS w 22 konfiguracjach
(11 par × jednostki U1/U2), w obu transliteracjach. W żadnej konfiguracji VMS nie osiągnął progu „solve-like” τ
(kryterium C1: 0/22). Model HMM wykrył trzy zarejestrowane efekty strukturalne. Żaden wynik nie jest odczytem.

## Co model wykrył

1. **Klasy słów poprawiają przewidywanie tekstu TEST** (część B): o 1,317 bita/token [1,256; 1,380] względem modelu bez
   klas (ZL3b; IT2a 1,387). Kontrola BANANA-10: 0/10. To nie jest cecha szczególna VMS — ten sam efekt mają łacina,
   Dante i oba warianty Naibbe; nie ma go tylko w tekście losowym.
2. **Pozycja w wierszu zmienia następstwo klas** (B): model z pozycją P/F/M/L przewiduje TEST lepiej o 0,107 bita/token
   [0,074; 0,136] (ZL3b; IT2a 0,078 [0,044; 0,106]); po przetasowaniu słów w wierszach efekt znika (NULL-SHUF-10: 0/10,
   wszystkie Δ ujemne). Ten sam efekt mają wersety Dantego (0,107) i Naibbe z regułą krawędzi (0,037), a nie mają go
   łacińska proza ani zwykły Naibbe — to potwierdza wcześniejsze wyniki serii 1–3 (struktura wiersza) inną metodą.
3. **Etykieta ręki pisarskiej zmienia następstwo klas** (B): 0,068 bita/token [0,047; 0,093] (ZL3b; IT2a 0,038
   [0,012; 0,067]); permutacja etykiet rąk między stronami: 0/10. W kontrolach z pseudo-rękami efekt jest ujemny — w tym
   zestawie kontroli to jedyny efekt specyficzny dla VMS.
4. **VMS nie zachowuje się jak proste podstawienie żadnego z pięciu języków** (część C): najwyższe G_TEST (dopasowanie
   sekwencyjne ponad częstości liter) to 0,579 dla wariantu pozycyjnego z modelem hebrajskim (τ = 0,681); 19 z 22
   konfiguracji ma medianę G_TEST ≤ 0,23, a 14 — ujemną (odszyfrowany tekst pasuje do modelu języka gorzej niż losowe litery
   o tych samych częstościach).
5. **Żaden minimalny generator nie odtwarza cech wiersza VMS** (część D): efekty początku i końca wiersza (F9, F10),
   reset zależności na granicy wiersza (F12), powtórzenia sąsiednie (F8), lokalne podobieństwo słów (F16) i rozrzut
   długości słów (F2) nie zostały odtworzone przez **żadną** z 26 konfiguracji (język, podstawienie, homofonia, reguła
   pozycyjna, Naibbe, Naibbe-L, self-citation, hybryda).
6. **Strony zielnikowe VMS są w przestrzeni cech DINOv2 najbliższe stronom europejskich rękopisów zielnikowych** (część E,
   poziom 1): margines 0,025, p = 0,002 — ale **strony VMS bez roślin trafiają tam w 100%**, więc to podobieństwo
   układu strony rękopisu, nie rysunku rośliny (szczegóły i zastrzeżenia niżej).

## Czego model nie wykrył

1. **Odczytu.** 0/22 konfiguracji spełnia C1; kryteria C5–C7 nie były nawet uruchamiane (warunek C1).
2. **Stabilnych klas słów.** ARI między restartami 0,481 (próg 0,5), między połówkami TRAIN 0,275 (próg 0,4); tylko zgodność
   ZL3b–IT2a (0,544 na 516 typach) przekracza próg. Klasy nie mogą być opisywane jako „role pozycyjne”.
3. **Zależności kolejności słów w wierszu.** Δ_dep = 0,160 jest duże, ale po przetasowaniu słów w wierszach zostaje
   0,105–0,146 we wszystkich 10 ziarnach: to współwystępowanie klas w obrębie wiersza (skupianie się podobnych słów),
   nie kolejność sąsiadów.
4. **Wpływu sekcji** na następstwo klas: ZL3b 0,022 [−0,008; 0,050], p_Holm = 0,076 (w IT2a dolna granica > 0).
5. **Zwycięskiego mechanizmu.** Najlepsza konfiguracja odtwarza 4/16 cech (hybryda język niemiecki + reguła pozycyjna +
   reguła krawędzi); rozstrzygnięcie: **nierozstrzygnięte** (żaden model nie odtwarza ≥ 13/16 cech).
6. **Podobieństwa konkretnych roślin.** Kalibracja E-CAL-2 (przedstawienia przednowoczesne) jest niewykonalna — w dostępnej
   puli bencao żadna etykieta rośliny nie powtarza się w dwóch dziełach — więc poziom 2 jest zablokowany. Poziomu 3
   (gatunek) seria nie wykonuje.

## Czego absolutnie nie wolno z tego wnioskować

1. **Że VMS „nie jest” łaciną, włoskim, niemieckim, hebrajskim albo arabskim.** Wykluczony jest tylko wąski model: podstawienie
   jednostek EVA (pojedynczych znaków lub ze złożonymi `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh`) na litery tych konkretnych
   korpusów, monoalfabetyczne, homofoniczne albo zależne od pozycji w słowie. Inne jednostki (sylaby, kody słów),
   nomenklatory, nulle, transpozycje, inne ortografie i inne języki nie były testowane.
2. **Że VMS „jest szyfrem”, „jest językiem” albo „jest bełkotem”.** Część D jest nierozstrzygnięta; żadna rodzina nie
   odtwarza nawet jednej trzeciej cech.
3. **Że klasy HMM to części mowy, morfemy czy kategorie znaczeniowe.** Klasy są niestabilne; nie mają etykiet i nie wolno
   ich nadawać.
4. **Że ręce pisarskie piszą „inną gramatyką”.** Efekt dotyczy etykiet rąk z transliteracji, które częściowo pokrywają się
   z sekcjami i językami Currier; to statystyka następstwa klas, nie dowód różnych autorów ani języków.
5. **Że ilustracje VMS pochodzą z tradycji europejskich zielników, z określonego okresu lub miejsca, albo że przedstawiają
   określone gatunki.** Wynik poziomu 1 jest istotny tylko po zmianie statystyki (odchylenie D8, zapisane przed
   obliczeniem na podstawie testu syntetycznego); statystyka zarejestrowana pierwotnie daje p = 0,36, cechy pomocnicze
   (HSV + HOG) — p = 0,25, a strony VMS bez roślin są przydzielane tak samo jak zielnikowe. Pula EUR-MS to głównie
   dwa rękopisy z Heidelbergu (1455–1486). Najważniejsze zielniki referencyjne (Egerton 747, BnF lat. 6823, Leiden VLQ 9,
   Leiden Or. 289) były z tej sesji niedostępne.
6. **Że hipoteza self-citation (Timm i Schinner) została obalona.** Zarejestrowany generator D6 był moją minimalną
   implementacją reguł z Timm 2014 i dryfował (średnia długość słowa ok. 20 glifów zamiast 5); wersja z kontrolą długości
   (ES7-1, post hoc) odtwarza 2/16 cech. To ocena mojej implementacji, nie algorytmu autorów.
7. **Że wynik bliski progu (V3 z modelem hebrajskim, G_TEST 0,39–0,58 wobec τ = 0,681) to „trop hebrajski”.** Wariant
   pozycyjny ma na VMS 75–94 jednostek rozszerzonych (ZL3b, U1/U2) i dużą swobodę dopasowania; nawet Naibbe osiąga w nim 0,456. Wynik poniżej
   progu jest wynikiem negatywnym.
8. **Że G powyżej zera oznacza „częściowe odczytanie”.** Kalibracja pokazała, że G jest podatne na zdegenerowane klucze
   wiele-do-jednego: tekst losowy odszyfrowany jako „xxxx xxx…” dostaje z łacińskim modelem G = 3,28, bo korpus Pliniusza
   zawiera liczby rzymskie. Dlatego próg τ wyznacza się z przebiegów zerowych, a nie z wartości bezwzględnej.

## Ograniczenia, które trzeba czytać razem z wynikami

- TEST VMS (92 folia) był używany do ewaluacji w seriach 1–6; w tej serii nie służył do dopasowania żadnego modelu.
- K w modelu HMM osiągnęło górną granicę siatki (16) dla wszystkich korpusów poza tekstem losowym; krzywa walidacji
  dalej spadała (ZL3b 11,551 → 11,514 bita między K = 12 i 16). Większe K mogłoby zmienić wielkości efektów.
- Progi stabilności ARI ustalono a priori bez kalibracji.
- Kontrole jednodokumentowe (łacina, Dante, Naibbe) mają bootstrap po akapitach, VMS — po stronach (D1).
- D3, D4, D7 używają liczby symboli z kalibracji (D2), bo S = 18 typów glifów VMS jest mniejsze niż każdy alfabet; D7
  dokłada glify EVA do tekstu w innym alfabecie, co zawyża jego efekty krawędzi (F9 0,32 wobec 0,19 w VMS).
- Korpus LM dla łaciny (Pliniusz NH XVI, ok. 9 tys. słów) jest mały i zawiera liczby rzymskie; łacina nie przeszła
  kalibracji dla V2 i V3.
- Pula „Wellcome” traktuje każdy rekord obrazu jako osobne dzieło (D5); w E-CAL-1 1 z 219 par dodatnich to prawie duplikat.
