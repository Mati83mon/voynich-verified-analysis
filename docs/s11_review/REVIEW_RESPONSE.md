# Odpowiedź na przegląd metodologii (Perplexity, 2026-12-07) — co sprawdzono, co poprawiono

> **Dopisek po serii 12 (2026-12-08):** część stwierdzeń tego dokumentu zmieniła status. Przedział N nie przeszedł
> niezależnej walidacji przy heterogeniczności folio, a kryterium resetu C jest nieskalibrowane, więc **reset VMS ma teraz
> etykietę NIESKALIBROWANY**. H1a i H8b mają siłę „nierozstrzygnięta”, a „POTWIERDZONA” zastąpiono siłą wnioskowania na
> dwóch osiach. Obowiązuje [`results/series12/STATUS_TABLE_S12.md`](../../results/series12/STATUS_TABLE_S12.md) i
> [`results/series12/CONCLUSIONS_S12.md`](../../results/series12/CONCLUSIONS_S12.md). Sformułowanie „zależność zeruje
> się” jest wycofane; H12 serii 11 to „krzyżowo dopasowany backoff do wyboru b′ (LOO tokenowe w części pamięciowej)”.

Przegląd: [`PERPLEXITY_REVIEW_2026-12-07.md`](PERPLEXITY_REVIEW_2026-12-07.md) (repozytorium na `24e020a`).
Poprawki wykonano jako **seria 11** z rejestracją [`R15_SERIES11.md`](../../R15_SERIES11.md) zacommitowaną przed kodem
(bramka w git, jak w seriach 8–10). Pierwotne decyzje serii 1–10 zostały w zapisie; obok dopisano reklasyfikację „wg R15”.
Wszystkie liczby poniżej pochodzą z `results/series11/*.json` (generowane: [`SUMMARY_S11.md`](../../results/series11/SUMMARY_S11.md),
[`STATUS_TABLE.md`](../../results/series11/STATUS_TABLE.md)); wnioski: [`CONCLUSIONS_S11.md`](../../results/series11/CONCLUSIONS_S11.md).
Odtworzenie: `bash tools/reproduce_series11.sh` (z cache — minuty; bez cache — kilka godzin na 2 rdzeniach).

**Wynik w jednym zdaniu:** przegląd miał rację w sprawie przedziałów P4b, kalibracji (dwa testy okazały się liberalne),
etykiet serii 4–6, trzech hipotez zerowych i słownictwa; główny wniosek projektu się nie zmienia (wniosek 2: struktura
tak, odczyt nie), ale lista wyników o potwierdzonej kalibracji jest krótsza i dokładniej opisana.

Legenda oceny: **słuszne** — zarzut potwierdzony w danych i naprawiony; **częściowo** — fakt prawdziwy, ale skala lub
interpretacja inna; **otwarte** — słuszne, nie wykonane w serii 11.

---

## Problemy przekrojowe

### 1. TEST odłożony dla modeli, ale nie dla procesu badawczego — **słuszne**
- Tabela statusów ma dwie osobne kolumny: *niezależność — model* (czy parametry pochodzą tylko z TRAIN) i *niezależność —
  projekt* (ślepy / efekt znany przed rejestracją / TEST znany — projekt sekwencyjny / nowy podział oglądanego korpusu).
- H1a–H1c, H2, H6 (R1 §0.1) i H10 (prawa opublikowane) oznaczone „efekt znany przed rejestracją — replikacja/odporność,
  nie odkrycie”; wszystkie testy VMS serii 2–11 — „TEST znany (projekt sekwencyjny)”; seria 9 plan 5 — „nowy podział
  oglądanego korpusu (analiza odporności)”.
- README i RESEARCH_LOG: „niezależna replikacja” zastąpione „analizą odporności”; erraty w `TERMINOLOGY_ERRATA.md`.

### 2. Reguła ≤ 5/50 nie dowodzi kalibracji — **słuszne**
- Zrobione wszystkie pięć punktów: (1) odsetek alarmów z przedziałem Cloppera–Pearsona; (2) z góry ustalony poziom
  (POTWIERDZONA, gdy górna granica CP ≤ 2α; LIBERALNA, gdy dolna > α); (3) 1000 ziaren zamiast 50; (4) nowe rodziny
  ziaren, rozłączne z MS-50, która służyła projektowaniu reguł; (5) oba poziomy, 0,05 i 0,01.
