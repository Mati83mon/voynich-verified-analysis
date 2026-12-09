# SUMMARY_S13 — seria 13 (generowane przez `tools/make_report_s13.py`)

Rejestracja `R17_SERIES13.md` (commit 7ac59d6) → kod (commit 7860c2b). Etapy: regress 2026-12-08T10:08:33+00:00, splits 2026-12-08T10:08:34+00:00, test 2026-12-08T10:09:45+00:00, folds 2026-12-08T10:10:08+00:00, leakage 2026-12-08T10:14:37+00:00, order 2026-12-08T10:20:56+00:00, rr 2026-12-08T10:21:00+00:00, calibrate 2026-12-08T12:51:56+00:00, het 2026-12-08T17:59:21+00:00, prodcal 2026-12-09T02:39:20+00:00.

**Wniosek końcowy po serii 13 (R17 §6): 2** — co najmniej jeden efekt strukturalny VMS ma etykietę WYKRYTY z siłą ZWALIDOWANA na podziale po bifoliach: „metoda wykrywa strukturę/statystykę, ale nie daje odczytu”. Seria 13 nie zawiera próby odczytu.

## 1. Regresja

| test | efekt (S13) | efekt zapisany | p (S13) | p zapisane | zgodność |
|---|---|---|---|---|---|
| H1a | 4,99092 | 4,99092 | 0,00010 | 0,00010 | tak |
| H1b | 12,35768 | 12,35768 | 0,00010 | 0,00010 | tak |
| H1c | 10,31197 | 10,31197 | 0,00010 | 0,00010 | tak |
| P1-sel | 22,30375 | 22,30375 | 0,00010 | 0,00010 | tak |
| P2-sel | 22,44012 | 22,44012 | 0,00010 | 0,00010 | tak |
| P3-first | 0,06026 | 0,06026 | 0,00050 | 0,00050 | tak |
| P3-last | 0,03305 | 0,03305 | 0,00050 | 0,00050 | tak |
| H8b | 0,05021 | 0,05021 | 0,00010 | 0,00010 | tak |
| H11 | 0,26419 | 0,26419 | 0,00100 | 0,00100 | tak |
| P5a | 0,36433 | 0,36433 | 0,00100 | 0,00100 | tak |
| P5b | 0,25591 | 0,25591 | 0,00100 | 0,00100 | tak |

Ziarna 0–2 kalibracji produkcyjnej odtwarzają cache serii 12 bit w bit: tak.

## 2. Podziały (R17 A1)

Bifolia (ziarno 2027): TRAIN 108 stron / 28 bifoliów, TEST 83 / 22; kart po obu stronach 0, bifoliów 0. Karty (ziarno 2028): TRAIN 103 / TEST 88 stron; kart po obu stronach 0, bifoliów 23. Podział 1912: 46 kart po obu stronach.

## 3. Testy na podziałach bez przecieku (R17 A2)

| test | efekt (bifolia) | p | p_Holm | kryterium + Holm | efekt (karty) | p | kryterium + Holm | efekt (1912) |
|---|---|---|---|---|---|---|---|---|
| H1a | 5,1558 | 1,0·10⁻4 | 0,0011 | tak | 5,4702 | 1,0·10⁻4 | tak | 4,9909 |
| H1b | 16,0237 | 1,0·10⁻4 | 0,0011 | tak | 19,1682 | 1,0·10⁻4 | tak | 12,3577 |
| H1c | 12,3511 | 1,0·10⁻4 | 0,0011 | tak | 11,1939 | 1,0·10⁻4 | tak | 10,3120 |
| P1-sel | 27,1729 | 1,0·10⁻4 | 0,0011 | tak | 19,1682 | 1,0·10⁻4 | tak | 22,3037 |
| P2-sel | 32,4671 | 1,0·10⁻4 | 0,0011 | tak | 26,9269 | 1,0·10⁻4 | tak | 22,4401 |
| P3-first | 0,0586 | 0,0005 | 0,0025 | tak | 0,0557 | 0,0005 | tak | 0,0603 |
| P3-last | 0,0391 | 0,0005 | 0,0025 | tak | 0,0352 | 0,0005 | tak | 0,0331 |
| H8b | 0,0544 | 1,0·10⁻4 | 0,0011 | tak | 0,0456 | 1,0·10⁻4 | nie | 0,0502 |
| H11 | 0,2350 | 0,0010 | 0,0030 | tak | 0,3385 | 0,0010 | tak | 0,2642 |
| P5a | 0,3832 | 0,0010 | 0,0030 | tak | 0,3539 | 0,0010 | tak | 0,3643 |
| P5b | 0,3541 | 0,0010 | 0,0030 | tak | 0,3041 | 0,0010 | tak | 0,2559 |


