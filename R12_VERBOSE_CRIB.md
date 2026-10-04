# R12_VERBOSE_CRIB — pre-rejestracja serii 8 (rejestracja R12): dekoder szyfru rozwlekłego i criby z wnętrza manuskryptu

**Chronologia.** Ten plik jest commitowany **przed** napisaniem kodu produkcyjnego serii 8 i przed jakimkolwiek
obliczeniem rejestrowanym (VMS, teksty kalibracyjne R12, kontrole, criby na VMS). Plik jest append-only: późniejsze
zmiany tylko jako „Odchylenie D1, D2…” dopisane na końcu, z datą, powodem i informacją, czy powstały przed czy po
obejrzeniu wyników części, której dotyczą. Odchylenie po obejrzeniu wyników VMS nie może zmienić reguły decyzji tej części.

**Zakres (wybór użytkownika, maksymalnie dwie metody):**
- **Metoda A — dekoder szyfru rozwlekłego (VD):** słowo VMS → 1–2 litery tekstu jawnego (rodzina Naibbe). Kalibracja na
  Naibbe o znanym kluczu (K4) i na uogólnionym szyfrze rodziny Naibbe z losowymi tablicami (K5); potem VMS, tylko z
  modelami języka, które zaliczyły kalibrację. Języki: łacina, włoski, niemiecki, hebrajski, arabski (te same korpusy co R11).
- **Metoda B — criby z wnętrza manuskryptu (w stylu przypadków „Astra”, 2026):** etykiety zodiaku, nazwy miesięcy i znaków
  jako criby; testy H-K1 (etykiety jako stały kod dni) i H-K2 (izomorfy nazw na właściwej stronie, wspólny klucz);
  mapa warunków (crib, mechanizm, weryfikator), których VMS nie spełnia.

Nie zakładam, że tekst jest łaciną, hebrajskim, językiem naturalnym, szyfrem podstawieniowym ani mistyfikacją: hipoteza
„szyfr rozwlekły w języku ℓ” jest jedną z testowanych hipotez, a nie założeniem.

**Bramka.** `python -m analysis.run_series8` odmawia pracy, gdy: (a) commit wprowadzający ten plik nie jest przodkiem
(różnym) commitu, który dodał `analysis/run_series8.py`; (b) tekst tego pliku z commitu rejestracji nie jest prefiksem
obecnego pliku; (c) drzewo robocze ma niezacommitowane zmiany w kodzie (`analysis/`, `methods/`, `calibration/`,
`controls/`, `cribs/`, `tools/`); (d) skróty `data/SHA256SUMS` się nie zgadzają.

**Odtworzenie jednym poleceniem.** `python -m analysis.run_series8 --all` (wszystkie etapy) i
`bash tools/reproduce_series8.sh` (środowisko + etapy + raport).

---

## 0. Co wiedziałem przed rejestracją (ujawnienie)

1. **Wyniki serii 1–7** na tym samym podziale TRAIN/TEST (m.in. seria 7: solver podstawieniowy V1–V3 bez wyniku
   „solve-like” na VMS w 22 konfiguracjach; Naibbe i Naibbe-L odtwarzają 2/16 cech VMS; NS7-1…NS7-9). Zbiór TEST był
   używany do ewaluacji serii 1–7, nigdy do dopasowania modeli tej serii. Ograniczenie, nie TEST „nietknięty”.
2. **Źródła (przegląd S8-A):**
   - Przypadki „Astra” (wrzesień 2026): GPT-6 Astra — wiadomość Enigmy MVUEH z 10.07.1941 (archiwum Crypto Cellar
     Research od 2005; crib „ROSENOW ROSENOW”, symulator Enigmy i bomba napisane przez model; rzadkie przeniesienie wirnika)
     oraz wiadomość ADFGVX z 27.11.1918 (klucz TRUPPENVERSCHIEBUNG znany z akt, formalnie obowiązujący od 9.12.1918;
     treść potwierdzona dziennikiem HMS Canterbury). Źródła: blog B. Schneiera, drweb.de, The Neuron (adresy w §12).
     Wspólny wzorzec: **znany mechanizm** (skończona przestrzeń kluczy, symulator), **crib** w znanym miejscu,
     **niezależny weryfikator** (jednoznaczny tekst w znanym języku, zgodny z zewnętrznym zapisem).
   - Naibbe (Greshko 2025, Cryptologia; kod w `third_party/naibbe/`, bez zmian): respacing tekstu jawnego na unigramy
     i bigramy liter, sześć tablic wybieranych kartami (wagi 20/8/8/8/4/4 z 52), unigram → słowo, bigram →
     prefiks + sufiks; 23 litery (a–z bez j, k, w; J→I, K→C, W→UU).
   - Kryptoanaliza szyfrów homofonicznych z modelem n-gramowym (Knight i in. 2006; Ravi & Knight 2011; Berg-Kirkpatrick
     & Klein 2013), segmentacja morfologiczna MDL (Morfessor, Creutz & Lagus 2002/2007).
   - Nazwy miesięcy na stronach zodiaku: dopisane pismem łacińskim po ukończeniu manuskryptu, „rodzaj francuskiego”
     (oksytański / północnofrancuski); odczyty E. Schwerdtfegera cytowane przez S. Baxa (2014): mars, aberil, may/mayÿ,
     yony/yong, jolliz (?), augst, sepembr/septembr (?), octembre, novembre, decebre. Komentarze ZL3b podają „Mars”
     (f70v2), „Abril” (f70v1), „May” (f71v).
3. **Inspekcja strukturalna VMS (bez żadnej statystyki testowej):** nagłówki i komentarze stron zodiaku w ZL3b; liczby
   etykiet `Lz` na stronach: f70v2 30, f70v1 15, f71r 15, f71v 15, f72r1 15, f72r2 29, f72r3 30, f72v3 30, f72v2 30,
   f72v1 30, f73r 30, f73v 30 (razem 299); liczby tokenów (wszystkie loci, bez `UNK`) na stronach zodiaku: ZL3b 127, 85,
   90, 99, 104, 112, 160, 115, 106, 100, 95, 98 (razem 1291), IT2a razem 1299; zapisy f57v (pierścień z sekwencją 17
   symboli ×4, rzadkie glify @169–@172) i f116v (tylko `oror sheey` w EVA, reszta pismem łacińskim, komentarz ZL3b
   „valsch vbren so nim gaf mich o”); strony z „key-like sequence” w komentarzach ZL3b: f1r, f49v, f57v, f58r, f66r, f76r,
   f116v. Obejrzałem obrazy Beinecke stron zodiaku (płótna 127–134, 1600 px) i powiększenie podpisu miesiąca na f73r
   (czytam „nove(m)bre” z kreską skrótu — to nie jest odczyt paleograficzny). **Nie liczyłem** powtórzeń etykiet, żadnych
   dopasowań izomorficznych ani żadnego dekodowania na tekście VMS.
