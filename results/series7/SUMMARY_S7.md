# SUMMARY_S7 — seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`): metody AI i kryptoanalizy (wygenerowane przez `tools/make_report_s7.py`)

Rejestracja `48fab9e` → kod `cd25481`. Etapy (ostatnie uruchomienie): calibrate 0.5 s (HEAD na starcie `3b3500a`); structure 1863.1 s (HEAD `1ca8c69`, bez commitów w trakcie); solve 4.9 s (HEAD na starcie `3b3500a`); ppc 1742.3 s (HEAD `1ca8c69`, bez commitów w trakcie); report 0.0 s (HEAD na starcie `d7d719d`). Wcześniejsze uruchomienia: calibrate 3358.1 s (HEAD na końcu `1ca8c69`, na starcie `cd25481`; commity w trakcie: 1ca8c69, 3adac99, 4b1dace — zob. E2); solve 554.1 s (HEAD `1ca8c69`, bez commitów w trakcie); report 0.0 s (HEAD na starcie `dd6bdc8`); report 0.0 s (HEAD na starcie `3b3500a`). Ilustracje (ostatnie przeliczenie statystyk): HEAD `3b3500a`, 23.3 s; wektory cech z `illustrations/features.npz`, policzone w pełnym przebiegu po naprawie błędu E1 (log `log_illustrations.txt`).

## Wniosek końcowy (R11 §8): **2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”**

Pary (wariant|język) zastosowane do VMS po kalibracji: V1|LAT, V1|ITA, V1|DEU, V1|HEB, V1|ARA, V2|ITA, V2|DEU, V2|HEB, V2|ARA, V3|ITA, V3|HEB; trójki spełniające wszystkie C1–C6: brak.

## Tabela: twierdzenie → wymagany dowód → uzyskany dowód → werdykt

| # | twierdzenie | wymagany dowód | uzyskany dowód | werdykt |
|---|---|---|---|---|
| T1 | VMS jest podstawieniem języka ℓ (kandydacka hipoteza odszyfrowania) | kalibracja (a)–(c) + C1–C7 | pary po kalibracji: 11; trójki z C1: 0; ze wszystkimi C1–C6: 0 | niespełnione |
| T2 | Solver jest wiarygodny na szyfrach tej długości | kalibracja (a)–(c) | zaliczone pary (wariant·język): V1·LAT, V1·ITA, V1·DEU, V1·HEB, V1·ARA, V2·ITA, V2·DEU, V2·HEB, V2·ARA, V3·ITA, V3·HEB | spełnione dla wymienionych par |
| T3 | Klasy słów o stabilnych rolach pozycyjnych | klasy stabilne + Δ_class, Δ_pos wykryte | stabilne: nie; Δ_class: tak; Δ_pos: tak | niespełnione |
| T4 | Zależność sąsiednia w wierszu ponad pozycją | Δ_dep wykryte + NULL-SHUF-10 | Δ_dep: nie | niespełnione |
| T5 | Sekcja / ręka zmienia przejścia klas | Δ_sec / Δ_hand wykryte + LABEL-PERM-10 | Δ_sec: nie; Δ_hand: tak | spełnione |
| T6 | Zależności T3–T5 specyficzne dla VMS | dolne granice w kontrolach ≤ 0 | class: nie; pos: nie; dep: n/d (niewykryte w VMS); sec: n/d (niewykryte w VMS); hand: tak | częściowo |
| T7 | Mechanizm X najlepiej wyjaśnia VMS | reguła D.4 | nierozstrzygnięte; najlepszy wynik 4/16 | nierozstrzygnięte |
| T8 | Strony zielnikowe VMS przypominają układem/stylem pulę X | poziom 1: p < 0,01 + kontrola dodatnia | pula EUR-MS, p = 0,0020, kontrola dodatnia 1,00 | spełnione |
| T9 | Roślina z f. N przypomina konkretną ilustrację Y | kalibracja + kontrola MOD-BOT + progi | zablokowany — E-CAL-2 niewykonalna (0 zapytań z parą dodatnią) | niespełnione |
| T10 | Roślina z f. N to gatunek Z | poziom 3 — poza zakresem | niewykonywane | niedopuszczalne |

## C. Solver podstawieniowy — kalibracja (przed VMS)

acc_TEST = odzysk liter na TEST kluczem z TRAIN (5 ziaren, mediana [min; max]); (a) odzysk ≥ progu w ≥ 4/5 ziaren; (b) min G prawdziwych > max G zerowych (BANANA-V, NAI-R, NAI-L); τ = środek; (c) G na Naibbe (K4) < τ.