## 4. Kalibracja na podziale bifoliów (R17 A3)

| test | NULL-SHUF α=0,05 | NULL-SHUF α=0,01 | BANANA α=0,05 | BANANA α=0,01 | siła (α=0,01) |
|---|---|---|---|---|---|
| H1a | 43/1000 [0,031; 0,057] | 9/1000 [0,004; 0,017] ZWALIDOWANA | 43/1000 [0,031; 0,057] | 14/1000 [0,008; 0,023] NIEROZSTRZYGNIĘTA | NIEROZSTRZYGNIĘTA |
| H1b | 43/1000 [0,031; 0,057] | 11/1000 [0,006; 0,020] ZWALIDOWANA | 46/1000 [0,034; 0,061] | 10/1000 [0,005; 0,018] ZWALIDOWANA | ZWALIDOWANA |
| H1c | 55/1000 [0,042; 0,071] | 11/1000 [0,006; 0,020] ZWALIDOWANA | 44/1000 [0,032; 0,059] | 11/1000 [0,006; 0,020] ZWALIDOWANA | ZWALIDOWANA |
| P1-sel | 44/1000 [0,032; 0,059] | 7/1000 [0,003; 0,014] ZWALIDOWANA | 45/1000 [0,033; 0,060] | 11/1000 [0,006; 0,020] ZWALIDOWANA | ZWALIDOWANA |
| P2-sel | 54/1000 [0,041; 0,070] | 9/1000 [0,004; 0,017] ZWALIDOWANA | 53/1000 [0,040; 0,069] | 8/1000 [0,003; 0,016] ZWALIDOWANA | ZWALIDOWANA |
| P3-first | 44/1000 [0,032; 0,059] | 7/1000 [0,003; 0,014] ZWALIDOWANA | 51/1000 [0,038; 0,067] | 13/1000 [0,007; 0,022] NIEROZSTRZYGNIĘTA | NIEROZSTRZYGNIĘTA |
| P3-last | 43/1000 [0,031; 0,057] | 5/1000 [0,002; 0,012] ZWALIDOWANA | 47/1000 [0,035; 0,062] | 9/1000 [0,004; 0,017] ZWALIDOWANA | ZWALIDOWANA |
| H8b | 52/1000 [0,039; 0,068] | 10/1000 [0,005; 0,018] ZWALIDOWANA | 0/1000 [0,000; 0,004] | 0/1000 [0,000; 0,004] ZWALIDOWANA | ZWALIDOWANA |
| H11 | 1000/1000 [0,996; 1,000] | 1000/1000 [0,996; 1,000] NIEWYSTARCZAJĄCA | 32/916 [0,024; 0,049] | 10/916 [0,005; 0,020] ZWALIDOWANA | NIEWYSTARCZAJĄCA |
| P5a | 190/1000 [0,166; 0,216] | 76/1000 [0,060; 0,094] NIEWYSTARCZAJĄCA | 2/1000 [2,4·10⁻4; 0,007] | 0/1000 [0,000; 0,004] ZWALIDOWANA | NIEWYSTARCZAJĄCA |
| P5b | 5/1000 [0,002; 0,012] | 1/1000 [2,5·10⁻5; 0,006] ZWALIDOWANA | 2/1000 [2,4·10⁻4; 0,007] | 0/1000 [0,000; 0,004] ZWALIDOWANA | ZWALIDOWANA |


## 5. Pięć fałd po bifoliach i ręka wyłączona (R17 A4, opis)

