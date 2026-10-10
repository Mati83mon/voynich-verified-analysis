# Wyniki negatywne serii 9 (rejestracja R13, `R13_SERIES9.md`)

Publikowane równie szczegółowo jak pozytywne. Liczby: `results/series9/SUMMARY_S9.md` i pliki JSON obok niego
(`lm_audit.json`, `p1_calibration.json`, `p1_vms.json`, `quire/`, `units_3a.json`, `decisions.json`, `cache/`).
Błędy implementacji i zdarzenia: `IMPLEMENTATION_ERRORS_S9.md` w tym katalogu.

## NS9-1. Z modelem łaciny średniowiecznej (LAT-D) VMS nadal nie daje dopasowania (V1 niespełnione, 10/10 G_TEST < 0)

LAT-D (22 rękopisy łacińskie korpusu dyplomatycznego, 259 550 liter) zaliczył kalibrację (τ = 0,275) i został
zastosowany do VMS:

| transliteracja | G_TEST (ziarna 1–5) |
|---|---|
| ZL3b | −0,030, −0,074, −0,056, −0,032, −0,052 |
| IT2a | −0,049, −0,051, −0,040, −0,070, −0,025 |

V1 (G ≥ τ w ≥ 4/5 ziaren) nie; V2 nie (zgodność odszyfrowań 0,369 < 0,8); V3 nie; V4 nie (mediana −0,052 < max G
zerowych 0,126); V5 nieliczone (warunek V1); strażnik wielokrotności (A.3): mediana −0,052 < 0,126 — nie. G_TEST jest
bliższe zeru niż z modelem serii 8 (ZL3b −0,523…−0,478), ale to skutek innego modelu (τ wzrosło 0,071 → 0,275), a VMS
leży w zakresie przebiegów zerowych „złego języka” tego modelu (WL-K5-ARA −0,154 … WL-K5-ITA 0,126). Morfy VMS 1462–1487
(szyfry kalibracyjne m4: 346–389, m3: 348–435) — VMS nadal poza zasięgiem mocy (NS8-2), więc brak dopasowania to brak
wykrycia, nie dowód przeciw szyfrowi rodziny Naibbe.

## NS9-2. Model medyczno-scholastyczny (LAT-DM) nie zaliczył kalibracji

LAT-DM (7 rękopisów: `med = 1` lub `Medic.`/`Schol.`, 89 961 liter): K4 CER_TEST 0,868, 0,963, 0,859, 0,843, 0,851
(0/5 udanych), K5 0,841, 0,843, 0,150, 0,846, 0,820 (1/5) → (a) niespełnione; (b) spełnione (0,101 > 0,056), ale bez (a)
model nie trafił na VMS. Ten sam model nie odzyskuje też GA w m3 (K4 0,846, K5 0,842), mimo że ma niższą entropię na HM
niż LAT-P (3,827 vs 4,308). Możliwa przyczyna (nietestowana): korpus za mały dla dekodera (LAT-P ma 52 641 liter, ale
z jednego, jednorodnego tekstu).

## NS9-3. Dekoder nie odzyskuje łaciny medyczno-scholastycznej (HM) przy żadnym modelu

m3, jeden przebieg na parę, TEST 9 289 (K4) / 9 411 (K5) tokenów:

| model | K4 CER | K5 CER | G prawdy TEST m3 (K4 / K5) |
|---|---|---|---|
| LAT-P | 0,863 | 0,867 | 0,029 / 0,033 |
| LAT-D | 0,916 | 0,877 | 0,491 / 0,488 |
| LAT-DM | 0,816 | 0,868 | 0,311 / 0,310 |

Lepszy model (LAT-D: entropia na HM niższa o 0,598 bita, G prawdy TEST w m3 0,49; G prawdy całego tekstu w m2 0,324) nie
wystarcza. Prawdopodobna przyczyna (nie
testowana): transkrypcje dyplomatyczne z nierozwiniętymi skrótami (urwane słowa po usunięciu znaków skrótu) i słownictwo
specjalistyczne. **Ślepa plamka:** szyfr Naibbe-podobny na takim tekście nie zostałby rozpoznany przez VD.

## NS9-4. Pod modelem serii 8 poprawne odszyfrowania tekstów średniowiecznych nie przechodzą progu

LAT-P, tekst HU: K4 CER 0,105 i K5 0,064 (odzysk), ale G_TEST −0,033 i 0,046 < τ_LAT-P 0,071; G prawdy HM pod LAT-P
(m2, cały tekst) −0,246. Włoski: G prawdy IM (m2, cały tekst; proza średniowieczna) pod ITA-V 0,256 < τ_ITA serii 8 0,355
(szyfru IM w m3 nie liczono). Negatywne V1 serii 8 dla łaciny dotyczyło więc tekstu jawnego w rejestrze bliskim tekstom
kalibracyjnym (GA), a dla włoskiego prawdopodobnie też (Paradiso) — nie łaciny/włoskiego w ogóle. Pełnej kalibracji
z ITA-D R13 nie przewidywała — luka pozostaje.

