# R14_SERIES10 — pre-rejestracja serii 10 (rejestracja R14): generator szyfru dyplomatycznego XV w. (DIPL-15) — część opisowa i kalibracyjna

**Chronologia.** Ten plik, transkrypcja karty (`docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`) i jej wersja maszynowa
(`data/key_card/tranchedino_nicodemo.json`) są commitowane **przed** napisaniem kodu serii 10 i przed wygenerowaniem
jakiegokolwiek tekstu DIPL-15. Append-only: zmiany tylko jako „Odchylenie D1, D2…” na końcu, z datą i informacją, czy
powstały przed czy po obejrzeniu wyników, których dotyczą. Analizy post hoc — „ES10-n”, nie zmieniają decyzji.

**Bramka.** `python -m analysis.run_series10` odmawia pracy, gdy commit wprowadzający ten plik nie jest (różnym) przodkiem
commitu dodającego `analysis/run_series10.py`, gdy tekst rejestracji z tego commitu nie jest prefiksem obecnego pliku,
gdy kod ma niezacommitowane zmiany albo skróty `data/SHA256SUMS` się nie zgadzają. Etap porównania z VMS odmawia pracy,
gdy wyniki kalibracji procedury (`results/series10/calibration.json`) nie są zacommitowane. Odtworzenie:
`python -m analysis.run_series10 --all`.

**Wspólne reguły (jak R11–R13):** VMS tylko ZL3b (główna) i IT2a (replikacja); podział TRAIN/TEST z
`data/split/folio_split.json`; parametry generatora ustalone z góry jako siatka — **nic nie jest dopasowywane na VMS TEST**;
procedura porównania trafia na VMS dopiero po zaliczonej kalibracji (§5); porównania z rodzinami odniesienia i z
kontrolą zerową (DIPL-15-R); wyniki negatywne publikowane w pełni. Zakazane wejścia: repozytorium
`voynich-morphemic-decryption`, Vision API, słowniki YSHEDY.

**Zastrzeżenie z góry (wymagane):** generator, który odtwarza cechy statystyczne VMS, **nie jest dowodem mechanizmu**
(wiele mechanizmów może dawać te same statystyki), a seria 10 **nie zawiera żadnego odczytu** — nie dekoduje VMS.

## 0. Co wiedziałem przed rejestracją

Wyniki serii 1–9, w tym część D serii 7 (`results/series7/ppc.json`): cechy F1–F16 VMS TEST (ZL3b, IT2a) i liczby cech
odtworzonych przez rodziny D0–D7 (najlepsze: D7 4/16, D1/2, D3, D4 3/16, D5, D5L 2/16, D0 3/16; żaden model ≥ 13/16);
seria 9 (VD nie odzyskuje HM, NAI-L nieodzyskany, VMS 1449–1494 morfów MDL). Przed rejestracją wykonałem:
(a) transkrypcję struktury karty klucza ze zrzutu ekranu od użytkownika (pobranie strony i manifestu IIIF ONB nie
powiodło się; opis rękopisu — z wyszukiwarki, strona wydawcy faksymile); (b) pomiar czasu: cechy F1–F16 VMS TEST ZL3b
przeliczone w ok. 1 s (identyczne z `ppc.json` — to sprawdzenie K4 wykonane zawczasu) i segmentacja MDL VMS TEST ZL3b
(ziarno 1) w ok. 1 s — **widziałem więc wartość E2 VMS TEST ZL3b = 1289 morfów** (przy ziarnie 1; w serii 10 E2 liczona
z ziarnem z etykiety, §3); (c) inwentarz jednostek A_U z VMS TRAIN (§2.3). Pierwsza próba tej serii została przerwana
limitem sesji po napisaniu szkicu tego pliku i transkrypcji (bez kodu i obliczeń); po wznowieniu doprecyzowałem odczyt
karty (2 homofony, samogłoski 3; słowa warstwy D). Nie generowałem żadnego tekstu DIPL-15.

## 1. Źródło wzorca

