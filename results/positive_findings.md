# Wyniki pozytywne

Tu trafia **wyłącznie** to, co przeszło kryteria z `PRE_REGISTRATIONS.md` na zbiorze TEST (92 folia, które nie
brały udziału w budowie żadnego modelu ani słownika). Dla H1–H12 oznacza to łącznie: próg wielkości efektu, p po korekcie
Holma < 0,01 oraz kontrolę negatywną właściwą dla testu. H10 (P7) i H0 (P8) mają własne, pre-rejestrowane kryteria
(replikacja z p < 0,01 i brak odtworzenia przez Naibbe; zgodność ze skanami ≥ 90%) — też spełnione. Wszystkie liczby pochodzą z `results/SUMMARY.md` (generowany z plików JSON).

**Żaden z tych wyników nie jest odczytaniem manuskryptu ani znaczeniem choćby jednego słowa.** Są to właściwości
statystyczne tekstu, które każda przyszła hipoteza (język, szyfr, mistyfikacja) musi odtworzyć.

Oznaczenia: E — iloraz częstości cechy na danej pozycji do jej częstości we wnętrzu tych samych wierszy;
`NULL-SHUF` — te same wiersze z tokenami przetasowanymi wewnątrz wiersza; `BANANA` — każdy token zastąpiony losowym
ciągiem glifów tej samej długości; n — liczba pozycji w próbie TEST.

---

## P1. Końcowe `m` jest znacznikiem końca wiersza (H1b)

| | TRAIN | TEST | NULL-SHUF (TEST) | BANANA (TEST) |
|---|---|---|---|---|
| E | 21,17 (369/2144) | **12,36** (257/1852) | 0,85 (p = 0,87) | 1,24 (p = 0,27) |
| p (10 000 permutacji w wierszu) | 1·10⁻⁴ | 1·10⁻⁴ (Holm 6·10⁻⁴) | | |

Odporność (H9, wszystkie warunki spełnione): IT2a E = 12,70; bez wierszy przerwanych rysunkiem E = 13,99; przecinek jako
brak spacji E = 12,06; ręka 1 E = 4,76, ręka 2 E = 15,32, ręka 3 E = 26,78 (IT2a p = 1·10⁻⁴, pozostałe p = 5·10⁻⁴). Skany (H0): cecha
„ostatni glif = m” zgodna z ZL3b w 95,7% wierszy (n = 116, 4 folia TEST; 20 z 23 końcowych `m` z ZL3b odczytanych
ze skanu jako `m`). Profil H1d: podobnie zachowuje się `g` (E = 22,3), słabiej `d` (E = 1,87).
Żaden wariant szyfru Naibbe tego nie odtwarza (E = 0,67 / 1,28 / 0,94 dla NAI-P / NAI-V / NAI-R; próg odtworzenia 1,5).

## P2. Galgant na początku akapitu (H1c)

TEST: E = **10,31**, 283 z 316 pierwszych słów akapitu zaczyna się od p/t/k/f; p = 1·10⁻⁴ (Holm 6·10⁻⁴); TRAIN E = 10,68.
NULL-SHUF E = 1,14 (p = 0,17), BANANA E = 1,02 (p = 0,43). IT2a E = 10,30. Naibbe: E = 0,37 / 0,58 / 0,89.
Skany: cecha „pierwszy glif = galgant” zgodna w 99,2% (n = 122).
To jest znany fakt (Currier 1976; Feaster 2022) — tutaj zreplikowany na odseparowanych foliach z kontrolami.

## P3. Pozycja w wierszu niesie informację o pierwszym i ostatnim glifie — więcej niż w prozie łacińskiej i w Naibbe (H3)

U = (MI(pozycja; glif) − bias) / H(glif), przy równej liczbie wierszy (485) w każdym korpusie, TEST:

| korpus | U pierwszy glif [2,5–97,5%] | U ostatni glif [2,5–97,5%] |
|---|---|---|
| **VMS** | **0,060** [0,051; 0,067] | **0,034** [0,025; 0,042] |
| Dante, wersety (ITA-V) | 0,024 [0,018; 0,030] | 0,051 [0,043; 0,056] |
| Naibbe na wersetach (NAI-V) | 0,023 [0,018; 0,030] | 0,004 [0,001; 0,008] |
| Naibbe NH XVI (NAI-P) | 0,005 [0,003; 0,007] | 0,002 [0,000; 0,005] |
| łacina, wiersze drukowane (LAT-P) | 0,002 [0,000; 0,003] | 0,001 [0,000; 0,003] |
| łacina pocięta losowo (LAT-R) | 0,000 [−0,002; 0,002] | 0,000 [−0,001; 0,003] |
| Naibbe pocięty losowo (NAI-R) | 0,000 [−0,002; 0,002] | 0,000 [−0,002; 0,002] |

Kontrole negatywne na pełnym VMS TEST: NULL-SHUF U = −0,0001 / 0,0004 (p = 0,59 / 0,15), BANANA U = −0,0001 / 0,0002.
**Ważne zastrzeżenie:** tekst z prawdziwą strukturą wiersza (wersety Dantego) ma zależność ostatniego glifu od pozycji
**większą** niż VMS (rymy). Efekty pozycyjne same w sobie nie są więc „niejęzykowe” — odróżniają VMS od prozy i od Naibbe,
nie od poezji.

