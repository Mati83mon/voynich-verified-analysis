# Odpowiedź na drugi przegląd (Perplexity, 2026-12-07) — co sprawdzono, co poprawiono

> **Dopisek po serii 13 (2026-12-09):** obowiązuje [`results/series13/STATUS_TABLE_S13.md`](../../results/series13/STATUS_TABLE_S13.md)
> i [`results/series13/CONCLUSIONS_S13.md`](../../results/series13/CONCLUSIONS_S13.md). Przy 5000 ziarnach H1a i H8b mają
> siłę „zwalidowana”. Efekty krawędzi wiersza przetrwały podział po bifoliach. Przyczyną niepowodzenia metody N są
> rozkłady pozycyjne (obciążenie C) i efekt folio (wariancja w małych tekstach); rodzina pokrycia RR jest tylko
> częściowo zwalidowana.

Przegląd: [`PERPLEXITY_REVIEW2_2026-12-07.md`](PERPLEXITY_REVIEW2_2026-12-07.md) (repozytorium na `a51ddd9`).
Poprawki wykonano jako **seria 12**. Rejestracja [`R16_SERIES12.md`](../../R16_SERIES12.md) została zacommitowana przed kodem
(`5275bd2` → kod `bce4f4e`). Odstępstwa D1 i D2 dopisano przed wynikami, których dotyczą. Liczby pochodzą z
`results/series12/*.json` (generowane: [`SUMMARY_S12.md`](../../results/series12/SUMMARY_S12.md),
[`STATUS_TABLE_S12.md`](../../results/series12/STATUS_TABLE_S12.md)). Wnioski:
[`CONCLUSIONS_S12.md`](../../results/series12/CONCLUSIONS_S12.md). Odtworzenie: `bash tools/reproduce_series12.sh`
(z cache — minuty; bez cache — ok. 12 h na 2 rdzeniach). Pełne odtworzenie z cache jest bajtowo identyczne
(`results/series12/reproduction_check.json`).

**Wynik w jednym zdaniu:** przegląd miał rację, że przedziały P4b nie są ogólnie skalibrowane. Niezależna walidacja
zamrożonej metody N na generatorach z heterogenicznością folio jej nie zaliczyła, a kryterium C też nie jest skalibrowane.
Dlatego „reset” VMS ma teraz etykietę NIESKALIBROWANY. Wniosek projektu nadal brzmi **2** (struktura tak, odczyt nie), ale
opiera się wyłącznie na efektach krawędzi i pozycji w wierszu (7 różnych analiz), nie na resecie.

Legenda: **słuszne** — zarzut potwierdzony i naprawiony; **częściowo** — fakt prawdziwy, skala lub interpretacja inna;
**otwarte** — słuszne, nie wykonane w serii 12 (z powodem).

---

## 2. Symulacja pokrycia i wybór N

### 2.3. Wybór metody i walidacja na tych samych symulacjach — **słuszne**
N zamrożono w serii 11 i sprawdzono na **nowych ziarnach** (`S12-VAL|…`), w 42 komórkach × 1000 powtórzeń, z błędem Monte
Carlo i przedziałami CP dla pokrycia. Trzy rodziny generatorów: HOM (jak w serii 11), **HET** (modele Currier A/B,
losowy efekt folio exp(N(0; 0,35²))), **MASK** (HET + 12 wplecionych zwrotów i usuwanie C2). Wynik: HOM — CZĘŚCIOWO
ZWALIDOWANE; **HET — NIEZWALIDOWANE** (15/22 granic z przekroczoną tolerancją; górna granica C 0,86–0,91); **MASK —
NIEZWALIDOWANE** (6/8).

### 2.4. Próg pokrycia bez niepewności — **słuszne**
Każde pokrycie ma przedział CP i błąd MC. Reguła B6: tolerancja SPEŁNIONA, gdy CP lo ≥ 0,95; PRZEKROCZONA, gdy CP hi < 0,95;
nominalne niedopokrycie, gdy CP hi < 0,975.

### 2.5. „Prawda” przybliżona — **słuszne**
Prawda liczona z 20 dużych prób (B = 200), z SE. Każdą decyzję pokrycia powtórzono z prawdą przesuniętą o ±2 SE. W HOM 8
granic zmienia przy tym status, co jest jednym z powodów „częściowo”. Sformułowanie w dokumentach: „parametry generatora
znane; docelowe wielkości P4b przybliżone dużymi próbami”.

