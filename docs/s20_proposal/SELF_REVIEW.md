# Przegląd własny przed rejestracją R24 (seria 20, 2026-12-22)

Seria 20 to turniej 11 rodzin serii 16–17 z profilem serii 18, uzupełnionym o cechę F19. F19 ma odróżniać jeden klucz
podstawienia (R1) od kluczy pozycyjnych (R3), bo to rozróżnienie położyło kalibrację H18 w serii 19. Lista kontrolna
wynika z błędów serii 14–19. Żadne sprawdzenie nie liczyło cech VMS; F19 nie była liczona na VMS.

| nr | sprawdzenie (skąd) | wynik | skutek dla R24 |
|---|---|---|---|
| S1 | ujawnienie (S10 S18, S1 S19) | znam cechy F1–F18 VMS i wyniki serii 16–19; w serii 19 najwyższe ℓ M2, najlepsza adekwatność 11/16 (M5) | repliki i cele na nowych ziarnach `R24|…` |
| S2 | każda cecha określona dla każdej konfiguracji (I1 S18) | pilot policzył trzech kandydatów na jednej próbce TEST każdej z 326 konfiguracji: 0 błędów dla wszystkich | wszyscy kandydaci dopuszczeni do porównania |
| S3 | wybór F19 na świeżych celach (C2 S17, S5 S18) | `docs/s20_proposal/pilot.py` → `pilot.json`; 25 celów R1 i 25 celów R3, 40 replik każdej z 20 konfiguracji R1/R3. Udział celów w zakresie replik przeciwnej rodziny (ten sam język i L): posjsd R1 0,64 / R3 0,28; **edgemid R1 0,20 / R3 0,04**; reuse 0,32 / 0,28 | F19 = edgemid. Rozdzielenie jest częściowe: 5 z 25 celów R1 mieści się w zakresie R3 (najwięcej nakładania w łacinie: R1 LAT 0,061–0,184, R3 LAT 0,149–0,339) |
| S4 | progi adekwatności z pilotu (I4 S16) | 12 konfiguracji, 40 replik i 8 celów każda. H20 (17 cech): ≥ 13 w 95,8% celów; W20 (13 cech): ≥ 10 w 92,7% | progi H20 ≥ 13/17, W20 ≥ 10/13 (reguła z R21). Są ostrzejsze niż w R22 (12/16, 8/12), bo cele pilotu miały wyższą adekwatność; nie umiem przewidzieć skutku dla C1 |
| S5 | wrażliwość wyboru konfiguracji na ziarna (ES19-1) | w serii 19 ta sama konfiguracja w 6/11 rodzin przy 10 replikach TRAIN | 20 replik TRAIN zamiast 10 (40 TEST bez zmian); 19 560 próbek, ok. 3 h |
| S6 | zmiana kodu turnieju serii 16 | liczba replik TRAIN/TEST przeniesiona do atrybutów klasy `Reps`; kalibracja serii 19 policzona nowym kodem jest identyczna (260/260 celów: zwycięzca, najlepsza rodzina, przewaga) | wyniki serii 16–19 bez zmian |
| S7 | szansa zaliczenia (I2 S19: optymizm z wartości punktowych) | seria 19: H18 zabrakło 1 trafienia i 1 błędnego zwycięzcy; przedziały CP szerokie (C1 0,654–0,824) | nie podaję liczbowego prawdopodobieństwa; przewiduję tylko kierunek |
| S8 | liczby we wnioskach (I6 S18) | — | `tools/s20_check_conclusions.py` przed commitem wniosków |
| S9 | co jeśli kalibracja nie przejdzie | — | decyzja NIEROZSTRZYGNIĘTE; seria 21 (zatwierdzona przez właściciela) i tak następuje |
