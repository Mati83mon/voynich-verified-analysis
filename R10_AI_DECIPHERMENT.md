# R10_AI_DECIPHERMENT — pre-rejestracja serii 7 (rejestracja R11): metody AI i kryptoanalizy

**Numeracja.** Zlecenie nazywa tę fazę „serią 6” i plik `R10_AI_DECIPHERMENT.md`. W repozytorium seria 6 i rejestracja R10
są już zajęte (alografia pozycyjna, `PRE_REGISTRATIONS.md`, commit `26c3d89`). Zachowuję nazwę pliku ze zlecenia, a w
repozytorium ta faza to **seria 7, rejestracja R11**. W `PRE_REGISTRATIONS.md` dopisuję tylko odsyłacz.

**Chronologia.** Ten plik jest commitowany **przed** napisaniem kodu serii 7 i przed jakimkolwiek obliczeniem opisanym
niżej (na VMS, kontrolach, tekstach kalibracyjnych i obrazach). Plik jest append-only: późniejsze zmiany tylko jako
„Odchylenie D1, D2…” dopisane na końcu, z datą, powodem i informacją, czy powstały przed czy po obejrzeniu wyników
części, której dotyczą. Odchylenie po obejrzeniu wyników VMS nie może zmienić reguły decyzji tej części.

**Bramka.** `python -m analysis.run_series7` odmawia pracy, gdy: (a) commit wprowadzający ten plik nie jest
przodkiem (różnym) commitu, który dodał `analysis/run_series7.py`; (b) tekst tego pliku z commitu rejestracji nie jest
prefiksem obecnego pliku; (c) drzewo robocze ma niezacommitowane zmiany w kodzie; (d) skróty `data/SHA256SUMS` się nie
zgadzają. Moduł obrazowy `illustration_analysis` ma tę samą bramkę (a–c).

**Odtworzenie jednym poleceniem.** Tekst: `python -m analysis.run_series7 --all`; obrazy:
`python -m illustration_analysis.run --all` (wymaga sieci i CPU-owego `torch`).

---

## 0. Co wiedziałem przed rejestracją (ujawnienie)

1. Wyniki serii 1–6 tego repozytorium na **tym samym** podziale TRAIN/TEST: m.in. P1-sel (`g` E = 22,3), P3 U 0,060/0,033,
   P4b (reset zależności na granicy wiersza, Δ ≈ 0,18), P5a +0,364 [0,300; 0,440] (formalnie negatywny przez NULL-SHUF-50),
   P5b +0,256 [0,188; 0,334] (pozytywny). **Zbiór TEST był już używany do ewaluacji** testów serii 1–6; **nigdy** nie był
   używany do dopasowania żadnego modelu tej serii. To ograniczenie, nie TEST „nietknięty”.
2. Literatura (`methods/REVIEW.md`): HMM dwustanowe na znakach VMS dzielą znak końcowy słowa od pozostałych (Reddy &
   Knight 2011); niska entropia warunkowa znaków VMS (Lindemann & Bowern 2020); bełkot pisany przez ludzi podobny do VMS
   (Gaskell & Bowern 2022); Naibbe odtwarza część, nie wszystkie własności VMS (Greshko 2025); reguły „self-citation”
   (Timm 2014). Nie uruchamiałem na VMS żadnego HMM, solvera podstawieniowego, generatora self-citation ani modelu obrazów.
3. Rozmiary (policzone przed rejestracją, bez statystyk zależnych od hipotez): VMS ZL3b TRAIN 2218 wierszy / 19 136
   tokenów / 95 423 glify, TEST 1901 / 15 690 / 78 316; IT2a TRAIN 18 891, TEST 15 520 tokenów. LAT-R 23 567 tokenów,
   ITA-V 43 406, NAI-R 83 212. Korpus dyplomatyczny niemiecki 393 539 tokenów w 52 rękopisach (parzyste 203 291 /
   nieparzyste 190 248). HEB 94 rękopisy (parzyste 31 582 / nieparzyste 43 042 tokenów), ARA 18 rękopisów (31 367 /
   110 034). Plik Dantego zawiera Commedię dwukrotnie; używam pierwszej kopii (Inferno [0; 177 922), Purgatorio
   [177 922; 356 384), Paradiso [356 384; 531 763) w znakach).
4. Dostępność obrazów (bez pobierania obrazów do analizy): `illustration_analysis/COLLECTIONS.md`. Liczby trafień
   zapytań API Wellcome (metadane) sprawdziłem; nie liczyłem żadnej liczby etykiet wspólnych dla dwóch źródeł.

## 1. Dane (zamrożone)

- **VMS:** ZL3b (`data/raw/ZL3b-n.txt`, SHA-256 `bf5b6d4a…ccafc`) — główna; IT2a (`7f27a8b0…6fb5`) — replikacja.
  Tylko tekst akapitowy, tokenizacja serii 1 (`analysis.corpus.load_ivtff`, niepewna spacja = spacja, `UNK` na swoim miejscu).
- **Podział VMS:** `data/split/folio_split.json` (TRAIN 99 foliów, TEST 92 folia). Wszystkie modele uczone wyłącznie na TRAIN;
  wszystkie decyzje na TEST.
- **Kontrole tekstowe (istniejące):** LAT-R, LAT-P, ITA-V, NAI-R (`data/controls/*.tsv`); podział kontrol =
  `control_split` (parzysty indeks akapitu → TRAIN). NAI-L = `analysis.naibbe_l.build(NAI-R, reguły krawędzi dopasowane na VMS TRAIN)`.
- **Nowe kontrole budowane deterministycznie w kodzie (`controls/`):**
  - `BANANA-V` — VMS ZL3b TRAIN i TEST osobno, każdy token zastąpiony losowym ciągiem tej samej długości z rozkładu
    unigramów glifów danej połówki (`analysis.controls.banana`, ziarno `R11|BANANA-V|<połówka>|<s>`).
  - `MONO-LAT` — LAT-R z losową permutacją alfabetu (ziarno `R11|MONO-LAT`): szyfr monoalfabetyczny o znanym kluczu.
  - `SCR-ℓ` — korpus modelu języka ℓ z literami przetasowanymi **wewnątrz każdego słowa** (zachowuje unigramy i długości słów).