### 2.6. Symulacja zbyt jednorodna — **słuszne, i to rozstrzygające**
Dodano generator HET i MASK, patrz 2.3. To właśnie heterogeniczność folio obala walidację N. Diagnoza eksploracyjna:
estymata C jest obciążona w dół, a przy małych tekstach przedział nie oddaje zmienności między foliami.

### 2.7. Sam „reset” — **słuszne**
Iloraz ρ zastąpiono kryterium **C = adj_a − 0,5·adj_w** (górna granica N < 0, R16 C), z kalibracją przy prawdziwym
ρ ≥ 0,5 w scenariuszach granicznych ρ ∈ {0,45; 0,50; 0,55; 0,65; 0,80}, strojonych bisekcją przed walidacją. W HOM
kryterium C działa, w HET daje 10,9–14,2% fałszywych resetów przy ρ ≈ 0,49 → **nieskalibrowane**. VMS: C = −0,101
[−0,126; −0,076] → etykieta NIESKALIBROWANY (D1). Sformułowanie „zależność zeruje się” usunięto. Dopuszczalne jest tylko
„nadwyżka przez granicę mniejsza niż połowa nadwyżki w wierszu — wynik nieskalibrowany”.

## 3. Clopper–Pearson i D1

### 3.2–3.3. Znaczenie kategorii — **słuszne**
Kategorie B3 serii 11 („POTWIERDZONA/LIBERALNA”) zastąpiono **dwiema osiami** (R16 A1): nominalna (CP lo > α → nadwyżka nad
α wykryta) i tolerancji 2α (CP hi ≤ 2α → spełniona). Z nich wynika **siła wnioskowania**: ZWALIDOWANA W BADANYCH
KONTROLACH / OGRANICZONA / NIEROZSTRZYGNIĘTA / NIEWYSTARCZAJĄCA. Obliczenia CP są bez zmian: regresja zgodna dla
wszystkich liczników serii 11.

### 3.4. Kalibracja nie odtwarza procedury końcowej — **słuszne**
Kalibracja z **budżetem produkcyjnym** (te same n permutacji i bootstrapu co wynik VMS, 1000 NULL-SHUF i 1000 BANANA).
Skutki: H1c, H3/P3, P2-sel → ZWALIDOWANA; **H1a i H8b → NIEROZSTRZYGNIĘTA** (12/1000 i 13/1000 przy α = 0,01). P4b na
LAT-DIPL przy B = 400: p_Δ pod BANANA nadal liberalne (68/1000).

## 4. Etykiety

- **4.1 „zeruje się”** — słuszne; usunięte (patrz 2.7).
- **4.2 „formuł za mało, by mechanizm mógł działać”** — słuszne; seria 4: „NIE SPEŁNIONO WARUNKU WSTĘPNEGO (Φ_init < 0,2)”.
  Φ_init = 0 oznacza brak formuł wykrytych przy przyjętych progach i tokenizacji, nie brak wszelkiej formułowości.
- **4.3 „EFEKT ≥ PROGU WYKLUCZONY”** — słuszne; zastąpione przez „GÓRNA GRANICA PONIŻEJ PROGU” z dopiskiem o pokryciu
  (R16 E). RR (H5–H7): pokrycie górnej granicy **zwalidowane w badanej rodzinie** (fałszywe wykluczenie przy RR = 1,5:
  30/1000 i 36/1000). ΔLL (seria 6): **częściowo** → „pokrycie niezwalidowane”. W serii 6 próg R10.4 opisano jako ustaloną
  liczbę (dolna granica wyniku VMS, którego test P5a jest nieskalibrowany), nie jako potwierdzoną skalę efektu.
  Scenariusz RR = 2,0 okazał się niewykonalny — błąd rejestracji, D2 i I1.
- **4.4 „WYKRYTY” przy nierozstrzygniętej kalibracji** — słuszne; tabela S12 ma osobne kolumny „kryterium efektu” i „siła
  wnioskowania”. WYKRYTY tylko przy sile ZWALIDOWANA (albo z dopiskiem „diagnostycznie” / „bez kontroli kalibracyjnej”).
  W pozostałych przypadkach etykieta brzmi „KRYTERIUM SPEŁNIONE, KALIBRACJA NIEROZSTRZYGNIĘTA”.
