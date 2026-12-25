# Dziennik badania — wszystkie kroki od audytu do serii 11

Ten plik opisuje **w kolejności chronologicznej** każdy krok badania tekstu Rękopisu Voynicha (Beinecke MS 408)
prowadzonego od 28 IX do 7 XII 2026: co było pytaniem, jak je zarejestrowano przed obliczeniami, co policzono, jaki był
wynik, jaki wniosek i gdzie leżą dowody. Liczby pochodzą z plików wynikowych w `results/` (wskazanych przy każdym kroku);
przy rozbieżności rozstrzyga plik JSON, nie ten dziennik. Pełna historia commitów: [`docs/COMMIT_HISTORY.md`](docs/COMMIT_HISTORY.md).

**Wynik całości: manuskrypt nie został odczytany.** Nie ustalono znaczenia żadnego słowa, języka ani szyfru. Każda seria
z metodami kryptoanalitycznymi (7–10) zakończyła się zarejestrowanym wnioskiem 2: *„Metoda wykrywa strukturę/statystykę,
ale nie daje odczytu”*.

---

## Zasady, które obowiązywały we wszystkich krokach

1. **Pre-rejestracja przed kodem.** Hipotezy, progi, podziały TRAIN/TEST, kontrole i reguła decyzyjna zapisane i
   zacommitowane przed napisaniem kodu analizy. Bramka w kodzie (`analysis/run_series*.py`) odmawia pracy, jeśli commit
   rejestracji nie jest przodkiem commitu z kodem albo jeśli tekst rejestracji zmieniono (pliki są „tylko dopisywane”).
   Git dowodzi kolejności commitów, nie kolejności pisania — to drugie jest deklaracją.
2. **Tylko zweryfikowane dane.** Transliteracje ZL3b (Zandbergen–Landini) i IT2a (Takahashi), oficjalne skany Yale.
   Zakazane: dane starego repozytorium `voynich-morphemic-decryption`, pliki z modeli wizyjnych, słowniki YSHEDY.
3. **Zamrożony podział.** 191 foliów tekstu akapitowego: TRAIN 99 / TEST 92 (`data/split/folio_split.json`, ziarno 1912).
   Na TEST nic nie jest dopasowywane.
4. **Kalibracja przed VMS.** Każda metoda najpierw na tekstach o znanym rozwiązaniu i na przebiegach zerowych (BANANA,
   NULL-SHUF, Naibbe, szyfr złego języka, model z przetasowanymi literami); dopiero po zaliczeniu — na VMS.
5. **Porównanie z maksimum przebiegów zerowych, nie z zerem.**
6. **Odchylenia jawne.** Każda zmiana po rejestracji jako „D1, D2…” z informacją, czy powstała przed, czy po obejrzeniu
   wyników; analizy post hoc oznaczone („E”, „ES”) i niezmieniające decyzji.
7. **Wyniki negatywne i błędy implementacji publikowane tak samo szczegółowo jak pozytywne** (`negative_results/`,
   `results/negative_findings.md`).
8. **Niezależna weryfikacja faktów** każdej serii przez osobnego agenta (liczby dokumentów kontra JSON, kod i git);
   rozbieżności poprawiane i opisywane.
9. **Słowa „złamane / odszyfrowane / odczyt” zakazane**, dopóki wynik nie przejdzie: zbioru TEST, modeli kontrolnych,
   kontroli negatywnej, zamiany hipotezy na losowe odpowiedniki i odtworzenia jednym poleceniem.
10. **Odtwarzalność:** każdy wynik odtwarza się jednym poleceniem (`tools/reproduce_series*.sh`, `analysis/run_all.py`);
    każdy przebieg kosztowny jest zapisany w `results/series*/cache/`.

---

## Krok 0 (28 IX 2026) — audyt starego repozytorium (hipoteza YSHEDY / „ytedy = deinde”)

**Pytanie:** czy twierdzenia repozytorium `Mati83mon/voynich-morphemic-decryption` mają oparcie w tekście manuskryptu?
**Co zrobiono:** niezależny audyt (pakiet `voynich_audit`): porównanie plików „transkrypcji” z ZL3b, IT2a i
transkrypcjami Interlinear Archive; liczności słów; pokrycie słowników; testy permutacyjne znaczenia; entropia i n-gramy
na tle łaciny, włoskiego, Naibbe i losowości; test mutacyjny testów repozytorium; weryfikacja na skanach Beinecke
(dopasowanie stron ORB + RANSAC, pomiar wierszy bez rozpoznawania glifów).
**Wynik:** „transkrypcje” były wytworem modeli wizyjnych (podobieństwo do deklarowanego folio 0,159; IT2a 0,912);
`ytedy` występuje 24× w ZL3b i IT2a, nie 6421×; słowniki nie pokrywają tekstu lepiej niż losowe (p = 0,48–0,87);
test „smoking gun” był tautologią.
**Wniosek:** hipoteza wycofana; errata do starego repozytorium.
**Pliki:** [`docs/phase0_audit/`](docs/phase0_audit/) (raporty `RAPORT_AUDYT_VOYNICH.md`, `RAPORT_WERYFIKACJA_OBRAZOW.md`
i kod audytu — dołączone do tego repozytorium 22 XI 2026 z paczki z 28 IX, SHA-256 paczki
`b8232911b8989269e4155d6462284f0c30c0944f878f5a736eac0c235e6ca541`), [`docs/ERRATA_voynich-morphemic-decryption.md`](docs/ERRATA_voynich-morphemic-decryption.md).

## Krok 1 — seria 1 (28 IX): struktura tekstu na TRAIN/TEST (rejestracja R1, poprawki R2–R4)

**Pytanie:** które właściwości tekstu VMS są realne? Hipotezy H0–H12 z progami (`PRE_REGISTRATIONS.md`).
**Kolejność w git:** R1 `87ccba0` (12:11) → R2 + korpusy kontrolne `b9968a3` → R3 + kod i testy `66b9af5` → TRAIN + R4
`f82357e` (R4 po TRAIN, przed TEST) → TEST i decyzje `61c36cc` → eksploracja E1–E3 `fd791ab` → H0 (odczyt skanów)
`fb9ce21`, porównanie `598ffbe` → raport → poprawki 13 rozbieżności po weryfikacji faktów `5201891`.
**Wynik na TEST** (`results/test/decisions.json`): dodatnie H1b (końcowe `m` na końcu wiersza, E = 12,4), H1c (galgant
na początku akapitu, E = 10,3), H3, H4, H5b-s, H11 (związek słownictwa z sekcją: trafność 0,64 vs 0,37 — nie dotyczy znaczenia), H12a, H12b, H9; ujemne
H1a (kontrola BANANA p = 0,021), H5a, H5b-d/o/q, H6, H7, H8. H0: odczyt skanów zgadza się z ZL3b w 100% / 99,2% / 95,7%.
Opublikowany Naibbe (3 warianty) nie odtwarza H1a–c.
**Wniosek:** tekst ma silną strukturę na poziomie wiersza; to ograniczenie dla każdej hipotezy, nie odczyt.
**Po serii 11 (R15):** H4 i H12a nieskalibrowane (kontrola liberalna na 1000 ziarnach); H1a–H1c to replikacja efektów
znanych przed rejestracją (analiza odporności), nie odkrycie; status każdego testu: `results/series11/STATUS_TABLE.md`.
**Pliki:** `results/train/`, `results/test/`, `results/SUMMARY.md`, `results/positive_findings.md` (P1–P9),
`results/negative_findings.md`, `results/scan_check/`.