## P4. Granica wiersza zeruje zależność między sąsiednimi słowami (H4)

Zależność „ostatni glif słowa → pierwszy glif następnego słowa”, TEST:

| | MI wewnątrz wiersza | MI przez granicę wiersza | R = gran./wewn. [przedział z połówkowych podpróbek foliów] | p (permutacja etykiet) |
|---|---|---|---|---|
| **VMS** | **0,182 bita** (13 746 par) | **−0,009** (1550 par) | **−0,05** [−0,15; 0,07] | 1·10⁻⁴ |
| NULL-SHUF | 0,006 | 0,009 | — | 0,55 |
| BANANA | −0,001 | 0,005 | — | 0,76 |
| łacina pocięta losowo (LAT-R) | 0,030 | 0,022 | 0,73 [−0,63; 2,65] | 0,37 |
| Dante (ITA-V) | 0,145 | 0,013 | 0,09 [−0,02; 0,24] | 5·10⁻⁴ |

Warunek ważności metody (przedział R zawiera 1 dla tekstu łamanego arbitralnie): spełniony dla LAT-R i NAI-R.
W VMS słowo na końcu wiersza nie „przewiduje” pierwszego glifu następnego wiersza, choć wewnątrz wiersza zależność jest
silna. To zgodne z tezą Curriera o wierszu jako jednostce. Znów: wersety Dantego zachowują się podobnie (R = 0,09;
część efektu to artefakt mojej tokenizacji apostrofów, np. `l'amor` → `l` + `amor`).
**Adnotacja serii 3 (R7):** test H4 w tej postaci **traci status pozytywny** — kontrola NULL-SHUF z 50 ziarnami daje
p < 0,05 w 7/50 (limit 5); permutacja etykiet H4 jest antykonserwatywna, gdy wiersze różnią się zasobem glifów (test
jednostkowy w `tests/test_series3.py`). Sama właściwość VMS jest potwierdzona nową, skalibrowaną na VMS metryką P4b
(S3-2), ale **nie jest unikalna** — zob. `negative_findings.md`, N18.

## P5. Mechanizm: krawędź wiersza zmienia glif, a nie tylko słownictwo (H12a, H12b)

Średnia log₂-wiarygodność tokenów krawędzi na TEST (wyżej = lepiej), modele uczone tylko na TRAIN:

| | M0 (słowa wnętrza) | M_voc (pamięć słów pozycji) | M_tr (częstości przekształceń krawędzi) | M_both | **ΔLL = M_both − M_voc** [95% CI] | NULL-SHUF ΔLL |
|---|---|---|---|---|---|---|
| początek wiersza (H12a) | −13,07 | −12,36 | −12,41 | −12,00 | **+0,36** [0,30; 0,44], p = 0,001 | +0,0002 (p = 0,48) |
| koniec wiersza (H12b) | −14,13 | −13,61 | −13,62 | −13,35 | **+0,26** [0,19; 0,33], p = 0,001 | −0,005 (p = 0,94) |

Naibbe (NAI-P, NAI-V, NAI-R): ΔLL od −0,035 do −0,001 — brak efektu.
Nauczone parametry (TRAIN): na początku wiersza udział składnika „dopisany glif” rośnie z 0,03 (wnętrze) do 0,34, a
dopisywane są głównie `y` (0,30), `d` (0,29), `s` (0,14), `t` (0,11); podmiana pierwszego glifu (0,10) — głównie na `s`
(0,55) i `y` (0,26). Na końcu wiersza składnik „podmiana ostatniego glifu” rośnie z 0,04 do 0,21, a glifem podmieniającym
jest prawie zawsze `m` (0,73); dopisywane jest głównie `y` (0,63).
**Interpretacja dopuszczalna:** tokeny krawędzi są lepiej opisane jako zwykłe słowa z dodanym/zmienionym glifem
brzegowym występującym z podwyższoną częstością, niż jako osobny słownik — przy czym oba składniki razem są najlepsze
(sam M_tr ≈ sam M_voc: ΔLL(M_tr − M_voc) = −0,05 [−0,16; 0,06] dla początku wiersza i −0,01 [−0,11; 0,10] dla końca). **Niedopuszczalna:** cokolwiek o tym, co `y`, `m` czy galgant znaczą.
**Adnotacja serii 3 (R7):** H12a (początek wiersza) **traci status pozytywny** — NULL-SHUF-50: 6/50 ziaren p < 0,05
(limit 5; to ta sama kontrola co P5a serii 2). H12b (koniec wiersza) pozostaje pozytywny (0/50). Zob. N17.

## P6. Słownictwo zależy od sekcji — test „znaczenia” na ślepo (H11)

Słownik 46 słów (słowo → sekcja: zielnikowa H / balneologiczna B / receptury S; język Currier B) zbudowany na TRAIN:

| | trafność | pokrytych tokenów | 1000 losowych słowników o tej samej częstości | permutacja sekcji między foliami |
|---|---|---|---|---|
| TRAIN (w próbie) | 0,864 | 491 | 0,389 | — |
| **TEST (folia nieużyte)** | **0,638** | 370 | 0,374 (99. percentyl 0,471; p = 0,001) | 0,312 (p = 0,001) |

