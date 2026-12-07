# Rejestracja R15 — seria 11: korekta metodologiczna po przeglądzie zewnętrznym

Zapisana i zacommitowana **przed** napisaniem kodu serii 11 i przed jakimkolwiek obliczeniem opisanym poniżej
(bramka: commit tego pliku musi być ścisłym przodkiem commitu, który dodaje `analysis/run_series11.py`; tekst tego
commitu musi pozostać prefiksem bajtowym pliku; dalsze odstępstwa dopisuję wyłącznie na końcu, w sekcji „Odstępstwa”).

Źródło zadania: zewnętrzny przegląd metodologii (Perplexity, deep research) z 2026-12-07, zapisany bez zmian treści
w `docs/s11_review/PERPLEXITY_REVIEW_2026-12-07.md`. Polecenie właściciela repozytorium: „Napraw to wszystko”.

Seria 11 **nie stosuje żadnej metody odczytu** i nie tworzy nowych hipotez o treści rękopisu. Sprawdza i naprawia
warstwę wnioskowania serii 1–10: przedziały P4b, kalibrację kontroli, H12, etykiety serii 4–6, odporność H5–H7,
H0, opisy niezależności danych i słownictwo wniosków. **Pierwotne decyzje serii 1–10 zostają w zapisie bez zmian**;
seria 11 dopisuje obok nich reklasyfikację „wg R15”.

---

## 0. Co wiem przed rejestracją (ujawnienie)

1. Treść przeglądu (plik źródłowy wyżej).
2. Sprawdzenie twierdzeń przeglądu, które wykonałem przed tą rejestracją (2026-12-07) na zapisanych plikach JSON
   (żadnych nowych obliczeń statystycznych na danych, tylko odczyt zapisanych wyników):
   - w seriach 3 i 5 zapisano 480 różnych wyników P4b/P4b-S; w 30 estymata Δ leży **poniżej** własnego przedziału
     z podpróbek połówkowych, w 0 powyżej; w 37 estymata ρ leży **powyżej** przedziału ρ, w 1 poniżej; mediana
     względnego położenia Δ w przedziale 0,556 (0 = dolna granica, 1 = górna);
   - przybliżone sprawdzenie wrażliwości (przedział przesunięty tak, by środek leżał na estymacie, bez skalowania):
     z 55 wyników „reset” odpadłby 1 (wariant usuwania w serii 5); dla VMS górna granica ρ po przesunięciu ≈ 0,02
     (próg 0,8);
   - przykłady z przeglądu potwierdzone: Dante (`ITA-V`, seria 3) Δ = 0,1813 [0,212; 0,260]; Runtingerbuch (F002,
     seria 5, TEST) Δ = 0,548 [0,590; 0,856], ρ = −0,213 [−0,985; −0,388];
   - moc reguły MS-50: P(≥ 6 z 50 | rzeczywisty odsetek 0,10) = 0,384; 0,15 → 0,781; 0,20 → 0,952; przedział
     Cloppera–Pearsona dla 5/50: [0,033; 0,218];
   - seria 4: etykieta „BRAK MECHANIZMU FORMUŁOWEGO” w 93 z 96 rękopisów wynika z warunku Φ_init < 0,2 (90. percentyl
     Φ_init wśród 96 = 0,0346); VMS ma Φ_init = 0;
   - seria 5: w VMS usunięto 0,0% par (etykieta NIEINFORMATYWNY); w F002 TEST C1 Δ po usunięciu (0,474) jest poniżej
     5. percentyla kontroli NC-R (0,532), a „swoistość” odpadła na warunku ρ (−0,244 wobec q95 = −0,189);
   - seria 6: kontrole hebrajskie P5 niezaliczone (np. HEB-L P5a NULL-SHUF 25/50, BANANA 17/50), a etykieta brzmi
     „BRAK EFEKTU”;
   - kod H12: `TransformModel` dla M_both jest dopasowany do wszystkich tokenów krawędzi TRAIN, a LOO wybiera tylko b;
   - seria 3: przy B = 400 najmniejsze możliwe p = 0,0025 > 0,01/96; E8c (B = 20 000) już to naprawiło.
3. Czasy obliczeń zmierzone na istniejących rodzinach ziaren (bez nowych wyników): jedno ziarno NULL-SHUF dla 16
   testów VMS 2,8 s, BANANA 3,8 s, P4b na VMS TEST z B = 100 0,5 s, z B = 400 0,6 s.