- Wynik (18 testów VMS × NULL-SHUF i BANANA): przy α = 0,05 — 16/18 POTWIERDZONA; przy α = 0,01 — 7 POTWIERDZONA
  (H1a, H1b, H12b, P1-sel, P5b, H8b, P5b-N), 6 NIEROZSTRZYGNIĘTA (H1c, H3/P3 ×4, P2-sel; odsetek 1,2–1,5%),
  5 **LIBERALNA**: H4 = P4 (NULL-SHUF 171/1000 przy 0,05; 44/1000 przy 0,01), H12a = P5a (80/1000; 25/1000) i P5a-N
  (po poprawce H12-N: 81/1000; 26/1000). Te dwa testy mają teraz etykietę NIESKALIBROWANY.
- MS-50 zostaje w zapisie jako kontrola diagnostyczna (status „DIAGNOSTYCZNA” w tabeli tam, gdzie nie ma 1000 ziaren).
- Moc reguły MS-50 (wyliczona): P(≥ 6/50 | rzeczywisty odsetek 0,10) = 0,384.

### 3. Kwantyle połówek ≠ 95% przedział — **słuszne (najważniejsza poprawka)**
- Fakt potwierdzony: w 30 z 480 zapisanych wyników Δ leży poniżej własnego przedziału, w 37 ρ powyżej; Dante
  Δ = 0,1813 [0,212; 0,260], Runtingerbuch Δ = 0,548 [0,590; 0,856].
- Symulacja pokrycia na danych o znanej zależności (słownik i macierz skojarzeń glifów z VMS TRAIN, struktura wierszy
  VMS TEST; 4 scenariusze × 2 rozmiary × 2 linie bazowe; 1000/500 powtórzeń; prawda z 10 dużych próbek). Pokrycie
  sprawdzone osobno dla Δ, adj_w, adj_a i ρ, w tym jednostronnie dla granic używanych w decyzji.
- Metoda zarejestrowana (Q) **niedopuszczalna** (najmniejsze pokrycie jednostronne 0,926). Dopuszczalne: P (0,952),
  N (0,954), BC (0,951); wybrana wg reguły zapisanej przed obliczeniem: **N** (θ̂ ± 1,96·sd replik).
- Skutek: 598 wyników przeliczonych; decyzji „reset” 73 → 70 (zmiany: zielnik A VMS na TRAIN w serii 4 i jeden wariant
  usuwania w Algorismus w serii 5). Reset VMS zostaje: Δ = 0,180 [0,147; 0,212], górna granica ρ 0,009.
- Twierdzenie z R4 („przedział konserwatywny”) oznaczone jako błędne (zakres Q nie jest wycentrowany na estymacie).
- „Nie opierać mocnego werdyktu na górnej granicy ρ” — dodane kryterium bez ilorazu (3′): górna granica adj_a < 0,5 ×
  dolna granica adj_w; 4 z 70 decyzji „reset” zależą od ilorazu.
- Detektor jako całość: bez resetu fałszywe „reset” 0,000–0,012; z pełnym resetem 1,000 (duży tekst) / 0,879 (mały
  rękopis); **przy częściowym resecie** (ρ prawdziwe 0,286) kryterium daje „reset” w 99,8% dużych tekstów — kryterium
  znaczy „poniżej połowy zależności w wierszu”, nie „zero”. Opis wyników zmieniony odpowiednio.

### 4. Różne tasowania — różne pytania — **słuszne, z nowym wynikiem**
- Trzy wielkości mają osobne nazwy i są raportowane obok siebie: MI surowa; nadwyżka nad niezależnością przy
  zachowanych marginesach; nadwyżka nad tasowaniem w wierszu.
- Względem marginesów zależność przez granicę: VMS −0,009 bita (p = 0,92), Algorismus 0,030 (p = 0,20); ale
  Runtingerbuch 0,172 i Landregister Sorau 0,318 (p = 0,0005), Dante 0,016 (p = 0,002). Względem tasowania wszystkie
  pięć ≤ 0. „Reset” dwóch rejestrów niemieckich jest więc w części efektem linii bazowej z tasowania; „pierwszy glif
  następnego wiersza niezależny od ostatniego glifu poprzedniego (przy marginesach)” zachodzi w VMS i w Algorismus.

---

## Seria 1

- **H0 — słuszne.** Macierze pomyłek (ZL3b jako odniesienie): `y` TP 19 / FP 0 / FN 0 (κ = 1,000); galgant 32 / 1 / 0
  (κ = 0,979); końcowe `m` 20 / 2 / 3 (czułość 0,870, precyzja 0,909, κ = 0,862). W tabeli: „to nie jest walidacja całej
  transliteracji (4 folia, odczyt przez model znający hipotezy)”. **Otwarte:** walidacja przez człowieka na większej próbie.
