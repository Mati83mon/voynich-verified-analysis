# Rejestracja R16 — seria 12: domknięcie warstwy wnioskowania po drugim przeglądzie zewnętrznym

Zapisana i zacommitowana **przed** napisaniem kodu serii 12 i przed jakimkolwiek obliczeniem opisanym poniżej (bramka:
commit tego pliku ścisłym przodkiem commitu, który dodaje `analysis/run_series12.py`; tekst tego commitu prefiksem bajtowym
pliku; odstępstwa dopisuję wyłącznie na końcu). Źródło: drugi przegląd Perplexity (2026-12-07, ocena serii 11), zapisany
w `docs/s12_review/PERPLEXITY_REVIEW2_2026-12-07.md`. Polecenie właściciela: pełna seria 12. Seria 12 nie stosuje żadnej
metody odczytu. Decyzje serii 1–11 zostają w zapisie; seria 12 dopisuje reklasyfikację „wg R16”.

## 0. Co wiem przed rejestracją (ujawnienie)

1. Wszystkie wyniki serii 1–11 (w tym `results/series11/*.json`: M* = N, statusy kalibracji, etykiety).
2. Sprawdzenia twierdzeń drugiego przeglądu wykonane przed tą rejestracją (odczyt zapisanych plików i kodu, bez nowych
   statystyk na tekście): (a) kategorie B3 przy n = 1000: α = 0,01 — POTWIERDZONA 0–11, NIEROZSTRZYGNIĘTA 12–17,
   LIBERALNA ≥ 18; α = 0,05 — POTWIERDZONA 0–81 (65–81 z flagą D1), LIBERALNA ≥ 82; (b) w korpusach serii 6 (TEST)
   identyfikatory wierszy są unikatowe (0 duplikatów; zawierają sygnaturę rękopisu), a w każdym z 4 kontrastów liczba par =
   liczba tokenów w obu wariantach (np. 4640 / 4640 / 4640); (c) błędne sformułowania wskazane w przeglądzie występują
   w `STATUS_TABLE.md` (S3-P4b-VMS „zeruje się”; S5 F281 C1 „nic nie usunięto” przy 0,9%), `REVIEW_RESPONSE.md`,
   `CONCLUSIONS_S11.md`, README i RESEARCH_LOG („brak zależności … mają VMS i Algorismus”).
3. Czasy (istniejące rodziny ziaren, bez nowych wyników): na jedno ziarno VMS z budżetem produkcyjnym H1a–c (10 000 permutacji)
   1,6 s; P1/P2-sel (10 000) 0,8 s; P5a+P5b z H12-N i 1000 bootstrapów 0,4 s; P4b VMS B = 400 0,8 s; P4b `LAT-DIPL`
   B = 400 8,2 s.

## 1. Dane

Bez nowych danych (sumy w `data/SHA256SUMS`). Dane syntetyczne: słowniki i skojarzenia z VMS **TRAIN**, struktura wierszy
VMS **TEST** (jak R15 A3). Ziarna: `analysis.stats.rng_for` z prefiksem `S12`, rozłączne z rodzinami serii 1–11.

---

## 2. Część A — słownictwo, etykiety, statusy (bez nowych obliczeń na tekście)

A1. **Status kalibracji — dwie osie** (zastępuje kategorie B3 R15 i odstępstwo D1; obliczenia CP bez zmian). Dla
kontroli, poziomu α i k/n z przedziałem Cloppera–Pearsona 95% [lo; hi]:
- oś nominalna: **NADWYŻKA NAD α WYKRYTA**, gdy lo > α; inaczej **NADWYŻKA NIEWYKRYTA**;
- oś tolerancji 2α: **SPEŁNIONA**, gdy hi ≤ 2α; **PRZEKROCZONA**, gdy lo > 2α; inaczej **NIEROZSTRZYGNIĘTA**.
**Siła wnioskowania** testu (najgorsza z kontroli, poziom decyzyjny α = 0,01; porządek od najsłabszej):
NIEWYSTARCZAJĄCA (nadwyżka wykryta i tolerancja niespełniona: hi > 2α) < NIEROZSTRZYGNIĘTA (nadwyżka niewykryta,
hi > 2α) < OGRANICZONA (nadwyżka wykryta, tolerancja spełniona) < ZWALIDOWANA W BADANYCH KONTROLACH (nadwyżka niewykryta,
tolerancja spełniona). Gdzie są tylko kontrole MS-50 lub jednoziarnowe: DIAGNOSTYCZNA (zaliczona / niezaliczona); gdzie
nie ma kontroli: BRAK. Zastrzeżenie stałe: kalibracja dotyczy danej kontroli na danym korpusie; nowe ziarna nie są nowymi
rękopisami; poprawność surowych p nie gwarantuje błędu rodziny po Holmie.