- **Normalizacja tekstów jawnych i korpusów modeli języka (C, D):** małe litery; NFKD; usunięcie znaków łączących;
  ſ→s, ß→ss, æ→ae, œ→oe; łacina dodatkowo j→i, v→u. Alfabety: LAT/ITA/DEU — `a–z` po tej normalizacji;
  HEB — wariant HEB-L z R10.1 z formami końcowymi zamienionymi na zwykłe (22 litery); ARA — wariant ARA-0 z R10.1
  (litery bazowe U+0621–U+064A, bez tatwilu i znaków diakrytycznych; tokeny z `#` lub cyfrą pominięte). Słowo = maksymalny
  ciąg liter alfabetu; inne znaki = granica słowa.
- **Teksty jawne kalibracji i korpusy modeli języka (C):**

  | ℓ | model języka (LM) | tekst jawny kalibracji | TRAIN / TEST tekstu jawnego (słowa) |
  |---|---|---|---|
  | LAT | Pliniusz NH XVI (`latin_pliny_nh16_printed_lines.txt`) | Gesta Romanorum + Apicius (kolejność jak LAT-R) | 55% / 45% całości (< 34 826 słów) |
  | ITA | Inferno + Purgatorio (pierwsza kopia) | Paradiso (pierwsza kopia) | 19 136 / 15 690, a gdy słów < 34 826: 55% / 45% |
  | DEU | korpus dyplomatyczny `deu`, rękopisy o parzystym indeksie (sortowanie po identyfikatorze) | rękopisy o nieparzystym indeksie | 19 136 / 15 690 |
  | HEB | BiblIA, rękopisy o nieparzystym indeksie | rękopisy o parzystym indeksie | 55% / 45% |
  | ARA | RASAM, rękopisy o nieparzystym indeksie | rękopisy o parzystym indeksie | 55% / 45% |

- **Obrazy (E):** VMS wyłącznie z manifestu Beinecke `https://collections.library.yale.edu/manifests/2002046`; pule
  referencyjne z serwerów instytucji (część E). Obrazy nie są redystrybuowane; w repozytorium tylko identyfikatory, adresy,
  osadzenia (wektory cech) i metadane.
- **Zakazane wejścia:** repozytorium `voynich-morphemic-decryption`, pliki z Vision API, słowniki YSHEDY.

## 2. Kontrole wymagane przez regułę 4 (mapa)

| Część | Voynich | losowy (długość + rozkład długości tokenów) | szyfr o znanym rozwiązaniu | Naibbe / Naibbe-L | tekst naturalny |
|---|---|---|---|---|---|
| B | ZL3b, IT2a | BANANA-V | MONO-LAT (test niezmienniczości) | NAI-R, NAI-L | LAT-R, LAT-P, ITA-V |
| C | ZL3b, IT2a × jednostki U1, U2 | BANANA-V (zerowa) | K1–K3 na LAT, ITA, DEU, HEB, ARA (kalibracja) | K4 = Naibbe na LAT, ITA (kalibracja) + NAI-R, NAI-L (zerowe) | tekst jawny kalibracji (identyczność = kontrola dodatnia) |
| D | ZL3b TEST (IT2a opisowo) | D0 = BANANA | D1/2 (podstawienie monoalfabetyczne ≡ język w cechach niezmienniczych) | D5, D5L | D1/2 na LAT, ITA, DEU, HEB, ARA |
| E | Beinecke MS 408, sekcja H | — (obrazy: pula MOD-BOT = niepowiązane ilustracje roślin) | kalibracja na podpisanych pulach | — | — |

---

## 3. Część B — model struktury bez języka docelowego (HMM klas słów)

### B.1 Model

- Sekwencja = akapit (wiersze w kolejności). Klasy ukryte z_t ∈ {1..K} dla każdego tokenu. `UNK` = brak obserwacji
  (emisja = 1 dla każdej klasy; nie liczy się do N).
- **Pozycja tokenu:** P = pierwszy token pierwszego wiersza akapitu; F = pierwszy token innego wiersza; L = ostatni token
  wiersza mającego ≥ 2 tokeny; M = pozostałe.
- **Emisja:** model bigramów znaków w klasie, P(w | z) = ∏ P(c_i | c_{i−1}, z) z BOS/EOS; wygładzanie addytywne β = 0,1;
  alfabet = znaki TRAIN ∪ {OOV}.
- **Warianty:**
  - **M0** — K = 1 (bez klas; tylko model bigramów znaków w słowie).
  - **B0 (bez pozycji)** — π na początku akapitu, jedna macierz przejść A dla wszystkich tokenów, także przez granicę wiersza.
  - **B1 (pozycja w wierszu)** — π_P, A_F, A_M, A_L (przejście **do** tokenu w pozycji F/M/L).
  - **B1ind** — P(z | pozycja) dla P/F/M/L, bez zależności od poprzedniej klasy (kontrola zależności sąsiedniej).
  - **B2s (pozycja + sekcja)** — parametry B1 osobno dla grup sekcji {H, S, B, P, O (= T, C, A)}; emisje wspólne.
  - **B2h (pozycja + ręka)** — parametry B1 osobno dla rąk {1, 2, 3, 4, 5, X (= `?`)}; emisje wspólne.
- **Uczenie:** EM (Baum–Welch) z MAP: pseudoliczność 0,5 w każdej komórce π/A; maks. 300 iteracji; stop, gdy względny
  przyrost log-posterioru TRAIN < 1e-6. Inicjalizacja: losowe miękkie przypisanie **każdej pozycji tokenu** (Dirichlet(1)),
  potem krok M — niezmiennicze względem przenumerowania alfabetu. Dla każdego wariantu: 5 restartów losowych
  (ziarna `R11|B|<korpus>|<wariant>|<s>`, s = 1..5) + 1 inicjalizacja z najlepszego B1 (B0: średnia ważona A_F, A_M, A_L;
  B1ind: rozkłady brzegowe pozycji; B2: kopia B1 w każdej grupie). Raportowany model = najwyższy log-posterior TRAIN.
- **Wybór K:** siatka {2, 4, 8, 12, 16}; 2-krotna walidacja krzyżowa na stronach TRAIN (parzystość indeksu strony w
  kolejności czytania); B1, 2 restarty na fałdę; K = argmin średnich bitów/token na odłożonej fałdzie; gdy mniejsze K jest
  gorsze o ≤ 0,005 bit/token — wybieram mniejsze. K wybierane osobno dla każdego korpusu, potem stałe dla wszystkich wariantów.

