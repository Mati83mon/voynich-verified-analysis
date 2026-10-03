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
**Adnotacja serii 2 (R5.6, post hoc):** reguła BANANA-50 (≤ 5 z 50 ziaren p < 0,05) daje dla H1a na VMS TEST 1/50
(min p = 0,021) — przy tej regule H1a spełniłaby wszystkie kryteria. Reguła powstała po obejrzeniu E1, więc to
reklasyfikacja **post hoc**; rozstrzygnięcie serii 1 (negatywne) pozostaje.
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
**Seria 2:** zrobione jako H8b (R5.5) — wynik też negatywny, zob. N11.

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
   **Seria 2 zamyka tę lukę częściowo:** 111 rękopisów z transkrypcją grafematyczną/dyplomatyczną (N13–N16), z wyjątkiem
   form końcowych liter, których transkrypcje CREMMA/HTRomance/HTRogène nie rozróżniają (tylko ReF zachowuje ſ/s).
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

---

# SERIA 2 — wyniki negatywne, nierozstrzygnięte i ograniczenia (R5, R6)

Liczby: `results/series2/SUMMARY_S2.md`. Analizy E4–E7 są eksploracyjne (po TEST) i żadnej decyzji nie zmieniają.

## N10. P5a na VMS w serii 2 — formalnie negatywny przez kontrolę z jednym ziarnem

ΔLL = +0,364 [0,300; 0,440], p_Holm = 0,002, BANANA-50 0/50 — ale `NULL-SHUF` (jedno ziarno) dał ΔLL = +0,012 przy
p = 0,0066 < 0,05, więc wg R5.2 P5a **nie jest pozytywny** w serii 2 (w serii 1 H12a przeszedł: NULL-SHUF p = 0,48).
E4 (post hoc): ta sama kontrola z 50 ziarnami daje p < 0,05 w 3/50 przypadków (średni ΔLL 0,0001, 95. percentyl
0,009) — to zwykła fluktuacja jednego ziarna, dokładnie ten sam problem co N1. Rozstrzygnięcie zostaje: negatywne.
Lekcja na przyszłość: także `NULL-SHUF` powinien być wieloziarnowy.

## N11. H8b (naprawiony H8) — negatywny

VMS TEST: G = 0,0502 bita/token [0,041; 0,059], p = 1·10⁻⁴, G ≥ 2 × max(`LAT-P`, `NAI-P`, `NAI-R`) = 0,015, BANANA-50 0/50 —
ale `NULL-SHUF` p = 0,040 < 0,05, więc **negatywny** (E4: 2/50 ziaren p < 0,05 — znów fluktuacja jednego ziarna).
Niezależnie od kontroli efekt leży na samym progu 0,05. Wygładzanie przez wycofanie usunęło artefakt E3 (test
jednostkowy `test_h8b_detects_positional_vocabulary_and_not_shuffled_or_unseen_words`: na tekście bez struktury pozycji
i z ok. 20% słów nieznanych stary H8 daje G = +0,046, H8b G = 0,0006; test sprawdza progi G_H8 > 0,03 i G_H8b ≤ 0,005).
Porównania (TEST): wersety Dantego `ITA-V` G = 0,113 (więcej niż VMS), `NAI-V` 0,054, `LAT-P` 0,001, `LAT-R` 0,001,
**łacina z rękopisów `LAT-DIPL` 0,0005** [−0,002; 0,003] — w prawdziwych łacińskich rękopisach pozycja w wierszu niesie
znikomą informację o słowie (G ≈ 0, przedział obejmuje 0; permutacyjne p = 0,0005 jest niewiarygodne, bo BANANA-50
dla tego korpusu nie przechodzi). Dla `LAT-DIPL` BANANA-50 nie przechodzi (24/50): BANANA zachowuje długości tokenów,
a w rękopisach długość zależy od pozycji (E7: tokeny jednoglifowe to 13,6% wnętrza, ale 8,5% początku i 7,1% końca
wiersza; w VMS 3,6% / 2,7% / 2,7%). BANANA nie jest więc czystą kontrolą w tekście, w którym długość słowa zależy od
pozycji.

