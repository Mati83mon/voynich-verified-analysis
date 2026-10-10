# R13_SERIES9 — pre-rejestracja serii 9 (rejestracja R13): audyt modeli języka i plany 1, 5, 3

**Chronologia.** Ten plik i `PLAN_S9.md` są commitowane **przed** napisaniem kodu serii 9 i przed jakimkolwiek
obliczeniem serii 9. Append-only: zmiany tylko jako „Odchylenie D1, D2…” na końcu, z datą i informacją, czy powstały
przed czy po obejrzeniu wyników, których dotyczą. Analizy post hoc — „ES9-n”, nie zmieniają decyzji.

**Kolejność faz (wiążąca):** Faza 0.5 (audyt modeli języka, §A) → commit wyników → plany 1 (§B), 5 (§C), 3 (§D).
Żadna kalibracja planów 1, 3, 5 nie startuje przed zacommitowaniem wyników Fazy 0.5.

**Bramka.** `python -m analysis.run_series9` odmawia pracy, gdy commit wprowadzający ten plik nie jest przodkiem (różnym)
commitu dodającego `analysis/run_series9.py`, tekst rejestracji z tego commitu nie jest prefiksem obecnego pliku, kod ma
niezacommitowane zmiany albo skróty `data/SHA256SUMS` się nie zgadzają; etapy planów odmawiają pracy, gdy wyniki Fazy 0.5
(`results/series9/lm_audit.json`) nie są zacommitowane. Odtworzenie: `python -m analysis.run_series9 --all`.

**Wspólne reguły (jak R11–R12):** VMS tylko ZL3b (główna) i IT2a (replikacja); podział TRAIN/TEST z
`data/split/folio_split.json` (poza §C); nic nie jest dopasowywane na TEST; każda metoda trafia na VMS dopiero po
zaliczonej kalibracji; miary porównywane z maksimum przebiegów zerowych, nie z zerem. Zakazane wejścia: repozytorium
`voynich-morphemic-decryption`, Vision API, słowniki YSHEDY.

## 0. Co wiedziałem przed rejestracją

Wyniki serii 1–8 (m.in. R12: VD skalibrowany dla LAT, ITA, ARA; VMS G_TEST < 0 w 30/30; NAI-L nieodzyskany; DEU 0/10,
HEB 3/5; VMS ≈ 1450–1510 morfów MDL; H-K1 odrzucona; H-K2 0/20). Strukturalnie (bez statystyk testowych) sprawdziłem
spis rękopisów łacińskich i włoskich korpusu dyplomatycznego (liczby tokenów, wieki, gatunki) — §A.1. Nie liczyłem żadnej
entropii, okresowości, podziału po składkach ani segmentacji w ramach serii 9.

---

## A. Faza 0.5 — audyt domeny modeli języka (obowiązkowy)

### A.1 Modele i teksty odłożone (całe rękopisy; nic z VMS)

Normalizacja i alfabety jak R12 §1 (łacina: `words_of` R11, potem `clean_line` Naibbe; tekst bez spacji, kawałki po
90 liter, Kneser–Ney D = 0,75, rząd 4). Korpus średniowieczny = `data/controls/diplomatic/lines.tsv` (transkrypcje
dyplomatyczne: skróty **nierozwinięte**, znaki skrótu usuwane przez normalizację). **Wersji z rozwiązanymi skrótami
w repozytorium nie ma — ten wariant audytu jest niewykonalny bez nowego źródła i nie jest w serii 9 wykonywany.**

**Łacina** (identyfikatory rękopisów jak w `manuscripts.csv`):
- odłożone **HM** (scholastyczna/medyczna, XIV–XV w.): `lat-phil-cpp-10a135`, `lat-bis-193`, `lat-vat-pal-lat-373`,
  `lat-biu-sante-5119`;
- odłożone **HU** (łacina literacka/gramatyczna w kopiach XV w. — najbliższe dostępne „humanistycznej”; prozy humanistów
  w korpusie nie ma): `lat-laur-53-08`, `lat-laur-53-09`, `lat-lisboa-bn-il-134`;