| test | efekty w 5 fałdach | fałd z kryterium i p < 0,01 | ręka wyłączona: efekt (p) dla rąk 1–5 |
|---|---|---|---|
| H1a | 3,732, 5,322, 4,285, 4,162, 7,688 | 5 | 1: 3,753 (1,0·10⁻4); 2: 3,860 (1,0·10⁻4); 3: 8,842 (1,0·10⁻4); 4: 3,585 (0,001); 5: 2,371 (0,003) |
| H1b | 10,189, 30,190, 15,643, 25,937, 12,775 | 5 | 1: 6,221 (1,0·10⁻4); 2: 26,075 (1,0·10⁻4); 3: 30,775 (1,0·10⁻4); 4: 11,733 (1,0·10⁻4); 5: 21,862 (1,0·10⁻4) |
| H1c | 11,218, 10,896, 10,515, 9,815, 10,643 | 5 | 1: 12,449 (1,0·10⁻4); 2: 12,751 (1,0·10⁻4); 3: 9,387 (1,0·10⁻4); 4: 11,175 (1,0·10⁻4); 5: 7,312 (1,0·10⁻4) |
| P1-sel | 27,282, 32,668, 107,880, 16,103, 16,259 | 5 | 1: 6,221 (1,0·10⁻4); 2: 23,931 (1,0·10⁻4); 3: 32,076 (1,0·10⁻4); 4: 8,800 (0,032); 5: ∞ (7,0·10⁻4) |
| P2-sel | 20,420, 35,066, 16,517, 25,587, 30,715 | 5 | 1: 21,159 (1,0·10⁻4); 2: 38,790 (1,0·10⁻4); 3: 23,582 (1,0·10⁻4); 4: 0,000 (1,000); 5: 73,125 (1,0·10⁻4) |
| P3-first | 0,059, 0,062, 0,055, 0,058, 0,060 | 5 | 1: 0,048 (5,0·10⁻4); 2: 0,059 (5,0·10⁻4); 3: 0,088 (5,0·10⁻4); 4: 0,046 (5,0·10⁻4); 5: 0,068 (5,0·10⁻4) |
| P3-last | 0,040, 0,046, 0,038, 0,038, 0,031 | 5 | 1: 0,037 (5,0·10⁻4); 2: 0,034 (5,0·10⁻4); 3: 0,056 (5,0·10⁻4); 4: 0,055 (5,0·10⁻4); 5: 0,047 (5,0·10⁻4) |
| H8b | 0,049, 0,066, 0,054, 0,063, 0,064 | 4 | 1: −0,033 (1,0·10⁻4); 2: 0,056 (1,0·10⁻4); 3: 0,033 (1,0·10⁻4); 4: 0,078 (1,0·10⁻4); 5: 0,019 (1,0·10⁻4) |
| H11 | 0,221, 0,360, 0,345, 0,361, 0,378 | 5 | 1: nd.; 2: nd.; 3: nd.; 4: nd.; 5: nd. |
| P5a | 0,521, 0,341, 0,324, 0,417, 0,295 | 5 | 1: 0,462 (1,0·10⁻3); 2: 0,227 (1,0·10⁻3); 3: 0,414 (1,0·10⁻3); 4: 0,583 (1,0·10⁻3); 5: 0,709 (1,0·10⁻3) |
| P5b | 0,305, 0,273, 0,252, 0,234, 0,254 | 5 | 1: 0,450 (1,0·10⁻3); 2: 0,097 (0,003); 3: 0,345 (1,0·10⁻3); 4: 0,319 (1,0·10⁻3); 5: 0,416 (1,0·10⁻3) |


## 6. Przeciek (R17 A5)

200 losowych podziałów stron (średnio 47,9 kart po obu stronach) i 200 podziałów bifoliów (0).

| test | średni efekt — strony | średni efekt — bifolia | różnica [95%] | werdykt |
|---|---|---|---|---|
| P1-sel | 24,0231 | 26,1484 | −2,1253 [−3,826; −0,548] | przeciek zaniża |
| P2-sel | 25,3287 | 27,1587 | −1,8301 [−2,505; −1,148] | przeciek zaniża |
| H8b | 0,0484 | 0,0497 | −0,0013 [−0,002; −6,5·10⁻4] | przeciek zaniża |
| H11 | 0,2984 | 0,2590 | 0,0393 [0,030; 0,048] | przeciek zawyża |
| P5a | 0,3864 | 0,3572 | 0,0292 [0,021; 0,038] | przeciek zawyża |
| P5b | 0,2824 | 0,2645 | 0,0179 [0,011; 0,025] | przeciek zawyża |


