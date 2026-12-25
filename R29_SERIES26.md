# Rejestracja R29 — seria 26: formy pozycyjne znaków na skanach (ręczne ramki)

Data: 2026-12-25. Rejestracja przed commitem kodu serii 26. Bramka jak w seriach 8–24. Wejście: przegląd własny
`docs/s26_proposal/SELF_REVIEW.md` (S1–S17), pilot `docs/s26_proposal/pilot.py` → `pilot.json`, studium wykonalności
serii 25 (`docs/s25_proposal/FEASIBILITY.md`). Seria 26 nie zawiera próby odczytu.

## 0. Ujawnienie

SELF_REVIEW S1. Moduły `methods/s26_glyphs.py` i `methods/s26_shapes.py` powstały przed rejestracją (pilot ich
używa); wchodzą w commicie kodu po niej. Oznaczenia wykona człowiek (autor projektu), który zna pytanie badawcze.

## 1. Pytanie

Czy ten sam znak transliteracji EVA (ZL3b) ma inny kształt zależnie od pozycji w słowie (pierwszy I, środkowy M,
ostatni F)? Jeśli tak, czy różnica jest kategorialna (jak między dwoma różnymi znakami), czy stopniowa (jak zwykła
zmienność pisma ręcznego)?

## 2. Dane

- Skany: Beinecke MS 408, IIIF w pełnej rozdzielczości, strony f58r, f58v, f103r, f105r, f107r, f111r (te same co w
  serii 25). SHA-256 (plik JPEG z `<usługa>/full/full/0/default.jpg`):
  - f58r `2897cf3214d13176c9d708a9f4f9030752a50922271ade7286c0c2cd73b811fd` (usługa …/iiif/2/1006188)
  - f58v `7319cd29982e6ac56192d02b8546a4b65aace9f2e65f3c782a1c019a94d3b3fc` (…/1006189)
  - f103r `28a65644ebf9a16dc41c073e6535117d924765fae6af474dbd1e3fe2b167beda` (…/1006254)
  - f105r `0401750e6d83ed74cd4fea79f99c2aba5e2c8dcd90ed0f2641be81c7b722e82f` (…/1006258)
  - f107r `eb97d7b784be55eaa92781031d3ccefc3e37f9eda41314a9ed996e711a041a58` (…/1006262)
  - f111r `12ea5325dcdc68d0ea9480bb369d1d95b4dc3accd1ff0d9b84beea8827cfdf31` (…/1006266)
  Skany nie trafiają do repozytorium; analiza odmawia pracy przy innym skrócie.
- Transliteracja: `data/raw/ZL3b-n.txt`, tylko tekst akapitów (typ P), 276 wierszy na sześciu stronach.
- Instancje kwalifikujące się: słowo nie pierwsze i nie ostatnie w wierszu, oba sąsiednie separatory pewne ('.'),
  słowo z samych małych liter EVA, co najmniej dwie jednostki. Jednostki: 'cth', 'ckh', 'cph', 'cfh', 'ch', 'sh' po
  jednej, reszta po literze. Pozycja: I pierwsza, F ostatnia, M pozostałe.
- Próbkowanie: dla każdego porównania 60 instancji na klasę; kwoty stron jednakowe w obu klasach (po jednej instancji na
  stronę po kolei, f58r → f111r, do wyczerpania mniejszej dostępności na stronie); losowanie bez zwracania, ziarna
  `R29|<porównanie>|A|<strona>` i `R29|<porównanie>|B|<strona>` (`analysis.stats.rng_for`).
- Kolejka zadań: unikalne instancje wszystkich porównań (827) w losowej kolejności (`R29|QUEUE`); 40 ukrytych
  powtórzeń instancji z pierwszej połowy (`R29|DUP`), wmieszanych w drugą połowę (`R29|DUPPOS`); razem 867 zadań.
  Projekt (wiersze, porównania, zadania, skany) to deterministyczny JSON o SHA-256
  `00b16664b11b890232bfd9fa7e3591b7940077617848ea48ea5b0b07d89ce19c`; kod po rejestracji musi go odtworzyć.

## 3. Porównania