## Krok 2 — seria 2 (28–29 IX): czy to zwykła konwencja skrybalna? (rejestracje R5, R6)

**Pytanie:** czy efekty brzegowe VMS występują w prawdziwych rękopisach średniowiecznych?
**Co zrobiono:** testy P1–P5 na transkrypcjach dyplomatycznych 111 rękopisów (łacina, włoski, ibero-romański, francuski,
niemiecki); zbiór główny `LAT-DIPL` = 23 rękopisy łacińskie prozą XIV–XV w.; H8b, Naibbe-L, BANANA-50.
**Wynik:** reguła R5.4 — **mieszany**: na tle badanych rękopisów łacińskich XIV–XV w. 2 z 7 efektów VMS przekraczają
wszystkie badane jednostki (P3-first, P5a; P5a po serii 11 nieskalibrowany), 5 nierozstrzygniętych; na tle wszystkich rękopisów 5 z 7 ma odpowiednik równie silny. Eksploracyjnie: żaden rękopis nie
dorównuje VMS w więcej niż 3 z 7 testów. Naibbe-L odtwarza `m`, galgant i P5, nie odtwarza P4 i psuje słownictwo.
**Pliki:** `results/series2/` (`SUMMARY_S2.md`, `MANUSCRIPTS.md`, `PER_MANUSCRIPT.md`), `data/controls/diplomatic/`.

## Krok 3 — seria 3 (3 X): kontrole wieloziarnowe i poprawiony test resetu (rejestracja R7)

**Co zrobiono:** NULL-SHUF-50 i BANANA-50 dla wszystkich decyzji kontrolnych; nowy test P4b zerowania zależności na
granicy wiersza; post hoc E8 (wariant P4b-S).
**Wynik:** reklasyfikacje — H1a dodatnia, H8b dodatnia (na progu), H4 i H12a ujemne. Reset na granicy wiersza (Δ = 0,180
bita) **nie jest unikalny dla VMS**: mają go wersy Dantego i 3 z 96 rękopisów (w P4b-S: 2 rejestry z formułą „Item”).
**Pliki:** `results/series3/SUMMARY_S3.md`; bramka „tylko dopisywanie” rejestracji `2359dfc`.

## Krok 4 — seria 4 (3 X): czy reset w rejestrach wyjaśniają formuły wierszowe? (R8)

**Wynik:** rejestry z resetem mają najwięcej formuł, ale test podziału formuła/kontynuacja **nie potwierdził** mechanizmu;
VMS nie ma formuł wierszowych (Φ_init = 0) — po serii 11 etykieta „nie dotyczy”, nie „brak mechanizmu”. **Pliki:** `results/series4/SUMMARY_S4.md`.

## Krok 5 — seria 5 (3 X): czy reset wytwarzają stałe zwroty w wierszu? (R9)

**Wynik:** NIEPOTWIERDZONA — usunięcie powtarzanych zwrotów nie likwiduje resetu w żadnym wariancie (po serii 11: swoiście
go osłabia w rejestrach); VMS nie ma zwrotów o tej częstości (test w VMS nieinformatywny). Wątek mechanizmu resetu zamknięty jako nierozwiązany. **Pliki:** `results/series5/SUMMARY_S5.md`.

## Krok 6 — seria 6 (3 X): alografia pozycyjna (hebrajski, arabski) jako kontrola P5 (R10)

**Wynik:** standardowe formy pozycyjne w badanych reprezentacjach **nie** wytwarzają efektu P5 w skali VMS (ΔLL z formami
końcowymi i bez nich różni się ≤ 0,012 bita, przy wykrywanym wszczepie o natężeniu VMS; po serii 11 hebrajski i arabski P5b
nieskalibrowane, skala VMS wykluczona we wszystkich przypadkach); efekt P5b VMS to zjawisko poziomu wiersza. **Pliki:** `results/series6/SUMMARY_S6.md`,
`data/controls/allograph/`.

## Krok 7 — seria 7 (3 X): metody AI i kryptoanalizy (R11, `R10_AI_DECIPHERMENT.md`)

**Co zrobiono:** przegląd metod (A); HMM klas słów bez języka docelowego (B); solver podstawieniowy z wyżarzaniem:
mono-, homofoniczny, pozycyjny × 5 języków (C); kontrole predykcyjne 7 rodzin mechanizmów, cechy F1–F16 (D); ilustracje
przez DINOv2 z trzema poziomami twierdzeń (E).
**Wynik:** HMM wykrywa klasy, pozycję w wierszu i rękę; solver skalibrowany dla 11 par, na VMS **0/22** konfiguracji
„solve-like”; żadna rodzina mechanizmów nie odtwarza więcej niż 4/16 cech; ilustracje — poziom 2 zablokowany.
**Wniosek R11: 2.** **Pliki:** `results/series7/` (`SUMMARY_S7.md`, `CONCLUSIONS_S7.md`), `methods/REVIEW.md`,
`negative_results/NEGATIVE_RESULTS_S7.md`, `IMPLEMENTATION_ERRORS_S7.md`.

## Krok 8 — seria 8 (4 X): dekoder szyfru rozwlekłego i criby z wnętrza manuskryptu (R12)

**Co zrobiono:** dekoder VD (segmentacja MDL ≤ 2 morfy + wyszukiwanie klucza z modelem języka bez spacji), kalibracja na
Naibbe (K4) i uogólnionym K5 w 5 językach, 68 przebiegów zerowych; criby: H-K1 (etykiety zodiaku jako stały kod dni),
H-K2 (izomorfy nazw znaków i miesięcy, 10 list), H-K3; mapa warunków przypadków „Astra” (Enigma MVUEH, ADFGVX 1918).
**Wynik:** kalibracja zaliczona dla LAT, ITA, ARA (CER 0,01–0,08); na VMS **G_TEST < 0 w 30/30** przebiegach; VMS
wymaga ≈ 1500 morfów (2,4–4,2 raza więcej niż szyfry kalibracyjne); H-K1 odrzucona, H-K2 0/20.
**Wniosek R12: 2.** **Pliki:** `R12_VERBOSE_CRIB.md`, `results/series8/`, `negative_results/*_S8.md`.