A2. **Tabela statusów S12** (`results/series12/STATUS_TABLE_S12.md`): osobne kolumny „kryterium efektu spełnione
(tak/nie/nd.)” i „siła wnioskowania”; etykieta:
- **WYKRYTY** — kryterium spełnione i siła ZWALIDOWANA albo DIAGNOSTYCZNA-ZALICZONA (ta druga z dopiskiem „diagnostycznie”);
- **KRYTERIUM SPEŁNIONE, KALIBRACJA NIEROZSTRZYGNIĘTA** — kryterium spełnione, siła NIEROZSTRZYGNIĘTA albo OGRANICZONA;
- **NIESKALIBROWANY** — siła NIEWYSTARCZAJĄCA albo DIAGNOSTYCZNA-NIEZALICZONA;
- **NIEWYKRYTY**, **ZA MAŁO DANYCH**, **POZA ZAKRESEM METODY** — jak R15;
- **NIE SPEŁNIONO WARUNKU WSTĘPNEGO** (zastępuje „NIE DOTYCZY”; seria 4: Φ_init < 0,2; seria 5: brak resetu przed usuwaniem);
- **GÓRNA GRANICA PONIŻEJ PROGU** (zastępuje „EFEKT ≥ PROGU WYKLUCZONY”) z dopiskiem, czy pokrycie przedziału zwalidowano
  (część E): „pokrycie zwalidowane w badanej rodzinie symulacji” albo „pokrycie niezwalidowane”; przedziały punktowe
  (bez korekty jednoczesnej); dla H5–H7 — RR na wystąpieniach (nie na typach); dla serii 6 — próg R10.4 jest ustaloną liczbą
  (dolna granica wyniku VMS, którego test P5a jest nieskalibrowany), nie potwierdzoną skalą efektu VMS.
Raport podaje osobno liczbę wierszy i liczbę **odrębnych analiz** (te same statystyki: H3-first = P3-first, H3-last =
P3-last, H4 = P4, H12a = P5a, H12b = P5b).

A3. **Sformułowania** (STATUS_TABLE_S12, nowe dokumenty, README, RESEARCH_LOG, odpowiedź na przegląd; dokumenty serii 11
dostają dopisek): reset → „spełniono operacyjne kryterium osłabienia nadwyżki zależności względem tasowania w wierszu”
(R7.2) albo, dla kryterium C (część C) — „nadwyżka przez granicę istotnie mniejsza niż połowa nadwyżki w wierszu”;
„brak zależności / niezależność” przy p > 0,05 → „nie wykryto zależności (brak testu równoważności)”; seria 4 → „nie
testowano mechanizmu w ramach reguły wymagającej Φ_init ≥ 0,2; Φ_init = 0 oznacza brak formuł wykrytych przy przyjętych
progach i tokenizacji”; seria 5 NIEINFORMATYWNY → „interwencja poniżej progu informatywności (< 1% par)”; H12 serii 11 →
„krzyżowo dopasowany backoff do wyboru b′ (LOO tokenowe w części pamięciowej)”; symulacje → „parametry generatora znane;
docelowe wielkości P4b przybliżone dużymi próbami”; R15 A2 „skalowanie sprawdza wariant P vs N” → „P i N używają tej samej
skali replik; porównanie dotyczy kształtu i centrowania”.

A4. **Asercja unikatowości** identyfikatorów wierszy w kontraście parowanym (rękopis | strona | blok | wiersz) — błąd przy
duplikacie.

## 3. Część B — niezależna walidacja zamrożonej metody N

B1. **Rola symulacji serii 11:** zbiór projektowy (wybór metody). N jest zamrożona; w serii 12 nie wybiera się metody.