4. Wszystkie wyniki serii 1–10 (są w repozytorium). TEST VMS jest mi znany od serii 1; seria 11 nie ma „ślepego”
   zbioru — jej wyniki dotyczą kalibracji procedur i reklasyfikacji, nie nowych efektów w tekście.

## 1. Dane

Bez nowych danych. ZL3b, podział folio TRAIN/TEST serii 1, korpusy dyplomatyczne serii 2, kontrole serii 1, korpusy
alograficzne serii 6 — wszystko pod kontrolą `data/SHA256SUMS` (`tools/verify_data.py` przed każdym etapem).
Dane syntetyczne (część A) powstają z VMS **TRAIN** (słownik i macierz skojarzeń) i struktury wierszy VMS **TEST**
(długości wierszy, akapity, folia, pozycje tokenów nieczytelnych) — bez użycia tokenów TEST.

Wszystkie ziarna: `analysis.stats.rng_for(<nazwa>)`, nazwy z prefiksem `S11` rozłączne z rodzinami serii 1–10.

---

## 2. Część A — przedziały P4b / P4b-S

### A1. Wierne odtworzenie (kontrola regresji)

Nowy moduł liczy P4b (R7.2) i P4b-S (E8b, R9.2) tym samym strumieniem losowym i tą samą arytmetyką co
`analysis/p4b_reset.run` i `analysis/collocations.run_masked`, ale zachowuje repliki z podpróbek połówkowych.
Dla **każdego** zapisanego wyniku: `results/series3/{train,test}/P4b.json`, `results/series3/exploratory/E8b_P4bS.json`,
`results/series4/{mechanism,sections_P4bS}.json` (pola P4b-S), `results/series5/removal.json` (pola `full` i `after`
wszystkich wariantów) estymaty punktowe, p i przedziały metodą Q (niżej) muszą zgadzać się z zapisanymi z tolerancją
10⁻¹² (błąd zmiennoprzecinkowy, nie próg naukowy). Jakakolwiek niezgodność zatrzymuje serię (raport jako błąd
implementacji, bez dalszych etapów części A).

### A2. Metody przedziałów (kandydaci)

θ̂ — estymata z pełnych danych; θ* — repliki z 200 podpróbek połówkowych (bez zmian względem R7.2); m = mediana θ*;
q_l, q_h — kwantyle 2,5% i 97,5% θ* (wartości +∞ ρ traktowane jak największe).
- **Q** (obecna): [q_l; q_h].
- **P** (percentylowa przesunięta na estymatę): [θ̂ + q_l − m; θ̂ + q_h − m].
- **B** (bazowa, odbita): [θ̂ − (q_h − m); θ̂ − (q_l − m)].
- **N** (normalna): θ̂ ± 1,96·sd(θ*) (sd z ddof = 1).
- **BC** (z korektą obciążenia rzędu 1/n): środek c = 2θ̂ − m; [c + q_l − m; c + q_h − m].
Nieskończoności (tylko ρ): gdy m = +∞ — przedział (−∞; +∞); gdy q_h = +∞ — górna granica +∞ w P i BC, dolna −∞ w B;
w N — gdy którakolwiek replika = +∞, przedział (−∞; +∞). Uzasadnienie braku skalowania √(m/n): podpróbki połowy grup
bez zwracania mają (z poprawką na skończoną populację) wariancję średniej równą wariancji estymaty z pełnych danych;
skalowanie sprawdza wariant P vs N, nie osobna metoda.

### A3. Symulacja pokrycia (dane o znanej zależności)

**Generator.** Słownik: typy tokenów VMS TRAIN (bez nieczytelnych) z częstościami π. Macierz skojarzeń glifów
S[g, h] = log P(h | g) − log P(h), gdzie g — ostatni glif lewego tokenu, h — pierwszy glif prawego, z sąsiednich par
tokenów w wierszach VMS TRAIN (oba czytelne, dowolnej długości), wygładzenie add-0,5, obcięcie do [−3; 3].
Struktura: wiersze VMS TEST (folio, akapit, `para_start`, liczba tokenów, pozycje tokenów nieczytelnych zachowane jako
nieczytelne). Token w wierszu po czytelnym poprzedniku: P(t) ∝ π(t)·exp(λ_w·S[ostatni(poprzedni), pierwszy(t)]).
Pierwszy token wiersza, który ma parę przez granicę wg reguły H4/P4b (to samo folio i akapit, wiersz nie rozpoczyna
akapitu) i którego poprzedni wiersz kończy się czytelnym tokenem: P(t) ∝ π(t)·exp(λ_a·S[ostatni(poprzedni wiersz), pierwszy(t)]).
Pozostałe tokeny (początek akapitu, po tokenie nieczytelnym): P(t) = π(t).

