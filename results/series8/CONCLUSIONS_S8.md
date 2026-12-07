# Seria 8 (rejestracja R12, `R12_VERBOSE_CRIB.md`) — wnioski

> **Dopisek serii 11 (2026-12-07):** aktualny status każdego wyniku tej serii (etykieta, siła kalibracji, niezależność danych, dopuszczalny wniosek) — [`results/series11/STATUS_TABLE.md`](../series11/STATUS_TABLE.md); poprawione sformułowania — [`results/series11/TERMINOLOGY_ERRATA.md`](../series11/TERMINOLOGY_ERRATA.md). Tekst poniżej jest zapisem historycznym; gdzie mówi „VMS nie zachowuje się jak…”, obowiązuje „solver/dekoder nie odzyskał … w skalibrowanych warunkach”.

Liczby: [`SUMMARY_S8.md`](SUMMARY_S8.md) (generowane z JSON) i pliki JSON w tym katalogu (`calibration.json`, `vms.json`,
`cribs.json`, `decisions.json`, `exploratory_es8_1.json`; każdy przebieg dekodera w `cache/A/`, każdy test H-K2 w
`cache/B/`; H-K1 tylko w `cribs.json`). Chronologia w git: rejestracja `3ff24b2` (14:13 UTC) → kod i odchylenia D1–D8
`13b8955` (14:23) → start kalibracji (14:23:42; przerwana ok. 15:15, wznowiona 16:26 po `a89cd6a`) → ES8-1 zapisane w R12
`9f2ece8` (16:37:19, przed przebiegami zerowymi i VMS) → wyniki kalibracji `82e21d6` (17:59, przed VMS) → wyniki VMS
`d9560cd` (18:23) → odchylenie D9 `49f0a40` (18:57; po kalibracji H-K2 dla 7 list i po H-K1, przed wynikami H-K2 na VMS)
→ criby `aae27c3` (19:12). Kolejność commitów jest w git; to, że R12 powstało przed napisaniem kodu (kod zacommitowany
10 min po rejestracji), deklaruję — git tego nie dowodzi. Wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S8.md`](../../negative_results/NEGATIVE_RESULTS_S8.md); zdarzenia i błędy:
[`negative_results/IMPLEMENTATION_ERRORS_S8.md`](../../negative_results/IMPLEMENTATION_ERRORS_S8.md).

## Wniosek końcowy (reguła R12 §6)

**2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Dekoder szyfru rozwlekłego (VD) przeszedł kalibrację dla łaciny, włoskiego i arabskiego i został zastosowany do VMS w
30 przebiegach (3 języki × 5 ziaren × ZL3b/IT2a). W żadnym przebiegu VMS nie osiągnął progu τ; wszystkie G_TEST są ujemne.
Wszystkie 10 list cribów zaliczyło kalibrację i zostało zastosowanych do VMS; żaden test nie jest dodatni. Żaden wynik nie
jest odczytem.

## Co metody wykryły (o metodach i o tekście)

1. **Naibbe łaciny i włoskiego oraz uogólniony szyfr rodziny Naibbe w łacinie, włoskim i arabskim dają się złamać bez
   klucza na długości VMS** (metoda A, kalibracja): dekoder bez znajomości tablic odzyskał tekst jawny TEST z błędem
   znakowym 0,053–0,080 (Naibbe włoski) i 0,063–0,074 (Naibbe łaciński), 5/5 ziaren każdy (19 136 tokenów TRAIN, 15 690
   TEST), a dla szyfru z losowymi tablicami (K5) 0,014–0,026 (włoski), 0,031–0,058 (łacina), 0,030–0,039 (arabski).
   Prawdziwe szyfry oddzielają się od wszystkich przebiegów zerowych (tekst losowy, tekst niezaszyfrowany, Naibbe łaciny,
   szyfry złego języka, model z przetasowanymi literami). **Granice:** Naibbe i K5 niemieckiego — 0/10; K5 hebrajskiego
   — 3/5; Naibbe łaciny z regułami krawędzi wiersza (NAI-L, kontrola opisowa) — nieodzyskany (G −0,073 < τ). To wynik
   metodologiczny: przy znanej strukturze (unigram / prefiks + sufiks) i dobrym modelu języka rodzina Naibbe jest przy tej
   długości tekstu kryptoanalitycznie słaba — ale nie dla każdego języka i nie po dodaniu reguł pozycyjnych.
2. **VMS nie zachowuje się jak szyfr rodziny Naibbe w łacinie, włoskim ani arabskim** (w zakresie mocy dekodera):
   G_TEST od −0,523 do −0,185, daleko poniżej progów τ (0,071 / 0,355 / 0,212) i poniżej najlepszych przebiegów zerowych;
   dla dekodera VMS wygląda jak szyfr złego języka (dla włoskiego dwa takie szyfry mają G niższe niż VMS). Klucze z
   różnych ziaren dają różne odszyfrowania (zgodność średnio 0,23–0,31; dla arabskiego część par 0,44–0,53). Odszyfrowanie
   wygląda jak ciąg liter o właściwych częstościach, bez słów (przykład w NS8-1).
3. **Morfologia tokenów VMS wymaga znacznie więcej morfów niż zbadane szyfry** (opisowo): segmentacja MDL dzieli 97% typów
   VMS na prefiks + sufiks i potrzebuje ≈ 1450–1510 różnych morfów; Naibbe ≈ 360–385 (łacina, włoski) i 401–432 (niemiecki),
   K5 dla arabskiego 583–605. Udział tokenów TEST o typie niewidzianym w TRAIN (VMS 0,167 / 0,171) tego nie różnicuje
   (K5 arabski 0,19).
4. **Etykiety nimf zodiaku nie są stałym kodem dni** (H-K1): tylko 18,8% (ZL3b) i 15,6% (IT2a) etykiet występuje także
   przy innym znaku — nie więcej niż dla zwykłych słów VMS o tych samych długościach (23,0% / 22,4%). Powtarzają się
   głównie formy `ot-`/`ok-` (np. `otaly`: 5 wystąpień przy 4 znakach; `okal`: 4 przy 3).
5. **Nie znaleziono nazw znaków zodiaku i miesięcy zapisanych słowo-w-słowo na ich stronach** (H-K2): dla żadnej z 10 list
   (nazwy miesięcy z dopisków łacińskim pismem, łacina, włoski, niemiecki — znaki i miesiące, hebrajski — znaki i miesiące,
   arabski — znaki) jeden spójny klucz nie wyjaśnia więcej stron niż przy nazwach przypisanych losowo innym stronom
   (p_Holm = 1,0 we wszystkich 20 testach). Pełna moc testu dotyczy nazw obecnych na (prawie) każdej stronie.

## Czego metody nie wykryły / czego nie sprawdziły

1. **Odczytu.** V1 niespełnione dla 3/3 języków; V5 (losowe odpowiedniki) i V6/H-K3 (weryfikator z cribów) nieliczone
   w decyzji (warunek V1).
2. **Niemieckiego i hebrajskiego.** DEU: 0/10 przebiegów kalibracyjnych z CER ≤ 0,20; w jedynym zdiagnozowanym przebiegu
   (ES8-1, post hoc) cel dekodera nagradza błędny klucz. HEB: 3/5 i brak separacji od szyfrów złego języka; w jedynym
   zdiagnozowanym przebiegu zawiodło wyszukiwanie. Te dwie hipotezy pozostają **nietestowane**, nie odrzucone.
3. **Szyfrów rozwlekłych o większej liczbie homofonów** niż w kalibracji (VMS wymagałby ≈ 1500 morfów), z regułami
   pozycyjnymi (już NAI-L nie został odzyskany), o innym podziale tokenu niż ≤ 2 morfy, ani języków spoza listy.
4. **Numeracji dni lub nazw zaszyfrowanych homofonicznie albo rozwlekle** — H-K1 i H-K2 ich nie widzą lub widzą słabo
   (ślepe plamki zmierzone w kalibracji: Naibbe 0/20 wykryć, homofonia K2 0–12/20), ani nazw obecnych tylko na części
   stron w hebrajskim i arabskim (moc 0–6/20).

## Czego nie wolno wnioskować

- Z ujemnego G — że VMS nie jest szyfrem rozwlekłym w ogóle (tylko: nie znaleziono go w ramach zbadanych tablic, języków
  i długości).
- Z braku izomorfów nazw — że na stronach zodiaku nie ma nazw znaków czy miesięcy (test widzi tylko kod słowo-w-słowo).
- Z niepowtarzalności etykiet — że etykiety nie są nazwami gwiazd lub dni (odrzucony jest tylko stały kod).
- Z nazw miesięcy pismem łacińskim — czegokolwiek o języku tekstu VMS (dopisek innej ręki, odczyty niepewne).
- Z tego, że Naibbe „da się złamać” — że VMS nie jest Naibbe-podobny z innymi tablicami lub regułami (NS8-2).

## Tabela: twierdzenie → wymagany dowód → uzyskany dowód → werdykt

| twierdzenie | wymagany dowód (R12) | uzyskany dowód | werdykt |
|---|---|---|---|
| VD łamie szyfry rodziny Naibbe na długości VMS w języku ℓ | §3.5 (a) i (b) | LAT, ITA, ARA: (a) 5/5 w każdej rodzinie, (b) tak; DEU (a) 0/10; HEB (a) 3/5, (b) nie | **potwierdzone dla LAT, ITA, ARA**; DEU, HEB — nie |
| VMS jest szyfrem rozwlekłym w języku ℓ (kandydat) | V1–V7 | V1–V4 niespełnione dla LAT, ITA, ARA (G_TEST < 0 w 30/30) | **niepotwierdzone** |
| etykiety zodiaku to stały kod dni | H-K1 ZGODNA | S1 = 0,188 / 0,156 < 0,5 | **odrzucone** |
| nazwy znaków/miesięcy zaszyfrowane słowo-w-słowo na swoich stronach | H-K2 dodatnia | 0/20 testów; p_Holm = 1,0 | **niepotwierdzone** |
| odszyfrowanie VD zawiera nazwy znaków na właściwych stronach | H-K3 dodatni | nieliczony (brak V1) | **nie dotyczy** |

## Mapa warunków przypadków „Astra” (2026) — których VMS nie spełnia

| warunek | Enigma MVUEH (1941, złamana 2026) | ADFGVX (1918, złamana 2026) | VMS po serii 8 |
|---|---|---|---|
| znany mechanizm (skończona przestrzeń kluczy, symulator) | tak: Enigma Wehrmachtu, wirniki znane | tak: ADFGVX, klucz z akt | **nie**: rodzina Naibbe badana tylko jako hipoteza; dekoder skalibrowany dla 3 języków; na VMS brak dopasowania |
| crib w znanym miejscu | „ROSENOW ROSENOW” (nazwa miejscowości) | słowo-klucz z akt | **nie**: etykiety zodiaku nie są stałym kodem (H-K1), nazw znaków/miesięcy nie znaleziono jako izomorfów (H-K2); dopiski miesięcy są innej ręki |
| weryfikator niezależny | jednoznaczny tekst niemiecki | dziennik HMS Canterbury | **nie**: brak zapisu zewnętrznego treści; weryfikator z cribów (H-K3) nieliczony |
| znany język tekstu jawnego | niemiecki | niemiecki | **nie**: 5 kandydatów; 3 sprawdzone bez wyniku, 2 nietestowane |
| metadane (data, nadawca, sieć) | tak | tak | **częściowo**: datowanie pergaminu, proweniencja — bez treści |

Interpretacja (poza testami serii): w obu przypadkach „Astra” rozstrzygające były znany mechanizm i crib; samo
przeszukiwanie (symulator, bomba) było techniką standardową. VMS nie dostarcza żadnego z tych warunków, więc sama moc
obliczeniowa ich nie zastąpi — potrzebny byłby nowy materiał (np. tekst jawny odpowiadający fragmentowi, klucz albo glosa
w piśmie VMS z odpowiednikiem w znanym języku).

## Prognozy zapisane przed obliczeniem a wyniki

Trafne: kalibracja ITA, ARA, LAT; V1 niespełnione wszędzie; H-K1 odrzucona; H-K2 niedodatnia; wniosek 2. Chybiona:
DEU (R12 §7: „prawdopodobnie zaliczona”, z ryzykiem zaznaczonym w §0.4 — wynik 0/10). Częściowo trafna: HEB
(niezaliczony, ale odzysk bywa możliwy). Szczegóły: NS8-8.

## Ograniczenia

1. TEST VMS był używany do ewaluacji w seriach 1–7 (nigdy do dopasowania modeli tej serii).
2. Parametry dekodera (siatka restartów, parallel tempering, kara KL, liczba iteracji) ustalone na prototypie z danymi
   nierejestrowanymi (połówki korpusów LM; R12 §0.4) — wybór był kilkukrotnie poprawiany po porażkach na tych danych.
3. Model łaciny mały (Pliniusz NH XVI, 52 641 liter): τ_LAT = 0,071.
4. Etap kalibracji przerwany przez limit sesji i wznowiony z cache (I1); przeszukiwanie H-K2 wymienione na równoważne (D9).
5. Odczyty nazw miesięcy (lista GLOSS) z literatury (Schwerdtfeger via Bax 2014), nie z własnej paleografii.
6. ES8-1 jest post hoc i obejmuje po jednym przebiegu DEU i HEB; jej wyjaśnienie porażki DEU (kara KL przy innym
   rozkładzie liter) jest hipotezą, którą osłabia łacina (podobna odległość JS, kalibracja zaliczona).
7. R12 §1 podaje dla NAI-R/NAI-L obcięcie do 19 136 / 15 690 tokenów; faktycznie (obcięcie do całych akapitów, jak w R11)
   19 166 / 15 814. R12 §11 wymienia `nulls.json` — przebiegi zerowe są w `calibration.json`.
