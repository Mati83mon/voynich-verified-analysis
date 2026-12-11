# Rejestracja R19 — seria 15: rysunek rośliny bez pisma a tekst strony (poprawiony test serii 14)

Data: 2026-12-11. Rejestracja przed kodem serii 15; bramka jak w seriach 8–14 (commit rejestracji jest przodkiem commitu
kodu, tekst zarejestrowany jest bajtowym prefiksem pliku, czyste katalogi kodu na starcie etapu, skróty danych).
Wejście: przegląd Perplexity projektu R18 (`docs/s14_review/PERPLEXITY_REVIEW_2026-12-11.md`), odpowiedź
(`docs/s14_review/REVIEW_RESPONSE.md`) i decyzja właściciela repozytorium („najpierw poprawka obraz–tekst”, 2026-12-11).
Turniej mechanizmów przesunięty do serii 16 (projekt `docs/s16_proposal/TOURNAMENT_DRAFT.md`). Seria 15 nie zawiera próby
odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- Seria 14 (obraz całej strony, bo „wycinek” serii 7 to w 118/119 stron cała strona — ES14-1, I6): T1 S-A 0,0758
  (p_Holm 0,0435), S-B 0,5802 (p_Holm 0,0102), zero w warstwach język × ręka. Te liczby znam.
- **Prototyp maskowania (nierejestrowany, ujawniony):** na 8 stronach (f1v, f2r, f9v, f25v, f33v, f44r, f56r, f94r)
  pobranych z IIIF w rozdzielczości 1024 px stroiłem algorytm oddzielenia rośliny od pisma, oglądając wyłącznie obrazy
  (bez żadnego tekstu transliteracji i bez żadnej statystyki związku). Kolejne wersje: (1) maska farby + atrament stykający
  się z farbą — gubiła łodygi; (2)–(4) wykrywanie wierszy pisma — zawodne; (5) farba jako zarodek + dołączanie kresek
  atramentu stykających się z rośliną + usunięcie tła spoza strony; (6) prostokąt kadru liczony bez pasa 60 px przy
  krawędzi strony. Wersja 6 jest zamrożona w §2. Skrypty prototypu nie wchodzą do repozytorium; ich logika jest opisana
  niżej w całości. W prototypie część kwiatów rysowanych samym atramentem (f2r) i fragmenty krawędzi kart zostają lub
  znikają — to sprawdzi kontrola jakości (§3).
- Środowisko: `facebook/dinov2-small` rewizja `ed25f3a31f01632728cabb09d1542f84ab7b0056`, torch 2.15.0+cpu,
  transformers 5.27.1. Sprawdziłem, że ten zestaw odtwarza zapisane wektory `dino_full` serii 7 dla 3 stron (kosinus 1,0;
  maks. różnica 1,5·10⁻⁸).
- Nie liczyłem żadnej statystyki związku na nowych wektorach (nie istnieją).

## 1. Pytanie (węższe niż w R18)

Czy podobieństwo przedstawień roślin, po usunięciu pisma z obrazu, współzmienia się z podobieństwem tekstu stron ponad
to, co zachowuje zero utrzymujące strukturę rękopisu (składka, język, ręka, kolejność stron w składce)? Wynik dodatni nie
rozstrzyga „treść kontra mistyfikacja”; wynik ujemny nie rozstrzyga „opis rośliny kontra brak opisu”.

## 2. Obrazy (zamrożone)

- Strony: 119 rekordów `pool == "VMS-H"` z `results/series7/illustrations/features_meta.json` (te same co w serii 14),
  obraz z adresu rekordu z `!512,512` zamienionym na `!1024,1024` (IIIF Beinecke). Plik obrazu nie trafia do repozytorium;
  SHA-256 każdego pliku zapisywany w wynikach.
