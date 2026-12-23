# Przegląd własny przed rejestracją R27 (seria 23, 2026-12-23)

| nr | sprawdzenie | wynik | skutek dla R27 |
|---|---|---|---|
| S1 | ujawnienie | Znam cechy F1–F19 VMS (seria 20). Z literatury znam twierdzenia: E→S VMS 80,6% (Parisel 2026, transkrypcja RF1b-e), dodatnie Δ = preferencja odczytu od prawej (Parisel 2025), entropia warunkowa glifu ok. 2,7 bita i silne sprzężenie glifów brzegowych (arXiv:2608.17096) | część B to replikacja na naszej transkrypcji (ZL3b) i naszych jednostkach; przewidywania zapisane z góry |
| S2 | czy model zastępczy nie „widzi” VMS TEST (I4 S13) | modele części A są dopasowane tylko na VMS TRAIN (podział po bifoliach); porównanie z cechami TEST | — |
| S3 | określoność miar części B (I1 S18) | pilot na pięciu pulach (bez VMS): E→S i Δ określone dla wszystkich; Δ po odwróceniu słów zmienia znak (kontrola poprawności) | — |
| S4 | wielkość Δ | w pulach Δ wynosi od −0,0002 do +0,0015 bita na symbol (przedziały bootstrapowe wąskie). Dla modelu dokładnego Δ = 0 (łączne prawdopodobieństwo słowa nie zależy od kierunku); niezerowe Δ to skutek obcięcia rzędu modelu i wygładzania | Δ opisuję razem z pulami; samo „Δ > 0” nie jest dowodem kierunku pisma |
| S5 | E→S w pulach | 0,068 (HEB) – 0,506 (ITA); pseudo-wiersze po 10 słów | VMS porównuję z tym zakresem |
| S6 | czy część A rozstrzyga coś bez kalibracji | to opis rozkładu własności na poziomy (wewnątrz słowa / słownik / kolejność słów), nie test mechanizmu; brak decyzji typu ZGODNY/ŻADNA | wnioski tylko jako opis; reguła interpretacji zapisana w R27 §4 |
| S7 | liczby we wnioskach | — | `tools/s23_check_conclusions.py` przed commitem wniosków |
