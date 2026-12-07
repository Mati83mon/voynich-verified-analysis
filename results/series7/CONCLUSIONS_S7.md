# Seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`) — wnioski

> **Dopisek serii 11 (2026-12-07):** aktualny status każdego wyniku tej serii (etykieta, siła kalibracji, niezależność danych, dopuszczalny wniosek) — [`results/series11/STATUS_TABLE.md`](../series11/STATUS_TABLE.md); poprawione sformułowania — [`results/series11/TERMINOLOGY_ERRATA.md`](../series11/TERMINOLOGY_ERRATA.md). Tekst poniżej jest zapisem historycznym; gdzie mówi „VMS nie zachowuje się jak…”, obowiązuje „solver/dekoder nie odzyskał … w skalibrowanych warunkach”.

Liczby: [`SUMMARY_S7.md`](SUMMARY_S7.md) (generowane z JSON) i pliki JSON w tym katalogu (część liczb poniżej, np. zakresy
z kontroli, krzywe walidacji, liczby jednostek, pochodzi wprost z JSON). Rejestracja `48fab9e` (18:36 UTC) → kod `cd25481`
(20:18 UTC) → obliczenia (od 20:18:34 UTC). Odchylenia D1–D9 zapisane przed policzeniem jakiejkolwiek statystyki,
której dotyczą (D9 — po przerwanym przebiegu E, który zbudował pule, ale nie policzył żadnej statystyki); analiza ES7-1
jest post hoc i oznaczona (zacommitowana ok. 3 min po zapisaniu wyników D — kolejność oglądania deklaruję, git jej nie
dowodzi). Błędy implementacji E1–E7: [`negative_results/IMPLEMENTATION_ERRORS_S7.md`](../../negative_results/IMPLEMENTATION_ERRORS_S7.md).

## Wniosek końcowy (reguła R11 §8)

**2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Solver podstawieniowy przeszedł kalibrację dla 11 par (wariant·język) i został zastosowany do VMS w 22 konfiguracjach
(11 par × jednostki U1/U2), w obu transliteracjach. W żadnej konfiguracji VMS nie osiągnął progu „solve-like” τ
(kryterium C1: 0/22). Model HMM wykrył trzy z pięciu zarejestrowanych efektów strukturalnych. Żaden wynik nie jest odczytem.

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
4. **VMS nie zachowuje się jak proste podstawienie w żadnej z 11 skalibrowanych par** (część C): najwyższe G_TEST
   (dopasowanie sekwencyjne ponad częstości liter) w ZL3b to 0,579 (jedno ziarno; w IT2a 0,591) dla wariantu pozycyjnego
   z modelem hebrajskim, przy progu τ = 0,681; 19 z 22 konfiguracji ma medianę G_TEST ≤ 0,23, a 14 — ujemną (tekst po
   zastosowaniu klucza solvera pasuje do modelu języka gorzej niż litery losowane z jego częstości).
5. **Żaden minimalny generator nie odtwarza cech wiersza VMS** (część D): efekty początku i końca wiersza (F9, F10),
   reset zależności na granicy wiersza (F12), powtórzenia sąsiednie (F8), lokalne podobieństwo słów (F16) i rozrzut
   długości słów (F2) nie zostały odtworzone przez **żadną** z 26 konfiguracji (odniesienie losowe D0; język naturalny ≡
   podstawienie monoalfabetyczne D1/2; homofonia D3; reguła pozycyjna D4; Naibbe D5; Naibbe-L D5L; self-citation D6;
   hybryda D7 — każda z dostępnymi językami).
6. **Strony VMS są w przestrzeni cech DINOv2 najbliższe puli stron rękopiśmiennych** (część E, poziom 1): strony
   zielnikowe przydzielone do EUR-MS w 73%, margines 0,025, p = 0,002 — ale EUR-MS jest **jedyną** pulą stron rękopisów
   (pozostałe to druki, malowidła i ryciny), a 30 stron VMS **bez roślin** trafia tam w 100% (częściej niż zielnikowe).
   To podobieństwo układu strony rękopisu, nie rysunku rośliny (zastrzeżenia niżej).

## Czego model nie wykrył