## NS9-5. Niemiecki: zawężenie modelu do rękopisów XV wieku nie pomaga (0/2)

DEU-0-15 (rękopisy parzyste z XV w., 520 260 liter): K4 CER 0,907, K5 0,827 (DEU-0: 0,809, 0,831); entropia krzyżowa
różni się od DEU-0 o 0,047 (DEU-T) i 0,034 (DM15) bita. DEU-0-15 jest podzbiorem rękopisów DEU-0 (ten sam korpus ReF),
więc wynik mówi tylko, że zawężenie do XV w. nie pomaga; innej domeny niemieckiej nie testowano.

## NS9-6. Test okresowości (plan 1) nie zaliczył kalibracji — nie zastosowany do VMS

| para | moc (szyfry wymagane) | C-MONO ≤ 1/20 | zerowe stałe | wynik |
|---|---|---|---|---|
| C, U1 | tak | tak | NAI-L wykryty (p = 2/201 ≈ 0,00995) | nie |
| C, U2 | tak | tak | NAI-L wykryty (p = 1/201 ≈ 0,0050) | nie |
| W, U1 | tak | nie (ITA 2/20) | 0 | nie |
| W, U2 | tak | nie (ITA 2/20) | 0 | nie |

Wariant C najpewniej reaguje na regułę krawędzi wiersza (NAI-L), której zero (tasowanie słów w wierszu) nie zachowuje (nie
testowane osobno; w wariancie W, którego zero zachowuje skrajne słowa wiersza, NAI-L ma p = 0,8308) — VMS ma silne
efekty krawędzi wiersza (seria 1: H12a/b), więc wynik dodatni na VMS byłby nieinterpretowalny. Wariant W przekroczył
dopuszczalny odsetek fałszywie dodatnich na tekście monoalfabetycznym w jednym języku. Skutek: o szyfrze polialfabetycznym
w VMS seria 9 **nic nie mówi**. Opis VMS (bez p): D (W) = 1,049 przy p = 27, D (C) = 1,0045 przy p = 30 (ZL3b U1).

## NS9-7. Ślepe plamki testu okresowości

C-ALB-IRR (obrót w losowych miejscach): 0–1/20 w obu wariantach. Vigenère z kluczem ciągłym przez akapity (C-VIG-p-X,
wariant C): p = 3 — LAT 20, ITA 0, DEU 20, HEB 7, ARA 0; p = 7 — LAT 20, ITA 4, DEU 5, HEB 14, ARA 20; p = 13 — 15–20;
p = 26 — 18–20 (na 20).

## NS9-8. Podział po składkach: dwie zmiany kategorii, H11 nieobliczalna

TEST = składka T (31% tokenów). H1a: niedodatnia → dodatnia (kontrola BANANA p 0,021 → 0,097); H12a: dodatnia →
niedodatnia (NULL-SHUF p 0,477 → 0,008; dLL 0,364 → 0,372). H11: nieobliczalna (jedna sekcja w TEST; D3). Replikacja
w centrum 4/6 porównywalnych. Wyniku nie wolno czytać jako „wyniki serii 1 są artefaktem przecieku” ani „są odporne” —
TEST z jednej składki zmienia moc i skład.

## NS9-9. Bramka 3a zamknięta dla wszystkich inwentarzy

VMS ZL3b 1494 / 1491 / 1474 i IT2a 1472 / 1449 / 1472 morfów (U1 / U2 / U3) vs limit 721,2 / 733,2 / 763,2. Złożone
jednostki (`ch`, `sh`, galowe, `aiin`…) nie zmniejszają liczby morfów VMS do zasięgu dekodera; 3b nieuruchomiony.

## NS9-10. Materiał niedostępny (zapisane wprost, bez okrajania)

Wersja łaciny z rozwiniętymi skrótami — brak w repozytorium (wymagałaby nowego źródła). Hebrajski i arabski — brak drugiego
korpusu, audyt ograniczony do m1–m2. Prozy humanistycznej XV w. w korpusie nie ma (HU to komentarze gramatyczne — Donat do
Terencjusza — i komentarze Treveta w kopiach XV w.).

## NS9-11. Prognozy

Chybiona: D2 (v) (wariant W miał nie zaliczyć z powodu ARA — wykrył C-ALB-W 20/20; nie zaliczył z powodu C-MONO w ITA).
Częściowo trafne: m1 (LAT-DM na HU tylko 0,042 bita), m3 (dla LAT-DM najgorszy GA), F VMS (w zakresie C-MONO, ale IT2a
1,608 nie powyżej wszystkich C-VIG, max 1,867), H1a/H4/H12a (H4 replikuje, H1a i H12a nie). Nierozstrzygalna: H11.