4. **Prototyp S8-B (wykonalność; wyłącznie dane nierejestrowane):** model języka (LM) i tekst jawny brane z połówek
   **korpusów LM** (DEU: korpus dyplomatyczny o parzystym indeksie; HEB, ARA: rękopisy o nieparzystym indeksie;
   ITA: Inferno → LM, Purgatorio → tekst jawny; LAT: połówki Pliniusza, „LATP”, tylko 10 000 / 7000 tokenów); szyfry K4 i
   K5 z ziarnami prototypu. **Nie użyłem** tekstów jawnych kalibracji R12 (Gesta + Apicius, Paradiso, DEU nieparzyste,
   HEB/ARA parzyste), BANANA-V, NAI-R, NAI-L ani VMS. Kod prototypu: `docs/s8_prototypes/` (commitowany razem z tym
   plikiem). Ustalenia, które ukształtowały parametry §3.3:
   - przy znanej (wyroczni) segmentacji tokenów solver homofoniczny łamie Naibbe-ITA na długości VMS (19 136 / 15 690
     tokenów): 99,9% liter TEST;
   - segmentacja MDL (≤ 2 morfy, leksykony U / P / S, start z losowych punktów podziału) trafia 94% tokenów TRAIN
     Naibbe-ITA; start „wszystko jako unigram” utyka w minimum lokalnym (0 zmian);
   - korpus dyplomatyczny łaciński (skróty, liczby rzymskie) dał klucz zdegenerowany (G_TEST 1,52 przy prawdzie 0,12) —
     dlatego kara KL za odchylenie rozkładu liter od unigramów LM i czyste korpusy LM;
   - wyszukiwanie klucza jest wąskim gardłem: pojedynczy restart wyżarzania Metropolisa trafia w poprawny klucz z
     prawdopodobieństwem od 0 do ~100% zależnie od przypadku i ustawień (ARA wymagał startu zachłannego i β = 3; ITA i
     DEU startu z rang, β = 2, c = 0,3; LATP 1/12–4/32 restartów), a nietrafione restarty kończą w „płynnych nonsensach”
     (tekst wyglądający na niemiecki, niezwiązany z prawdą). Poprawny klucz **zawsze** miał wyższy cel niż te optima —
     to problem wyszukiwania, nie modelu. Parallel tempering sam trafił 7/8 na czterech trudnych przypadkach, ale w
     szerszej walidacji zawiódł na K4 DEU (ziarna 777, 5), K5 DEU 1 i K5 ARA 3, które rozwiązywała siatka wyżarzań;
     dlatego runda 0 łączy obie metody (§3.3). Walidacja (12 wyżarzań + 2 PT): 7/8 przypadków z CER ≤ 0,20;
     konfiguracja końcowa (16 + 2): 3/4 (K5 DEU 1 nadal CER 0,79; K4 DEU 11: 0,097; K5 DEU 3: 0,066; K5 LATP 2: 0,034).
     Przewiduję więc ryzyko niezaliczenia (a) dla DEU (odzysk ≈ 75–90% przebiegów). CER udanych przypadków: Naibbe-ITA
     0,06, Naibbe-DEU 0,09–0,11, Naibbe-LATP 0,12 (TRAIN 10 000 tokenów), K5: 0,01 (ITA), 0,03 (ARA), 0,03 (LATP),
     0,06 (DEU); hebrajski K5: 0,74–0,93 (nie do odzyskania);
   - hebrajski bez spacji jest prawie nieprzewidywalny dla LM liter: G na odłożonej połówce 0,13 / 0,18 / 0,08 dla rzędu
     2 / 3 / 4 (z odstępami 0,62 dla rzędu 4) — przewiduję niezaliczenie kalibracji HEB;
   - zerowe przebiegi prototypu (tekst losowy, słowa naturalne jako tokeny, zły język, LM z przetasowanymi literami)
     dały G_TEST od −1,69 do −0,03; prawdziwe dekodowania 0,16–0,99 (DEU najniżej, bo LM dyplomatyczny słabo przewiduje
     inny zbiór rękopisów: G prawdy 0,41). Uwaga z prototypu: tekst powtarzający się między TRAIN i TEST zawyża G
     (0,52 przy powtórzonym Pliniuszu) — kontrole nie mogą powtarzać tekstu między połówkami.
   - Rząd LM wybrany na połówkach korpusów LM (G na odłożonej połówce, bez spacji): LAT 0,43 / 0,67 / 0,78, ITA 0,60 /
     0,88 / 1,05, DEU 0,47 / 0,70 / 0,71, HEB 0,13 / 0,18 / 0,08, ARA 0,28 / 0,47 / 0,51 (rząd 2 / 3 / 4) → rząd 4,
     dla HEB rząd 3.

## 1. Dane (zamrożone)

- **VMS (metoda A):** ZL3b (główna) i IT2a (replikacja); tekst akapitowy, tokenizacja serii 1, podział
  `data/split/folio_split.json`; tokeny `UNK` usunięte ze strumienia (jak odchylenie D3 serii 7); kolejność czytania.
  TRAIN ZL3b 19 136 tokenów (przed usunięciem `UNK`), TEST 15 690.
- **VMS (metoda B):** 12 stron zodiaku (f70v2, f70v1, f71r, f71v, f72r1, f72r2, f72r3, f72v3, f72v2, f72v1, f73r,
  f73v), wszystkie typy loci (`load_ivtff(units="PLCR")`), ZL3b i IT2a. **Znaki** (10): Pisces = f70v2; Aries = f70v1 +
  f71r; Taurus = f71v + f72r1; Gemini = f72r2; Cancer = f72r3; Leo = f72v3; Virgo = f72v2; Libra = f72v1;
  Scorpio = f73r; Sagittarius = f73v. Etykieta = locus typu `Lz` (tokeny złączone kropką); etykieta z `UNK` jest
  pomijana w H-K1. Pula tła dla zera H-K1: wszystkie tokeny tekstu akapitowego ZL3b (TRAIN + TEST, bez `UNK`).
