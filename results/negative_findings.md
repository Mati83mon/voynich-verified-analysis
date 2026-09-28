# Wyniki negatywne i nierozstrzygnięte

Publikowane z tą samą szczegółowością co pozytywne. Liczby: `results/SUMMARY.md`.

---

## Wniosek główny

**Manuskrypt pozostaje nieodczytany. Żaden test w tym repozytorium nie ustalił znaczenia żadnego słowa, języka ani
metody szyfrowania.** Potwierdzone zostały wyłącznie właściwości statystyczne tekstu (`positive_findings.md`), z których
część była znana wcześniej (Currier 1976, Vogt 2012, Feaster 2022). Nie ma tu podstaw do słów „złamane”, „rozwiązane”,
„przełom” ani „sukces” w odniesieniu do odczytania.

---

## N1. H1a — `y` na początku wiersza: efekt jest, ale test formalnie nie przeszedł

TEST: E = 4,99 (258/1536), p = 1·10⁻⁴ (Holm 6·10⁻⁴); TRAIN E = 4,71; IT2a E = 5,07; każda z rąk 1–3 E ≥ 3,98; skany:
zgodność 100% (19/19). **Ale** pre-rejestrowana kontrola `BANANA` dała p = 0,021 (E = 1,19), a reguła wymagała p > 0,05.
Zgodnie z protokołem H1a trafia tutaj. Analiza eksploracyjna E1 (po TEST, bez wpływu na decyzję): przy 50 różnych
ziarnach kontrola BANANA daje p < 0,05 w 2% przypadków i nigdy p < 0,01 — to zwykła fluktuacja przy jednym ziarnie.
Wniosek praktyczny: efekt jest bardzo prawdopodobnie realny, ale reguła „jedna kontrola, p > 0,05” była zbyt krucha;
w następnej rejestracji należy wymagać rozkładu p kontroli z wielu ziaren.
H2: żaden wariant Naibbe nie odtwarza H1a (E = 0,94 / 0,66 / 0,99), ale ponieważ H1a nie jest pozytywne, formalnie nie
wolno napisać „niewyjaśnione przez Naibbe”.

## N2. H5a — `y` na początku wiersza nie jest „przedrostkiem do zwykłego słowa” w prostym sensie

Po odcięciu `y` resztę stanowi częste słowo wnętrza w 68,4% tokenów na początku wiersza i w 65,2% tokenów `y…` we wnętrzu
(TEST, RR = 1,05, p = 0,24; TRAIN RR = 1,03). Słowa na `y` są tak samo „rozkładalne” w każdej pozycji — na początku
wiersza jest ich po prostu więcej. To jest spójne z P5 (częstość dopisywania glifu rośnie na krawędzi), ale obala wersję
„na początku wiersza `y` doklejane jest do słów, które w środku nie mają `y`”.

## N3. H5b-d, H5b-o, H5b-q — brak efektu

RR = 1,05 (p = 0,046 przed korektą; Holm 0,23), 0,96, 0,95. H5b-s jest formalnie pozytywne, ale efekt wynika ze składu
(zob. `positive_findings.md`, P9).

## N4. H6 — galgant na początku akapitu nie jest przedrostkiem

Po odcięciu galgantu resztę stanowi częste słowo w 48,9% słów otwierających akapit i w 59,1% słów z galgantem we wnętrzu
(TEST RR = 0,83, p = 0,999; TRAIN RR = 0,79). Słowa otwierające akapity to w większości inne słowa, nie „galgant + zwykłe
słowo”.

## N5. H7 — końcowe `m` nie jest prostą podmianą `r/l/n/s/y/iin`

Po zamianie końcowego `m` na jedno z tych zakończeń częste słowo powstaje w 62,9% słów na końcu wiersza i w 75,2% słów na
`m` we wnętrzu (RR = 0,84, p = 0,995). Model H12b (P5) widzi co prawda silny składnik „podmiana ostatniego glifu na `m`”,
ale ten prostszy test na zbiorze zamkniętych zamienników go nie potwierdza — mechanizm pozostaje otwarty.

## N6. H8 — „ile informacji niesie pozycja”: test wadliwy

VMS: G = 0,185 bita/token [0,173; 0,197], p = 1·10⁻⁴. Kryterium „G_VMS ≥ 2 × max(G) z LAT-P, NAI-P, NAI-R” nie jest
spełnione, bo łacina z wierszami drukowanymi (LAT-P) dała G = 0,136. Analiza E3 (po TEST) pokazała przyczynę: model z wygładzaniem add-k
przypisuje słowom nieznanym większe prawdopodobieństwo na rzadko obsadzonych pozycjach (F, L), więc korpusy z dużym
odsetkiem słów nieznanych (łacina NH XVI: 42%) „zyskują” bez żadnej struktury wiersza. Na samych znanych tokenach:
VMS G = 0,073 (null −0,075, p = 5·10⁻⁴), łacina LAT-P −0,050 (null −0,069), LAT-R −0,061 (null −0,064), Naibbe −0,032
do 0,008, Dante 0,099 (null −0,090). Wynik eksploracyjny sugeruje realną informację pozycyjną w VMS (porównywalną z
wersetami Dantego), ale **pre-rejestrowany test jest negatywny i tak zostaje**. Poprawny projekt: model z wygładzaniem
przez wycofanie do rozkładu ogólnego (bez masy UNK zależnej od pozycji) — do nowej rejestracji.