B2. **Generatory.**
- **HOM** — generator R15 A3 bez zmian.
- **HET** — heterogeniczny: osobne słowniki π i macierze S dla języka Currier A i B (z wierszy TRAIN o `language` A / B;
  inne → model łączny); pierwszy token wiersza niebędącego początkiem akapitu z rozkładu tokenów rozpoczynających takie
  wiersze w TRAIN (π_F), pierwszy token akapitu z π_P (początki akapitów w TRAIN), ostatni token wiersza z π_L (końce wierszy
  w TRAIN) — w każdym przypadku mnożone przez exp(λ·S[…]) jak w HOM; losowy efekt folio m_f = exp(z), z ~ N(0; 0,35²),
  mnożący λ_w i λ_a tego folio (nowe m_f w każdej próbce, także w próbkach prawdy).
- **MASK** — HET z wszczepionymi zwrotami: w każdym wierszu ≥ 4 tokenów z prawdopodobieństwem 0,3 pozycje 2–3 zastępuje
  jeden z 12 stałych bigramów z TRAIN (12 najczęstszych sąsiednich par tokenów ≥ 2 glifów w wierszach TRAIN); estymator:
  P4b-S po usunięciu wariantem C2 serii 5 (`collocations.phrase_sets` + `removal_masks`, potem `run_masked`), czyli cały
  etap wyboru zwrotów i maskowania wewnątrz każdego powtórzenia.

B3. **Strojenie scenariuszy granicznych (etap projektowy, przed walidacją).** Dla HOM (`line`, DUŻY) i HET (`line`, DUŻY)
λ_a dobieram bisekcją (8 kroków, λ_a ∈ [0; 1,5], λ_w = 1) tak, by ρ prawdy (4 duże próbki, B = 100, ziarna
`S12-TUNE|…`) było najbliższe celom 0,45; 0,50; 0,55; 0,65; 0,80 (HOM) i 0,50; 0,80 (HET). Zapisane λ_a są stałe w B4.

B4. **Komórki walidacji** (ziarna `S12-VAL|…`, R = 1000 w każdej komórce):
- HOM `line`: RESET, PARTIAL, NONE, ZERO, R45, R50, R55, R65, R80 × DUŻY, MAŁY (18);
- HOM `strat`: RESET, PARTIAL, NONE, ZERO × DUŻY, MAŁY (8);
- HET `line`: RESET, PARTIAL, NONE, ZERO, R50, R80 × DUŻY, MAŁY (12);
- MASK (`strat`, P4b-S po usunięciu): RESET, NONE × DUŻY, MAŁY (4).
Estymator jak w zastosowaniach (B = 400, 200 podpróbek, 20 tasowań wewnętrznych). **Prawda:** 20 dużych próbek (DUŻY
×20, MAŁY ×100), B = 200, ziarna `S12-TRUTH|…`; raportuję średnią i SE = sd/√20.

B5. **Miary (tylko N; Q obok dla porównania, bez wyboru).** Dla adj_w, adj_a, Δ, ρ, C (część C): liczniki pokrycia
dwustronnego i jednostronnego (adj_w: dolna; ρ i C: górna), przedział CP 95% licznika, błąd Monte Carlo √(p(1−p)/R),
średnia szerokość; odsetki decyzji „reset” wg (3) R7.2, (3′) i kryterium C, z CP. **Wrażliwość na prawdę:** pokrycie
jednostronne przeliczone przy prawdzie przesuniętej o ±2·SE.

B6. **Reguła walidacji (z góry; przedziały punktowe, bez korekty jednoczesnej — 42 komórki).** Dla każdej komórki
i każdej granicy decyzyjnej (adj_w dolna — wszystkie komórki; C górna — komórki z λ_w > 0): oś tolerancji (≥ 0,95):
SPEŁNIONA, gdy CP lo ≥ 0,95; PRZEKROCZONA, gdy CP hi < 0,95; inaczej NIEROZSTRZYGNIĘTA; oś nominalna (0,975):
NIEDOPOKRYCIE WYKRYTE, gdy CP hi < 0,975. Status przedziałów N w rodzinie: **ZWALIDOWANE W BADANEJ RODZINIE**, gdy żadna
komórka nie jest PRZEKROCZONA, żadna nie ma NIEDOPOKRYCIA WYKRYTEGO i wynik nie zmienia się przy prawdzie ±2·SE;
**NIEZWALIDOWANE**, gdy któraś komórka jest PRZEKROCZONA; w pozostałych przypadkach **CZĘŚCIOWO ZWALIDOWANE** (z listą
komórek). Status raportowany osobno dla HOM, HET i MASK.

