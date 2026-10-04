# Wyniki negatywne serii 8 (rejestracja R12, `R12_VERBOSE_CRIB.md`)

Publikowane równie szczegółowo jak pozytywne. Liczby: `results/series8/SUMMARY_S8.md` i pliki JSON obok niego
(`calibration.json`, `vms.json`, `cribs.json`, `decisions.json`, `exploratory_es8_1.json`, `cache/`).
Błędy implementacji i zdarzenia: `IMPLEMENTATION_ERRORS_S8.md` w tym katalogu. Wersja po niezależnej weryfikacji faktów
(poprawki opisane na końcu).

## NS8-1. Dekoder szyfru rozwlekłego nie daje na VMS żadnego dopasowania sekwencyjnego (V1: 0/3 języków, 0/30 przebiegów)

Zastosowany z modelami łaciny, włoskiego i arabskiego (jedynymi, które zaliczyły kalibrację), 5 ziaren × 2 transliteracje.
**Wszystkie 30 wartości G_TEST są ujemne**, czyli tekst VMS po zastosowaniu klucza znalezionego na TRAIN pasuje do modelu
języka **gorzej** niż litery losowane z jego częstości:

| język | τ | G_TEST ZL3b (5 ziaren) | G_TEST IT2a | zgodność odszyfrowań między ziarnami: średnia [min; max par] |
|---|---|---|---|---|
| łacina | 0,071 | −0,523 … −0,478 | −0,500 … −0,450 | 0,313 [0,247; 0,342] |
| włoski | 0,355 | −0,381 … −0,316 | −0,358 … −0,312 | 0,254 [0,212; 0,353] |
| arabski | 0,212 | −0,298 … −0,185 | −0,359 … −0,188 | 0,228 [0,030; 0,534] |

Na TRAIN te same klucze dają G od 0,03 do 0,23 (dopasowanie do tekstu, na którym klucz wyszukano, nie przenosi się na
odłożone folia). Zgodność odszyfrowań TEST między ziarnami jest daleko od progu V2 (0,8): dla łaciny i włoskiego każda
para ziaren daje inne odszyfrowanie; dla arabskiego część par jest zbliżona (4 pary 0,44–0,53), część zupełnie różna
(≤ 0,07). **Położenie względem przebiegów zerowych:** VMS leży daleko poniżej progu τ i poniżej najlepszych przebiegów
zerowych (−0,056 LAT, 0,033 ITA, 0,045 ARA), ale **nie** poniżej wszystkich: dla włoskiego szyfry złego języka K5-HEB
(−0,451) i K5-ARA (−0,375) mają G niższe niż VMS (VMS-ITA −0,381 … −0,312), dla łaciny K5-HEB (−0,448) jest na poziomie
najwyższej wartości VMS-LAT (−0,450); BANANA-V i niezaszyfrowany tekst jawny są niżej. VMS zachowuje się więc dla dekodera
jak szyfr złego języka, nie jak szyfr skalibrowanego języka. Kryteria V1–V4 niespełnione; V5 i H-K3 nieliczone w decyzji
(warunek: V1) — G_TEST permutacji kluczy (V5(ii), liczone dla wszystkich 30 przebiegów, odchylenie D6) wynosi
maksymalnie −0,646. Przykład wyjścia (ZL3b, model włoski, ziarno 1, pierwsze 80 tokenów TEST):
`simacorsirorteveseetasepiserorserociladirairetamorodisirpinleilarilarolaladiriralos…` — ciąg liter o częstościach
włoskich, bez słów.

## NS8-2. Hipoteza „VMS = szyfr rozwlekły rodziny Naibbe” nie została sprawdzona w całym swoim zakresie

1. **VMS leży poza skalibrowanym obszarem dekodera.** Segmentacja MDL tokenów VMS TRAIN daje **≈ 1450–1510 morfów** z rolą
   (U 136–164, P 697–743, S 593–634; 97% typów dzielonych), podczas gdy szyfrogramy kalibracyjne dawały 358–415 (LAT, ITA;
   K4 i K5), 401–433 (DEU), 380–437 (K5 hebrajski) i 583–605 (K5 arabski). Dekoder był sprawdzony na szyfrach o 2,4–4,2 raza
   mniejszej liczbie homofonów, niż wymagałby VMS przy tej segmentacji.
2. **Naibbe z regułami krawędzi wiersza (NAI-L) nie został odzyskany** (opisowa kontrola dodatnia, R12 §3.5): Naibbe
   łaciny dekodowany modelem łaciny daje G_TEST 0,187 (NAI-R, powyżej τ_LAT = 0,071), ale wariant z glifami krawędzi
   dopasowanymi do VMS — **−0,073 (poniżej τ)**, przy 861 jednostkach. Już tak niewielka zmiana mechanizmu w stronę VMS
   wyprowadza szyfr poza moc dekodera.
3. Wynik NS8-1 dotyczy więc tylko szyfrów rozwlekłych podobnych do zbadanych tablic (jedna tablica Naibbe i pięć losowych
   tablic K5 na język), w trzech skalibrowanych językach i przy długości tekstu VMS — **nie znaleziono** takiego szyfru;
   szyfry z większą liczbą homofonów, z regułami pozycyjnymi, z innym podziałem tokenu (więcej niż dwa morfy) albo z
   językami spoza listy pozostają niesprawdzone.