- **H5–H7 — słuszne co do metody, wynik odporny.** Permutacja w obrębie folio (10 000), bootstrap RR po foliach (2 000),
  analiza na typach. H5b-s: p warstwowe 1,0·10⁻⁴, p_Holm 0,0011 → nadal wykryty (zastrzeżenie: znika bez słów `sh-`).
  H5a, H5b-d, H5b-o, H5b-q, H6, H7: górna granica RR 0,972–1,175 < 1,5 → **efekt o zarejestrowanej wielkości wykluczony**
  (nowa etykieta zamiast samego „negatywny”). Zastrzeżenie: na poziomie typów (każdy typ raz) H5b-d, H5b-o, H5b-q mają RR 1,7–2,5 (p < 0,001) — wykluczenie dotyczy wystąpień (tokenów), a wynik na typach (opisowy, E3) pokazuje, że rzadkie typy krawędzi częściej są „słowem wnętrza z dopisanym glifem”; to nowy, niezarejestrowany trop.
- **H11 — słuszne.** Nazwa: „związek słownictwa z sekcją”; wniosek: „nie dotyczy znaczenia; ręka i sekcja nierozdzielne”.
- **H12 — słuszne co do konstrukcji, wpływ zerowy na VMS.** Zagnieżdżone LOO blokowane po foliach (10 bloków): b′
  identyczne (2048 / 4096), ΔLL VMS bez zmian (0,364 / 0,256). W 208 przebiegach jednostek serii 2 b′ zmieniło się w 6
  (największa zmiana ΔLL 0,063). Wniosek przeformułowany: „przewaga predykcyjna modelu z regułą krawędzi, nie
  identyfikacja historycznej operacji”. H12a jest NIESKALIBROWANY (pkt 2), H12b — WYKRYTY z potwierdzoną kalibracją.

## Seria 2 — **słuszne**
- Etykiety R5.4: „wyjątkowy” → „przekracza wszystkie badane jednostki odniesienia wg R5.4”; „niewyjątkowy” → „istnieje
  badana jednostka co najmniej tak silna”; zawsze „na tle badanego zbioru”, nie „średniowiecza”.
- Wrażliwość bez korpusów zbiorczych (tylko pojedyncze rękopisy): REF-LAT bez zmian kierunku (P3-first i P5a przekraczają
  wszystkie 16 rękopisów); REF-ALL (92 rękopisy): 5 z 6 testów ma odpowiednik, P5a przekracza wszystkie.
- P5a: ranking estymaty („przekracza”) oddzielony od potwierdzenia efektu — test P5a jest NIESKALIBROWANY (pkt 2).
- P4 w R5.4: nierozstrzygnięte, bo P4b nie przechodzi kalibracji na `LAT-DIPL` (p_Δ pod BANANA 77/1000 przy 0,01).
- **Otwarte:** formalne uwzględnienie zależności między siedmioma miarami (łączny profil pozostaje eksploracyjny).

## Seria 3 — **słuszne**
- Przedziały i kalibracja: pkt 2–3. Ważność P4b na 1000 ziarnach: VMS — p_Δ < 0,01 w 5/1000 (tasowanie) i 11/1000
  (BANANA), fałszywe „reset” 0/1000 → POTWIERDZONA; `LAT-DIPL` — fałszywe „reset” 0/1000, ale p_Δ liberalne.
- „0 z N”: wg N resety 3 z 96 (F002, F007, F281), po Holmie przy B = 20 000 nadal 3 → „nie utrzymuje się”.
- Zastrzeżenie z przeglądu („B = 20 000 nie zamienia analizy w potwierdzającą”) przyjęte — w tabeli niezależność:
  „TEST znany”.

## Seria 4 — **słuszne, z jedną korektą faktu**
- Korekta: 93 z 96 etykiet nie wynikało z „braku danych”, tylko z warunku Φ_init < 0,2 (formuł za mało, by mechanizm mógł
  działać; 90. percentyl Φ_init = 0,035). Mimo to etykieta była zła — teraz: **NIE DOTYCZY** (104 analizy, m.in. VMS,
  Algorismus, receptury), **NIE POTWIERDZONO** (4: Runtingerbuch i Landregister, TEST i TRAIN), NIEOCENIANY (0).
- Dopisane: analiza obserwacyjna (formułowość nie jest losowo przydzielona); bez testu równoważności — żadna jednostka
  nie ma etykiety „mechanizm wykluczony”.