## N12. Naibbe-L — minimalna reguła krawędzi odtwarza część efektów, ale psuje dopasowanie globalne i nie daje P4

Reguły z VMS TRAIN (dopisanie na początku wiersza z p = 0,34, głównie `y`, `d`; podmiana ostatniego glifu z p = 0,21,
w 73% na `m`; dopisanie glifu na początku akapitu z p = 0,84, w 94% galgantu p/t/k/f). Na TEST Naibbe-L odtwarza H1b (E = 5,64), H1c (E = 11,05),
H12a/H12b (ΔLL = 0,86 / 0,62), a także H1a (E = 3,01) i część P3 (U = 0,025 / 0,021) — **z konstrukcji**, bo parametry
wzięto z VMS. **Nie odtwarza P4:** MI wewnątrz wiersza 0,0017 bita (VMS 0,182), R = −0,24 [−26; 11] — bez znaczenia przy MI ≈ 0. **Psuje
dotychczasowe dopasowanie:** TTR (10 000 tokenów) rośnie o 18,5%, udział hapaksów o 76% (h1, h2, średnia długość
i nachylenie Zipfa zmieniają się ≤ 5%). Wniosek: minimalna reguła krawędzi nie wystarcza — model Naibbe musiałby
jednocześnie wytworzyć zależność między sąsiednimi słowami wewnątrz wiersza, której nie ma. (Uwaga: hapaksy rosną
w stronę VMS — 0,68 — ale kryterium R5.7 mierzy zmianę względem `NAI-R`.)

## N13. Łacińskie rękopisy XIV–XV w. (`LAT-DIPL`) mają słabe efekty brzegowe; przewidywania częściowo chybione

TEST (3710 wierszy, 23 rękopisy): P1-sel `u` E = 2,72 [1,90; 4,12] — poniżej progu 3; P2-sel E = 14,4, ale z 2 trafień na 37 ocenianych
pozycji (49 wierszy początkowych, 12 z nieprzepisanym inicjałem; p_Holm = 0,038); P3 U = 0,0044 / 0,0056 (VMS 0,060 / 0,033); P4 R = 2,56 [1,64; 4,46] —
zależność przez granicę wiersza **2,6 razy silniejsza** niż wewnątrz (słowa dzielone między wiersze; jawny łącznik
tylko w 2,2% wierszy); P5a +0,015 (przedział zawiera 0). Pozytywny jest tylko P5b (+0,032).
Przewidywania R5.8: P1-sel i P2-sel pozytywne — **chybione**; P5b pozytywny — trafione; P4 bez zerowania — trafione.
Opisowo: w łacinie ostatni grafem wiersza **nie** jest częściej skrócony niż we wnętrzu (P1-abbr E = 0,92 [0,85; 0,99]);
jest tak w niemieckim (1,66 [1,56; 1,76]) i francuskim (2,73 [2,06; 3,68]); we włoskim 1,44, ale przedział [0,94; 2,07]
obejmuje 1.

## N14. P4 — porównanie nierozstrzygnięte; test P4 źle skalibrowany na rękopisach

R = MI_granica / MI_wnętrze wybucha, gdy MI wewnątrz wiersza jest bliskie zeru — w pojedynczych rękopisach estymaty
R sięgają ok. 40 (BnF lat. 7720: R = 40,7), a przedziały ponad 100 (BnF NAL 632: górna granica 186,8) i reguła R5.4 daje NIEROZSTRZYGNIĘTY w obu zbiorach odniesienia. Żaden z 93 rękopisów nie ma pozytywnego P4.
Kontrole dla P4 zawodzą na danych średniowiecznych (`LAT-DIPL`: NULL-SHUF p = 0,010, BANANA-50 8/50; w `ALL-DIPL`
NULL-SHUF p = 0,0015) — prawdopodobnie przez łańcuchy tokenów jednoglifowych (E7), które łamią wymienność par.
E5 (post hoc): spośród 54 jednostek z MI wewnątrz wiersza ≥ 0,05 bita żadna nie ma górnej granicy R < 0,8 (VMS:
0,074), kwantyle R 0,08 / 0,73 / 1,30 / 1,75 / 2,64. Opisowo więc **żaden rękopis nie zeruje zależności tak jak VMS**,
ale to obserwacja eksploracyjna, nie wynik pre-rejestrowany.