W obrębie jednej ręki (ręka 2: zielnik B vs balneologia): 0,855 vs 0,626 losowo, p = 0,002 — efekt nie wynika wyłącznie
z różnicy pisarzy. W obrębie ręki 3 (zielnik vs receptury) brak efektu (0,844 vs 0,849), ale tam 94% wierszy to receptury,
więc test ma znikomą moc.
**To nie jest tłumaczenie.** Wynik mówi tylko, że niektóre słowa są charakterystyczne dla sekcji — tak jak w każdym tekście
o kilku tematach (a także w szyfrze homofonicznym szyfrującym teksty o różnych tematach).

## P7. Replikacja „praw gramatycznych” Stalneckera jako regularności statystycznych (H10)

Port jego skryptu odtwarza jego ilorazy co do 0,001 (6,479 / 4,965 / 1,757 / 5,604 / 0,330). Na VMS TEST, z permutacyjnym
p, którego oryginał nie ma: GL13 = 30,4, GL32 = 5,56, GL54 = 1,74, GL57 = 5,56, GL85 = 0,23 (każde p = 5·10⁻⁴); żaden
z trzech wariantów Naibbe nie spełnia jego progów. GL13 jest u nas wyższy, bo liczymy tylko tekst akapitowy i początek
akapitu wg znaczników `<%>`, a on wlicza etykiety (typ locus `@`/`*`).
**Co z tego wynika:** GL13 to zjawisko z P2 (galgant `p` na początku akapitu), GL32 i GL57 — z P1 (`am` na końcu
wiersza); GL85 (niedobór `ch-` na początku wiersza) i GL54 (`sh-` na drugiej pozycji) to drobniejsze efekty pozycyjne
tej samej natury. Ich replikacja nie wspiera w niczym jego odczytania (koło szyfrowe R = 14, język
mongolsko-tybetański) — w poprzednim audycie wykazałem, że test cribów R = 14 jest skonstruowany tak, że każda rotacja
wychodzi „unikalna” z tym samym p.

## P8. Dane wejściowe zgadzają się ze skanami w cechach, na których opierają się P1–P2 (H0)

4 folia TEST (f2v, f26r, f111r, f113r), 123 wiersze, odczyt ze skanów Beinecke **przed** porównaniem z ZL3b
(commit `fb9ce21`, porównanie w następnym commicie). Liczba wierszy zgodna na wszystkich stronach (8/8, 10/10, 54/54, 51/51).
Zgodność: pierwszy glif = `y` 100% (19/19 pozytywów wspólnych), pierwszy glif = galgant 99,2%, ostatni glif = `m` 95,7%;
dokładny pierwszy glif 76% (25 z 29 rozbieżności to tożsamość galgantu t/k/p/f albo para r/s; pozostałe 4: p/r, a/o,
c/s, s/d), dokładny ostatni glif 91%. Kryterium ≥ 90% dla każdej cechy — spełnione.
Zastrzeżenie: czytelnikiem jest model językowy znający hipotezę H1; wycinki są w `results/scan_check/` do weryfikacji
przez człowieka.

## P9. (formalnie pozytywny, ale interpretacja obalona) H5b-s

Tokeny zaczynające się od `s` na początku wiersza częściej niż we wnętrzu dają po odcięciu `s` zwykłe słowo
(55% vs 7,7%, RR = 7,15, p = 5·10⁻⁶²). Test eksploracyjny E2 pokazuje jednak, że to efekt składu: we wnętrzu 80% słów na
`s` to słowa `sh-` (reszta `h…` nigdy nie jest słowem), na początku wiersza tylko 30%. Po wyłączeniu `sh-` RR = 1,05
(p = 0,25). Prawdziwy wynik brzmi więc: **słowa `sh-` są na początku wiersza rzadsze** (zgodnie z GL85 dla `ch-`),
a nie „`s` jest przedrostkiem”.

---

# SERIA 2 — kontrola na prawdziwych rękopisach średniowiecznych (rejestracje R5, R6)

Dane: 111 rękopisów z transkrypcjami dyplomatycznymi (łamanie wierszy i skróty zachowane), w tym `LAT-DIPL`
= 23 łacińskie rękopisy prozą z XIV–XV w.; pełna lista z sygnaturami: `results/series2/MANUSCRIPTS.md`.
Wszystkie liczby: `results/series2/SUMMARY_S2.md` (generowany z JSON), wyniki rękopis po rękopisie:
`results/series2/PER_MANUSCRIPT.md`. Kryterium „pozytywny” jak w serii 1: próg efektu + p Holma < 0,01 (rodzina 7 testów
w każdym korpusie; 6, gdy P2 jest nieokreślone — R6.4) + kontrola `NULL-SHUF` p > 0,05, a dla VMS i `LAT-DIPL` dodatkowo BANANA-50 (≤ 5 z 50 ziaren p < 0,05).
**Nic z tego nie jest odczytaniem VMS.**

## S2-1. Efekty brzegowe VMS przechodzą nową, symetryczną procedurę i kontrolę BANANA-50

Znacznik wybierany na TRAIN tą samą procedurą co w rękopisach (R5.2), oceniany na 92 foliach TEST:

