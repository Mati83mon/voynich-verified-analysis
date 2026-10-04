# Wyniki negatywne serii 8 (rejestracja R12, `R12_VERBOSE_CRIB.md`)

Publikowane równie szczegółowo jak pozytywne. Liczby: `results/series8/SUMMARY_S8.md` i pliki JSON obok niego
(`calibration.json`, `vms.json`, `cribs.json`, `decisions.json`, `exploratory_es8_1.json`, `cache/`).
Błędy implementacji i zdarzenia: `IMPLEMENTATION_ERRORS_S8.md` w tym katalogu.

## NS8-1. Dekoder szyfru rozwlekłego nie daje na VMS żadnego dopasowania sekwencyjnego (V1: 0/3 języków, 0/30 przebiegów)

Zastosowany z modelami łaciny, włoskiego i arabskiego (jedynymi, które zaliczyły kalibrację), 5 ziaren × 2 transliteracje.
**Wszystkie 30 wartości G_TEST są ujemne**, czyli tekst VMS po zastosowaniu klucza znalezionego na TRAIN pasuje do modelu
języka **gorzej** niż litery losowane z jego częstości:

| język | τ | G_TEST ZL3b (5 ziaren) | G_TEST IT2a | zgodność odszyfrowań między ziarnami |
|---|---|---|---|---|
| łacina | 0,071 | −0,523 … −0,478 | −0,500 … −0,450 | 0,313 |
| włoski | 0,355 | −0,381 … −0,316 | −0,358 … −0,312 | 0,254 |
| arabski | 0,212 | −0,298 … −0,185 | −0,359 … −0,188 | 0,228 |

Na TRAIN te same klucze dają G od 0,03 do 0,23 (dopasowanie do tekstu, na którym klucz wyszukano, nie przenosi się na
odłożone folia). Zgodność odszyfrowań TEST między ziarnami 0,23–0,31 (próg V2: 0,8): każde ziarno znajduje inny „klucz”.
Najgorszy przebieg zerowy w kalibracji tych języków miał G_TEST = −0,056 (LAT), 0,033 (ITA), 0,045 (ARA) — VMS leży
**poniżej** wszystkich przebiegów zerowych tych języków poza losowymi (BANANA-V, tekst naturalny). Kryteria V1–V4
niespełnione; V5 i H-K3 nieliczone (warunek: V1). Przykład wyjścia (ZL3b, model włoski, ziarno 1, pierwsze 80 tokenów
TEST): `simacorsirorteveseetasepiserorserociladirairetamorodisirpinleilarilarolaladiriralos…` — ciąg liter o
częstościach włoskich, bez słów.

## NS8-2. Hipoteza „VMS = szyfr rozwlekły rodziny Naibbe” nie została sprawdzona w całym swoim zakresie — VMS leży poza skalibrowanym obszarem dekodera

Segmentacja MDL tokenów VMS TRAIN daje **≈ 1450–1510 morfów** z rolą (U 136–164, P 697–743, S 593–634; 97% typów
dzielonych), podczas gdy szyfrogramy kalibracyjne dawały 358–415 (LAT, ITA; K4 i K5), 401–433 (DEU), 380–437 (K5
hebrajski) i 583–605 (K5 arabski). Dekoder był więc sprawdzony na szyfrach o 2,4–4,2 raza mniejszej liczbie homofonów niż ta, której
wymagałby VMS przy tej segmentacji. Wynik NS8-1 wyklucza w praktyce tylko szyfry rozwlekłe o tablicach tej skali co Naibbe
i K5, w trzech skalibrowanych językach i przy długości tekstu VMS — nie szyfry z większą liczbą homofonów, z innym
podziałem tokenu (więcej niż dwa morfy, inny kierunek), ani z językami spoza listy. Udział tokenów TEST o typie
niewidzianym w TRAIN: VMS 0,167 (ZL3b) / 0,171 (IT2a) wobec 0,098–0,115 (LAT, ITA), 0,140–0,157 (DEU, HEB) i 0,19 (ARA)
w kalibracji.