| wariant | język | acc_TEST mediana [min; max] | (a) | min G prawdziwe | max G zerowe | (b) | τ | G na K4 (maks.) | (c) | **zalicza** | stosowany do VMS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | łacina | 1,0000 [1,0000; 1,0000] | tak | 0,937 | −0,082 | tak | 0,428 | −0,100 | tak | **tak** | tak |
| V1 | włoski | 1,0000 [1,0000; 1,0000] | tak | 1,622 | −0,478 | tak | 0,572 | −0,570 | tak | **tak** | tak |
| V1 | niemiecki | 1,0000 [1,0000; 1,0000] | tak | 1,575 | −0,230 | tak | 0,673 | — | — | **tak** | tak |
| V1 | hebrajski | 1,0000 [1,0000; 1,0000] | tak | 0,912 | 0,041 | tak | 0,477 | — | — | **tak** | tak |
| V1 | arabski | 1,0000 [1,0000; 1,0000] | tak | 1,165 | 0,142 | tak | 0,654 | — | — | **tak** | tak |
| V2 | łacina | 0,9994 [0,9994; 0,9994] | tak | 0,936 | 3,285 | nie | — | 3,124 | nie | **nie** | nie |
| V2 | włoski | 1,0000 [1,0000; 1,0000] | tak | 1,622 | −0,076 | tak | 0,773 | −0,182 | tak | **tak** | tak |
| V2 | niemiecki | 0,9944 [0,9944; 0,9944] | tak | 1,559 | 0,158 | tak | 0,858 | — | — | **tak** | tak |
| V2 | hebrajski | 1,0000 [1,0000; 1,0000] | tak | 0,912 | 0,222 | tak | 0,567 | — | — | **tak** | tak |
| V2 | arabski | 0,9979 [0,9979; 0,9979] | tak | 1,161 | −0,081 | tak | 0,540 | — | — | **tak** | tak |
| V3 | łacina | 0,9911 [0,9906; 0,9911] | tak | 0,935 | 2,038 | nie | — | 1,744 | nie | **nie** | nie |
| V3 | włoski | 0,9898 [0,9898; 0,9903] | tak | 1,623 | 0,512 | tak | 1,068 | 0,417 | tak | **tak** | tak |
| V3 | niemiecki | 0,7789 [0,3789; 0,9673] | nie | 1,521 | 0,642 | tak | 1,081 | — | — | **nie** | nie |
| V3 | hebrajski | 0,9933 [0,3125; 0,9933] | tak | 0,906 | 0,456 | tak | 0,681 | — | — | **tak** | tak |
| V3 | arabski | 0,0367 [0,0367; 0,9919] | nie | 1,137 | 0,411 | tak | 0,774 | — | — | **nie** | nie |

Przebiegi zerowe — G_TEST (5 ziaren, maksimum) według wariantu i języka:

| wariant | język | BANANA-V | NAI-R | NAI-L |
|---|---|---|---|---|
| V1 | łacina | −1,673 | −0,082 | −0,220 |
| V1 | włoski | −2,128 | −0,478 | −0,501 |
| V1 | niemiecki | −1,782 | −0,230 | −0,332 |
| V1 | hebrajski | −1,172 | −0,009 | 0,041 |
| V1 | arabski | −1,299 | 0,142 | −0,011 |
| V2 | łacina | 3,285 | 3,120 | 3,105 |
| V2 | włoski | −0,076 | −0,151 | −0,220 |
| V2 | niemiecki | −1,331 | 0,158 | −0,051 |
| V2 | hebrajski | −1,194 | 0,222 | 0,022 |
| V2 | arabski | −1,600 | −0,081 | −0,150 |
| V3 | łacina | 0,847 | 2,038 | 0,524 |
| V3 | włoski | −0,371 | 0,503 | 0,512 |
| V3 | niemiecki | 0,377 | 0,642 | 0,504 |
| V3 | hebrajski | −0,025 | 0,456 | 0,436 |
| V3 | arabski | 0,016 | 0,411 | 0,328 |

Dyskryminacja rodzin (opisowo): mediana acc_TEST wariantu na szyfrze (liczba ziaren z sukcesem / 5). K4 (Naibbe) nie ma acc_TEST — szyfr słowo → 1–2 litery nie ma klucza na poziomie znaków; jego G jest w tabeli kalibracji (kolumna „G na K4”).

