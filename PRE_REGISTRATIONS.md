# PRE_REGISTRATIONS — hipotezy zapisane przed testem

**Rejestracja R1:** 2026-09-28T12:10Z (UTC). Dowodem kolejności jest historia gita: ten plik
trafia do repozytorium w pierwszym commicie, **zanim** powstał kod analiz, zanim zbudowano korpusy
kontrolne i zanim policzono jakąkolwiek statystykę na zbiorze TRAIN lub TEST tego repozytorium.
Wyniki TRAIN są commitowane osobno i **przed** uruchomieniem etapu TEST (`python -m analysis.run_all --stage test`
odmawia pracy, jeśli w `results/train/` nie ma zapisanych wyników TRAIN z tym samym skrótem SHA-256 tego pliku).

Zmiany po rejestracji są dopuszczalne tylko jako **poprawki R2, R3…** dopisane na końcu pliku,
z datą, powodem i informacją, czy poprawka powstała przed czy po obejrzeniu wyników TRAIN.
Poprawka po obejrzeniu wyników TEST nie może zmienić rozstrzygnięcia żadnej hipotezy.

---

## 0. Co wiedziałem przed rejestracją (ujawnienie)

To nie jest analiza na ślepo w całości. Przed rejestracją:

1. W poprzednim audycie (`voynich_audit`, a6_morphology_oos) policzyłem na **całym** ZL3b, bez podziału:
   tokeny zaczynające się od `y` są ok. 2,95× częstsze na początku wiersza; ok. 70% tokenów z końcowym `m`
   stoi na końcu wiersza (×5,9); 200/260 (77%) akapitów zaczyna się od słowa z galgantem.
   Hipotezy H1a–H1c są więc **replikacją** na odseparowanych foliach, nie odkryciem.
2. Literatura: Currier (1976) — wiersz jako jednostka funkcjonalna; E. Vogt (2012, *The Line as a Functional
   Unit in the Voynich Manuscript*) — pierwsze słowo wiersza dłuższe, drugie krótsze, brak takiego efektu
   w tekstach łacińskich/włoskich/niemieckich przełamanych na wiersze; P. Feaster (2022, *Rightward and
   Downward Grapheme Distributions in the Voynich Manuscript*, Int. Conf. on the Voynich Manuscript, CEUR-WS
   Vol-3313) — `m`, `g` na końcach wierszy, `p`, `f` w pierwszych wierszach akapitów.
3. F. Stalnecker (`voynich-evidence`, reprodukcja 6/6 PASS) raportuje „prawa gramatyczne” GL13/32/54/57/85
   jako ilorazy częstości bez testu istotności i bez kontroli generatywnej.
4. Szyfr Naibbe (Greshko 2025) usuwa spacje tekstu jawnego i szyfruje 1–2-literowe kawałki niezależnie od
   pozycji w wierszu. Pozycyjne efekty w szyfrogramie mogą się więc pojawić **tylko** jako echo struktury
   wierszy tekstu jawnego (np. wiersz = werset Dantego). Nie liczyłem tego wcześniej.
5. Nie liczyłem wcześniej niczego z H3–H8, H11, H12 ani skanów z H0 dla tych czterech foliów.

## 1. Dane i przetwarzanie (zamrożone)

- **Główna transliteracja:** ZL3b (`data/raw/ZL3b-n.txt`, SHA-256 `bf5b6d4a…ccafc`). **Odporność:** IT2a
  (Takahashi, `data/raw/IT2a-n.txt`, SHA-256 `7f27a8b0…6fb5`). Żadnych danych z ekstrakcji Vision API/LLM.
- **Jednostki:** tylko tekst akapitowy (drugi znak typu locus = `P`: `@P0`, `+P0`, `*P0`, `=Pt`, `+Pb`…).
  Etykiety, teksty kołowe i radialne są wyłączone.
- **Tokenizacja:** `.` i `,` (niepewna spacja) = granica słowa; `[a:b]` → pierwszy wariant; `{..}` → litery
  w środku; komentarze `<!…>` usunięte; każdy inny znacznik `<…>` = granica słowa. Token zawierający `?`, `*`,
  kod rzadkiego glifu `@nnn;` lub znak spoza a–z → placeholder `UNK` **na swoim miejscu** (pozycje pozostałych
  tokenów nie przesuwają się). Pozycje zajęte przez `UNK` są pomijane w liczeniu, ale liczą się do długości wiersza.
- **Akapit:** zaczyna się od znacznika `<%>` (albo nową stroną), kończy znacznikiem `<$>`.
- **Pozycje:** F = pierwszy token wiersza, L = ostatni, I = wszystkie pomiędzy. Testy F/I/L używają wierszy
  o długości ≥ 3 tokeny.