## 4. Część C — kryterium resetu bez ilorazu

C = adj_a − 0,5·adj_w; repliki C* = adj_a* − 0,5·adj_w* z tych samych podpróbek (zachowana współzmienność); przedział N.
**Kryterium R16:** (1) i (2) R7.2 bez zmian (adj_w > 0, p_w < 0,01, dolna granica adj_w > 0; Δ > 0, p_Δ < 0,01) oraz
(3C) górna granica 95% N dla C < 0 (jednostronnie 97,5%). Charakterystyka operacyjna z B: odsetek „reset” przy prawdziwym
ρ ≥ 0,5 (NONE, R50, R55, R65, R80) to odsetek fałszywych „reset”. **Kryterium C skalibrowane w rodzinie**, gdy we wszystkich
tych komórkach HOM i HET `line` górna granica CP odsetka „reset” ≤ 0,05 (tolerancja 2 × 0,025). Zastosowanie: wszystkie
598 rekordów R15 (repliki w cache serii 11), odpowiedź „0 z N” (Holm na p z E8c, B = 20 000; brakujące p liczone tą samą
procedurą E8c), klasa P4 w R5.4 (reguła R7.2 z kryterium C), decyzje serii 5 (z R9.2′).

## 5. Część D — kalibracja z ustawieniami produkcyjnymi

Rodziny `S12-PNS|VMS|<i>` (tasowanie w wierszach) i `S12-PBAN|VMS|<i>` (BANANA), i < 1000; budżety produkcyjne: H1a–c
10 000 permutacji; P1-sel, P2-sel 10 000; P3-first/last 2 000; P5a, P5b — H12-N i H12-CV (część G), 1000 bootstrapów;
H8b 10 000 permutacji, 1000 bootstrapów; P4b VMS B = 400 (z decyzją wg Q, N i C). Dodatkowo ważność P4b na `LAT-DIPL`
z B = 400: `S12-PP4b-cal|LAT-DIPL|<i>` i `S12-PP4b-banana|LAT-DIPL|<i>`, i < 1000. H4 nie jest powtarzany (nieskalibrowany
w serii 11; liczba permutacji nie usuwa liberalności). Statusy wg A1. Status produkcyjny zastępuje status serii 11 w
tabeli S12 dla objętych testów.

## 6. Część E — pokrycie przedziałów używanych do „wykluczeń”

E1. **RR z bootstrapu po foliach (H5–H7).** Struktura: liczby tokenów A i B na folio z rzeczywistego H5a VMS TEST.
Trafienie tokenu ~ Bernoulli(p), logit p = μ_A lub μ_B + u_f, u_f ~ N(0; σ²) wspólne dla A i B w folio. Scenariusze:
RR ∈ {1,0; 1,5; 2,0} (μ_B ustalone tak, by trafienia B miały odsetek H5a), σ ∈ {0; 0,5}. Prawda RR: stosunek oczekiwanych
odsetków (całkowanie po u_f, 10⁶ losowań). R = 1000 (`S12-RR|…`), przedział jak w R15 E2 (2000 prób). Miary: pokrycie
dwustronne, jednostronne górne, **fałszywe „wykluczenie”** = P(górna < 1,5 | RR = 1,5).
E2. **ΔLL z bootstrapu po stronach (H12/P5, seria 6).** Struktura stron i tokenów krawędzi z rzeczywistych przebiegów
(VMS P5a; HEB-L P5a; ARA-AL P5a; TEST). d_tok = μ + v_p + ε, v_p ~ N(0; τ²), ε losowane z reszt rzeczywistych d (po
odjęciu średnich stron); τ² — oszacowanie momentowe z rzeczywistych d. μ ∈ {0; 0,188; 0,300}. R = 1000 (`S12-LL|…`),
1000 bootstrapów jak w H12. Miary jak E1, fałszywe wykluczenie przy μ = próg. **Ograniczenie zapisane z góry:**
symulacja sprawdza krok przedziału warunkowo na dopasowanych modelach (bez zmienności dopasowania na TRAIN).
E3. **Reguła:** pokrycie przedziału „zwalidowane w badanej rodzinie”, gdy w każdym scenariuszu jednostronne pokrycie górne
ma CP lo ≥ 0,95 i fałszywe wykluczenie ma CP hi ≤ 0,05; inaczej „niezwalidowane” albo „częściowo” (jak B6).