- **LAT-P** — model serii 8 (Pliniusz NH XVI);
- **LAT-D** — wszystkie pozostałe rękopisy łacińskie korpusu dyplomatycznego (bez HM, HU);
- **LAT-DM** — podzbiór LAT-D: `med = 1` albo gatunek `Medic.` lub `Schol.` (medyczno-naukowy).
**Włoski:** odłożone **IM**: `ita-bodl-canon-ital-260`, `ita-rouen-leber-1158`; **ITA-V** — model serii 8 (Inferno +
Purgatorio); **ITA-D** — pozostałe 6 rękopisów włoskich.
**Niemiecki:** **DEU-0** — model serii 8 (rękopisy parzyste); **DEU-0-15** — rękopisy parzyste z `century = 15`;
odłożone **DM15** — rękopisy nieparzyste z `century = 15`. Gdy DEU-0-15 ma < 50 000 liter albo DM15 < 20 000 liter —
wariant niewykonany (zapisane w wyniku).
**Hebrajski, arabski:** drugiego korpusu nie ma (BiblIA, RASAM) — audyt ogranicza się do (m1)–(m2) modeli serii 8 na
tekstach jawnych TEST; brak alternatywnego modelu zapisuję wprost.

### A.2 Pomiary

- **(m1)** entropia krzyżowa H [bit/literę] = −log₂ P_LM / N (strumień jak w G, R12 §3.4) każdego modelu na: odłożonych
  rękopisach swojego języka (HM, HU / IM / DM15) i na tekście jawnym TEST kalibracji R12 (LAT: Gesta + Apicius = **GA**;
  ITA: Paradiso; DEU: rękopisy nieparzyste; HEB, ARA: rękopisy parzyste).
- **(m2)** G prawdy (R12 §3.4) na tych samych tekstach.
- **(m3)** odzysk dekoderem VD (R12 §3.3 bez zmian): szyfry K4 i K5 ziarno 1 tekstów jawnych **GA, HM, HU** dekodowane
  modelami LAT-P, LAT-D, LAT-DM (18 przebiegów); dla HM i HU tekst odłożonych rękopisów (posortowanych po identyfikatorze)
  szyfrowany jednym strumieniem, TRAIN = pierwsze 19 136 tokenów szyfrogramu, TEST = następne min(15 690, reszta);
  gdy TEST < 5000 tokenów — nieliczone. Klucze/ziarna: `R13|A|K4|<T>|1`, `R13|A|K5|key|<T>|1`, `R13|A|K5|enc|<T>|1|…`
  (dla GA: szyfry R12 ziarno 1 bez zmian). Dla ITA: K4/K5 ziarno 1 (szyfry R12) z ITA-V i ITA-D; dla DEU: z DEU-0 i
  DEU-0-15 (o ile zbudowany). Raport: który tekst jawny (GA / HM / HU) dekoder odzyskuje najgorzej przy każdym modelu.
- **(m4)** pełna kalibracja R12 §3.5 dla **każdego nowego modelu łaciny** (LAT-D, LAT-DM): te same szyfry kalibracyjne co
  w R12 (K4, K5 × ziarna 1–5 na GA), te same przebiegi zerowe (BANANA-V 1–3, NAT, WL-K5-{ITA, DEU, HEB, ARA},
  WL-K4-{ITA, DEU}, SCR-K5, SCR-K4 — SCR z liter korpusu danego modelu), opisowo NAI-R/NAI-L; kryteria (a), (b), τ_M bez
  zmian. Ziarna dekodera: etykiety `R13|A|<model>|…`.
- **(m5)** VMS (R12 §3.6, V1–V5, ZL3b i IT2a × 5 ziaren) dla każdego nowego modelu łaciny, który zaliczył (m4).

### A.3 Reguły zapisane przed pomiarem

1. **Czy zmiana modelu może zmienić wniosek 2?** Tak, ale tylko w stronę wniosku 3: gdy któryś model łaciny da na VMS
   kandydata spełniającego V1–V7. Wniosek 1 jest niemożliwy (kalibracje ITA i ARA z R12 pozostają). Dlatego (m4)–(m5)
   wykonuję dla **wszystkich** nowych modeli łaciny, niezależnie od (m1)–(m3); pozostałe języki — tylko (m1)–(m3).
2. **Wybór modelu do VMS:** wszystkie modele łaciny, które zaliczyły kalibrację, idą na VMS i są raportowane łącznie.
   **Strażnik wielokrotności:** kandydatem może być model, który spełnia V1–V7 **i** którego mediana G_TEST VMS (ZL3b)
   przekracza maksimum G_TEST przebiegów zerowych **wszystkich** modeli łaciny (LAT-P z R12 i nowych). Nie wybieram modelu
   po wyniku na VMS. V6 (H-K3) — jak R12 §4.4, liczone tylko przy spełnionych V1–V5.