ÖNB Cod. 2398 (kompilacja Francesco Tranchedino), karta „Cum Nicodemo Tranchedino de Pontremulo” (przeglądarka ONB,
skan 17 / 358). Transkrypcja struktury: `docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`, wersja maszynowa
`data/key_card/tranchedino_nicodemo.json`; odczyty niepewne oznaczone; **wymaga weryfikacji paleografa**. Odczyt warstwy A:
25 kolumn (22 litery, `&`, `9`, znak skrótu o niepewnej wartości), 2 wiersze znaków pod wszystkimi kolumnami i trzeci pod
samogłoskami → 2 homofony, samogłoski 3 (pewność średnia). Generator używa wyłącznie struktury karty (warstwy, liczności, układ baza + znak
samogłoski w tabeli par, wspólny prefiks/sufiks kodów w kategoriach nomenklatora), nie kształtów znaków.

## 2. Generator DIPL-15

### 2.1 Tekst jawny

- **LAT** — korpus modelu LAT-D z Fazy 0.5 serii 9 (22 rękopisy łacińskie korpusu dyplomatycznego, bez odłożonych HM, HU).
- **ITA** — korpus modelu ITA-V z Fazy 0.5 (Dante, Inferno + Purgatorio). Korpus ITA-D (9 349 słów) jest krótszy niż
  VMS TEST (15 690 tokenów) i VMS TRAIN (19 136) — **nie da się z niego wygenerować tekstu długości VMS bez powtórzeń**;
  w serii 10 nie jest używany (zapisuję wprost).
- Normalizacja R12 (`word_tokens`, alfabet Naibbe), następnie `v → u` (karta nie ma osobnego `v`). Próbka = losowy
  ciągły blok n słów korpusu (ziarno).

### 2.2 Warstwy (z karty)

| warstwa | treść | użycie |
|---|---|---|
| A — alfabet | 22 litery `a b c d e f g h i l m n o p q r s t u x y z`; samogłoski `a e i o u` mają H_v homofonów, pozostałe litery H_c; znaki `&` i `9` (warstwa D) — po H_c homofonów, jak kolumny karty | homofon wybierany losowo (równomiernie) przy każdym wystąpieniu |
| B — podwojenia | `bb cc dd ff gg ll mm nn pp rr ss tt` (12 znaków) | zawsze, gdy para występuje w słowie |
| C — nulle | 8 znaków | po każdym znaku rzeczywistym z prawdopodobieństwem q wstawiany null (losowy z 8) |
| D — sylaby i słowa | sylaby `qua que qui quo`; słowa: ITA — 11 słów z karty (`che per quando come prima non sempre li mai perfecto concludo`; `quando`, `prima`, `perfecto`, `concludo` — odczyty niepewne); LAT — 11 najczęstszych słów korpusu LAT-D o długości 2–6 liter, z pominięciem `et` i słów zaczynających się od `con`/`com`; `&` = słowo `et` (LAT) / `e`, `et` (ITA); `9` = początkowe `con`/`com` słowa | z prawdopodobieństwem p_code przy każdym wystąpieniu |
| E — pary V+C | 65 par: samogłoska × spółgłoska z `b c d f g l m n p q r s t` | z prawdopodobieństwem p_vc = 0,5 (stałe) |
| F — nomenklator | N_nom najczęstszych typów słów korpusu o długości ≥ 4 (poza słowami warstwy D) — zastępcze „nazwy” (korpusy nie zawierają nazw dyplomatycznych); kategorie po 5 kolejnych pozycji (wg rangi częstości) | z prawdopodobieństwem p_code przy każdym wystąpieniu |

Kolejność kodowania słowa: D (całe słowo) → F (całe słowo) → litery od lewej z priorytetem: sylaba `qu`+V (D, p_code),
początkowe `con`/`com` (`9`, p_code), podwojenie (B), para V+C (E, p_vc), homofon (A); na końcu nulle (C).
**Jeden token szyfru = jedno słowo tekstu jawnego** (granice słów zachowane — założenie; wariant bez granic słów nie należy
do serii 10).

### 2.3 Zapis w piśmie VMS