- **Maska rośliny** (stałe w pikselach dla obrazu o dłuższym boku 1024):
  1. Tło spoza karty: składowe spójne (8) pikseli o jasności HSV V ≤ 0,30 stykające się z krawędzią obrazu, poszerzone
     o 15 px.
  2. Karta: największa składowa V > 0,30 po domknięciu 25 px, domknięcie 61 px, erozja 15 px; wnętrze = karta po erozji
     o dalsze 20 px, bez tła z pkt 1. Kolor pergaminu (L*, a*, b*) = mediana po karcie.
  3. Farba: piksele wnętrza o odległości (a*, b*) od pergaminu > 10; składowe < 60 px odrzucone.
  4. Kreski: próg adaptacyjny Gaussa (blok 31, C = 6) na kanale L (0–255), L < L_perg − 20, poza farbą.
  5. Roślina: start = farba; 3 iteracje: dołącz każdą składową kresek, która ma piksel w odległości ≤ 4 px od bieżącej
     rośliny. Domknięcie 9 px, przecięcie z wnętrzem. Odrzuć składowe rośliny, które w > 50% leżą w pasie 25 px przy
     brzegu wnętrza, są paskami (krótszy bok / dłuższy < 0,12 i dłuższy > 0,25 rozpiętości wnętrza) albo mają < 0,2%
     powierzchni wnętrza.
  6. Pismo (warstwa kontrolna): kreski z pkt 4, które nie weszły do rośliny.
- **IMG-P (główny):** piksele poza rośliną oraz piksele rośliny podobne do pergaminu (|L − L_perg| < 15 i odległość
  (a*, b*) < 10) → stały kolor RGB (196, 180, 150). Kadr: percentyle 0,5–99,5 współrzędnych pikseli rośliny leżących poza
  pasem 60 px przy brzegu wnętrza, margines 3%; dopełnienie do kwadratu stałym kolorem; 224 × 224 (INTER_AREA).
- **IMG-B (kontrola zakłócająca — sama warstwa pisma):** stały kolor (196, 180, 150), piksele pisma z oryginalnym kolorem;
  kadr = prostokąt wnętrza karty; kwadrat; 224 × 224.
- Wektory: DINOv2-small, rewizja jak w §0, CLS po normalizacji warstwowej (`pooler_output`), wejście jak w serii 7
  (`illustration_analysis.embed.Dino`), normalizacja L2. Pomocniczo: IMG-F = wektory `dino_full` z serii 7 (cała strona).

## 3. Kontrola jakości obrazów (przed jakąkolwiek statystyką związku)

- Etap `images` tworzy plansze kontrolne (dla każdej strony: oryginał, IMG-P, IMG-B) i zapisuje maski.
- Ocena według stałej instrukcji (ocenia autor analizy, model językowy — nie jest to ocena niezależna ani ślepa wobec
  hipotezy; jest ślepa wobec wyników związku, których jeszcze nie ma). Dla każdej strony:
  `text` 0 = brak glifów w IMG-P, 1 = pojedyncze glify lub mniej niż jeden wiersz, 2 = co najmniej jeden pełny wiersz albo
  blok pisma; `plant` 0 = główne części rośliny obecne, 1 = brak dużej części (około 1/3 lub więcej), 2 = roślina w
  zasadzie nieobecna albo inny obiekt; `edge` 0/1 = widoczny pasek krawędzi karty; `multi` = liczba osobnych roślin (1 / 2+).
  Oceny w `data/s15_qc/qc_labels.json`, commit przed etapem `check`.
- Wyłączenie z analizy głównej: `text` = 2 lub `plant` = 2. Analiza czułości: dodatkowo bez `plant` = 1.
- Jeśli wyłączonych jest > 20% stron (> 23), decyzja = NIEROZSTRZYGNIĘTE (wejście nieadekwatne), statystyki tylko
  opisowo. Algorytm maski można zmienić **najwyżej raz**, wyłącznie na podstawie plansz, przed etapem `check`, jako
  odstępstwo dopisane do tej rejestracji (wtedy plansze i oceny powstają od nowa).

## 4. Kontrola wizualna sąsiadów (V-CHECK, opis, bez wpływu na decyzję)