| test | TEST [przedział z bootstrapu foliów] | p (Holm) | NULL-SHUF | BANANA-50 |
|---|---|---|---|---|
| P1-sel: znacznik końca wiersza | `g`: E = 22,30 (45/1852) [12,74; 49,73] | 1·10⁻⁴ (7·10⁻⁴) | E = 1,57, p = 0,17 | 1/50 |
| P2-sel: znacznik początku akapitu | `p`: E = 22,44 (151/316) [16,86; 32,00] | 1·10⁻⁴ (7·10⁻⁴) | 1,16, p = 0,27 | 4/50 |
| P3-first: U | 0,0603 [0,052; 0,067] | 5·10⁻⁴ (0,002) | p = 0,22 | 3/50 |
| P3-last: U | 0,0331 [0,027; 0,042] | 5·10⁻⁴ (0,002) | p = 0,59 | 5/50 |
| P4: R | −0,052 [−0,145; 0,074] | 1·10⁻⁴ (7·10⁻⁴) | p = 0,10 | 4/50 |
| P5b: ΔLL krawędzi końcowej | +0,256 [0,188; 0,334] | 0,001 (0,002) | p = 0,85 | 0/50 |

Selekcja wybrała `g`, nie przewidywane `m` (`g` jest rzadsze, ale silniej związane z końcem wiersza; `m` jako cecha stała:
E = 12,36). P5a (dopisanie glifu na początku wiersza) ma efekt +0,364, ale **nie przeszedł** kontroli `NULL-SHUF`
w serii 2 — zob. `negative_findings.md`, N10.
**Adnotacja serii 3 (R7):** P4 w tej tabeli **traci status pozytywny** (NULL-SHUF-50: 7/50); pozostałe wiersze tabeli
zaliczają NULL-SHUF-50 (P1-sel 2/50, P2-sel 2/50, P3-first 3/50, P3-last 5/50, P5b 0/50). Zob. S3-1, S3-2, N17.

## S2-2. Które efekty brzegowe mają prawdziwe rękopisy średniowieczne

Korpusy zbiorcze (TEST), efekty pozytywne:

| korpus | efekty pozytywne |
|---|---|
| `LAT-DIPL` (23 rkp., 3710 wierszy) | tylko P5b: ΔLL = +0,032 [0,016; 0,049], p_Holm = 0,004, BANANA-50 0/50 |
| `ITA-DIPL` (8) | P1-sel (`r`, E = 3,90), P3-last (U = 0,0119), P5b (+0,111) |
| `IBR-DIPL` (12) | P2-sel (`E`, E = 43,7; 5/15) |
| `DEU-DIPL` (52) | P2-sel (`I`, E = 47,0; 49/358), P5a (+0,014), P5b (+0,040) |
| `ALL-DIPL` (105) | P2-sel (`W`, E = 26,8), P5a (+0,020), P5b (+0,030) |
| `MED-DIPL` (15, medycyna/astrologia/przyroda) | P5b (+0,045) |

Pojedyncze rękopisy (96 kwalifikujących się; wartości w `PER_MANUSCRIPT.md`): P1-sel pozytywny w 29, P2-sel w 6 z 9
(11 rękopisów, wszystkie niemieckie, spełnia próg akapitów; w jednym żaden glif nie osiąga progu 5 tokenów, w jednym
znacznik wybrany na TRAIN — `A` — nie występuje w populacji TEST), P3-first w 10, P3-last w 32, P5a w 4, P5b w 13, **P4 w żadnym (0/93)**.
Przykłady konwencji skrybalnych o sile porównywalnej z VMS lub większej:
- skrót nosowy tylko na końcu wiersza: Hartlieb, *Buch aller verbotenen Künste* (Heidelberg, cpg 478, 1465) — `n̄`,
  E = ∞ (w TEST nie występuje we wnętrzu wiersza); *Buch von den sechs Namen des Fronleichnams* (Nürnberg, Cent. IV 38) — `ē`, E = ∞;
- inicjał/majuskuła na początku akapitu: 6 niemieckich rękopisów z E od 69,9 do ∞ (4 z E = ∞) (np. Konrad von Megenberg, *Buch der Natur*,
  cgm 38 — `D`);
- informacja pozycyjna pierwszego i ostatniego glifu: księga handlowa *Runtingerbuch* (Regensburg, Stadtarchiv,
  Histor. II,1; 1383–1407) — U = 0,095 / 0,095 (VMS: 0,060 / 0,033); wpisy zaczynają się zwykle od nowego wiersza (41% wierszy TEST od „Item” — seria 3, E8d).

## S2-3. Odpowiedź na pytanie główne (reguła R5.4, pre-rejestrowana)

