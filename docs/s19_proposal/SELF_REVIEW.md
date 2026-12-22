# Przegląd własny przed rejestracją R23 (seria 19, 2026-12-22)

Seria 19 to zarejestrowana powtórka kontrfaktu ES18-2 (post hoc, seria 18). Turniej 11 rodzin serii 16–17, profile
H18 i W18 (z F18), nowe ziarna replik i celów. Lista kontrolna wynika z błędów serii 14–18. Żadne sprawdzenie nie
liczyło cech VMS.

| nr | sprawdzenie (skąd) | wynik | skutek dla R23 |
|---|---|---|---|
| S1 | co już wiem o wyniku (ujawnienie, S10 S18) | Znam cechy F1–F18 VMS i wynik turnieju 11 rodzin na replikach serii 18: najwyższe ℓ M2 (adekwatność 8/16 H18, 7/12 W18), najlepsza adekwatność 11/16 (M5). Przy replikach serii 18 wynik VMS serii 19 dałoby się wyliczyć bez liczenia | repliki liczone od nowa (ziarna `R23|…`); nowa jest więc zarówno kalibracja, jak i strona VMS. Wynik VMS jest jednak w dużej mierze przewidywalny i tak go opisuję |
| S2 | rozdzielczość i szansa zaliczenia (I1 S14) | Progi: C1 ≥ 0,75 (≥ 83/110), błędni zwycięzcy ≤ 0,05 (≤ 5/110), C2 ≤ 0,05 (≤ 7/150). Przy częstościach z ES18-2 jako prawdziwych (rozkład dwumianowy, zdarzenia traktowane jako niezależne): H18 — P(C1 ≥ 83) = 0,996, P(błędni ≤ 5) = 0,999; C2 0/150 w ES18-2. W18 — P(C1 ≥ 83) = 0,94, P(błędni ≤ 5) = 0,79, P(C2 ≤ 7) = 0,75 przy p = 0,04, razem ≈ 0,55 | H18 powinien przejść; W18 to rzut monetą. Zapisane w przewidywaniach |
| S3 | progi adekwatności | Progi z pilotu serii 18 (H18 ≥ 12/16, W18 ≥ 8/12). Pilot obejmował 7 konfiguracji starych rodzin; bez nowych rodzin nie ma powodu ich zmieniać | progi bez zmian; nowego pilotu nie ma |
| S4 | generacja (D1 S17, S6 S18) | wszystkie 326 konfiguracji i 6 typów C2 generowały się bez błędu w seriach 17–18 na tych samych pulach | bez przeglądu generacji |
| S5 | zgodność kodu z rejestracją (I1 S16) | nowy kod to tylko runner, profil turnieju, raport i narzędzia opisu; generatory i cechy z `methods/s18_*.py` bez zmian | testy: siatka 326, 11 rodzin, profile i progi jak w R22, ziarna R23 różne od R22, bramka |
| S6 | odporność na ziarna (nowe) | — | zarejestrowany opis ES19-1: dla każdej rodziny porównanie wybranej konfiguracji i adekwatności VMS z serią 18 (te same cechy VMS, inne repliki) |
| S7 | koszt | repliki 326 konfiguracji w serii 18: 18 076 s CPU, czyli ok. 2,5 h na 2 rdzeniach | wykonalne |
| S8 | liczby we wnioskach (I6 S18, I4 S17) | — | `tools/s19_check_conclusions.py` sprawdza każde twierdzenie liczbowe przed commitem wniosków |
| S9 | co jeśli kalibracja znowu nie przejdzie | — | decyzja NIEROZSTRZYGNIĘTE i wniosek „kontrfakt ES18-2 niepotwierdzony”; bez dalszych prób w tej serii |