## Krok 9 — seria 9 (4–5 X): audyt modeli języka i ocena nowych planów (R13)

**Co zrobiono:** Faza 0 — ocena 7 planów (`PLAN_S9.md`), wybrane 1, 5, 3. Faza 0.5 — nowe modele łaciny średniowiecznej
(LAT-D, LAT-DM), włoski (ITA-D), niemiecki XV w.; całe rękopisy odłożone; pełna kalibracja i VMS. Plan 1 — test
okresowości polialfabetu (IC kolumn). Plan 5 — potok serii 1 na podziale po składkach. Plan 3a — inne inwentarze jednostek.
**Wynik:** LAT-D zalicza kalibrację (τ = 0,275), VMS z LAT-D: G_TEST < 0 w 10/10; łacina medyczno-scholastyczna jest ślepą
plamką dekodera (CER 0,816–0,916 przy każdym modelu); test polialfabetu nie przeszedł kalibracji (nie stosowany do VMS);
na podziale po składkach replikuje 4/6 hipotez w centrum; bramka jednostek zamknięta (VMS 1449–1494 morfów vs limit 721–763).
**Wniosek R13: 2.** **Pliki:** `R13_SERIES9.md`, `results/series9/` (`CONCLUSIONS_S9.md` z sekcją zależności wniosków
serii 7–8 od modelu języka), `negative_results/*_S9.md`.

## Krok 10 — seria 10 (10 X): generator szyfru dyplomatycznego XV w. DIPL-15 (R14)

**Co zrobiono:** transkrypcja struktury karty klucza „Cum Nicodemo Tranchedino de Pontremulo” (ÖNB Cod. 2398, skan 17;
odczyt roboczy ze zrzutu ekranu, **niezweryfikowany przez paleografa**); generator z warstwami karty (homofony,
podwojenia, nulle, słowa kodowe, pary samogłoska+spółgłoska, nomenklator), 24 warianty × LAT-D / Dante, znaki zapisane
jednostkami VMS; kalibracja procedury K1–K4; porównanie F1–F16 z VMS TEST.
**Wynik:** kalibracja zaliczona (K1 13–16/16); najlepsza konfiguracja odtwarza **5/16** cech VMS (rodziny serii 7 ≤ 4/16);
bramka Fazy 2 (kalibracja dekodera) zamknięta; efekty wiersza i zwarty słownik VMS (1306 morfów vs mediany 4768–9444,5)
poza zasięgiem generatora.
**Wniosek R14: 2.** **Pliki:** `R14_SERIES10.md`, `docs/s10_key_card/`, `data/key_card/`, `results/series10/`,
`negative_results/*_S10.md`.

---

## Krok 11 — seria 11 (7 XII): korekta metodologiczna po przeglądzie zewnętrznym (R15, `R15_SERIES11.md`)

**Pytanie:** które zarzuty zewnętrznego przeglądu (Perplexity, 7 XII; `docs/s11_review/`) są słuszne i co zmieniają?
**Kolejność w git:** R15 + tekst przeglądu `1fa7740` → kod + D1 `5818d09` → regresja (598 wyników P4b, 220 H12, 7 H5
odtworzone z tolerancją 10⁻¹²; I1) → symulacja pokrycia (`2ab9f25`) → kalibracja 1000 ziaren (`87cb791`; I2, I3) →
zastosowanie (I4) → raport → odtworzenie jednym poleceniem (kod 0, JSON identyczne) → 236 testów zaliczonych.
**Wynik:** zarejestrowany przedział P4b (Q) nie przeszedł symulacji pokrycia (0,926 < 0,95); wybrany przedział normalny N;
reset VMS się utrzymuje (Δ = 0,180 [0,147; 0,212]); decyzji „reset” 73 → 70. Na 1000 ziarnach H4/P4 i H12a/P5a mają
liberalne kontrole (nieskalibrowane); potwierdzona kalibracja przy α = 0,01: H1a, H1b, H12b/P5b, P1-sel, H8b, reset P4b.
Względem niezależności przy marginesach VMS nie ma zależności przez granicę wiersza (−0,009 bita, p = 0,92), a dwa
rejestry niemieckie mają (p = 0,0005). H5–H7 odporne na skupienie w foliach; sześć z nich ma wykluczony efekt o wielkości
progu. Etykiety serii 4–6 rozdzielone (NIE DOTYCZY / NIE POTWIERDZONO / NIESKALIBROWANY / skala VMS wykluczona).
**Wniosek (R15 §10):** 2 — bez zmian. Otwarte: kalibracja pełnych potoków solverów i generatorów (serie 7–10).
**Pliki:** `results/series11/` (`CONCLUSIONS_S11.md`, `SUMMARY_S11.md`, `STATUS_TABLE.md`, `TERMINOLOGY_ERRATA.md`),
`docs/s11_review/REVIEW_RESPONSE.md`, `negative_results/IMPLEMENTATION_ERRORS_S11.md`.

## Krok 12 — seria 12 (7–8 XII): domknięcie warstwy wnioskowania po drugim przeglądzie (R16, `R16_SERIES12.md`)