40 stron losowanych z analizowanych (ziarno `S15-VCHECK`). Dla każdej: kotwica IMG-P, kandydat NN (najbliższy w IMG-P
wśród partnerów dozwolonych, §5) i kandydat losowy (inny partner dozwolony), w losowej kolejności A/B. Klucz zapisywany do
pliku, którego skrót SHA-256 jest commitowany przed oceną; oceniający (autor) wybiera, który kandydat jest botanicznie
bardziej podobny (kształt liści, korzeń, kwiaty, pokrój), bez otwierania klucza. Oceny w `data/s15_vcheck/ratings.json`,
commit przed odsłonięciem klucza. Wynik: odsetek wyborów NN, przedział CP, p jednostronne dwumianowe (H0: 0,5).

## 5. Tekst i statystyki (jak w R18, ze zmianami zaznaczonymi)

- Tekst: ZL3b, tokeny bez UNK. T1 (główna): TF-IDF typów po usunięciu 50 najczęstszych typów całego VMS; IDF po wszystkich
  stronach VMS; kosinus. Pomocnicze: T2 = zbiór pierwszych tokenów akapitów (Jaccard; raport odsetka par z Jaccardem 0),
  T2p = **pierwszy token strony** (zmiana: osobny wariant „nazwa na początku opisu”; podobieństwo = kosinus profili bigramów
  znaków `<w>`), T3 = bigramy glifów (jak R18). Strona bez tekstu → błąd.
- Pary dozwolone: strony z różnych składek i tego samego języka Currier (A lub B). To wyklucza tylko pary w obrębie
  składki i ogranicza część lokalnych zależności.
- **S-A:** Spearman podobieństwa obrazu i tekstu na parach dozwolonych. **S-B:** dla strony z ≥ 5 partnerami dozwolonymi
  wybór partnera najbliższego wizualnie i jego ranga tekstowa w tym samym zbiorze partnerów (odsetek partnerów o mniejszym
  podobieństwie tekstu + połowa remisów); strony równe wagi; S-B = średnia.

## 6. Zera (zmiana)

- Bloki: strony analizowane tej samej składki, tego samego języka i tej samej ręki, w kolejności folio.
- **N-CS (główne):** w każdym bloku o rozmiarze n ≥ 3 przesunięcie cykliczne przypisania wektorów obrazu o k ~ U{0..n−1}
  i z prawdopodobieństwem 1/2 odbicie kolejności; blok n = 2: zamiana z prawdopodobieństwem 1/2; n = 1: strona nieruchoma.
  Zachowuje skład składek i autokorelację obrazów wzdłuż kolejności w bloku. Raport: liczba bloków, rozmiary, strony
  nieruchome, liczba różnych przypisań.