## 7. Kolejność bifoliów (R17 B)

| składka|miara | Z_gap | p N1 | p N2 (maks.) | p N3 | p maks. | p_Holm | moc | najlepsza kolejność | ranga L-D (odl. od najlepszej) | ranga obecnej | decyzja |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M/S1 | 2,157 | 0,807 | 0,932 | 0,854 | 0,932 | 1,000 | 0,060 | 77/82, 76/83, 79/80, 75/84, 78/81 | 4 / 120 (Kendall 5) | 45 / 120 | NIEROZSTRZYGNIĘTE (moc < 0,5) |
| M/S2 | 2,226 | 0,746 | 0,882 | 0,816 | 0,882 | 1,000 | 0,052 | 79/80, 75/84, 78/81, 76/83, 77/82 | 19 / 120 (Kendall 8) | 88 / 120 | opis (S2) |
| T/S1 | 3,280 | 0,114 | 0,629 | 0,283 | 0,629 | 1,000 | 0,081 | 105/114, 104/115, 106/113, 107/112, 108/111, 103/116 | 1 / 720 (Kendall 0) | 371 / 720 | NIEROZSTRZYGNIĘTE (moc < 0,5) |
| T/S2 | 3,074 | 0,346 | 0,727 | 0,397 | 0,727 | 1,000 | 0,057 | 106/113, 105/114, 104/115, 107/112, 108/111, 103/116 | 2 / 720 (Kendall 2) | 230 / 720 | opis (S2) |


Moc i odtworzenie na kolacji syntetycznej (S1):

| składka | tekst | moc | odtworzenie prawdziwej kolejności | średnia odl. Kendalla |
|---|---|---|---|---|
| M/S1 | DANTE | 0,030 | 0,033 | 5,00 |
| M/S1 | GESTA | 0,234 | 0,611 | 2,03 |
| M/S1 | NAIBBE | 0,012 | 0,015 | 5,32 |
| M/S1 | deu-ref-F280 | 0,000 | 0,047 | 4,14 |
| M/S1 | deu-ref-F310 | 0,000 | 0,158 | 3,87 |
| M/S1 | deu-ref-F064 | 0,086 | 0,314 | 2,27 |
| M/S1 | deu-ref-F113 | 0,135 | 0,213 | 3,26 |
| M/S1 | deu-ref-F089 | 0,000 | 0,083 | 4,81 |
| M/S1 | deu-ref-F120 | 0,000 | 0,108 | 4,26 |
| M/S1 | deu-ref-F215 | 0,101 | 0,588 | 1,82 |
| M/S1 | deu-ref-F002 | 0,107 | 0,244 | 3,08 |
| M/S1 | deu-ref-F118 | 0,000 | 0,232 | 3,35 |
| M/S1 | deu-ref-F007 | 0,070 | 0,386 | 2,95 |
| T/S1 | DANTE | 0,022 | 0,021 | 6,78 |
| T/S1 | NAIBBE | 0,028 | 0,002 | 7,34 |
| T/S1 | deu-ref-F280 | 0,000 | 0,033 | 6,71 |
| T/S1 | deu-ref-F310 | 0,022 | 0,079 | 6,61 |
| T/S1 | deu-ref-F064 | 0,166 | 0,203 | 3,93 |
| T/S1 | deu-ref-F113 | 0,218 | 0,097 | 5,71 |
| T/S1 | deu-ref-F089 | 0,000 | 0,037 | 6,94 |
| T/S1 | deu-ref-F120 | 0,000 | 0,057 | 6,04 |
| T/S1 | deu-ref-F215 | 0,119 | 0,274 | 5,15 |
| T/S1 | deu-ref-F002 | 0,169 | 0,060 | 5,20 |
| T/S1 | deu-ref-F118 | 0,000 | 0,177 | 5,49 |
| T/S1 | deu-ref-F007 | 0,224 | 0,174 | 5,13 |