**Scenariusze (λ_w, λ_a):** RESET (1; 0), CZĘŚCIOWY (1; 0,5), BRAK (1; 1), ZERO (0; 0).
**Rozmiary:** DUŻY — pełna struktura VMS TEST, grupy = folio (jak VMS); MAŁY — folia VMS TEST o indeksie
podzielnym przez 5 w kolejności występowania, grupy = wiersz (jak pojedyncze rękopisy).
**Tasowania:** `line` (P4b, R7.2) — R = 1000 powtórzeń na komórkę; `strat` (P4b-S) — R = 500.
Estymator dokładnie jak w R7.2: B = 400, 200 podpróbek, 20 tasowań wewnętrznych, min. 2 glify, MIN_ACROSS = 50.
Ziarna: generacja `S11-COV|<tasowanie>|<scenariusz>|<rozmiar>|<r>`; estymator — nazwa jednostki
`S11COV|<tasowanie>|<scenariusz>|<rozmiar>|<r>` (rodzina `P4b|…` / `P4bS|…` jak w R7.2/E8b).

**Prawda.** Dla każdej komórki (scenariusz × rozmiar × tasowanie): 10 dużych próbek ze strukturą komórki powieloną
(DUŻY ×20, MAŁY ×100; kopie jako osobne folia), estymata punktowa tym samym estymatorem z B = 100 (bez podpróbek);
prawda = średnia 10 estymat (adj_w, adj_a; Δ = adj_w − adj_a; ρ = adj_a/adj_w gdy adj_w > 0); raportuję też sd tych 10
estymat. Ziarna `S11-TRUTH|<komórka>|<i>`.

### A4. Miary

Dla każdej metody, komórki i wielkości (adj_w, adj_a, Δ, ρ): pokrycie dwustronne; **jednostronne pokrycie decyzyjne**
— dla adj_w: P(dolna granica ≤ prawda); dla ρ: P(górna granica ≥ prawda) (tylko scenariusze z λ_w = 1);
średnia szerokość; odsetek przebiegów „reset” (kryterium R7.2 z granicami danej metody); odsetek „reset” w kryterium
bez ilorazu (A7).

### A5. Reguła wyboru metody (z góry)

Metoda **dopuszczalna**: jednostronne pokrycie decyzyjne ≥ 0,95 (cel 0,975) we **wszystkich** komórkach: adj_w —
wszystkie 4 scenariusze, ρ — 3 scenariusze z λ_w = 1; oba tasowania, oba rozmiary. Spośród dopuszczalnych wybieram
metodę o najmniejszym średnim zapasie górnej granicy ρ nad estymatą (górna − ρ̂, średnia po komórkach z λ_w = 1,
przebiegach z oceną i skończoną granicą) — najsilniejszą dopuszczalną dla kryterium (3). Remis (różnica < 0,001) →
kolejność Q, P, B, N, BC. **Gdy żadna nie jest dopuszczalna:** wybieram metodę o największym minimalnym pokryciu
jednostronnym, a wszystkie decyzje „reset” zależne od granic dostają status kalibracji przedziału **NIESKALIBROWANY**.
Wybrana metoda = M*. Wynik części A3–A5 commituję przed etapem zastosowania (A6).

### A6. Zastosowanie

M* stosuję do wszystkich wyników z A1. Raportuję każdą zmianę decyzji „reset”, odpowiedź „0 z N” (R7.2) z resetami
wg M* (Holm między rękopisami na p z E8c, B = 20 000, jak w serii 3), klasę P4 w R5.4 (reguła R7.2) wg M*, decyzje
serii 5 wg M* (część D2) i opisowo sekcje serii 4.

### A7. Kryterium bez ilorazu (opisowo, nie zmienia decyzji)

(3′) górna granica adj_a < 0,5 × dolna granica adj_w (obie wg M*), zamiast warunku na ρ. Raportuję, ile decyzji
„reset” zależy od ilorazu.