| język | szyfr | V1 | V2 | V3 |
|---|---|---|---|---|
| łacina | K1 | 1,000 (5/5) | 0,999 (5/5) | 0,991 (5/5) |
| łacina | K2 | 0,915 (5/5) | 0,999 (5/5) | 0,987 (5/5) |
| łacina | K3 | 0,634 (0/5) | 0,657 (0/5) | 0,991 (5/5) |
| włoski | K1 | 1,000 (5/5) | 1,000 (5/5) | 0,990 (5/5) |
| włoski | K2 | 0,818 (0/5) | 1,000 (5/5) | 0,991 (5/5) |
| włoski | K3 | 0,305 (0/5) | 0,388 (0/5) | 0,990 (5/5) |
| niemiecki | K1 | 1,000 (5/5) | 0,994 (5/5) | 0,566 (1/5) |
| niemiecki | K2 | 0,955 (5/5) | 0,994 (5/5) | 0,525 (0/5) |
| niemiecki | K3 | 0,467 (0/5) | 0,334 (0/5) | 0,779 (1/5) |
| hebrajski | K1 | 1,000 (5/5) | 1,000 (5/5) | 0,993 (4/5) |
| hebrajski | K2 | 0,871 (0/5) | 1,000 (5/5) | 0,290 (0/5) |
| hebrajski | K3 | 0,320 (0/5) | 0,181 (0/5) | 0,993 (4/5) |
| arabski | K1 | 1,000 (5/5) | 0,998 (5/5) | 0,037 (1/5) |
| arabski | K2 | 0,783 (0/5) | 0,998 (5/5) | 0,993 (4/5) |
| arabski | K3 | 0,303 (0/5) | 0,523 (0/5) | 0,037 (1/5) |

## C. Zastosowanie do VMS (tylko pary, które zaliczyły kalibrację)