3. **Zależność wniosków serii 7–8 od modelu:** raportuję w CONCLUSIONS_S9 jawną sekcję: które wnioski R11/R12 używały
   modelu, którego dotyczy audyt, i czy wyniki (m1)–(m5) mogą je zmienić.

### A.4 Prognozy (A)

- (m1) LAT-D i LAT-DM mają niższą H niż LAT-P na HM i HU (o ≥ 0,2 bit/literę); na GA LAT-D niższą lub równą LAT-P.
- (m3) dla każdego modelu najgorzej odzyskiwany jest HM (skróty, słownictwo specjalistyczne).
- (m4) LAT-D zalicza kalibrację; LAT-DM — niepewne (mały korpus).
- (m5) V1 niespełnione dla każdego nowego modelu; wniosek 2 bez zmian.
- ITA: ITA-D niższa H na IM, ITA-V niższa na Paradiso. DEU-0-15: różnice H < 0,1 bit/literę.

---

## B. Plan 1 — szyfr polialfabetyczny (okresowość glifów)

### B.1 Hipoteza i statystyki

H-P: „strumień glifów VMS jest szyfrem polialfabetycznym o okresie p ≤ 30 — z kluczem ciągłym (Vigenère, Alberti
z regularnym obrotem) albo resetowanym na początku wiersza”. Strumień: tokeny bez separatorów, tokeny `UNK` pominięte;
wariant **C** (ciągły) — pozycja liczona w obrębie akapitu; wariant **W** (wiersz) — pozycja liczona od początku wiersza.
Jednostki U1 i U2. Dla okresu p: kolumny = pozycja mod p; IC_col(p) = Σ_c (n_c / N) · IC(kolumna c),
IC(x) = Σ_g f_g(f_g − 1) / (n(n − 1)); R(p) = IC_col(p) / IC_col(1); **D = max_{p = 2…30} R(p)**.
**Zero:** wariant C — słowa tasowane w obrębie wierszy; wariant W — słowa tasowane w obrębie wierszy z pierwszym
i ostatnim tokenem na miejscu (zachowuje efekty krawędzi wiersza VMS); 200 replik (`R13|P1|null|<tekst>|<U>|<wariant>|r`);
p = (1 + #{D_null ≥ D}) / 201. Opisowo: R(p) dla wszystkich p, IC znormalizowane F = IC_col(1) · A (A = liczba różnych
jednostek), odstępy powtórzeń 4-gramów (Kasiski), stosunek typów do tokenów i udział 20 najczęstszych typów.

### B.2 Kalibracja (przed VMS)

Teksty: tekst jawny TEST kalibracji R12 dla LAT, ITA, DEU, HEB, ARA (pierwsze 15 690 słów lub całość), pocięty na wiersze
według rozkładu długości wierszy VMS TEST (jak `reline` serii 1), litery → symbole (każda litera jeden symbol, U1).
Szyfry (20 replik każdy, klucze `R13|P1|<szyfr>|<ℓ>|r`): **C-MONO** (K1, kontrola ujemna); **C-VIG-p**, p ∈ {3, 7, 13, 26}
(przesunięcie o literę klucza, klucz biegnie przez spacje i wiersze); **C-ALB-n**, n ∈ {5, 15} (alfabet mieszany,
obrót o stałe r co n liter, ciągły); **C-ALB-W** (alfabet mieszany, przesunięcie = r · pozycja w wierszu, reset na
początku wiersza); **C-ALB-IRR** (obrót o losowe r w losowych miejscach, odstępy geometryczne o średniej 10 liter —
ślepa plamka). Zerowe stałe: BANANA-V (TEST, s = 1–3), NAI-R, NAI-L (TEST), K4 LAT i ITA ziarno 1 (TEST R12).
Wykrycie = p < 0,01. **(Wariant, jednostki) zalicza kalibrację**, gdy: moc ≥ 18/20 dla każdego C-VIG-p (wariant C) albo
C-ALB-W (wariant W) w każdym z pięciu języków; fałszywie dodatnie ≤ 1/20 dla C-MONO w każdym języku i 0 wykryć na
zerowych stałych. U2 kalibrowane na tych samych szyfrach (symbole jednoznakowe → U1 = U2 dla syntetyki; U2 dotyczy tylko
VMS) — zaliczenie U1 obejmuje U2. Moc dla C-ALB-n i C-ALB-IRR raportowana jako zasięg (ślepe plamki).