### B.2 Metryki (TEST)

- **bit/token** = −log₂ P(TEST) / N (N = tokeny ≠ `UNK`).
- **Różnice (dodatnie = poprawa):** Δ_class = M0 − B1; Δ_pos = B0 − B1; Δ_dep = B1ind − B1; Δ_sec = B1 − B2s;
  Δ_hand = B1 − B2h.
- **Przedział i p:** bootstrap 1000 losowań stron TEST (ziarno `R11|B|boot|<korpus>`), przedział percentylowy 95%;
  p = (1 + #{Δ* ≤ 0}) / 1001. Holm w rodzinie {Δ_class, Δ_pos, Δ_dep, Δ_sec, Δ_hand} dla ZL3b.
- **Stabilność klas (B1, wybrane K):** klasa typu słowa = argmax_z P(z)·P(w | z) (P(z) = średnie obłożenie klasy na TRAIN),
  typy o częstości ≥ 5 w TRAIN. ARI_seed = mediana ARI z 10 par 5 restartów; ARI_half = ARI między modelami B1 (najlepszy
  z 3 restartów) uczonymi osobno na połówkach TRAIN (parzystość strony), typy ≥ 5 w obu; ARI_translit = ARI między B1
  ZL3b i B1 IT2a na typach ≥ 5 w obu TRAIN.
- **Opis klas (bez etykiet semantycznych):** dla każdej klasy rozkład pozycji P/F/M/L, 10 najczęstszych typów,
  najczęstsze bigramy znaków.

### B.3 Kontrole

- **NULL-SHUF-10:** tokeny przetasowane w obrębie każdego wiersza w TRAIN i TEST (ziarno `R11|B|NS|<s>`, s = 1..10),
  dopasowanie B0, B1, B1ind (1 restart losowy + inicjalizacja z B1 na tych danych; K jak dla VMS). Zaliczona dla Δ_pos i
  Δ_dep, gdy co najwyżej **1 z 10** ziaren daje dolną granicę bootstrapu (1000) > 0.
- **LABEL-PERM-10:** etykiety sekcji (osobno: rąk) permutowane między stronami, osobno w TRAIN i TEST
  (`R11|B|LP|<sec|hand>|<s>`); dopasowanie B2 (1 restart losowy + inicjalizacja z najlepszego B1). Zaliczona, gdy
  ≤ 1/10 ziaren ma dolną granicę > 0.
- **BANANA-10** dla Δ_class: 10 ziaren BANANA-V; zaliczona, gdy ≤ 1/10 ma dolną granicę > 0.
- **Korpusy kontrolne** (każdy z własnym wyborem K): LAT-R, LAT-P, ITA-V, NAI-R, NAI-L, BANANA-V, MONO-LAT.
  TRAIN/TEST kontrol obcięte do całych akapitów do 19 136 / 15 690 tokenów (LAT-P jest mniejszy — raportuję rozmiar).
  Pseudo-sekcje i pseudo-ręce kontrol: ciągłe bloki akapitów w proporcjach sekcji/rąk VMS TRAIN (dla TRAIN) i TEST (dla TEST).
  Kontrole raportuję z przedziałami (opisowo: „czy ta sama zależność występuje”).
- **Test niezmienniczości (implementacja):** |bit/token(MONO-LAT) − bit/token(LAT-R)| < 1e-6 dla każdego wariantu przy tych
  samych ziarnach. Niespełnienie = **błąd implementacji**, publikowany w `negative_results/`.

### B.4 Reguły decyzji (B)

- Efekt Δ_x jest **wykryty w VMS**, gdy: (i) w ZL3b p_Holm < 0,05 i dolna granica > 0; (ii) w IT2a dolna granica > 0;
  (iii) odpowiednia kontrola zaliczona (Δ_pos, Δ_dep: NULL-SHUF-10; Δ_sec, Δ_hand: LABEL-PERM-10; Δ_class: BANANA-10).
- Klasy są **stabilne**, gdy ARI_seed ≥ 0,5, ARI_half ≥ 0,4, ARI_translit ≥ 0,4, a każda z tych wartości przewyższa
  odpowiednią wartość dla BANANA-V o ≥ 0,2 (dla ARI_translit porównaniem jest ARI dwóch niezależnych BANANA-V).
  Progi ARI ustalam a priori (umiarkowana zgodność), bez danych kalibracyjnych — to ograniczenie.
- **Etykiet semantycznych nie nadaję w ogóle.** Opis klas jako „ról pozycyjnych” wolno podać tylko, gdy klasy są stabilne,
  Δ_class i Δ_pos są wykryte (predykcja TEST lepsza niż M0 i B0 oraz niż te same modele na tekście przetasowanym).
- „Ta sama zależność w kontroli X”: dolna granica Δ_x w X > 0.

---

## 4. Część C — kryptoanaliza nienadzorowana (solver podstawieniowy z modelem języka)

### C.1 Model języka

Znakowy model 4-gramowy z interpolowanym wygładzaniem Kneser–Neya (dyskont D = 0,75), symbole = alfabet ℓ ∪ {␣}; tekst
modelowany jako „␣w₁␣w₂␣…␣”. Tablica gęsta log-prawdopodobieństw. LM uczony wyłącznie na korpusie LM z tabeli w §1.

### C.2 Szyfry kalibracyjne (klucze losowe, ziarna `R11|C|key|<ℓ>|<K>|<s>`; spacje zachowane)

- **K1 monoalfabetyczny:** bijekcja litera → symbol (|symboli| = |alfabetu|).
- **K2 homofoniczny:** S₂ = max(40, ⌈1,5·V⌉) symboli; litera ℓ dostaje h_ℓ ≥ 1 homofonów proporcjonalnie do częstości
  (metoda największych reszt); przy każdym wystąpieniu homofon losowany równomiernie.
- **K3 pozycyjny:** dla każdej klasy pozycji w słowie c ∈ {I, M, F, S} (początkowa, środkowa, końcowa, słowo jednoliterowe)
  niezależna bijekcja litera → symbol na **wspólnym** zbiorze V symboli (ten sam symbol znaczy różne litery w różnych pozycjach).
- **K4 Naibbe:** kod Greshko (`third_party/naibbe`, ziarno `random.seed` z `R11|C|K4|<ℓ>|<s>`) na tekście jawnym LAT i ITA
  (Naibbe jest zdefiniowany tylko dla łaciny i włoskiego).
- Ten sam klucz szyfruje TRAIN i TEST tekstu jawnego.

### C.3 Warianty solvera

Jednostki szyfrogramu: dla kalibracji — symbole szyfru; dla VMS — **U1** = pojedyncze znaki EVA, **U2** = zachłanne
jednostki złożone {cth, ckh, cph, cfh, ch, sh}, poza tym pojedyncze znaki. ␣ szyfrogramu ↦ ␣ tekstu jawnego (stałe).

- **V1 monoalfabetyczny:** start = dopasowanie rang częstości (k-ta najczęstsza jednostka → litera o randze k mod V);
  ruchy = zamiana obrazów dwóch jednostek (multizbiór obrazów stały).
- **V2 homofoniczny (wiele-do-jednego):** start jak V1; ruchy: z p = 0,5 przypisanie jednej jednostce losowej litery,
  z p = 0,5 zamiana obrazów dwóch jednostek.
- **V3 pozycyjny:** jednostka rozszerzona = (jednostka, klasa pozycji w słowie I/M/F/S); dalej jak V2.
- **Funkcja celu:** log-prawdopodobieństwo LM odszyfrowanego TRAIN (wszystkie okna 4-gramowe).
- **Przeszukiwanie:** wyżarzanie symulowane z akceptacją Metropolisa exp(Δ/T); T₀ = mediana |Δ| z 500 losowych ruchów
  w stanie startowym; chłodzenie liniowe do 0; N = 200 000 ruchów (V1: 50 000) na restart; 3 restarty na ziarno; wynik
  ziarna = najlepszy TRAIN. Ziarna s = 1..5 (`R11|C|SA|<wejście>|<V>|<ℓ>|<U>|<s>|<r>`).

### C.4 Metryki

- **acc_TEST** (tylko kalibracja): odszyfrowanie TEST kluczem z TRAIN; odsetek liter tekstu jawnego (bez ␣) odtworzonych
  poprawnie. Jednostka niewidziana w TRAIN → odszyfrowana jako najczęstsza litera LM (zawsze liczona jako błąd, jeżeli niepoprawna).
- **G_TEST** [bit/symbol] = [log₂ P_LM(dec(TEST)) − log₂ P_uni(dec(TEST))] / N, gdzie P_uni = unigramy korpusu LM (z ␣),
  N = liczba symboli (z ␣). G mierzy dopasowanie sekwencyjne ponad częstości. Analogicznie G_TRAIN (opisowo).
- **Zgodność kluczy:** odsetek jednostek (spośród pokrywających 90% wystąpień jednostek TRAIN) z identycznym obrazem.

### C.5 Kalibracja (przed jakimkolwiek uruchomieniem na VMS)

Każdy wariant V1–V3 × każdy szyfr K1–K3 × każdy język ℓ × 5 ziaren; K4 dla LAT, ITA; przebiegi zerowe: V1–V3 × LM ℓ ×
{BANANA-V, NAI-R, NAI-L} (TRAIN/TEST: VMS TRAIN/TEST dla BANANA-V; `control_split` obcięty do 19 136 / 15 690 tokenów dla
NAI-R, NAI-L) × 5 ziaren.

Wariant v **zalicza kalibrację dla języka ℓ**, gdy:
- **(a) odzysk klucza:** na swoim szyfrze (V1↔K1, V2↔K2, V3↔K3) acc_TEST ≥ a_v w ≥ 4/5 ziaren; a_V1 = 0,90, a_V2 = a_V3 = 0,80;
- **(b) przewaga nad modelem losowym / separacja:** min G_TEST udanych przebiegów z (a) > max G_TEST przebiegów zerowych
  (v, ℓ); wtedy próg **τ_{v,ℓ} = (min_prawdziwe + max_zerowe) / 2**;
- **(c) brak fałszywie pozytywnych na Naibbe** (dla ℓ ∈ {LAT, ITA}): G_TEST(v na K4_ℓ) < τ_{v,ℓ} we wszystkich 5 ziarnach.

Łacina i włoski są obowiązkowe: wariant, który nie zalicza ani LAT, ani ITA, **nie jest stosowany do VMS w ogóle**.
Dla pozostałych języków wariant stosuję do VMS tylko z LM tych ℓ, dla których zaliczył kalibrację.
**Dyskryminacja rodzin (opisowo):** macierz sukcesów (acc ≥ a_v) wariantów V1–V3 na szyfrach K1–K4; „najmniej ogólny
wariant, który rozwiązuje szyfr, wskazuje rodzinę”.
**Odtwarzanie statystyk TEST:** acc_TEST i G_TEST są liczone na TEST kluczem z TRAIN (wymóg zawarty w (a) i (b)).

### C.6 Zastosowanie do VMS (tylko pary (v, ℓ), które zaliczyły kalibrację)

Wejścia: ZL3b i IT2a, jednostki U1 i U2, 5 ziaren × 3 restarty. Para (v, ℓ, U) jest **kandydacką hipotezą odszyfrowania**
tylko, gdy spełnia wszystkie:
- **C1 (solve-like):** G_TEST ≥ τ_{v,ℓ} w ≥ 4/5 ziaren (ZL3b).
- **C2 (stabilność ziaren):** średnia zgodność kluczy między ziarnami ≥ 0,8.
- **C3 (transliteracje):** C1 spełnione też w IT2a i zgodność kluczy najlepszych ziaren ZL3b–IT2a ≥ 0,8 na wspólnych jednostkach.
- **C4 (predykcja TEST lepsza niż kontrole):** mediana G_TEST VMS > max G_TEST(v, ℓ) dla BANANA-V, NAI-R i NAI-L.
- **C5 (losowe odpowiedniki):** (i) G_TEST(VMS; LM_ℓ) − G_TEST(VMS; LM z SCR-ℓ) > max tej różnicy dla BANANA-V, NAI-R,
  NAI-L; (ii) w 100/100 losowych permutacjach obrazów znalezionego klucza między jednostkami G_TEST < τ_{v,ℓ}.
  Liczone tylko dla par spełniających C1.
- **C6 (mechanizm odtwarza stabilne cechy):** generator „tekst jawny ℓ → szyfr znalezionego typu” (odwrotność klucza;
  częstości homofonów/pozycji z VMS TRAIN) odtwarza **wszystkie** cechy F1–F16 z części D VMS TEST (każda w przedziale
  2,5–97,5% z 40 replikacji); cechy obejmują strukturę wiersza, znaczniki krawędzi, rozkład sekcji i zależności tokenów.
- **C7 (odtwarzalność):** wynik powstaje z `python -m analysis.run_series7 --all`.

Dopasowanie częstości lub kompresja **nie** są odszyfrowaniem: G_TEST powyżej modelu unigramowego bez C1–C7 nie jest dowodem.

---

## 5. Część D — generatywna inżynieria wsteczna (kontrole predykcyjne a posteriori)

### D.1 Rodziny i minimalne generatory

Wszystkie wygenerowane teksty: podział na wiersze i akapity wg rozkładów długości VMS TRAIN (jak LAT-R); pseudo-sekcje i
pseudo-ręce = ciągłe bloki akapitów w proporcjach VMS TEST (sekcje H, S, B, P, O; ręce 1–5). Parametry dopasowywane
wyłącznie na VMS TRAIN albo ustalone a priori poniżej.

| Kod | Rodzina | Generator | Złożoność c |
|---|---|---|---|
| D0 | odniesienie losowe (nie mechanizm) | losowy ciągły blok wierszy VMS TRAIN wielkości TEST, tokeny zastąpione BANANA (rozkład glifów VMS TRAIN) | 0 |
| D1/2 | język naturalny w niestandardowym alfabecie ≡ podstawienie monoalfabetyczne | losowy ciągły blok tekstu jawnego ℓ ∈ {LAT, ITA, DEU, HEB, ARA} | 1 (wybór ℓ) |
| D3 | homofoniczny | blok ℓ zaszyfrowany jak K2, z S = liczbą glifów EVA o częstości ≥ 0,1% w VMS TRAIN; nowy klucz na replikację | 2 |
| D4 | reguła pozycyjna | blok ℓ zaszyfrowany jak K3 na zbiorze S symboli | 2 |
| D5 | Naibbe | kod Greshko na bloku LAT lub ITA | 1 |
| D5L | Naibbe-L | D5 + reguły krawędzi `analysis.naibbe_l` dopasowane na VMS TRAIN | 4 |
| D6 | kopiowanie z wariantami (self-citation, Timm 2014, reguły I–IX) | patrz D.2 | 4 |
| D7 | hybryda język + procedura | D4 + reguły krawędzi Naibbe-L z VMS TRAIN | 5 |

D1 i D2 są w cechach niezmienniczych względem alfabetu **nierozróżnialne** — to granica identyfikowalności, nie wynik.

### D.2 Generator self-citation (D6), zamrożony

Ziarno tekstu: pierwsze 3 wiersze pierwszego akapitu VMS TRAIN (kolejność czytania). Każdy nowy token: źródło z p = 0,5
token o tej samej pozycji w jednym z 5 poprzednich wierszy (losowo spośród mających tę pozycję), w przeciwnym razie losowy
token z 5 poprzednich wierszy. Operacja: bez zmian z p = p₀ (reguła VII); w przeciwnym razie m = 1 + Geom(0,7) modyfikacji,
każda losowana: podstawienie podobnego glifu/grupy (I) 0,50; dodanie glifu (II: prefiks z {q, o, y, d, s, ch} albo sufiks z
{y, n, r, l, s, dy}) 0,20; usunięcie pierwszej lub ostatniej grupy (III) 0,20; połączenie z następnym tokenem źródłowym (IV)
0,03; rozbicie na granicy grupy (V) 0,03; podwojenie podgrupy (VI) 0,04. Zbiory podobieństwa (Timm 2014, w EVA):
in↔iin↔iiin; e↔ee↔eee; ee↔ch; ch↔sh; k↔t↔p↔f; o↔a; o↔y; n↔r↔m; l↔r↔m; r↔s; s↔d. Reguła VIII: pierwszy token akapitu
dostaje z p = 0,8 galgant (p 0,4; f 0,2; k 0,2; t 0,2); pierwszy token innego wiersza dostaje z p = g_line prefiks z
{o, y, d, s}. **Dopasowanie na TRAIN:** p₀ ∈ {0,05; 0,1; 0,2; 0,3} × g_line ∈ {0,1; 0,2; 0,3}; wybór minimalizuje sumę
kwadratów odchyleń standaryzowanych (F1, F4, F6, F9) między 3 replikacjami wielkości TRAIN a VMS TRAIN.

### D.3 Cechy (na próbie wielkości VMS TEST: 15 690 tokenów, całe wiersze)

F1 średnia długość tokenu; F2 odchylenie standardowe długości; F3 h1 entropia unigramów glifów; F4 h2 entropia warunkowa
glifu w słowie; F5 nachylenie Zipfa (rangi 1–min(500, typy), MNK na log10); F6 TTR pierwszych 10 000 tokenów; F7 udział
hapaksów wśród typów; F8 odsetek par sąsiednich tokenów w wierszu z w_t = w_{t+1}; F9 JSD [bit] między pierwszym glifem
tokenów otwierających wiersz (wiersze ≥ 2 tokeny) a pierwszym glifem pozostałych; F10 to samo dla ostatniego glifu
tokenów zamykających; F11 nadwyżkowa MI (ostatni glif w_t, pierwszy glif w_{t+1}) w wierszu = MI − średnia MI z 20
tasowań w wierszach; F12 F11 − nadwyżkowa MI tej samej pary przez granicę wiersza w akapicie (MI − średnia z 20 losowych
przeparowań); F13 V Craméra sekcja × typ (typy ≥ 5); F14 V Craméra ręka × typ; F15 odsetek 200 najczęstszych typów
mających sąsiada w odległości Levenshteina 1 wśród 2000 najczęstszych; F16 średnia (po tokenach od 6. w akapicie) min.
znormalizowanej odległości edycyjnej do 5 poprzednich tokenów akapitu minus to samo względem 5 tokenów z losowego innego
akapitu (średnia z 5 losowań). Glify: VMS — znaki EVA (U1); teksty jawne — litery; szyfry — symbole.

### D.4 Reguła PPC i rozstrzygnięcie

R = 40 replikacji na (rodzinę, ℓ), ziarna `R11|D|<rodzina>|<ℓ>|<r>`. Cecha **odtworzona**, gdy wartość VMS ZL3b TEST ∈ [q₂,₅; q₉₇,₅] replikacji.
S_rodziny = max po ℓ liczby odtworzonych cech (maks. 16). D0 nie startuje w rozstrzygnięciu.
**Wyraźny zwycięzca F:** S_F ≥ 13 i dla każdej innej rodziny G: S_F − S_G ≥ 2 albo (|S_F − S_G| ≤ 1 i c_G > c_F).
W każdym innym przypadku wynik = **„nierozstrzygnięte”** (z podaniem rodzin w remisie i najprostszej z nich jako
preferowanej przez oszczędność, ale nie zwycięskiej).

---

## 6. Część E — moduł `illustration_analysis` (oddzielony od tekstu)

### E.1 Pule obrazów (pobierane po rejestracji, deterministycznie)

- **VMS-H:** wszystkie strony z sekcją `H` w ZL3b, z manifestu Beinecke.
- **EUR-MS:** Heidelberg Cod. Pal. germ. 311 (zakres „Johannes Hartlieb, Kräuterbuch”), Cod. Pal. germ. 583 (zakres
  „Buch 1. Kräuter und Wurzen”), obrazy Wellcome z tytułem źródła „Livre des simples médecines, in French”.
- **EUR-PRINT:** obrazy Wellcome, tytuł źródła pasuje do /^(Ortus sanitatis|Hortus Sanitatis|Herbarius)/i.
- **CHN:** obrazy Wellcome, tytuł pasuje do /(Ming herbal|Chinese Materia Medica illustration|Bencao Gangmu)/i.
- **MOD-BOT (niepowiązane ilustracje roślin):** obrazy Wellcome z zapytań „plant, coloured etching”, „flowering plant
  coloured”, „watercolour plant”, których tytuł zawiera nawias z nazwą łacińską `\(([A-Z][a-z]+)( [a-z]+| sp\.)?\)`;
  etykieta = rodzaj.
- Limit 150 obrazów na pulę do analiz poziomu 1–2 (próba losowa `R11|E|<pula>`); kalibracja używa pełnych pul (do 400).
- Rozmiar: najdłuższy bok 512 px przez IIIF Image API.

### E.2 Przetwarzanie i cechy

- Pełna strona: dopełnienie do kwadratu (biel), skalowanie do 224 × 224.
- „Wycinek rośliny”: piksele o nasyceniu HSV > 0,25 i jasności > 0,15, domknięcie morfologiczne (15 px), największa
  składowa spójna, prostokąt + 5% marginesu; gdy składowa < 5% obrazu → cały obraz.
- Cechy główne: `facebook/dinov2-small` (Hugging Face, rewizja zapisana przy pobraniu), token CLS, normalizacja L2,
  podobieństwo kosinusowe. Cechy pomocnicze (odporność): histogram HSV 8×4×4 + HOG (OpenCV), L2.

### E.3 Kalibracja (warunek poziomu 2)

- **E-CAL-1 (przedstawienia naturalistyczne):** MOD-BOT z etykietą rodzaju; para dodatnia = ten sam rodzaj, **różne**
  dzieło źródłowe Wellcome. Zapytania = obrazy z ≥ 1 parą dodatnią. Metryki: recall@10, MRR; zerowa = 1000 permutacji
  etykiet. **Zaliczona**, gdy p < 0,01 i recall@10 ≥ 2 × średnia zerowa.
- **E-CAL-2 (przedstawienia przednowoczesne):** CHN z etykietą = tekst po ostatnim dwukropku w tytule (małe litery,
  bez interpunkcji); pary dodatnie = ta sama etykieta, różne dzieło. **Wykonalna**, gdy ≥ 30 zapytań ma parę dodatnią;
  zaliczona jak E-CAL-1.
- Poziom 2 dla VMS jest **zablokowany**, chyba że E-CAL-1 i E-CAL-2 są zaliczone.

### E.4 Trzy poziomy twierdzeń (nigdy przeskok z 1 do 3)

- **Poziom 1 — podobieństwo układu/stylu (zawsze liczone, opisowo):** dla każdej strony VMS-H średnie podobieństwo do 10
  najbliższych obrazów każdej puli (EUR-MS, EUR-PRINT, CHN, MOD-BOT); przydział = argmax. Test: odsetek stron VMS-H
  przydzielonych do najczęstszej puli vs 1000 permutacji etykiet pul między obrazami referencyjnymi. Kontrola dodatnia:
  50 odłożonych obrazów MOD-BOT musi trafiać do MOD-BOT (≥ 80%); kontrola układu: 30 losowych stron VMS spoza sekcji H.
  Wolno napisać tylko: „układ/styl stron VMS-H w przestrzeni cech jest najbliższy puli X” (p < 0,01) — bez źródła, gatunku, datowania.
- **Poziom 2 — podobieństwo konkretnej rośliny (tylko po zaliczonej kalibracji):** wycinki; dla każdej strony VMS-H 5
  najbliższych wycinków z EUR-MS ∪ EUR-PRINT ∪ CHN. **Kontrola losowych niepowiązanych roślin:** dla każdej strony s_top(ref) vs
  średnie s_top z 20 losowych podzbiorów MOD-BOT tej samej liczności; test Wilcoxona (znakowanych rang) po stronach. Gdy
  p ≥ 0,01 albo mediana różnic ≤ 0 → **metoda niewiarygodna dla VMS**, żadnych kandydatów nie raportuję jako podobnych.
  W przeciwnym razie raportuję kandydatów z podobieństwem ≥ progu t₀,₅ (precyzja par dodatnich ≥ 0,5 w kalibracji) i
  powyżej 95. percentyla podobieństw tej strony do MOD-BOT — każdy jako „kandydat do porównania historycznego i
  botanicznego” z jawną niepewnością, **bez nazwy gatunku**.
- **Poziom 3 — identyfikacja gatunku:** w tej serii **nie jest wykonywana** (wymaga niezależnych dowodów: ekspertyzy
  botanicznej, podpisów, tradycji tekstowej). CV jest wyłącznie generatorem kandydatów.

---

## 7. Tabela: twierdzenie → wymagany dowód (uzupełniana po obliczeniach o „uzyskany dowód” i „werdykt”)

| # | Twierdzenie | Wymagany dowód |
|---|---|---|
| T1 | VMS jest podstawieniem (mono/homofonicznym/pozycyjnym) języka ℓ; „kandydacka hipoteza odszyfrowania” | kalibracja (a)–(c) zaliczona dla (v, ℓ) i C1–C7 dla (v, ℓ, U) |
| T2 | Solver jest wiarygodny na szyfrach tej długości | kalibracja (a)–(c) |
| T3 | VMS ma klasy słów o stabilnych rolach pozycyjnych | B: klasy stabilne + Δ_class i Δ_pos wykryte (B.4) |
| T4 | W wierszu VMS jest zależność sąsiednia ponad pozycją | B: Δ_dep wykryte z NULL-SHUF-10 |
| T5 | Sekcja / ręka zmienia „gramatykę” (przejścia klas) | B: Δ_sec / Δ_hand wykryte z LABEL-PERM-10 |
| T6 | Zależności z T3–T5 są specyficzne dla VMS (nie występują w Naibbe/Naibbe-L/tekście naturalnym/losowym) | B: dolne granice w kontrolach ≤ 0 |
| T7 | Mechanizm X najlepiej wyjaśnia VMS | D: reguła wyraźnego zwycięzcy (D.4) |
| T8 | Strony zielnikowe VMS przypominają układem/stylem pulę X | E: poziom 1, p < 0,01 + kontrola dodatnia |
| T9 | Roślina z f. N przypomina konkretną ilustrację Y | E: kalibracja + kontrola MOD-BOT + progi (poziom 2) |
| T10 | Roślina z f. N to gatunek Z | poziom 3 — poza zakresem; niedopuszczalne w tej serii |

## 8. Reguła końcowa (dokładnie jeden z trzech wniosków; numeracja jak w zleceniu, sprawdzane od 3 do 1)

- **Wniosek 3 — „Kandydacka hipoteza odszyfrowania przeszła wszystkie wcześniej zarejestrowane kontrole”** — tylko gdy
  T1 jest spełnione dla co najmniej jednej trójki (v, ℓ, U).
- W przeciwnym razie **wniosek 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”** — gdy co najmniej jedna
  para (v, ℓ) zaliczyła kalibrację i została zastosowana do VMS.
- W przeciwnym razie **wniosek 1 — „Metoda nie przeszła kalibracji — nie stosujemy jej do VMS”**.

Wyniki B, D i E są raportowane osobno w częściach „co model wykrył / czego nie wykrył / czego nie wolno wnioskować”.
Słów „złamane”, „odszyfrowane”, „rozwiązane”, „przełom”, „odczyt” (w znaczeniu twierdzenia o VMS) używam tylko przy wniosku 1.

## 9. Czego nie wolno wnioskować (zapisane z góry)

- Z wyższego G na VMS niż na tekście losowym — że VMS jest językiem ℓ (G może wynikać z regularności słowotwórczej VMS;
  dlatego kontrolą są Naibbe i Naibbe-L, nie tylko tekst losowy).
- Z wybrania „najlepszego” języka spośród pięciu — że VMS jest w tym języku (wybór z wielu bez C1–C7 to dopasowanie).
- Z klas HMM — czegokolwiek o znaczeniu słów (części mowy, kategorie semantyczne).
- Z dopasowania części cech przez generator — że to mechanizm powstania VMS (D wymaga ≥ 13/16 cech i przewagi).
- Z podobieństwa układu stron do zielników — pochodzenia, datowania, autora ani gatunków roślin.

## 10. Testy kodu (wymóg F)

Każdy skrypt serii 7 ma test jednostkowy i syntetyczny test kontrolny (`tests/test_series7_*.py`): HMM — zgodność
forward z pełnym wyliczeniem na małym przykładzie, monotoniczność EM, odzysk klas z danych wygenerowanych z HMM, brak klas
na danych bez struktury, niezmienniczość względem permutacji alfabetu; LM — normalizacja rozkładów; solver — odzysk klucza
na syntetycznym szyfrze K1/K2/K3, brak wyniku solve-like na tekście losowym; generatory D — kształt wyjścia, reguły
self-citation; cechy D — wartości na przykładach o znanym wyniku; E — wycinek na obrazie syntetycznym, retrieval na
syntetycznych kształtach z kontrolą losową, bramki poziomów 2–3.

## 11. Budżet obliczeń

Wszystkie liczby iteracji, restartów i replikacji są zamrożone powyżej. Jeżeli budżet okaże się niewykonalny w środowisku
(2 CPU), zmiana jest dopuszczalna tylko jako odchylenie zapisane **przed** obliczeniem części, której dotyczy, i musi
dotyczyć jednakowo VMS i wszystkich kontroli.

---

## Odchylenia i doprecyzowania zapisane przy implementacji — 2026-10-03, **przed** jakimkolwiek obliczeniem rejestrowanym (VMS, kontrole, kalibracja, obrazy)

Powstały podczas pisania kodu i testów jednostkowych na danych syntetycznych. Jedyne liczby z danych, które widziałem
przed ich zapisaniem: rozmiary korpusów (§0) oraz parametr S z D.1 (liczba typów glifów EVA o częstości ≥ 0,1% w VMS
TRAIN = 18), policzony przez test generatora.

- **D1 (B, jednostka bootstrapu i fałd CV).** Korpusy kontrolne LAT-R, LAT-P, ITA-V, NAI-R, NAI-L i MONO-LAT mają jeden
  dokument (brak stron). Dla korpusów, których TEST ma < 20 dokumentów, jednostką bootstrapu, fałd wyboru K i połówek
  ARI_half jest **akapit** (jak w H8 serii 1); dla VMS i BANANA-V — strona, jak zarejestrowano.
- **D2 (D, zbiory symboli D3/D4/D7).** S = 18 jest mniejsze od każdego alfabetu tekstu jawnego (LAT 24, ITA 26, DEU 26,
  HEB 22, ARA 41), więc szyfr homofoniczny lub pozycyjny bez scalania liter na S symbolach nie istnieje. Zamiast
  wyłączać te rodziny: D3 używa reguły K2 (S₂ = max(40, ⌈1,5·V⌉) symboli), D4 i D7 reguły K3 (V symboli). S jest raportowane.
  Tabela złożoności c zostaje bez zmian (D3, D4: 2; D7: 5), choć S nie jest już dopasowywane — to zawyża złożoność tych
  rodzin o 1 i działa na ich niekorzyść w regule oszczędności. Rodziny „ze scalaniem liter” nie są dodawane (nie były zarejestrowane).
- **D3 (C, tokeny UNK).** Nieczytelne tokeny VMS (`UNK`) są usuwane ze strumienia słów solvera (TRAIN i TEST); dla
  przebiegów zerowych i kalibracji nie występują.
- **D4 (E, cechy w kalibracji).** E-CAL-1 i E-CAL-2 liczone są na **wycinkach roślin** (te same cechy co poziom 2, który
  kalibracja ma uprawomocnić); poziom 1 — na pełnych stronach, jak zarejestrowano.
- **D5 (E, „dzieło źródłowe”).** = `source.id` rekordu obrazu w API Wellcome. Wiele rekordów Wellcome Images to osobne
  „dzieła” nawet dla ilustracji z tej samej książki, więc warunek „różne dzieło” nie gwarantuje niezależnego przedstawienia;
  raportuję liczbę par dodatnich o podobieństwie > 0,95 (prawie duplikaty) jako ograniczenie.
- **D6 (E, wektor CLS).** Używam `pooler_output` modelu DINOv2 z `transformers` = token CLS po końcowej normalizacji warstwy.
- **D7 (B, LABEL-PERM).** Model B1 bez etykiet jest wspólny dla danych z permutacją i bez (B1 nie zależy od sekcji/rąk);
  ponownie dopasowywany jest tylko B2.
- **D8 (E, statystyka poziomu 1).** Test syntetyczny (`tests/test_series7_illustrations.py`) pokazał, że zarejestrowana
  statystyka „odsetek stron VMS-H w najczęstszej puli” ma bardzo małą moc dla jednorodnego zbioru zapytań: przy permutacji
  etykiet pul podobne strony często i tak trafiają razem do jednej puli (w teście syntetycznym z wyraźnie rozdzielonymi
  pulami p = 0,020 > 0,01, czyli wynik nieistotny mimo prawdziwego podobieństwa). Statystyka testu
  zastąpiona przez **średni margines** pmax: dla puli X średnia po stronach VMS-H z [wynik(X) − najlepszy wynik innej
  puli]; obserwowana = maksimum po pulach; zerowa = to samo przy 1000 permutacjach etykiet pul. Statystyka zarejestrowana
  jest nadal liczona i raportowana (`p_registered_share_statistic`). Kontrola dodatnia i warunek p < 0,01 bez zmian.
- **D9 (E, błąd implementacji naprawiony przed obliczeniem jakiejkolwiek statystyki E).** Pierwsze uruchomienie modułu
  zbudowało pule bez 11 obrazów Wellcome „Livre des simples médecines, in French”, bo API zwraca ten tytuł w postaci
  Unicode NFD, a wyrażenie regularne puli było w NFC. Przerwałem przebieg w trakcie liczenia cech (żadna statystyka E nie
  została policzona ani obejrzana), dodałem normalizację NFC tytułów i test regresyjny, usunąłem `pools.json` i
  uruchomiłem moduł od nowa. Opis w `negative_results/IMPLEMENTATION_ERRORS_S7.md`.

---

## Analiza eksploracyjna ES7-1 (post hoc, poza rejestracją) — zapisana po obejrzeniu wyłącznie dopasowania D6 na TRAIN, **przed** obejrzeniem jakiegokolwiek wyniku części D na TEST

Dopasowanie D6 na VMS TRAIN (`results/series7/d6_fit.json`) pokazało, że zarejestrowany generator self-citation dryfuje:
średnia długość tokenu ok. 20 glifów wobec 4,99 w VMS TRAIN (dodawanie glifów przeważa nad usuwaniem, a tokeny są
kopiowane pokolenie po pokoleniu). To wada mojej minimalnej implementacji, nie test hipotezy Timma i Schinnera.
**Rozstrzygnięcie D pozostaje liczone z zarejestrowanym D6.** Osobno, jako eksploracja: D6b = D6 + reguła „dopóki token
jest dłuższy niż L95 (95. percentyl długości tokenu VMS TRAIN), usuń pierwszą lub ostatnią grupę glifów (reguła III)”;
ta sama siatka (p₀ × g_line) i funkcja celu na TRAIN, 40 replikacji, te same cechy i reguła odtworzenia. Raportuję liczbę
odtworzonych cech D6b i — wyłącznie informacyjnie — jakie byłoby rozstrzygnięcie D, gdyby D6b zastąpił D6.
Kod: `methods/exploratory_s7.py`; wynik: `results/series7/exploratory_d6b.json`.

---

## Uwagi zapisane **po** obliczeniach (wynik niezależnej weryfikacji faktów, 2026-10-03) — nie zmieniają żadnej reguły

- **Erratum do §8.** Zdanie „Słów … „odczyt” … używam tylko przy wniosku 1” powstało przed przenumerowaniem wniosków na
  numerację zlecenia; zgodnie z intencją dotyczy wniosku **3** („Kandydacka hipoteza odszyfrowania przeszła…”).
- **Chronologia ES7-1.** `ppc.json` (wszystkie wyniki części D na TEST) został zapisany o 22:30:45 UTC, a sekcja ES7-1
  zacommitowana o 22:33:32 UTC. Oświadczam, że wyników D na TEST nie oglądałem przed zapisaniem ES7-1 (obejrzałem je w
  tym samym poleceniu, które uruchomiło ES7-1, po commicie) — git tego nie dowodzi.
- **D9** powstało po przerwanym przebiegu E, który zdążył zbudować pule i zacząć liczyć cechy (bez żadnej statystyki).
- **Doprecyzowania kodu bez odchylenia od wyników:** „remis” w D.4 = rodziny z wynikiem ≥ najlepszy − 1 (interpretacja
  z kodu `methods/ppc.py`; przy ścisłej równości D7 byłby sam na szczycie, ale z wynikiem 4/16 < 13 i tak bez zwycięzcy);
  macierz dyskryminacji rodzin obejmuje K1–K3 (K4 nie ma acc_TEST; jego G jest w tabeli kalibracji); rozmiary kontrol
  B po obcięciu: LAT-R i MONO-LAT 11 746 / 11 821, LAT-P 4 514 / 4 440, ITA-V 19 144 / 15 710, NAI-R i NAI-L
  19 166 / 15 814 (całe akapity, ostatni przekracza próg) — teraz w tabeli B raportu.
- Błędy implementacji E3–E7: `negative_results/IMPLEMENTATION_ERRORS_S7.md`.