| wariant | język | jednostki | τ | G_TEST ZL3b (5 ziaren) | G_TEST IT2a | C1 | zgodność kluczy (ziarna) | C2 | zgodność ZL3b–IT2a | C3 | C4 | C5 | C6 | **wszystkie** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | łacina | U1 | 0,428 | −0,102, −0,102, −0,133, −0,133, −0,133 | −0,120, −0,120, −0,120, −0,087, −0,086 | nie | 0,492 | nie | 1,000 | nie | nie | — | — | **nie** |
| V1 | łacina | U2 | 0,428 | −0,156, −0,210, −0,071, −0,189, −0,158 | −0,134, −0,135, −0,067, −0,134, −0,061 | nie | 0,638 | nie | 0,308 | nie | nie | — | — | **nie** |
| V1 | włoski | U1 | 0,572 | −0,463, −0,456, −0,522, −0,467, −0,466 | −0,525, −0,460, −0,466, −0,460, −0,460 | nie | 0,569 | nie | 0,154 | nie | tak | — | — | **nie** |
| V1 | włoski | U2 | 0,572 | −0,464, −0,460, −0,462, −0,469, −0,461 | −0,529, −0,561, −0,534, −0,541, −0,532 | nie | 1,000 | tak | 0,769 | nie | tak | — | — | **nie** |
| V1 | niemiecki | U1 | 0,673 | −0,237, −0,317, −0,259, −0,233, −0,281 | −0,151, −0,151, −0,387, −0,217, −0,387 | nie | 0,654 | nie | 0,385 | nie | nie | — | — | **nie** |
| V1 | niemiecki | U2 | 0,673 | −0,185, −0,181, −0,151, −0,153, −0,153 | −0,196, −0,194, −0,199, −0,196, −0,193 | nie | 0,754 | nie | 0,538 | nie | tak | — | — | **nie** |
| V1 | hebrajski | U1 | 0,477 | −0,133, −0,100, −0,052, −0,052, −0,091 | −0,083, −0,018, −0,183, −0,075, −0,032 | nie | 0,554 | nie | 0,769 | nie | nie | — | — | **nie** |
| V1 | hebrajski | U2 | 0,477 | −0,076, −0,144, −0,081, −0,011, 0,010 | −0,052, 8,7·10⁻⁴, 5,9·10⁻⁴, 2,5·10⁻⁵, −0,005 | nie | 0,323 | nie | 0,077 | nie | nie | — | — | **nie** |
| V1 | arabski | U1 | 0,654 | −0,117, −0,020, −0,055, −0,021, −0,109 | −0,098, 0,020, −0,010, 0,015, 0,020 | nie | 0,485 | nie | 0,615 | nie | nie | — | — | **nie** |
| V1 | arabski | U2 | 0,654 | 0,022, 0,010, −0,048, 0,035, 0,008 | −0,056, 0,031, −0,049, 0,031, −0,059 | nie | 0,523 | nie | 1,000 | nie | nie | — | — | **nie** |
| V2 | włoski | U1 | 0,773 | −0,134, −0,163, −0,134, −0,134, −0,134 | −0,131, −0,127, −0,127, −0,127, −0,127 | nie | 0,815 | tak | 1,000 | nie | nie | — | — | **nie** |
| V2 | włoski | U2 | 0,773 | −0,331, −0,276, −0,275, −0,275, −0,246 | −0,269, −0,271, −0,269, −0,268, −0,338 | nie | 0,831 | tak | 1,000 | nie | nie | — | — | **nie** |
| V2 | niemiecki | U1 | 0,858 | 0,230, 0,229, −0,063, 0,225, 0,229 | 0,240, 0,240, 0,240, 0,240, 0,240 | nie | 0,785 | nie | 1,000 | nie | tak | — | — | **nie** |
| V2 | niemiecki | U2 | 0,858 | 0,087, 0,087, 0,087, 0,086, 0,087 | 0,102, 0,101, 0,101, 0,101, 0,102 | nie | 1,000 | tak | 1,000 | nie | nie | — | — | **nie** |
| V2 | hebrajski | U1 | 0,567 | 0,079, 0,079, 0,156, 0,079, 0,079 | 0,095, 0,096, 0,090, 0,096, 0,095 | nie | 0,938 | tak | 1,000 | nie | nie | — | — | **nie** |
| V2 | hebrajski | U2 | 0,567 | −0,026, 0,066, −0,026, −0,026, −0,028 | −0,010, −0,011, 0,087, −0,012, 0,086 | nie | 0,908 | tak | 1,000 | nie | nie | — | — | **nie** |
| V2 | arabski | U1 | 0,540 | −0,053, −0,053, −0,053, −0,052, −0,052 | −0,040, −0,039, −0,040, −0,040, −0,040 | nie | 1,000 | tak | 1,000 | nie | tak | — | — | **nie** |
| V2 | arabski | U2 | 0,540 | −0,007, −0,005, −0,005, −0,005, −0,005 | 0,006, 0,006, 0,006, 0,007, 0,006 | nie | 1,000 | tak | 1,000 | nie | tak | — | — | **nie** |
| V3 | włoski | U1 | 1,068 | 0,329, 0,237, 0,350, 0,330, 0,279 | 0,394, 0,338, 0,313, 0,208, 0,166 | nie | 0,558 | nie | 0,105 | nie | nie | — | — | **nie** |
| V3 | włoski | U2 | 1,068 | 0,324, 0,061, 0,094, 0,148, 0,032 | 0,344, 0,344, 0,343, 0,325, 0,136 | nie | 0,267 | nie | 0,905 | nie | nie | — | — | **nie** |
| V3 | hebrajski | U1 | 0,681 | 0,579, 0,497, 0,419, 0,416, 0,394 | 0,590, 0,591, 0,591, 0,589, 0,496 | nie | 0,737 | nie | 1,000 | nie | nie | — | — | **nie** |
| V3 | hebrajski | U2 | 0,681 | 0,515, 0,513, 0,440, 0,514, 0,438 | 0,413, 0,290, 0,527, 0,288, 0,444 | nie | 0,943 | tak | 1,000 | nie | tak | — | — | **nie** |

## B. Model struktury (HMM klas słów) — TEST

bit/token na TEST; Δ dodatnie = poprawa; przedział: bootstrap 1000 (strony; akapity dla korpusów jednodokumentowych, D1).