## Seria 5 — **słuszne**
- Warunek na ρ zastąpiony warunkiem bez ilorazu (Δ i adj_w poniżej 5. percentyla kontroli): rejestry przechodzą z
  „NIE LIKWIDUJE” na **„OSŁABIA”** (Runtingerbuch C1, C2 TEST i TRAIN; Landregister C2 TEST, C1 i C2 TRAIN); reset nie
  znika w żadnym wariancie; R9.4 bez zmian: NIEPOTWIERDZONA. Opis: „zwroty osłabiają, ale nie wyjaśniają resetu”.
- VMS: 0% usuniętych par → ZA MAŁO DANYCH (to nie jest test hipotezy zwrotów w VMS).
- **Otwarte:** kontrola losowego usuwania dopasowana także do długości, położenia i glifów brzegowych.

## Seria 6 — **słuszne**
- Kontrast parowany D = ΔLL_A − ΔLL_Z na tych samych tokenach krawędzi (bootstrap po stronach) — dodany.
- Kontrole P5 na 1000 ziarnach: hebrajski P5a i P5b oraz arabski P5b liberalne (np. HEB-L P5a NULL-SHUF 245/1000 przy
  0,01) → **NIESKALIBROWANY** zamiast „BRAK EFEKTU”; arabski P5a skalibrowany, D = −0,003 [−0,009; 0,003] → NIEWYKRYTY.
- We wszystkich czterech: **efekt w skali VMS wykluczony** (górna granica ΔLL_A 0,003–0,028 wobec progów 0,300 / 0,188
  zarejestrowanych w R10.4) — to można powiedzieć niezależnie od kalibracji p.
- Zakres wniosku zawężony: „standardowe formy pozycyjne w badanych reprezentacjach (hebrajskie formy końcowe; arabskie
  formy z reguł łączenia Unicode)”, nie „alografia jako taka”.

## Seria 7 — **słuszne**
- 10 ziaren kontroli → kalibracja „diagnostyczna” w tabeli. Efekt „kolejności sąsiadów” (dep) zostaje po tasowaniu
  (10/10) → NIESKALIBROWANY z wnioskiem „przewaga modelu nie dowodzi roli przejść”. Solver: „nie odzyskał podstawienia
  w 11 skalibrowanych parach” zamiast „VMS nie zachowuje się jak…”; generatory: wniosek dotyczy badanych implementacji.

## Seria 8 — **słuszne**
- Dekoder VD: etykieta **POZA ZAKRESEM METODY** (liczba morfów segmentacji MDL VMS ok. 1450–1510 wobec ≤ ok. 605
  w kalibracji; NAI-L nieodzyskany) — „brak odzysku, nie dowód przeciw rodzinie szyfrów”.
- H-K1: wniosek zawężony do powtarzalności etykiet przy znakach; „morfemy” → „morfy segmentacji MDL”.

## Seria 9 — **słuszne**
- m5 (LAT-D): POZA ZAKRESEM METODY; plan 5: „analiza odporności na jednej składce TEST”, z adnotacją, że dodatni H4 nie
  usuwa problemu kalibracji H4 (H4 jest LIBERALNY na 1000 ziarnach).

## Seria 10 — **słuszne**
- Wniosek: „negatywny wynik tego symulatora (bez mechanizmu wiersza)”; tolerancja 10⁻¹² opisana jako tolerancja
  zmiennoprzecinkowa. **Otwarte:** kalibracja całej reguły 13/16 z wyborem konfiguracji.

---

## Priorytety przeglądu

| priorytet | stan |
|---|---|
| 1. Jedna tabela statusów z osobnymi kolumnami i etykietami | **zrobione** — `STATUS_TABLE.md` (67 wierszy, 7 etykiet; etykieta „NIE DOTYCZY” dodana do sześciu z przeglądu) |
| 2. Wnioskowanie o resecie: hipotezy zerowe, pokrycie, rola ρ, detektor, liczba permutacji | **zrobione** (pkt 3–4; liczba permutacji: Holm na B = 20 000) |
| 3. Kalibracja pełnych procedur solverów i generatorów | **otwarte** — nie wykonane w serii 11 |
| 4. Korekta języka wniosków | **zrobione** — erraty (113 miejsc), README, RESEARCH_LOG, dopiski w CONCLUSIONS_S7–S10 |

## Błędy implementacji w serii 11 (jawnie)

I1 porównanie regresji flagowało pola nieobecne w zapisie (bez wpływu); I2 restart kontenera w trakcie kalibracji
(wznowione z cache); I3 przyspieszenie obliczeń H12 z weryfikacją identyczności bitowej; I4 jednostka bez decyzji R9
w etapie zastosowania. Szczegóły: `negative_results/IMPLEMENTATION_ERRORS_S11.md`. Odstępstwo od rejestracji: D1
(nakładanie się kategorii statusu kalibracji, rozstrzygnięte przed obliczeniami).