Jednostki zapisu = jednostki U2 (`eva_units`: `cth ckh cph cfh ch sh` + pojedyncze znaki EVA) o częstości ≥ 0,1% w VMS
TRAIN (zbiór A_U; policzony przed rejestracją: 22 jednostki `o e y a d i ch l k r n t q sh s p m cth ckh f cph h`). Każdy znak klucza dostaje ciąg jednostek (ziarno klucza na replikę):
- **znaki niesystematyczne** (A, B, C, D, `&`, `9`): sortowane według przybliżonej oczekiwanej częstości w korpusie tekstu
  jawnego (liczba wystąpień źródła w korpusie / liczba jego homofonów; nulle: q × liczba liter / 8; bez korekty na
  interakcje warstw); |A_U| najczęstszych dostaje po jednej jednostce (losowa permutacja A_U), reszta
  — różne losowe ciągi 2 jednostek (zapis najkrótszy możliwy przy tym inwentarzu — wariant korzystny dla DIPL-15);
- **pary V+C (E)**: baza spółgłoski (1 jednostka) + znak samogłoski (1 jednostka) — 13 baz i 5 znaków losowanych z A_U;
- **nomenklator (F)**: każda kategoria dostaje wspólny element (1 lub 2 jednostki, losowo) jako prefiks albo sufiks
  (losowo, p = 0,5), pozycja — 1 jednostkę rozróżniającą (różną w obrębie kategorii); kod = 2–3 jednostki.
- Kody nie muszą być prefiksowo jednoznaczne.
- **DIPL-15-R (kontrola zerowa):** te same znaki i te same długości kodów, ale kody E i F to losowe różne ciągi
  (bez wspólnej bazy, znaku samogłoski i wspólnego prefiksu/sufiksu).

### 2.4 Wiersze, akapity, grupy

Jak w części D serii 7 (`Context.finish`): cięcie na wiersze i akapity według rozkładów VMS TRAIN, pseudo-sekcje i
pseudo-ręce w proporcjach VMS TEST. DIPL-15 nie ma mechanizmu pozycji w wierszu.

### 2.5 Siatka parametrów (z góry; nic nie jest dopasowywane na VMS TEST)

(H_v, H_c) ∈ {(2, 1), (3, 2), (4, 2)} — (3, 2) = odczyt karty, dwa pozostałe = mniej i więcej homofonów; q ∈ {0,05; 0,20}; N_nom ∈ {64, 256}; p_code ∈ {0,5; 1,0} → **24 warianty × 2
języki = 48 konfiguracji**. Ziarna: `R14|G|<ℓ>|<wariant>|<r>` (replika r = 1…40 próbki długości VMS TEST; r = 101…110
próbki długości VMS TRAIN, §4.2). Identyfikator wariantu: `H<Hv><Hc>-q<q>-N<N_nom>-p<p_code>`.

## 3. Cechy

F1–F16 części D serii 7 (`methods/ppc.features`, bez zmian; ziarno tasowań F11/F12/F16 = etykieta próbki). Opisowo (nie wchodzą do reguły 13/16): **E1** liczba typów
znaków EVA, **E2** liczba morfów MDL (`MDLSeg` R12 na tokenach próbki, ziarno z etykiety próbki), **E3** = F4 (entropia
warunkowa znaku w słowie), **E4** = F5 (nachylenie Zipfa), **E5** R² dopasowania Zipfa (log–log, rangi 1–500). Wartości VMS
TEST: F1–F16 z `results/series7/ppc.json` (ZL3b, IT2a) — przeliczane w serii 10 i porównywane (muszą być identyczne);
E1–E5 liczone w serii 10. Cecha **odtworzona**, gdy wartość VMS ∈ [q₀,₀₂₅; q₀,₉₇₅] 40 replik (jak R11 §D.4).

## 4. Porównanie z VMS

### 4.1 Rodziny odniesienia

D0, D1/2, D3, D4, D5, D5L, D7 z części D serii 7 — **wyniki zamrożone** (`results/series7/ppc.json`; cechy replik w
`results/series7/cache/D/`), najlepszy język każdej rodziny (D0: 3, D1/2: 3, D3: 3, D4: 3, D5: 2, D5L: 2, D7: 4 cech
odtworzonych na ZL3b). Rodzin nie przeliczam (inne teksty jawne niż LAT-D/ITA-V — zastrzeżenie raportowane).

### 4.2 Kontrola wielokrotności (wybór na TRAIN)