| korpus | jednostka | tokeny TRAIN / TEST | K | M0 | B0 | B1 | B1ind | B2s | B2h |
|---|---|---|---|---|---|---|---|---|---|
| VMS-ZL3b | page | 19136 / 15690 | 16 | 12,6812 | 11,4713 | 11,3642 | 11,5245 | 11,3424 | 11,2962 |
| VMS-IT2a | page | 18891 / 15520 | 16 | 12,8596 | 11,5512 | 11,4731 | 11,6509 | 11,4499 | 11,4347 |
| LAT-R | paragraph | 11746 / 11821 | 16 | 21,1377 | 18,4052 | 18,4510 | 18,3999 | 18,4940 | 18,4720 |
| LAT-P | paragraph | 4514 / 4440 | 16 | 22,8293 | 21,0094 | 21,1415 | 20,8643 | 21,1852 | 21,1677 |
| ITA-V | paragraph | 19144 / 15710 | 16 | 15,3152 | 13,6156 | 13,5091 | 13,5507 | 13,5707 | 13,5651 |
| NAI-R | paragraph | 19166 / 15814 | 16 | 12,8361 | 11,4191 | 11,4367 | 11,4069 | 11,4977 | 11,4820 |
| NAI-L | paragraph | 19166 / 15814 | 16 | 13,4826 | 12,1500 | 12,1130 | 12,0810 | 12,1643 | 12,1565 |
| BANANA-V | page | 19136 / 15690 | 2 | 22,9348 | 22,9359 | 22,9371 | 22,9368 | 22,9377 | 22,9378 |
| MONO-LAT | paragraph | 11746 / 11821 | 16 | 21,1377 | 18,4052 | 18,4510 | 18,3999 | 18,4940 | 18,4720 |

| korpus | Δ_class | Δ_pos | Δ_dep | Δ_sec | Δ_hand |
|---|---|---|---|---|---|
| VMS-ZL3b | 1,3170 [1,256; 1,380] | 0,1071 [0,074; 0,136] | 0,1603 [0,124; 0,202] | 0,0217 [−0,008; 0,050] | 0,0679 [0,047; 0,093] |
| VMS-IT2a | 1,3866 [1,324; 1,456] | 0,0782 [0,044; 0,106] | 0,1779 [0,140; 0,216] | 0,0231 [0,002; 0,046] | 0,0384 [0,012; 0,067] |
| LAT-R | 2,6867 [2,543; 2,818] | −0,0459 [−0,092; −9,4·10⁻⁴] | −0,0511 [−0,092; −0,007] | −0,0430 [−0,057; −0,029] | −0,0210 [−0,038; −0,005] |
| LAT-P | 1,6879 [1,544; 1,838] | −0,1321 [−0,207; −0,059] | −0,2772 [−0,347; −0,203] | −0,0437 [−0,066; −0,019] | −0,0262 [−0,049; −0,004] |
| ITA-V | 1,8061 [1,760; 1,852] | 0,1065 [0,096; 0,117] | 0,0416 [0,030; 0,053] | −0,0616 [−0,069; −0,054] | −0,0560 [−0,063; −0,049] |
| NAI-R | 1,3995 [1,374; 1,426] | −0,0176 [−0,022; −0,013] | −0,0297 [−0,036; −0,025] | −0,0610 [−0,071; −0,052] | −0,0453 [−0,053; −0,038] |
| NAI-L | 1,3696 [1,341; 1,397] | 0,0370 [0,019; 0,054] | −0,0320 [−0,038; −0,027] | −0,0513 [−0,059; −0,044] | −0,0435 [−0,050; −0,037] |
| BANANA-V | −0,0023 [−0,010; 0,005] | −0,0013 [−0,003; 7,7·10⁻⁴] | −0,0003 [−5,2·10⁻⁴; −3,5·10⁻⁵] | −0,0006 [−0,001; 1,9·10⁻⁴] | −0,0007 [−0,001; −6,8·10⁻⁵] |
| MONO-LAT | 2,6867 [2,543; 2,818] | −0,0459 [−0,092; −9,4·10⁻⁴] | −0,0511 [−0,092; −0,007] | −0,0430 [−0,057; −0,029] | −0,0210 [−0,038; −0,005] |

### Decyzje B (R11 §B.4)

| efekt | p_Holm ZL3b | dolna gr. > 0 ZL3b | dolna gr. > 0 IT2a | kontrola | trafienia / 10 | kontrola zal. | **wykryty** |
|---|---|---|---|---|---|---|---|
| Δ_class (M0 − B1: klasy) | 0,0050 | tak | tak | BANANA-10 | 0 | tak | **tak** |
| Δ_pos (B0 − B1: pozycja w wierszu) | 0,0050 | tak | tak | NULL-SHUF-10 | 0 | tak | **tak** |
| Δ_dep (B1ind − B1: zależność sąsiednia) | 0,0050 | tak | tak | NULL-SHUF-10 | 10 | nie | **nie** |
| Δ_sec (B1 − B2s: sekcja) | 0,0759 | nie | tak | LABEL-PERM-10-section | 0 | tak | **nie** |
| Δ_hand (B1 − B2h: ręka) | 0,0050 | tak | tak | LABEL-PERM-10-hand | 0 | tak | **tak** |