## N7. Hipoteza „Naibbe jako model generatywny VMS” — niezgodna z właściwościami wiersza

Żaden z trzech wariantów (NH XVI z wierszami drukowanymi, Dante wersami, łacina pocięta losowo) nie odtwarza: końcowego
`m` (E ≤ 1,28), galgantu na początku akapitu (E ≤ 0,89), `y` na początku wiersza (E ≤ 0,99), zerowania zależności na
granicy wiersza (MI wewnątrz wiersza w Naibbe od −0,002 do 0,005 bita, więc nie ma czego zerować), mechanizmu z P5
(ΔLL ≤ 0), praw GL13–GL85. Naibbe na wersetach przenosi część struktury wiersza tekstu jawnego (U pierwszego glifu 0,023),
ale nie tę, którą ma VMS. To nie obala hipotezy szyfru w ogóle — obala **opublikowaną** wersję Naibbe jako
wystarczający model; każdy kandydat musi generować warianty glifów zależne od krawędzi wiersza.

## N8. Ograniczenia tego, co wykazano (nie są to „wyniki”, ale zmieniają ich wagę)

1. **H1 nie jest odkryciem.** Widziałem te efekty na pełnym korpusie przed rejestracją (ujawnione w R1 §0).
2. **Kontrola językowa jest słaba.** Łacina pocięta na wiersze albo wiersze drukowane nie mają skrybalnych konwencji końca
   wiersza (skróty, wypełniacze, formy końcowe liter). Nie mam transkrypcji dyplomatycznej średniowiecznego rękopisu z
   zachowanymi łamaniami — to jest najważniejsza brakująca kontrola.
3. **Wersety Dantego zachowują się w H3 i H4 podobnie do VMS.** Efekty wiersza nie świadczą więc przeciw językowi
   naturalnemu; świadczą przeciw „ciągłej prozie łamanej mechanicznie” i przeciw opublikowanemu Naibbe.
4. **Poprawki R2–R4** zmieniły projekt H12 i przedział w H4 (opis i powody w `PRE_REGISTRATIONS.md`). R2 i R3 powstały
   przed jakimkolwiek wynikiem na danych; R4 — po wynikach TRAIN, przed TEST. H12 i H4 mają więc słabszy status niż H1–H3.
5. **Odczyt skanów (H0) wykonał model**, znający hipotezę; kalibrowany wyłącznie na foliu TRAIN f108r. Człowiek-paleograf
   powinien zweryfikować przynajmniej końcowe `m` (rozbieżności: f111r w. 4, f113r w. 4, 11, 16, 28).
6. **Jeden podział foliów** (ziarno 1912). Wyniki mogą zależeć od podziału; nie sprawdzałem podziału po składkach (quire).
7. **H11 miesza sekcję z ręką pisarską** tam, gdzie się pokrywają; test w obrębie ręki 3 ma znikomą moc.

## N9. Słowniki ze starego repozytorium (zasada 3 — oba wyniki obok siebie)

Nie ma ich w tym repozytorium (dane z ekstrakcji Vision API są wykluczone). Dla porządku, wyniki z poprzedniego audytu,
policzone tą samą metodą co H11 (słownik vs losowe słowniki o dopasowanej częstości):

Pokrycie tokenów ZL3b (38 189 tokenów) przez hasła słownika, obok średniej z 2000 losowych słowników, w których każde
hasło występujące w ZL3b zastąpiono losowym typem ZL3b o zbliżonej randze częstości (±15%):

| słownik (stare repo) | haseł | haseł nieistniejących w ZL3b | pokrycie tokenów | **losowy słownik o tej samej częstości** | p (losowy ≥ rzeczywisty) |
|---|---|---|---|---|---|
| `moj_slownik_bazowy.json` („MASTER DICTIONARY”) | 387 | 340 | 9,88% | **10,32%** | 0,87 |
| `FINAL_MAPPING_v2.0.json` | 298 | 288 | 2,03% | **2,27%** | 0,56 |
| `VOYNICH_UNIFIED_CLEAN_COMPLETE.csv` | 368 | 306 | 19,84% | **19,58%** | 0,48 |
| `COMPLETE_VOYNICH_DICTIONARY_v4.json` | 30 | 8 | 10,14% | **10,11%** | 0,63 |
| `VOYNICH_MERGED_1380_ULTIMATE` (archiwum) | 381 | 311 | 20,09% | **20,20%** | 0,79 |
| suma wszystkich (unikalne hasła) | 456 | 356 | 25,7% (1,26% typów) | — | — |

Deklarowane w starym repo: 85% pokrycia. Testy semantyczne tamtych glos (współwystępowanie, spójność sekcji,
korelacja rang): p = 0,087–0,99, przy kontroli mocy na łacinie z = 4,95 (test wykrywa prawdziwe znaczenia, gdy są).
Wniosek bez zmian: te słowniki nie pokrywają tekstu ani nie przewidują niczego lepiej niż losowe słowa o tej samej
częstości.