- **Alfabety i normalizacja (A):** LAT, ITA, DEU — słowa z `controls.languages` (R11), następnie `clean_line` z Naibbe
  (usunięcie diakrytyków, æ→ae, œ→oe, ß→ss …, J→I, K→C, W→UU) → 23 litery (a–z bez j, k, w); HEB — 22 litery (R11, HEB-L);
  ARA — 41 liter (R11, ARA-0). **Tekst bez spacji:** litery słów sklejone, cięte na kawałki po 90 liter (granica = symbol 0).
- **Korpusy LM i teksty jawne kalibracji (A):** jak w R11 §1 (LM: Pliniusz NH XVI; Inferno + Purgatorio; DEU rękopisy
  parzyste; HEB, ARA rękopisy nieparzyste; tekst jawny: Gesta Romanorum + Apicius; Paradiso; DEU nieparzyste; HEB, ARA
  parzyste; podział TRAIN/TEST słów `calibration_plaintext`). LM: Kneser-Ney (D = 0,75), rząd 4 (HEB 3).
- **Kontrole istniejące:** BANANA-V (R11, ziarna `R11|BANANA-V|<połówka>|<s>`), NAI-R, NAI-L (`control_split`, obcięte
  do 19 136 / 15 690 tokenów), SCR-ℓ (litery przetasowane wewnątrz słów korpusu LM, ziarno `R12|SCR|<ℓ>`).
- **Zakazane wejścia:** repozytorium `voynich-morphemic-decryption`, pliki z Vision API, słowniki YSHEDY.

## 2. Kontrole wymagane przez regułę 4 (mapa)

| Metoda | Voynich | losowy (długość + rozkład długości tokenów) | szyfr o znanym rozwiązaniu | Naibbe / Naibbe-L | tekst naturalny |
|---|---|---|---|---|---|
| A | ZL3b, IT2a (TEST) | BANANA-V (zerowa) | K4 (Naibbe) na LAT, ITA, DEU; K5 na wszystkich pięciu (kalibracja) | K4 = Naibbe (kalibracja); NAI-R, NAI-L zerowe dla ℓ ≠ LAT, dodatnie (opisowo) dla LAT | niezaszyfrowany tekst jawny kalibracji ℓ jako tokeny (zerowa) |
| B | ZL3b, IT2a (strony zodiaku) | tło: tokeny akapitowe VMS (zero H-K1); derangementy przypisań znak↔crib (zero H-K2) | strony syntetyczne: tekst jawny + crib, szyfr K1 (kontrola dodatnia) | strony syntetyczne zaszyfrowane Naibbe/K2 (mapa ślepych plam) | strony syntetyczne bez cribu (zerowa) |

Dodatkowo w A: zastąpienie LM wersją z przetasowanymi literami (SCR-ℓ) i szyfry złego języka (zerowe, §3.5).

---

## 3. Metoda A — dekoder szyfru rozwlekłego (VD)

### 3.1 Hipoteza H-V

„Token VMS koduje 1 lub 2 kolejne litery tekstu jawnego w języku ℓ (bez spacji w tekście jawnym); token jest albo
jednym morfem unigramowym, albo złożeniem morfu prefiksu (pierwsza litera) i morfu sufiksu (druga litera); morfy są
homofonami (wiele morfów → jedna litera).” To rodzina Naibbe; H-V **nie** zakłada konkretnych tablic.

### 3.2 Szyfry kalibracyjne

- **K4 — Naibbe** (Greshko, kod bez zmian, tablice z `third_party/naibbe/references/naibbe_tables.csv`, talia 52 kart,
  respacing 17/36, `UNAMBIGUOUS=True`, bez usuwania spacji): ℓ ∈ {LAT, ITA, DEU}; litery TRAIN i TEST tekstu jawnego
  szyfrowane osobno, `random.seed(int_seed("R12|A|K4|<ℓ>|<s>|train|test"))`; szyfrogram obcięty do pierwszych
  19 136 (TRAIN) i 15 690 (TEST) tokenów. Prawda = litery chunku respacingu każdego tokenu (`pre_plaintext_file`).
- **K5 — rodzina Naibbe z losowymi tablicami** (wszystkie pięć ℓ): dla alfabetu o n literach tablice 6 × n morfów dla
  każdej roli: P (prefiksy) i S (sufiksy) losowane bez powtórzeń z prefiksów/sufiksów Naibbe, uzupełniane losowymi
  ciągami 1–3 (P) / 1–4 (S) glifów z alfabetu glifów Naibbe; U (unigramy) z unigramów Naibbe i losowych złożeń
  prefiks+sufiks Naibbe, uzupełniane ciągami 2–7 glifów; przypisanie morfów do (tablica, litera) losowe. Szyfrowanie:
  unigram z p = 17/36 (ostatnia litera zawsze unigram), tablica i.i.d. z wagami 20/8/8/8/4/4; bigram = P(l₁, t₁) + S(l₂, t₂),
  ponowne losowanie, gdy złożenie równa się któremuś unigramowi. Ziarna: tablice `R12|A|K5|key|<ℓ>|<s>`,
  szyfrowanie `R12|A|K5|enc|<ℓ>|<s>|train|test`. Obcięcie jak K4.
- Ziarna s = 1…5.

### 3.3 Dekoder VD (wszystkie parametry zamrożone; identyczny dla kalibracji, kontroli i VMS)

1. **Wejście:** lista tokenów TRAIN i TEST (ciągi glifów) w kolejności czytania.
2. **Segmentacja MDL typów TRAIN** (≤ 2 morfy): każdy typ t jest unigramem `U:t` albo podziałem `P:t[:k]` + `S:t[k:]`
   (k = 1…|t|−1). Koszt (naty) = koszt roli (N log N − N_U log N_U − N_B log N_B) + dla każdego leksykonu U, P, S
   (N_r log N_r − Σ n_m log n_m) + koszt leksykonu (|m| + 1)·ln(A + 1) za każdy różny morf (A = liczba różnych glifów
   w tokenach TRAIN). Start: losowy punkt podziału dla każdego typu o długości ≥ 2 (ziarno przebiegu); epoki: typy w
   losowej kolejności, każdy przenoszony do opcji o najniższej zmianie kosztu; koniec, gdy brak zmian, maks. 15 epok.