Stabilność klas: ARI_seed = 0,481 (BANANA-V 0,367), ARI_half = 0,275 (BANANA-V 0,044), ARI_translit ZL3b–IT2a = 0,544 na 516 typach (dwie BANANA-V: 0,062). **Klasy stabilne: nie; role pozycyjne wolno opisać: nie.**

Test niezmienniczości (MONO-LAT vs LAT-R, maks. |różnica| bit/token): 0,000 → zaliczony.

Ta sama zależność (dolna granica > 0) w kontrolach:

| kontrola | Δ_class | Δ_pos | Δ_dep | Δ_sec | Δ_hand |
|---|---|---|---|---|---|
| LAT-R | tak | nie | nie | nie | nie |
| LAT-P | tak | nie | nie | nie | nie |
| ITA-V | tak | tak | tak | nie | nie |
| NAI-R | tak | nie | nie | nie | nie |
| NAI-L | tak | tak | nie | nie | nie |
| BANANA-V | nie | nie | nie | nie | nie |
| MONO-LAT | tak | nie | nie | nie | nie |

Opis klas nie jest raportowany jako „role pozycyjne”, bo nie spełniono warunków B.4.

## D. Kontrole predykcyjne rodzin mechanizmów (VMS ZL3b TEST)

Parametr S (typy glifów EVA ≥ 0,1% w VMS TRAIN) = 18 (D3/D4/D7 wg odchylenia D2); D6 dopasowany na TRAIN: p₀ = 0,20, g_line = 0,30.

| cecha | VMS ZL3b TEST | VMS IT2a TEST |
|---|---|---|
| F1 średnia długość tokenu | 4,9915 | 5,0649 |
| F2 odch. std. długości tokenu | 1,7945 | 1,7183 |
| F3 h1 (entropia unigramów glifów) | 3,8675 | 3,8635 |
| F4 h2 (entropia warunkowa glifu w słowie) | 2,0676 | 2,0801 |
| F5 nachylenie Zipfa | −0,9102 | −0,8964 |
| F6 TTR 10 000 tokenów | 0,2842 | 0,2870 |
| F7 udział hapaksów | 0,6839 | 0,6903 |
| F8 powtórzenia sąsiednie w wierszu | 0,0089 | 0,0094 |
| F9 efekt początku wiersza (JSD) | 0,1879 | 0,1842 |
| F10 efekt końca wiersza (JSD) | 0,0770 | 0,0775 |
| F11 nadwyżkowa MI przez granicę słów w wierszu | 0,1766 | 0,1595 |
| F12 F11 minus nadwyżkowa MI przez granicę wiersza (reset) | 0,1830 | 0,1669 |
| F13 V Craméra sekcja × typ | 0,3657 | 0,3639 |
| F14 V Craméra ręka × typ | 0,4001 | 0,4015 |
| F15 gęstość wariantów (sąsiad Levenshtein = 1) | 1,0000 | 1,0000 |
| F16 lokalne podobieństwo (kopiowanie) | −0,0724 | −0,0734 |

Odtworzenie cech (✔ = wartość VMS ZL3b w przedziale 2,5–97,5% z 40 replikacji):

| konfiguracja | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | razem |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D0 | ✔ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 3 |
| D1/2·LAT | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ | ✘ | 3 |
| D1/2·ITA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | 0 |
| D1/2·DEU | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ | ✘ | 2 |
| D1/2·HEB | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ | 2 |
| D1/2·ARA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | 1 |
| D3·LAT | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 1 |
| D3·ITA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 1 |
| D3·DEU | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✔ | ✘ | 3 |
| D3·HEB | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✔ | ✘ | 3 |
| D3·ARA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✔ | ✘ | 2 |
| D4·LAT | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ | ✘ | 3 |
| D4·ITA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | 1 |
| D4·DEU | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ | ✘ | 3 |
| D4·HEB | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | 1 |
| D4·ARA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | 1 |
| D5·LAT | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 2 |
| D5·ITA | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 2 |
| D5L·LAT | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 2 |
| D5L·ITA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | 1 |
| D6 | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | 1 |
| D7·LAT | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✘ | ✘ | 3 |
| D7·ITA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | 0 |
| D7·DEU | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✔ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | 4 |
| D7·HEB | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | 1 |
| D7·ARA | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ | ✔ | ✘ | ✘ | 1 |