## NS8-3. Niemiecki nie zaliczył kalibracji (0/10 przebiegów), hebrajski też (3/5 i brak separacji)

- **DEU:** K4 CER_TEST 0,809–0,880, K5 0,821–0,850; G_TEST od −0,049 do 0,028. W prototypie (połówki korpusu LM) DEU
  dawał CER 0,06–0,11 w 3/4–4/5 przypadków — prognoza R12 („prawdopodobnie zaliczony”) **nie sprawdziła się**.
  Diagnoza post hoc ES8-1 (nie zmienia decyzji): dla K4 DEU ziarno 1 **cel dekodera jest wyższy dla klucza błędnego**
  (−382 615) niż dla klucza-wyroczni (−388 230), mimo że segmentacja jest w 96,6% poprawna i LM dobrze przewiduje
  prawdziwy tekst jawny (G prawdy 1,063, wyżej niż LAT 0,432). To problem modelu, nie wyszukiwania; kandydat na
  przyczynę (niesprawdzony): kara KL względem unigramów LM — rozkład liter tekstu jawnego DEU najbardziej odbiega od
  korpusu LM (odległość Jensena-Shannona 0,069 wobec 0,018 dla ITA), więc kara „karze” prawdziwy klucz.
- **HEB:** K5 udany w 3/5 ziaren (CER 0,074–0,089), w dwóch 0,52–0,54; ES8-1 dla ziarna 3: klucz-wyrocznia ma wyższy cel
  (−382 142 > −382 648) — porażka wyszukiwania. Dodatkowo **(b) niespełnione:** szyfry złego języka dekodowane modelem
  hebrajskim dostają G do 0,252 (K5 włoskiego), a udane prawdziwe 0,224–0,247 — model hebrajski bez spacji (rząd 3) nie
  odróżnia hebrajskiego od włoskiego/łaciny przepuszczonych przez ten sam dekoder. Prognoza R12 („HEB niezaliczony”)
  sprawdziła się formalnie, ale z innego powodu niż zakładałem („nieprzewidywalność hebrajskiego”): w ustawieniu
  zarejestrowanym odzysk bywa możliwy (CER ≈ 0,08), zawodzi niezawodność i swoistość.
- Hipotezy „VMS = szyfr rozwlekły niemieckiego / hebrajskiego” pozostają **nietestowane** tą metodą, nie odrzucone.

## NS8-4. Etykiety zodiaku nie są stałym kodem dni — H-K1 ODRZUCONA

S1 (odsetek etykiet, których ciąg występuje przy innym znaku): **0,188** (ZL3b, 293 etykiety czytelne) i **0,156**
(IT2a, 295). To mniej niż dla zwykłych słów akapitowych o tych samych długościach (zero: średnio 0,230 / 0,224;
p_high 0,93 / 0,99 — etykiety powtarzają się **rzadziej** niż losowe słowa VMS). Kod deterministyczny (K1) daje S1 = 1,000
we wszystkich 20 replikach mapy mechanizmów. Ustawienia pozycyjne (S2, maksimum po rotacjach dla par znaków z 30
etykietami): łącznie 6 zgodnych pozycji na 10 par (ZL3b) i 2 na 15 par (IT2a). Powtarzające się etykiety to głównie
formy `ot-`/`ok-` (`otaly` ×5, `okal` ×4, `okaly` ×4, `okeody` ×3, `oky` ×3, …). **Ślepa plamka:** pod homofonią (K2)
i Naibbe (K4) ten sam kod dni daje S1 = 0,003 i 0,0003 — H-K1 nie wyklucza numeracji dni zaszyfrowanej homofonicznie
ani rozwlekle; wyklucza tylko stały, deterministyczny kod.

## NS8-5. Nazwy znaków i miesięcy nie występują jako izomorfy na swoich stronach — H-K2 niedodatnia w 20/20 testach