3. **Jednostki:** morfy z rolą (`U:x`, `P:x`, `S:x`); strumień jednostek TRAIN cięty na „słowa” po 60 jednostek.
4. **Runda 0 — klucz** (jednostka → litera, wiele-do-jednego): cel_β = log P_LM (n-gramy rzędu LM) + kara
   −β·Σ_l [n_l ln n_l − n_l ln p_l] (n_l = liczba wystąpień litery l w odszyfrowaniu TRAIN, p_l = unigramy LM).
   Ruchy (wszędzie): zmiana obrazu jednej jednostki albo zamiana obrazów dwóch (p = 0,5), akceptacja Metropolisa.
   Starty: „rangi” = dopasowanie rang częstości (`initial_key` z R11); „zachłanny” = jednostki w malejącej częstości,
   każda do litery o największym niedoborze (oczekiwana liczba wg unigramów LM minus już przypisana).
   (i) **16 restartów wyżarzania** (10⁶ iteracji, chłodzenie liniowe od T0 = c · mediana |Δ| z 500 losowych zmian
   obrazu na kluczu startowym): 10 × (rangi, β = 2, c = 0,3), 3 × (zachłanny, β = 3, c = 1), 3 × (rangi, β = 1, c = 1);
   (ii) **2 przebiegi parallel tempering** (start: rangi, β = 1, 8 replik, temperatury geometryczne od
   T_hi = 0,5 · mediana |Δ| do 0,02 · T_hi, 1000 epok × 1000 propozycji na replikę, po każdej epoce próba wymiany stanów
   sąsiednich replik). **Wynik = klucz o najwyższym cel_β=1 spośród 18.**
5. **Ponowna segmentacja (1 przebieg):** dla każdego typu TRAIN opcje, których wszystkie morfy mają obraz w kluczu
   (plus obecna); wybór opcji maksymalizującej sumę log P_LM liter tokenu i 3 liter następnych po wszystkich wystąpieniach
   (kontekst: odszyfrowanie bieżące).
6. **Runda 1:** wyżarzanie Metropolisa z kluczem z rundy 0 jako startem (nowe jednostki: rangi częstości), β = 1,
   T0 = 0,1 · mediana |Δ|, chłodzenie liniowe, 10⁶ iteracji, **dwa** restarty; wynik = klucz o najwyższym celu.
7. **TEST:** typ widziany w TRAIN → jego segmentacja po kroku 5; typ niewidziany → opcja o najniższym koszcie MDL przy
   stanie leksykonów z końca kroku 2; jednostka bez obrazu → najczęstsza litera LM.
8. **Ziarna przebiegu:** `int_seed("<etykieta>|mdl")`, `…|r0|1` … `…|r0|16` (wyżarzanie rundy 0), `…|pt|1`, `…|pt|2`,
   `…|r1|1`, `…|r1|2`; etykieta = `R12|A|<wejście>|<ℓ>|<s>`.

### 3.4 Metryki

- **CER_TEST** (tylko kalibracja): Σ_tokeny lev(odszyfrowanie tokenu, litery prawdy tokenu) / Σ |litery prawdy|
  (wyrównanie po tokenach, więc błędy segmentacji liczą się jako wstawienia/usunięcia).
- **G_TEST** [bit/symbol] = [log₂ P_LM − log₂ P_uni] / N na strumieniu liter TEST ciętym po 60 liter (jak R11, z symbolem
  granicy); G_TRAIN opisowo. G pod SCR-ℓ liczone modelem SCR-ℓ.
- **Zgodność odszyfrowań** dwóch przebiegów (niezależna od segmentacji): 1 − Σ lev(d₁, d₂) / Σ max(|d₁|, |d₂|) po
  tokenach TEST.

### 3.5 Kalibracja i przebiegi zerowe (przed jakimkolwiek uruchomieniem VD na VMS)

- **Kalibracja:** K4 × {LAT, ITA, DEU} × 5 ziaren; K5 × {LAT, ITA, DEU, HEB, ARA} × 5 ziaren (40 przebiegów).
- **Przebiegi zerowe dla LM_ℓ** (każdy przez pełny VD):
  - N1 BANANA-V, s = 1, 2, 3;
  - N2 tekst naturalny: niezaszyfrowane słowa tekstu jawnego kalibracji ℓ jako tokeny (TRAIN/TEST = pierwsze
    19 136 / 15 690 słów połówek, gdy dostępne, inaczej całe połówki), ziarno 1;
  - N3 NAI-R i NAI-L (dla ℓ ≠ LAT), ziarno 1;
  - N4 szyfry złego języka: K5 ziarno 1 każdego z pozostałych czterech języków oraz K4 ziarno 1 każdego z pozostałych
    języków łacińskopisanych (dla HEB, ARA: K4 LAT, ITA, DEU);
  - N5 SCR-ℓ: szyfr K5 ziarno 1 języka ℓ (oraz K4 ziarno 1 dla LAT, ITA, DEU) dekodowany z LM SCR-ℓ, G pod SCR-ℓ.
- **Język ℓ zalicza kalibrację**, gdy:
  - **(a) odzysk:** dla każdej rodziny szyfrów zdefiniowanej dla ℓ (LAT, ITA, DEU: K4 i K5; HEB, ARA: K5)
    CER_TEST ≤ 0,20 w ≥ 4/5 ziaren;
  - **(b) separacja:** min G_TEST przebiegów kalibracyjnych ℓ z CER_TEST ≤ 0,20 > max G_TEST wszystkich przebiegów
    zerowych ℓ; próg **τ_ℓ = (min_prawdziwe + max_zerowe) / 2**.
- **Zastosowanie do VMS:** VD jest stosowany do VMS tylko, gdy zaliczył kalibrację dla **LAT lub ITA** (języki
  natywne Naibbe); wtedy z LM każdego ℓ, które zaliczyło (a) i (b). Inaczej metoda A → „nie przeszła kalibracji”.
- Opisowo: NAI-R i NAI-L z LM_LAT (dodatnie: Naibbe łaciny), CER/G per ziarno, czasy.

### 3.6 Zastosowanie do VMS i kryteria kandydackiej hipotezy (dla ℓ, które zaliczyło kalibrację)