**Pytanie:** czy wyniki serii 11 wytrzymują niezależną walidację metody przedziału, kryterium resetu bez ilorazu,
kalibrację z budżetem produkcyjnym i sprawdzenie pokrycia przedziałów używanych do „wykluczeń”?
**Kolejność w git:** R16 + tekst drugiego przeglądu `5275bd2` → kod `bce4f4e` → D1 `fedbbbb` (przed walidacją) →
regresja + strojenie `ed9b971` → walidacja N (42 komórki × 1000; `eaddf70`) → D2 `e7d4283` (RR = 2,0 niewykonalne; I1) →
pokrycie RR/ΔLL `a1d45fa` → kalibracja produkcyjna `7f98ed1` → zastosowanie `3b83bde` → raport → pełne odtworzenie
(bajtowo identyczne) → 246 testów (245 zaliczonych, 1 pominięty bez `transformers`).
**Wynik:** zamrożona metoda N jest tylko częściowo zwalidowana w tekście jednorodnym, a **niezwalidowana** przy
heterogeniczności folio (HET, MASK). Kryterium C jest nieskalibrowane (10,9–14,2% fałszywych resetów przy ρ ≈ 0,49).
Dlatego **reset VMS ma etykietę NIESKALIBROWANY**. Kryterium C spełniają też F002 i F281. Przy budżecie produkcyjnym H1a i
H8b mają siłę „nierozstrzygnięta”, a H1c, H3/P3 i P2-sel — „zwalidowana”. P5a nadal nieskalibrowany po pełnym blokowym
CV. Pokrycie górnych granic RR jest zwalidowane, ΔLL częściowo. Kontrast D: arabski skalibrowany (niewykryty), hebrajski
nieskalibrowany. Przewidywania: 3 z 7 trafione. Po etapie `report`, eksploracyjnie: podział TRAIN/TEST rozdziela recto i
verso 46 z 99 kart (I4).
**Wniosek (R16 §12):** 2 — oparty na 7 różnych analizach efektów krawędzi i pozycji w wierszu; reset z niego wypada.
**Pliki:** `results/series12/` (`CONCLUSIONS_S12.md`, `SUMMARY_S12.md`, `STATUS_TABLE_S12.md`),
`docs/s12_review/REVIEW_RESPONSE.md`, `negative_results/NEGATIVE_RESULTS_S12.md`,
`negative_results/IMPLEMENTATION_ERRORS_S12.md`, projekt serii 13: `docs/s13_proposal/R17_DRAFT.md`.

## Krok 13 — seria 13 (8–9 XII): podział bez przecieku, kolejność bifoliów, domknięcie serii 12 (R17, `R17_SERIES13.md`)

**Pytania:** (A) czy wyniki strukturalne przetrwają podział TRAIN/TEST, w którym żadna karta ani bifolium nie leży po
obu stronach? (B) czy podobieństwo stron potwierdza kolejność bifoliów zaproponowaną przez Layfielda i Davis (2026) dla
składek M i T? (C) co dokładnie psuje metodę przedziału P4b i czy testy graniczne są skalibrowane przy 5000 ziaren?
**Kolejność w git:** R17 + trzeci przegląd `7ac59d6` → kod `7860c2b` → regresja i podziały `dd8f967` → poprawka
próbnika (I1) `9ca2a01` → testy, fałdy, przeciek → kolejność, RR `c07c5a2` (pierwszy push) → kalibracja `3af3cc9` →
rozbicie HET `b3e3e76` (I2) → 5000 ziaren `7918270` → raport → odtworzenie (bajtowo identyczne) → 256 testów (255
zaliczonych, 1 pominięty bez `transformers`).
**Wynik:** (A) na podziale bifoliów 11/11 testów spełnia kryterium; 7 (H1b, H1c, P1/P2-sel, P3-last, H8b, P5b) ma siłę
ZWALIDOWANA, co daje 4 z 5 zjawisk. Przeciek nie tworzy efektów krawędzi (dla P1/P2/H8b je zaniża), a H11 i P5 lekko
zawyża. (B) test kolejności ma moc 6–8% → NIEROZSTRZYGNIĘTE; w składce T najlepsza kolejność = kolejność L-D, ale
bez odróżnienia od zer bez ciągłości. (C) rozkłady pozycyjne obciążają C w dół, efekt folio zaniża wariancję w małych
tekstach. Przy 5000 ziaren wszystkie testy krawędzi i pozycji mają siłę ZWALIDOWANA; H4 i P5a nieskalibrowane; pokrycie RR
częściowe. Przewidywania: 5 z 8 trafione.
**Wniosek (R17 §6):** 2.
**Pliki:** `results/series13/` (`CONCLUSIONS_S13.md`, `SUMMARY_S13.md`, `STATUS_TABLE_S13.md`),
`docs/s13_review/REVIEW_RESPONSE.md`, `negative_results/NEGATIVE_RESULTS_S13.md`,
`negative_results/IMPLEMENTATION_ERRORS_S13.md`.

## Krok 14 — seria 14 (10–11 XII): rysunek rośliny a tekst strony (R18, `R18_SERIES14.md`)

**Pytanie:** czy strony zielnika z podobnymi rysunkami roślin (wektory DINOv2 z serii 7, 119 stron) mają podobne
słownictwo, przy wykluczeniu par z tej samej składki i permutacji w warstwach język Currier × ręka? Kalibracja przed
wynikiem: K1 (tasowanie tokenów), K2 (tekst z reguł samokopiowania), K3 (moc: wstawiona „nazwa” grupy wizualnej).
**Kolejność w git:** projekt + R18 `0e55995` → kod `78becef` → check + kalibracja `e0fcad8` (K2 nie zalicza na 200
ziarnach — błąd rozdzielczości, I1) → odstępstwo D1 `d9ace41` (przed VMS) → etap k2ext `e06506a` → K2 na 1000 ziarnach
`4a936a6` → VMS `39cfb4f` → raport `dc8cee0` → odtworzenie (bajtowo identyczne, 7 paczek cache policzonych od zera) → 263 testy (262
zaliczone, 1 pominięty bez `transformers`).
**Wynik:** K1 ZWALIDOWANA; K2 na 200 ziarnach NIEROZSTRZYGNIĘTA, na 1000 ZWALIDOWANA; K3 moc 0,948–1,000. VMS T1 ×
wycinek: S-A 0,0758 (p_Holm 0,0435), S-B 0,5802 (p_Holm 0,0102). Pierwsze słowa akapitów: S-A 0,0003. Słaby dodatni
trend bez przekroczenia progu; silny związek „powtarzana nazwa” wykluczony w granicach mocy K3 (optymistycznej).
Przewidywania: 1 z 5 trafione.
**Decyzja (R18 §5):** NIEROZSTRZYGNIĘTE (główna, z powodu K2); NIEWYKRYTY (uzupełniająca wg D1). **Wniosek:** 2.
**Pliki:** `results/series14/` (`CONCLUSIONS_S14.md`, `SUMMARY_S14.md`), `negative_results/NEGATIVE_RESULTS_S14.md`,
`negative_results/IMPLEMENTATION_ERRORS_S14.md`.

## Krok 15 — seria 15 (11–18 XII): rysunek rośliny bez pisma a tekst strony (R19, `R19_SERIES15.md`)