### B.3 VMS i decyzja

Dla zaliczonych wariantów: p na VMS TEST (ZL3b) dla (wariant × jednostki), korekta Holma; **H-P dodatnia**, gdy
p_Holm < 0,01 w ZL3b i p < 0,05 w IT2a dla tej samej pary. Przy wyniku dodatnim — dekoder polialfabetyczny (wyżarzanie
z LM po kluczu okresowym) z kalibracją na C-VIG/C-ALB; jego szczegóły zapisuję jako odchylenie **przed** uruchomieniem
na VMS. Prognoza: H-P niedodatnia w obu wariantach; F VMS w zakresie tekstów jawnych/C-MONO, wyraźnie powyżej szyfrów
polialfabetycznych; dekoder nieuruchamiany.

---

## C. Plan 5 — podział po składkach (quire)

### C.1 Podział

Składki z nagłówków ZL3b (`$Q`). Etykiety składek w losowej permutacji (`R13|QUIRE`); kolejno do TRAIN, dopóki TRAIN
< 55% czytelnych tokenów tekstu akapitowego (składka przekraczająca próg idzie do TRAIN); reszta — TEST. Zapis:
`data/split/quire_split.json` (foliały jak w `folio_split.json`), tworzony deterministycznie przez kod, bez patrzenia na
wyniki.

### C.2 Testy i decyzja

Pełny potok serii 1 (`analysis.run_all`: H1–H12, te same parametry, kontrole NULL-SHUF i BANANA z części TEST, korpusy
kontrolne bez zmian, funkcja `decide` z R1–R4) uruchomiony najpierw na TRAIN, potem na TEST nowego podziału; wyniki w
`results/series9/quire/`. Porównanie z decyzjami serii 1 (`results/test/decisions.json`): **replikacja** = ta sama
kategoria decyzji. Hipotezy w centrum: H1a, H1b, H1c, H4, H11, H12a, H12b; pozostałe raportowane. Reguła wieloziarnowa R7
(seria 3) nie jest częścią tego planu.

### C.3 Prognozy

H1b, H1c, H12b — replikują (dodatnie); H11 — słabsza trafność (składki są jednorodne sekcyjnie), możliwa zmiana na
niedodatnią; H1a, H4, H12a — te same kategorie co w serii 1.

---

## D. Plan 3 — inne jednostki niż glif EVA (bramka 3a → 3b)

### D.1 Inwentarze

**U1** — znaki EVA; **U2** — `eva_units` z R11 (`ch`, `sh`, złożone galowe…); **U3** — U2 plus jednostki
`aiiin`, `aiin`, `ain`, `aiir`, `air`, `iin`, `iir` (najdłuższe dopasowanie od lewej). Segmentacja MDL R12 §3.3 p. 2
z punktami podziału tylko na granicach jednostek.

### D.2 Etap 3a (opisowy, bramka)

Liczba morfów (|U| + |P| + |S|) po MDL dla VMS TRAIN (ZL3b, IT2a) i dla szyfrogramów TRAIN R12 ziarno 1: K4 LAT, K4 ITA,
K5 LAT, K5 ITA, K5 ARA — przy każdym inwentarzu. **Bramka:** inwentarz X otwiera 3b, gdy liczba morfów VMS (ZL3b i IT2a)
przy X ≤ 1,2 × maksimum liczby morfów szyfrogramów kalibracyjnych przy X.

### D.3 Etap 3b (warunkowo)

VD z inwentarzem X: kalibracja R12 §3.5 dla LAT, ITA, ARA (szyfry i przebiegi zerowe R12), potem VMS i V1–V5 jak R12 §3.6.
Prognoza: bramka nieotwarta dla żadnego inwentarza (VMS > 1200 morfów); 3b nieuruchomiony.

---

## E. Reguła końcowa serii 9 (jeden z trzech wniosków, od 3 do 1)

- **Wniosek 3 — „Kandydacka hipoteza odszyfrowania przeszła wszystkie wcześniej zarejestrowane kontrole”** — gdy kandydat
  spełnia wszystkie kryteria V (A.3 z strażnikiem; §D.3; dekoder §B.3, jeżeli uruchomiony).