Dla każdej konfiguracji 10 próbek długości VMS TRAIN (19 136 tokenów); cechy VMS TRAIN; wynik_TRAIN = liczba cech, dla
których VMS TRAIN ∈ [q₀,₀₂₅; q₀,₉₇₅] tych 10 próbek. W każdym języku wybieram konfigurację z największym wynikiem_TRAIN
(remis: kolejność siatki) i raportuję jej wynik na TEST. Wynik na TEST najlepszej konfiguracji spośród 48 jest
optymistyczny (wybór spośród 48) — raportuję oba.

### 4.3 Reguła bramki Fazy 2 (z góry)

Bramka planowania Fazy 2 (kalibracja dekodera) otwiera się, gdy **jakakolwiek** konfiguracja DIPL-15 (§2.5) spełnia
wszystkie: (i) ≥ 13/16 cech odtworzonych na ZL3b; (ii) przewaga ≥ 2 cech nad najlepszą rodziną odniesienia (reguła
`decide` R11 §D.4: MIN_WIN = 13, MIN_MARGIN = 2); (iii) ≥ 13/16 na IT2a; (iv) jej odpowiednik DIPL-15-R (te same parametry,
40 replik) odtwarza co najmniej 2 cechy mniej na ZL3b; (v) kalibracja §5 zaliczona. DIPL-15-R liczę dla konfiguracji
wybranej na TRAIN w każdym języku i dla każdej konfiguracji spełniającej (i). Gdy bramka się otwiera — piszę osobny plan
i rejestrację Fazy 2; **w serii 10 Fazy 2 nie wykonuję**. Raportuję, czy wynik bramki zależy od wyboru na TEST (gdy (i)
spełnia tylko konfiguracja inna niż wybrana na TRAIN).

## 5. Kalibracja procedury (przed porównaniem z VMS)

Pseudo-VMS = próbka długości VMS TEST z repliką r = 41 (poza 1…40):
- **K1 (moc, kontrola dodatnia):** dla 4 konfiguracji — `H32-q0.05-N64-p1.0` i `H42-q0.20-N256-p0.5` w LAT i ITA — wynik
  prawdziwej konfiguracji (jej 40 replik) na jej pseudo-VMS. Oczekiwanie: ≥ 13/16. Gdy < 13 — reguła 13/16 nie
  rozpoznaje nawet prawdziwego mechanizmu (ślepa plamka, raportowana; bramka pozostaje, ale z tym zastrzeżeniem).
- **K2 (dyskryminacja):** na tych samych 4 pseudo-VMS wynik każdej rodziny odniesienia (zamrożone cechy replik serii 7,
  każdy język) < 13.
- **K3 (fałszywie dodatnie):** pseudo-VMS = próbki rodzin D3 (LAT) i D7 (DEU) serii 7 z repliką r = 41 (generatory serii 7,
  ziarna `R11|D|<rodzina>|<ℓ>|41`); wynik każdej z 48 konfiguracji DIPL-15 < 13.
- **K4 (zgodność z serią 7):** cechy VMS TEST (ZL3b, IT2a) przeliczone w serii 10 identyczne z `ppc.json`.
Procedura **zalicza kalibrację**, gdy K2, K3 i K4 są spełnione. Gdy nie — porównania z VMS nie wykonuję (wniosek 1).
K1 wpływa tylko na interpretację.

## 6. Reguła końcowa serii 10

- Wniosek 3 — niemożliwy w tej serii (brak dekodowania).
- **Wniosek 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”** — gdy procedura zaliczyła kalibrację §5
  i została zastosowana do VMS (niezależnie od wyniku bramki §4.3).
- **Wniosek 1 — „Metoda nie przeszła kalibracji — nie stosujemy jej do VMS”** — gdy K2, K3 lub K4 niespełnione.

## 7. Prognozy (z góry)

- Najlepsza konfiguracja DIPL-15 odtwarza **≤ 6/16** cech na ZL3b (prognoza punktowa: 4); bramka §4.3 nieotwarta.
- Nieodtworzone: F1 (tokeny za długie: znaki klucza poza |A_U| najczęstszymi mają 2 jednostki), F9, F10, F12 (brak
  mechanizmu wiersza), F13, F14.