### A8. Trzy wielkości zależności (raportowanie)

Dla VMS TEST, F002, F007, F281, `ITA-V`: (i) MI surowa przez granicę i w wierszu (MI_a, MI_w z P4b), (ii) nadwyżka nad
niezależnością przy zachowanych rozkładach brzegowych (adj′_a z E8e / serii 4), (iii) nadwyżka nad tasowaniem w
wierszu (adj_a, adj_w z P4b). W tekstach serii 11 te trzy wielkości mają osobne nazwy; „zależność sąsiednich słów”
nie jest używana dla żadnej z nich bez dookreślenia.

---

## 3. Część B — kalibracja kontroli (1000 ziaren, poziomy 0,05 i 0,01)

### B1. Testy VMS TEST serii 1–2

16 testów VMS z serii 3 (`H1a, H1b, H1c, H3-first, H3-last, H4, H12a, H12b, P1-sel, P2-sel, P3-first, P3-last, P4,
P5a, P5b, H8b`; wspólne statystyki liczone raz jak w `analysis/nullshuf50.py`) oraz **P5a-N, P5b-N** (H12 z
zagnieżdżonym LOO, część C). Dwie kontrole, każda 1000 ziaren z nowej rodziny (rozłącznej z MS-50, która służyła
projektowaniu reguł):
- NULL-SHUF: `S11-NS|VMS|<i>` — tasowanie tokenów w wierszach TRAIN i TEST, reszta jak `nullshuf50.one_seed`;
- BANANA: `S11-BAN|VMS|<i>` — jak `banana_multi.one_seed` (z H1).
Liczba permutacji i bootstrapów jak w MS-50 (2 000; P5/H12 bootstrap 300; H8b bootstrap 200).

### B2. P4b — ważność metody (V2/V3 R7.2 na 1000 ziarnach)

VMS TEST i `LAT-DIPL` TEST; kalibracja (tasowanie w wierszach) `S11-P4b-cal|<korpus>|<i>` i BANANA
`S11-P4b-banana|<korpus>|<i>`, i < 1000; P4b z B = 100 (jak V2/V3), 200 podpróbek; zapisuję p_Δ, p_w oraz granice
wszystkich pięciu metod przedziałów, więc decyzja „reset” jest liczona wg Q i wg M*.

### B3. Reguła statusu kalibracji (z góry)

Dla kontroli i poziomu α ∈ {0,05; 0,01}: k = liczba ziaren z p < α wśród n ziaren z p (dla P4b także k_reset —
liczba ziaren z „reset”), przedział Cloppera–Pearsona 95% [lo; hi] dla odsetka k/n.
- **POTWIERDZONA(α):** hi ≤ 2α;
- **LIBERALNA(α):** lo > α;
- **NIEROZSTRZYGNIĘTA(α):** pozostałe.
Odsetek fałszywych „reset” P4b oceniam jak przy α = 0,01 (reset jest decyzją na poziomie 0,01). Brak p w którymkolwiek
ziarnie (test niezdefiniowany) — raportowany; status liczony na ziarnach z p, z adnotacją. Status testu = najgorszy
z obu kontroli (porządek: LIBERALNA < NIEROZSTRZYGNIĘTA < POTWIERDZONA). **Poziom decyzyjny: α = 0,01** (na nim
zapadały decyzje serii 1–3); status przy 0,05 raportowany obok.
Dla testów objętych B1/B2 status S11 zastępuje w tabeli statusów regułę MS-50 (większa, niezależna walidacja);
decyzje „wg R7” zostają w zapisie.

---

## 4. Część C — H12 z zagnieżdżonym LOO