**Wejście:** przegląd Perplexity projektu R18 (`docs/s14_review/`). ES14-1: „wycinek rośliny” serii 7 to w 118/119 stron
cała strona, więc seria 14 porównała obraz strony z pismem z tekstem (erraty I6, NS14-7).
**Pytanie:** czy podobieństwo rysunków roślin po usunięciu pisma współzmienia się z podobieństwem tekstu ponad zero
zachowujące strukturę składek, języka, ręki i kolejności?
**Kolejność w git:** odpowiedź i erraty `ae01bbf` → R19 `83cffd3` (11 XII) → kod `c3db195` (18 XII; przerwa sesji, I1) →
obrazy `f5b0f9f` → oceny jakości `258896c` → qc `2e8181a` → V-CHECK `6534aea` → oceny `b68379c` → klucz `43b062a` →
check `8b40f08` → kalibracja `b67657c` → VMS `34f3d39` → raport `2a3c6a4` → ES15-1 `cc39a10`/`8535484` → odtworzenie
(bajtowo identyczne, obrazy pobrane od nowa, 4 paczki cache policzone od zera) → 272 testy zaliczone.
**Wynik:** maska działa na 119/119 stronach, 3 wyłączone; V-CHECK 32/40. K1 i K-SS ZWALIDOWANA, K2 S-A 20/1000 —
NIEWYSTARCZAJĄCA. Moc reguły: EXACT2 0,951, pozostałe warianty K3 ≤ 0,003. VMS T1 × IMG-P: S-A −0,0153 (p 0,638),
S-B 0,4846 (p 0,634). Obraz całej strony pod N-CS: S-A p 0,213. Trend serii 14 dotyczył cech całej strony, nie rośliny.
Przewidywania: 3 z 6 trafione.
**Decyzja (R19 §8):** NIEROZSTRZYGNIĘTE (K2). **Wniosek:** 2.
**Pliki:** `results/series15/` (`CONCLUSIONS_S15.md`, `SUMMARY_S15.md`, `es15_1.json`), `negative_results/NEGATIVE_RESULTS_S15.md`,
`negative_results/IMPLEMENTATION_ERRORS_S15.md`, `data/s15_qc/`, `data/s15_vcheck/`.

## Krok 16 — seria 16 (18 XII): turniej historycznych mechanizmów zapisu (R20, `R20_SERIES16.md`)

**Pytanie:** czy któraś z 11 rodzin mechanizmów zapisu odtwarza profil VMS wyraźnie lepiej niż inne i adekwatnie? Rodziny:
sylaby, skróty, tachygrafia, liczby, tablice słowne, kratka, samokopiowanie, podstawienia, Naibbe — razem 326
konfiguracji.
**Przegląd własny przed rejestracją** (`docs/s16_proposal/SELF_REVIEW.md`, P1–P13) zmienił kryterium (gęstość zamiast
liczenia cech), profil (bez F13/F14), liczbę celów kalibracji i generator M7.
**Kolejność w git:** R20 `dcf5954` → D1 `2f39513` → kod `9aaca0d` → check `dae9da5` → D2 `004b0f8` + poprawka `f817fe6` →
repliki `cafdf35` → cele `4c0c7b8` → kalibracja `b1c5f5d` → VMS `1cbd2e1` → raport `27df42b` → ES16-1 `3254ca6` →
odtworzenie (I6 naprawione, bajtowo identyczne) → 280 testów zaliczonych.
**Wynik:** kalibracja niezaliczona. C1 H 56/110, przy czym ranking wskazuje prawdziwą rodzinę w 95/110, a adekwatność
spada na innym tekście jawnym; C2 H 7/100 (Vigenère → homofonia). Na VMS najwyższa gęstość dla R1, adekwatność
6/14; najlepsza adekwatność 9/14. Cechy VMS poza zakresem u większości rodzin: F8, F16, F2, F1, F9, F11, F12.
Przewidywania: 1 z 6.
**Decyzja (R20 §7):** NIEROZSTRZYGNIĘTE (oba profile). **Wniosek:** 2.
**Pliki:** `results/series16/` (`CONCLUSIONS_S16.md`, `SUMMARY_S16.md`, `es16_1.json`), `negative_results/NEGATIVE_RESULTS_S16.md`,
`negative_results/IMPLEMENTATION_ERRORS_S16.md`.

## Krok 17 — seria 17 (18–19 XII): turniej z pulami tekstów jawnych (R21, `R21_SERIES17.md`)

**Pytanie:** jak w serii 16, ale z poprawioną przyczyną jej porażki. Repliki i cele pochodzą z pul wielu dokumentów, a
progi adekwatności ustalono pilotem. Doszła cecha okresowości F17.
**Przegląd własny przed rejestracją** (`docs/s17_proposal/SELF_REVIEW.md`, S1–S10) złapał przeciek tekstu w HEB (1688
wspólnych 8-gramów; poprawka: grupowanie kopii). Nie złapał za małego budżetu słów Naibbe (D1) ani pomyłki
przestawienie → homofonia.
**Kolejność w git:** R21 `bc67d84` → kod `ad00cc3` → check `245e6f3` → D1 `ac94f81` + `43ecd0d` → repliki `471f280` →
cele `91dac5f` → kalibracja `805de7c` → VMS `3146113` → raport `fb12741` → ES17-1 `a41f8cb` → odtworzenie
(bajtowo identyczne) → 290 testów zaliczonych.
**Wynik:**
- H17: kalibracja niezaliczona (C2 6/100), decyzja NIEROZSTRZYGNIĘTE.
- W17: kalibracja zaliczona (C1 86/110, C2 3/100), decyzja **ŻADNA Z BADANYCH RODZIN**; najlepsza adekwatność 6/11,
  co post hoc ma tylko 3,6% celów prawdziwej rodziny.
- Cechy VMS poza zakresem: F16, F2, F4, F8, efekty wiersza.
- F17 VMS jest wysokie (0,276) przez regularną budowę słów (maksimum κ przy przesunięciu 6), nie przez szyfr okresowy.
- Przewidywania: 4 z 6.

**Wniosek:** 2.
**Pliki:** `results/series17/` (`CONCLUSIONS_S17.md`, `SUMMARY_S17.md`, `es17_1.json`), `negative_results/NEGATIVE_RESULTS_S17.md`,
`negative_results/IMPLEMENTATION_ERRORS_S17.md`, `docs/s17_proposal/`.

## Krok 18 — seria 18 (19–20 XII): rodziny złożone i lokalnego podobieństwa (R22, `R22_SERIES18.md`)

**Pytanie:** turniej serii 17 rozszerzony o trzy kierunki z `CONCLUSIONS_S17.md` §7: cecha F18 (przestawienie vs
homofonia), rodziny złożone (X1, X2) i rodziny lokalnego podobieństwa (S1–S3). Razem 16 rodzin, 486 konfiguracji.
**Przegląd własny przed rejestracją** (`docs/s18_proposal/SELF_REVIEW.md`, S1–S13) i pilot (dwa przebiegi):
- dwie pierwsze kandydatki na F18 okazały się bezużyteczne, trzecia (lag2) rozdziela przestawienie od homofonii;
- przegląd generacji 160 nowych konfiguracji: 0 błędów;
- ujawnienie: nowe rodziny projektowane ze znajomością cech VMS.