Wejścia: ZL3b i IT2a, 5 ziaren dekodera. Para (VD, ℓ) jest **kandydacką hipotezą odszyfrowania** tylko, gdy spełnia
wszystkie:
- **V1 (solve-like na TEST):** G_TEST ≥ τ_ℓ w ≥ 4/5 ziaren (ZL3b).
- **V2 (stabilność):** średnia zgodność odszyfrowań TEST między parami ziaren ZL3b ≥ 0,8.
- **V3 (transliteracje):** V1 spełnione także w IT2a.
- **V4 (lepsze niż kontrole):** mediana G_TEST VMS (ZL3b) > max G_TEST wszystkich przebiegów zerowych ℓ.
- **V5 (losowe odpowiedniki):** (i) G_TEST(VMS; LM_ℓ) − G_TEST(VMS; SCR-ℓ) > max tej różnicy dla BANANA-V (s = 1),
  NAI-R i NAI-L; (ii) w 100/100 losowych permutacjach obrazów najlepszego klucza ZL3b (permutacja liter przypisanych
  jednostkom, osobno w rolach U, P, S) G_TEST < τ_ℓ.
- **V6 (weryfikator wewnętrzny — criby zodiaku):** test H-K3 (§4.4) dodatni, po zaliczeniu jego kalibracji.
- **V7 (odtwarzalność):** wynik powstaje z `python -m analysis.run_series8 --all`.

V5 i V6 liczone tylko dla par spełniających V1. Dopasowanie częstości lub G powyżej zera **nie** jest odszyfrowaniem.

---

## 4. Metoda B — criby z wnętrza manuskryptu

### 4.1 Inwentarz kandydatów na criby (opisowy; uzupełniany po obliczeniach tylko o wyniki testów)

| kandydat | gdzie | czy może być cribem? (przed testem) |
|---|---|---|
| etykiety nimf zodiaku (299 `Lz`) | f70v2–f73v | tylko jako kod liczby/dnia albo nazwy gwiazdy — H-K1 |
| nazwy miesięcy pismem łacińskim | środki medalionów zodiaku | dopisane później, innym pismem, odczyty niepewne; crib tylko przy założeniu, że tekst VMS na tej stronie zawiera nazwę miesiąca — H-K2 (lista GLOSS) |
| nazwy znaków i miesięcy w 5 językach | — (kandydaci tekstu jawnego) | H-K2 |
| „słowo” w środku Pisces (f70v2.33 `otolal`) | f70v2 | element H-K2 (tokeny strony) |
| pierścień f57v (17 symboli ×4) | f57v | sekwencja klucza/liczenia, nie tekst jawny — opis, bez testu |
| „key-like sequences” | f1r, f49v, f58r, f66r, f76r, f116v | bez znanego tekstu jawnego — opis |
| marginalia f116v (pismo łacińskie) | f116v | nie są tekstem w piśmie VMS; 2 tokeny EVA — opis |
| etykiety roślin (zielnik) | sekcja H | wymagają identyfikacji roślin; poziom 2 R11 zablokowany (NS7-8) — niedostępne |

### 4.2 H-K1 — etykiety zodiaku jako stały kod dni