Zmiana jedynie wyboru b′ w M_both (M_voc, P_I, θ_I, θ_E dopasowane do całego TRAIN i ocena na TEST — bez zmian):
grupy tokenów krawędzi TRAIN jak w bootstrapie H12 (`auto` — folio dla VMS; `page` dla korpusów zbiorczych; `line` dla
rękopisów); K = 10 bloków: posortowane etykiety grup, blok = pozycja mod 10 (K = liczba grup, gdy grup < 10).
Dla bloku k: θ_E^(−k) z EM na tokenach krawędzi spoza bloku → prawdopodobieństwo M_tr^(−k) dla tokenów bloku.
b′ = argmax po siatce B_GRID wiarygodności LOO Σ log((c_E(w) − 1 + b·M_tr^(−k(w))(w)) / (N_E − 1 + b)).
Bootstrap po grupach TEST z tym samym ziarnem co oryginał (`H12|<krawędź>|<TRAIN>|<TEST>`), więc różnica dotyczy tylko
b′. Kontrola regresji: ścieżka bez zagnieżdżenia musi odtworzyć zapisane ΔLL serii 1 (H12a/H12b, VMS) i serii 6
(5 wariantów × 2 krawędzie) z tolerancją 10⁻¹².
**Zastosowanie:** seria 1 H12a/H12b (VMS TEST); seria 2 P5a/P5b dla VMS i `LAT-DIPL` (TEST); seria 6 — warianty
HEB-AL, HEB-L, HEB-0, ARA-AL, ARA-0 (TEST); opisowo: P5a/P5b wszystkich jednostek odniesienia serii 2 z obliczonym P5.
**Decyzja H12a/H12b wg R15:** kryterium efektu R3 (ΔLL_N > 0 i dolna granica > 0) + p_Holm < 0,01 w rodzinie
drugorzędowej serii 1 z p H12 i H5–H7 zastąpionymi wartościami S11 (część E; pozostałe p bez zmian) + status kalibracji
P5a-N/P5b-N z części B (nie LIBERALNA). Klasa P5 w R5.4: jeśli jakakolwiek jednostka odniesienia ma ΔLL_N ≥ ΔLL_N(VMS)
przy efekcie (ΔLL_N > 0, dolna granica > 0), klasa P5 jest oznaczana jako **wrażliwa na H12-N** (klasa R7 zostaje,
adnotacja w tabeli).

---

## 5. Część D — serie 4, 5, 6: etykiety i kontrasty

### D1. Seria 4 (bez nowych obliczeń)

Etykieta R8.2 „BRAK MECHANIZMU FORMUŁOWEGO” zostaje rozbita: **NIE DOTYCZY** — Φ_init < 0,2 (formuł za mało, by
mechanizm mógł działać); **NIE POTWIERDZONO** — Φ_init ≥ 0,2, oba podzbiory ≥ 30 par i nie (D > 0, p_D < 0,01);
**NIEOCENIANY** — Φ_init ≥ 0,2 i podzbiór < 30 par. FORMUŁA WYJAŚNIA (CZĘŚĆ) — bez zmian. Brak testu równoważności:
żadna jednostka nie dostaje etykiety „mechanizm wykluczony”. Analiza jest obserwacyjna (formułowość nie jest losowo
przydzielona) — zapis w tabeli statusów.

### D2. Seria 5

(a) Decyzje R9 przeliczone z granicami M* (A6). (b) **Swoistość bez ilorazu (R9.2′):** usunięcie jest swoiste względem
kontroli, gdy Δ^R < 5. percentyl Δ kontroli **i** adj_w^R < 5. percentyl adj_w kontroli (z zapisanych 100 losowań
NC-R/NC-F; warunek na ρ z R9.2 odpada, bo przy adj_a < 0 spadek adj_w obniża ρ). Klasy R9 przeliczone z R9.2′.
(c) Etykiety w tabeli statusów: NIEINFORMATYWNY → ZA MAŁO DANYCH (zerowa interwencja); NIE DOTYCZY → NIE DOTYCZY;
LIKWIDUJE SWOIŚCIE → WYKRYTY; OSŁABIA → WYKRYTY (osłabienie, reset pozostaje); LIKWIDUJE NIESWOIŚCIE i NIE LIKWIDUJE →
NIEWYKRYTY (efekt swoisty).

### D3. Seria 6