Przedziały replikacji [2,5%; 97,5%] dla najlepszej konfiguracji każdej rodziny:

| cecha | VMS | D1/2·LAT | D3·DEU | D4·LAT | D5·LAT | D5L·LAT | D6 | D7·DEU |
|---|---|---|---|---|---|---|---|---|
| F1 | 4,991 | [5,236; 5,434] | [4,015; 4,508] | [5,237; 5,433] | [5,205; 5,256] | [5,269; 5,317] | [11,346; 301,603] | [4,128; 4,583] |
| F2 | 1,794 | [2,505; 2,540] | [1,940; 2,256] | [2,502; 2,541] | [1,586; 1,617] | [1,603; 1,637] | [13,294; 505,440] | [1,955; 2,275] |
| F3 | 3,867 | [3,926; 3,944] | [5,040; 5,179] | [4,105; 4,330] | [3,861; 3,870] | [3,883; 3,890] | [3,338; 3,889] | [4,334; 4,594] |
| F4 | 2,068 | [3,156; 3,191] | [3,909; 4,046] | [3,364; 3,549] | [1,976; 2,001] | [2,065; 2,091] | [2,509; 3,316] | [3,353; 3,630] |
| F5 | −0,910 | [−0,823; −0,783] | [−0,846; −0,744] | [−0,825; −0,785] | [−0,964; −0,932] | [−0,954; −0,921] | [−0,731; −0,438] | [−1,033; −0,904] |
| F6 | 0,284 | [0,275; 0,318] | [0,374; 0,554] | [0,276; 0,318] | [0,288; 0,302] | [0,342; 0,355] | [0,605; 0,746] | [0,222; 0,339] |
| F7 | 0,684 | [0,587; 0,608] | [0,808; 0,839] | [0,585; 0,608] | [0,499; 0,520] | [0,581; 0,599] | [0,765; 0,799] | [0,664; 0,712] |
| F8 | 0,009 | [2,2·10⁻⁴; 0,001] | [0,000; 8,0·10⁻⁴] | [1,4·10⁻⁴; 0,001] | [0,001; 0,002] | [8,5·10⁻⁴; 0,002] | [0,002; 0,005] | [2,1·10⁻⁴; 0,002] |
| F9 | 0,188 | [0,001; 0,004] | [0,003; 0,007] | [0,002; 0,004] | [5,8·10⁻⁴; 0,003] | [0,083; 0,100] | [0,001; 0,003] | [0,318; 0,337] |
| F10 | 0,077 | [7,6·10⁻⁴; 0,003] | [0,003; 0,006] | [8,1·10⁻⁴; 0,004] | [8,1·10⁻⁴; 0,002] | [0,055; 0,067] | [6,9·10⁻⁴; 0,003] | [0,181; 0,194] |
| F11 | 0,177 | [0,026; 0,035] | [0,039; 0,172] | [0,027; 0,038] | [5,9·10⁻⁴; 0,004] | [−0,001; 0,003] | [−0,002; 0,006] | [0,012; 0,114] |
| F12 | 0,183 | [−0,034; 0,020] | [−0,022; 0,036] | [−0,016; 0,023] | [−0,011; 0,012] | [−0,014; 0,013] | [−0,033; 0,016] | [−0,020; 0,067] |
| F13 | 0,366 | [0,327; 0,510] | [0,323; 0,535] | [0,326; 0,518] | [0,214; 0,231] | [0,212; 0,235] | [0,448; 0,807] | [0,367; 0,531] |
| F14 | 0,400 | [0,322; 0,495] | [0,336; 0,515] | [0,314; 0,497] | [0,210; 0,233] | [0,213; 0,233] | [0,445; 0,787] | [0,358; 0,519] |
| F15 | 1,000 | [0,750; 0,805] | [0,995; 1,000] | [0,675; 0,750] | [0,995; 1,000] | [0,995; 1,000] | [0,710; 0,960] | [0,900; 0,970] |
| F16 | −0,072 | [−0,017; −0,004] | [−0,023; −0,004] | [−0,017; −0,004] | [7,6·10⁻⁵; 0,006] | [2,5·10⁻⁴; 0,005] | [−0,381; −0,201] | [−0,032; −0,009] |