## N15. P2 w łacinie — za mało danych

Wykrywanie akapitów (¶, nagłówek, inicjał) daje w łacinie 49 wierszy początkowych w TEST; żaden łaciński rękopis nie ma
≥ 10 takich wierszy w obu połówkach, a 133 inicjały w całym zbiorze nie są przepisane (pierwszy token = `UNK`).
Porównanie P2 opiera się na 9 rękopisach niemieckich (11 spełnia próg akapitów; w jednym żaden glif nie osiąga progu
5 tokenów, w jednym znacznik z TRAIN nie występuje w TEST; 6 pozytywnych z E od 69,9 do ∞, w tym 4 z E = ∞) i korpusach
zbiorczych.

## N16. Ograniczenia serii 2 (zmieniają wagę wyników)

1. **Formy końcowe liter** nie są zachowane w transkrypcjach CREMMA/HTRomance/HTRogène/Liber (normalizacja
   „chocomufin”: bez ſ/s, v→u, j→i); zachowuje je tylko ReF. Test „form końcowych” jest więc niepełny.
2. **Niemiecki dominuje zbiór:** 52 ze 105 rękopisów i 74% wierszy `ALL-DIPL`; najsilniejsze odpowiedniki efektów VMS
   pochodzą głównie z ReF (księgi rachunkowe, rejestry, teksty z rubrykowanymi inicjałami).
3. **Reguła NIEWYJĄTKOWY** („istnieje choć jeden rękopis co najmniej tak silny i pozytywny”) jest łatwiejsza do spełnienia
   przy 92 rękopisach niż przy 16 — stąd różnica werdyktów REF-ALL („niewyjątkowe”) i REF-LAT („mieszane”). Wymóg
   pozytywności (p_Holm < 0,01 + NULL-SHUF) ogranicza, ale nie usuwa, tego efektu wielokrotnych porównań.
4. **Małe próby rękopisów** (81–613 wierszy TEST o ≥ 3 tokenach, 1–45 stron TEST): przedziały liczone z wierszy, nie ze stron, są węższe niż
   byłyby przy jednostce „strona”.
5. **Gatunek:** tylko 15 rękopisów w `MED-DIPL` (medycyna/astrologia/przyroda); zielnik z ilustracjami — żaden.
6. **Wykrywanie akapitów jest niepełne** (akapit bez ¶, inicjału ani rubryki jest niewidoczny) — dotyczy P2 i H4.
7. **Podział TRAIN/TEST po parzystości stron** — strony sąsiednie są w różnych połówkach; jeden podział.

## Wniosek serii 2 (bez nadinterpretacji)

Pre-rejestrowany werdykt wg REF-LAT: **mieszane** (P3-first i P5a wyjątkowe, pięć testów nierozstrzygniętych, żaden
niewyjątkowy); wg REF-ALL: **niewyjątkowe** (5 z 7 testów ma odpowiednik w prawdziwym rękopisie). Każdy efekt z osobna
występuje więc w średniowiecznym piśmie — zwykle w innych rękopisach i gatunkach (skrót nosowy tylko na końcu wiersza
w niemieckich tekstach, majuskuła na początku akapitu, wpisy księgi rachunkowej). Eksploracyjnie (E6): VMS jest
silniejszy niż 94–98% rękopisów w P1, P3 i P5b oraz niż 100% w P5a, a żaden rękopis nie dorównuje mu w więcej niż
3 z 7 testów (Runtingerbuch: P2, P3-first, P3-last). To nie rozstrzyga, czym jest VMS; zawęża tylko to, co musi
odtworzyć każda hipoteza: zwykłe konwencje skrybalne tłumaczą rodzaj efektów, nie ich łączne natężenie.
