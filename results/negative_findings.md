# Wyniki negatywne i nierozstrzygnięte

Publikowane z tą samą szczegółowością co pozytywne. Liczby: `results/SUMMARY.md`.

---

## Wniosek główny

**Manuskrypt pozostaje nieodczytany. Żaden test w tym repozytorium nie ustalił znaczenia żadnego słowa, języka ani
metody szyfrowania.** Potwierdzone zostały wyłącznie właściwości statystyczne tekstu (`positive_findings.md`), z których
część była znana wcześniej (Currier 1976, Vogt 2012, Feaster 2022). Nie ma tu podstaw do słów „złamane”, „rozwiązane”,
„przełom” ani „sukces” w odniesieniu do odczytania.

---

## N1. H1a — `y` na początku wiersza: efekt jest, ale test formalnie nie przeszedł (wg R7 serii 3: pozytywny)

TEST: E = 4,99 (258/1536), p = 1·10⁻⁴ (Holm 6·10⁻⁴); TRAIN E = 4,71; IT2a E = 5,07; każda z rąk 1–3 E ≥ 3,98; skany:
zgodność 100% (19/19). **Ale** pre-rejestrowana kontrola `BANANA` dała p = 0,021 (E = 1,19), a reguła wymagała p > 0,05.
Zgodnie z protokołem H1a trafia tutaj. Analiza eksploracyjna E1 (po TEST, bez wpływu na decyzję): przy 50 różnych
ziarnach kontrola BANANA daje p < 0,05 w 2% przypadków i nigdy p < 0,01 — to zwykła fluktuacja przy jednym ziarnie.
Wniosek praktyczny: efekt jest bardzo prawdopodobnie realny, ale reguła „jedna kontrola, p > 0,05” była zbyt krucha;
w następnej rejestracji należy wymagać rozkładu p kontroli z wielu ziaren.
**Adnotacja serii 2 (R5.6, post hoc):** reguła BANANA-50 (≤ 5 z 50 ziaren p < 0,05) daje dla H1a na VMS TEST 1/50
(min p = 0,021) — przy tej regule H1a spełniłaby wszystkie kryteria. Reguła powstała po obejrzeniu E1, więc to
reklasyfikacja **post hoc**; rozstrzygnięcie serii 1 (negatywne) pozostaje.
**Adnotacja serii 3 (R7 — zarejestrowana przed testem serii 3, ale o pochodzeniu post hoc: wynik BANANA-50 1/50 był
znany z serii 2, R7.0):** wg reguły wieloziarnowej H1a jest **pozytywny** (NULL-SHUF-50 2/50,
BANANA-50 1/50) — `positive_findings.md`, S3-1. Pierwotna decyzja zostaje w zapisie obok.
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
**Adnotacja serii 3 (R7):** NULL-SHUF-50 na nowej rodzinie ziaren daje **6/50** (limit 5) — P5a **pozostaje negatywny**
(zob. N17); razem z E4 to 9 na 100 ziaren.

## N11. H8b (naprawiony H8) — negatywny w serii 2 (wg R7 serii 3: pozytywny)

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
**Adnotacja serii 3 (R7):** NULL-SHUF-50 4/50, BANANA-50 0/50 → H8b na VMS **pozytywny** wg R7 (`positive_findings.md`,
S3-1); próg G ≥ 0,05 przekroczony o 0,0002.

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
**Adnotacja serii 3:** liczba „93” to 96 kwalifikujących się rękopisów minus 3 łacińskie, w których R było nieokreślone
(MI wewnątrz wiersza ≤ 0: Arras BM 861, BnF NAL 632, BML Plut. 53.08); w serii 2 P4 nie był pozytywny w żadnym z 96. Po zastąpieniu R metryką P4b (R7.2) wniosek
„żaden rękopis nie zeruje zależności jak VMS” **nie utrzymuje się** — zob. N18.

## N15. P2 w łacinie — za mało danych

Wykrywanie akapitów (¶, nagłówek, inicjał) daje w łacinie 49 wierszy początkowych w TEST; żaden łaciński rękopis nie ma
≥ 10 takich wierszy w obu połówkach, a 133 inicjały w całym zbiorze nie są przepisane (pierwszy token = `UNK`).
Porównanie P2 opiera się na 9 rękopisach niemieckich (11 spełnia próg akapitów; w jednym żaden glif nie osiąga progu
5 tokenów, w jednym znacznik z TRAIN nie występuje w TEST; 6 pozytywnych z E od 69,9 do ∞, w tym 4 z E = ∞) i korpusach
zbiorczych.

## N16. Ograniczenia serii 2 (zmieniają wagę wyników)