- W przeciwnym razie **wniosek 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”** — gdy co najmniej jedna
  metoda serii 9 zaliczyła kalibrację i została zastosowana do VMS (nowy model łaciny w (m5), test okresowości §B,
  3b §D) albo gdy potok serii 1 został zastosowany na podziale po składkach (§C).
- W przeciwnym razie **wniosek 1 — „Metoda nie przeszła kalibracji — nie stosujemy jej do VMS”**.

## F. Czego nie wolno wnioskować (z góry)

- Z lepszej entropii modelu średniowiecznego — że VMS jest po łacinie.
- Z braku okresowości — że VMS nie jest szyfrem polialfabetycznym z nieregularnym kluczem (ślepa plamka C-ALB-IRR).
- Z replikacji na podziale po składkach — że efekty mają znaczenie językowe; z braku replikacji — że były błędem
  (inny podział zmienia też moc i skład sekcji).
- Z nieotwartej bramki 3a — że VMS nie jest szyfrem rozwlekłym z innymi jednostkami.

## G. Budżet (2 rdzenie)

A: ≈ 90 przebiegów VD (≈ 4,5 h CPU) + pomiary; B: ≈ 0,3 h; C: ≈ 0,2 h; D.2: ≈ 0,3 h; D.3 (warunkowo): ≈ 3 h. Zmiany liczby
iteracji, replik i restartów tylko jako odchylenie przed obliczeniem, którego dotyczą, jednakowo dla VMS i kontroli.
Limit sesji: po każdym etapie commit i cache; wznowienie sprawdzane przeliczeniem jednego przebiegu.

---

## Odchylenia

**D1 (2026-10-04, przed jakimkolwiek pomiarem serii 9; tylko liczności strukturalne, bez H, G, CER).**
(i) Korekta liczb materiału podanych w `PLAN_S9.md` (Faza 0.5): łacińska część `lines.tsv` zawiera **29** rękopisów
(wszystkie z `included = 1` w `manuscripts.csv`; 8 dalszych łacińskich ma `included = 0` „not prose” i nie ma ich w
`lines.tsv`), 85 662 surowe tokeny = 81 975 słów po normalizacji R11; `med = 1` ma **8** rękopisów (nie 7), `Schol.` — 3.
Liczba „33 rękopisy” w PLAN_S9 była błędna. Definicje modeli (reguły §A.1) bez zmian; wynikające z nich zbiory:
LAT-D = 22 rękopisy (259 550 liter), LAT-DM = 7 (89 961 liter), HM = 43 475 liter, HU = 43 046 liter, ITA-D = 6 rękopisów
(43 667 liter), IM = 24 507 liter, DEU-0-15 = 520 260 liter (≥ 50 000 → budowany), DM15 = 509 427 liter (≥ 20 000 →
liczony). Szyfrogramy (m3) HM/HU: TEST = 9 289 / 9 082 tokenów (K4) i 9 411 / 9 035 (K5) — ≥ 5000, liczone.
(ii) Doprecyzowania implementacyjne (nie zmieniają reguł): parzystość rękopisów niemieckich = indeks na posortowanej liście
identyfikatorów (jak model DEU-0 serii 8), więc DEU-0-15 ⊂ DEU-0, a DM15 i tekst DEU-T pochodzą z rękopisów
nieparzystych (żaden model DEU ich nie widzi; DM15 i DEU-T częściowo się pokrywają). Modele LAT-P, ITA-V, DEU-0, HEB-S8,
ARA-S8 są identyczne z modelami serii 8 (`lm_s8`). SCR dla nowych modeli: litery tasowane w obrębie słów korpusu danego
modelu, ziarno `R13|SCR|<model>`. H liczone na tym samym strumieniu co G (kawałki 60 liter z separatorem; separatory wchodzą
do N). Ziarna H-K3 (V6) dla nowych modeli: `R13|A|K3cal|…`, `R13|A|K3|<model>`.