4. Udział tokenów TEST o typie niewidzianym w TRAIN: VMS 0,167 (ZL3b) / 0,171 (IT2a) wobec 0,098–0,115 (LAT, ITA),
   0,140–0,157 (DEU, HEB) i 0,187–0,191 (ARA) w kalibracji — nie odróżnia VMS od skalibrowanych szyfrów (K5 arabski, łamany,
   ma udział wyższy).

## NS8-3. Niemiecki nie zaliczył kalibracji (0/10 przebiegów), hebrajski też (3/5 i brak separacji)

- **DEU:** K4 CER_TEST 0,809–0,880, K5 0,821–0,850; G_TEST od −0,049 do 0,028. W prototypie (połówki korpusu LM) DEU
  był zawodny: w konfiguracji zarejestrowanej 2/3 przypadków z CER ≤ 0,20, w innych konfiguracjach 1/5–3/4 (logi
  `docs/s8_prototypes/logs/p8*.jsonl`; R12 §0.4 podawał 3/4). Prognoza R12 („prawdopodobnie zaliczony”, z zaznaczonym
  w §0.4 ryzykiem) **nie sprawdziła się**. Diagnoza post hoc ES8-1 (nie zmienia decyzji) **dla jednego przebiegu**
  (K4 DEU ziarno 1): cel dekodera jest wyższy dla klucza błędnego (−382 615) niż dla klucza-wyroczni (−388 230), choć 96,6%
  tokenów TRAIN ma przy segmentacji dekodera poprawną liczbę morfów (punkt podziału nie był sprawdzany), a LM dobrze
  przewiduje prawdziwy tekst jawny (G prawdy 1,063; LAT 0,432). W tym przebiegu to problem modelu, nie wyszukiwania;
  pozostałych 9 przebiegów DEU nie diagnozowano. Kandydat na przyczynę (niesprawdzony): kara KL względem unigramów LM —
  odległość Jensena-Shannona rozkładów liter korpusu LM i tekstu jawnego jest dla DEU największa (0,069), ale łacina,
  która kalibrację zaliczyła, ma niewiele mniej (0,056; ITA 0,018) — to osłabia tę hipotezę.
- **HEB:** K5 udany w 3/5 ziaren (CER 0,074–0,089), w dwóch 0,522–0,540; ES8-1 dla ziarna 3: klucz-wyrocznia ma wyższy cel
  (−382 142 > −382 648) — porażka wyszukiwania (ziarna 5 nie diagnozowano). Dodatkowo **(b) niespełnione:** szyfry złego
  języka dekodowane modelem hebrajskim dostają G 0,225–0,252 (najwyżej K5 włoskiego), a udane prawdziwe 0,224–0,247 —
  model hebrajski bez spacji (rząd 3; G prawdy 0,302, najniższe z pięciu języków) nie odróżnia hebrajskiego od
  włoskiego/łaciny przepuszczonych przez ten sam dekoder.
- Hipotezy „VMS = szyfr rozwlekły niemieckiego / hebrajskiego” pozostają **nietestowane** tą metodą, nie odrzucone.

## NS8-4. Etykiety zodiaku nie są stałym kodem dni — H-K1 ODRZUCONA

S1 (odsetek etykiet, których ciąg występuje przy innym znaku): **0,188** (ZL3b, 293 etykiety czytelne) i **0,156**
(IT2a, 295). Zero (zwykłe słowa akapitowe VMS o tych samych długościach): średnio 0,230 / 0,224; etykiety powtarzają się
**nie częściej** niż zwykłe słowa (p_high 0,93 / 0,99; w IT2a rzadziej — p dolnego ogona ≈ 0,007, w ZL3b nieistotnie,
≈ 0,07). Kod deterministyczny (K1) daje S1 = 1,000 we wszystkich 20 replikach mapy mechanizmów. Ustawienia pozycyjne (S2,
maksimum po rotacjach dla par znaków z 30 etykietami): łącznie 6 zgodnych pozycji na 10 par (ZL3b) i 2 na 15 par (IT2a).
Etykiet występujących przy ≥ 2 znakach: 23 (ZL3b) i 19 (IT2a), głównie formy `ot-`/`ok-`; w ZL3b najczęstsze: `otaly`
(5 wystąpień przy 4 znakach), `okal` (4 przy 3), `okeody` i `oky` (po 3 przy 3), `okaly` (4 przy 2). **Ślepa plamka:**
pod homofonią (K2) i Naibbe (K4) ten sam kod dni daje S1 = 0,003 i 0,0003 — H-K1 nie wyklucza numeracji dni zaszyfrowanej
homofonicznie ani rozwlekle; odrzuca tylko stały, deterministyczny kod.

## NS8-5. Nie znaleziono nazw znaków i miesięcy jako izomorfów na ich stronach — H-K2 niedodatnia w 20/20 testach