| rodzina | wynik S (najlepszy język) | złożoność c |
|---|---|---|
| D7 | 4 (DEU) | 5 |
| D1/2 | 3 (LAT) | 1 |
| D3 | 3 (DEU) | 2 |
| D4 | 3 (LAT) | 2 |
| D5 | 2 (LAT) | 1 |
| D5L | 2 (LAT) | 4 |
| D6 | 1 (—) | 4 |

**Rozstrzygnięcie D: nierozstrzygnięte** (żaden model nie odtwarza ≥ 13/16 cech; remis: D7, D1/2, D3, D4; najprostsza w remisie: D1/2).

## ES7-1 (post hoc, poza rejestracją): self-citation z kontrolą długości (D6b)

Zarejestrowany D6 dryfuje (średnia długość tokenu 20,21 glifu w replikacjach wielkości TRAIN wobec 4,99 w VMS TRAIN). D6b dodaje regułę skracania do L95 = 8 glifów; dopasowanie na TRAIN: p₀ = 0,20, g_line = 0,30. Odtworzone cechy VMS ZL3b TEST: **2/16** (F1, F3). Rozstrzygnięcie D, gdyby D6b zastąpił D6 (tylko informacyjnie): nierozstrzygnięte (żaden model nie odtwarza ≥ 13/16 cech). Zarejestrowane rozstrzygnięcie D się nie zmienia.

| cecha | VMS | D6b [2,5%; 97,5%] | odtworzona |
|---|---|---|---|
| F1 | 4,9915 | [4,775; 5,602] | tak |
| F2 | 1,7945 | [2,379; 2,552] | nie |
| F3 | 3,8675 | [3,697; 3,921] | tak |
| F4 | 2,0676 | [3,138; 3,438] | nie |
| F5 | −0,9102 | [−0,780; −0,650] | nie |
| F6 | 0,2842 | [0,536; 0,624] | nie |
| F7 | 0,6839 | [0,713; 0,738] | nie |
| F8 | 0,0089 | [0,004; 0,007] | nie |
| F9 | 0,1879 | [0,001; 0,003] | nie |
| F10 | 0,0770 | [9,4·10⁻⁴; 0,003] | nie |
| F11 | 0,1766 | [−0,003; 0,007] | nie |
| F12 | 0,1830 | [−0,046; 0,012] | nie |
| F13 | 0,3657 | [0,478; 0,613] | nie |
| F14 | 0,4001 | [0,450; 0,653] | nie |
| F15 | 1,0000 | [0,915; 0,980] | nie |
| F16 | −0,0724 | [−0,169; −0,135] | nie |

## E. Ilustracje (moduł oddzielny; cechy DINOv2-small, rewizja ed25f3a31f)

Pule: VMS-H 119 stron, VMS-OTHER 30; poziom 1–2: EUR-MS 150, EUR-PRINT 69, CHN 60, MOD-BOT 150; kalibracja: CHN 60, MOD-BOT 400; pełne liczności: EUR-MS 253, EUR-PRINT 69, CHN 60, MOD-BOT 591; odsetek obrazów z wycinkiem rośliny 0,88.

| kalibracja | zapytania | recall@10 | średnia zerowa | p | wykonalna | **zaliczona** | pary dodatnie (prawie duplikaty) |
|---|---|---|---|---|---|---|---|
| E-CAL-1 | 193 | 0,508 | 0,054 | 0,0010 | tak | **tak** | 219 (1) |
| E-CAL-2 | 0 | — | — | — | nie | **nie** | — (—) |

**Poziom 1 (układ/styl):** najbliższa pula EUR-MS, średni margines 0,0253, p = 0,0020 (statystyka zarejestrowana pierwotnie: p = 0,3596); przydział stron VMS-H: EUR-MS 0,73, EUR-PRINT 0,06, CHN 0,05, MOD-BOT 0,16; kontrola dodatnia (MOD-BOT → MOD-BOT) 1,00; kontrola układu (strony VMS spoza H): EUR-MS 1,00, EUR-PRINT 0,00, CHN 0,00, MOD-BOT 0,00. Twierdzenie poziomu 1 dozwolone: **tak**.

**Poziom 2 (konkretna roślina):** zablokowany — E-CAL-2 niewykonalna (0 zapytań z parą dodatnią).

**Poziom 3 (gatunek):** niewykonywany w tej serii (R11 §E.4).

Cechy pomocnicze (HSV + HOG): E-CAL-1 zaliczona tak, E-CAL-2 nie; poziom 1: MOD-BOT, p = 0,2547.