| test | S_VMS | REF-LAT (16 rkp. łac. + LAT-DIPL) | REF-ALL (92 rkp. + 6 korpusów) |
|---|---|---|---|
| P1-sel | E = 22,3 | NIEROZSTRZYGNIĘTY (max: BnF lat. 7720, `u`, E = 9,7 z 7/176, przedział [2,7; ∞]) | **NIEWYJĄTKOWY** (6 rkp. ≥ VMS i pozytywnych) |
| P2-sel | E = 22,4 | NIEROZSTRZYGNIĘTY (tylko LAT-DIPL: E = 14,4, przedział [0; ∞]) | **NIEWYJĄTKOWY** (6 rkp. + IBR/DEU/ALL) |
| P3-first | U = 0,060 | **WYJĄTKOWY** (max: AN LL 108A, 0,016 [0,001; 0,033]) | **NIEWYJĄTKOWY** (Runtingerbuch 0,095 [0,085; 0,106]) |
| P3-last | U = 0,033 | NIEROZSTRZYGNIĘTY (Leipzig UB 758: 0,027 [0,012; 0,042]) | **NIEWYJĄTKOWY** (3 rkp.) |
| P4 | R = −0,05 | NIEROZSTRZYGNIĘTY | NIEROZSTRZYGNIĘTY |
| P5a | ΔLL = 0,364 | **WYJĄTKOWY** (max: AN LL 125, 0,099 [−0,034; 0,259]) | **WYJĄTKOWY** (max: BnF esp. 65, 0,125 [0,044; 0,207]) |
| P5b | ΔLL = 0,256 | NIEROZSTRZYGNIĘTY (Berlin SBB Hdschr. 25: 0,111 [−0,064; 0,319]) | **NIEWYJĄTKOWY** (Nürnberg, Cent. IV 38, *Buch von den sechs Namen des Fronleichnams*: 0,278 [0,134; 0,419], p_Holm = 0,003) |
| **werdykt** | | **mieszane** (2 / 0 / 5) | **niewyjątkowe** (1 / 5 / 1) |

Werdykt pre-rejestrowany (wg REF-LAT) brzmi „mieszane”; na pełnym zbiorze rękopisów — „niewyjątkowe”.
Interpretacja w `negative_findings.md` (N13–N16) i w README.

---

# SERIA 3 — kontrole wieloziarnowe i poprawiony test zerowania zależności (rejestracja R7)

Rejestracja R7 zacommitowana przed kodem i przed testem (`20fcd5e`); kod i testy `d5008f8`; TRAIN `9714cf5`; TEST
`6151738`. Wszystkie liczby: `results/series3/SUMMARY_S3.md`. **R7.1:** kontrola negatywna oparta na p jest zaliczona,
gdy co najwyżej 5 z 50 ziaren daje p < 0,05 (NULL-SHUF-50; tam, gdzie reguła zawierała BANANA, także BANANA-50) —
stosowana symetrycznie do VMS (seria 1 i 2), `LAT-DIPL` i jednostek odniesienia R5.4 o estymacie ≥ VMS. Reguła powstała po obejrzeniu
porażek jednoziarnowych (E1, E4) — pochodzenie post hoc ujawnione w R7.0. Analiza E8 jest eksploracyjna (po TEST).

## S3-1. Co zyskało status pozytywny wg R7.1

| test | dotychczas | efekt (TEST, bez zmian) | NULL-SHUF-50 | BANANA-50 | **wg R7** |
|---|---|---|---|---|---|
| H1a: `y` na początku wiersza (seria 1) | negatywny — jednoziarnowa **BANANA** p = 0,021 (NULL-SHUF p = 0,81) | E = 4,99 (258/1536), p_Holm = 6·10⁻⁴ | 2/50 | 1/50 | **pozytywny** |
| H8b: pozycja niesie informację o słowie (seria 2) | negatywny — jednoziarnowa NULL-SHUF p = 0,040 | G = 0,0502 [0,041; 0,059] bita/token, p = 1·10⁻⁴ | 4/50 | 0/50 | **pozytywny** |

Zastrzeżenia: H1a to replikacja (efekty pozycyjne widziane przed rejestracją serii 1). H8b przekracza
pre-rejestrowany próg G ≥ 0,05 o 0,0002 bita, a wersety Dantego mają G = 0,113, Naibbe szyfrujący wersety (`NAI-V`)
0,054 — informacja pozycyjna o słowie odróżnia VMS od prozy (`LAT-P` 0,001, `NAI-P` 0,008, łacińskie rękopisy
`LAT-DIPL` 0,0005), nie od tekstu wierszowanego. Pełna lista zmian (także strat):
`negative_findings.md`, N17.

## S3-2. P4b: w VMS granica wiersza zeruje zależność między sąsiednimi słowami — metoda skalibrowana na VMS

P4b (R7.2) zastępuje iloraz R = MI_granica / MI_wnętrze, który „wybucha” przy MI wnętrza ≈ 0: pary tylko z tokenów
≥ 2 glify; adj = MI obserwowane − średnie MI z 400 tasowań tokenów w wierszach; Δ = adj_w − adj_a (różnica, nie
iloraz); reset = (1) adj_w > 0, p_w < 0,01, dolna granica > 0; (2) Δ > 0, p_Δ < 0,01; (3) ρ = adj_a / adj_w < 0,5
i górna granica ρ < 0,8.

