# Wyniki negatywne serii 10 (rejestracja R14, `R14_SERIES10.md`)

Publikowane równie szczegółowo jak pozytywne. Liczby: `results/series10/SUMMARY_S10.md` i pliki JSON obok niego
(`calibration.json`, `vms.json`, `decisions.json`, `cache/`). Zdarzenia: `IMPLEMENTATION_ERRORS_S10.md`.

## NS10-1. Żadna z 48 konfiguracji DIPL-15 nie odtwarza VMS (najlepsza 5/16 cech; próg 13/16)

| język | cechy odtworzone, ZL3b (min–max z 24 wariantów) | IT2a | wybrana na TRAIN | jej wynik ZL3b / IT2a |
|---|---|---|---|---|
| LAT (korpus LAT-D) | 2–5 | 2–5 | `H21-q0.05-N64-p0.5` | 5 / 5 |
| ITA (Dante, ITA-V) | 1–3 | 1–3 | `H21-q0.05-N256-p1` | 3 / 3 |

Najlepsza rodzina serii 7: D7 4/16 — przewaga DIPL-15 wynosi 1 cechę (bramka wymaga ≥ 2 i ≥ 13/16). Pięć konfiguracji LAT
ma po 5/16; wszystkie mają najmniej homofonów (H21) albo najwięcej (H42) — siatka nie pokazuje trendu w stronę VMS.
**Bramka Fazy 2 zamknięta; dekoder dla DIPL-15 nie jest planowany.**

## NS10-2. Cechy wiersza VMS są poza zasięgiem DIPL-15 (prognozowane)

F9 (początek wiersza) VMS 0,188 wobec q97,5 replik ≤ 0,004 we wszystkich konfiguracjach; F10 0,077 wobec ≤ 0,004; F11
0,177 wobec ≤ 0,052; F12 0,183 wobec ≤ 0,032. Szyfr słowo-po-słowie bez reguł pozycji w wierszu nie wytwarza efektów
krawędzi wiersza ani resetu zależności — ta sama granica, co dla D1/2–D5 w serii 7.

## NS10-3. VMS ma zwarty słownik, DIPL-15 — rozproszony (opisowo, prognoza E2 chybiona)

VMS ZL3b: 1306 morfów MDL, F4 (entropia warunkowa znaku w słowie) 2,068, F6 (TTR) 0,284, F7 (hapaksy) 0,684. DIPL-15:
mediany morfów 4768–9444,5 (3,65–7,23 razy więcej), mediany F4 2,92–3,10; dla F6 i F7 wartość VMS leży poniżej przedziałów
replik we wszystkich 48 konfiguracjach (mediany TTR DIPL-15 1,43–2,72 razy wyższe, udział hapaksów 1,25–1,36 razy wyższy).
Możliwe wyjaśnienie (nietestowane — bez ablacji warstw): homofony, nulle i pary V+C mnożą warianty zapisu tego samego słowa.
Prognoza R14 („E2 DIPL-15 poniżej VMS”) była odwrotna do wyniku.

## NS10-4. Inwentarz znaków: 18 wobec 25 (prognoza E1 chybiona)

Zapis w 22 jednostkach A_U (`o e y a d i ch l k r n t q sh s p m cth ckh f cph h`) daje 18 różnych znaków EVA we wszystkich
2004 próbkach długości VMS TEST (E1 liczona tylko dla nich; dla próbek TRAIN z konstrukcji tak samo); VMS ZL3b ma 25 (IT2a 21). Rzadkie glify VMS spoza A_U nie mają odpowiednika w tym zapisie.

## NS10-5. Struktura karty w zapisie kodów zmienia tylko F15 (DIPL-15-R)

Kontrola z losowymi kodami par V+C i nomenklatora, liczona dla 2 konfiguracji wybranych na TRAIN: LAT 4/16 (vs 5/16), ITA
2/16 (vs 3/16). W obu przypadkach -R traci tę samą cechę — F15 (gęstość wariantów, sąsiad Levenshtein = 1): układ „baza +
znak samogłoski” i wspólne afiksy kategorii podnoszą gęstość wariantów. Na pozostałe cechy wpływu nie widać.

## NS10-6. ITA-D niewykonalny; włoski = Dante

Korpus włoskiej prozy średniowiecznej (ITA-D, 9 349 słów) jest krótszy niż VMS TEST (15 690 tokenów); jako tekst włoski
użyto Dantego (ITA-V). Szyfr dyplomatyczny szyfrował prozę kancelaryjną — ta różnica rejestru nie była testowana.

## NS10-7. Kalibracja zaliczona tylko po odchyleniu D2

K4 („cechy VMS TEST identyczne z serią 7”) nie jest spełnione bitowo (różnice ≤ 5,6·10⁻¹⁷). Przy ścisłym odczycie R14 §5
kalibracja byłaby niezaliczona i wniosek brzmiałby 1 (`calibration_k4_bitwise_7f2994e.json`). D2 (tolerancja 10⁻¹²)
zapisano po zobaczeniu K4, przed wynikami K1–K3.

## NS10-8. Prognozy

Trafne 4/6 (≤ 6/16 i bramka zamknięta; DIPL-15-R ±1; K1–K4 z D2; wniosek 2); częściowo trafna 1 (F9, F10, F12 nieodtworzone
w żadnej konfiguracji; F13, F14 i F1 odtworzone w 21, 22 i 1, wbrew prognozie); chybiona 1 (E1 poza zakresem VMS, E2
odwrotnie niż prognoza).