Wszystkie 10 list (GLOSS, LAT-S, LAT-M, ITA-S, ITA-M, DEU-S, DEU-M, HEB-S, HEB-M, ARA-S) zaliczyło kalibrację (P1 20/20,
N1 0/20) i zostało zastosowanych do VMS w jednostkach U1 i U2. Największe M = 4 (HEB-S, HEB-M, ARA-S — krótkie słowa),
najmniejsze p (ZL3b) 0,312 (ARA-S, U1) i 0,429 (GLOSS, U1); po Holmie wszystkie p = 1,0. Znaki objaśnione jednym
kluczem słowo-w-słowo: nie więcej niż dla nazw przypisanych losowo innym stronom. **Ślepe plamki (z kalibracji):** pod
Naibbe (B1-K4) wykrycie 0/20 dla każdej listy łacińskopisanej; pod homofonią K2 od 0/20 do 12/20 (DEU-M); przy cribie
tylko na 5 stronach (P2) moc spada dla krótkich słów: HEB-S 4/20, HEB-M 6/20, ARA-S 0/20. H-K2 wyklucza więc
(w zakresie mocy) tylko kod słowo-w-słowo z nazwą znaku/miesiąca na każdej stronie.

## NS8-6. H-K3 (criby w odszyfrowaniu) i V5 nie były liczone

Warunkiem było spełnienie V1 (V5) i V1–V5 (H-K3) przez któryś język; żaden nie spełnił V1. Kalibracja H-K3 również nie
była uruchamiana. Mapa warunków „Astra” ma więc w kolumnie VMS: brak mechanizmu, brak cribu, brak weryfikatora.

## NS8-7. Zastrzeżenia do samej metody (ujawnione w trakcie)

- **Wyszukiwanie klucza jest zawodne:** pojedynczy restart wyżarzania trafiał w poprawny klucz z prawdopodobieństwem od 0
  do ~100% zależnie od przypadku; poprawny klucz ma wyższy cel niż „płynne nonsensy” w każdym zbadanym przypadku z
  wyjątkiem DEU (NS8-3). Dekoder w wersji zarejestrowanej (16 wyżarzań + 2 × parallel tempering) zaliczył 25/25 przebiegów
  LAT, ITA, ARA, ale 3/5 HEB. Dla VMS oznacza to, że ujemne G nie jest artefaktem pojedynczego restartu (18 prób na
  przebieg, 5 ziaren, 2 transliteracje), ale też że moc nie jest pełna.
- **Miara G i nulle dla HEB:** szyfry złego języka dekodowane modelem hebrajskim dostają G porównywalne z prawdziwymi
  (0,23–0,25) — G pod słabym modelem języka nie jest swoista.
- **Łacina:** τ = 0,071 jest niskie, bo model łaciny (Pliniusz NH XVI, 52 641 liter) słabo przewiduje Gesta + Apicius
  (G prawdy 0,432). Prawdziwe dekodowania łaciny mają G 0,199–0,332, VMS −0,52…−0,45.

## NS8-8. Prognozy zapisane przed obliczeniem a wyniki

| prognoza (R12 §7) | wynik |
|---|---|
| kalibracja zaliczona dla ITA i ARA | trafna |
| prawdopodobnie zaliczona dla DEU i LAT | LAT trafna; **DEU chybiona** (0/10) |
| HEB niezaliczony (nieprzewidywalność bez spacji) | formalnie trafna, **uzasadnienie chybione** (NS8-3) |
| VMS: V1 niespełnione dla wszystkich ℓ | trafna (G_TEST < 0 we wszystkich 30 przebiegach) |
| H-K2: kalibracja zaliczona dla wszystkich list | trafna |
| H-K1 ODRZUCONA (S1 < 0,5) | trafna |
| H-K2 niedodatnia dla wszystkich list | trafna |
| wniosek 2 | trafna |