| VMS | adj_w [bity] | adj_a | Δ | ρ | p_Δ | par przez granicę | reset |
|---|---|---|---|---|---|---|---|
| TEST | 0,157 [0,127; 0,179] | −0,023 [−0,053; −0,004] | **0,180** [0,150; 0,213] | −0,14 [−0,36; −0,02] | 0,0025 | 1456 | **tak** |
| TRAIN | 0,171 [0,148; 0,192] | 0,000 [−0,027; 0,021] | 0,170 [0,131; 0,206] | 0,00 [−0,16; 0,13] | 0,0025 | 1674 | tak |
| TEST, tasowanie warstwowe P4b-S (E8) | 0,157 | −0,022 | 0,179 [0,147; 0,207] | −0,14 [−0,33; −0,01] | 0,0025 | 1456 | tak |

Ważność na VMS: kalibracja na 50 przetasowanych kopiach VMS — p_Δ < 0,05 w 4/50, reset 0/50; BANANA-50 — 2/50, reset
0 (oba warianty linii bazowej); tekst cięty na wiersze arbitralnie (`LAT-R`, `NAI-R`) — brak resetu. Przy B = 20 000
p_Δ = 5·10⁻⁵. Na VMS liczba użytecznych par jest taka sama w porządku obserwowanym i po tasowaniu (E8a: 1456 vs 1456,3),
więc wada wykryta w E8 VMS nie dotyczy. Obserwacja eksploracyjna (E8e): zależność „ostatni glif → pierwszy glif
następnego wiersza” w VMS nie odbiega wykrywalnie nawet od **niezależności** przy obserwowanych rozkładach brzegowych
(adj′_a = −0,009, p = 0,92 przy 1456 parach; brak wykrycia, nie dowód braku), podczas gdy wewnątrz wiersza
adj_w = 0,157 bita.
**Czego to nie znaczy:** zerowanie nie jest właściwością wyłącznie VMS — spełniają je wersety Dantego (`ITA-V`) i trzy
niemieckie rękopisy (P4b: dwa rejestry i podręcznik rachunków; w poprawionym post hoc P4b-S tylko oba rejestry) — N18. To ograniczenie dla hipotez („tekst zbudowany z jednostek-wierszy”), nie odczytanie.

---

# SERIA 4 — formuły w wierszach a mechanizm zerowania zależności (rejestracja R8)

Rejestracja R8 (`025fab6`) zacommitowana przed kodem (`9158b6c`) i obliczeniami; wyniki `630fa24`. Liczby:
`results/series4/SUMMARY_S4.md`. Dane TEST/TRAIN tych jednostek były oglądane w seriach 2–3 (ujawnione w R8.0), więc
seria 4 wyjaśnia znane wyniki — nie jest niezależną replikacją.

## S4-1. Zerowanie zależności w VMS występuje w trzech sekcjach, także poza „listowymi” recepturami

P4b-S (tasowanie warstwowe) w sekcjach VMS, kryterium reset z R7.2, sekcja oceniana przy ≥ 150 parach przez granicę:

| sekcja | TEST: Δ [bity], ρ, reset | TRAIN (replikacja) |
|---|---|---|
| zielnik A (H/A, 482 / 476 par) | 0,140 [0,073; 0,190], ρ = −0,78, **reset** | 0,065, ρ = 0,24 [górna granica 0,60], **reset** |
| receptury (S/B, 341 / 389) | 0,264 [0,200; 0,350], ρ = −0,21, **reset** | 0,286, ρ = −0,19, **reset** |
| balneologia (B/B, 298 / 319) | 0,256 [0,122; 0,313], ρ = 0,01, **reset** | 0,253, ρ = −0,02, **reset** |
| zielnik B (H/B, 159 / 133) | 0,085 [−0,025; 0,205], ρ = 0,52, p_Δ = 0,062 — **brak resetu** | za mało par (133 < 150) |

Reguła R8.3 (ii) „listowość sekcji receptur nie jest warunkiem resetu” — **spełniona** (zielnik A i balneologia
resetują na TEST i na TRAIN). Wyjątek — zielnik B — opisany w N21.

## S4-2. Detektor formuł jest skalibrowany

Na 50 kopiach z tokenami przetasowanymi w wierszu detektor nie znajduje formuł (Φ_init ≤ 0,05 w 50/50 kopiach
Runtingerbuch, Algorismus, Landregister i VMS; maksimum 0,031); tekst cięty na wiersze arbitralnie (`LAT-R`, `NAI-R`)
ma Φ_init = 0. Kontrola testu podziału (podział po parzystości wiersza, NC-S) nie dała p_D < 0,01 w żadnej jednostce;
p_D < 0,05 w 8 z 95 rękopisów (oczekiwane ok. 4,8; P(≥ 8 | 95; 0,05) ≈ 0,10) i w żadnej jednostce decyzyjnej
(sekcja 2 `SUMMARY_S4.md`). Przewidywanie R8.5 „NC-S p_D > 0,05 wszędzie” było więc za mocne — zob. N22.

---

# SERIA 5 — powtarzane zwroty w wierszu (rejestracja R9)

Seria 5 nie dała wyniku pozytywnego w sensie rejestracji: usunięcie powtarzanych zwrotów nie zlikwidowało resetu
w żadnym rejestrze (odpowiedź R9.4: NIEPOTWIERDZONA), a w VMS nie było zwrotów o tej samej częstości do usunięcia.
Pełny opis — z tą samą
szczegółowością — w `negative_findings.md`, N23–N25; liczby: `results/series5/SUMMARY_S5.md`.

