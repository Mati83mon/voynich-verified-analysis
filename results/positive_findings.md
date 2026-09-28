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