Przegląd nazwał ryzyko pomyłek nowych rodzin (S11), ale go nie zmierzył.
**Kolejność w git:** R22 `9fec0f1` → kod `dd6376c` → check `207a3a1` → narzędzia `2f65d71` → repliki `3e29ee6` → cele
`66533ff` → kalibracja `2f303e0` → VMS `952a823` → raport i ES18-1 `382fd46` → ES18-2 `db123fe` + `765335f` →
odtworzenie (bajtowo identyczne) → 302 testy zaliczone.
**Wynik:**
- H18 i W18: kalibracja niezaliczona, decyzja NIEROZSTRZYGNIĘTE (H18: C1 119/160, C2 11/150 — Vigenère → X1 7/25;
  W18: 10/160 błędnych zwycięzców).
- F18 usunęła pomyłkę przestawienie → homofonia (0/25).
- Post hoc: bez nowych rodzin kalibracja by przeszła (H18: C1 93/110, C2 0/150).
- VMS (opis): żadna rodzina adekwatna; nowe najwyżej 6/16, stare 11/16. F16 VMS poza zakresem wszystkich 16 rodzin:
  S3 za podobne, S1 i S2 za mało. F18 VMS 0,631.
- Przewidywania: 0 z 6.

**Wniosek:** 2.
**Pliki:** `results/series18/` (`CONCLUSIONS_S18.md`, `SUMMARY_S18.md`, `es18_1.json`, `es18_2.json`),
`negative_results/NEGATIVE_RESULTS_S18.md`, `negative_results/IMPLEMENTATION_ERRORS_S18.md`, `docs/s18_proposal/`.

## Krok 19 — seria 19 (22 XII): powtórka turnieju 11 rodzin z F18 (R23, `R23_SERIES19.md`)

**Pytanie:** czy kontrfakt post hoc ES18-2 (turniej 11 starych rodzin z F18 przechodzi kalibrację) potwierdza się
zarejestrowanym testem na nowych ziarnach replik i celów?
**Przegląd własny** (`docs/s19_proposal/SELF_REVIEW.md`, S1–S9): repliki liczone od nowa, żeby strona VMS nie była z
góry znana; szanse zaliczenia oszacowane (H18 > 0,95, W18 ≈ 0,55 — pierwsze okazało się zbyt optymistyczne, I2).
**Kolejność w git:** R23 `1f030c4` → kod → check → repliki → cele → kalibracja → VMS → D1 → raport i ES19-1 `d7d181b` →
odtworzenie (bajtowo identyczne).
**Wynik:**
- W18: kalibracja zaliczona (C1 84/110, 5 błędnych, C2 6/150), decyzja **ŻADNA Z BADANYCH RODZIN** (najlepsza
  adekwatność 7/12).
- H18: kalibracja niezaliczona (C1 82/110, 6 błędnych; R1 0/10), decyzja NIEROZSTRZYGNIĘTE. C2 0/150.
- ES19-1: konfiguracja zależy od ziaren (6/11), adekwatność stabilna (±1 w 9/11).
- Przewidywania: 3 z 6.

**Wniosek:** 2.
**Pliki:** `results/series19/` (`CONCLUSIONS_S19.md`, `SUMMARY_S19.md`, `es19_1.json`),
`negative_results/NEGATIVE_RESULTS_S19.md`, `negative_results/IMPLEMENTATION_ERRORS_S19.md`, `docs/s19_proposal/`.

## Krok 20 — seria 20 (22–23 XII): turniej 11 rodzin z F19 (R24, `R24_SERIES20.md`)

**Pytanie:** czy turniej 11 rodzin przechodzi kalibrację, gdy profil dostaje cechę F19 (jeden klucz vs klucze
pozycyjne), a wybór konfiguracji 20 replik TRAIN? Jeśli tak — czy któraś rodzina odtwarza VMS?
**Przegląd własny** (S1–S9) i pilot: wszyscy kandydaci F19 określeni dla 326 konfiguracji; F19 = edgemid; progi
H20 ≥ 13/17, W20 ≥ 10/13.
**Kolejność w git:** R24 `c7f8a5a` → kod `b0c9195` → check → repliki `afd5a03` → cele → kalibracja → VMS → raport i
ES20-1 `e238833` → odtworzenie (bajtowo identyczne).
**Wynik:**
- H20: kalibracja zaliczona (C1 92/110, 1 błędny, C2 1/150), decyzja **ŻADNA Z BADANYCH RODZIN** — pierwsza
  skalibrowana decyzja dla profilu z efektami wiersza.
- W20: kalibracja zaliczona, **ŻADNA Z BADANYCH RODZIN**.
- F19 VMS 0,516, powyżej zakresu replik R3. Żaden ze 110 celów C1 nie ma adekwatności tak niskiej jak VMS (H20).
- Przewidywania: 6 z 6.

**Wniosek:** 2.
**Pliki:** `results/series20/`, `negative_results/NEGATIVE_RESULTS_S20.md`, `negative_results/IMPLEMENTATION_ERRORS_S20.md`,
`docs/s20_proposal/`.

## Krok 21 — seria 21 (23 XII): rodziny lokalnego podobieństwa o sile pośredniej — zamknięta w pilocie

**Pytanie:** czy reguły lokalnego podobieństwa pośredniej siły (S4: rzadkie puste słowa z przeróbek; S5: wiele
wariantów, zawsze najbliższy) dołożone do turnieju serii 20 przechodzą kalibrację i czy odtwarzają VMS?
**Reguła pilotu** (lekcja I5 serii 18, zapisana przed uruchomieniem): nowa rodzina wchodzi do rejestracji tylko bez
„kradzieży” celów C1/C2 i z ≥ 3/5 własnych trafień w obu profilach.
**Wynik:** obie wypadły (`docs/s21_proposal/PILOT_OUTCOME.md`); seria zamknięta bez rejestracji. Eksploracja bez
decyzji: F16 VMS mieści się w zakresie 14 z 44 konfiguracji, ale żadna nie odtwarza F2, F4, F8, efektów wiersza i F19.
**Wniosek:** 2.

## Krok 22 — seria 22 (23 XII): pismo z formami pozycyjnymi — zamknięta w pilocie; podsumowanie serii 16–22