---

# SERIA 6 — pismo z alografią pozycyjną (hebrajski, arabski) jako kontrola P5 (rejestracja R10)

Rejestracja R10 zacommitowana razem z danymi (`dc4f18e`) przed commitem kodu analiz (`5e152b3`) i przed obliczeniami;
wyniki `b80d84a`. Dane: 94 rękopisy hebrajskie BnF/BAV (BiblIA, 12 451 wierszy) i 18 rękopisów arabskich pismem
magrebijskim (RASAM, 10 424 wiersze). Liczby: `results/series6/SUMMARY_S6.md`. Główna odpowiedź serii (Q1: alografia
słowna **nie** wytwarza P5) jest wynikiem zerowym i opisana w `negative_findings.md`, N26; tutaj tylko to, co spełniło
pre-rejestrowane kryteria.

## S6-1. Kontrola pozytywna R10.3: P5 wykrywa efekt krawędzi wiersza w tych pismach

Wszczep krawędzi wiersza z istniejących glifów (ם / ه w formie końcowej na końcu wiersza z p = 0,21; ו / و dopisane
na początku wiersza z p = 0,34 — natężenia jak w VMS) daje: HEB-L P5a 0,445 [0,390; 0,497], P5b 0,276 [0,234; 0,318];
ARA-AL P5a 0,603 [0,554; 0,647], P5b 0,543 [0,495; 0,600]; wszystkie p = 0,001. Kontrola zaliczona w obu pismach —
test ma moc na tych tekstach (w hebrajskim efekt tej samej skali co VMS, w arabskim ok. 2 razy większy).

## S6-2. Bardzo mały efekt początku wiersza w zbiorczym korpusie arabskim (P5a), niezależny od alografii

ARA P5a jest pozytywny w obu wariantach (ARA-AL 0,015 [0,006; 0,025], ARA-0 0,018 [0,009; 0,028]; Holm 0,002;
NULL-SHUF-50 0/50 i 1/50; BANANA-50 0/50) — klasa EFEKT NIEALOGRAFICZNY. To efekt ok. 20 razy mniejszy niż w VMS
i niezwiązany z formami liter. **Zastrzeżenie:** widać go tylko w korpusie zbiorczym — żaden z 16 rękopisów arabskich
nie ma P5a z dolną granicą > 0 w żadnym wariancie, a 11 z 16 estymat ARA-AL jest ujemnych (w tym dwóch największych
rękopisów, MS.ARA.1977 i 609: −0,009); dopasowania pojedynczych rękopisów mają mniejsze próby i inne alfabety, więc nie
są wprost porównywalne. Źródła efektu nie badałem.

---

# Seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`): metody AI i kryptoanalizy

Liczby: [`results/series7/SUMMARY_S7.md`](series7/SUMMARY_S7.md); wnioski i zastrzeżenia:
[`results/series7/CONCLUSIONS_S7.md`](series7/CONCLUSIONS_S7.md). **Żaden z tych wyników nie jest odczytem.**
Wniosek R11: „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.

## S7-1. Solver podstawieniowy jest skalibrowany dla 11 par (wariant·język) na tekstach nie dłuższych niż VMS

Wyżarzanie z 4-gramowym modelem Kneser–Neya odzyskuje znany klucz na TEST (kluczem z TRAIN) i oddziela prawdziwe szyfry od
przebiegów zerowych (tekst losowy, Naibbe, Naibbe-L): V1 (monoalfabetyczny) — łacina, włoski, niemiecki, hebrajski,
arabski (acc_TEST 1,000 we wszystkich ziarnach); V2 (homofoniczny) — włoski, niemiecki, hebrajski, arabski (≥ 0,994);
V3 (pozycyjny) — włoski, hebrajski (0,990 i 0,993). Na szyfrze Naibbe łaciny i włoskiego żaden zaliczony wariant nie
przekracza progu (brak fałszywie pozytywnych). Teksty kalibracyjne mają 12 962–19 136 słów TRAIN (VMS 19 136 tokenów).
To wynik metodologiczny: negatywny wynik na VMS (N30) nie wynika z długości tekstu ani z niesprawności solvera na
szyfrach tych rodzin — w granicach tych 11 par; kalibracja nie obejmuje jednak warunków właściwych VMS (21–30 jednostek
EVA, usunięte tokeny nieczytelne).

## S7-2. Klasy słów i pozycja w wierszu poprawiają przewidywanie tekstu TEST (HMM bez języka docelowego)

Δ_class = 1,317 bita/token [1,256; 1,380], Δ_pos = 0,107 [0,074; 0,136] (ZL3b; p_Holm 0,005); w IT2a 1,387 i 0,078
(dolne granice > 0); kontrole BANANA-10 i NULL-SHUF-10: 0/10. **Nie są specyficzne dla VMS:** Δ_class występuje w każdym
tekście poza losowym, Δ_pos — także w wersetach Dantego (0,107) i w Naibbe z regułą krawędzi (0,037); nie występuje w
łacińskiej prozie ani w zwykłym Naibbe. Test niezmienniczości implementacji (szyfr monoalfabetyczny łaciny daje
identyczne bity co łacina): różnica 0,000.

