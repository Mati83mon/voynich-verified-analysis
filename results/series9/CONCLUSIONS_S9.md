# Seria 9 (rejestracja R13, `R13_SERIES9.md`) — wnioski

Liczby: [`SUMMARY_S9.md`](SUMMARY_S9.md) (generowane z JSON) i pliki JSON w tym katalogu (`lm_audit.json`,
`p1_calibration.json`, `p1_vms.json`, `quire/{train,test}/`, `units_3a.json`, `decisions.json`, `resume_check.json`;
każdy przebieg dekodera w `cache/A9/` i `cache/m3/`, każdy test okresowości w `cache/p1/`, każda segmentacja MDL w
`cache/u3a/`). Chronologia w git (UTC, 4 X 2026): ocena planów i rejestracja `56890bd` (21:22) → kod Fazy 0.5 + D1
`b4df871` (21:30) → kod planów 1, 5, 3a + D2 `40c44c4` (21:41) → wyniki Fazy 0.5 (PK2) `b687f20` (23:22; etap przerwany
restartem kontenera ok. 23:05 i wznowiony z cache) → kalibracja planu 1 `d6807e2` (23:40, przed VMS) → VMS planu 1
`b66c754` (23:41) → podział po składkach i TRAIN `4fc2671` (23:46) → D3 `ffae23d` (23:50) → TEST planu 5 `5422db8`
(23:55) → plan 3a `56878ab` (23:56) → decyzja `9ff7e15` (23:57). Kolejność commitów jest w git; to, że R13 powstało
przed napisaniem kodu (kod zacommitowany 8 min po rejestracji), deklaruję — git tego nie dowodzi. Ocena planów (Faza 0):
[`PLAN_S9.md`](../../PLAN_S9.md). Wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S9.md`](../../negative_results/NEGATIVE_RESULTS_S9.md); zdarzenia i błędy:
[`negative_results/IMPLEMENTATION_ERRORS_S9.md`](../../negative_results/IMPLEMENTATION_ERRORS_S9.md).

## Wniosek końcowy (reguła R13 §E)

**2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Metody zastosowane do VMS po zaliczonej kalibracji: dekoder VD z nowym modelem łaciny średniowiecznej LAT-D (10
przebiegów: 5 ziaren × ZL3b/IT2a) i potok serii 1 na podziale po składkach. Żaden kandydat nie spełnił kryteriów V
(V1 niespełnione; strażnik wielokrotności niespełniony). Test okresowości (plan 1) nie zaliczył kalibracji i nie był
stosowany do VMS; bramka planu 3 (3a) nie otworzyła się dla żadnego inwentarza, więc etap 3b nie był uruchamiany.
Żaden wynik nie jest odczytem.

## Co metody wykryły

1. **Model łaciny serii 8 (Pliniusz, LAT-P) jest poza domeną tekstów średniowiecznych** (m1). Entropia krzyżowa na
   odłożonych rękopisach: LAT-P 4,308 (HM, scholastyka/medycyna) i 3,897 bit/symbol (HU, łacina literacka XV w.),
   model łaciny średniowiecznej LAT-D 3,710 i 3,465 (różnice 0,598 i 0,432). Na tekście kalibracyjnym GA różnica jest
   mała (3,590 vs 3,511). G prawdy (dopasowanie sekwencyjne ponad częstości liter) na HM pod LAT-P jest **ujemne**
   (−0,246), pod LAT-D 0,324.
2. **Nowy model LAT-D zaliczył pełną kalibrację R12** (m4): K4 (Naibbe) CER_TEST 0,052–0,067, K5 0,023–0,030 (5/5
   ziaren w obu rodzinach); min G udanych 0,424 > max G przebiegów zerowych 0,126; τ = 0,275 (LAT-P: 0,071).
   Naibbe łaciny opisowo: NAI-R 0,484 (> τ), NAI-L 0,225 (< τ) — jak w serii 8 NAI-L nie wygląda na „rozwiązany”.
3. **Z LAT-D VMS nadal nie wygląda na szyfr rodziny Naibbe łaciny** (m5): G_TEST VMS ZL3b od −0,074 do −0,030,
   IT2a od −0,070 do −0,025 (10/10 ujemnych; seria 8 z LAT-P: ZL3b od −0,523 do −0,478); mediana ZL3b −0,052 < τ
   i < max G przebiegów zerowych wszystkich modeli łaciny (0,126). VMS leży w zakresie przebiegów zerowych „złego języka”
   (np. WL-K5-HEB −0,043, WL-K4-DEU −0,010), powyżej BANANA-V (−0,382…−0,696) i NAT (−0,601). Zgodność odszyfrowań
   między ziarnami 0,369; morfy VMS 1462–1487.
4. **Wyniki serii 1 na podziale po składkach** (plan 5; TEST = jedna składka T, 31% tokenów): w hipotezach w centrum
   replikacja 4/6 porównywalnych — H1b, H1c, H4, H12b dodatnie jak w serii 1. Zmieniły kategorię H1a (niedodatnia →
   dodatnia) i H12a (dodatnia → niedodatnia); obie zmiany wynikają z kontroli ujemnych, nie z wielkości efektu: H1a —
   kontrola BANANA p 0,021 w serii 1, 0,097 na składkach (E 4,991 → 11,674); H12a — NULL-SHUF p 0,477 → 0,008 przy dLL
   0,364 → 0,372. H11 na tym podziale nieobliczalna (TEST ma jedną sekcję; D3). Pozostałe hipotezy (H3, H5a/b, H6–H9)
   — te same kategorie; prawa Stalneckera H10: 5/5 nadal specyficzne dla VMS.
5. **Kalibracja testu okresowości** (plan 1) pokazała jego zasięg: szyfry Vigenère'a p ∈ {3, 7, 13, 26} z kluczem od
   początku akapitu wykrywane 18–20/20 w każdym z pięciu języków (wariant C i W); Alberti z obrotem co 5 lub 15 liter
   i Alberti resetowany w wierszu — 19–20/20; C-MONO wariant C 0/20 we wszystkich językach. Test nie przeszedł jednak
   kontroli ujemnych (pkt 1 następnej sekcji).
6. **Liczba morfów MDL VMS nie zależy od inwentarza jednostek** (3a): ZL3b 1494 / 1491 / 1474, IT2a 1472 / 1449 / 1472
   (U1 / U2 / U3) wobec maksimum szyfrów kalibracyjnych 601 / 611 / 636 — stosunek 2,31–2,49 przy progu 1,2.

## Czego metody nie wykryły / czego nie sprawdziły

1. **Okresowości polialfabetycznej — nie sprawdzono na VMS.** Żadna para (wariant, jednostki) nie zaliczyła kalibracji:
   wariant C wykrył „okresowość” w NAI-L (Naibbe z regułami krawędzi wiersza; p = 0,0100 w U1, 0,0050 w U2), czyli
   reaguje na strukturę krawędzi wiersza, której zero (tasowanie słów w wierszu) nie zachowuje; wariant W dał 2/20
   fałszywych wykryć dla C-MONO w ITA (próg ≤ 1/20). Opisowo: D VMS (W) = 1,049 przy p = 27 (ZL3b U1) — bez p-wartości,
   bo test jest nieskalibrowany.
2. **Kandydata odszyfrowania** — brak (V1 niespełnione dla LAT-D; LAT-DM niezaliczony).
3. **Modelu medyczno-scholastycznego** — LAT-DM (7 rękopisów, 89 961 liter) nie zaliczył kalibracji: K4 0/5, K5 1/5
   udanych przebiegów (CER 0,150–0,963); nie trafił na VMS.
4. **Odzysku tekstu medyczno-scholastycznego (HM) przez VD — przy żadnym modelie**: CER_TEST 0,816–0,916 dla LAT-P, LAT-D
   i LAT-DM w K4 i K5 (m3), mimo że LAT-D ma na HM niższą entropię niż LAT-P o 0,598 bita.
5. **Wariantu z rozwiniętymi skrótami** — niewykonalny: w repozytorium są tylko transkrypcje dyplomatyczne (skróty
   nierozwinięte; R13 §A.1). Hebrajski i arabski — brak drugiego korpusu (tylko m1–m2 modeli serii 8).
6. **Niemieckiego** — model XV-wieczny DEU-0-15 nie pomógł: K4/K5 DEU CER 0,907/0,827 (DEU-0: 0,809/0,831); różnica H
   między modelami < 0,05 bita.
7. **Etapu 3b** (VD z jednostkami U2/U3) — nieuruchamiany (bramka zamknięta).

## Czego nie wolno wnioskować

- Z niższej entropii LAT-D na tekstach średniowiecznych — że VMS jest po łacinie (R13 §F).
- Z niezaliczonej kalibracji planu 1 — że VMS nie jest szyfrem polialfabetycznym; test nie był stosowany do VMS.
- Z braku okresowości w opisie VMS — niczego (opis bez p-wartości).
- Z replikacji 4/6 na podziale po składkach — że efekty mają znaczenie językowe; z dwóch zmian kategorii — że wyniki serii 1
  były błędem: TEST to jedna składka (jedna sekcja), a obie zmiany wynikają z kontroli ujemnych.
- Z zamkniętej bramki 3a — że VMS nie jest szyfrem rozwlekłym z innymi jednostkami (R13 §F); bramka mierzy tylko, czy
  VMS mieści się w zasięgu mocy obecnego dekodera.
- Z G VMS bliższego zeru pod LAT-D niż pod LAT-P — że VMS „przybliża się” do łaciny: G zależy od modelu (τ wzrosło z
  0,071 do 0,275), a VMS pozostaje w zakresie przebiegów zerowych złego języka.

## Ślepe plamki (moc z kalibracji)

| obszar | moc / zasięg (z JSON) | konsekwencja |
|---|---|---|
| VD, łacina medyczno-scholastyczna (HM, skróty nierozwinięte) | CER 0,816–0,916 dla 3 modeli × K4/K5 | szyfr Naibbe takiego tekstu nie zostałby rozpoznany |
| VD, łacina literacka XV w. (HU) | LAT-P: K4 0,105, K5 0,064, ale G −0,033 i 0,046 < τ_LAT-P 0,071; LAT-D: K5 0,039 (G 0,477 > τ 0,275), K4 0,964 | pod LAT-P poprawne odszyfrowanie HU nie przeszłoby V1 |
| VD, włoski średniowieczny prozą (IM) | G prawdy pod ITA-V 0,256 < τ_ITA (seria 8) 0,355 | nawet poprawne odszyfrowanie nie przeszłoby V1 |
| VD, niemiecki | 0/2 (m3) przy obu modelach | brak mocy niezależnie od modelu |
| test okresowości: Alberti nieregularny (C-ALB-IRR) | 0–1/20 | ślepa plamka z konstrukcji |
| test okresowości: Vigenère z kluczem ciągłym przez akapity (C-VIG-p-X) | 0–20/20 zależnie od p i języka (np. p = 3: ITA 0, ARA 0; p = 7: ITA 4, DEU 5) | wariant C zakłada reset klucza w akapicie |
| test okresowości: struktura krawędzi wiersza (NAI-L) | fałszywe wykrycie w wariancie C | test nieskalibrowany — brak zastosowania do VMS |
| VD: liczba morfów | VMS 1449–1494 morfów vs ≤ 636 w kalibracji (wszystkie inwentarze) | VMS poza zasięgiem mocy (jak w serii 8, NS8-2) |

## Zależność wniosków serii 7–8 od wyboru modelu języka

| wniosek (seria) | model | wynik audytu (seria 9) | czy model może zmienić wniosek |
|---|---|---|---|
| VD: VMS nie daje G ≥ τ z łaciną (S8, 5/5 ziaren ujemne w ZL3b) | LAT-P | z LAT-D: 10/10 ujemnych, V1 nie, strażnik nie; LAT-DM niekalibrowalny | **nie** dla rejestru typu GA/HU (LAT-D); **nieustalone** dla rejestru typu HM (żaden model nie odzyskuje HM) |
| próg τ_LAT = 0,071 i jego interpretacja (S8) | LAT-P | τ_LAT-D = 0,275; pod LAT-P G prawdy HM −0,246, a poprawne odszyfrowania HU mają G −0,033 i 0,046 | **tak, dla interpretacji**: pod LAT-P negatywny wynik V1 dotyczył tylko tekstu jawnego w rejestrze bliskim GA; seria 9 rozszerza go (z LAT-D) na HU, nie na HM |
| VD: VMS nie daje G ≥ τ z włoskim (S8) | ITA-V (Dante) | ITA-V: H na IM 3,792 vs ITA-D 3,488; G prawdy IM pod ITA-V 0,256 < τ_ITA 0,355; ITA-D odzyskuje Paradiso (K4 0,106, K5 0,048) | **możliwe**: wniosek ITA serii 8 nie obejmuje prozy włoskiej rejestru IM; pełnej kalibracji i VMS z ITA-D R13 nie przewidywała (luka) |
| VD: DEU 0/10 (S8) | DEU-0 | DEU-0-15: 0/2, |ΔH| 0,047 i 0,034 | **nie**: porażka nie wynika z wieku/domeny modelu |
| VD: HEB 3/5, ARA zaliczony (S8) | HEB-S8, ARA-S8 | brak drugiego korpusu; G prawdy 0,302 (HEB), 0,581 (ARA) jak w ES8-1 | **nieustalone** |
| solver podstawieniowy (S7, część C) | te same korpusy co S8 (ze spacjami) | nieprzeliczany; m1 pokazuje ten sam problem domeny dla LAT-P | **możliwe** dla rejestrów HM/HU — nie sprawdzono |
| HMM klas, kontrole PPC (S7 B, D), criby H-K1/H-K2 (S8) | bez modelu języka | — | **nie** |

## Prognozy zapisane przed obliczeniem a wyniki

13 prognoz (tabela w `SUMMARY_S9.md` §E, werdykty liczone z JSON): trafne 7 (m5; ITA/DEU entropia; H-P niedodatnia;
H1b/H1c/H12b replikują; bramka 3a; wniosek 2; m4 dla LAT-D), częściowo trafne 4 (m1: LAT-DM na HU tylko 0,042 bita;
m3: dla LAT-DM najgorszy GA, nie HM; F VMS w zakresie C-MONO, ale nie powyżej wszystkich C-VIG; H1a/H4/H12a — H4
replikuje, H1a i H12a nie), chybiona 1 (D2 v: wariant W miał nie zaliczyć z powodu ARA — wykrył C-ALB-W 20/20, a nie
zaliczył z powodu C-MONO w ITA), nierozstrzygalna 1 (H11).

## Mapa warunków przypadków „Astra” (2026) — których VMS nie spełnia

| warunek | Enigma MVUEH (1941, złamana 2026) | ADFGVX (1918, złamana 2026) | VMS po serii 9 |
|---|---|---|---|
| znany mechanizm | tak | tak | **nie**: Naibbe z LAT-D — V1 nie; polialfabet okresowy — test nieskalibrowany; inne jednostki — VMS poza zasięgiem mocy |
| crib w znanym miejscu | „ROSENOW ROSENOW” | klucz z akt | **nie**: seria 9 nie dodała cribów |
| weryfikator niezależny | jednoznaczny tekst | dziennik HMS Canterbury | **nie** |
| znany język tekstu jawnego | niemiecki | niemiecki | **nie**: lepszy model łaciny nie zmienił wyniku; rejestr medyczno-scholastyczny jest ślepą plamką dekodera |
| metadane | tak | tak | **częściowo**: datowanie, proweniencja, składki — bez treści |

Interpretacja (poza testami serii): seria 9 nie dostarczyła żadnego z brakujących warunków. Audyt pokazał natomiast, że
negatywne wyniki dekodera zależą od rejestru tekstu jawnego bardziej, niż zakładały serie 7–8.

## Ograniczenia

1. TEST VMS był używany do ewaluacji w seriach 1–8 (nigdy do dopasowania modeli tej serii).
2. Podział po składkach dał TEST z jednej składki (T): replikacja dotyczy tylko jej; H11 nieobliczalna (D3).
3. Korpus łaciny średniowiecznej to transkrypcje dyplomatyczne bez rozwiniętych skrótów; wariant z rozwiniętymi skrótami
   niewykonalny w repozytorium.
4. (m3) to jeden przebieg na parę (szyfr, tekst, model) — wynik HU z LAT-D (K4 0,964 vs K5 0,039) pokazuje, że pojedynczy
   przebieg może zawieść.
5. Pełnej kalibracji i VMS dla ITA-D R13 nie przewidywała (A.3 ograniczyła m4–m5 do łaciny).
6. Uwaga arytmetyczna D2 (v) była błędna (C-ALB-W/ALB-n wykryte); nie wpłynęła na reguły.
7. Etap Fazy 0.5 przerwany restartem kontenera i wznowiony z cache (I1); deterministyczność sprawdzona na 2 przebiegach.