**Pytanie:** czy prawdziwy tekst zapisany pismem z formami pozycyjnymi liter i ligaturami brzegowymi (P1; 72
konfiguracje: znaki końcówek, opcjonalnie znaki początków, pismo spółgłoskowe, trzy stopnie rozdzielenia glifów
brzegowych i środkowych) odtwarza VMS, w szczególności specjalizację brzegów słów (F19)?
**Reguła pilotu** jak w serii 21. **Wynik:** P1 nie „kradnie” celów, ale w W20 rozpoznaje 2/5 własnych — seria
zamknięta bez rejestracji (`docs/s22_proposal/PILOT_OUTCOME.md`). Eksploracja bez decyzji: F19 VMS osiągalne (19/72
konfiguracji), ale razem z najwyżej 6 z 17 cech.
**Podsumowanie serii 16–22:** `docs/SUMMARY_S16_S22.md`.
**Wniosek:** 2.

## Krok 23 — seria 23 (23 XII): z czego wynikają własności VMS; dwa twierdzenia z literatury (R27)

Modele zastępcze uczone na VMS TRAIN (glify i.i.d., rozkład brzegów, łańcuchy glifów rzędu 1–2, słowa i.i.d., łańcuch
słów) porównane z cechami VMS TEST:
- F19 — budowa słowa;
- F2 — słownik całych słów (łańcuchy glifów dają za duży rozrzut długości);
- F8, F11, F18 — zależność sąsiednich słów;
- F16, F17 i efekty wiersza — żaden model.

E→S (Parisel 2026) powtórzone: 0,800. Δ formalnie powtórzone, ale znikome. Przewidywania 5/6.

## Krok 24 — seria 24 (23 XII): osiem dodatkowych języków (R28)

Czeski, turecki, fiński, baskijski, starofrancuski, staroruski, wietnamski, mandaryński (pinyin) z Universal
Dependencies w rodzinach R1, R2, R3, M3; repliki 326 konfiguracji serii 20 bez zmian. Kalibracja H20 97/110 i W20
92/110 zaliczone; **ŻADNA Z BADANYCH RODZIN**. Najbliżej mandaryński z kluczami pozycyjnymi (9/17). Przewidywania 6/6.

## Krok 25 — seria 25 (23 XII): wykonalność testu kształtów glifów

Segmentacja słów na sześciu skanach: dokładna liczba słów w 19% wierszy transliteracji. Test form pozycyjnych na
obrazach jest niewykonalny tą metodą (`docs/s25_proposal/FEASIBILITY.md`).

Angielskie podsumowanie serii 16–25: `docs/SUMMARY_EN.md`.

## Krok 26 — seria 26 (25 XII): formy pozycyjne znaków z ręcznych ramek — w toku

- Rejestracja R29 przed kodem: sześć porównań znak × pozycja (o I/M, y I/F, d I/M, l I/F, a I/M, ch I/M), kontrola
  dodatnia a-M vs o-M, dwie ujemne (losowe połowy o-M i y-F); kwoty stron wyrównane; 337 cech kształtu, AUC z
  walidacji krzyżowej, 1000 permutacji, Holm; bramki G1–G4; progi KATEGORIALNA (AUC ≥ 0,90) / STOPNIOWA / BRAK.
- Narzędzie HTML do oznaczania (skany osadzone bajt w bajt, autozapis, eksport/import), sprawdzone automatycznie w
  przeglądarce (`results/series26/tool_check.json`).
- Przebieg na sucho z losowymi ramkami (`results/series26/dryrun.json`): wykrył dwa błędy projektu (31% pustych ramek;
  próg 45 wykluczający kontrole ujemne), poprawione jako D1 i D2 przed oznaczeniami; po poprawkach 0 z 6 porównań
  istotnych.
- Czeka na oznaczenia człowieka (ok. 1,5–2 h pracy).

## Krok 27 — seria 27 (25 XII): atlas pism — kształty VMS wobec rękopisów ośmiu pism

- Pula przed rejestracją: 123 rękopisy (LAT 16, GRC 16, HEB 16, ARA 15, SYR 16, ARM 16, ETH 12, SLA 16) po 4 strony
  z DigiVatLib i Heidelbergu (`data/s27/pool.json`); koptyjskie, gruzińskie, samarytańskie odpadły (< 12). VMS: 40
  stron gęstego tekstu (ręce 2 i 3) w 10 pseudo-rękopisach; 20 pism wymyślonych jako kontrola.
- Rejestracja R30: fragmenty atramentu → DINOv2-small → mediana odległości do najbliższego fragmentu tradycji; progi z
  odłożonych rękopisów; bramki C1, C2a, C2b.
- Wynik: wszystkie bramki niespełnione (C1 22,6%, C2a 95,2%, C2b 65%) → **NIEROZSTRZYGNIĘTE (narzędzie)**. Przyczyna:
  efekt magnesu najbardziej zróżnicowanej tradycji (LAT) i miara śledząca prostotę kształtów. Przewidywania 1/6.
- Wnioski: `results/series27/CONCLUSIONS_S27.md` (13 twierdzeń sprawdzonych skryptem), galeria skupień
  `results/series27/gallery.html`.

## Co wiadomo po 25 krokach

- **Realne, kalibracja zwalidowana w badanych kontrolach, także na podziale bez wspólnych kart i bifoliów:** końcowe `m`
  na końcu wiersza (H1b), galgant na początku akapitu (H1c), markery krawędzi wybrane na TRAIN (P1-sel, P2-sel),
  informacja glif–pozycja na końcu wiersza (P3-last), model z pozycją (H8b), przekształcenie końca wiersza (P5b = H12b).
  Na podziale 1912 przy 5000 ziarnach również `y` na początku wiersza (H1a) i P3-first.
- **Kryterium spełnione, kalibracja nierozstrzygnięta na podziale bifoliów:** H1a, P3-first (BANANA 14 i 13/1000).
- **Nieskalibrowane:** reset na granicy wiersza (P4b, kryterium C — linia bazowa obciążona przez efekty pozycyjne),
  H4/P4, H12a/P5a, kontrast D dla hebrajskiego. H11: brak właściwej kontroli na podziale bifoliów (I3); diagnostycznie
  słownictwo zależy od sekcji.
- **Nierozstrzygnięte:** kolejność bifoliów składek M i T (moc testu 6–8%); związek rysunku rośliny ze słownictwem
  strony (seria 15: po usunięciu pisma S-A −0,015, przy medianie zera, ale decyzja NIEROZSTRZYGNIĘTE przez K2, a moc
  procedury poza najczystszym sygnałem ≈ 0). Słaby trend serii 14 (ρ ≈ 0,07) dotyczył obrazu całej strony z pismem.
- **Nieunikalne:** kryterium resetu spełniają też deu-ref-F002 i deu-ref-F281.
- **Nie znaleziono:** dopasowania do szyfru podstawieniowego (mono-, homo-, pozycyjnego) w 5 językach; do szyfru
  rozwlekłego rodziny Naibbe; do szyfru dyplomatycznego XV w. w badanej siatce; okresowości polialfabetu (test
  nieskalibrowany); cribów w etykietach zodiaku.