**D2 (2026-10-04, przed kalibracją i przed jakimkolwiek obliczeniem planów 1, 5, 3; w czasie trwania Fazy 0.5, bez
oglądania jej wyników poza dziennikiem postępu).** Doprecyzowania implementacji planów (reguły decyzyjne bez zmian):
(i) **Plan 1, klucz a akapity.** Tekst jawny pocięty przez `reline` (seria 1) dostaje też akapity (rozkład rozmiarów
akapitów VMS TEST). Ponieważ wariant C liczy pozycję w obrębie akapitu, szyfry C-VIG-p i C-ALB-n zaczynają klucz od
nowa na początku każdego akapitu (klucz biegnie przez spacje i wiersze w obrębie akapitu); C-ALB-W — reset na początku
wiersza; C-ALB-IRR — ciągły przez cały tekst. Dodatkowo, **opisowo** (ślepa plamka, nie kryterium): C-VIG-p-X
(p ∈ {3, 7, 13, 26}) z kluczem ciągłym przez cały tekst (bez resetu w akapicie), tylko wariant C.
(ii) **Plan 1, parametry szyfrów:** klucz Vigenère'a — p przesunięć jednostajnie z 0…N−1; Alberti — alfabet mieszany
(losowa permutacja), r jednostajnie z 1…N−1; C-ALB-IRR — przesunięcie początkowe jednostajne, przy każdej literze
z prawdopodobieństwem 1/10 obrót o losowe r ∈ 1…N−1. Tokeny tekstu jawnego LAT/ITA/DEU = `word_tokens` R12 (alfabet
Naibbe); ziarno pocięcia `R13|P1|reline|<ℓ>` (jedna struktura wierszy na język, wspólna dla wszystkich szyfrów).
(iii) **Plan 1, przebiegi zerowe stałe:** BANANA-V, NAI-R, NAI-L zachowują własną strukturę wierszy/akapitów; K4-LAT i
K4-ITA (TEST R12, ziarno 1) cięte przez `reline` z rozkładami VMS TEST (ziarno `R13|P1|reline|K4-<ℓ>`). Przebiegi
zerowe liczone w U1 i U2; para (wariant, U2) zalicza kalibrację, gdy spełnia kryteria szyfrów (U1 = U2 dla syntetyki)
i ma 0 wykryć na przebiegach zerowych w U2.
(iv) **Plan 1, opis VMS:** F, R(p), TTR, udział 20 typów i Kasiski dla VMS (ZL3b, IT2a × U1, U2) liczone opisowo
niezależnie od wyniku kalibracji (bez p-wartości dla par niezaliczonych).
(v) **Plan 1, uwaga arytmetyczna (przed kalibracją):** alfabet ARA ma N = 41 (liczba pierwsza), więc C-ALB-W ma w ARA
okres w wierszu 41 > 30 — test z p ≤ 30 nie może go wykryć; kryterium „≥ 18/20 w każdym z pięciu języków” pozostaje
bez zmian, więc **oczekuję, że wariant W nie zaliczy kalibracji** (i nie trafi na VMS). Podobnie C-ALB-n ma okres
n·N/nwd(r, N) ≥ 110 > 30 — ślepa plamka z konstrukcji (zgodnie z R13 raportowana jako zasięg).
(vi) **Plan 5:** potok serii 1 uruchamiany bez zmian kodu, z podziałem po składkach podstawionym w miejsce
`load_split` (tylko VMS; kontrole jak w serii 1); etap TEST wymaga zacommitowanego etapu TRAIN. Plik
`data/split/quire_split.json` tworzony przez `methods/quire_split.py`; przy ponownym uruchomieniu weryfikowany
z konstrukcją deterministyczną. Brak pozycji w wynikach = błąd (bez wartości zastępczych).
(vii) **Plan 3a:** token kodowany jako ciąg jednostek (jeden znak na jednostkę), MDL R12 bez zmian → podziały tylko na
granicach jednostek, koszt leksykonu liczony w jednostkach; ziarna `R13|D|mdl|<tekst>|<U>`; teksty: VMS TRAIN
(ZL3b, IT2a) i szyfrogramy TRAIN R12 ziarno 1 (K4 LAT/ITA, K5 LAT/ITA/ARA).
(viii) Błąd implementacji wykryty testem jednostkowym przed jakimkolwiek obliczeniem: po potasowaniu słów w wierszu
początek wiersza był brany z pozycji pierwszego tokenu sprzed tasowania (pozycje ujemne) — poprawione (początek wiersza
z sum długości wierszy).