Teksty wyłączone: M|S1: APICIUS (7703 words < (2K-1) x largest block 1552), PLINY16 (8998 words < (2K-1) x largest block 1552); M|S2: APICIUS (7703 words < (2K-1) x largest block 1552), PLINY16 (8998 words < (2K-1) x largest block 1552); T|S1: GESTA (15902 words < (2K-1) x largest block 2258), APICIUS (7703 words < (2K-1) x largest block 2258), PLINY16 (8998 words < (2K-1) x largest block 2258); T|S2: GESTA (15902 words < (2K-1) x largest block 2258), APICIUS (7703 words < (2K-1) x largest block 2258), PLINY16 (8998 words < (2K-1) x largest block 2258).


Strony sprzężone (Xv–Yr) a naprzeciwległe między bifoliami tej samej ręki w obecnej oprawie (S1, opis):

| składka | sprzężone (n) | naprzeciwległe (n) | różnica |
|---|---|---|---|
| A | 0,051 (4) | 0,034 (6) | 0,016 |
| B | 0,028 (3) | 0,041 (6) | −0,013 |
| C | 0,075 (4) | 0,043 (6) | 0,032 |
| D | 0,035 (4) | 0,059 (2) | −0,023 |
| E | 0,055 (4) | 0,043 (4) | 0,012 |
| G | 0,044 (4) | 0,035 (2) | 0,009 |
| M | 0,142 (5) | 0,112 (8) | 0,029 |
| T | 0,159 (6) | 0,104 (10) | 0,055 |


## 8. Rozbicie generatora HET (R17 C1)