1. **Formy końcowe liter** (adnotacja serii 6: dla P5 sprawdzone na pismach z formami końcowymi — N26) nie są
   zachowane w transkrypcjach CREMMA/HTRomance/HTRogène/Liber (normalizacja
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

---

# SERIA 3 — wyniki negatywne, nierozstrzygnięte i ograniczenia (R7, E8)

Liczby: `results/series3/SUMMARY_S3.md`. Decyzje: `results/series3/test/decisions.json`. E8 (sekcja 4 podsumowania)
jest eksploracyjna — kod zacommitowany przed uruchomieniem, ale po obejrzeniu wyników TEST; żadnej decyzji nie zmienia.

## N17. Reguła wieloziarnowa R7.1 działa w obie strony — co straciło status pozytywny

| test (VMS TEST) | dotychczas | NULL-SHUF-50 | BANANA-50 | **wg R7** |
|---|---|---|---|---|
| H4 (seria 1) = P4 (seria 2): zerowanie zależności, permutacja etykiet | pozytywny (1 ziarno: p = 0,55 / 0,10) | **7/50** | 4/50 | **negatywny** |
| H12a (seria 1) = P5a (seria 2): dopisanie glifu na początku wiersza | H12a pozytywny (p = 0,48); P5a negatywny (p = 0,0066) | **6/50** | — / 0/50 | **negatywny** w obu seriach |

- Przy poprawnej kontroli P(≥ 6 z 50) = 0,038, P(≥ 7 z 50) = 0,012. VMS ma 22 rozstrzygnięcia kontrolne wg R7
  (11 × NULL-SHUF-50, 11 × BANANA-50), więc oczekiwana liczba fałszywych porażek to ok. 0,8. Dwie porażki są blisko
  limitu — reguła nie odróżnia fałszywej porażki od rzeczywiście źle skalibrowanego testu. Dla H4/P4 wada jest
  rzeczywista: permutacja etykiet „wewnątrz/przez granicę” daje p < 0,01 na tekście bez żadnej zależności przyległości,
  jeśli wiersze różnią się zasobem glifów (test `test_p4b_is_calibrated_on_heterogeneous_lines_where_h4_is_not`). Dla P5a
  łącznie z E4 (inne ziarna) to 9 na 100 ziaren (P(≥ 9 z 100) = 0,063) — kontrola graniczna; rozstrzygnięcie wg reguły:
  negatywne. Sam efekt (ΔLL = +0,364) jest ok. 40 razy większy od 95. percentyla ΔLL tekstu przetasowanego (E4: 0,009),
  ale reguła dotyczy kalibracji p, nie wielkości efektu.
- **R5.4 bez zmian:** REF-LAT „mieszane” (2/0/5), REF-ALL „niewyjątkowe” (1/5/1). Uwaga: P5a pozostaje w R5.4
  „WYJĄTKOWY”, bo klasa R5.4 porównuje **estymatę punktową** VMS z jednostkami odniesienia i nie wymaga pozytywności VMS.
  Prawdziwe są więc jednocześnie dwa zdania: „żaden tekst odniesienia nie osiąga tej wielkości efektu” i „efekt VMS
  formalnie nie przeszedł kontroli”.
- `LAT-DIPL`: bez zmian (pozytywny tylko P5b, 0/50); P3-first NULL-SHUF-50 6/50 i P4 37/50 / BANANA-50 8/50 — kontrole
  niezaliczone, ale testy i tak były negatywne.
- Jednostki odniesienia (R7.1 d, tylko o estymacie ≥ VMS): Runtingerbuch P3-last **traci** pozytywność (7/50);
  Landregister Sorau P3-first **zyskuje** (3/50; w serii 2 jedno ziarno p < 0,05); cpg 478 (F137) P2-sel — kontrola
  **niezaliczona** (49 z 50 ziaren dało wynik, a reguła wymaga wszystkich; test i tak nie był pozytywny, p_Holm = 0,22).
  Klasy R5.4 bez zmian.
- Przewidywania R7.3: H1a pozytywny — trafione; H8b pozytywny — trafione; **P5a pozytywny — chybione** (6/50);
  „pozostałe pozytywy VMS bez zmian” — **chybione** (H4/P4, H12a); P4 `LAT-DIPL` niezaliczone — trafione (37/50);
  VMS reset — trafione; `ITA-V` reset — tak; `LAT-R`, `NAI-R` bez resetu — trafione.

## N18. „0 z 93 rękopisów zeruje zależność jak VMS” — po poprawce P4 nie utrzymuje się

Skąd 93: w serii 2 iloraz R był nieokreślony w 3 z 96 kwalifikujących się rękopisów (MI wewnątrz wiersza ≤ 0). P4b ocenia
wszystkie 96 (każdy ma ≥ 50 par przez granicę). **Odpowiedź pre-rejestrowana (R7.2): nie utrzymuje się** — kryterium
reset spełniają 3 z 96 rękopisów (przy 57 z wykrywalną zależnością w wierszu):

| rękopis | P4b: Δ [bity], ρ | P4b-S (E8b): Δ, ρ, reset | BANANA-50, linia bazowa P4b / P4b-S | Holm między 96 (B = 20 000) | E8e: adj′_a (p), ρ* |
|---|---|---|---|---|---|
| Runtingerbuch (Regensburg, Stadtarchiv, Histor. II,1; księga handlowa, XIV w.) | 0,591; −0,31 | 0,548; −0,21; **tak** | **12/50** / 5/50 | 0,0048 / 0,0048 | 0,172 (0,0005); 0,38 |
| Landregister Sorau (Bonn UB, Lf 452/150; rejestr gruntów, XIV w.) | 0,581; −0,10 | 0,543; −0,03; **tak** | 4/50 / 0/50 | 0,0048 / 0,0048 | 0,318 (0,0005); 0,60 |
| Algorismus Ratisbonensis (München, Clm 14908; podręcznik rachunków, XV w.) | 0,272; −0,29 | 0,206; 0,02 [górna granica 0,90]; **nie** | **14/50** / 0/50 | 0,0094 / — | 0,030 (0,20); 0,14 |
| *VMS (dla porównania)* | 0,180; −0,14 | 0,179; −0,14; tak | 2/50 / 2/50 | p = 5·10⁻⁵ | −0,009 (0,92); −0,06 |

- **Rejestrowana odpowiedź jest obciążona wadą metody.** P4b nie spełnił warunku ważności V3 na `LAT-DIPL` (BANANA-50:
  p_Δ < 0,05 w 9/50), więc wg R7.2 jest nieważny na tym korpusie, a klasa P4 w R5.4 pozostaje NIEROZSTRZYGNIĘTY w obu
  zbiorach odniesienia (werdykty bez zmian). V3 nie był w rejestracji liczony na rękopisach niemieckich; E8 policzył go
  dla trzech rękopisów z resetem: P4b nie przechodzi na Runtingerbuch (12/50) i Algorismus (14/50), przechodzi na
  Landregister (4/50).
- **Przyczyna (E8a):** filtr ≥ 2 glify sprawia, że w porządku obserwowanym jest więcej użytecznych par przez granicę niż
  po tasowaniu, gdy tokeny na krawędziach wiersza są dłuższe niż we wnętrzu (`LAT-DIPL` +6,4%, `ITA-V` +8,8%,
  Runtingerbuch +8,2%, Algorismus +7,7%, Landregister +5,5%; VMS 0,0%; > 5% w 24 z 96 rękopisów; wartości z E8a — wstępna
  diagnoza w docstringu `exploratory_s3.py` liczona innym ziarnem różni się o ≤ 0,1 pp). Obciążenie MI
  „plug-in” maleje jak 1/n, więc linia bazowa par przez granicę ma większe obciążenie niż wartość obserwowana: adj_a
  spada, Δ rośnie. Założenie R7.2 „ta sama liczebność par, obciążenie się znosi” jest przy filtrze fałszywe.
- **Wariant poprawiony post hoc (E8b, P4b-S):** tokeny ≥ 2 glify tasowane tylko między miejscami ≥ 2 glify — liczba par
  identyczna w każdym tasowaniu. P4b-S przechodzi wszystkie sprawdzone kalibracje (V2 VMS 4/50, `LAT-DIPL` 4/50; V3 VMS
  2/50, `LAT-DIPL` 2/50, rękopisy 5/50 — na granicy —, 0/50, 0/50; V1 bez resetu; V2 nie był liczony na rękopisach) i daje **2 z 96** rękopisów z resetem
  (Runtingerbuch, Landregister Sorau); oba przechodzą korektę Holma. Odpowiedź pozostaje więc „nie utrzymuje się”, ale
  zbiór rękopisów zmniejsza się z 3 do 2. Eksploracyjnie, gdyby P4b-S zastąpił P4b w R5.4: REF-LAT P4 → WYJĄTKOWY
  (żaden z 17 łacińskich zbiorów nie resetuje), REF-ALL P4 → NIEWYJĄTKOWY; werdykty bez zmian („mieszane” 3/0/4,
  „niewyjątkowe” 1/6/0).
- **Korekta Holma w rejestrowanym wyniku („0 po Holmie”) była artefaktem rozdzielczości:** przy B = 400 najmniejsze
  możliwe p = 0,0025 > 0,01/96. Z B = 20 000 (E8c) wszystkie 3 resety P4b przechodzą Holma (Algorismus na granicy:
  0,0094).
- **Czym są rękopisy z resetem (E8d):** Runtingerbuch i Landregister Sorau to teksty-rejestry z formułowymi początkami
  wierszy: 41% i 38% wierszy TEST zaczyna się od `It̄`/`Jt̄` („Item”). Wiersz nie pokrywa się jednak ściśle z wpisem —
  w Landregister najczęstszym **ostatnim** tokenem wiersza jest „Jtem” (6,1%), więc wpisy zaczynają się też na końcu
  wiersza. Algorismus (6,9% wierszy od `Itm̄`) ma słowa dzielone
  między wiersze („vnge / lich”) i jego reset nie przetrwał poprawionej linii bazowej. Wszystkie korpusy zbiorcze mają
  Δ < 0 — zależność przez granicę jest w nich **silniejsza** niż w wierszu (słowa dzielone między wiersze): `LAT-DIPL`
  −0,110, `ITA-DIPL` −0,205, `IBR-DIPL` −0,064, `FRA-DIPL` −0,111, `DEU-DIPL` −0,057, `ALL-DIPL` −0,063, `MED-DIPL` −0,046. Wersety Dantego
  (`ITA-V`) resetują (Δ = 0,181).
- **Różnica między VMS a rejestrami (E8e, opisowo):** względem niezależności przy obserwowanych rozkładach brzegowych
  rejestry mają wyraźną zależność przez granicę (adj′_a = 0,17 i 0,32 bita, p = 0,0005 — sąsiednie wpisy dzielą
  kontekst), VMS nie ma żadnej wykrywalnej (−0,009, p = 0,92). Zachowawczy iloraz ρ* = adj′_a / adj_w: VMS −0,06,
  Runtingerbuch 0,38, Landregister 0,60 (> 0,5). Zerowanie w VMS jest więc „czystsze” niż w obu rejestrach — to obserwacja
  eksploracyjna, nie test.

## N19. Ograniczenia serii 3

1. **R7 powstała post hoc** (po E1 i E4); przewidywalność reklasyfikacji H1a, P5a, H8b ujawniona w R7.0. Reguła
   zastosowana symetrycznie odebrała status pozytywny dwóm efektom VMS — zerowaniu zależności w teście H4/P4 (w obu
   seriach) i H12a (N17). Erratum do zamrożonej rejestracji: R7.0 pkt 5 podaje, że przy 20% p < 0,05 na ziarno reguła
   50-ziarnowa odrzuca „w ok. 98%” — poprawnie P(≥ 6 z 50 | 0,2) = 0,952; bez wpływu na decyzje (plik rejestracji
   pozostaje bez zmian, bo jest chroniony skrótem SHA-256).
2. **Wada P4b wykryta dopiero po TEST** (N18) — rejestracja zakładała równą liczebność par, czego nie sprawdziłem przed
   testem. P4b-S i E8e są post hoc; potwierdzenie wymagałoby rejestracji P4b-S i testu na danych jeszcze nieużytych
   (połówki TEST 96 rękopisów zostały obejrzane).
3. **Małe rękopisy: MI „plug-in” silnie obciążone.** Przy ok. 440 parach przez granicę i 59–99 typach glifów MI_a plug-in wynosi
   0,80–1,53 bita w porządku obserwowanym, 0,94–1,59 bita w linii bazowej P4b i 0,63–1,50 bita po permutacji Y (E8e); adj_a to mała różnica dwóch dużych
   liczb, zależna od rozkładów brzegowych (formułowe początki wierszy). Przedziały z połówkowych podpróbek nie są
   wyśrodkowane na estymacie (Runtingerbuch: Δ = 0,591, przedział [0,636; 0,931]) — obciążenie rośnie przy połowie
   danych. Kryterium (3) (górna granica ρ) jest w małych rękopisach przybliżone; w VMS (1456 par, 25 glifów) problem jest
   rzędu wielkości mniejszy.
4. **Brak wykrywalnej zależności przez granicę ≠ jej brak.** E8e: w 22 z 57 rękopisów z zależnością w wierszu nie widać
   zależności przez granicę (p′_a > 0,05), ale to głównie mniejsze próby (mediana 276 par przez granicę wobec 453 w pozostałych 35;
   VMS 1456); siła zależności w wierszu ich nie odróżnia (mediana adj_w 0,087 wobec 0,079). Tylko Algorismus ma wśród
   nich p_Δ < 0,01. To nie jest
   kryterium resetu i nie wchodzi do odpowiedzi.
5. **Warunki ważności sprawdzane w rejestracji tylko na VMS i `LAT-DIPL`;** dla niemieckiego materiału — dopiero w E8 i
   tylko na trzech rękopisach z resetem.
6. Bez zmian z serii 2: jeden podział TRAIN/TEST (parzystość stron), dominacja niemieckiego ReF, brak zielników
   z ilustracjami, brak pisma z alografią pozycyjną (dla P5 sprawdzone w serii 6 na hebrajskim i arabskim — N26;
   P1/P3 tylko opisowo; werdykty porównawcze serii 2 bez zmian).

## Wniosek serii 3 (bez nadinterpretacji)

Reguła wieloziarnowa zmieniła klasyfikację pięciu rozstrzygnięć VMS (H1a i H8b → pozytywne; H4, P4 i H12a →
negatywne — H4 i P4 to ten sam efekt w dwóch seriach); P5a pozostaje negatywny (6/50). Werdykty porównania z rękopisami (R5.4) się nie zmieniły. Wniosek „żaden rękopis nie
zeruje zależności na granicy wiersza tak jak VMS” **upada**: po zastąpieniu ilorazu R różnicą Δ robią to dwa niemieckie
rejestry z formułowymi początkami wierszy („Item …”) — w obu wariantach P4b i po korekcie Holma — oraz, tylko
w wariancie rejestrowanym, podręcznik rachunków (Algorismus), a także wersety Dantego; nie robi tego żaden z pozostałych
93 rękopisów ani żaden korpus zbiorczy. VMS zachowuje się pod tym względem jak wersy i rejestry, a nie jak tekst łamany
mechanicznie w środku zdań; czym są jego wiersze — test nie rozstrzyga.
Manuskrypt pozostaje nieodczytany.

---

# SERIA 4 — wyniki negatywne i ograniczenia (R8)

Liczby: `results/series4/SUMMARY_S4.md`; decyzje: `results/series4/decisions.json`.

## N20. Formuła na początku wiersza nie wyjaśnia zerowania zależności w niemieckich rejestrach

**Formuły są:** Runtingerbuch i Landregister Sorau to dwa rękopisy o najwyższym odsetku wierszy otwieranych formułą
spośród 96 (Φ_init = 0,468 i 0,424 na TEST, 0,568 i 0,300 na TRAIN; 90. percentyl populacji = 0,035; Φ_init > 0
tylko w 26 rękopisach, ≥ 0,2 tylko w tych dwóch). Formuły: `It̄` (42% wierszy) i `ſvma` w Runtingerbuch, `Jt̄` (38%),
`welch`, `Jtem` w Landregister; do tego formuły końcowe (Φ_fin 0,23 i 0,19: `R③`, `tag`, `helb`; `Jtem`, `hirſchaft`,
`doͤrffe`). Mają też wysoką gęstość powtórzeń frazowych (R3 = 0,117 i 0,055 — 1. i 5. miejsce z 84 ocenianych). Algorismus:
Φ_init = 0,070 (`Itm̄`, formalnie ≥ 90. percentyla, ale daleko poniżej progu 0,2), R3 = 0,007.

**Ale nie one zerują zależność (decyzja pre-rejestrowana: BRAK MECHANIZMU FORMUŁOWEGO we wszystkich trzech, na TEST
i na TRAIN):**

| | pary A_F / A_C | adj′_a: wiersz od formuły | adj′_a: kontynuacja | D (p_D) | ρ*_A_C |
|---|---|---|---|---|---|
| Runtingerbuch TEST | 190 / 256 | 0,045 | 0,142 | 0,097 (0,13) | 0,31 |
| Runtingerbuch TRAIN | 265 / 225 | 0,136 | 0,075 | −0,061 (0,76) | 0,22 |
| Landregister TEST | 203 / 250 | 0,262 | 0,151 | −0,111 (0,91) | 0,29 |
| Landregister TRAIN | 153 / 362 | 0,115 | 0,244 | 0,129 (0,22) | 0,51 |

- Zależność przez granicę nie jest systematycznie mniejsza w parach, w których następny wiersz zaczyna się formułą;
  kierunek różnicy odwraca się między połówkami TEST i TRAIN. Wiersze-kontynuacje też mają zależność przez granicę
  wyraźnie słabszą niż w wierszu (ρ*_A_C = 0,31 i 0,29 na TEST). Przewidywanie R8.5 „formuła wyjaśnia reset” —
  **chybione**.
- W Landregister adj′_a w parach od formuły wynosi 0,26 bita (p = 0,0005), ale pierwszy glif przyjmuje tam tylko dwie
  wartości: `J` (`Jt̄`, `Jtem` — 190 par) i `w` (`welch` — 13 par). Ta wartość mierzy więc tylko, czy po danym
  zakończeniu wiersza następuje `welch` zamiast `J…`. Jak ją interpretować (np. zależność między wpisami czy złączeniowa) —
  nie testowałem.
- Linia bazowa P4b-S liczona osobno dla podzbiorów pokazuje, że ujemne wartości adj_a z linią bazową z tasowania biorą
  się głównie z wierszy od formuły: tam adj_a = −1,31 (Runtingerbuch) i −0,98 (Landregister), w kontynuacjach −0,01
  i 0,14 (wartości podzbiorów nie sumują się do wartości całości: −0,14 / −0,10 w Runtingerbuch, −0,05 / −0,02
  w Landregister w P4b / P4b-S serii 3). To obciążenie MI plug-in przy prawie stałym pierwszym glifie (porównanie
  obserwowanego wąskiego rozkładu z losowymi tokenami po tasowaniu), nie „ujemna zależność”. Miara z permutacją Y
  (adj′_a) jest od tego wolna i ona rozstrzyga.
- Opisowo (R8.4 — zarejestrowane bez progu decyzyjnego, bez korekty na dwa porównania): w populacji rękopisów Δ rośnie
  z gęstością powtórzeń frazowych w wierszu (Spearman R3–Δ = 0,31, p = 0,023, n = 54), nie z odsetkiem formuł
  początkowych (Φ_init–Δ = 0,12, p = 0,35, n = 57). Kandydat na mechanizm w rejestrach: stałe zwroty **wewnątrz**
  wiersza podnoszą zależność w wierszu (adj_w — pierwszy składnik Δ i mianownik ρ), a nie formuła na granicy zeruje
  zależność przez granicę. R8.4 korelowało R3 z Δ, nie z adj_w. **Nie testowane.**

## N21. VMS jako całość bez formuł wierszowych; receptury i balneologia z niewielkim ich odsetkiem; powtarzanych fraz brak

- VMS TEST: Φ_init = 0 (żaden typ tokenu nie spełnia kryterium formuły początkowej), Φ_fin = 0; najczęstszy pierwszy
  token wiersza `daiin` otwiera 4,3% wierszy. R3 na TEST = 0,000 we wszystkich sekcjach z wyjątkiem balneologii (0,0007):
  w próbach po 120 wierszy praktycznie żaden trigram tokenów nie powtarza się 3 razy. VMS jest pod tym względem
  przeciwieństwem rejestrów (R3 Runtingerbuch 0,117).
- Receptury (S/B) TEST: Φ_init = 0,138 (`daiin` 5,1%, `saiin` 3,9%, `y` 2,8%, `dain` 2,0%) wobec 0 w zielniku A —
  reguła R8.3 (iii) „receptury bardziej formułowe niż zielnik A” formalnie **spełniona** (różnica ≥ 0,1), ale na TRAIN
  różnica wynosi 0,069 (nie replikuje się wg tej samej reguły). Balneologia (B/B): Φ_init = 0,110 (`daiin`, `sol`,
  `dshedy`, `dain`), zielnik B 0,049. Wg definicji R8.1 („wysoki odsetek” = ≥ 90. percentyla populacji, 0,035) receptury,
  balneologia i zielnik B mają **wysoki odsetek formuł** — próg jest niski, bo 70 z 96 rękopisów ma Φ_init = 0; to wciąż
  3–4 razy mniej niż w rejestrach i poniżej progu mechanizmu 0,2.
- Decyzja dla receptur (BRAK MECHANIZMU FORMUŁOWEGO) wynika już z Φ_init < 0,2; test podziału też nic nie pokazuje —
  obie grupy par bez zależności przez granicę (adj′_a = −0,037 i −0,014; D = 0,024, p_D = 0,42). Reset VMS nie jest
  wyjaśniany formułami (reguła R8.3 (i): nie) — przewidywanie trafione.
- Ważne zastrzeżenie do analogii „receptury = lista”: P4b nie bierze par, w których wiersz j+1 zaczyna akapit, więc
  w VMS początki akapitów-„wpisów” (gwiazdki w recepturach) w ogóle nie wchodzą do testu — zerowanie mierzone jest
  między wierszami **wewnątrz** akapitu, czyli między kontynuacjami.
- Zielnik B (H/B) na TEST nie resetuje (159 par; adj_a = 0,092, ρ = 0,52, p_Δ = 0,062); na TRAIN za mało par do oceny.
  Mała próba — nie wiem, czy to różnica sekcji, czy brak mocy.

## N22. Ograniczenia serii 4

1. **Wyjaśnianie znanego wyniku na oglądanych danych** (R8.0) — seria 4 nie jest niezależną replikacją.
2. **Małe podzbiory par** (ok. 150–360 na podzbiór w rejestrach): kierunek różnicy A_F/A_C odwraca się między TEST
   i TRAIN; wynik „brak mechanizmu formułowego” jest więc brakiem dowodu na mechanizm (moc testu nie była szacowana).
3. **Formuły tylko na poziomie typu tokenu** (`It̄` ≠ `Jtem` ≠ `Item`); warianty zapisu, formuły dwuwyrazowe i formuły na
   poziomie glifów nie są łączone. W rejestrach A_F zawiera kilka typów o różnych pierwszych glifach, więc Y w A_F nie
   jest stały.
4. **adj′ obejmuje zależność przez wspólny kontekst** sąsiednich wierszy (nie tylko złączeniową) — dlatego ρ* jest
   zachowawcze dla resetu i nie jest identyczne z ρ z P4b.
5. **Reguła R8.2 nie określała kolejności klas** — w kodzie: Φ_init < 0,2 → BRAK przed NIEOCENIANY (Algorismus i VMS
   mają podzbiór A_F < 30 albo pusty); przypadek „ρ*_A_F ≥ 0,5 i ρ*_A_C ≥ 0,5” nie był objęty regułą (oznaczany jako
   „poza regułą”; nie wystąpił w jednostkach decyzyjnych).
6. **Percentyle przy remisach:** 70 z 96 rękopisów ma Φ_init = 0; percentyl jednostki z zerem (0,729) oznacza remis,
   nie przewagę.
7. Bramka rejestracji porównywała dotąd skrót całego pliku, co po dopisaniu R7 blokowało ponowne uruchomienie etapów
   TEST serii 1 i 2; poprawione przed R8 (`2359dfc`, sprawdzenie „tekst zarejestrowany musi pozostać prefiksem pliku”).
   Seria 4 ma jeden etap; jej bramka sprawdza tylko obecność R8 i brak niezacommitowanych zmian w kodzie.
8. **Przewidywania R8.5:** Φ_init ≥ 0,3 w Runtingerbuch i Landregister — trafione (0,468 / 0,424; TRAIN 0,568 / 0,300);
   „formuła wyjaśnia reset” w obu — **chybione**; Algorismus BRAK — trafione; VMS Φ_init < 0,1 i BRAK — trafione;
   reset także w zielniku A — trafione; NC-D zaliczona, `LAT-R`/`NAI-R` Φ_init ≤ 0,05 — trafione; „NC-S z p_D > 0,05
   wszędzie” — **chybione w 8 z 95 rękopisów** (p_D < 0,05; żaden < 0,01, więc żadne weto; wszystkie jednostki
   decyzyjne > 0,05; oczekiwane przy poprawnej kalibracji ok. 4,8, P(≥ 8 | 95; 0,05) ≈ 0,10); Spearman Φ_init–Δ dodatni
   i słaby — kierunek trafiony, nieistotny (0,12; p = 0,35).

## Wniosek serii 4 (bez nadinterpretacji)

Dwa rejestry, które zerują zależność na granicy wiersza, rzeczywiście są najbardziej „formułowe” w całym zbiorze
(ok. 40% wierszy od „Item”, wysoka gęstość powtórzeń frazowych), ale pre-rejestrowany test nie potwierdził, że to
formuła na początku wiersza wytwarza reset: na TEST wiersze-kontynuacje też mają zależność przez granicę poniżej
połowy zależności w wierszu (ρ* = 0,31 i 0,29; na TRAIN w Landregister 0,51), a różnica między wierszami od formuły
i kontynuacjami nie jest istotna i zmienia kierunek między połówkami. VMS ma ten sam podpis statystyczny w zielniku A
(Φ_init = 0), recepturach (0,138) i balneologii (0,110) — czyli także tam, gdzie formuł wierszowych nie ma wcale —
a powtarzanych fraz praktycznie nie ma w żadnej sekcji (R3 ≤ 0,0007). Wspólny jest więc wynik miary, nie mechanizm
widoczny na powierzchni tekstu; co go wytwarza w VMS — pozostaje otwarte. Manuskrypt pozostaje nieodczytany.

---

# SERIA 5 — usunięcie powtarzanych zwrotów w wierszu nie likwiduje zerowania zależności (R9)

Rejestracja R9 (`eba8523`) przed kodem (`5bb44e9`) i obliczeniami; wyniki `5b84596`. Bramka sprawdziła w historii git,
że commit rejestracji jest przodkiem commitu kodu. Liczby: `results/series5/SUMMARY_S5.md`; decyzje:
`results/series5/decisions.json`. Hipoteza pochodzi z opisowej korelacji serii 4 (pochodzenie post hoc, R9.0); dane
były oglądane w seriach 2–4.

## N23. Hipoteza „stałe zwroty w wierszu wytwarzają reset” — NIEPOTWIERDZONA (TEST i TRAIN)

Zwroty powtarzane mierzone z tą samą częstością co R3 (≥ 3 wystąpienia na 120 wierszy, przeliczone na całą połówkę:
θ = 12–14 wystąpień w rejestrach, 47–55 w VMS). C1 — trigramy, C2 — bigramy; usuwane są złącza w wierszu, ale tylko
pary, w których oba tokeny mają ≥ 2 glify (jak w P4b) — zwroty z tokenem jednoglifowym (np. `j̲ hwͤbe` 53× w Landregister)
niczego nie usuwają.

| TEST | usunięto par w wierszu | adj_w przed → po | Δ przed → po | reset po | Δ^R < 5. percentyl losowego usunięcia | klasa R9.4 |
|---|---|---|---|---|---|---|
| Runtingerbuch C1 (`It̄ ich gab` 47×, `ich gab ym` 39×, …) | 6,3% | 0,452 → 0,381 (−16%) | 0,548 → 0,474 (−14%) | **tak** | tak | NIE LIKWIDUJE |
| Runtingerbuch C2 (`It̄ ich` 66×, `ich gab` 57×, `gab ym` 47×, `lb R③` 44×, …) | 12,9% | 0,452 → 0,359 (−21%) | 0,548 → 0,455 (−17%) | **tak** | tak | NIE LIKWIDUJE |
| Landregister C1 (`zu ſenthe michils` 15×) | 0,9% | 0,526 → 0,522 | 0,543 → 0,542 | tak | nie | NIEINFORMATYWNY (< 1%) |
| Landregister C2 (usunięte głównie `der hirſchaft` 36×, `zu ſenthe` 27×, …) | 9,2% | 0,526 → 0,391 (−26%) | 0,543 → 0,409 (−25%) | **tak** | tak | NIE LIKWIDUJE |
| VMS C1 / C2 | **0%** (żaden trigram ani bigram nie osiąga progu) | bez zmian | bez zmian | tak | nie (0,180 / 0,179 vs 0,178) | NIEINFORMATYWNY |

- **Reset przetrwał każde usunięcie** w obu rejestrach, na TEST i na TRAIN, we wszystkich wariantach, także
  symetrycznym (S: usunięcie także par przez granicę o bigramie zwrotu). TRAIN, C1/C2: usunięto 2,8–9,8% par, spadek Δ
  6–17%; warianty S: spadek Δ 2–11% (TRAIN) i do 18% (TEST; w Landregister C1-S TEST, z 0,9% usuniętych par, Δ rośnie
  o 3%). p_Δ po usunięciu
  = 0,0025 (minimum przy B = 400). Losowe usunięcie tej samej liczby par nie zlikwidowało resetu w żadnym ze 100 losowań
  w żadnej analizie (NC-R i NC-F).
- **Zwroty niosą część zależności w wierszu:** spadek Δ po usunięciu zwrotów jest większy niż w 95% losowych usunięć tej
  samej liczby par w 7 z 8 analiz rejestrów C1/C2 (wyjątek — Landregister C1 TEST, gdzie usunięto 0,9%), a także
  względem usunięcia dopasowanego częstością tokenów we wszystkich 5 analizach, w których NC-F dało się ocenić. To jest
  tylko połowa zarejestrowanego kryterium swoistości (Δ); pełne kryterium (Δ **i** ρ) nie jest spełnione w żadnej
  z 8 analiz względem NC-R. W analizach C1/C2 z ≥ 1% usuniętych par adj_w spada o 16–26% na TEST i o 7–16% na TRAIN
  (warianty S na TRAIN: 6–16%) — za mało, by zlikwidować reset.
- **Dlaczego klasa formalna to NIE LIKWIDUJE, a nie OSŁABIA:** swoistość wymagała jednocześnie ρ^R > 95. percentyla
  kontroli. Na TEST adj_a w rejestrach jest ujemne (−0,096 i −0,018), więc osłabienie zależności w wierszu przesuwa
  ρ = adj_a / adj_w w dół (bardziej ujemne) — warunek na ρ nie mógł tam wykryć osłabienia. Na TRAIN adj_a jest bliskie
  zera albo dodatnie (Runtingerbuch +0,005, Landregister +0,066): w Landregister C2 TRAIN ρ wzrosło z 0,137 do 0,154
  i minęło 95. percentyl NC-R (0,155) o 0,001, a 95. percentyl NC-F (0,147) przekroczyło — klasa i tak NIE LIKWIDUJE,
  bo swoistość względem NC-R nie jest spełniona. Rozstrzygnięcia pozostają zgodne z rejestracją; odpowiedź
  (NIEPOTWIERDZONA) od tej wady nie zależy, bo reset w ogóle nie zniknął.
- **Miara pomocnicza ρ* (R9.3):** Runtingerbuch TEST 0,38 → 0,45 (C1) → 0,48 (C2) — nadal < 0,5 (TRAIN: już przed
  usunięciem 0,70, po 0,75); Landregister już przed usunięciem 0,60 (≥ 0,5), po C2 0,81.
- **Populacja (R9.5, opisowo):** C1 nie usuwa żadnej pary w 44 z 57 rękopisów (w 41 żaden trigram nie osiąga progu,
  w 3 osiąga, ale jego złącza zawierają token jednoglifowy); mediana usuniętych par 0%. Spadek Δ rośnie z R3 (Spearman
  0,33, p = 0,013) i z odsetkiem usuniętych par (0,39, p = 0,003) — zwroty podnoszą zależność w wierszu tam, gdzie
  występują, ale w rejestrach nie wytwarzają resetu.
- **Przewidywania R9.6:** „NIEPOTWIERDZONA” — trafione; „OSŁABIA” w rejestrach — formalnie chybione (klasa NIE
  LIKWIDUJE; według samego Δ osłabienie jest); „kilka–kilkanaście procent usuniętych par” — chybione dla Landregister C1
  (0,9%); VMS C1 NIEINFORMATYWNY — trafione; VMS C2 „NIE LIKWIDUJE albo OSŁABIA” — chybione (NIEINFORMATYWNY: brak
  bigramów o progowej częstości); ρ*^R w Runtingerbuch > 0,5 — chybione na TEST (0,45 / 0,48), na TRAIN spełnione, ale
  ρ* było > 0,5 już przed usunięciem (0,70); spadek Δ rośnie z R3 — trafione.

## N24. VMS: drugiej części hipotezy nie da się sprawdzić usunięciem — VMS nie ma zwrotów o tej częstości

W VMS TEST (1901 wierszy; progi liczone z 1870 wierszy o ≥ 3 tokenach i 1893 o ≥ 2) żaden trigram nie występuje
≥ 47 razy i żaden bigram ≥ 48 razy (TRAIN: ≥ 55) — przy tej samej częstości, przy której rejestry mają 20–25 typów
bigramów i 1–6 typów trigramów. Usunięcie niczego nie zmienia, więc wynik jest NIEINFORMATYWNY i formalny warunek R9.4
dla VMS („C2: NIE LIKWIDUJE albo OSŁABIA”) nie jest spełniony. Merytorycznie to kontrast: reset VMS nie pochodzi od
zwrotów powtarzanych **z częstością, z jaką występują w rejestrach**. VMS ma powtórzenia rzadsze: najczęstsze bigramy
TEST `s aiin` 31× (z jednoglifowym `s`), `or aiin` 23×, `chol daiin` 16× (ok. 1,2 i 0,8 na 100 wierszy wobec progu
2,5) — w liczbach bezwzględnych więcej niż próg rejestrów (12–14), ale VMS jest 4 razy dłuższy. Takich rzadszych
zwrotów nie testowałem (N25.3); a formuły na początku wiersza VMS ma w recepturach i balneologii (seria 4: Φ_init
0,138 i 0,110), choć zerowanie występuje także w zielniku A, gdzie formuł nie ma.
Dante (`ITA-V`) też nie ma zwrotów o tej częstości (2 częste bigramy z jednoglifowym `l`, niebrane do par) i resetuje.
Algorismus: w zarejestrowanym przebiegu P4b-S (ziarna E8b) bez resetu (górna granica ρ 0,90), ale wariant C1-S, który
niczego nie usuwa, przy innym ziarnie daje reset (górna granica ρ 0,73) — status Algorismusa zależy od ziarna. C2 usuwa
w nim 1,0% par (`wie uil` 17, `daz iſt` 13; częstsze `1 3`, `1 2` mają tokeny jednoglifowe).

## N25. Ograniczenia serii 5

1. **Pochodzenie post hoc i oglądane dane** (R9.0).
2. **Wada reguły swoistości** (N23): warunek na ρ jest ślepy na osłabienie, gdy adj_a ≤ 0. W przyszłej rejestracji
   swoistość powinna opierać się na Δ i adj_w.
3. **Próg zwrotu (częstość R3)** jest jeden; zwroty rzadsze niż 2,5 na 100 wierszy nie są usuwane, a warianty zapisu
   (`It̄` / `Jt̄` / `Item`) nie są łączone w jeden zwrot. Usunięcie „wszystkich” powtórzeń (np. ≥ 3 wystąpień bez
   skalowania) usunęłoby w VMS część par — ale taki wariant nie był zarejestrowany i nie został policzony.
4. **NC-F nie dało się ocenić** dla Runtingerbuch C2 (niedobór 58% TEST, 20% TRAIN): pary zwrotów zajmują większość
   komórek najczęstszych tokenów.
5. **Kontrole liczone taniej** (B = 100, 50 podpróbek) niż wynik po usunięciu (B = 400, 200 podpróbek); porównanie
   swoistości używa estymat punktowych, na które to wpływa tylko przez precyzję linii bazowej.
6. **Odtworzenie E8b:** warunek przerwania w `run_series5.py` porównuje tylko Δ (tolerancja 1e-12) i flagę reset na TEST
   i jest sprawdzany po zapisaniu plików JSON; niezależna weryfikacja porównała wszystkie pola wariantu „przed” dla
   5 jednostek TEST z `E8b_P4bS.json` — zero różnic.

## Wniosek serii 5 (bez nadinterpretacji)

Usunięcie powtarzanych zwrotów wewnątrz wiersza osłabia zależność w wierszu rejestrów (o 16–26% na TEST w analizach
z ≥ 1% usuniętych par; spadek Δ większy niż w 95% losowych usunięć — połowa zarejestrowanego kryterium swoistości),
ale **nie likwiduje** zerowania zależności na granicy wiersza — ani w Runtingerbuch, ani w Landregister Sorau, ani na
TEST, ani na TRAIN. Trop z serii 4 się nie potwierdził: po formule na początku wiersza (seria 4) także stałe zwroty
w wierszu (seria 5) nie wyjaśniają resetu w rejestrach. VMS nie ma zwrotów o częstości, z jaką występują w rejestrach,
a zeruje zależność także w zielniku A, gdzie nie ma formuł wierszowych — żaden z tych dwóch mechanizmów nie wyjaśnia
jego resetu; rzadszych powtórzeń nie testowałem. Co go wytwarza — pozostaje otwarte. Manuskrypt pozostaje nieodczytany.

---

# SERIA 6 — wyniki negatywne, kontrole niezaliczone i ograniczenia (R10)

Liczby: `results/series6/SUMMARY_S6.md`; decyzje: `results/series6/decisions.json`.

## N26. Alografia słowna nie wytwarza efektu krawędzi wiersza P5 (odpowiedź Q1: NIE)

| ΔLL na TEST [bit/token] | z alografią (HEB-L / ARA-AL) | bez alografii (HEB-0 / ARA-0) | VMS (seria 2) |
|---|---|---|---|
| P5a — początek wiersza | HEB 0,019 [0,010; 0,028] / ARA 0,015 [0,006; 0,025] | HEB 0,019 [0,010; 0,028] / ARA 0,018 [0,009; 0,028] | 0,364 [0,300; 0,440] (NULL-SHUF-50 niezaliczona) |
| P5b — koniec wiersza | HEB 0,001 [−0,006; 0,010] / ARA −0,003 [−0,009; 0,003] | HEB 0,005 [−0,003; 0,013] / ARA 0,008 [0,001; 0,017] | **0,256** [0,188; 0,334] (kontrole zaliczone) |

- Formy końcowe i kontekstowe nie zmieniają wyniku: różnica między wariantem z alografią i bez niej wynosi od −0,011
  do +0,0004 bita (P5a i P5b w obu pismach), bo w tych pismach kształt litery zależy od pozycji w **słowie**, która
  jest taka sama na krawędzi wiersza i we wnętrzu. Kontrola pozytywna (S6-1) pokazuje, że test wykryłby efekt o natężeniu
  VMS. Formalnie: Q1 = NIE (żadne pismo i krawędź z EFEKTEM ALOGRAFICZNYM; hebrajskie P5a niepozytywne przez kontrole,
  N27).
- Opisowo (P3, informacja pozycji o glifie): HEB-L U = 0,0004 / 0,0004, ARA-AL 0,0020 / 0,0020 (VMS 0,060 / 0,033);
  P1-sel: najsilniejszy znacznik końca wiersza `ם` (E = 1,21) i `ة` w formie końcowej (E = 1,40) wobec `g` w VMS
  (E = 22,3).
- **Wniosek z zakresem:** efekt P5b VMS — jedyny z pary P5, który w VMS przechodzi kontrole — nie jest zwykłą alografią
  słowną typu form końcowych czy kontekstowych (sprawdzone na dwóch pismach); jest zjawiskiem poziomu wiersza. Dla P5a
  VMS (formalnie negatywny) wniosek nie ma oparcia w kontrolach.

## N27. P5 jest na tych zbiorach słabo skalibrowany — kontrole niezaliczone

| TEST | ΔLL | NULL-SHUF-50 (p < 0,05) | BANANA-50 (p < 0,05) |
|---|---|---|---|
| HEB-L P5a | 0,019 [0,010; 0,028], p_Holm 0,002 | **25/50** | **17/50** |
| HEB-0 P5a | 0,019 [0,010; 0,028], p_Holm 0,002 | **20/50** | **24/50** |
| HEB-AL P5a | 0,028 [0,019; 0,038], p_Holm 0,002 | **16/50** | **50/50** |
| HEB-L / HEB-0 P5b | 0,001 / 0,005 (n.s.) | 3/50 / 5/50 | **19/50** / **27/50** |
| HEB-AL P5b | 0,104 [0,017; 0,203], p_Holm 0,007 | 4/50 | **23/50** |
| ARA-AL P5b | −0,003 (n.s.) | 1/50 | **6/50** |
| ARA-0 P5b | 0,008 [0,001; 0,017], p_Holm 0,016 | 0/50 | **46/50** |

- Na tekście przetasowanym w wierszach albo zastąpionym BANANA (te same długości tokenów, losowe glify) P5a w hebrajskim
  daje p < 0,05 w 16–50 z 50 ziaren, a BANANA-50 zawodzi dla P5b we **wszystkich** pięciu wariantach (6–46 z 50).
  Test P5 jest tu antykonserwatywny: mały dodatni ΔLL hebrajskiego P5a (0,019–0,028) jest nie do odróżnienia od
  artefaktu i według reguły nie jest pozytywny. BANANA zachowuje długości tokenów; gdy długość zależy od pozycji
  w wierszu, nie jest czystą kontrolą (jak dla H8b w `LAT-DIPL`, N11 — w serii 2 P5b `LAT-DIPL` przeszedł BANANA-50,
  0/50). Przyczyn tu nie diagnozowałem.
- Dla VMS: P5a miał niezaliczoną kontrolę NULL-SHUF-50 (6/50, limit 5; seria 3) i jest negatywny; P5b VMS przechodzi
  obie kontrole (0/50 i 0/50). Seria 6 pokazuje, że kontrole P5 trzeba liczyć na każdym nowym korpusie — kalibracja
  zależy od danych.
- Klasy R10.4 HEB „BRAK EFEKTU” dla P5a wynikają z niezaliczonych kontroli, nie z zerowej estymaty.

## N28. Wypełniacze i znaki końca wiersza w rękopisach hebrajskich — efekt widoczny punktowo, formalnie niepozytywny (Q2: nie)

HEB-AL (z wypełniaczami zapisanymi w nawiasach kwadratowych **oraz** ze znakami `:` `'` `˙`) P5b = 0,104 [0,017; 0,203],
p_Holm 0,007, NULL-SHUF-50 4/50 — o ok. 0,103 bita więcej niż HEB-L (0,001; bez wypełniaczy i bez tych znaków) — ale
BANANA-50 23/50 (niezaliczona), więc według reguły P5b nie jest pozytywny i odpowiedź Q2 brzmi „nie”. Kontrast
HEB-AL/HEB-L (tak zarejestrowany w R10.4) obejmuje razem wypełniacze i znaki — poza nawiasami jest 4157 `:` (z `׃`), 2361 `'`
i 608 `˙`, z czego 1287, 199 i 211 w ostatnim tokenie wiersza — więc efektu nie da się przypisać samym wypełniaczom.
Wypełniacze i znaki to krótkie tokeny na końcu wiersza, a BANANA zachowuje długości — efekt nie daje się oddzielić od
artefaktu długości. Opisowo: P1-sel wybiera `/` (kreska wypełniacza) jako znacznik końca wiersza, E = 259 [136; 929];
P3-last U = 0,021 (VMS 0,033). Nawet punktowo efekt jest poniżej dolnej granicy VMS (0,104 < 0,188).

## N29. Ograniczenia serii 6

1. **Przewidywania R10.5:** „BRAK EFEKTU we wszystkich wariantach A i Z” — chybione dla ARA P5a (mały efekt
   niealograficzny, S6-2); kontrola pozytywna zaliczona — trafione; Q1 „NIE” — trafione; Q2: „P5b pozytywny w HEB-AL”
   — chybione formalnie (N28), „P5a negatywny w obu” — trafione; P3-last w A ≈ 0 — trafione.
2. **Dane oglądane wybiórczo przed rejestracją** (R10.0): przykłady wypełniaczy na końcu wiersza znałem, przewidywanie
   Q2 było przez to poinformowane.
3. **Chronologia:** git dowodzi, że rejestracja (16:49:01) została zacommitowana przed kodem analiz (16:51:44) i przed
   obliczeniami (start ok. 16:51:46); nie dowodzi chwili napisania kodu.
4. **Hebrajski: 94 rękopisy po 1–9 stron**; połówki TRAIN/TEST pochodzą z tych samych rękopisów, a rękopisy
   jednostronicowe są tylko w TRAIN. Bootstrap po stronach nie oddaje zmienności między rękopisami.
5. **Arabski: formy kontekstowe wyprowadzone algorytmicznie** z typów łączenia (tak pisze każdy skryba, ale warianty
   kaligraficzne końca wiersza — np. wydłużenia — nie są w transkrypcji RASAM).
6. **Pojedyncze rękopisy** (16 arabskich, 20 hebrajskich, oba warianty) bez kontroli — tylko opisowo: 35 ze 144
   przedziałów nie obejmuje 0, z czego 26 ujemnych i 9 dodatnich; P5a — 0 dodatnich i 14 ujemnych; ARA-AL P5b — 7 ujemnych,
   0 dodatnich.
7. Transkrypcje są ground truth do HTR (konwencje projektów), nie wydania krytyczne.
8. Erratum do R10 (plik rejestracji zamrożony): lukę „brak pisma z alografią pozycyjną” R10 przypisuje N16/N22 — właściwe
   miejsca to N16.1 (formy końcowe w serii 2) i N19.6 (ograniczenia serii 3).

## Wniosek serii 6 (bez nadinterpretacji)

Pisma, w których kształt litery zależy od pozycji w słowie, nie wytwarzają efektu krawędzi wiersza P5: z formami
końcowymi i bez nich ΔLL jest praktycznie taki sam — dla P5a ok. 20 razy mniejszy niż w VMS, dla P5b bliski zera —
choć ten sam test na tych tekstach wykrywa wszczepiony efekt o natężeniu VMS. Efekt P5b VMS (jedyny z pary, który
przechodzi kontrole) nie jest więc zwykłą alografią słowną — w obu sprawdzonych pismach; jest zjawiskiem poziomu
wiersza. Wypełniacze i znaki końca wiersza w rękopisach hebrajskich dają efekt widoczny punktowo, ale nieodróżnialny
od artefaktu długości tokenów i mniejszy niż w VMS. Ujawnione przy okazji: P5 bywa źle skalibrowany na nowych
korpusach (kontrole w hebrajskim i BANANA-50 dla P5b niezaliczone). Manuskrypt pozostaje nieodczytany.

---

# Seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`): metody AI i kryptoanalizy

Pełne opisy: [`negative_results/NEGATIVE_RESULTS_S7.md`](../negative_results/NEGATIVE_RESULTS_S7.md); liczby:
[`results/series7/SUMMARY_S7.md`](series7/SUMMARY_S7.md); błędy implementacji:
[`negative_results/IMPLEMENTATION_ERRORS_S7.md`](../negative_results/IMPLEMENTATION_ERRORS_S7.md).

## N30. Solver podstawieniowy: żadna z 22 konfiguracji nie osiąga na VMS progu „solve-like” (C1: 0/22)

Najbliżej: wariant pozycyjny z modelem hebrajskim, mediana G_TEST 0,513 (U2) i 0,419 (U1) wobec τ = 0,681; 14 z 22
median jest ujemnych. Kandydackiej hipotezy odszyfrowania nie ma; kryteria C5–C7 nie były uruchamiane.

## N31. Kalibracja: V2·LAT, V3·LAT, V3·DEU, V3·ARA niezaliczone — te hipotezy pozostają nietestowane

V2/V3 z łacińskim LM: przebiegi zerowe przewyższają prawdziwe szyfry (G do 3,285 i 2,038); V3·DEU i V3·ARA: odzysk klucza
0,779 i 0,037 (mediany).

## N32. Miara G jest podatna na zdegenerowane klucze wiele-do-jednego

Tekst losowy, któremu solver przypisał same `x`, dostaje z LM Pliniusza (liczby rzymskie) G = 3,284. Próg musi pochodzić
z przebiegów zerowych; sama wartość G nie świadczy o odczycie.

## N33. „Zależność sąsiednia” HMM to skupianie podobnych klas, nie kolejność słów w wierszu

Δ_dep = 0,160 [0,124; 0,202], ale po tasowaniu w wierszach zostaje 0,105–0,146 w 10/10 ziarnach (NULL-SHUF-10 niezaliczona).
Tasowanie w wierszach nie rozróżnia skupiania w wierszu, akapicie i na stronie.

## N34. Sekcja nie zmienia wykrywalnie następstwa klas (ZL3b 0,022 [−0,008; 0,050], p_Holm 0,076)

## N35. Klasy HMM niestabilne (ARI_seed 0,481, ARI_half 0,275); K = 16 na górnej granicy siatki

Z sześciu warunków stabilności niespełnione trzy (także przewaga ARI_seed nad tekstem losowym: 0,114 < 0,2). Opisy
klas w `structure.json` nie są wynikiem tej serii.

## N36. Żaden mechanizm nie odtwarza VMS (część D): najlepiej 4/16 cech; rozstrzygnięcie „nierozstrzygnięte”

Cech F2, F8, F9, F10, F12, F16 nie odtworzyła żadna z 26 konfiguracji. Zarejestrowany generator self-citation dryfuje
(wada implementacji); wersja z kontrolą długości (ES7-1, post hoc) — 2/16. D7 zawyża efekty krawędzi przez mieszanie
alfabetów.

## N37. Ilustracje: poziom 2 zablokowany (E-CAL-2 niewykonalna), poziom 1 = układ strony, nie rośliny

Poziom 1 istotny tylko przy statystyce marginesu (odchylenie D8, p = 0,002); statystyka zarejestrowana pierwotnie
p = 0,360, cechy HSV + HOG p = 0,255; EUR-MS jest jedyną pulą stron rękopisów, a strony VMS spoza sekcji zielnikowej
trafiają do niej w 100% (zielnikowe w 73%). Pula CHN nie jest czysto botaniczna (ok. 20 z 52 podpisów to zwierzęta i
minerały). Najważniejsze zielniki referencyjne były z tej sesji niedostępne.

## N38. Ograniczenia serii 7

1. TEST VMS używany do ewaluacji w seriach 1–6 (nigdy do dopasowania modeli tej serii).
2. Progi ARI ustalone a priori bez kalibracji; bootstrap kontrol jednodokumentowych po akapitach (D1).
3. D3/D4/D7 z liczbą symboli kalibracji, nie z S = 18 (D2); D6 i D7 obciążone wadami implementacji (N36).
4. Mały korpus LM łaciny (Pliniusz NH XVI) z liczbami rzymskimi.
5. Brak przewidywań zapisanych przed obliczeniem (R11 ich nie zawiera) — nie da się ocenić trafności oczekiwań.
6. Manifest etapu `calibrate` zapisał HEAD z końca etapu (błąd E2; bez wpływu na liczby).
7. Pula VMS-H ma 119 ze 129 stron sekcji H (błąd E4); D0 losuje glify z rozkładu bloku, nie całego TRAIN (E5);
   kryterium (b) kalibracji było w kodzie sprzężone z (a) — naprawione, bez wpływu na decyzje (E3).
8. Rozmiary kontrol B po obcięciu do całych akapitów: od 4 514 / 4 440 (LAT-P) i 11 746 / 11 821 (LAT-R, MONO-LAT) do
   19 166 / 15 814 tokenów (NAI-R, NAI-L).
9. „Remis” w rozstrzygnięciu D (rodziny w odległości ≤ 1 cechy od najlepszej) to interpretacja z kodu, niezapisana w R11.
10. Kalibracja solvera na tekstach nie dłuższych niż VMS, ale bez warunków właściwych VMS (21–30 jednostek EVA,
    usunięte tokeny nieczytelne).

## Wniosek serii 7 (bez nadinterpretacji)

Najlepiej zbadana metoda nienadzorowanego odczytu (wyżarzanie z modelem języka) działa na szyfrach tej długości w pięciu
językach — i nie znajduje w VMS prostego podstawienia żadnego z nich. Model struktury bez języka docelowego potwierdza,
że pozycja w wierszu i etykieta ręki zmieniają statystykę następstwa słów, ale klasy słów są niestabilne i nie mają
interpretacji. Żaden minimalny model mechanizmu (język, szyfr, Naibbe, kopiowanie) nie odtwarza cech wiersza VMS.
Analiza obrazów nie wychodzi poza podobieństwo układu strony rękopisu. Wniosek R11: **„Metoda wykrywa strukturę/statystykę,
ale nie daje odczytu”**. Manuskrypt pozostaje nieodczytany.

---

# Seria 8 (rejestracja R12, `R12_VERBOSE_CRIB.md`): dekoder szyfru rozwlekłego i criby z wnętrza manuskryptu

Pełne opisy: [`negative_results/NEGATIVE_RESULTS_S8.md`](../negative_results/NEGATIVE_RESULTS_S8.md); liczby:
[`results/series8/SUMMARY_S8.md`](series8/SUMMARY_S8.md); wnioski: [`results/series8/CONCLUSIONS_S8.md`](series8/CONCLUSIONS_S8.md);
zdarzenia i błędy: [`negative_results/IMPLEMENTATION_ERRORS_S8.md`](../negative_results/IMPLEMENTATION_ERRORS_S8.md).

## N39. Dekoder szyfru rozwlekłego: VMS bez dopasowania w żadnym z 30 przebiegów (V1: 0/3 języków)

Łacina, włoski, arabski × 5 ziaren × ZL3b/IT2a: G_TEST od −0,523 do −0,185 (progi τ 0,071 / 0,355 / 0,212); zgodność
odszyfrowań między ziarnami średnio 0,23–0,31. VMS leży daleko poniżej τ i najlepszych przebiegów zerowych, w zakresie
szyfrów złego języka (dla włoskiego dwa z nich mają G niższe niż VMS).

## N40. VMS leży poza skalibrowanym obszarem dekodera

Segmentacja MDL tokenów VMS daje ≈ 1450–1510 morfów (kalibracja: 358–605); już Naibbe łaciny z regułami krawędzi (NAI-L,
861 jednostek) nie został odzyskany (G −0,073 < τ_LAT). Nie znaleziono tylko szyfrów podobnych do zbadanych tablic
Naibbe/K5, w trzech skalibrowanych językach.

## N41. Niemiecki (0/10) i hebrajski (3/5, brak separacji) nie zaliczyły kalibracji — hipotezy nietestowane

ES8-1 (post hoc, po jednym przebiegu): w zdiagnozowanym przebiegu niemieckim cel dekodera nagradza błędny klucz (problem
modelu); w zdiagnozowanym hebrajskim zawiodło wyszukiwanie; szyfry złego języka dostają z modelem hebrajskim G
porównywalne z prawdziwymi.

## N42. Etykiety zodiaku nie są stałym kodem dni (H-K1 odrzucona)

S1 = 0,188 (ZL3b) / 0,156 (IT2a) — nie więcej niż dla zwykłych słów VMS tej samej długości (0,230 / 0,224). Test nie
widzi kodu homofonicznego ani rozwlekłego (mapa mechanizmów: S1 0,003 i 0,0003).

## N43. Nie znaleziono nazw znaków i miesięcy jako izomorfów na ich stronach (H-K2: 0/20 testów)

10 list × U1/U2; kalibracja zaliczona dla wszystkich (P1 20/20, N1 0/20); na VMS p_Holm = 1,0 wszędzie. Ślepe plamki:
Naibbe 0/20 wykryć, homofonia 0–12/20, crib tylko na 5 stronach — dla krótkich słów hebrajskich i arabskich 0–6/20.

## N44. Prognozy R12: chybiona dla niemieckiego, częściowo trafna dla hebrajskiego

R12 §7 przewidywał zaliczenie kalibracji dla DEU („prawdopodobnie”) — wynik 0/10. Dla HEB przewidywał niezaliczenie (a)
przez nieprzewidywalność hebrajskiego bez spacji — (a) niezaliczone (3/5), ale odzysk bywa możliwy (CER ≈ 0,08), a w
zdiagnozowanym przypadku zawiodło wyszukiwanie. Pozostałe sześć prognoz trafnych (NS8-8).

## N45. Ograniczenia serii 8

1. TEST VMS używany do ewaluacji w seriach 1–7.
2. Parametry dekodera ustalone na prototypie (dane nierejestrowane), kilkukrotnie poprawiane po porażkach prototypu.
3. Mały model łaciny (τ_LAT = 0,071).
4. Kalibracja przerwana przez limit sesji i wznowiona z cache (I1); przeszukiwanie H-K2 wymienione na równoważne (D9).
5. Odczyty nazw miesięcy z literatury (Schwerdtfeger via Bax 2014), nie z własnej paleografii.
6. V5 i H-K3 (weryfikator) nieliczone — warunek V1 niespełniony.

## Wniosek serii 8 (bez nadinterpretacji)

Szyfr Naibbe łaciny i włoskiego oraz jego uogólnienie z losowymi tablicami (łacina, włoski, arabski) dają się złamać bez
klucza na długości VMS — ale nie w niemieckim, nie niezawodnie w hebrajskim i nie po dodaniu reguł krawędzi wiersza; ten
sam dekoder nie znajduje w VMS żadnego dopasowania. Etykiety zodiaku nie są stałym kodem dni, a nazw znaków i miesięcy nie
znaleziono jako słów zaszyfrowanych słowo-w-słowo na ich stronach. VMS nie spełnia żadnego z
warunków, które umożliwiły przypadki „Astra” (znany mechanizm, crib, niezależny weryfikator). Wniosek R12: **„Metoda
wykrywa strukturę/statystykę, ale nie daje odczytu”**. Manuskrypt pozostaje nieodczytany.

## N46. Z modelem łaciny średniowiecznej VMS nadal nie daje dopasowania (seria 9, V1 niespełnione)

LAT-D: G_TEST VMS ZL3b −0,074…−0,030, IT2a −0,070…−0,025 (10/10 ujemnych), τ = 0,275; strażnik wielokrotności
niespełniony (mediana −0,052 < 0,126). VMS w zakresie przebiegów zerowych złego języka (NS9-1).

## N47. Dekoder nie odzyskuje łaciny medyczno-scholastycznej przy żadnym modelu; model medyczny niekalibrowalny

HM (4 odłożone rękopisy): CER 0,816–0,916 dla LAT-P, LAT-D, LAT-DM × K4/K5. LAT-DM (7 rękopisów): K4 0/5, K5 1/5 — nie
zaliczył kalibracji (NS9-2, NS9-3). Ślepa plamka dekodera.

## N48. Negatywne V1 serii 8 dla łaciny i włoskiego dotyczy rejestru tekstów kalibracyjnych

Pod LAT-P poprawne odszyfrowania HU mają G −0,033 i 0,046 < τ 0,071; G prawdy całego HM (m2) −0,246. Pod ITA-V G prawdy
całego IM (m2) 0,256 < τ_ITA 0,355. Wniosek ITA serii 8 prawdopodobnie nie obejmuje średniowiecznej prozy włoskiej (pełnej
kalibracji ITA-D ani szyfru IM w m3 nie było) (NS9-4).

## N49. Test okresowości polialfabetu nie zaliczył kalibracji — nie zastosowany do VMS

Wariant C wykrywa Naibbe z regułą krawędzi wiersza (NAI-L, p = 2/201 ≈ 0,00995 / 1/201 ≈ 0,0050), wariant W ma 2/20 fałszywych wykryć dla
C-MONO w ITA. O szyfrze polialfabetycznym w VMS seria 9 nic nie mówi; ślepe plamki: Alberti nieregularny 0–1/20,
Vigenère z kluczem ciągłym przez akapity 0–20/20 (NS9-6, NS9-7).

## N50. Podział po składkach: H1a i H12a zmieniają kategorię, H11 nieobliczalna

TEST = jedna składka (T). H1a: niedodatnia → dodatnia (BANANA p 0,021 → 0,097); H12a: dodatnia → niedodatnia (NULL-SHUF
p 0,477 → 0,008); H11: jedna sekcja w TEST (D3) (NS9-8).

## N51. Bramka „inne jednostki” zamknięta; niemiecki bez zmian po zawężeniu modelu do XV w.

VMS 1449–1494 morfów MDL przy U1/U2/U3 wobec limitu 721–763; 3b nieuruchomiony. DEU-0-15 (podzbiór DEU-0): K4/K5 CER
0,907/0,827, różnica entropii z DEU-0 < 0,05 bita; innej domeny niemieckiej nie testowano (NS9-5, NS9-9).

## N52. Ograniczenia serii 9

1. Łacina średniowieczna tylko w transkrypcjach dyplomatycznych (skróty nierozwinięte); wariant z rozwiniętymi skrótami
   niewykonalny w repozytorium; brak drugiego korpusu HEB/ARA (NS9-10).
2. m3 to pojedyncze przebiegi (HU z LAT-D: K4 0,964 vs K5 0,039).
3. Podział po składkach dał TEST z jednej składki.
4. Etap audytu przerwany restartem kontenera i wznowiony z cache (deterministyczność 2/2).
5. Uwaga arytmetyczna D2 (v) była błędna; prognozy: 7 trafnych, 4 częściowo, 1 chybiona, 1 nierozstrzygalna.

## Wniosek serii 9 (bez nadinterpretacji)

Lepszy model łaciny (średniowieczny) nie zmienia wyniku dekodera na VMS (VMS nadal poza zasięgiem jego mocy); audyt pokazał
natomiast, że negatywne V1 dekodera serii 8 dla łaciny (i prawdopodobnie włoskiego) dotyczy tekstu jawnego w rejestrze
zbliżonym do tekstów kalibracyjnych, a łacina medyczno-scholastyczna (z nierozwiniętymi skrótami) jest ślepą plamką
dekodera; solvera serii 7 nie przeliczano. Test okresowości polialfabetu nie przeszedł kontroli ujemnych i nie
był stosowany do VMS. Efekty krawędzi wiersza serii 1 w większości przetrwały podział po składkach (na TEST z jednej
składki). Inne inwentarze jednostek nie sprowadzają VMS do zasięgu dekodera. Wniosek R13: **„Metoda wykrywa
strukturę/statystykę, ale nie daje odczytu”**. Manuskrypt pozostaje nieodczytany.

## N53. Szyfr dyplomatyczny XV w. wg karty Tranchedino (DIPL-15) nie odtwarza VMS (seria 10)

48 konfiguracji (24 warianty × LAT-D / Dante): LAT 2–5/16, ITA 1–3/16 cech VMS TEST (ZL3b); najlepsza 5/16 przy progu
13/16; rodziny serii 7 ≤ 4/16. Bramka Fazy 2 (kalibracja dekodera) zamknięta (NS10-1).

## N54. Efekty wiersza i zwarty słownik VMS poza zasięgiem DIPL-15

F9–F12 VMS wielokrotnie powyżej przedziałów replik (F9 0,188 wobec ≤ 0,004); VMS ma 1306 morfów MDL wobec median DIPL-15
4768–9444,5 i niższą entropię warunkową znaku w słowie (2,068 wobec 2,92–3,10). Prognozy E1/E2 chybione (NS10-2–NS10-4).

## N55. Struktura karty (baza + znak samogłoski, wspólne afiksy nomenklatora) zmienia tylko F15

DIPL-15-R z losowymi kodami (2 konfiguracje wybrane na TRAIN): LAT 4/16 vs 5/16, ITA 2/16 vs 3/16 — w obu traci F15 (NS10-5).

## N56. Ograniczenia serii 10

1. Transkrypcja karty ze zrzutu ekranu, bez paleografa; obraz ONB niedostępny z sesji.
2. Zapis znaków w jednostkach VMS, granice słów, zastępczy nomenklator, Dante jako tekst włoski (ITA-D za krótki).
3. K4 zaliczone dopiero po odchyleniu D2 (tolerancja 10⁻¹²); bitowo — nie (NS10-7).
4. Prognozy: 4 trafne, 1 częściowo, 1 chybiona (E1/E2).

## Wniosek serii 10 (bez nadinterpretacji)

Generator szyfru dyplomatycznego zbudowany według warstw karty klucza z kancelarii Sforzów (homofony, podwojenia, nulle,
słowa kodowe, pary samogłoska+spółgłoska, nomenklator), zapisany jednostkami pisma VMS, odtwarza najwyżej 5 z 16 cech
VMS — o 1 cechę więcej niż najlepsza rodzina serii 7 (D7 4/16), daleko od progu 13. W 4 sprawdzonych konfiguracjach procedura
porównania nie odrzuca prawdziwego generatora (13–16/16). VMS ma efekty wiersza i zwarty słownik, których ten generator
w badanej siatce nie wytwarza. Wniosek R14: **„Metoda wykrywa strukturę/statystykę, ale nie
daje odczytu”**. Manuskrypt pozostaje nieodczytany.