## 7. Część F — seria 5: kontrola dopasowana do długości, pozycji i glifów

NC-M: losowe usunięcie par niebędących zwrotami w komórkach: (długość lewego tokenu: 2, 3, 4, ≥ 5) × (długość prawego: to
samo) × (pozycja pary w wierszu: pierwsza / środkowa / ostatnia) × (ostatni glif lewego tokenu); w każdej komórce tyle par,
ile usunięto zwrotów (brak → wszystkie dostępne, niedobór raportowany; ocena, gdy średni niedobór ≤ 10%). 100 losowań,
P4b-S z B = 100, 50 podpróbek, 10 tasowań wewnętrznych (jak NC-R serii 5); ziarna `S12-NCM|…`. Jednostki: F002, F281
(TEST, C1 i C2). Swoistość wg R9.2′ (Δ i adj_w poniżej 5. percentyla), klasa R9 z kryterium C (część C) i NC-M obok NC-R.

## 8. Część G — H12 z pełnym blokowym CV

Dla krawędzi i TRAIN: K = 10 bloków grup (jak R15 C). W bloku k z danych TRAIN spoza bloku od nowa: P_I (tokeny wnętrza
parzystych wierszy spoza bloku), θ_I (wnętrze nieparzystych spoza bloku), θ_E (krawędzie spoza bloku), liczniki c_E i N_E
(krawędzie spoza bloku). Dla każdego b z B_GRID: log-wiarygodność tokenów krawędzi bloku k pod M_voc(b) i M_both(b).
b i b′ = argmax sumy po blokach (osobno). Modele końcowe na całym TRAIN z wybranymi b, b′; ocena TEST i bootstrap jak w
H12 (to samo ziarno). Zastosowanie: H12a/H12b (VMS), seria 6 (5 wariantów), `LAT-DIPL`, opisowo wszystkie jednostki serii 2
z P5. Decyzja H12a/b wg R16: kryterium R3 na ΔLL_CV + p_Holm w rodzinie drugorzędowej (p H12 z CV; pozostałe jak R15) +
siła wnioskowania z części D (P5-CV).

## 9. Część H — seria 6: bezpośrednia kalibracja kontrastu D

Dla 4 komórek (HEB, ARA × P5a, P5b): (i) **p randomizacyjne** D: zamiana etykiet A/Z w obrębie strony (zmiana znaku sumy
różnic strony), 10 000 losowań, `S12-SF|…`, jednostronnie; (ii) **kalibracja** 1000 ziaren `S12-DNS|<pismo>|<krawędź>|<i>`:
tasowanie tokenów w wierszach obu wariantów tą samą permutacją, potem D (H12-N) z p bootstrapowym i p randomizacyjnym
(1000 losowań) — status wg A1. Etykieta R16: NIESKALIBROWANY, gdy siła kalibracji p użytego w decyzji (randomizacyjne)
NIEWYSTARCZAJĄCA; WYKRYTY, gdy D > 0, dolna granica > 0 i p_rand < 0,01 przy sile ≥ OGRANICZONA; inaczej NIEWYKRYTY;
wykluczenie skali (A2) — zależnie od E2.

## 10. Przewidywania (przed obliczeniem)

1. N: ZWALIDOWANE albo CZĘŚCIOWO w HOM; CZĘŚCIOWO w HET (heterogeniczność folio poszerza rozrzut); MASK — CZĘŚCIOWO.
2. Kryterium (3) R7.2 daje „reset” przy ρ = 0,5 w ponad 40% dużych tekstów; kryterium C — poniżej 5%.
3. Reset VMS spełnia kryterium C; „0 z N” z kryterium C: co najmniej jeden rękopis nadal spełnia (F002 lub F281).
4. Produkcyjne budżety nie zmienią żadnej siły wnioskowania o więcej niż jeden stopień.
5. H12-CV: ΔLL VMS zmienia się o < 0,05 bita.
6. RR: fałszywe wykluczenie przy RR = 1,5 ≤ 5% przy σ = 0; przy σ = 0,5 bootstrap po foliach również ≤ 5%.
7. Seria 6: p randomizacyjne D skalibrowane (siła ≥ OGRANICZONA) we wszystkich 4 komórkach; żadna komórka WYKRYTY.

## 11. Czego seria 12 nie zrobi (otwarte, z powodem)