- DIPL-15-R w granicach ±1 cechy od DIPL-15 (struktura baza + znak i wspólne afiksy nie zmieniają cech F).
- E2 (morfy MDL): DIPL-15 poniżej wartości VMS TEST (wartość VMS TEST ZL3b przy ziarnie 1 znana przed rejestracją: 1289, §0);
  E1: w zakresie VMS (A_U ⊂ inwentarz VMS).
- K1: ≥ 13/16 dla wszystkich 4 konfiguracji; K2, K3, K4 spełnione.
- Wniosek serii: 2.

## 8. Czego nie wolno wnioskować (z góry)

- Z odtworzenia cech — że VMS jest szyfrem DIPL-15 (statystyki nie identyfikują mechanizmu).
- Z nieodtworzenia — że VMS nie jest szyfrem dyplomatycznym XV w.: zapis w jednostkach VMS, granice słów, zastępczy
  nomenklator i teksty jawne (LAT-D, Dante) są założeniami tej serii; karta jest jedną z ok. 300 w Cod. 2398.
- Z transkrypcji karty — czegokolwiek o konkretnych znakach (odczyt roboczy, niezweryfikowany przez paleografa).

## 9. Budżet (2 rdzenie)

Próbki: 48 × 40 (TEST) + 48 × 10 (TRAIN) + DIPL-15-R (≥ 2 × 40) + 6 pseudo-VMS ≈ 2 500 próbek × (cechy + MDL);
pomiar przed rejestracją: cechy ok. 1 s, MDL ok. 1 s na próbkę długości VMS TEST → szacunek 1,5–3 h CPU; jeżeli przekroczy limit sesji, etap jest wznawiany z cache (każda próbka zapisywana osobno).
Zmiany liczby replik tylko jako odchylenie przed obliczeniem, którego dotyczą.

---

## Odchylenia

**D1 (2026-10-10, przed wygenerowaniem jakiejkolwiek próbki do porównań; tylko doprecyzowania implementacji — reguły bez
zmian).** (i) Identyfikatory wariantów w kodzie mają skrócony zapis liczb (`p1` = `p1.0`, `q0.2` = `q0.20`); konfiguracje K1:
`H32-q0.05-N64-p1` i `H42-q0.2-N256-p0.5`. (ii) Zapis znaków (§2.3): |A_U| = 22 znaki niesystematyczne o największej
oczekiwanej częstości dostają jednostki A_U w losowej permutacji, pozostałe — różne losowe ciągi 2 jednostek (różne też od
kodów 1-jednostkowych); oczekiwana częstość liczona na całym korpusie tekstu jawnego danego języka (`&`: słowa `et`/`e`;
`9`: słowa zaczynające się od `con`/`com`; sylaby `qu`+V: liczba wystąpień w słowach); bazy par V+C (13) i znaki samogłosek
(5) losowane z A_U bez zwracania (kody mogą pokrywać się z innymi znakami); w nomenklatorze wspólny element kategorii to
1–2 losowe jednostki (ze zwracaniem), jednostki rozróżniające są różne w obrębie kategorii. DIPL-15-R: kody V+C = 65 różnych
losowych ciągów 2 jednostek; kody nomenklatora = różne w obrębie kategorii losowe ciągi tej samej liczby jednostek co kod
prawdziwy. Zestawienie jednostek nie zawsze jest jednoznaczne przy odczycie (np. `s`+`h` = `sh`) — cechy liczone są na
znakach EVA, jak dla VMS. (iii) Kolejność kodowania słowa dokładnie jak §2.2: słowo D → `&` → słowo F → litery od lewej
(sylaba `qu`+V [p_code] → `9` na początku słowa [p_code] → podwojenie → para V+C [p_vc] → homofon); null po każdym znaku
rzeczywistym z prawdopodobieństwem q. (iv) Próbka: początek bloku losowany jednostajnie, potem klucz, szyfrowanie, cięcie
na wiersze (jeden generator z etykiety próbki `R14|G|<ℓ>|<wariant>|<r>`). (v) E2: ziarno MDL z etykiety próbki
(`<etykieta>|mdl`); E5: R² dopasowania log–log na rangach 1…min(500, liczba typów). Etykiety cech VMS: `VMS-TEST-<tr>`
(jak seria 7) i `VMS-TRAIN-<tr>`. (vi) K3: próbki generatorów serii 7 z ziarnem domyślnym `R11|D|<rodzina>|<ℓ>|41`, cechy
z etykietą `R14|K3|<rodzina>|<ℓ>|41`. K2: rodziny odniesienia z replik serii 7 (`results/series7/cache/D`, 40 replik na
konfigurację rodzina·język). (vii) Werdykty prognoz liczone w `stage_report` (kod zacommitowany przed obliczeniami):
„częściowo trafna” dla prognozy o F1/F9/F10/F12/F13/F14 — gdy co najmniej 3 z 6 cech nie są odtworzone w żadnej z 48
konfiguracji; dla E1/E2 — gdy spełniona jest jedna z dwóch części. (viii) Wybór na TRAIN (§4.2) porównuje z VMS TRAIN ZL3b.