- **S1** = odsetek etykiet, których ciąg występuje wśród etykiet co najmniej jednego **innego** znaku.
- **Zero:** każda etykieta zastąpiona tą samą liczbą tokenów o tych samych długościach (w glifach), losowanych z
  powtórzeniami, z wagami częstości, z puli tła (§1); 10 000 replik (`R12|B|K1|null|<translit>`);
  p_high = (1 + #{S1_null ≥ S1}) / 10 001.
- **Mapa mechanizmów (syntetycznie):** etykiety = łacińskie liczebniki porządkowe dni 1…n_σ (n_σ = liczba etykiet znaku);
  szyfrowane (i) K1 (deterministycznie), (ii) K2 (homofonia, 40 symboli, losowy homofon przy każdym wystąpieniu),
  (iii) K4 (Naibbe; każda etykieta osobno); S1 dla każdego mechanizmu, 20 replik — które mechanizmy dają powtarzalność.
- **Decyzja (ZL3b i IT2a):** **ODRZUCONA** — S1 < 0,5 w obu; **ZGODNA** — S1 ≥ 0,8 w obu; inaczej NIEROZSTRZYGNIĘTA.
  Opisowo: p_high (czy etykiety powtarzają się częściej niż zwykłe słowa) i S2 = maksymalna po rotacjach cyklicznych liczba
  zgodnych pozycji między parami znaków o 30 etykietach (bez decyzji).

### 4.3 H-K2 — nazwy znaków/miesięcy jako criby (izomorfy, wspólny klucz)

- **Mechanizm, który test widzi:** podstawienie słowo-w-słowo (jednostka glifu ↔ litera, granice słów zachowane).
  Homofonia i szyfr rozwlekły niszczą izomorfy — to ślepa plamka testu, mierzona w kalibracji.
- **Listy cribów** (dla każdego znaku zbiór wariantów; kolejność znaków: Pisces, Aries, Taurus, Gemini, Cancer, Leo,
  Virgo, Libra, Scorpio, Sagittarius):
  - **GLOSS:** {mars}, {abril, aberil}, {may}, {yony, yong}, {jollet, jolliz}, {augst}, {septembre, septembr, sepembr},
    {octembre}, {novembre, novebre}, {decembre, decebre};
  - **LAT-S:** {pisces}, {aries}, {taurus}, {gemini}, {cancer}, {leo}, {virgo}, {libra}, {scorpio, scorpius}, {sagittarius};
  - **LAT-M:** {martius}, {aprilis}, {maius}, {iunius, junius}, {iulius, julius}, {augustus}, {september}, {october},
    {november}, {december};
  - **ITA-S:** {pesci}, {ariete}, {toro}, {gemelli}, {cancro}, {leone}, {vergine}, {libra, bilancia}, {scorpione}, {sagittario};
  - **ITA-M:** {marzo}, {aprile}, {maggio}, {giugno}, {luglio}, {agosto}, {settembre}, {ottobre}, {novembre}, {dicembre};
  - **DEU-S:** {fisch, fische}, {widder}, {stier}, {zwilling, zwillinge}, {krebs}, {lewe, leu, loewe}, {jungfrau},
    {waage}, {scorpion, skorpion}, {schutze, schuetze};
  - **DEU-M:** {merz, marz, lenzing}, {april, ostermonat}, {mai, meie}, {juni, brachmonat}, {juli, heumonat},
    {august, augstmonat}, {september, herbstmonat}, {october, oktober, weinmonat}, {november, wintermonat},
    {december, dezember, christmonat};
  - **HEB-S:** {דגים}, {טלה}, {שור}, {תאומים}, {סרטן}, {אריה}, {בתולה}, {מאזנים}, {עקרב}, {קשת};
  - **HEB-M:** {אדר}, {ניסן}, {אייר}, {סיון, סיוון}, {תמוז}, {אב}, {אלול}, {תשרי}, {חשון, חשוון, מרחשון}, {כסלו, כסליו};
  - **ARA-S:** {الحوت, حوت}, {الحمل, حمل}, {الثور, ثور}, {الجوزاء, جوزاء}, {السرطان, سرطان}, {الأسد, أسد},
    {السنبلة, سنبلة, العذراء, عذراء}, {الميزان, ميزان}, {العقرب, عقرب}, {القوس, قوس}.
  Hebrajskie formy końcowe → litery zwykłe (HEB-L) przed wyznaczeniem wzorca. Arabskich miesięcy nie używam (nazwy
  syryjskie powtarzają się: tišrīn I/II, kānūn I/II).
- **Jednostki:** U1 (znaki EVA) i U2 (`eva_units` z R11).
- **Statystyka M** (lista, transliteracja, jednostki): kandydat znaku σ = para (wariant, typ tokenu z tokenów stron σ)
  o identycznym wzorcu równości (ta sama długość w jednostkach, te same pozycje powtórzeń); mapowanie litera → jednostka;
  dwa kandydaty różnych znaków są zgodni, gdy suma mapowań jest funkcją i jest różnowartościowa. **M** = największa liczba
  znaków z parami zgodnymi kandydatami (dokładnie, branch-and-bound; limit 10⁷ węzłów — przekroczenie = „nieobliczone”,
  traktowane jak wynik niedodatni).
- **Zero:** 9999 losowych derangementów przypisania znak ↔ zbiór wariantów (`R12|B|K2|<lista>|<translit>|<jednostki>`);
  p = (1 + #{M_null ≥ M}) / 10 000.
- **Kalibracja (strony syntetyczne, przed VMS):** 10 stron o liczbach tokenów znaków ZL3b (127, 175, 203, 112, 160, 115,
  106, 100, 95, 98) z losowych okien tekstu jawnego kalibracji języka listy (GLOSS: łacina); 20 replik na listę:
  (P1) jeden wariant cribu wstawiony raz na każdą stronę, szyfr K1 z zachowaniem granic słów → wymagana moc
  (p < 0,01 i M ≥ 4) ≥ 18/20; (P2) crib tylko na 5 stronach → moc opisowo; (N1) bez cribu, K1 → odsetek fałszywie
  dodatnich ≤ 1/20; (B1) crib, szyfr K4 (listy łacińskopisane) i K2 (wszystkie) → odsetek wykryć opisowo (ślepa plamka).
  Lista **zalicza** kalibrację przy P1 ≥ 18/20 i N1 ≤ 1/20; listy niezaliczone nie są stosowane do VMS.
- **Decyzja (VMS):** dla list zaliczonych korekta Holma po (lista × jednostki) w ZL3b; **H-K2 dodatnia** dla (lista,
  jednostki), gdy p_Holm < 0,01 i M ≥ 4 w ZL3b oraz p < 0,05 i M ≥ 4 w IT2a. Wynik dodatni = częściowy klucz słowo-w-słowo
  na stronach zodiaku, nie odczyt.

### 4.4 H-K3 — criby w odszyfrowaniu VD (liczone tylko, gdy jakieś ℓ spełnia V1–V5)

Tokeny każdej strony zodiaku segmentowane jak TEST (§3.3 p. 7) i odszyfrowane najlepszym kluczem ZL3b. Trafienie znaku σ:
wariant z list ℓ (ℓ-S, ℓ-M; dla LAT także GLOSS) występuje w strumieniu liter stron σ z odległością edycyjną
(dopasowanie półglobalne) ≤ ⌊|wariant| / 5⌋. M3 = liczba znaków z trafieniem własnej nazwy; zero = 9999 derangementów;
**dodatni**, gdy p < 0,05 i M3 ≥ 3. **Kalibracja H-K3:** strony syntetyczne z tekstu jawnego kalibracji ℓ z nazwami
wstawionymi raz na stronę, szyfr K5 ziarno 1 (i K4 ziarno 1 dla LAT, ITA, DEU), dekodowane kluczem z przebiegu
kalibracyjnego tego szyfru; wymagana moc ≥ 16/20. Bez zaliczonej kalibracji H-K3 V6 jest niespełnione.

### 4.5 Mapa warunków „Astra” (struktura zamrożona; kolumna VMS wypełniana po obliczeniach)

| warunek | Enigma MVUEH (1941/2026) | ADFGVX (1918/2026) | VMS po serii 8 |
|---|---|---|---|
| mechanizm znany (skończona przestrzeń kluczy, symulator) | tak (Enigma Wehrmachtu) | tak (ADFGVX) | ? (A: rodzina Naibbe jako hipoteza) |
| crib w znanym miejscu | „ROSENOW ROSENOW” | klucz z akt | ? (B: H-K1, H-K2) |
| weryfikator niezależny | jednoznaczny tekst niemiecki | dziennik HMS Canterbury | ? (V6/H-K3; brak zapisu zewnętrznego) |
| język tekstu jawnego znany | niemiecki | niemiecki | ? (5 kandydatów) |
| metadane (data, nadawca, sieć) | tak | tak | datowanie pergaminu, proweniencja — bez treści |

---

## 5. Tabela: twierdzenie → wymagany dowód (uzupełniana po obliczeniach o „uzyskany dowód” i „werdykt”)

| twierdzenie | wymagany dowód |
|---|---|
| VD łamie szyfry rodziny Naibbe na długości VMS w języku ℓ | §3.5 (a) i (b) |
| VMS jest szyfrem rozwlekłym w języku ℓ (kandydat) | V1–V7 |
| etykiety zodiaku to stały kod dni | H-K1 ZGODNA |
| nazwy znaków/miesięcy są zaszyfrowane słowo-w-słowo na swoich stronach | H-K2 dodatnia |
| odszyfrowanie VD zawiera nazwy znaków na właściwych stronach | H-K3 dodatni po kalibracji |

## 6. Reguła końcowa (dokładnie jeden z trzech wniosków; sprawdzane od 3 do 1)

- **Wniosek 3 — „Kandydacka hipoteza odszyfrowania przeszła wszystkie wcześniej zarejestrowane kontrole”** — tylko gdy
  jakaś para (VD, ℓ) spełnia V1–V7.
- W przeciwnym razie **wniosek 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”** — gdy VD zaliczył
  kalibrację i został zastosowany do VMS dla co najmniej jednego ℓ, albo gdy co najmniej jedna lista H-K2 zaliczyła
  kalibrację i została zastosowana do VMS.
- W przeciwnym razie **wniosek 1 — „Metoda nie przeszła kalibracji — nie stosujemy jej do VMS”**.

Słów „złamane”, „odszyfrowane”, „rozwiązane”, „przełom”, „odczyt” w odniesieniu do VMS używam tylko przy wniosku 3.

## 7. Przewidywania (przed obliczeniem)

- A: kalibracja zaliczona dla ITA i ARA, prawdopodobnie dla DEU i LAT; HEB niezaliczony ((a) przez nieprzewidywalność
  hebrajskiego bez spacji). VMS: V1 niespełnione dla wszystkich ℓ (G_TEST < τ_ℓ).
- B: kalibracja H-K2 zaliczona dla wszystkich list; H-K1 ODRZUCONA (S1 < 0,5); H-K2 niedodatnia dla wszystkich list.
- Wniosek przewidywany: 2.

## 8. Czego nie wolno wnioskować (zapisane z góry)

- Z niezaliczenia V1 — że VMS nie jest szyfrem rozwlekłym w ogóle (tylko: nie jest nim w ramach zbadanych tablic
  rodziny, języków ℓ i długości, dla których VD ma udokumentowaną moc).
- Z braku izomorfów nazw — że nazw nie ma (H-K2 widzi tylko podstawienie słowo-w-słowo; mapa ślepych plam z kalibracji).
- Z wyboru „najlepszego” języka spośród pięciu — że VMS jest w tym języku.
- Z nazw miesięcy pismem łacińskim — czegokolwiek o języku tekstu VMS (dopisek innej ręki).
- Z niepowtarzalności etykiet — że etykiety nie są nazwami gwiazd (H-K1 testuje tylko stały kod).

## 9. Testy kodu

`tests/test_series8_*.py`: K4 z prawdą (dekompozycja tokenu zgodna z tablicami), K5 (jednoznaczność, liczebność tablic),
MDL (spadek kosztu, odzysk segmentacji na danych syntetycznych), PT (zgodność Δ z pełnym przeliczeniem, odzysk klucza na
syntetycznym szyfrze rozwlekłym z LM syntetycznego języka), CER i zgodność odszyfrowań na przykładach o znanym wyniku,
brak wyniku solve-like na tekście losowym; H-K1 (S1 na przykładach), H-K2 (wzorce, zgodność mapowań, M dokładne
względem przeglądu zupełnego na małych przykładach, wykrycie na syntetycznej stronie K1), H-K3 (dopasowanie półglobalne),
bramka, reguła końcowa.

## 10. Budżet obliczeń

Prototyp: jeden przebieg VD w konfiguracji końcowej ≈ 2–3,5 min (1 rdzeń). Rejestrowane: 40 kalibracyjnych + 68
zerowych + ≤ 50 VMS (+ warunkowo V5/H-K3) ≈ 160 przebiegów ≈ 8 h CPU (2 procesy równolegle). Zmiana liczby iteracji, replik czy restartów tylko jako odchylenie zapisane
**przed** obliczeniem części, której dotyczy, jednakowo dla VMS i wszystkich kontroli.

## 11. Pliki wyników

`results/series8/`: `calibration.json`, `nulls.json`, `vms.json`, `cribs.json`, `decisions.json`, `manifest.json`,
`SUMMARY_S8.md`, `CONCLUSIONS_S8.md`; `negative_results/NEGATIVE_RESULTS_S8.md`, `IMPLEMENTATION_ERRORS_S8.md`.

## 12. Źródła (S8-A)

- B. Schneier, „GPT-6 Astra Breaks an Old Enigma Message”, https://www.schneier.com/?p=72666
- drweb.de, „GPT-6 Astra: Enigma-Nachricht geknackt”, https://www.drweb.de/gpt-6-astra-enigma-nachricht-geknackt/
- The Neuron, „Astra 1918 WWI message recovery evidence”, https://www.theneuron.ai/explainer-articles/astra-1918-wwi-message-recovery-evidence/
- M. A. Greshko (2025), „The Naibbe cipher”, Cryptologia, https://doi.org/10.1080/01611194.2025.2566408
- S. Bax (2014), „Month names in the Voynich zodiac pages”, https://stephenbax.net/?p=1226 (odczyty E. Schwerdtfegera)
- K. Knight, A. Nair, N. Rathod, K. Yamada (2006), „Unsupervised Analysis for Decipherment Problems”, COLING/ACL.
- S. Ravi, K. Knight (2011), „Bayesian Inference for Zodiac and Other Homophonic Ciphers”, ACL.
- T. Berg-Kirkpatrick, D. Klein (2013), „Decipherment with a Million Random Restarts”, EMNLP.
- M. Creutz, K. Lagus (2007), „Unsupervised models for morpheme segmentation and morphology learning”, ACM TSLP.

---

## Odchylenia i doprecyzowania zapisane przy implementacji — 2026-10-04, **przed** jakimkolwiek obliczeniem rejestrowanym (VMS, teksty kalibracyjne R12, kontrole, criby na VMS)

- **D1 (budżet kalibracji H-K2).** W kalibracji H-K2 (strony syntetyczne, §4.3) każda replika używa **999**
  derangementów (rozdzielczość p = 0,001, wystarczająca do progu p < 0,01); test na VMS — zgodnie z rejestracją 9999.
- **D2 (test dymny w trakcie implementacji).** Przy sprawdzaniu szybkości uruchomiłem `cribs.isomorph.calibrate_list("LAT-S",
  n_rep=2, n_null=200)` — repliki 1–2 kalibracji LAT-S z 200 derangementami: P1 2/2, P2 2/2, N1 0/2, B1-K2 0/2, B1-K4 0/2.
  To część danych syntetycznych kalibracji (nie VMS); wynik rejestrowany zostanie policzony od nowa z D1.
- **D3 (doprecyzowanie MDL).** A (liczba różnych glifów w tokenach TRAIN) liczone z danych wejścia, jak w §3.3; prototyp
  używał stałej A = 20 (dla szyfrogramów Naibbe A ≈ 20).
- **D4 (zero H-K1).** Brak w puli tła tokenu o wymaganej długości → błąd (bez zastępczej długości).
- **D5 (etykiety z nieczytelnym tokenem).** Wykluczonych z H-K1: ZL3b 6 z 299, IT2a 4 z 299 (liczby z kontroli
  ładowania danych, przed jakąkolwiek statystyką).
- **D6 (V5(ii)).** G_TEST permutacji klucza liczone dla każdego przebiegu VMS (tanie); w decyzji używane tylko dla ℓ z V1.
- **D7 (K5).** Pula morfów U przed losowaniem jest deduplikowana (rejestracja: „bez powtórzeń”); prototyp tego nie robił.
- **D8 (H-K3).** Stan leksykonów MDL potrzebny do segmentacji tokenów spoza TRAIN odtwarzany deterministycznie (ponowne
  dopasowanie MDL z tym samym ziarnem); segmentacja typów TRAIN brana z zapisanego przebiegu (po kroku 5).

## Analiza eksploracyjna ES8-1 (post hoc, poza rejestracją) — zapisana po obejrzeniu wyników kalibracji K4/K5 dla LAT, ITA, DEU i HEB (przed przebiegami zerowymi i przed jakimkolwiek przebiegiem na VMS)

Powód: DEU 0/10 przebiegów z CER ≤ 0,20 (w prototypie na połówkach korpusu LM 3/4–4/5), HEB 3/5. ES8-1 **nie zmienia
żadnej decyzji** (kalibracja DEU i HEB pozostaje niezaliczona, jeżeli tak wynika z §3.5). Liczę wyłącznie na danych
kalibracyjnych (bez VMS):
(i) G prawdziwego tekstu jawnego TEST pod LM_ℓ (bez spacji, jak §3.4) dla LAT, ITA, DEU, HEB, ARA — czy LM przewiduje
    tekst jawny kalibracji;
(ii) dla K4 DEU ziarno 1 i K5 HEB ziarno 3: cel_β=1 klucza-wyroczni (większościowa litera prawdy dla każdej jednostki przy
    segmentacji VD) wobec celu klucza znalezionego — problem wyszukiwania (wyrocznia lepsza) czy modelu (wyrocznia gorsza);
(iii) odległość Jensena-Shannona rozkładów liter: korpus LM_ℓ vs tekst jawny kalibracji ℓ.
Wynik: `results/series8/exploratory_es8_1.json`.

## Odchylenie D9 — 2026-10-04, po obliczeniu kalibracji H-K2 dla 7 list (GLOSS, LAT-S, LAT-M, ITA-S, ITA-M, DEU-S, DEU-M) i H-K1, **przed** jakimkolwiek wynikiem H-K2 na VMS

Przeszukiwanie branch-and-bound w H-K2 było zbyt wolne dla krótkich cribów hebrajskich (≈ 0,05 s na jedną statystykę,
> 1 h na listę w kalibracji; przerwałem etap po 27 min liczenia HEB-S i HEB-M). Zastąpiłem je równoważnym przeszukiwaniem
maksymalnej kliki z bitsetami (`cribs.isomorph.CliqueIndex`): każdy konflikt mapowań (litera → dwie jednostki, jednostka
← dwie litery) dotyczy dokładnie dwóch mapowań, więc zgodność parami = zgodność łączna; **statystyka M, zero, ziarna i
progi bez zmian** (test `test_clique_index_equals_reference_search` porównuje z poprzednią implementacją). Limit
10⁷ węzłów dotyczy nowego przeszukiwania. Wyniki kalibracji 7 list zapisane w cache starą implementacją są z definicji
identyczne; sprawdzam to, licząc ponownie jedną listę (LAT-M) i porównując. Etap `cribs` uruchamiam od nowa (H-K1
liczone ponownie — deterministycznie).

## Uwagi zapisane **po** obliczeniach (2026-10-04) — nie zmieniają żadnej reguły ani decyzji

- **Sprostowanie §1:** „TRAIN ZL3b 19 136 tokenów (przed usunięciem `UNK`)” — poprawnie: 19 136 tokenów **po** usunięciu
  126 tokenów nieczytelnych (19 262 z nimi); szyfrogramy kalibracyjne obcinano do tych samych 19 136 / 15 690 tokenów
  (IMPLEMENTATION_ERRORS_S8, I5).
- **ES8-1, chronologia:** nagłówek wymienia wyniki LAT, ITA, DEU, HEB; w chwili zapisu (commit `9f2ece8`, 16:37:19 UTC)
  w logu były też wyniki K5 ARA ziarna 1–3 (CER 0,030–0,039). Pierwszy przebieg zerowy wystartował ok. 16:37:35 UTC
  (zakończony 16:38:25), więc zapis poprzedza przebiegi zerowe i VMS.
- **Przerwanie kalibracji** (limit sesji, ok. 15:15 UTC) i wznowienie z cache: IMPLEMENTATION_ERRORS_S8, I1.
- **Prognozy §7:** chybione dla DEU (0/10 zamiast zaliczenia) i co do uzasadnienia dla HEB; pozostałe trafne (NS8-8).
- **Po niezależnej weryfikacji faktów:** (1) §0.4 i nagłówek ES8-1 podają dla DEU w prototypie „3/4” / „3/4–4/5”; logi
  prototypu (`docs/s8_prototypes/logs/p8*.jsonl`) dają w konfiguracji zarejestrowanej 2/3, w innych 1/5–3/4 (bez 4/5).
  (2) D9: „po 27 min liczenia HEB-S i HEB-M” — z czasów plików wynika ok. 20 min (HEB-S) i ok. 17 min (HEB-M); 27 min to
  czas CPU procesów roboczych (IMPLEMENTATION_ERRORS_S8, I2). (3) §1: NAI-R i NAI-L obcinane do całych akapitów, jak w R11 —
  faktycznie 19 166 / 15 814 tokenów, nie 19 136 / 15 690. (4) §11: przebiegi zerowe zapisano w `calibration.json`
  (pliku `nulls.json` nie ma). (5) Opisowa kontrola dodatnia NAI-L z LM łaciny dała G_TEST −0,073 < τ_LAT (NAI-R: 0,187).
  Żadna z tych uwag nie zmienia decyzji.