- N-Q (pomocnicze): dowolna permutacja w blokach. N-S14 (porównawcze): permutacja w warstwach język × ręka (jak R18).
- p = (1 + #{zero ≥ obs}) / (1 + n); VMS: 10 000 losowań; kontrole: 1000 na ziarno. Holm po S-A i S-B, α = 0,01.

## 7. Kontrole (przed decyzją na VMS; stosują całą procedurę z N-CS)

Siła wg R16 A1 (osie nominalna i tolerancji, α = 0,01) liczona osobno dla S-A i S-B; wymaganie: co najmniej OGRANICZONA
dla obu. Raportowany też odsetek alarmów pełnej reguły (obie p_Holm < 0,01).

- **K1 (proste zero):** 1000 ziaren (`S15-K1|i`): tokeny stron analizowanych tasowane między stronami w obrębie bloków
  (§6), z zachowaniem liczby tokenów na stronę; obraz prawdziwy.
- **K-SS (wspólna struktura bez związku na poziomie strony):** 1000 ziaren (`S15-KSS|i`): syntetyczne wektory obrazu
  zamiast prawdziwych, tekst prawdziwy. Model w przestrzeni 20 głównych składowych prawdziwych IMG-P: średnie składek
  μ_q, reszty w blokach jako proces AR(1) wzdłuż kolejności w bloku ze współczynnikiem φ (połączona korelacja reszt
  sąsiednich stron w blokach) i innowacjami N(0, (1 − φ²) Σ) (Σ = kowariancja reszt); powrót do przestrzeni wektorów,
  normalizacja L2. Obraz i tekst dzielą strukturę składek i kolejności, ale nie mają związku na poziomie strony.
- **K2 (tekst z reguł):** 1000 ziaren generatora samokopiowania R18 §4 (bez zmian parametrów), obraz IMG-P prawdziwy.
- **K3 (moc, warianty):** 1000 ziaren na wariant; grupy k = 20 z k-średnich na IMG-P (scikit-learn, `n_init = 10`,
  `random_state` z ziarna); token-„nazwa” spoza słownika VMS: EXACT m = 1, EXACT m = 2 (m wstawień na stronę w losowych
  pozycjach), NOISY m = 2 (każde wstawienie z p = 0,5 zmienione jedną operacją z tabeli edycji R18), PARTIAL m = 2 (token
  dostaje losowe 50% stron grupy), MISMATCH m = 2 (30% stron przypisanych do losowej innej grupy). Moc = odsetek ziaren,
  w których działa pełna reguła wykrycia. Raport: liczba grup łączących ≥ 2 składki w tym samym języku. Ograniczenie
  zapisane z góry: grupy pochodzą z tej samej reprezentacji, którą mierzy test (moc optymistyczna).

## 8. Decyzja (T1 × IMG-P, N-CS)

- **WYKRYTA ZGODNOŚĆ** — p_Holm < 0,01 dla S-A i S-B, kontrole K1, K-SS i K2 zaliczone. Sformułowanie: „wykryto zgodność
  podobieństwa obrazu rośliny (po usunięciu pisma) i tekstu, niewyjaśnioną przez zastosowane kontrole”.
- **NIEWYKRYTA** — w przeciwnym razie, przy zaliczonych K1, K-SS, K2 i mocy EXACT m = 2 ≥ 0,8. Sformułowanie: „nie wykryto
  związku tą reprezentacją i procedurą; w symulacji procedura wykrywała z mocą X model …” (dla każdego wariantu K3).
- **NIEROZSTRZYGNIĘTE** — pozostałe przypadki (w tym > 20% stron wyłączonych w §3).
- Wyniki pomocnicze, bez decyzji: IMG-B × T1 (czy sama warstwa pisma „przewiduje” tekst), IMG-F × T1 pod N-CS (czy trend
  serii 14 przetrwa zero zachowujące strukturę), T2, T2p, T3, zera N-Q i N-S14, analiza czułości bez `plant` = 1,
  korelacja częściowa S-A z kontrolą podobieństwa IMG-B.
- Przy wykryciu: 20 par z innych składek o największym iloczynie rang podobieństwa IMG-P i T1, z ich wspólnymi typami —
  opisowo, bez interpretacji.

## 9. Przewidywania

1. Kontrola jakości wyłącza ≤ 10 stron.
2. K1, K-SS i K2: siła ZWALIDOWANA dla S-A i S-B.
3. Moc: EXACT m = 2 ≥ 0,8; NOISY ≥ 0,8; MISMATCH < 0,8.
4. VMS T1 × IMG-P: decyzja NIEWYKRYTA.
5. IMG-F × T1 pod N-CS: p_Holm ≥ 0,01 dla obu statystyk.
6. V-CHECK: NN wybrany w ≥ 60% ocen.

## 10. Kolejność etapów

`images` (pobranie, maski, plansze, wektory; commit) → oceny jakości (commit) → `vcheck` (plansze, skrót klucza; commit)
→ oceny V-CHECK (commit) → `vreveal` → `check` (strony po kontroli jakości, bloki, liczby przypisań, model K-SS; commit)
→ `calibrate` (commit) → `vms` (wymaga zacommitowanych `check` i `calibrate`) → `report`.