Wszystkie 10 list (GLOSS, LAT-S, LAT-M, ITA-S, ITA-M, DEU-S, DEU-M, HEB-S, HEB-M, ARA-S) zaliczyło kalibrację (P1 20/20,
N1 0/20) i zostało zastosowanych do VMS w jednostkach U1 i U2. Największe M = 4 (HEB-S, HEB-M, ARA-S — krótkie słowa),
najmniejsze p (ZL3b) 0,312 (ARA-S, U1) i 0,429 (GLOSS, U1); po Holmie wszystkie p = 1,0. Jeden spójny klucz
słowo-w-słowo nie objaśnia więcej znaków niż przy nazwach przypisanych losowo innym stronom. **Moc i ślepe plamki (z
kalibracji):** przy nazwie na każdej z 10 stron i kodzie słowo-w-słowo 20/20; przy nazwie tylko na 5 stronach (P2) 20/20
dla list łacińskopisanych, ale HEB-S 4/20, HEB-M 6/20, ARA-S 0/20; pod homofonią K2 od 0/20 do 12/20 (DEU-M); pod Naibbe
(B1-K4) 0/20 dla każdej listy łacińskopisanej. Wynik ujemny dotyczy więc w zakresie pełnej mocy tylko kodu słowo-w-słowo
z nazwą znaku/miesiąca na (prawie) każdej stronie.

## NS8-6. H-K3 (criby w odszyfrowaniu) i V5 nie były liczone w decyzji

Warunkiem było spełnienie V1 (V5) i V1–V5 (H-K3) przez któryś język; żaden nie spełnił V1. Kalibracja H-K3 również nie
była uruchamiana. (Wartości G permutacji kluczy z V5(ii) policzono opisowo — NS8-1.) Mapa warunków „Astra” ma więc w
kolumnie VMS: brak mechanizmu, brak cribu, brak weryfikatora.

## NS8-7. Zastrzeżenia do samej metody (ujawnione w trakcie)

- **Wyszukiwanie klucza jest zawodne:** w prototypie pojedynczy restart wyżarzania trafiał w poprawny klucz z
  prawdopodobieństwem od 0 do ~100% zależnie od przypadku (R12 §0.4); poprawny klucz miał wyższy cel niż „płynne nonsensy”
  w każdym zbadanym przypadku poza ES8-1 DEU (NS8-3). W przebiegach rejestrowanych dekoder (16 wyżarzań + 2 × parallel
  tempering) odzyskał 25/25 szyfrów kalibracyjnych LAT, ITA, ARA, ale 3/5 HEB i 0/10 DEU, a opisowa kontrola NAI-L dała
  G poniżej τ (NS8-2). Dla VMS: ujemne G nie jest artefaktem pojedynczego restartu (18 prób na przebieg, 5 ziaren,
  2 transliteracje), ale moc nie jest pełna.
- **Miara G i nulle dla HEB:** szyfry złego języka dekodowane modelem hebrajskim dostają G 0,225–0,252, porównywalne
  z prawdziwymi — G pod słabym modelem języka nie jest swoista.
- **Łacina:** τ = 0,071 jest niskie, bo model łaciny (Pliniusz NH XVI, 52 641 liter) słabo przewiduje Gesta + Apicius
  (G prawdy 0,432). Prawdziwe dekodowania łaciny mają G 0,199–0,332, VMS −0,523 … −0,450.

## NS8-8. Prognozy zapisane przed obliczeniem a wyniki

| prognoza (R12 §7) | wynik |
|---|---|
| kalibracja zaliczona dla ITA i ARA | trafna |
| prawdopodobnie zaliczona dla DEU i LAT | LAT trafna; **DEU chybiona** (0/10) |
| HEB niezaliczony ((a) przez nieprzewidywalność hebrajskiego bez spacji) | **częściowo trafna**: (a) niezaliczone (3/5), ale odzysk bywa możliwy (CER ≈ 0,08), a przynajmniej w jednym diagnozowanym przypadku zawiodło wyszukiwanie; słaba przewidywalność (G prawdy 0,302) zgadza się z niezaliczonym (b) |
| VMS: V1 niespełnione dla wszystkich ℓ | trafna (G_TEST < 0 we wszystkich 30 przebiegach) |
| H-K2: kalibracja zaliczona dla wszystkich list | trafna |
| H-K1 ODRZUCONA (S1 < 0,5) | trafna |
| H-K2 niedodatnia dla wszystkich list | trafna |
| wniosek 2 | trafna |

## Poprawki po niezależnej weryfikacji faktów (2026-10-04)

Pierwsza wersja tego pliku twierdziła, że VMS leży poniżej wszystkich nielosowych przebiegów zerowych (fałsz dla włoskiego,
na granicy dla łaciny) i nazywała tekst naturalny „losowym”; podawała liczby wystąpień etykiet jako liczby znaków; mówiła
„wyklucza” tam, gdzie wynik to „nie znaleziono w zakresie mocy”; zawyżała wynik prototypu DEU (3/4–4/5); opisywała
96,6% jako poprawność segmentacji; uogólniała ES8-1 z jednego przebiegu na język; pomijała łacinę w porównaniu
odległości JS i nieudaną kontrolę NAI-L. Wszystko poprawione wyżej.