1. **Odczytu.** 0/22 konfiguracji spełnia C1; kryteria C5–C6 nie były uruchamiane (warunek C1).
2. **Stabilnych klas słów.** Z sześciu warunków stabilności niespełnione są trzy: ARI między restartami 0,481 (< 0,5),
   ARI między połówkami TRAIN 0,275 (< 0,4) i przewaga ARI między restartami nad tekstem losowym 0,114 (< 0,2). Zgodność
   ZL3b–IT2a (0,544 na 516 typach) i pozostałe przewagi nad tekstem losowym są spełnione. Klasy nie mogą być opisywane
   jako „role pozycyjne”.
3. **Zależności kolejności słów w wierszu.** Δ_dep = 0,160 jest duże, ale po przetasowaniu słów w obrębie wierszy zostaje
   0,105–0,146 we wszystkich 10 ziarnach. Model z przejściami wykorzystuje skupianie się podobnych klas (w wierszu,
   akapicie albo na stronie — tasowanie w wierszach tego nie rozróżnia), a nie kolejność sąsiadów.
4. **Wpływu sekcji** na następstwo klas: ZL3b 0,022 [−0,008; 0,050], p_Holm = 0,076 (w IT2a dolna granica > 0).
5. **Zwycięskiego mechanizmu.** Najlepsza konfiguracja odtwarza 4/16 cech (D7: niemiecki + reguła pozycyjna + reguła
   krawędzi); rozstrzygnięcie: **nierozstrzygnięte** (żaden model nie odtwarza ≥ 13/16 cech).
6. **Podobieństwa konkretnych roślin.** Kalibracja E-CAL-2 (przedstawienia przednowoczesne) jest niewykonalna: w dostępnej
   puli Wellcome z tradycji bencao (60 obrazów, 52 z podpisem) żaden podpis nie powtarza się w dwóch dziełach, a ok. 20
   podpisów nie dotyczy roślin (ptaki, zwierzęta, minerały, np. „Owl”, „Cinnabar”, „Dragon bone”). Poziom 2 jest więc
   zablokowany; kalibracja naturalistyczna E-CAL-1 przeszła, ale sama nie wystarcza. Poziomu 3 (gatunek) seria nie wykonuje.

## Czego absolutnie nie wolno z tego wnioskować

1. **Że VMS „nie jest” łaciną, włoskim, niemieckim, hebrajskim albo arabskim.** Nie znaleziono tylko wąskiego modelu:
   podstawienia jednostek EVA (pojedynczych znaków albo ze złożonymi `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh`) na litery
   tych konkretnych korpusów, w 11 skalibrowanych parach — monoalfabetycznego dla wszystkich pięciu języków,
   homofonicznego dla włoskiego, niemieckiego, hebrajskiego i arabskiego, pozycyjnego dla włoskiego i hebrajskiego.
   Homofonia łaciny oraz reguła pozycyjna dla łaciny, niemieckiego i arabskiego **nie były testowane** (kalibracja
   niezaliczona). Inne jednostki (sylaby, kody słów), nomenklatory, nulle, transpozycje, inne ortografie i inne języki
   również nie były testowane. Brak wyniku nie jest wykluczeniem.
2. **Że VMS „jest szyfrem”, „jest językiem” albo „jest bełkotem”.** Część D jest nierozstrzygnięta; żadna rodzina nie
   odtwarza nawet jednej trzeciej cech.
3. **Że klasy HMM to części mowy, morfemy czy kategorie znaczeniowe.** Klasy są niestabilne; nie mają etykiet i nie wolno
   ich nadawać.
4. **Że ręce pisarskie piszą „inną gramatyką”.** Efekt dotyczy etykiet rąk z transliteracji, które częściowo pokrywają się
   z sekcjami i językami Currier; to statystyka następstwa klas, nie dowód różnych autorów ani języków.