- **4.5 F281-C1 „Nic nie usunięto”** — słuszne; teraz „interwencja poniżej progu informatywności (< 1% par)” (usunięto
  0,9%). **„Siedem wyników”** — słuszne; raport podaje osobno wiersze i **różne analizy**: 19 wierszy WYKRYTY (z
  dopiskami) = 16 analiz; z siłą ZWALIDOWANA 10 wierszy = **7 analiz** (H12b ≡ P5b, H3 ≡ P3 liczone raz).

## 5. Implementacja

### 5.1. H12 to nie pełne blokowe CV — **słuszne**
Seria 11 nazywa się teraz „krzyżowo dopasowany backoff do wyboru b′ (LOO tokenowe w części pamięciowej)”. Seria 12 dodaje
**pełne blokowe CV** (`analysis/s12_cv_h12.py`): w każdym bloku od nowa P_I, θ_I, θ_E, c_E, N_E z danych spoza bloku; b i
b′ wybierane przez log-wiarygodność bloku odłożonego. W VMS wybór b i b′ się nie zmienił (ΔLL F 0,364, L 0,256 bez
zmian). P5a/H12a nadal NIESKALIBROWANY (NULL-SHUF 31/1000), P5b/H12b ZWALIDOWANA.

### 5.2. Identyfikatory w kontrastach parowanych — **częściowo**
Sprawdzono: 0 duplikatów, n_par = n_A = n_Z we wszystkich kontrastach. Dodano asercję unikatowości (R16 A4), która
przerywa obliczenia przy duplikacie. Kontrast D ma też **p randomizacyjne** (zamiana znaków na poziomie strony, 10 000)
z bezpośrednią kalibracją na 1000 ziarnach: ARA skalibrowany, **HEB nie** (98/1000 i 26/1000) → HEB NIESKALIBROWANY.

## 6. Tabela „co pozostało”

| zadanie | stan po serii 12 |
|---|---|
| niezależna walidacja N | **wykonana** — wynik negatywny dla HET/MASK |
| scenariusze graniczne resetu, heterogeniczne folia | **wykonane** (ρ 0,45–0,80; HET) |
| pokrycie po maskowaniu/usuwaniu zwrotów | **wykonane** (MASK, usuwanie C2) — niezwalidowane |
| pokrycie ΔLL i RR | **wykonane** — RR zwalidowane, ΔLL częściowo |
| kontrole usuwania dopasowane do długości, pozycji, glifów | **wykonane** (NC-M); swoistość 3/3, ale duży niedobór par (0,13–0,46) |
| pełna kalibracja solverów 7–9 | otwarte (wiele dni obliczeń) |
| reguła 13/16 z selekcją 48 konfiguracji | otwarte (wiele dni) |
| łączny profil siedmiu miar | otwarte (wymaga nowych, odłożonych rękopisów) |
| ludzka walidacja H0 | otwarte (dwóch niezależnych czytelników — poza sesją) |
| testy równoważności | otwarte (brak uzasadnionego minimalnego istotnego wkładu) |

## Nowe ograniczenie wykryte w trakcie serii 12 (nie z przeglądu)

Podział TRAIN/TEST rozdziela strony jednej karty: recto i verso 46 z 99 kart leżą w różnych częściach. Opis:
`negative_results/IMPLEMENTATION_ERRORS_S12.md` (I4). Proponowane sprawdzenie (podział po kartach i bifoliach, hipoteza
singulionów Layfield–Davis z kontrolą ręki i rozkładem zerowym z tekstów o znanej kolejności):
[`docs/s13_proposal/R17_DRAFT.md`](../s13_proposal/R17_DRAFT.md).

## Trzy deklaracje, których przegląd nie akceptował

- „przedziały P4b są ogólnie skalibrowane” — **wycofana**: N jest niezwalidowane w HET/MASK.
- „POTWIERDZONA = kalibracja przy α” — **wycofana**: zastąpiona osiami i siłą wnioskowania.
- „wykazano wyzerowanie zależności” — **wycofana**: reset VMS ma etykietę NIESKALIBROWANY.