**D3 (2026-10-04 ok. 23:52 UTC; po błędzie etapu TEST planu 5, przed obejrzeniem jakichkolwiek wyników TEST tego
planu — pliki H1–H10 TEST zostały zapisane przez przerwany przebieg, ale ich nie otwierałem).** Podział po składkach
(reguła §C.1, `R13|QUIRE`) dał TEST = jedna składka (T, 31% tokenów). Potok serii 1 zatrzymał się na H11: w TEST jest
mniej niż dwie sekcje wspólne z TRAIN (`h11_section_lexicon.run`: „fewer than two sections”), więc H11 jest na tym
podziale **niedefiniowalna**. Podziału nie zmieniam (jest zarejestrowany i deterministyczny). Reguła: H11 (główna i
w obrębie rąk) = „nieobliczalna” — tylko przy tym konkretnym błędzie (ValueError „fewer than two sections…”), każdy inny
błąd zatrzymuje etap; w `decide` (seria 1) H11 wchodzi do rodziny Holma drugorzędnych hipotez z p = 1 (rodzina ma ten sam
rozmiar co w serii 1, więc nie poprawia p pozostałych), kryterium efektu niespełnione; w porównaniu z serią 1 H11 ma
kategorię „nieobliczalna” i **nie** jest liczona jako replikacja ani brak replikacji (licznik hipotez w centrum: n = 6
porównywalnych + H11 osobno). Wpływ na ocenę planu: replikacja na TEST złożonym z jednej składki (jedna sekcja, głównie
jedna ręka) jest testem odporności na przeciek tylko dla tej składki — ograniczenie raportowane wprost.

## Uwagi po obliczeniach (nie zmieniają decyzji)

1. **Uwaga arytmetyczna D2 (v) była błędna.** C-ALB-W w ARA (okres 41) i C-ALB-5/15 (okresy ≥ 110) zostały wykryte
   20/20 (wariant C i W) — wiersze i akapity są krótkie, więc kolumna p ≤ 30 zawiera litery tylko kilku przesunięć
   (częściowa okresowość), co podnosi IC kolumn. Wariant W nie zaliczył kalibracji z innego powodu: C-MONO 2/20
   wykryć w ITA (> 1/20). Wariant C nie zaliczył przez wykrycie na NAI-L (Naibbe z regułami krawędzi wiersza).
2. **Podział po składkach** (§C.1) dał TEST złożony z jednej składki (T); stąd D3. Replikacja na tym podziale jest
   testem odporności tylko dla tej składki.
3. **Czas D3:** tekst D3 podaje „ok. 23:52 UTC”, commit `ffae23d` ma 23:50 UTC; kolejność względem wyników jest
   ta sama (D3 przed ponownym uruchomieniem etapu TEST i przed obejrzeniem jego wyników).
4. **Przerwanie Fazy 0.5:** restart kontenera ok. 23:05 UTC przerwał etap audytu; wznowiony z cache, deterministyczność
   sprawdzona przeliczeniem dwóch przebiegów (`results/series9/resume_check.json`: 2/2 identyczne).

## Uwagi po weryfikacji faktów (2026-10-10; nie zmieniają decyzji)

1. Do uwagi 1 powyżej: C-ALB-5/15 wykryte 19–20/20 (wariant C 20/20; wariant W: C-ALB-15 19/20 w LAT i DEU), a okresy
   C-ALB-n wynoszą ≥ 55 (HEB, N = 22, parzyste r), nie ≥ 110 jak w D2 (v).
2. Do D2: w chwili commitu D2 (21:41 UTC) dziennik postępu Fazy 0.5 zawierał już wartości G_TEST i CER sześciu przebiegów
   m3 (LAT-P na GA, HM, HU); test jednostkowy planu 5 budował rzeczywisty podział po składkach (bez żadnej statystyki).
   Sformułowanie D2 „bez oglądania jej wyników poza dziennikiem postępu” należy czytać z tym zastrzeżeniem.
3. „G prawdy” w m2 (cały tekst odłożony) i w m3 (część TEST strumienia szyfrogramu) to różne wielkości (np. HM pod LAT-P:
   −0,246 w m2, 0,029 / 0,033 w m3); dokumenty serii 9 rozróżniają je po weryfikacji.
4. DEU-0-15 jest podzbiorem rękopisów DEU-0 (D1 (ii)), więc audyt niemieckiego sprawdza tylko zawężenie do XV w.