5. **Że ilustracje VMS pochodzą z tradycji europejskich zielników, z określonego okresu lub miejsca, albo że przedstawiają
   określone gatunki.** Wynik poziomu 1 jest istotny tylko po zmianie statystyki (odchylenie D8, zapisane przed
   obliczeniem na podstawie testu syntetycznego); statystyka zarejestrowana pierwotnie daje p = 0,360, cechy pomocnicze
   (HSV + HOG) — p = 0,255, a strony VMS bez roślin są przydzielane do tej samej puli jeszcze częściej niż zielnikowe.
   Pula EUR-MS w próbie poziomu 1 to 100 stron Cod. Pal. germ. 311, 41 stron Cod. Pal. germ. 583 (Heidelberg,
   1455–1486) i 9 obrazów Wellcome. Najważniejsze zielniki referencyjne (Egerton 747, BnF lat. 6823, Leiden VLQ 9,
   Leiden Or. 289) były z tej sesji niedostępne. Pula VMS-H obejmuje 119 ze 129 stron sekcji H (błąd E4).
6. **Że hipoteza self-citation (Timm i Schinner) została obalona.** Zarejestrowany generator D6 był moją minimalną
   implementacją reguł z Timm 2014 i dryfował (średnia długość słowa ok. 20 glifów zamiast 5); wersja z kontrolą długości
   (ES7-1, post hoc) odtwarza 2/16 cech. To ocena mojej implementacji, nie algorytmu autorów.
7. **Że wynik bliski progu (V3 z modelem hebrajskim, G_TEST 0,39–0,58 w ZL3b wobec τ = 0,681) to „trop hebrajski”.**
   Wariant pozycyjny ma na VMS 75–94 jednostek rozszerzonych (ZL3b, U1/U2) i dużą swobodę dopasowania; nawet Naibbe
   osiąga w nim 0,456. Wynik poniżej progu jest wynikiem negatywnym.
8. **Że G powyżej zera oznacza „częściowy odczyt”.** Kalibracja pokazała, że G jest podatne na zdegenerowane klucze
   wiele-do-jednego: tekst losowy, któremu solver przypisał same `x`, dostaje z łacińskim modelem G = 3,28, bo korpus
   Pliniusza zawiera liczby rzymskie. Dlatego próg τ wyznacza się z przebiegów zerowych, a nie z wartości bezwzględnej.

## Ograniczenia, które trzeba czytać razem z wynikami

- TEST VMS (92 folia) był używany do ewaluacji w seriach 1–6; w tej serii nie służył do dopasowania żadnego modelu.
- K w modelu HMM osiągnęło górną granicę siatki (16) dla wszystkich korpusów poza tekstem losowym; krzywa walidacji
  dalej spadała (ZL3b 11,551 → 11,514 bita między K = 12 i 16). Większe K mogłoby zmienić wielkości efektów.
- Progi stabilności ARI ustalono a priori bez kalibracji; EM z losowej inicjalizacji kończy w różnych maksimach lokalnych
  (cele TRAIN 5 restartów B1 dla ZL3b: od −154 686 do −154 190), co obniża ARI między restartami niezależnie od danych.
- Kontrole jednodokumentowe (łacina, Dante, Naibbe) mają bootstrap po akapitach, VMS — po stronach (D1); kontrole
  obcięte do całych akapitów mają rozmiary od 4 514 / 4 440 (LAT-P) do 19 166 / 15 814 tokenów (NAI-R, NAI-L).
- Kalibracja solvera: teksty jawne nie dłuższe niż VMS (słowa TRAIN/TEST: LAT 12 962 / 10 605, HEB 15 940 / 13 041,
  ARA 17 217 / 14 086, ITA 18 375 / 15 034, DEU 19 136 / 15 690); nie obejmuje warunków właściwych VMS (21–30 jednostek
  EVA, usunięte tokeny nieczytelne).
- D3, D4, D7 używają liczby symboli z kalibracji (D2), bo S = 18 typów glifów VMS jest mniejsze niż każdy alfabet; D7
  dokłada glify EVA do tekstu w innym alfabecie, co zawyża jego efekty krawędzi (F9 0,32 wobec 0,19 w VMS).
- Korpus LM dla łaciny (Pliniusz NH XVI, ok. 9 tys. słów) jest mały i zawiera liczby rzymskie; łacina nie przeszła
  kalibracji dla V2 i V3.
- Pula „Wellcome” traktuje każdy rekord obrazu jako osobne dzieło (D5); w E-CAL-1 1 z 219 par dodatnich to prawie duplikat.