| komórka | pokr. 1-str. adj_w (dolna) | pokr. 1-str. C (górna) | obciążenie C (± MC SE) | adj_w: SD estymaty / średni SE przedziału | C: SD / SE | prawda C 40× − 20× (± SE) |
|---|---|---|---|---|---|---|
| HETF/line/RESET/LARGE | 977/1000 [0,966; 0,985] SPEŁNIONA | 983/1000 [0,973; 0,990] SPEŁNIONA | −0,0026 ± 0,0004 | 0,0184 / 0,0179 | 0,0126 / 0,0159 | 5,7·10⁻6 ± 0,0006 |
| HETF/line/RESET/SMALL | 796/1000 [0,770; 0,821] PRZEKROCZONA | 987/1000 [0,978; 0,993] SPEŁNIONA | −0,0031 ± 0,0013 | 0,0421 / 0,0170 | 0,0399 / 0,0495 | −2,1·10⁻5 ± 0,0006 |
| HETF/line/PARTIAL/LARGE | 986/1000 [0,977; 0,992] SPEŁNIONA | 987/1000 [0,978; 0,993] SPEŁNIONA | −0,0004 ± 0,0005 | 0,0176 / 0,0179 | 0,0144 / 0,0177 | 0,0010 ± 0,0007 |
| HETF/line/PARTIAL/SMALL | 794/1000 [0,768; 0,819] PRZEKROCZONA | 977/1000 [0,966; 0,985] SPEŁNIONA | −0,0073 ± 0,0014 | 0,0421 / 0,0169 | 0,0439 / 0,0535 | −0,0014 ± 0,0009 |
| HETF/line/NONE/LARGE | 980/1000 [0,969; 0,988] SPEŁNIONA | 966/1000 [0,953; 0,976] SPEŁNIONA | −0,0029 ± 0,0007 | 0,0175 / 0,0180 | 0,0229 / 0,0245 | −0,0015 ± 0,0012 |
| HETF/line/NONE/SMALL | 806/1000 [0,780; 0,830] PRZEKROCZONA | 976/1000 [0,964; 0,985] SPEŁNIONA | −0,0153 ± 0,0017 | 0,0425 / 0,0170 | 0,0536 / 0,0618 | −0,0013 ± 0,0010 |
| HETL/line/RESET/LARGE | 1000/1000 [0,996; 1,000] SPEŁNIONA | 992/1000 [0,984; 0,997] SPEŁNIONA | −0,0025 ± 0,0003 | 0,0061 / 0,0099 | 0,0090 / 0,0138 | 0,0001 ± 0,0003 |
| HETL/line/RESET/SMALL | 980/1000 [0,969; 0,988] SPEŁNIONA | 993/1000 [0,986; 0,997] SPEŁNIONA | −0,0043 ± 0,0011 | 0,0138 / 0,0152 | 0,0357 / 0,0500 | 0,0004 ± 0,0002 |
| HETL/line/PARTIAL/LARGE | 997/1000 [0,991; 0,999] SPEŁNIONA | 981/1000 [0,970; 0,989] SPEŁNIONA | −0,0008 ± 0,0004 | 0,0061 / 0,0099 | 0,0132 / 0,0168 | −0,0006 ± 0,0005 |
| HETL/line/PARTIAL/SMALL | 977/1000 [0,966; 0,985] SPEŁNIONA | 991/1000 [0,983; 0,996] SPEŁNIONA | −0,0031 ± 0,0012 | 0,0140 / 0,0153 | 0,0389 / 0,0534 | −0,0008 ± 0,0005 |
| HETL/line/NONE/LARGE | 998/1000 [0,993; 1,000] SPEŁNIONA | 973/1000 [0,961; 0,982] SPEŁNIONA | −0,0013 ± 0,0007 | 0,0061 / 0,0099 | 0,0206 / 0,0226 | −0,0034 ± 0,0011 |
| HETL/line/NONE/SMALL | 978/1000 [0,967; 0,986] SPEŁNIONA | 966/1000 [0,953; 0,976] SPEŁNIONA | −0,0104 ± 0,0016 | 0,0148 / 0,0153 | 0,0514 / 0,0606 | −0,0004 ± 0,0009 |
| HETP/line/RESET/LARGE | 970/1000 [0,957; 0,980] SPEŁNIONA | 908/1000 [0,888; 0,925] PRZEKROCZONA | −0,0125 ± 0,0003 | 0,0066 / 0,0064 | 0,0083 / 0,0126 | 0,0008 ± 0,0002 |
| HETP/line/RESET/SMALL | 983/1000 [0,973; 0,990] SPEŁNIONA | 946/1000 [0,930; 0,959] NIEROZSTRZYGNIĘTA | −0,0341 ± 0,0010 | 0,0146 / 0,0154 | 0,0327 / 0,0475 | 0,0013 ± 0,0002 |
| HETP/line/PARTIAL/LARGE | 977/1000 [0,966; 0,985] SPEŁNIONA | 909/1000 [0,889; 0,926] PRZEKROCZONA | −0,0118 ± 0,0004 | 0,0061 / 0,0065 | 0,0119 / 0,0151 | 0,0016 ± 0,0006 |
| HETP/line/PARTIAL/SMALL | 986/1000 [0,977; 0,992] SPEŁNIONA | 920/1000 [0,901; 0,936] PRZEKROCZONA | −0,0398 ± 0,0012 | 0,0147 / 0,0155 | 0,0376 / 0,0502 | 0,0013 ± 0,0006 |
| HETP/line/NONE/LARGE | 957/1000 [0,943; 0,969] NIEROZSTRZYGNIĘTA | 924/1000 [0,906; 0,940] PRZEKROCZONA | −0,0129 ± 0,0005 | 0,0063 / 0,0064 | 0,0169 / 0,0200 | 0,0011 ± 0,0009 |
| HETP/line/NONE/SMALL | 985/1000 [0,975; 0,992] SPEŁNIONA | 884/1000 [0,863; 0,903] PRZEKROCZONA | −0,0480 ± 0,0015 | 0,0147 / 0,0154 | 0,0471 / 0,0565 | −0,0001 ± 0,0010 |


Status rodzin: HETF: **NIEZWALIDOWANE** (przekroczonych 3 z 12); HETL: **CZĘŚCIOWO ZWALIDOWANE** (przekroczonych 0 z 12); HETP: **NIEZWALIDOWANE** (przekroczonych 5 z 12). Stabilność prawdy HET (wszystko) 40× − 20×: HET|line|RESET|LARGE: C 0,0013 ± 0,0005; HET|line|RESET|SMALL: C 0,0005 ± 0,0007; HET|line|PARTIAL|LARGE: C 0,0014 ± 0,0007; HET|line|PARTIAL|SMALL: C 0,0003 ± 0,0007; HET|line|NONE|LARGE: C 0,0022 ± 0,0008; HET|line|NONE|SMALL: C 0,0011 ± 0,0010.