- **Żadna z badanych rodzin mechanizmów (serie 17, 19 i 20, profil słowny; seria 20 także profil z efektami wiersza;
  wszystkie z zaliczoną kalibracją, na różnych ziarnach):** podstawienia, Naibbe, kod
  sylabiczny i jednoczęściowy, skróty łacińskie, zapis liczbowy, tablice słowne, kratka, samokopiowanie — 326
  konfiguracji, 5 języków, pule wielu dokumentów.
- **Rodziny złożone i lokalnego podobieństwa (seria 18, opis, kalibracja niezaliczona):** żadna nie jest adekwatna na
  VMS; lokalne podobieństwo F16 VMS leży między regułami wyboru podobnego wariantu (za słabe) a pustymi słowami z
  przeróbek (za silne).
- **Nie odtworzone przez żaden z 326 generatorów serii 16** (opis, kalibracja niezaliczona): lokalne podobieństwo
  sąsiednich słów (F16), powtórzenia sąsiednie (F8), efekty wiersza (F9, F11, F12).
- **Ślepe plamki:** łacina medyczno-scholastyczna z nierozwiniętymi skrótami; VMS ma 2,3–2,5 raza więcej morfów MDL niż
  zasięg mocy dekodera; Alberti z nieregularną zmianą klucza; warianty spoza zarejestrowanych siatek.
- **Brakujące warunki odczytu** (mapa „Astra”): znany mechanizm, crib w znanym miejscu, niezależny weryfikator, znany język.
  Kolejność kart (seria 13) tego nie dostarcza.

## Stan literatury (sprawdzenie arXiv 12 XI 2026 — tylko tytuły i streszczenia, prace nieprzeczytane w całości)

Wyszukiwanie znalazło m.in.: arXiv 2610.34499 („Does the Voynich Manuscript Mean Anything? Calibrated Tests Find Little
Trace of Language”), 2609.20835 („A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis”),
2608.17096 („A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space”), 2604.19762 (C. Parisel, „Layered
Positional and Directional Constraints… Cipher-Like Structure”: kierunek prawo→lewo wewnątrz słów i lewo→prawo na
granicach słów; generator slotowy i kratka Cardana nie odtwarzają czterech sygnatur naraz), 2604.25979 (potwierdzenie
rozróżnienia języków Curriera), 2509.10573 („Directionality of the Voynich Script”), 2610.08861. Pełne teksty nie zostały
przeczytane (limit sesji) — **nic z nich nie wchodzi do wyników tego repozytorium**; to lista do następnej serii.

## Jak odtworzyć każdy krok

| krok | polecenie | czas (2 rdzenie) |
|---|---|---|
| dane | `python -m tools.verify_data` | sekundy |
| 1 | `python -m analysis.run_all --stage train` → commit → `--stage test` | ok. 4 + 4 min |
| 2 | `python -m analysis.run_series2 --stage train` → commit → `--stage test` | ok. 35 + 50 min |
| 3 | `python -m analysis.run_series3 --stage train` → commit → `--stage test` | ok. 3 + 35 min |
| 4 / 5 / 6 | `python -m analysis.run_series4` / `run_series5` / `run_series6` | ok. 20 / 12 / 56 min |
| 7 | `bash tools/reproduce_series7.sh` | ok. 2,5 h (z ilustracjami) |
| 8 | `bash tools/reproduce_series8.sh` | od zera ok. 3 h; z cache krócej |
| 9 | `bash tools/reproduce_series9.sh` | od zera ok. 2 h; z cache ok. 10 min |
| 10 | `bash tools/reproduce_series10.sh` | od zera ok. 1 h; z cache ok. 1 min |
| 11 | `bash tools/reproduce_series11.sh` | od zera ok. 8 h (pokrycie 1 h, kalibracja ok. 6 h); z cache ok. 1 min |
| 12 | `bash tools/reproduce_series12.sh` | od zera ok. 12 h (walidacja ok. 6 h, kalibracja ok. 5,5 h); z cache minuty |
| 13 | `bash tools/reproduce_series13.sh` | od zera ok. 11–12 h (kalibracja A 2 h, HET 2 h, 5000 ziaren 6 h); z cache minuty |
| 14 | `bash tools/reproduce_series14.sh` | od zera ok. 1,5–2 h (kalibracja ok. 1 h, k2ext ok. 15 min); z cache ok. 3 min |
| 15 | `bash tools/reproduce_series15.sh` | od zera ok. 2,5 h (kalibracja ok. 2 h; sieć do IIIF); z cache ok. 10 min |
| 16 | `bash tools/reproduce_series16.sh` | od zera ok. 3–4 h (repliki 16 300 próbek); z cache minuty |
| 17 | `bash tools/reproduce_series17.sh` | od zera ok. 2,5–3 h; z cache minuty |
| 18 | `bash tools/reproduce_series18.sh` | od zera ok. 4,5 h (24 300 próbek replik); z cache ok. 6 min |
| 19 | `bash tools/reproduce_series19.sh` | od zera ok. 2,5 h (16 300 próbek replik); z cache ok. 3 min |
| 20 | `bash tools/reproduce_series20.sh` | od zera ok. 6–12 h zależnie od maszyny (19 560 próbek); z cache minuty |
| 23 | `bash tools/reproduce_series23.sh` | ok. 10 min |
| 27 | `bash tools/reproduce_series27.sh <obrazy> <cache>` | ok. 30–40 min (pobranie 452 MB obrazów osobno: `tools/s27_build_pool.py`) |
| 24 | `bash tools/reproduce_series24.sh` | od zera ok. 1 h dla 80 nowych konfiguracji (wymaga cache serii 20); z cache minuty |
| testy | `PYTHONHASHSEED=0 python -m pytest -q` | 340 testów po serii 26 (1 test serii 7 wymaga `transformers`; bez niego pominięty), ok. 10–15 min; bez `PYTHONHASHSEED=0` testy odmawiają startu |
| krok 0 | `docs/phase0_audit/package/README.md` (wymaga sklonowania starego repozytorium) | ok. 6 min |

Szczegóły każdej serii: `README.md`, `CHANGELOG.md`, rejestracje (`PRE_REGISTRATIONS.md`, `R10_AI_DECIPHERMENT.md`,
`R12_VERBOSE_CRIB.md`, `R13_SERIES9.md`, `R14_SERIES10.md`, `R15_SERIES11.md`, `R16_SERIES12.md`, `R17_SERIES13.md`,
`R18_SERIES14.md`, `R19_SERIES15.md`, `R20_SERIES16.md`, `R21_SERIES17.md`), wyniki negatywne (`negative_results/`).