Pełna kalibracja solverów i dekoderów serii 7–9 na nowych tekstach i kluczach z całą selekcją (wiele dni obliczeń); reguła
13/16 serii 10 z powtórzeniem wyboru z 48 konfiguracji w każdym pseudoeksperymencie (wiele dni); łączny profil siedmiu miar
serii 2 (wymaga nowych, odłożonych rękopisów); walidacja H0 przez dwóch niezależnych ludzi (niewykonalna w tej sesji);
testy równoważności mechanizmów (wymagają uzasadnionego minimalnego istotnego wkładu, którego projekt nie ma).

## 12. Wniosek końcowy (reguła)

Seria 12 nie zawiera próby odczytu. Wniosek projektu: **2**, jeśli co najmniej jeden efekt strukturalny VMS ma po serii 12
etykietę WYKRYTY z siłą ZWALIDOWANA W BADANYCH KONTROLACH; w przeciwnym razie **1** dla warstwy strukturalnej.

## 13. Etapy, bramka, odtworzenie

`python -m analysis.run_series12 --stage <etap>`: `regress` (nowy kod odtwarza decyzje R15: przedziały N i decyzje „reset”
598 rekordów, ΔLL H12-N, statusy B3 → osie A1 bez zmiany liczników) → `tune` (B3; commit przed `validate`) → `validate`
(B4–B6, C) → `exclusion` (E) → `calibrate` (D, H(ii)) → `apply` (A, C, F, G, H(i)); wymaga zacommitowanych wyników
`tune`, `validate`, `exclusion`, `calibrate` → `report`. Bramka jak w seriach 8–11; `PYTHONHASHSEED=0`; cache w
`results/series12/cache/`; `tools/reproduce_series12.sh`; test zgodności bajtowej i pełny `pytest` przed oddaniem.

## Odstępstwa

(dopisywane poniżej)

**D1 (2026-12-07 ok. 14:55 UTC; po etapie `regress`, w trakcie `tune`, przed jakimkolwiek wynikiem walidacji,
kalibracji i zastosowania).** Uzupełnienie A2 o regułę, której R16 nie zapisała wprost: decyzja resetu (kryterium C) i
decyzje serii 5 dostają etykietę WYKRYTY tylko wtedy, gdy oprócz siły kalibracji (część D) (a) status przedziałów N w
rodzinach HOM i HET (`line`) jest ZWALIDOWANE W BADANEJ RODZINIE — dla serii 5 także w rodzinie MASK — oraz (b) kryterium
C jest skalibrowane (część C). Gdy kryterium jest spełnione, a (a) lub (b) nie, etykieta brzmi KRYTERIUM SPEŁNIONE,
KALIBRACJA NIEROZSTRZYGNIĘTA; gdy którakolwiek rodzina jest NIEZWALIDOWANE — NIESKALIBROWANY. Etykieta GÓRNA GRANICA
PONIŻEJ PROGU dostaje dopisek „pokrycie zwalidowane w badanej rodzinie symulacji” tylko przy statusie ZWALIDOWANE rodziny
RR (H5–H7) albo LL (seria 6) z części E; inaczej „pokrycie niezwalidowane” (CZĘŚCIOWO albo NIEZWALIDOWANE, z nazwą).

**D2 (2026-12-07 ok. 20:58 UTC; po etapie `validate`, przed wynikiem etapu `exclusion`, `calibrate` i `apply`).**
Scenariusz E1 RR = 2,0 jest niewykonalny: odsetek trafień B w H5a VMS TEST wynosi 0,652, więc odsetek A = 2,0 · 0,652 > 1.
Rejestracja tego nie sprawdziła (błąd projektu, `negative_results/IMPLEMENTATION_ERRORS_S12.md`). Pierwszy przebieg
etapu `exclusion` zatrzymał się na tym scenariuszu. Zmiana: scenariusz o RR · odsetek_B ≥ 1 jest zapisywany jako
NIEWYKONALNY (z powodem) i nie wchodzi do statusu rodziny RR. Rodzina RR jest oceniana na RR ∈ {1,0; 1,5} × σ ∈ {0; 0,5}.
Nowego scenariusza nie dodaję. RR = 1,5 jest jedynym, przy którym liczy się fałszywe wykluczenie, więc reguła E3 nie traci
swojej części decyzyjnej.