## 9. Kalibracja produkcyjna na 5000 ziarnach (R17 C2), α = 0,01

| test | NULL-SHUF: pierwsze 1000 | NULL-SHUF: 5000 | BANANA: pierwsze 1000 | BANANA: 5000 | siła |
|---|---|---|---|---|---|
| H1a | 12/1000 [0,006; 0,021] | 58/5000 [0,009; 0,015] ZWALIDOWANA | 8/1000 [0,003; 0,016] | 48/5000 [0,007; 0,013] ZWALIDOWANA | ZWALIDOWANA |
| H1b | 11/1000 [0,006; 0,020] | 45/5000 [0,007; 0,012] ZWALIDOWANA | 6/1000 [0,002; 0,013] | 48/5000 [0,007; 0,013] ZWALIDOWANA | ZWALIDOWANA |
| H1c | 6/1000 [0,002; 0,013] | 58/5000 [0,009; 0,015] ZWALIDOWANA | 8/1000 [0,003; 0,016] | 47/5000 [0,007; 0,012] ZWALIDOWANA | ZWALIDOWANA |
| P1-sel | 5/1000 [0,002; 0,012] | 44/5000 [0,006; 0,012] ZWALIDOWANA | 9/1000 [0,004; 0,017] | 63/5000 [0,010; 0,016] ZWALIDOWANA | ZWALIDOWANA |
| P2-sel | 9/1000 [0,004; 0,017] | 55/5000 [0,008; 0,014] ZWALIDOWANA | 8/1000 [0,003; 0,016] | 43/5000 [0,006; 0,012] ZWALIDOWANA | ZWALIDOWANA |
| P3-first | 9/1000 [0,004; 0,017] | 51/5000 [0,008; 0,013] ZWALIDOWANA | 11/1000 [0,006; 0,020] | 55/5000 [0,008; 0,014] ZWALIDOWANA | ZWALIDOWANA |
| P3-last | 9/1000 [0,004; 0,017] | 53/5000 [0,008; 0,014] ZWALIDOWANA | 5/1000 [0,002; 0,012] | 52/5000 [0,008; 0,014] ZWALIDOWANA | ZWALIDOWANA |
| H8b | 13/1000 [0,007; 0,022] | 48/5000 [0,007; 0,013] ZWALIDOWANA | 0/1000 [0,000; 0,004] | 1/5000 [5,1·10⁻6; 0,001] ZWALIDOWANA | ZWALIDOWANA |
| P5a-CV | 31/1000 [0,021; 0,044] | 144/5000 [0,024; 0,034] NIEWYSTARCZAJĄCA | 0/1000 [0,000; 0,004] | 1/5000 [5,1·10⁻6; 0,001] ZWALIDOWANA | NIEWYSTARCZAJĄCA |
| P5b-CV | 0/1000 [0,000; 0,004] | 1/5000 [5,1·10⁻6; 0,001] ZWALIDOWANA | 0/1000 [0,000; 0,004] | 0/5000 [0,000; 7,4·10⁻4] ZWALIDOWANA | ZWALIDOWANA |
| H4 (1000 ziaren, budżet produkcyjny) | — | 60/1000 [0,046; 0,077] NIEWYSTARCZAJĄCA | — | 8/1000 [0,003; 0,016] ZWALIDOWANA | NIEWYSTARCZAJĄCA |


## 10. RR (R17 C3)

| scenariusz | pokr. 2-str. | pokr. 1-str. górne | status |
|---|---|---|---|
| RR=1.25, sigma=0.0 | 942/1000 [0,926; 0,956] | 971/1000 [0,959; 0,980] | ZWALIDOWANE |
| RR=1.25, sigma=0.5 | 948/1000 [0,932; 0,961] | 971/1000 [0,959; 0,980] | ZWALIDOWANE |
| RR=1.45, sigma=0.0 | 931/1000 [0,913; 0,946] | 962/1000 [0,948; 0,973] | CZĘŚCIOWO |
| RR=1.45, sigma=0.5 | 935/1000 [0,918; 0,949] | 966/1000 [0,953; 0,976] | ZWALIDOWANE |