Testowe (rodzina Holma):
- C1 o: I vs M; C2 y: I vs F; C3 d: I vs M; C4 l: I vs F; C5 a: I vs M; C6 ch: I vs M.

Kontrole (poza rodziną):
- KP (dodatnia): a-M vs o-M — dwa różne znaki o podobnym kształcie w tej samej pozycji;
- KN1 (ujemna): instancje o-M z C1 podzielone na losowe połowy warstwowo po stronach (`R29|KN1_oM_split|<strona>`);
- KN2 (ujemna): instancje y-F z C2 tak samo (`R29|KN2_yF_split|<strona>`).

## 4. Oznaczanie (narzędzie HTML)

- Samodzielny plik HTML ze skanami osadzonymi bajt w bajt, lista zadań w kolejności z §2.
- Faza A: dla każdego wiersza transliteracji (kolejno) kliknięcie początku wiersza na skanie, w połowie wysokości
  pierwszego znaku; wiersz niewidoczny można pominąć.
- Faza B: dla każdego zadania narzędzie pokazuje pas wiersza i słowo z podświetloną jednostką; oznaczający klika słowo
  w podglądzie i w powiększeniu rysuje prostokąt obejmujący cały znak (z ogonkami i zawijasami), bez sąsiednich znaków.
  Pominięcie z powodem: (1) nie mogę znaleźć słowa, (2) skan nie zgadza się z transliteracją, (3) znak nieczytelny lub
  uszkodzony.
- Wynik: JSON ze skrótem projektu, kliknięciami wierszy i ramkami (współrzędne w pikselach pełnego skanu). Plik
  zostaje zatwierdzony w `data/s26/` z wpisem w `data/SHA256SUMS` przed etapem analizy.

## 5. Cechy i test

- Atrament: skala szarości, próg adaptacyjny (Gauss, blok 51, C 15). Maska znaku = atrament w ramce bez składowych
  < 12 px (liczonych w ramce), przycięta do zakresu atramentu. Pusta maska → instancja nieważna.
- Wysokość wiersza h strony: mediana dodatnich różnic y między kolejnymi klikniętymi początkami wierszy; co najmniej
  10 par.
- 337 cech: szerokość/h, wysokość/h, pole/h², wysokość/szerokość, liczba składowych, wypełnienie, 7 log-momentów Hu,
  HOG 324 (maska dopełniona do kwadratu, 32×32, 9 orientacji, komórki 8×8, bloki 2×2, L2-Hys).
- Statystyka: średnie AUC z 10 powtórzeń warstwowej 5-krotnej walidacji krzyżowej (ziarna podziału 0–9);
  standaryzacja i regresja logistyczna L2 (C = 0,1) dopasowane w części uczącej każdej fałdy.
- p z 1000 permutacji etykiet (`R29|PERM|<porównanie>`): p = (1 + liczba AUC_perm ≥ AUC_obs) / 1001.
- Do analizy wchodzi pierwsze oznaczenie instancji; ukryte powtórzenia służą tylko do zgodności.

## 6. Bramki narzędzia i decyzja

Bramki (każda niespełniona → cała seria NIEROZSTRZYGNIĘTE (narzędzie); porównania raportowane opisowo):
- G1: KP AUC ≥ 0,90 i p < 0,05;
- G2: KN1 i KN2 p ≥ 0,01;
- G3: co najmniej 30 par powtórzeń z obiema ramkami, mediana IoU ≥ 0,50;
- G4: wysokość wiersza wyznaczalna na wszystkich sześciu stronach.

Porównanie z < 45 ważnymi instancjami w którejś klasie → NIEROZSTRZYGNIĘTE (w rodzinie Holma z p = 1).
Dla pozostałych, z p skorygowanym metodą Holma na sześciu porównaniach testowych:
- KATEGORIALNA: p_Holm < 0,05 i AUC ≥ 0,90;
- STOPNIOWA: p_Holm < 0,05 i AUC < 0,90;
- BRAK RÓŻNICY: p_Holm ≥ 0,05.

## 7. Opis zarejestrowany z góry (bez wpływu na decyzję)