(a) ΔLL wg H12-N (część C) dla wariantów decyzyjnych HEB-L, HEB-0, ARA-AL, ARA-0 (HEB-AL opisowo).
(b) **Kontrast parowany** D = ΔLL_A − ΔLL_Z na tych samych tokenach krawędzi (para po identyfikatorze wiersza; tylko
wiersze, w których oba warianty mają ważny token krawędzi), bootstrap 1000 po stronach, ziarno `S11-D|<pismo>|<krawędź>`;
p jednostronne = (1 + #{D* ≤ 0}) / 1001; przedział 2,5–97,5%. Liczony dla H12 oryginalnego i H12-N.
(c) Kalibracja P5-N dla czterech wariantów decyzyjnych: NULL-SHUF `S11-R10-NS|<wariant>|<i>` i BANANA
`S11-R10-BAN|<wariant>|<i>`, 1000 ziaren każda, bootstrap 300; status wg B3.
(d) **Etykieta wg R15** (pismo × krawędź):
   - **NIESKALIBROWANY** — którakolwiek z czterech kontroli (NS, BANANA × A, Z) LIBERALNA przy α = 0,01;
   - inaczej **WYKRYTY (efekt alograficzny)** — D_N > 0, dolna granica D_N > 0 i p_D < 0,01;
   - inaczej **NIEWYKRYTY**;
   - niezależnie od powyższych: **EFEKT W SKALI VMS WYKLUCZONY** (etykieta dodatkowa), gdy górna granica ΔLL_N w
     wariancie A < dolna granica VMS z R10.4 (P5a 0,300; P5b 0,188) — próg zarejestrowany w R10.4.
   Zakres wniosku: standardowe formy pozycyjne w badanych reprezentacjach (hebrajski: formy końcowe; arabski: formy
   z reguł łączenia Unicode), nie „alografia jako taka”.

---

## 6. Część E — H5–H7: odporność testu Fishera

Dla H5a, H5b-d, H5b-s, H5b-o, H5b-q, H6, H7 (VMS TEST, słownik V_I z TRAIN jak w serii 1):
- **E1 permutacja warstwowa po foliach:** etykiety A/B permutowane w obrębie folio wśród tokenów spełniających
  predykat (zachowuje skupienie na foliach), 10 000 permutacji, statystyka RR, p jednostronne; ziarno `S11-H5|<test>`;
- **E2 przedział RR z bootstrapu po foliach:** 2 000 prób (folia z powtórzeniami), kwantyle 2,5–97,5%;
  ziarno `S11-H5B|<test>`;
- **E3 analiza na typach (opisowo):** każdy typ liczony raz w A i raz w B; Fisher jednostronny.
Decyzja wg R15: kryterium efektu serii 1 (RR ≥ 1,5) + p_Holm(E1) < 0,01 w rodzinie drugorzędowej (część C).
**EFEKT ≥ PROGU WYKLUCZONY**, gdy górna granica E2 < 1,5 (próg efektu zarejestrowany w R1).
Adnotacja H5b-s: E2 serii 1 (eksploracyjna) pokazała, że efekt znika bez słów `sh-` — w tabeli statusów.

## 7. Część F — H0, H11, seria 2 (bez nowych obliczeń statystycznych na tekście)

- **H0:** dla każdej cechy (pierwszy glif = `y`; pierwszy glif ∈ galganty; ostatni glif = `m`) macierz pomyłek
  odczytu ze skanów względem ZL3b (ZL3b jako odniesienie), czułość, precyzja, swoistość, κ Cohena, przedziały
  Cloppera–Pearsona; z `results/scan_check/comparison.json`. Zastrzeżenie w tabeli: 4 folia, odczyt wykonany przez
  model znający hipotezy.
- **H11:** nazwa w tekstach serii 11: „związek słownictwa z sekcją (H11)”; zdanie z R1 „jedyny test semantyczny”
  oznaczam w erracie jako nieprecyzyjne (wynik nie dotyczy znaczenia; ręka i sekcja są nierozdzielne).
- **Seria 2, R5.4:** (a) etykiety: „WYJĄTKOWY” → „przekracza wszystkie badane jednostki odniesienia wg R5.4”,
  „NIEWYJĄTKOWY” → „istnieje co najmniej jedna badana jednostka odniesienia co najmniej tak silna i dodatnia”;
  (b) wrażliwość (opisowo): klasy R5.4 wg R7 przeliczone bez korpusów zbiorczych (tylko pojedyncze rękopisy);
  (c) klasa P4 wg M* (A6); (d) adnotacja P5 (część C).

## 8. Część G — tabela statusów i słownictwo

### G1. Tabela statusów (`results/series11/STATUS_TABLE.md` + `.json`, generowana z JSON)

Wiersze: wszystkie decyzje VMS serii 1 (H0–H12), serii 2 (8 testów VMS, R5.4 REF-LAT i REF-ALL), serii 3 (P4b VMS,
odpowiedź „0 z N”), serii 4 (jednostki z decyzją R8.2), serii 5 (jednostki × warianty TEST), serii 6 (pismo ×
krawędź), oraz wnioski zarejestrowane serii 7–10 (wiersz na każdy punkt „wykryto / nie wykryto” w `decisions.json`
i rozstrzygnięciach części; liczby wyłącznie z JSON).
Kolumny: seria; test; estymata [niepewność, z nazwą metody przedziału]; decyzja pierwotna; reklasyfikacje (R7, R15);
status kalibracji (POTWIERDZONA / NIEROZSTRZYGNIĘTA / LIBERALNA przy α = 0,01 z k/n — dla testów z części B;
DIAGNOSTYCZNA-ZALICZONA / DIAGNOSTYCZNA-NIEZALICZONA z liczbą ziaren — gdzie była tylko MS-50 lub mniej;
BRAK — gdzie kontroli nie było); niezależność danych; **etykieta R15**; dopuszczalny wniosek (jedno zdanie).

**Niezależność danych** (dwie osobne kolumny):
- *model*: „TEST odłożony” (parametry tylko z TRAIN) / „brak podziału” / „nie dotyczy”;
- *projekt*: „ślepy” — test i reguła zapisane przed pierwszym kontaktem z TEST (seria 1: H0, H3–H8, H11, H12; seria 2:
  korpusy dyplomatyczne); „efekt znany przed rejestracją” — H1a–H1c, H2, H6 (R1 §0.1: liczone wcześniej na całym ZL3b;
  replikacja/odporność, nie odkrycie); H10 (prawa opublikowane wcześniej na całym tekście); „TEST znany (projekt
  sekwencyjny)” — wszystkie testy VMS serii 2–11; „nowy podział oglądanego korpusu (analiza odporności)” — seria 9 plan 5.

**Etykiety R15** (rozłączne):
1. **WYKRYTY** — zarejestrowane kryterium efektu i istotności spełnione, kalibracja nie jest LIBERALNA ani
   DIAGNOSTYCZNA-NIEZALICZONA (siła kalibracji w osobnej kolumnie i w zdaniu wniosku);
2. **NIEWYKRYTY** — test wykonany, kalibracja jak w 1, kryterium niespełnione, brak wykluczenia wielkości;
3. **NIESKALIBROWANY** — kalibracja LIBERALNA albo DIAGNOSTYCZNA-NIEZALICZONA (wynik nie jest interpretowany jako
   obecność ani brak efektu);
4. **ZA MAŁO DANYCH** — test nieobliczalny albo interwencja zerowa;
5. **EFEKT ≥ PROGU WYKLUCZONY** — górna granica przedziału poniżej wcześniej zarejestrowanego progu wielkości (H5–H7:
   RR 1,5; seria 6: dolne granice VMS z R10.4); może współwystępować z 2 albo 3 (zapis „2 + 5”);
6. **POZA ZAKRESEM METODY** — metoda zastosowana poza obszarem, w którym jej moc sprawdzono (np. dekoder przy liczbie
   morfów VMS poza kalibracją), albo kalibracja metody niezaliczona i metody nie zastosowano;
7. **NIE DOTYCZY** — warunek wstępny testowanego mechanizmu nie występuje (seria 4: Φ_init < 0,2; seria 5: brak resetu).
Etykieta 7 wykracza poza listę sześciu kategorii przeglądu; dodaję ją, bo „mechanizm nie może działać, bo jego
składnika brak” nie jest ani brakiem wykrycia, ani brakiem danych.

### G2. Słownictwo

`results/series11/TERMINOLOGY_ERRATA.md` — lista miejsc w dokumentach serii 1–10 (plik:wiersz, generowana
wyszukiwaniem) z zastąpieniami z tabeli przeglądu (Priorytet 4) oraz: „przedział” z metody Q → „95% zakres
podpróbkowania” (gdy M* ≠ Q albo M* niedopuszczalna); „VMS nie zachowuje się jak…” (serie 7–8) → „solver/dekoder nie
odzyskał … w skalibrowanych warunkach”; „liczba morfemów” → „liczba morfów segmentacji MDL”. Dokumenty generowane
(`SUMMARY_S*.md`) i rejestracje nie są edytowane; README.md, RESEARCH_LOG.md i CONCLUSIONS_S7–S10 dostają dopisek
z odesłaniem do serii 11 i poprawione sformułowania (w README i RESEARCH_LOG — w miejscu, z adnotacją).

## 9. Przewidywania (przed obliczeniem)

1. Q nie będzie dopuszczalna (pokrycie jednostronne ρ < 0,95 przynajmniej w jednej komórce MAŁY); P albo BC będzie.
2. Reset VMS utrzyma się wg M*; zmieni się co najwyżej kilka decyzji w rękopisach (≤ 3 z 55 „reset”).
3. Przy α = 0,05 większość testów VMS będzie POTWIERDZONA; przy α = 0,01 część NIEROZSTRZYGNIĘTA; H4/P4 i H12a/P5a
   (niezaliczone w MS-50) — NIEROZSTRZYGNIĘTA albo LIBERALNA.
4. H12-N zmieni ΔLL VMS o mniej niż 0,05 bita; H12a/H12b pozostaną z efektem.
5. H5b-s utrzyma p_Holm(E1) < 0,01; H5a, H5b-d/o/q, H6, H7 dostaną „2 + 5” (RR ≥ 1,5 wykluczone).
6. Seria 6: hebrajski — NIESKALIBROWANY dla co najmniej jednej krawędzi; „efekt w skali VMS wykluczony” dla obu pism
   na obu krawędziach.
7. Seria 5: R9.2′ zmieni klasę F002/F281 TEST z NIE LIKWIDUJE na OSŁABIA w co najmniej jednym wariancie.

## 10. Wniosek końcowy projektu po serii 11 (reguła)

Seria 11 nie zawiera próby odczytu. Wniosek końcowy projektu pozostaje **2** („metoda wykrywa strukturę/statystykę,
ale nie daje odczytu”), jeśli co najmniej jeden efekt strukturalny VMS ma po serii 11 etykietę WYKRYTY ze statusem
kalibracji POTWIERDZONA przy α = 0,01; w przeciwnym razie wniosek brzmi **1** („kalibracja nie przeszła”) dla warstwy
strukturalnej. Słowa „złamane”, „odszyfrowane”, „rozwiązane”, „przełom”, „odczyt” nie opisują żadnego wyniku serii 11.

## 11. Etapy, bramka, odtworzenie

`python -m analysis.run_series11 --stage <etap>`:
1. `regress` — A1 i regresja C (musi przejść przed dalszymi etapami; wynik `results/series11/regression.json`);
2. `coverage` — A3–A5 (`coverage.json`, w tym M*); **commit przed etapem `apply`**;
3. `calibrate` — B1, B2, D3(c) (`calibration.json`); **commit przed etapem `apply`**;
4. `apply` — A6, A7, A8, C, D, E, F (`apply.json`); odmawia, gdy `coverage.json` lub `calibration.json` nie są
   zacommitowane albo mają niezacommitowane zmiany;
5. `report` — G (`STATUS_TABLE.*`, `TERMINOLOGY_ERRATA.md`, `SUMMARY_S11.md`, `decisions.json`).
Bramka jak w serii 8–10 (`check_gate`): commit R15 ścisłym przodkiem commitu `analysis/run_series11.py`, prefiks
bajtowy, czysty kod, sumy danych. `PYTHONHASHSEED=0`. Wszystkie obliczenia z cache (`results/series11/cache/`), więc
`tools/reproduce_series11.sh` odtwarza wyniki jednym poleceniem; test zgodności bajtowej JSON po ponownym przebiegu
z cache — `reproduction_check.json`. Pełny zestaw testów (`pytest`) przed oddaniem.

## Odstępstwa

(dopisywane poniżej, z czasem i powodem, przed obliczeniem statystyki, której dotyczą)

**D1 (2026-12-07, przed jakimkolwiek obliczeniem serii 11; wykryte przy pisaniu testów jednostkowych reguły B3).**
Kategorie B3 nakładają się, gdy α < lo i hi ≤ 2α (odsetek alarmów istotnie powyżej α, ale w zarejestrowanej tolerancji
2α). Rozstrzygnięcie: obowiązuje kolejność zapisu (pierwsza pasująca kategoria: POTWIERDZONA, potem LIBERALNA), a każdy
taki przypadek dostaje flagę `rate_significantly_above_alpha` raportowaną w tabeli kalibracji i w tabeli statusów
(dopisek „odsetek istotnie > α”). Powód: tolerancja 2α była zarejestrowana jako akceptowalny poziom błędu; flaga
ujawnia nadwyżkę, zamiast ją ukrywać.