Rodzina RR (1,0; 1,25; 1,45; 1,5): **CZĘŚCIOWO ZWALIDOWANE**.


## 11. Przewidywania R17 §5

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | H1b, H1c, P1-sel, P3-first, P3-last, P5b: kryterium na podziale bifoliów | spełnione we wszystkich | trafione |
| 2 | przeciek zawyża H11 i P1/P2; dla P5 różnicy nie wykryto | P1-sel: przeciek zaniża; P2-sel: przeciek zaniża; H8b: przeciek zaniża; H11: przeciek zawyża; P5a: przeciek zawyża; P5b: przeciek zawyża | chybione |
| 3 | ciągłości nie wykryto (S1); moc dla M < 0,5 | M: NIEROZSTRZYGNIĘTE (moc < 0,5), moc 0,060; T: NIEROZSTRZYGNIĘTE (moc < 0,5), moc 0,081 | trafione |
| 4 | najlepsza kolejność S1 ≠ kolejność L-D w obu składkach | M: odległość Kendalla 5; T: odległość Kendalla 0 | chybione |
| 5 | HET-P niezwalidowane; HET-F tylko przez małe teksty; HET-L co najmniej częściowo | HETF: NIEZWALIDOWANE; HETL: CZĘŚCIOWO ZWALIDOWANE; HETP: NIEZWALIDOWANE | trafione |
| 6 | 5000 ziaren: H1a i H8b ZWALIDOWANA | H1a ZWALIDOWANA, H8b ZWALIDOWANA | trafione |
| 7 | H4 przy budżecie produkcyjnym NIEWYSTARCZAJĄCA | NIEWYSTARCZAJĄCA | trafione |
| 8 | rodzina RR pozostaje ZWALIDOWANE | CZĘŚCIOWO ZWALIDOWANE | chybione |


## 12. Zmiany w tabeli statusów względem serii 12

| id | etykieta S12 | siła S12 | etykieta S13 | siła S13 |
|---|---|---|---|---|
| S1-H1a | KRYTERIUM SPEŁNIONE, KALIBRACJA NIEROZSTRZYGNIĘTA | NIEROZSTRZYGNIĘTA | WYKRYTY | ZWALIDOWANA |
| S1-H5a | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji) | DIAGNOSTYCZNA-ZALICZONA | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie niezwalidowane (CZĘŚCIOWO ZWALIDOWANE)) | DIAGNOSTYCZNA-ZALICZONA |
| S1-H5b-d | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji) | DIAGNOSTYCZNA-ZALICZONA | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie niezwalidowane (CZĘŚCIOWO ZWALIDOWANE)) | DIAGNOSTYCZNA-ZALICZONA |
| S1-H5b-o | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji) | DIAGNOSTYCZNA-ZALICZONA | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie niezwalidowane (CZĘŚCIOWO ZWALIDOWANE)) | DIAGNOSTYCZNA-ZALICZONA |
| S1-H5b-q | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji) | DIAGNOSTYCZNA-ZALICZONA | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie niezwalidowane (CZĘŚCIOWO ZWALIDOWANE)) | DIAGNOSTYCZNA-ZALICZONA |
| S1-H6 | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji) | DIAGNOSTYCZNA-ZALICZONA | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie niezwalidowane (CZĘŚCIOWO ZWALIDOWANE)) | DIAGNOSTYCZNA-ZALICZONA |
| S1-H7 | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie zwalidowane w badanej rodzinie symulacji) | DIAGNOSTYCZNA-ZALICZONA | NIEWYKRYTY + GÓRNA GRANICA PONIŻEJ PROGU (pokrycie niezwalidowane (CZĘŚCIOWO ZWALIDOWANE)) | DIAGNOSTYCZNA-ZALICZONA |
| S2-H8b | KRYTERIUM SPEŁNIONE, KALIBRACJA NIEROZSTRZYGNIĘTA | NIEROZSTRZYGNIĘTA | WYKRYTY | ZWALIDOWANA |