- ES26-1: dla każdego porównania d Cohena sześciu cech skalarnych (B względem A).
- ES26-2: pole ramki / h² według klas (d Cohena) — czy oznaczający rysował ramki inaczej w różnych pozycjach.
- ES26-3: pominięcia według klas i powodów; czas na zadanie; rozkład IoU powtórzeń.
- ES26-4: AUC tylko z 13 cech skalarnych i tylko z HOG (bez permutacji).
- Przebieg na sucho przed danymi: losowe ramki na prawdziwych skanach (ziarno `R29|DRY`), te same porównania, 199
  permutacji — sprawdzenie, że potok działa i nie daje różnic bez sygnału.

## 8. Granice wniosku

- STOPNIOWA jest oczekiwana w każdym piśmie ręcznym (sąsiedztwo, zamaszyste końce słów) i nie jest dowodem na formy
  pozycyjne systemu pisma.
- KATEGORIALNA oznacza, że EVA prawdopodobnie łączy w jeden znak dwa kształty zależne od pozycji. Nie odróżnia
  alografu systemu pisma od stałego nawyku pisarza i nie jest odczytem. Dalszy krok wymagałby nowej rejestracji
  (ponowna transliteracja z rozdzielonym znakiem i powtórzenie cech F1–F19).
- BRAK RÓŻNICY: przy 60 + 60 wykrywalne są mniej więcej różnice AUC ≥ 0,65–0,70; mniejszych seria nie wyklucza.
- Oznaczający nie jest zaślepiony na pozycję (SELF_REVIEW S5).
- Wniosek końcowy projektu pozostaje „2” (struktura tak, odczyt nie) niezależnie od wyniku.

## 9. Przewidywania (oceniane po wyniku)

1. G1 spełniona.
2. G2 spełniona.
3. G3 spełniona.
4. C2 (y I/F) istotne (STOPNIOWA albo KATEGORIALNA).
5. Co najmniej 3 z 6 porównań testowych istotne.
6. Co najwyżej 1 porównanie KATEGORIALNA.

## 10. Kolejność

1. Commit R29 (ten plik) i `docs/s26_proposal/`.
2. Commit kodu: moduły serii 26, generator zadań i narzędzia HTML, runner `analysis/run_series26.py`, testy.
3. Etap `design` (odtworzenie skrótu projektu), etap `dryrun`.
4. Oznaczanie przez człowieka; commit pliku z oznaczeniami w `data/s26/`.
5. Etapy `analyse`, `report`; sprawdzenie wniosków; odtworzenie w czystym klonie.

## Odstępstwa

### D1 (2026-12-25, przed oznaczeniami): reguła losowych ramek przebiegu na sucho

Pierwszy przebieg na sucho (§7) losował ramki jednostajnie w obszarze 12–92% szerokości i 3–97% wysokości strony.
257 z 827 ramek (31%) trafiło w pusty pergamin, więc każde porównanie miało mniej niż 45 ważnych instancji i potok nie
został sprawdzony. Zmiana: ramkę losuje się ponownie z tego samego strumienia `R29|DRY`, aż zawiera atrament (najwyżej
50 prób; inaczej błąd). Liczba ponownych losowań trafia do `dryrun.json`. Przebieg na sucho nie zawiera oznaczeń ani
pozycji znaków, więc zmiana nie korzysta z żadnej informacji o wyniku; reguły decyzji (§6) bez zmian.

### D2 (2026-12-25, przed oznaczeniami): próg ważności dla kontroli ujemnych

§6 wymaga co najmniej 45 ważnych instancji w klasie. Kontrole ujemne KN1 i KN2 to połowy jednej klasy po około 30
instancji, więc nigdy nie spełniłyby tego progu, bramka G2 nie mogłaby przejść, a seria zawsze kończyłaby się
NIEROZSTRZYGNIĘTE (narzędzie). Wykrył to przebieg na sucho po D1. Zmiana: próg to 75% wylosowanej liczebności klasy,
zaokrąglone w górę (dla 60 nadal 45; KN1 30/30 → 23/23; KN2 31/29 → 24/22). Dla porównań testowych i KP nic się nie
zmienia. Zmiana nie korzysta z żadnej informacji o oznaczeniach (jeszcze nie istnieją).