## S7-3. Etykieta ręki pisarskiej zmienia następstwo klas słów

Δ_hand = 0,068 bita/token [0,047; 0,093] (ZL3b; p_Holm 0,005), IT2a 0,038 [0,012; 0,067]; permutacja etykiet rąk
między stronami 0/10. W kontrolach z pseudo-rękami (ciągłe bloki o proporcjach VMS) efekt jest ujemny — w tym zestawie
kontroli jedyny efekt specyficzny dla VMS. Zastrzeżenie: ręce (z transliteracji) pokrywają się częściowo z sekcjami i
językami Currier; to statystyka, nie dowód różnych autorów czy języków.

## S7-4. (formalnie spełnione, interpretacja ograniczona) Strony VMS najbliższe jedynej puli stron rękopiśmiennych (EUR-MS)

Poziom 1 (układ/styl) w cechach DINOv2: strony zielnikowe VMS najbliżej puli EUR-MS (w próbie: 100 stron Heidelberg
Cod. Pal. germ. 311, 41 stron Cod. Pal. germ. 583, 9 obrazów Wellcome) — przydział 73%, średni margines 0,025,
p = 0,002; kontrola dodatnia 100%. Ale: (1) EUR-MS jest jedyną pulą stron rękopisów (pozostałe to druki, malowidła
i ryciny); (2) wynik zależy od statystyki marginesu przyjętej w odchyleniu D8 (zarejestrowana pierwotnie: p = 0,36);
(3) cechy pomocnicze HSV + HOG: p = 0,25; (4) strony VMS **bez roślin** trafiają do tej samej puli w 100% — to
podobieństwo układu strony rękopisu, nie rysunków roślin. Nie wolno z tego wnioskować o
pochodzeniu, datowaniu ani gatunkach.

## S8-1. Dekoder szyfru rozwlekłego łamie bez klucza na długości VMS Naibbe (łacina, włoski) i uogólniony szyfr rodziny Naibbe (łacina, włoski, arabski)

Segmentacja MDL (≤ 2 morfy) + wyszukiwanie klucza (16 wyżarzań + 2 × parallel tempering, model 4-gramowy bez spacji):
na TEST (kluczem z TRAIN, 19 136 / 15 690 tokenów) błąd znakowy Naibbe-ITA 0,053–0,080, Naibbe-LAT 0,063–0,074, K5-ITA
0,014–0,026, K5-LAT 0,031–0,058, K5-ARA 0,030–0,039 (5/5 ziaren w każdym przypadku). Prawdziwe szyfry oddzielone od
wszystkich przebiegów zerowych (tekst losowy, niezaszyfrowany tekst jawny, Naibbe łaciny dla innych języków, szyfry złego
języka, model z przetasowanymi literami): τ = 0,071 (LAT), 0,355 (ITA), 0,212 (ARA). To wynik **metodologiczny** — o
słabości rodziny Naibbe przy znanej strukturze i języku — a nie o VMS (VMS: N39–N40). Niemiecki i hebrajski kalibracji
nie zaliczyły (N41); Naibbe łaciny z regułami krawędzi wiersza (NAI-L) nie został odzyskany (N40).

## S9-1. Efekty krawędzi wiersza serii 1 replikują się na podziale po składkach (H1b, H1c, H4, H12b)

Potok serii 1 bez zmian, TRAIN = 15 składek (68,9% tokenów), TEST = składka T (`R13|QUIRE`): H1b (E 12,358 → 39,008),
H1c (10,312 → 9,406), H4, H12b (dLL 0,256 → 0,286) — dodatnie jak w serii 1; prawa Stalneckera H10 5/5 nadal specyficzne
dla VMS. Ograniczenie: TEST to jedna składka (jedna sekcja), więc to odporność na przeciek między sąsiednimi foliami tylko
dla tej składki; H1a i H12a zmieniły kategorię przez kontrole ujemne, H11 nieobliczalna (N50).

## S9-2. Model łaciny średniowiecznej (LAT-D) zalicza kalibrację dekodera i obniża entropię tekstów średniowiecznych

LAT-D (22 rękopisy łacińskie korpusu dyplomatycznego): entropia krzyżowa na odłożonych rękopisach HM / HU 3,710 / 3,465
bit/symbol (model serii 8: 4,308 / 3,897); pełna kalibracja R12: K4 CER 0,052–0,067, K5 0,023–0,030 (5/5), τ = 0,275.
To wynik **metodologiczny** (o domenie modelu), nie o VMS — VMS z LAT-D: N46.

## S10-1. Procedura porównania cech (PPC serii 7) nie odrzuca prawdziwego DIPL-15 w 4 sprawdzonych konfiguracjach

Kalibracja R14 §5: próbka DIPL-15 spoza 40 replik mieści się w przedziałach swojej konfiguracji w 13–16 z 16 cech (4
konfiguracje), rodziny serii 7 odtwarzają ją najwyżej w 8/16, a konfiguracje DIPL-15 odtwarzają próbki D3 (LAT) i D7 (DEU)
najwyżej w 7/16. To wynik **metodologiczny** (moc wykazana dla 4 z 48 konfiguracji, po jednej próbce; minimum 13/16 na
progu), nie o VMS — VMS: N53.