**D2 (2026-10-10 ok. 20:17 UTC; po zobaczeniu wyniku K4 w dzienniku etapu kalibracji, przed wynikami K1–K3 i przed
jakimkolwiek porównaniem z VMS).** K4 w zapisie §5 („identyczne”) nie jest spełnione bitowo: cechy VMS TEST przeliczone
w serii 10 różnią się od `ppc.json` najwyżej o 5,6·10⁻¹⁷ (ZL3b) i 1,4·10⁻¹⁷ (IT2a) — różnice ostatniego bitu arytmetyki
zmiennoprzecinkowej. Sprawdzenie opisane w §0 (przed rejestracją) używało tolerancji 10⁻¹²; „identyczne” w §5 było
nieprecyzyjnym zapisem tego sprawdzenia. Reguła: K4 spełnione, gdy max |różnica| ≤ 10⁻¹² dla każdej cechy obu
transliteracji; wynik bitowy raportuję obok (`bitwise_identical`). Przy ścisłym, bitowym odczycie K4 kalibracja byłaby
niezaliczona (wniosek 1) — zapisuję to wprost.

## Uwagi po obliczeniach (nie zmieniają decyzji)

1. Kalibracja: K1 13–16/16, K2 ≤ 8/16, K3 ≤ 7/16, K4 w tolerancji D2 — zaliczona. Porównanie z VMS: najlepsza konfiguracja
   5/16 (ZL3b), bramka Fazy 2 zamknięta; wniosek 2 (`results/series10/decisions.json`).
2. Prognoza E1/E2 była odwrotna do wyniku: DIPL-15 ma 18 znaków EVA (VMS 25) i wielokrotnie więcej morfów MDL niż VMS.
3. Czas D2: commit `3e66d12` o 20:16:58 UTC (tekst D2 podaje „ok. 20:17”); K4 w dzienniku o 20:16:04; K1–K3 o 21:07.

## Uwagi po weryfikacji faktów (2026-10-10; nie zmieniają decyzji)

1. Do uwagi 2 powyżej: prognoza E2 była odwrotna do wyniku; E1 miało być w zakresie VMS, a jest poza nim (18 wobec 25;
   IT2a 21) — nie „odwrotnie”.
2. Uproszczenia względem karty, nieujawnione wcześniej: generator stosuje układ „baza + znak samogłoski” do wszystkich 13
   spółgłosek (na karcie wyraźny dla 8, prawdopodobny dla `f`, nieobecny dla `b`, `c`, `d`, `m`); kody nomenklatora mają
   2–3 jednostki (na karcie 1–3 znaki, np. `Sol`); N_nom = 64 odpowiada ≈ 63 widocznym pozycjom.
3. Szczegóły implementacji, nieujawnione w D1: (a) podwojenie (B) nie jest użyte, gdy pierwszą jego literę zużyła wcześniej
   sylaba `qu`+V, znak `9` albo para V+C (pierwszeństwo od lewej, np. `alla` → para `al` z p_vc = 0,5); (b) etykieta prób
   DIPL-15-R: `R14|G|<ℓ>|<wariant>-R|<r>`; (c) warunek (ii) bramki §4.3 liczony jako prosta przewaga ≥ 2 nad najlepszą rodziną
   (bez członu złożoności z `decide` R11) — bez wpływu, bo (i) nie jest spełnione w żadnej konfiguracji.