- **Podział TRAIN/TEST:** `data/split/folio_split.json` (ziarno 1912; jednostka = strona folio, f67v1+f67v2 razem;
  warstwy = sekcja `$I` × język Currier `$L`; w każdej warstwie n//2 foliów do TEST). 99 foliów TRAIN
  (2218 wierszy), 92 folia TEST (1901 wierszy).
- **Protokół:** każda hipoteza jest liczona na TRAIN (raportowane) i na TEST (rozstrzygające). Progi dotyczą TEST.
  Parametry modeli (H5 słownik wnętrza, H8, H11, H12) uczone **wyłącznie** na TRAIN.

## 2. Kontrole (definicje zamrożone)

| Kod | Co to jest | Rola |
|---|---|---|
| `NULL-SHUF` | VMS TEST z tokenami przetasowanymi **w obrębie każdego wiersza** | kontrola negatywna każdego testu pozycyjnego |
| `BANANA` | VMS TEST, każdy token zastąpiony losowym ciągiem tej samej długości z rozkładu unigramów glifów VMS | kontrola negatywna „banana” |
| `LAT-R` | łacińska proza (Gesta Romanorum + Apicius, *De re coquinaria*) pocięta na wiersze wg rozkładu długości wierszy i akapitów VMS TRAIN | język naturalny bez struktury wiersza |
| `LAT-P` | Pliniusz, NH XVI, z łamaniem wierszy wydania drukowanego (plik wejściowy Greshko) | łacina z fizycznymi wierszami |
| `ITA-V` | Dante, *Commedia*: wiersz = werset, akapit = tercyna | tekst z prawdziwą strukturą wiersza |
| `NAI-P` | opublikowany szyfrogram Naibbe Greshko dla NH XVI (wiersz = wiersz drukowany) | Naibbe na łacinie z wierszami |
| `NAI-V` | Naibbe (kod Greshko, wersja z artykułu, ziarno 2025) zastosowany wiersz po wierszu do wersetów *Commedii* | Naibbe z silną strukturą wiersza tekstu jawnego |
| `NAI-R` | Naibbe (to samo) na ciągłym strumieniu `LAT-R`, szyfrogram pocięty wg rozkładu długości wierszy VMS TRAIN | Naibbe bez struktury wiersza |

Kontrole bez folio dzielone są na TRAIN/TEST według parzystości numeru akapitu (parzyste → TRAIN).
Albertanus z Brescii (używany w poprzednim audycie) został **wyłączony przed jakąkolwiek analizą**: tekst źródłowy
w The Latin Library ma sklejone słowa na utraconych łamaniach wierszy (np. `diligatfilialem`, `moribusconformare`),
co fałszowałoby statystyki pierwszej/ostatniej litery.

## 3. Rodziny testów i korekta

- **Rodzina pierwszorzędowa (Holm, α = 0,01):** H1a, H1b, H1c, H4, H5a, H8.
- **Rodzina drugorzędowa (Holm, α = 0,01):** H3-first, H3-last, H5b-d, H5b-s, H5b-o, H5b-q, H6, H7, H11, H12a, H12b.
- H0, H2, H9, H10 to porównania/odporność z własnymi kryteriami (bez Holma; każde p < 0,01).
- Testy permutacyjne: 10 000 permutacji (pierwszorzędowe), 2 000 (drugorzędowe);
  p jednostronne = (1 + #{T_null ≥ T_obs}) / (1 + B). Bootstrap: 1 000 prób po foliach (VMS) lub akapitach (kontrole).
- Ziarno analiz: 20260928 (+ stały offset dla każdego testu).
- **Wynik „pozytywny” wymaga łącznie:** progu wielkości efektu, p po korekcie Holma < 0,01 na TEST i braku
  efektu w kontroli negatywnej właściwej dla testu (p > 0,05): `NULL-SHUF` i `BANANA` dla testów pozycyjnych
  (H1, H3–H8, H12), losowy słownik o tej samej częstości i permutacja etykiet dla H11.
  Inaczej wynik trafia do `results/negative_findings.md`.

## 4. Hipotezy

### H0 — integralność danych wobec skanów Beinecke
Na 4 foliach TEST (f2v — H/A, f26r — H/B, f111r i f113r — S/B) wycinam lewą i prawą krawędź bloku tekstu
z oficjalnych skanów IIIF Yale (manifest 2002046) i odczytuję pierwszy i ostatni glif każdego wiersza
**bez wyświetlania transliteracji**. Odczyty zapisuję i commituję w `results/scan_check/readings.tsv`
**przed** porównaniem z ZL3b. Cechy binarne: pierwszy glif = `y`; pierwszy glif ∈ {p,t,k,f}; ostatni glif = `m`.
**Kryterium:** zgodność ≥ 90% dla każdej cechy na wierszach, które da się jednoznacznie przyporządkować.
Zastrzeżenie: mój odczyt glifów ma znany błąd (w poprzednim audycie przeoczyłem `y` na f112v), więc niezgodność
może być moim błędem; wycinki są w repo do weryfikacji przez człowieka.

### H1a — `y` na początku wiersza (replikacja)
Populacja: wiersze ≥ 3 tokeny, **nie** pierwsze w akapicie. E = P(pierwszy glif = `y` | F) / P(pierwszy glif = `y` | I),
I z tych samych wierszy. Null: permutacja tokenów w obrębie wiersza. **Pozytyw:** E ≥ 2,0 i p_Holm < 0,01.

### H1b — `m` na końcu wiersza (replikacja)
Populacja: wszystkie wiersze ≥ 3 tokeny. E = P(ostatni glif = `m` | L) / P(ostatni glif = `m` | I).
**Pozytyw:** E ≥ 3,0 i p_Holm < 0,01.

### H1c — galganty na początku akapitu (replikacja)
Populacja: pierwsze wiersze akapitów, ≥ 3 tokeny. E = P(pierwszy glif ∈ {p,t,k,f} | F) / P(to samo | I), I z tych
samych wierszy. **Pozytyw:** E ≥ 3,0 i p_Holm < 0,01.

### H1d — profil eksploracyjny (bez progu)
Dla każdego glifu: wzbogacenie jako pierwszy glif na F i ostatni na L (TEST, p z korektą Holma w obrębie profilu);
średnia długość tokenu na F, na drugiej pozycji i na I (sprawdzenie efektu Vogta). Tylko opis.

### H2 — czy Naibbe odtwarza H1a–H1c
Te same statystyki na `NAI-P`, `NAI-V`, `NAI-R` (wszystkie wiersze danej kontroli, 10 000 permutacji).
Naibbe **odtwarza** efekt X, jeśli E ≥ 1,5 i p < 0,01 w tym samym kierunku.
Przewidywanie: `NAI-R` nie odtwarza żadnego. Dla `NAI-P` i `NAI-V` brak przewidywania — to pytanie otwarte.
Reguła wniosku: efekt VMS jest „niewyjaśniony przez Naibbe w opublikowanej postaci” tylko jeśli przechodzi H1x
na TEST i **żadna** z trzech kontroli Naibbe go nie odtwarza.

### H3 — zależność pozycja–glif bez założeń o alfabecie
Dla każdego wiersza ≥ 3 tokeny bierzemy trójkę: F, L i jeden losowy token I (klasy zrównoważone 1/3).
U = [MI(klasa; glif) − średnia MI po 200 tasowaniach wewnątrz wiersza] / H(glif), osobno dla pierwszego
glifu (H3-first) i ostatniego (H3-last). Wszystkie korpusy podpróbkowane do tej samej liczby wierszy
(minimum po korpusach, 50 powtórzeń; raport mediany i przedziału 2,5–97,5%).
**Pozytyw dla VMS TEST:** U ≥ 0,01, U ≥ 3 × max(U) z `LAT-R`, `LAT-P`, `NAI-R`, i dolna granica przedziału VMS
powyżej górnej granicy każdej z tych trzech kontroli; p (permutacja wewnątrz wiersza) po Holmie < 0,01.
`ITA-V`, `NAI-V`, `NAI-P` raportowane opisowo.

### H4 — styk słów przez granicę wiersza
Pary sąsiednich tokenów: wewnątrz wiersza (w_i, w_{i+1}) oraz przez granicę (ostatni token wiersza j, pierwszy
wiersza j+1, oba w tym samym akapicie). X = ostatni glif lewego, Y = pierwszy glif prawego. MI z odjętym
biasem (200 tasowań Y), pary wewnętrzne podpróbkowane do liczby par granicznych (200 powtórzeń, mediana).
D = MI_wewn − MI_gran [bity], R = MI_gran / MI_wewn.
p: permutacja etykiet „wewnątrz/granica” między parami (10 000). **Pozytyw (VMS TEST):** R < 0,5, górna granica
bootstrapu R < 0,8, p_Holm < 0,01.
**Warunek ważności metody:** dla `NAI-R` (granice wierszy arbitralne) przedział R musi zawierać 1; jeśli nie —
metoda uznana za wadliwą, a H4 za nierozstrzygniętą.

### H5a — czy `y` na początku wiersza to przedrostek do zwykłego słowa (nowe, na ślepo)
V_I = typy o liczności ≥ 5 wśród tokenów I w TRAIN (zamrożone). A = tokeny F (wiersze nie-pierwsze w akapicie)
zaczynające się od `y`, długość ≥ 3. B = tokeny I zaczynające się od `y`, długość ≥ 3.
trafienie(t) = t[1:] ∈ V_I. RR = trafienia(A)/|A| : trafienia(B)/|B|, test Fishera jednostronny.
**Pozytyw:** RR ≥ 1,5 i p_Holm < 0,01; w `NULL-SHUF` RR < 1,2.
Interpretacja dopuszczalna przy wyniku pozytywnym: „`y` na początku wiersza zachowuje się jak element doklejany
do słów występujących normalnie wewnątrz wiersza”. Niedopuszczalna: cokolwiek o znaczeniu `y`.

### H5b — to samo dla pierwszego glifu `d`, `s`, `o`, `q` (drugorzędowe)
Definicje jak H5a z podmienionym glifem. Pozytyw: RR ≥ 1,5 i p_Holm < 0,01.

### H6 — galgant na początku akapitu jako przedrostek
A = tokeny F pierwszych wierszy akapitów zaczynające się od {p,t,k,f}, długość ≥ 3; B = tokeny I (wszystkie wiersze)
zaczynające się od {p,t,k,f}, długość ≥ 3; trafienie = t[1:] ∈ V_I. Pozytyw: RR ≥ 1,5 i p_Holm < 0,01.

### H7 — końcowe `m` jako wariant innego zakończenia
A = tokeny L kończące się na `m`, długość ≥ 2; B = tokeny I kończące się na `m`, długość ≥ 2.
trafienie(t) = istnieje x ∈ {r, l, n, s, y, iin} takie, że t[:-1] + x ∈ V_I. Pozytyw: RR ≥ 1,5 i p_Holm < 0,01.

### H8 — ile informacji niesie pozycja (model językowy, na ślepo)
M0: unigram wszystkich tokenów TRAIN (add-k, k = 0,5, klasa UNK dla nieznanych). M1: unigram zależny od pozycji
(F-akapitu, F, L, I), interpolowany z M0, λ = 0,5. G = średni log2 P_M1 − log2 P_M0 na tokenach TEST (bity/token).
p: permutacja tokenów TEST wewnątrz wierszy (model bez zmian). Bootstrap po foliach TEST.
**Pozytyw:** G ≥ 0,05, dolna granica przedziału > 0, p_Holm < 0,01, i G_VMS ≥ 2 × max(G) z `LAT-P`, `NAI-P`, `NAI-R`.

### H9 — odporność H1a i H1b
Pozytyw H9 wymaga, by H1a i H1b przeszły osobno: (a) na IT2a TEST z progami H1; (b) dla każdej ręki
(`$H` = 1, 2, 3; ręce z ≥ 100 wierszami TEST) z E ≥ 1,5 i p < 0,05; (c) na wierszach bez przerwy rysunkowej
`<->`; (d) przy niepewnych spacjach `,` traktowanych jako brak spacji.

### H10 — prawa gramatyczne Stalneckera (GL13, GL32, GL54, GL57, GL85)
(a) Kalibracja: jego loader i definicje przeniesione 1:1 na pełny ZL3b muszą odtworzyć jego ilorazy
6,479 / 4,965 / 1,757 / 5,604 / 0,330 (±0,001). (b) Te same definicje ilorazów (opener = pierwszy wiersz akapitu,
kontynuacja = pozostałe) na VMS TRAIN i TEST, z p z permutacji wewnątrz wiersza (2 000).
Prawo **replikuje się**, jeśli na TEST iloraz spełnia jego próg i p < 0,01. (c) Te same ilorazy na `NAI-P`,
`NAI-V`, `NAI-R`: prawo jest **specyficzne dla VMS**, jeśli żadna kontrola Naibbe nie spełnia jego progu przy p < 0,01.

### H11 — test „znaczenia” na ślepo: czy słowa przewidują sekcję (jedyny test semantyczny)
Tylko folia języka Currier B, sekcje H, B, S. TRAIN: dla typów z ≥ 5 wystąpieniami liczę udział sekcji
znormalizowany przez rozmiar sekcji; typ z udziałem ≥ 0,8 trafia do słownika słowo → sekcja.
TEST: trafność = odsetek tokenów TEST ze słownika, dla których sekcja folio = etykieta.
Kontrola (zasada 3): 1 000 losowych słowników — każde hasło zastąpione losowym typem TRAIN z tego samego
przedziału częstości (kosze log2), z tą samą etykietą. Druga kontrola: permutacja etykiet sekcji między foliami TEST.
**Pozytyw:** p < 0,01 względem losowych słowników po Holmie i trafność − średnia losowych ≥ 0,10.
Wynik pozytywny oznacza tylko „rozkład słownictwa zależy od sekcji” — nie tłumaczenie. Raportuję skład rąk
pisarskich w sekcjach, bo ręka i sekcja mogą być nierozdzielne.

### H12 — mechanizm: przekształcenie słowa czy osobne słownictwo pozycji (porównanie modeli generatywnych)
P_I: model słów wnętrza TRAIN, P_I(w) = (c_I(w) + a·Q(w)) / (N_I + a), a = liczba typów I, Q = model bigramów
znaków (add-0,5, ≥ 1 znak). Dla tokenów F (wiersze nie-pierwsze w akapicie):
- M_voc: (c_F(w) + b·P_I(w)) / (N_F + b), b = liczba typów F w TRAIN (pamięć słownictwa pozycji);
- M_tr: λ0·P_I(w) + λ1·Σ_g π_g·[w = g + v]·P_I(v) + λ2·Σ_g ρ_g·[w₀ = g]·Σ_h P_I(h + w[1:])
  (dopisanie glifu albo podmiana pierwszego glifu; λ, π, ρ z EM na TRAIN).
H12a: ΔLL = średni log2 P_Mtr − log2 P_Mvoc na tokenach F z TEST. **Pozytyw:** ΔLL > 0, dolna granica bootstrapu
po foliach > 0, p_Holm < 0,01 (p z bootstrapu: odsetek prób z ΔLL ≤ 0).
H12b: analogicznie dla tokenów L (dopisanie ostatniego glifu albo podmiana ostatniego glifu).
Raportuję też M0 = P_I oraz nauczone π, ρ.

## 5. Reguła końcowa

Jeśli żaden wynik nie przejdzie kryteriów, głównym wnioskiem raportu jest: **„brak przekonującego rozwiązania;
potwierdzone są tylko opisane właściwości statystyczne tekstu”**. Słowa „złamane”, „rozwiązane”, „przełom”,
„sukces” nie występują w wynikach, chyba że obok stoi test, n i wynik kontroli negatywnej — a żaden z powyższych
testów nie dotyczy odczytania treści, więc nie mogą wystąpić w odniesieniu do odczytania manuskryptu.

---

## Poprawka R2 — 2026-09-28T12:40Z, **przed** policzeniem jakiegokolwiek wyniku (TRAIN ani TEST)

Powód: podczas pisania kodu H12 zauważyłem wadę projektu R1. M_voc ze stałym b = liczba typów F zapamiętuje
słownictwo pozycji nawet wtedy, gdy pozycja nic nie znaczy; płaci za to wariancją. M_tr w takiej sytuacji dostaje
λ0 ≈ 1 i sprowadza się do P_I. Kryterium „ΔLL > 0” faworyzowałoby więc M_tr także na danych bez efektu.
Zmiany (dotyczą tylko H12 i szczegółów obliczeń, nie progów H1–H11):

1. **H12:** b w M_voc wybierane na TRAIN przez maksymalizację wiarygodności leave-one-out
   (P_loo(t) = (c_F(t) − 1 + b·P_I(t)) / (N_F − 1 + b)) na siatce b ∈ {2⁰, 2¹, …, 2²⁰}. Dodaję model
   M_both = (c_F(w) + b′·P_Mtr(w)) / (N_F + b′), b′ tak samo z LOO — czy po przekształceniu zostaje jeszcze
   słownictwo specyficzne dla pozycji. Kryterium H12a/H12b bez zmian (ΔLL = M_tr − M_voc na TEST, dolna granica
   bootstrapu > 0, p_Holm < 0,01). Dodatkowo raportuję ΔLL(M_both − M_tr).
2. **Kontrola negatywna H12:** modele uczone na TRAIN przetasowanym wewnątrz wierszy i oceniane na TEST
   przetasowanym wewnątrz wierszy (`NULL-SHUF` dla obu części). Oczekiwanie: ΔLL ≈ 0; jeśli p < 0,05 — H12 nie może
   być uznana za pozytywną (metoda faworyzuje M_tr).
3. **Szczegóły obliczeniowe (nie zmieniają statystyk):** w bootstrapie H4 wewnętrzne odjęcie biasu używa
   20 tasowań i 20 podpróbek na próbę bootstrapową (200 w estymacji punktowej); tokeny o długości 1 w H12
   mają składnik „dopisania” równy 0; alfabet modelu znaków Q = a–z.

Uwaga do R2: tekst napisany ok. 12:40Z, zacommitowany o 17:32Z (commit `b9968a3`) z powodu kilkugodzinnej
niedostępności narzędzia powłoki. W tym czasie nie uruchomiono żadnej analizy; historia gita nie zawiera
żadnych plików wyników przed commitem etapu TRAIN.

---

## Poprawka R3 — 2026-09-28T17:37Z, **przed** policzeniem jakiegokolwiek wyniku na danych VMS lub kontrolach

Powód: test jednostkowy `test_h12_null_after_shuffle_is_small` (dane syntetyczne z przedrostkiem `y`, po
przetasowaniu wewnątrz wierszy — czyli **bez** efektu pozycji) dał ΔLL(M_tr − M_voc) = +0,27 bita. Kryterium R1/R2
mierzyło więc lepszą morfologię (model przekształceń jest lepszym modelem słów w ogóle), a nie pozycję.
Poprawka H12 (definicje w `analysis/h12_affix_models.py`):

- P_I uczone na tokenach wnętrza **parzystych** wierszy TRAIN; parametry przekształceń θ_I uczone EM na tokenach
  wnętrza **nieparzystych** wierszy (odłożonych względem P_I); θ_E uczone EM na tokenach krawędzi TRAIN
  (też odłożonych względem P_I). T(θ) = λ0·P_I + λ1·π·P_I(reszta) + λ2·ρ·Σ_h P_I(h+reszta).
- M0 = T(θ_I) (te same przekształcenia co we wnętrzu), M_tr = T(θ_E), M_voc = pamięć słów krawędzi nad M0,
  M_both = pamięć słów krawędzi nad M_tr (b, b′ z leave-one-out na TRAIN, jak w R2).
- **Statystyka rozstrzygająca H12a/H12b:** ΔLL = LL(M_both) − LL(M_voc) na tokenach krawędzi TEST, czyli: czy
  nadanie krawędzi własnych częstości dopisywania/podmiany glifu poprawia przewidywanie ponad samą pamięć słów
  pozycji. **Pozytyw:** ΔLL > 0, dolna granica bootstrapu po foliach > 0, p_Holm < 0,01, a w kontroli
  `NULL-SHUF` (TRAIN i TEST przetasowane w wierszach) p > 0,05.
- Raportowane dodatkowo: ΔLL(M_tr − M0) (sam efekt zmiany częstości przekształceń), ΔLL(M_both − M_tr)
  (resztkowe słownictwo pozycji), ΔLL(M_tr − M_voc).
- Znane ograniczenie (z testów jednostkowych): gdy efekt pozycji jest czysto leksykalny, ΔLL wychodzi ujemne
  (składniki przekształceń działają wtedy jak wygładzanie słów nieznanych i szkodzą znanym słowom). Wynik ujemny
  H12 oznacza więc „brak dowodu na mechanizm przekształcenia”, a nie „dowód na osobne słownictwo”.

Pozostałe doprecyzowania wynikłe z testów jednostkowych:
- **H11:** gdy przedział częstości (kosz log2) losowego słownika jest wyczerpany, hasło bierze się z najbliższego
  kosza z nieużytymi typami (b+1, b−1, b+2, …); raportuję odsetek takich haseł.
- **H1/H2:** jeśli dana cecha nie występuje we wnętrzu wierszy korpusu (częstość I = 0), E jest nieokreślone —
  raportowane jako „nieokreślone”, nie jako wynik.

---

## Poprawka R4 — 2026-09-28T17:47Z, **po** obejrzeniu wyników TRAIN, **przed** jakimkolwiek obliczeniem na TEST

Oznaczenie zgodne z protokołem: ta poprawka powstała po obejrzeniu wyników TRAIN (commit etapu TRAIN nastąpi
po niej, bo zmiana pliku rejestracji wymusza ponowne policzenie TRAIN). Nie zmienia żadnego progu, nie dodaje
ani nie usuwa hipotezy.

1. **H4 — przedział niepewności.** Bootstrap z losowaniem ze zwracaniem dał na TRAIN przedziały, które nie
   zawierały estymat punktowych (VMS: R = 0,029, przedział [0,111; 0,328]; `NULL-SHUF`: R = 1,02, przedział
   [2,12; 8,28]; `LAT-R`: R = 1,07, przedział [2,48; 5,84]). Przyczyna: duplikaty par po losowaniu ze zwracaniem
   zawyżają MI z próby (zwłaszcza dla nielicznych par granicznych), a odjęcie biasu tasowaniem tego nie usuwa.
   Zamiast bootstrapu: 1 000 podpróbek 50% foliów (akapitów dla kontroli) **bez zwracania**; przedział =
   kwantyle 2,5–97,5% estymat z podpróbek. Rozrzut podpróbek połówkowych jest ok. √2 większy niż rozrzut
   estymaty z pełnych danych, więc przedział jest konserwatywny (utrudnia spełnienie „górna granica R < 0,8”).
2. **H4 — warunek ważności metody zaostrzony.** Oprócz `NAI-R` wymagam, by przedział R dla `LAT-R` zawierał 1.
   Powód: w `NAI-R` zależność glifów na styku słów wewnątrz wiersza praktycznie nie istnieje (MI ≈ 0,003 bita),
   więc R jest tam ilorazem dwóch zer i sprawdzian jest pusty; `LAT-R` ma mierzalną zależność (≈ 0,025 bita)
   i arbitralne łamanie wierszy, czyli jest właściwym sprawdzianem.
3. **H11 — losowe słowniki.** Dodatkowa analiza w obrębie ręki 3 przerwała się błędem (wyczerpany kosz
   częstości dla `qokeedy`). Usunięty limit 4 sąsiednich koszy — hasło bierze się z najbliższego kosza z
   nieużytymi typami. Główny wynik H11 na TRAIN nie korzystał z sąsiednich koszy (0% haseł).
4. **Interpretacja etapu TRAIN (bez wpływu na decyzje):** H8, H11 i H12 na etapie TRAIN są liczone
   w próbie (model oceniany na danych, na których był uczony) i nie nadają się do wnioskowania — np. łacina
   pocięta losowo (`LAT-R`) daje w próbie G = 0,106 bita/token, choć nie ma żadnej struktury wiersza.
   Rozstrzyga wyłącznie TEST.

---

# SERIA 2 — kontrola średniowieczna (luka N8), naprawa H8, Naibbe z regułami krawędzi, BANANA z wieloma ziarnami

## Rejestracja R5 — 2026-09-28T23:07Z (czas commitu a43f87e), **przed** policzeniem jakiejkolwiek statystyki pozycyjnej na korpusach dyplomatycznych

Kolejność dowodzi historia gita: ten tekst trafia do repozytorium razem z danymi `data/controls/diplomatic/`
(zbudowanymi przez `tools/build_diplomatic.py`) **przed** powstaniem kodu analiz serii 2. Etap TEST serii 2
(`python -m analysis.run_series2 --stage test`) odmawia pracy, jeśli w `results/series2/train/` nie ma zacommitowanych
wyników TRAIN policzonych z tym samym SHA-256 tego pliku. Poprawki po rejestracji: tylko jako R6, R7… na końcu
pliku, z datą i informacją, czy powstały przed/po obejrzeniu wyników TRAIN/TEST.

### R5.0 Co wiedziałem przed rejestracją (ujawnienie)

1. Wszystkie wyniki serii 1 dla VMS (TRAIN i TEST, `results/train`, `results/test`), w tym liczby P1–P5
   z `results/positive_findings.md`.
2. Przy przeglądzie źródeł i pisaniu parserów oglądałem: metadane (README, `data-registry.csv`, nagłówki CorA),
   kilkadziesiąt pojedynczych wierszy transkrypcji (sprawdzenie tokenizacji: m.in. Phil. CPP 10a 135, BIU Santé 5119,
   AN LL 108A, BnF it. 783, esp. 44, fr. 1357, ReF F001/F116, Lisboa 134; wcześniej w przeglądzie źródeł kilka
   wierszy CATMuS, ReF F219 i OSTA), inwentarz grafemów oraz **liczebności**: wiersze, tokeny, strony, liczbę
   wierszy rozpoczynających akapit w połówkach TRAIN/TEST każdego rękopisu (potrzebne do progów kwalifikacji).
   **Nie liczyłem żadnej statystyki pozycyjnej** (częstości pierwszego/ostatniego grafemu wg pozycji, wzbogacenia,
   MI, R, ΔLL, odsetka łączników na końcu wiersza) na żadnym korpusie dyplomatycznym.
3. Wiedza paleograficzna (oczekiwania podane niżej w R5.8): skrybowie częściej skracają na końcu wiersza
   (justowanie prawego marginesu), dzielą słowa między wierszami (z łącznikiem lub bez), zaczynają akapit inicjałem,
   majuskułą albo ¶.

### R5.1 Dane (zamrożone)

- Źródła (commit/wersja przypięte w `tools/diplomatic_registry.py`, skróty SHA-256 plików XML w
  `data/controls/diplomatic/source_files.tsv`): HTRomance (łacina, włoski, „Medieval Spain”, francuski),
  CREMMA Medii Aevi, HTRogène (łacina, włoski, hiszpański), CIHAM Liber — ALTO v4 z eScriptorium, transkrypcja
  grafematyczna (skróty nierozwinięte, łamanie wierszy zachowane, pliki `.chocomufin.xml`), CC BY 4.0;
  ReF 1.0.2 (Referenzkorpus Frühneuhochdeutsch, warstwa dyplomatyczna `tok_dipl/@utf`, układ strona/kolumna/wiersz
  rękopisu), CC BY-SA 4.0.
- Rejestr rękopisów: `data/controls/diplomatic/manuscripts.csv` (instytucja, sygnatura, wiek, typ, gatunek, treść,
  licencja, link, powód wyłączenia). Metadane wyłącznie ze źródeł.
- **Reguła prozy:** typ źródła = `prose`; albo typ nieznany i gatunek `Treatises`/`Documents of practice`;
  albo (CREMMA, bez kolumny typu) treść jest dziełem prozą. Wiersz, `mixed`, nieznany typ + narracja/poezja
  → wyłączone. ReF: nagłówek `genre: P`, `medium: Handschrift`, `time` 14,x lub 15,x; wyłączone F094 (transkrypcja
  z edycji) i F131 (brak sygnatury).
- **Korpusy:** `LAT-DIPL` (główny): łacina, XIV–XV w., proza — 23 rękopisy. Drugorzędne: `ITA-DIPL` (8), `IBR-DIPL`
  (12; ibero-romańskie: kastylijski, kataloński, nawarro-aragoński — źródła nie podają języka rękopisu),
  `FRA-DIPL` (10), `DEU-DIPL` (52), `ALL-DIPL` = suma pięciu (105), `MED-DIPL` = medycyna/astrologia/astronomia/
  przyroda, proza, XII–XV w., wszystkie języki (15).
- **Wiersze i akapity (reguły parsera, `tools/build_diplomatic.py`):** wiersze `DefaultLine` (lub bez typu)
  w strefach `MainZone*` (lub nieoznaczonych strefach z ≥ 5 wierszami); `DropCapitalLine` z > 3 literami traktuję
  jako źle oznaczony wiersz tekstu; `HeadingLine`, `InterlinearLine`, marginesy, żywa pagina itd. wyłączone.
  Początek akapitu: wiersz zaczynający się od ¶; pierwszy wiersz po `HeadingLine`; wiersz obok inicjału
  (`DropCapitalZone` lub krótka `DropCapitalLine`) — litery inicjału doklejone do pierwszego tokenu, a gdy inicjał
  nie jest przepisany, pierwszy token = `UNK` (pozycja zachowana, glif nieliczony). ReF: inicjał `*{…*}` na początku
  wiersza lub pierwszy wiersz po `<title>`. ¶ w środku wiersza rozpoczyna nowy akapit bez oznaczania wiersza
  jako początkowego. Nowa strona = nowy numer akapitu, ale **bez** flagi początku (tekst płynie przez strony).
  ReF: najwyżej 1000 wierszy na tekst (całe strony po kolei).
- **Tokeny i glify (`analysis/diplomatic_text.py`):** token = ciąg liter (w tym liter modyfikujących, np. `ꝰ`, `ᵃ`),
  znaków łączących, cyfr i znaków `⁊ & ÷ ℥` (oraz `;` po `q`/`b`); wszystko inne rozdziela tokeny. **Glif = grafem**
  (znak bazowy + wszystkie znaki łączące, NFC), np. `q̃`, `ũ`, `ꝙͣ`. Wielkość liter zachowana. Łącznik na końcu
  wiersza (`- ⸗ = ¬ ‐`) usuwany i zapisywany jako `hyphen_end`.
- **Podział TRAIN/TEST:** w każdym rękopisie strony w kolejności czytania, indeks parzysty → TRAIN, nieparzysty → TEST.
  Korpusy zbiorcze = suma połówek. VMS: podział z serii 1 (99/92 folia).
- **Kwalifikacja rękopisu do porównań indywidualnych:** ≥ 80 wierszy o ≥ 3 tokenach w TRAIN i w TEST (P1, P3, P4, P5);
  dla P2 dodatkowo ≥ 10 wierszy początkowych akapitu (≥ 3 tokeny) w TRAIN i w TEST.

### R5.2 Testy P1–P5 (te same statystyki co w serii 1, uogólnione na dowolny alfabet)

Wiersze ≥ 3 tokeny, pozycje F/I/L jak w serii 1. Wszystkie p jednostronne z permutacji (10 000 dla P1/P2 i P4,
2 000 dla P3), przedziały i p dla P5 z bootstrapu jak w serii 1. Dla każdego korpusu liczone na TRAIN (raport)
i na TEST (rozstrzyga).

- **P1-sel — znacznik końca wiersza wybrany na TRAIN.** Kandydaci: glify g, którymi kończy się ≥ max(2% tokenów L,
  10 tokenów) na TRAIN. g* = argmax E_L(g) na TRAIN (E = częstość na L / częstość we wnętrzu tych samych wierszy;
  E = ∞ dopuszczalne). Statystyka: E_L(g*) na TEST. Ta sama procedura dla VMS (oczekuję g* = `m`).
- **P1-abbr (opisowo, tylko rękopisy):** cecha „ostatni grafem niesie skrót” (znak łączący, litera modyfikująca,
  litera z bloku A730–A7FF, znak z ramką, `⁊ & ÷ ℥ ;`).
- **P2-sel — znacznik początku akapitu wybrany na TRAIN.** Populacja: wiersze początkowe akapitu. Kandydaci:
  pierwsze glify z ≥ max(2% tokenów F, 5 tokenów) na TRAIN; g* = argmax E_F(g); statystyka E_F(g*) na TEST.
- **P2-class (opisowo):** VMS — galganty {p,t,k,f} (H1c serii 1); rękopisy — pierwszy grafem wielką literą.
- **P3 — U pierwszego i ostatniego glifu** (H3 serii 1, bez zmian; glif = grafem).
- **P4 — R = MI_granica / MI_wnętrze** (H4 serii 1 z poprawką R4, bez zmian; para przez granicę tylko w obrębie
  akapitu i strony). **P4-nohyph (opisowo):** bez par, w których lewy wiersz kończy się jawnym łącznikiem.
- **P5a/P5b — ΔLL = LL(M_both) − LL(M_voc)** (H12 serii 1 po R3, bez zmian w modelu), alfabet = grafemy występujące
  ≥ 20 razy w TRAIN danego korpusu; rzadsze grafemy zastąpione jednym symbolem RARE (wyłącznie w P5, dla
  wykonalności obliczeń). Dla VMS alfabet a–z jak w serii 1.

**Rodzina Holma (α = 0,01) osobno dla każdego korpusu:** {P1-sel, P2-sel, P3-first, P3-last, P4, P5a, P5b}.
**Efekt „pozytywny” w danym korpusie** — łącznie: próg efektu jak w serii 1 (P1/P2: E ≥ 3,0; P3: U ≥ 0,01;
P4: R < 0,5 i górna granica przedziału < 0,8; P5: ΔLL > 0 i dolna granica > 0), p_Holm < 0,01, `NULL-SHUF` p > 0,05
i reguła BANANA-50 (R5.6). Dla pojedynczych rękopisów: to samo, ale kontrola tylko `NULL-SHUF` (jedno ziarno).

### R5.3 Przedziały dla porównań

VMS i korpusy zbiorcze: P1/P2 — bootstrap po foliach/stronach (1 000); P3/P4 — 50% podpróbki foliów/stron bez
zwracania (1 000; jak R4); P5 — bootstrap po foliach/stronach (1 000). Pojedyncze rękopisy (mało stron): te same
metody z wierszem jako jednostką (P1/P2/P5 — bootstrap wierszy 1 000; P3/P4 — 50% podpróbki wierszy, 200).

### R5.4 Pytanie główne: czy efekty brzegowe VMS są wyjątkowe względem prawdziwych konwencji skrybalnych

Dla każdego z 7 testów T ∈ {P1-sel, P2-sel, P3-first, P3-last, P4, P5a, P5b}, S = statystyka T na TEST
(„silniej” = większe E, U, ΔLL; mniejsze R). Zbiór odniesienia **REF-LAT** = kwalifikujące się rękopisy `LAT-DIPL`
+ korpus zbiorczy `LAT-DIPL`; **REF-ALL** = kwalifikujące się rękopisy `ALL-DIPL` + korpusy zbiorcze
`LAT/ITA/IBR/FRA/DEU/ALL-DIPL`.
- **WYJĄTKOWY(T):** S_VMS silniejsze niż granica przedziału (górna dla E/U/ΔLL, dolna dla R) **każdej** jednostki
  zbioru odniesienia.
- **NIEWYJĄTKOWY(T):** istnieje jednostka zbioru odniesienia z estymatą punktową co najmniej tak silną jak S_VMS,
  której efekt T jest „pozytywny” wg R5.2.
- **NIEROZSTRZYGNIĘTY(T):** żaden z powyższych.
**Zdanie końcowe (wg REF-LAT; REF-ALL raportowane obok):** „wyjątkowe” — jeśli ≥ 5 z 7 testów WYJĄTKOWY i żaden
NIEWYJĄTKOWY; „niewyjątkowe” — jeśli ≥ 5 z 7 NIEWYJĄTKOWY; w przeciwnym razie „mieszane” z wyliczeniem testów.

### R5.5 H8b — naprawa H8 (wycofanie do rozkładu ogólnego)

P0(w) = (c(w) + a·Q(w)) / (N + a): unigram wszystkich tokenów TRAIN z wycofaniem do modelu bigramów znaków Q
(add-0,5, alfabet = znaki korpusu), a = liczba typów — bez klasy UNK. M1(w | poz) = (c_poz(w) + β_poz·P0(w)) /
(N_poz + β_poz), poz ∈ {F-akapitu, F, L, I}, β_poz z leave-one-out na TRAIN (siatka 2⁰…2²⁰). Słowo nieznane dostaje
w M1 masę β/(N_poz+β)·P0 ≤ P0 — pozycja nie może „zyskać” na słowach nieznanych (wada E3 usunięta).
G = średnia na TEST [log2 M1 − log2 P0]; p: permutacja tokenów TEST w wierszach (10 000); przedział: bootstrap po
foliach (VMS) / akapitach (kontrole) / stronach (rękopisy). Korpusy: VMS, NULL-SHUF, `LAT-P`, `LAT-R`, `NAI-P`,
`NAI-R`, `NAI-V`, `ITA-V`, `LAT-DIPL` (opisowo). **Pozytyw (VMS TEST):** G ≥ 0,05, dolna granica > 0, p < 0,01,
G_VMS ≥ 2 × max(G) z `LAT-P`, `NAI-P`, `NAI-R`, `NULL-SHUF` p > 0,05, reguła BANANA-50.
Wynik H8 serii 1 (negatywny) **nie zmienia się** — H8b to nowa hipoteza z nową rejestracją.

### R5.6 BANANA-50 — kontrola negatywna z wieloma ziarnami

50 ziaren (`rng_for("BANANA50|<korpus>|<i>")`); w każdym TRAIN i TEST przekształcone tym samym BANANA
(losowe ciągi glifów tej samej długości z rozkładu unigramów korpusu), dalej identyczna procedura (selekcja
znacznika na TRAIN-BANANA, modele P5/H8b uczone na TRAIN-BANANA). Testy: H1a, H1b, H1c (VMS), P1-sel, P2-sel,
P3-first, P3-last, P4 (2 000 permutacji), P5a, P5b (bootstrap 300), H8b (2 000 permutacji); korpusy: VMS TEST
i `LAT-DIPL` TEST. **Kontrola zaliczona**, jeśli co najwyżej 5 z 50 ziaren (10%) daje p < 0,05 (dla poprawnego
testu P(≥ 6 z 50) ≈ 0,04).
**H1a serii 1:** raportuję ponowną klasyfikację według tej reguły, oznaczoną jako **post hoc** (reguła powstała
po obejrzeniu E1); decyzja H1a w serii 1 pozostaje w `negative_findings.md` z adnotacją.

### R5.7 Naibbe-L — minimalna modyfikacja Naibbe z regułami krawędzi wiersza

Baza: `NAI-R` (szyfrogram Naibbe cięty wg długości wierszy VMS TRAIN). Parametry wyłącznie z VMS TRAIN: model
przekształceń H12 (λ, π, ρ) dopasowany do tokenów F (wiersze nie-początkowe), osobno do F wierszy początkowych
akapitu i do L. Generowanie (ziarno `rng_for("NAIBBE-L")`): na F i L każdego wiersza z prawdopodobieństwem λ1
dopisz glif g ~ π, z λ2 podmień glif brzegowy na g ~ ρ, inaczej bez zmian. Podział TRAIN/TEST wg parzystości
akapitu (jak kontrole serii 1).
**Odtwarza efekt**, jeśli na TEST spełnia próg VMS z serii 1: H1b (E ≥ 3, p < 0,01), H1c (E ≥ 3, p < 0,01),
H4 (R < 0,5, górna granica < 0,8, p < 0,01 **i** MI wewnątrz wiersza ≥ 0,05 bita), H12a/b (ΔLL > 0, dolna granica > 0,
p < 0,01); H1a i H3 raportowane. **Nie psuje dotychczasowych dopasowań**, jeśli entropia unigramów glifów h1,
entropia warunkowa h2 (bigramy w słowach), średnia długość tokenu, TTR (pierwsze 10 000 tokenów), udział hapaksów
i nachylenie Zipfa (rangi 1–1000) różnią się od `NAI-R` o ≤ 5% (względnie).

### R5.8 Przewidywania (zapisane przed wynikami)

- `LAT-DIPL`: P1-sel pozytywny (skróty na końcu wiersza), P2-sel pozytywny (inicjały/majuskuły), P5b prawdopodobnie
  pozytywny; P4 — **brak** zerowania (R bliskie 1 lub większe), bo słowa są dzielone między wiersze; P3 i P5a —
  bez przewidywania.
- Porównanie z VMS: oczekuję NIEWYJĄTKOWY dla P2, prawdopodobnie dla P1; WYJĄTKOWY dla P4.
- Naibbe-L: odtworzy H1b, H1c i P5 (z konstrukcji), **nie** odtworzy H4 (brak zależności wewnątrz wiersza).
- H8b: bez przewidywania kierunku względem progu 0,05.

### R5.9 Reguła raportowania

Każdy wynik z kontrolą negatywną obok. Słowa „złamane”, „rozwiązane”, „przełom”, „sukces” nie występują — seria 2
nie testuje odczytania. Wynik negatywny lub nierozstrzygnięty jest raportowany z tą samą szczegółowością.

---

## Poprawka R6 — 2026-09-28T23:20Z, **przed** jakimkolwiek wynikiem serii 2 (TRAIN ani TEST); doprecyzowania z implementacji

Powód: pisanie kodu serii 2 (`analysis/s2_*.py`, `analysis/h8b_backoff_lm.py`, `analysis/naibbe_l.py`,
`analysis/banana_multi.py`, `analysis/run_series2.py`) i testów jednostkowych (`tests/test_series2.py`, tylko dane
syntetyczne). Żaden próg ani żadna hipoteza się nie zmienia.

1. **Kontrola dla korpusów zbiorczych innych niż `LAT-DIPL`** (`ITA/IBR/FRA/DEU/ALL/MED-DIPL`): R5.2 wymaga reguły
   BANANA-50, a R5.6 uruchamia BANANA-50 tylko dla VMS i `LAT-DIPL`. Rozstrzygam sprzeczność na korzyść R5.6:
   dla tych korpusów (jak dla pojedynczych rękopisów) kontrolą negatywną jest `NULL-SHUF`; w raporcie oznaczam to.
2. **`NULL-SHUF` w P1-sel/P2-sel:** znacznik wybrany na prawdziwym TRAIN, oceniany na TEST przetasowanym w wierszach
   (2 000 permutacji). P3: `full_test` na przetasowanym TEST. P4: `h4.run` na przetasowanym TEST (50 podpróbek
   połówkowych; używane jest tylko p). P5: modele uczone na przetasowanym TRAIN, oceniane na przetasowanym TEST
   (bootstrap 300) — jak R2.
3. **Liczby wewnętrzne przedziałów:** P3 — 50 ponownych losowań do odjęcia biasu w każdej podpróbce (200 w estymacji
   punktowej); P4 — jak w serii 1 (20/20 wewnątrz podpróbki). P5 dla VMS: bootstrap po foliach (jak seria 1),
   dla korpusów zbiorczych po stronach, dla rękopisów po wierszach.
4. **Jednostki indywidualne:** analizuję każdy kwalifikujący się rękopis z `ALL-DIPL` ∪ `MED-DIPL`; do zbiorów
   odniesienia R5.4 wchodzą tylko rękopisy `ALL-DIPL` (REF-ALL) i `LAT-DIPL` (REF-LAT). P2 w jednostce, która nie
   spełnia progu akapitów, jest „nieokreślone” i nie wchodzi do rodziny Holma tej jednostki ani do porównania P2.
5. **Kolejność klas R5.4:** jeśli jednostka spełnia warunek NIEWYJĄTKOWY, klasa to NIEWYJĄTKOWY (warunki WYJĄTKOWY
   i NIEWYJĄTKOWY wykluczają się, gdy estymata leży w swoim przedziale; reguła rozstrzyga przypadki brzegowe).
6. **H8b:** w leave-one-out wyboru β także P0 jest liczone bez odłożonego tokenu. Przedział: bootstrap po foliach
   (VMS), akapitach (kontrole serii 1), stronach (`LAT-DIPL`).
7. **Etap TRAIN serii 2:** te same analizy z TEST zastąpionym przez TRAIN (ocena w próbie, tylko raport — jak
   w serii 1); BANANA-50 tylko na etapie TEST.
8. **Opisowe P1-abbr, P2-class, P4-nohyph i cechy H1 serii 1 (VMS):** 2 000 permutacji.

---

# SERIA 3 — naprawa kontroli jednoziarnowych i testu P4

## Rejestracja R7 — 2026-10-03, zapisana i zacommitowana **przed** jakimkolwiek obliczeniem opisanym poniżej

Kolejność dowodzi historia gita (commit z tym tekstem poprzedza kod serii 3 i wszystkie jej wyniki). Etap TEST serii 3
(`python -m analysis.run_series3 --stage test`) odmawia pracy bez zacommitowanych wyników TRAIN z tym samym SHA-256 tego
pliku.

### R7.0 Ujawnienie — co wiedziałem przed rejestracją

1. **Sprostowanie przesłanki zlecenia:** H1a (seria 1) przegrała przez **jednoziarnową kontrolę BANANA** (p = 0,021),
   nie przez NULL-SHUF (jej NULL-SHUF: E = 0,97, p = 0,81). Przez jednoziarnowy NULL-SHUF przegrały P5a (seria 2,
   p = 0,0066) i H8b (seria 2, p = 0,040).
2. Znane wyniki wieloziarnowe: E1 (BANANA dla H1a, 50 ziaren: 2% p < 0,05), BANANA-50 serii 2 (wszystkie testy VMS
   zaliczone; H1a 1/50), E4 (NULL-SHUF, 50 ziaren `E4|i`: P5a 3/50, P5b 0/50, H8b 2/50). Wynik reklasyfikacji P5a
   i H8b jest więc w dużej mierze przewidywalny — reguła powstała **po** obejrzeniu tych porażek (pochodzenie post hoc),
   choć jest zarejestrowana przed przeliczeniem na nowych ziarnach.
3. Znane wyniki P4 serii 2: R VMS = −0,05; w rękopisach R niestabilne; E5 (9 z 54 jednostek z MI_w ≥ 0,05 ma R < 0,5,
   żadna nie ma górnej granicy R < 0,8); E7 (tokeny jednoglifowe: 13,6% wnętrza w `LAT-DIPL`, 3,6% w VMS).
4. **Żeby nie ratować wyników jednostronnie**, reguła R7.1 obowiązuje dla **wszystkich** decyzji z kontrolą p-wartościową
   (także dla wyników dziś pozytywnych, które mogą ją stracić).
5. Uwaga statystyczna: przy poprawnej kontroli reguła jednoziarnowa odrzuca ją w 5% przypadków, reguła „≤ 5 z 50”
   w 3,8% — fałszywych porażek jest podobnie dużo. Zysk z 50 ziaren to **moc wykrycia naprawdę zepsutej kontroli**
   (np. przy 20% p < 0,05 na ziarno reguła 50-ziarnowa odrzuca w ok. 98%, jednoziarnowa w 20%).

### R7.1 Reguła MS-50 (standard dla kontroli negatywnych od tej rejestracji)

- **NULL-SHUF-50:** 50 ziaren `rng_for("NULLSHUF50|<jednostka>|<i>")` (rodzina rozłączna z E4). W każdym ziarnie
  tokeny TEST tasowane w obrębie wierszy (TRAIN także, gdy test uczy model: H12/P5, H8b — jak R2; P1-sel/P2-sel: znacznik
  z prawdziwego TRAIN, ocena na przetasowanym TEST — jak R6.2). Statystyka i p jak w oryginalnym teście; liczba permutacji
  2 000 (H12/P5: bootstrap 300).
- **Kontrola zaliczona**, jeśli co najwyżej 5 z 50 ziaren daje p < 0,05 (P(≥ 6 | 50; 0,05) = 0,038). To samo kryterium
  co BANANA-50 (R5.6), które zostaje bez zmian i zastępuje jednoziarnową BANANA wszędzie, gdzie BANANA należała do reguły.
- **Nowa decyzja (oznaczana „wg R7”)** = kryterium efektu i p Holma z pierwotnej rejestracji (bez zmian) + NULL-SHUF-50
  zaliczona + BANANA-50 zaliczona (tam, gdzie BANANA była częścią reguły). Pierwotne decyzje zostają w zapisie.
- **Zakres:**
  (a) seria 1, VMS TEST: H1a, H1b, H1c, H3-first, H3-last, H4, H12a, H12b (H8 i H5–H7 są negatywne z powodu kryterium
      efektu albo mają kontrolę opartą na RR — R7 ich nie dotyczy);
  (b) seria 2, VMS TEST: P1-sel, P2-sel, P3-first, P3-last, P4, P5a, P5b, H8b (P3/P4/P5 to te same statystyki co
      H3/H4/H12 — jedno przeliczenie służy obu nazwom);
  (c) seria 2, `LAT-DIPL` TEST: 7 testów (BANANA-50 już policzona);
  (d) reguła R5.4: dla każdego testu oprócz P4 — jednostki REF-LAT i REF-ALL, których estymata punktowa jest co najmniej
      tak silna jak S_VMS (tylko one mogą zmienić klasę NIEWYJĄTKOWY/NIEROZSTRZYGNIĘTY); ich pozytywność przeliczona
      z NULL-SHUF-50 zamiast jednego ziarna; klasy R5.4 i werdykty przeliczone. P4 w R5.4 zastępuje P4b (R7.2).

### R7.2 P4b — zerowanie zależności na granicy wiersza bez ilorazu niestabilnego przy MI ≈ 0

- **Pary:** sąsiednie tokeny w wierszu oraz pary przez granicę (ostatni token wiersza j, pierwszy j+1; ta sama strona
  i akapit, jak H4); **oba tokeny czytelne i o długości ≥ 2 glify** (usuwa łańcuchy tokenów jednoglifowych, w których
  ten sam glif jest jednocześnie X jednej pary i Y następnej). X = ostatni glif lewego, Y = pierwszy glif prawego.
- **Linia bazowa z tasowania:** B = 400 tasowań w obrębie wierszy (`rng_for("P4b|<jednostka>|<b>")`), te same reguły par
  → MI_w^b, MI_a^b (MI „plug-in”; ta sama liczebność par, więc obciążenie estymatora się znosi).
  **adj_w** = MI_w − średnia MI_w^b; **adj_a** = MI_a − średnia MI_a^b (zależność „przyległości” ponad wspólny kontekst
  wiersza/strony, który tasowanie zachowuje).
- **Efekt główny: Δ = adj_w − adj_a [bity]** (różnica, nie iloraz). p_w = (1 + #{MI_w^b ≥ MI_w}) / (1 + B);
  p_Δ = (1 + #{Δ^b ≥ Δ}) / (1 + B), Δ^b = (MI_w^b − m_w) − (MI_a^b − m_a).
- **Udział zachowany ρ = adj_a / adj_w** — raportowany tylko gdy adj_w > 0; w podpróbkach z adj_w ≤ 0 ρ = +∞ (iloraz nie
  może „wybuchnąć” na korzyść zerowania).
- **Przedziały:** 200 podpróbek 50% grup bez zwracania (folio/strona dla VMS i korpusów zbiorczych, wiersz dla pojedynczych
  rękopisów); linia bazowa w podpróbce z 20 pierwszych tasowań ograniczonych do tych samych grup; kwantyle 2,5–97,5%.
- **Minimum:** ≥ 50 par przez granicę (po filtrze ≥ 2 glify), inaczej jednostka „nieoceniana”.
- **Kryterium „zeruje zależność jak VMS” (reset):** (1) adj_w > 0, p_w < 0,01 i dolna granica adj_w > 0 (jest co zerować);
  (2) Δ > 0 i p_Δ < 0,01; (3) ρ < 0,5 i górna granica ρ < 0,8 (progi R z serii 1). α = 0,01 na jednostkę **bez korekty**
  między rękopisami (konserwatywne dla tezy o wyjątkowości VMS); liczba resetów po Holmie między rękopisami raportowana obok.
- **Jednostki:** VMS TEST; wszystkie 96 kwalifikujących się rękopisów (połówki TEST); korpusy zbiorcze `LAT/ITA/IBR/FRA/
  DEU/ALL/MED-DIPL`; kontrole serii 1 `LAT-R`, `NAI-R` (ważność metody), `ITA-V`, `LAT-P`, `NAI-P`, `NAI-V` (opisowo).
- **Warunki ważności metody:** (V1) `LAT-R` i `NAI-R` (wiersze cięte arbitralnie) **nie** spełniają kryterium reset;
  (V2) kalibracja: P4b na 50 przetasowanych kopiach VMS TEST i `LAT-DIPL` TEST (B = 100) — p_Δ < 0,05 w ≤ 5/50
  i reset w 0/50; (V3) BANANA-50 (B = 100): p_Δ < 0,05 w ≤ 5/50. Niespełnienie dla danego korpusu = P4b nieważne na
  tym korpusie (wynik raportowany jako nierozstrzygnięty).
- **Odpowiedź na pytanie zlecenia:** „0 z N rękopisów zeruje zależność jak VMS” **utrzymuje się**, jeśli VMS spełnia
  kryterium reset, a żaden kwalifikujący się i oceniany rękopis go nie spełnia; jeśli spełnia ≥ 1 — **nie utrzymuje się**
  (z listą); jeśli VMS go nie spełnia — wniosek upada z tego powodu.
- **P4b w R5.4:** WYJĄTKOWY — VMS reset, żadna jednostka zbioru odniesienia nie reset; NIEWYJĄTKOWY — co najmniej jedna
  jednostka reset; NIEROZSTRZYGNIĘTY — VMS nie reset albo metoda nieważna na korpusie odniesienia.
- **Wrażliwość (opisowo):** P4b bez filtra ≥ 2 glify (wszystkie pary), żeby rozdzielić wpływ obu zmian.
- **Etapy:** TRAIN (połówki TRAIN, tylko raport) zacommitowany przed TEST; NULL-SHUF-50 tylko na TEST.

### R7.3 Przewidywania (przed obliczeniem)

H1a: NULL-SHUF-50 zaliczona (jednoziarnowe p = 0,81), BANANA-50 1/50 → H1a pozytywna wg R7. P5a i H8b: zaliczą
NULL-SHUF-50 (E4) → pozytywne wg R7. Pozostałe pozytywy VMS: bez zmian. `LAT-DIPL` P4: NULL-SHUF-50 niezaliczona.
P4b: VMS reset; ITA-V (wersety) może spełnić kryterium; LAT-R i NAI-R nie; dla rękopisów bez przewidywania liczby.

---

# SERIA 4 — formuły w wierszach a mechanizm zerowania zależności na granicy wiersza

## Rejestracja R8 — 2026-10-03, zapisana i zacommitowana **przed** napisaniem kodu serii 4 i przed jakimkolwiek obliczeniem opisanym poniżej

Pytanie zlecenia: czy rękopisy, które w serii 3 zerują zależność na granicy wiersza (P4b: Runtingerbuch `deu-ref-F002`,
Algorismus Ratisbonensis `deu-ref-F007`, Landregister Sorau `deu-ref-F281`), mają wysoki odsetek formuł powtarzalnych
w wierszach — jak „listowa” sekcja receptur VMS — i czy to **wyjaśnia mechanizm** resetu, a nie tylko go opisuje.

### R8.0 Ujawnienia (co jest już znane)

1. Wyniki P4b i P4b-S serii 3 dla wszystkich jednostek (w tym 96 rękopisów, TEST i TRAIN P4b) są znane.
2. E8d: trzy najczęstsze pierwsze i ostatnie tokeny wiersza w TEST trzech rękopisów (`It̄` 41,1% wierszy F002,
   `Jt̄` 37,6% F281, `Itm̄` 6,9% F007; ostatnie: `R③` 9,3% F002, `Jtem` 6,1% F281, `f③` 3,1% F007) i po trzy wiersze TEST.
3. E8e: udział najczęstszego pierwszego glifu wśród par przez granicę dla wszystkich jednostek (np. VMS 0,190,
   F002 0,377, F281 0,437, F007 0,121) oraz adj′_a całości par przez granicę.
4. Liczby wierszy VMS w sekcjach (IVTFF `$I`/`$L`), policzone tylko jako rozmiar prób, przed tą rejestracją: TEST — H/A
   620, S/B 506, B/B 344, H/B 208, P/A 122, S/A 39, T/B 32, C 18, A 12; TRAIN — H/A 605, S/B 578, B/B 401, H/B 169,
   T/B 166, P/A 102, inne < 70.
5. Wiedza strukturalna: sekcja receptur VMS (S/B) składa się z krótkich akapitów oznaczonych gwiazdkami; P4b nie bierze
   par, w których wiersz j+1 zaczyna akapit — w VMS początki akapitów-„wpisów” nie wchodzą więc do par przez granicę.
6. Nie policzyłem żadnej miary formułowości (R8.1) dla VMS, jego sekcji, kontroli ani pozostałych rękopisów, ani żadnej
   wartości testu podziału (R8.2).
7. Korekta przesłanki: F007 to podręcznik rachunków (*Rechenbuch*), nie tekst administracyjny; F002 (księga handlowa)
   i F281 (rejestr gruntów) — teksty urzędowo-gospodarcze.

### R8.1 Miary formułowości (każda jednostka osobno)

- Tokeny jak w P4b; `UNK` pomijany. **Wiersz kwalifikowany:** ≥ 2 tokeny, pierwszy i ostatni czytelny. Tokeny wnętrza:
  tokeny wierszy o ≥ 3 tokenach poza pierwszym i ostatnim.
- **Formuły pozycyjne:** n_I(t) — liczba wierszy kwalifikowanych zaczynających się typem t; r_I(t) = n_I(t) / N_wierszy;
  r_int(t) — udział t wśród tokenów wnętrza. **F_init** = {t: n_I(t) ≥ 5, r_I(t) ≥ 0,02, r_I(t) ≥ 3 · r_int(t)} (przy
  r_int(t) = 0 warunek wzbogacenia spełniony). **F_fin** — tak samo dla ostatnich tokenów.
- **Φ_init** = udział wierszy kwalifikowanych, których pierwszy token ∈ F_init; **Φ_fin** analogicznie;
  **Top1_init** = max r_I(t) (opisowo).
- **R3 (gęstość powtórzeń frazowych):** udział pozycji tokenów objętych co najmniej jednym trigramem tokenów (w obrębie
  wiersza, bez `UNK`) występującym ≥ 3 razy w próbie; próba = 120 losowych wierszy o ≥ 3 tokenach, 20 losowań
  (`rng_for("R8-R3|<jednostka>|<i>")`), średnia i zakres 2,5–97,5% losowań; jednostki z < 120 takimi wierszami — R3
  nieoceniane.
- **„Wysoki odsetek formuł”** = Φ_init na poziomie ≥ 90. percentyla 96 rękopisów (TEST).
- **Kontrola negatywna detektora (NC-D):** dla F002, F007, F281 i VMS — 50 kopii z tokenami przetasowanymi w obrębie
  wiersza (`rng_for("R8-NCD|<jednostka>|<i>")`), F_init i Φ_init wyznaczone na kopii od nowa. Detektor zaliczony, gdy
  Φ_init(kopia) ≤ 0,05 w ≥ 45 z 50 kopii. Dodatkowo `LAT-R`, `NAI-R` (wiersze cięte arbitralnie): oczekiwane Φ_init ≤ 0,05.

### R8.2 Test mechanizmu: podział par przez granicę na „formułowe” i „kontynuacje”

- Pary dokładnie jak w P4b (oba tokeny ≥ 2 glify; reguła granicy z H4). Para przez granicę należy do **A_F**, gdy
  pierwszy token wiersza j+1 ∈ F_init, w przeciwnym razie do **A_C**.
- Dla s ∈ {A_F, A_C, wszystkie}: **adj′_a^s** = MI(X; Y | s) − średnia MI po 2000 permutacjach Y w obrębie s
  (`rng_for("R8-M|<jednostka>|<s>")`) — zależność wobec niezależności przy rozkładach brzegowych podzbioru (przy stałym Y
  dokładnie 0); p′_s = (1 + #{MI_perm ≥ MI}) / 2001.
- **adj_w** — z P4b-S (linia bazowa warstwowa, B = 400, ziarna jak w E8b, wszystkie pary w wierszu).
  **ρ*_s = adj′_a^s / adj_w** (jak E8e: licznik obejmuje każdą zależność przez granicę, więc ρ* nie zaniża ρ).
- **D = adj′_a^{A_C} − adj′_a^{A_F}**; p_D z 1000 losowych przypisań par do podzbiorów o tych samych liczebnościach
  (`rng_for("R8-D|<jednostka>")`), za każdym razem adj′ z 100 permutacji wewnętrznych; p_D = (1 + #{D_perm ≥ D}) / 1001.
- Opisowo także adj_a^s z linią bazową P4b-S (te same pozycje, B = 400).
- Minimum: oba podzbiory ≥ 30 par, inaczej „nieoceniany”.
- **Reguła decyzji (TEST; TRAIN jako replikacja, raportowana obok):**
  - **FORMUŁA WYJAŚNIA RESET:** Φ_init ≥ 0,2, D > 0 i p_D < 0,01, ρ*_{A_C} ≥ 0,5 (wiersze-kontynuacje nie zerują
    zależności) i ρ*_{A_F} < 0,5;
  - **FORMUŁA WYJAŚNIA CZĘŚĆ:** Φ_init ≥ 0,2, D > 0, p_D < 0,01, ale ρ*_{A_C} < 0,5 (kontynuacje też zerują);
  - **BRAK MECHANIZMU FORMUŁOWEGO:** Φ_init < 0,2 albo nie (D > 0 i p_D < 0,01);
  - **NIEOCENIANY:** podzbiór < 30 par.
- **Kontrola negatywna testu (NC-S):** ten sam test z podziałem według parzystości numeru wiersza j+1 (cecha bez związku
  z formułami); oczekiwane p_D > 0,05. Wynik z p_D < 0,01 w NC-S unieważnia decyzję mechanizmu dla tej jednostki
  (raportowana jako nierozstrzygnięta).
- **Jednostki z decyzją:** F002, F007, F281 (reset w P4b serii 3), VMS TEST, sekcja receptur VMS (S/B) i zielnik A (H/A)
  na TEST. Opisowo: wszystkie pozostałe rękopisy z oboma podzbiorami ≥ 30, `ITA-V`, `LAT-R`, `NAI-R`.

### R8.3 VMS: formuły, sekcje, reset

- Miary R8.1 dla VMS TEST i sekcji TEST: H/A, H/B, S/B (receptury), B/B (balneologiczna), P/A (farmaceutyczna);
  pozostałe za małe (tylko liczebności). Percentyl Φ_init i R3 względem 96 rękopisów.
- **P4b-S w sekcjach VMS (TEST)**, grupowanie po foliach, kryterium reset jak R7.2; sekcja oceniana przy ≥ 150 parach
  przez granicę (mniejsze — opisowo, oznaczone). TRAIN — replikacja.
- **Reguły interpretacji:** (i) „reset VMS wyjaśniany formułami” — tylko gdy VMS TEST spełnia FORMUŁA WYJAŚNIA RESET;
  (ii) „listowość sekcji receptur nie jest warunkiem resetu” — gdy co najmniej jedna sekcja inna niż S (H/A, H/B, B/B)
  spełnia kryterium reset; (iii) „receptury bardziej formułowe niż zielnik” — gdy Φ_init(S/B) ≥ Φ_init(H/A) + 0,1 albo
  przedziały R3 (zakres losowań) S/B i H/A są rozłączne z R3(S/B) większym.

### R8.4 Związek w populacji rękopisów (opisowo)

Korelacja rang Spearmana Φ_init (TEST) z Δ P4b-S (TEST, E8b) wśród rękopisów spełniających kryterium (1) P4b w TEST;
p z 10 000 permutacji (`rng_for("R8-SP")`). To samo dla R3. Bez progu decyzyjnego.

### R8.5 Przewidywania (przed obliczeniem)

F002 i F281: Φ_init ≥ 0,3 (≥ 90. percentyla) i FORMUŁA WYJAŚNIA RESET (kontynuacje z ρ* ≥ 0,5). F007: Φ_init < 0,2 →
BRAK MECHANIZMU FORMUŁOWEGO. VMS: Φ_init < 0,1 → BRAK MECHANIZMU FORMUŁOWEGO; reset także w zielniku H/A, więc
„listowość receptur nie jest warunkiem resetu”. Kierunek różnicy formułowości S/B vs H/A — bez przewidywania. NC-D
zaliczona dla wszystkich czterech jednostek, `LAT-R` i `NAI-R` z Φ_init ≤ 0,05; NC-S z p_D > 0,05 wszędzie. Spearman
Φ_init–Δ dodatni, słaby.

### R8.6 Etap i bramka

Jeden etap (dane TEST i TRAIN tych jednostek były już oglądane w seriach 2–3 — ujawnione w R8.0). Uruchomienie odmawia
pracy, gdy w pliku rejestracji nie ma tej sekcji albo gdy kod analiz ma niezacommitowane zmiany; manifest zapisuje
skrót rejestracji i commit. Wyniki: `results/series4/`.

---

# SERIA 5 — powtarzane zwroty wewnątrz wiersza a zerowanie zależności na granicy wiersza

## Rejestracja R9 — 2026-10-03, zapisana i zacommitowana **przed** napisaniem kodu serii 5 i przed jakimkolwiek obliczeniem opisanym poniżej

Pytanie zlecenia (zatwierdzone przez użytkownika): czy usunięcie powtarzanych zwrotów **wewnątrz wiersza** likwiduje
zerowanie zależności na granicy wiersza (reset) w Runtingerbuch (`deu-ref-F002`) i Landregister Sorau
(`deu-ref-F281`), a w VMS nie. Mechanizm-kandydat: stałe zwroty podnoszą zależność między sąsiednimi słowami
w wierszu (adj_w — pierwszy składnik Δ i mianownik ρ), co wytwarza reset bez szczególnej roli granicy wiersza.

### R9.0 Ujawnienia

1. **Pochodzenie post hoc:** hipoteza powstała z opisowej korelacji serii 4 (R8.4: Spearman R3–Δ = 0,31, p = 0,023,
   n = 54; Φ_init–Δ = 0,12, p = 0,35). Dane TEST i TRAIN wszystkich jednostek były oglądane w seriach 2–4.
2. Znane: R3 (seria 4, próby 120 wierszy) — Runtingerbuch 0,117, Landregister 0,055, VMS 0,000 (TEST); P4b i P4b-S
   (seria 3, E8b) — reset na TEST w F002, F281, VMS; E8e — adj′_a całości par przez granicę (F002 0,172, F281 0,318,
   VMS −0,009) i ρ* (0,38; 0,60; −0,06); seria 4 — wyniki testu formuła/kontynuacja i ujemne obciążenie adj_a
   linii bazowej P4b-S w wierszach od formuły.
3. **Nie policzyłem** zbiorów zwrotów C1/C2 na pełnych połówkach, odsetka par do usunięcia ani żadnej wartości
   po usunięciu.
4. Znane ograniczenie miary: w rejestrach adj_a z linią bazową P4b-S jest ujemny głównie przez obciążenie w wierszach
   od formuły (seria 4, N20). Usunięcie zwrotów w wierszu tego nie zmienia; dlatego obok kryterium R7.2 raportuję
   ρ* z miarą przez granicę wolną od tego obciążenia (R9.3).

### R9.1 Zwroty powtarzane (dla każdej jednostki i połówki osobno)

- Tokeny jak w P4b; n-gramy tylko w obrębie wiersza, bez `UNK`.
- **C1 (główna; zwrot = trigram, jak R3):** T = typy trigramów o liczności ≥ θ3 = max(3, ⌈3 · N3 / 120⌉), gdzie N3 —
  liczba wierszy o ≥ 3 tokenach w danej połówce (ta sama częstość co „≥ 3 razy na 120 wierszy” w R3). Do usunięcia:
  oba złącza (k, k+1) i (k+1, k+2) każdego **wystąpienia** trigramu z T.
- **C2 (druga; zwrot = bigram):** typy bigramów o liczności ≥ θ2 = max(3, ⌈3 · N2 / 120⌉), N2 — wiersze o ≥ 2
  tokenach; do usunięcia: złącze każdego wystąpienia.
- Usuwane są tylko **pary w wierszu** (sformułowanie zlecenia); pary przez granicę bez zmian.
- **Wrażliwość S (opisowo):** symetrycznie — usunięte także pary przez granicę, których bigram (ostatni token wiersza,
  pierwszy następnego) jest typem z C2 albo jednym z dwóch bigramów trigramu z T (C1).
- Raportowane: θ, liczba typów, odsetek użytecznych par w wierszu (oba tokeny ≥ 2 glify) usuniętych.
- **Informatywność:** usunięcie < 1% użytecznych par w wierszu → wynik dla tej jednostki i wariantu NIEINFORMATYWNY.

### R9.2 Estymacja po usunięciu

- P4b-S (linia bazowa warstwowa, R7.2 + E8) liczone na **pozycjach** par pozostałych po usunięciu: obserwowane MI
  na tych pozycjach, linia bazowa — MI tasowań warstwowych na tych samych pozycjach (liczby par równe), B = 400;
  przedziały z 200 podpróbek połówkowych (grupy: wiersz dla rękopisów, folio dla VMS; 20 tasowań wewnętrznych).
  Ziarna `rng_for("R9|<jednostka>:<połówka>|<wariant>")`; wariant „pełny” (nic nie usunięte) używa ziaren E8b
  (`P4bS|<jednostka>:<połówka>|2`), więc na TEST odtwarza E8b.
- **Kryterium reset** bez zmian (R7.2: (1) adj_w > 0, p_w < 0,01, dolna granica > 0; (2) Δ > 0, p_Δ < 0,01;
  (3) ρ < 0,5 i górna granica ρ < 0,8).
- **Kontrola NC-R (usunięcie losowe):** 100 losowań; za każdym razem usuwa się tyle samo losowych użytecznych par
  w wierszu (bez zwracania); P4b-S z B = 100, 50 podpróbek, 10 tasowań wewnętrznych; zapisywane Δ, ρ, adj_w, reset.
  Ziarna `rng_for("R9-NCR|<jednostka>:<połówka>|<wariant>|<i>")`.
- **Kontrola NC-F (usunięcie dopasowane częstością):** jak NC-R, ale pary losowane spośród par **niebędących** zwrotami,
  w tych samych komórkach częstości: liczność tokenu lewego i prawego w połówce → 5 przedziałów kwantylowych każdy
  (25 komórek); w każdej komórce tyle par, ile usunięto zwrotów; brak par w komórce → bierze się wszystkie dostępne,
  niedobór zapisywany. NC-F oceniana, gdy średni niedobór ≤ 10% liczby usuwanych par. Ziarna `R9-NCF|…`.
- **Swoistość:** usunięcie zwrotów jest swoiste względem kontroli, gdy ρ^R > 95. percentyl ρ w kontroli **i**
  Δ^R < 5. percentyl Δ w kontroli (ρ = +∞ przy adj_w ≤ 0 traktowane jako największe).

### R9.3 Miara pomocnicza (opisowo)

ρ*^R = adj′_a / adj_w^R, gdzie adj′_a — zależność przez granicę wobec niezależności przy rozkładach brzegowych
(2000 permutacji Y, jak E8e; pary przez granicę bez zmian), adj_w^R — P4b-S w wierszu po usunięciu. Oraz adj′_w
(permutacja Y) przed i po usunięciu. Bez progu decyzyjnego; raportowane obok decyzji.

### R9.4 Reguła decyzji (na jednostkę, połówkę i wariant C1 / C2; TEST rozstrzyga, TRAIN — replikacja obok)

- **NIE DOTYCZY:** brak resetu P4b-S przed usunięciem.
- **NIEINFORMATYWNY:** usunięto < 1% użytecznych par w wierszu.
- **LIKWIDUJE SWOIŚCIE:** po usunięciu brak resetu **i** swoistość względem NC-R **i** (gdy oceniana) względem NC-F.
- **LIKWIDUJE NIESWOIŚCIE:** po usunięciu brak resetu, ale bez swoistości względem NC-R lub NC-F.
- **OSŁABIA:** reset pozostaje, ale swoistość względem NC-R spełniona (istotne osłabienie bez utraty resetu).
- **NIE LIKWIDUJE:** reset pozostaje i brak swoistości względem NC-R.

**Odpowiedź na pytanie zlecenia (TEST):**
- **POTWIERDZONA:** F002 i F281 — LIKWIDUJE SWOIŚCIE w C1; VMS — w C2 NIE LIKWIDUJE albo OSŁABIA, w C1 NIE LIKWIDUJE,
  OSŁABIA albo NIEINFORMATYWNY.
- **CZĘŚCIOWO POTWIERDZONA:** co najmniej jeden rejestr LIKWIDUJE SWOIŚCIE w C1 lub C2, warunek dla VMS jak wyżej,
  ale nie wszystkie warunki POTWIERDZONEJ.
- **NIEPOTWIERDZONA:** żaden rejestr nie jest LIKWIDUJE SWOIŚCIE ani w C1, ani w C2.
- Niezależnie: jeśli VMS w C2 jest LIKWIDUJE (swoiście lub nie) — raportowane jako „reset VMS zależy od częstych
  bigramów” (sprzeczne z drugą częścią hipotezy).

### R9.5 Jednostki opisowe

Algorismus (`deu-ref-F007`) i `ITA-V` (TEST): C1 i C2, P4b-S i reset po usunięciu, bez kontroli. Populacja: rękopisy
spełniające kryterium (1) P4b w TEST — P4b-S (B = 200, bez przedziałów) przed i po usunięciu C1; Spearman spadku Δ
z R3 (seria 4) i z odsetkiem usuniętych par (10 000 permutacji, `rng_for("R9-SP|…")`).

### R9.6 Przewidywania (przed obliczeniem)

C1: w rejestrach usunięcie obejmie kilka–kilkanaście procent par w wierszu i **osłabi** reset (OSŁABIA), ale go nie
zlikwiduje, bo Δ w rejestrach jest duże (0,55) i podparte ujemnym adj_a; w VMS C1 — NIEINFORMATYWNY (prawie brak
powtarzanych trigramów). C2: w rejestrach OSŁABIA, w VMS NIE LIKWIDUJE albo OSŁABIA. Odpowiedź: NIEPOTWIERDZONA
(przewiduję, że hipoteza w ostrej postaci się nie utrzyma). ρ*^R w F002 przekroczy 0,5 po C1 lub C2. Populacja: spadek
Δ rośnie z R3.

### R9.7 Etap i bramka

Jeden etap. Uruchomienie odmawia pracy, gdy: (a) w historii git nie ma commitu wprowadzającego tę rejestrację albo
nie jest on przodkiem commitu dodającego kod serii 5; (b) tekst pliku rejestracji z tamtego commitu nie jest prefiksem
obecnego pliku; (c) kod analiz ma niezacommitowane zmiany. Wyniki: `results/series5/`.

---

# SERIA 6 — pismo z alografią pozycyjną (hebrajski, arabski) jako kontrola mechanizmu P5

## Rejestracja R10 — 2026-10-03, zapisana i zacommitowana razem z danymi **przed** napisaniem kodu analiz serii 6 i przed jakimkolwiek obliczeniem opisanym poniżej

Pytanie (zaległe zadanie z kolejki; luka N16/N22 „brak pisma z alografią pozycyjną”): czy pismo, w którym kształt
litery zależy od pozycji **w słowie** (hebrajskie formy końcowe ך ם ן ף ץ; arabskie formy początkowa / środkowa /
końcowa / izolowana), wytwarza w teście P5 (H12) efekt krawędzi **wiersza** podobny do VMS (P5a +0,364
[0,300; 0,440], formalnie negatywny przez NULL-SHUF-50 6/50; P5b +0,256 [0,188; 0,334], pozytywny)? Jeśli tak,
efekt P5 VMS mógłby być zwykłą alografią słowną; jeśli nie — jest zjawiskiem poziomu wiersza.

### R10.0 Ujawnienia

1. Przed rejestracją przejrzałem: README, katalogi i specyfikacje źródeł; strukturę ALTO/PAGE; liczby wierszy według
   typu regionu (RASAM: `text` 6993, `MainZone` 5651, marginesy 1127, kustosze 190, tabele 113, tytuły 11, pieczęcie 5;
   BiblIA: `Main` 12 452, `Illustration` 5, bez znacznika 4); inwentarz znaków z licznościami; po ok. 4 przykładowe
   wiersze BiblIA z każdym znakiem specjalnym i po 2 z RASAM.
2. Z tych przykładów wiem, że BiblIA zapisuje **wypełniacze wiersza** w nawiasach kwadratowych (np. `[הכר']`, `[א/]`,
   `[/]`, `˙˙ [/]`) — w obejrzanych przykładach na końcu wiersza — oraz litery wstawione w nawiasach okrągłych
   (`י(ו)שב`). RASAM: `#` = nieczytelne, cyfry, rzadkie znaki diakrytyczne (≈ 1200 na 1 mln znaków), tatwil 4 razy.
3. Policzyłem tylko rozmiary: HEB 94 rękopisy, 202 strony, 12 451 wierszy (TRAIN 7465 / TEST 4986 przy podziale
   R10.1); ARA 18 rękopisów, 547 stron, 10 424 wierszy z transkrypcją (5180 / 5244). Żadnej statystyki zależnej od
   pozycji w wierszu (P1–P5, liczności na krawędziach) nie liczyłem.
4. Dane zbudowane przed rejestracją (`tools/build_allograph.py`: tylko wybór wierszy i liczności) i zacommitowane
   razem z nią.

### R10.1 Dane, warianty tokenów, podział

- **ARA:** RASAM 1+2 (calfa-co/rasam-dataset @ c670eb6, Apache-2.0), 18 rękopisów magrebijskich BULAC; regiony
  `text` i `MainZone`. **HEB:** BiblIA (Zenodo 5167263, CC-BY-NC-SA 4.0), 94 rękopisy hebrajskie BnF/BAV (aszkenazyjskie,
  sefardyjskie, włoskie; 178 stron biblijnych, 24 rabiniczne); bloki `Main`. Tokeny = ciągi rozdzielone spacją.
- **HEB-AL („jak zapisano”):** znaki `[` `]` `(` `)` usunięte, ich zawartość zachowana (wypełniacze i wstawki napisał
  skryba); glify: litery U+05D0–U+05EA (formy końcowe osobno), ligatura U+FB4F, znaki `'` (APOS), `˙` (DOT), `/`
  (SLASH), `:` i `׃` (COLON); pozostałe znaki (punktacja masorecka, łacińskie) usunięte.
- **HEB-L (wariant alograficzny główny):** segmenty `[…]` usunięte razem z zawartością (bez wypełniaczy); nawiasy okrągłe
  usunięte, zawartość zachowana; tylko litery i ligatura.
- **HEB-0 (bez alografii):** HEB-L z formami końcowymi zamienionymi na zwykłe (ך→כ, ם→מ, ן→נ, ף→פ, ץ→צ).
- **ARA:** usunięte znaki diakrytyczne U+064B–U+065F, U+0670, tatwil U+0640 i interpunkcja; token z `#` albo cyfrą →
  `UNK` (nieczytelny / liczba). **ARA-AL (wariant alograficzny):** każda litera U+0621–U+064A jako glif (litera,
  forma), forma z typów łączenia Unicode 15.1 (`ArabicShaping.txt`: U, R, D) w obrębie tokenu: łączy się z poprzednią,
  gdy poprzednia jest D, a bieżąca D lub R; z następną, gdy bieżąca jest D, a następna D lub R; forma = środkowa / końcowa
  / początkowa / izolowana. Ligatura lam-alif nie jest osobnym glifem. **ARA-0:** same litery bazowe.
- Wiersze z pustym tekstem pominięte; początek akapitu = pierwszy wiersz bloku tekstu (kolumny / regionu).
- **Podział TRAIN/TEST:** parzystość indeksu strony w obrębie rękopisu (jak seria 2; strony w kolejności nazw plików);
  rękopisy jednostronicowe tylko w TRAIN.
- **Jednostki:** `HEB` i `ARA` zbiorczo (rozstrzygające); pojedyncze rękopisy z ≥ 80 wierszami o ≥ 3 tokenach w obu
  połówkach (opisowo).

### R10.2 Testy

- **P5a / P5b** dokładnie jak w serii 2 (`run_h12`: grafemy rzadsze niż 20 w TRAIN → RARE; ΔLL = LL(M_both) − LL(M_voc)
  na tokenach krawędzi TEST; bootstrap 1000 po stronach dla jednostek zbiorczych, po wierszach dla rękopisów).
- **Pozytywny:** ΔLL > 0, dolna granica > 0, p_Holm < 0,01 (rodzina {P5a, P5b} w danej jednostce i wariancie),
  NULL-SHUF-50 zaliczona (≤ 5 z 50 ziaren p < 0,05; bootstrap 300) i BANANA-50 zaliczona (to samo kryterium; BANANA
  z rozkładu glifów TRAIN+TEST danego wariantu). Kontrole liczone na jednostkach zbiorczych.
- **Opisowo:** P1-sel, P3-first, P3-last (kod serii 2) na jednostkach zbiorczych wszystkich wariantów.

### R10.3 Kontrola pozytywna (moc testu na tych tekstach)

Na HEB-L i ARA-AL (obie połówki) wszczepiam efekt krawędzi wiersza o natężeniu VMS z istniejących glifów: ostatni glif
ostatniego tokenu wiersza (wiersze ≥ 3 tokeny) zamieniany z p = 0,21 na glif częsty na końcu słowa (HEB: ם; ARA: ه
w formie końcowej); do pierwszego tokenu wiersza niebędącego początkiem akapitu dopisywany z p = 0,34 glif (HEB: ו;
ARA: و w formie izolowanej). Ziarna `rng_for("R10-PC|<wariant>|<połówka>")`. **Kontrola zaliczona** dla pisma, gdy
P5a i P5b na danych z wszczepem mają ΔLL > 0, dolną granicę > 0 i p < 0,01. Niezaliczona → wyniki tego pisma
NIEROZSTRZYGNIĘTE (brak mocy).

### R10.4 Reguły decyzji (TEST, jednostki zbiorcze)

Dla pisma i krawędzi: A = wariant alograficzny (HEB-L / ARA-AL), Z = bez alografii (HEB-0 / ARA-0).
- **BRAK EFEKTU:** P5 w A niepozytywny.
- **EFEKT ALOGRAFICZNY:** P5 pozytywny w A i niepozytywny w Z.
- **EFEKT NIEALOGRAFICZNY:** pozytywny w A i w Z (efekt krawędzi wiersza niezależny od form liter).
- **INNY:** pozytywny tylko w Z.

**Odpowiedź Q1 („czy alografia słowna wytwarza P5 jak w VMS?”):** NIE — żadne pismo i krawędź z EFEKTEM
ALOGRAFICZNYM (wśród pism z zaliczoną R10.3); TAK, W SKALI VMS — EFEKT ALOGRAFICZNY z ΔLL ≥ dolnej granicy VMS dla
tej krawędzi (P5a 0,300; P5b 0,188); CZĘŚCIOWO — EFEKT ALOGRAFICZNY mniejszy; NIEROZSTRZYGNIĘTY — R10.3 niezaliczona
w obu pismach.
**Q2 (wypełniacze wiersza w BiblIA):** „wypełniacze wytwarzają efekt krawędzi” dla krawędzi, na której P5 jest
pozytywny w HEB-AL i niepozytywny w HEB-L; ΔLL porównane z dolną granicą VMS.

### R10.5 Przewidywania (przed obliczeniem)

HEB-L, HEB-0, ARA-AL, ARA-0: P5a i P5b — BRAK EFEKTU (formy końcowe i kontekstowe są takie same na krawędzi wiersza
i we wnętrzu). R10.3 zaliczona w obu pismach. Q1: NIE. Q2: P5b pozytywny w HEB-AL i niepozytywny w HEB-L
(wypełniacze), P5a negatywny w obu; wielkości efektu nie przewiduję. P3-last w wariantach A ≈ 0.

### R10.6 Etap i bramka

Jeden etap. Uruchomienie odmawia pracy, gdy: commit wprowadzający R10 nie jest przodkiem (różnym) commitu dodającego
kod serii 6 (`analysis/allograph_text.py`); tekst rejestracji z tamtego commitu nie jest prefiksem obecnego pliku;
kod ma niezacommitowane zmiany; skróty danych (`data/SHA256SUMS`) się nie zgadzają. Wyniki: `results/series6/`.

---

## Rejestracja R11 — 2026-10-03, zapisana i zacommitowana **przed** napisaniem kodu serii 7 i przed jakimkolwiek obliczeniem tej serii

Pełna treść: **`R10_AI_DECIPHERMENT.md`** (nazwa pliku ze zlecenia; w numeracji repozytorium to seria 7 / rejestracja
R11, bo seria 6 i R10 są zajęte przez alografię). Zakres: przegląd metod (`methods/REVIEW.md`), model struktury HMM bez
języka docelowego (B), solver podstawieniowy z kalibracją na łacinie, włoskim, niemieckim, hebrajskim i arabskim (C),
kontrole predykcyjne rodzin mechanizmów (D), moduł ilustracji z trzema poziomami twierdzeń (E). Zasady zmian jak dla
R1–R10: tylko odchylenia dopisywane na końcu `R10_AI_DECIPHERMENT.md`.

---

## Rejestracja R12 — 2026-10-04, zapisana i zacommitowana **przed** napisaniem kodu produkcyjnego serii 8 i przed jakimkolwiek obliczeniem rejestrowanym tej serii

Pełna treść: **`R12_VERBOSE_CRIB.md`**. Zakres: metoda A — dekoder szyfru rozwlekłego (rodzina Naibbe; kalibracja na
Naibbe K4 i uogólnionym K5 dla łaciny, włoskiego, niemieckiego, hebrajskiego, arabskiego; VMS tylko z modelami języka,
które zaliczyły kalibrację); metoda B — criby z wnętrza manuskryptu (etykiety zodiaku jako stały kod dni H-K1, izomorfy
nazw znaków i miesięcy H-K2, criby w odszyfrowaniu H-K3) i mapa warunków przypadków „Astra”. Prototyp wykonalności
(dane nierejestrowane) ujawniony w §0 i w `docs/s8_prototypes/`. Zasady zmian jak dla R1–R11: tylko odchylenia
dopisywane na końcu `R12_VERBOSE_CRIB.md`.

---

## Rejestracja R13 — 2026-10-04, zapisana i zacommitowana **przed** napisaniem kodu serii 9 i przed jakimkolwiek obliczeniem tej serii

Pełna treść: **`R13_SERIES9.md`**; ocena planów: **`PLAN_S9.md`**. Zakres: obowiązkowy audyt domeny modeli języka
(Faza 0.5: modele łaciny średniowiecznej z korpusu dyplomatycznego, pełna ponowna kalibracja i etap VMS dla łaciny;
pomiary dla włoskiego i niemieckiego; brak alternatywnych korpusów dla hebrajskiego i arabskiego), a po nim plany:
1 — okresowość polialfabetyczna, 5 — podział po składkach, 3 — inne jednostki niż glif (bramka 3a → 3b).
Zasady zmian jak dla R1–R12: tylko odchylenia dopisywane na końcu `R13_SERIES9.md`.

## Rejestracja R14 — 2026-10-10, zapisana i zacommitowana **przed** napisaniem kodu serii 10 i przed wygenerowaniem jakiegokolwiek tekstu tej serii

Pełna treść: **`R14_SERIES10.md`**; transkrypcja struktury karty klucza: `docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`
i `data/key_card/tranchedino_nicodemo.json`. Zakres: generator szyfru dyplomatycznego XV w. (DIPL-15, wzorzec: ÖNB
Cod. 2398, karta „Cum Nicodemo Tranchedino de Pontremulo”) — część opisowa i kalibracyjna, porównanie cech F1–F16 z VMS
TEST; bez dekodowania. Zasady zmian jak dla R1–R13: tylko odchylenia dopisywane na końcu `R14_SERIES10.md`.
