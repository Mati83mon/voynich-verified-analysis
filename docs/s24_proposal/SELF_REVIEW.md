# Przegląd własny przed rejestracją R28 (seria 24, 2026-12-23)

Seria 24: osiem dodatkowych języków naturalnych w rodzinach R1, R2, R3 i M3 (jedno słowo kodu na słowo), czyli
scenariusz „język naturalny w nieznanym piśmie” poza pięcioma językami serii 16–20.

| nr | sprawdzenie | wynik | skutek dla R28 |
|---|---|---|---|
| S1 | ujawnienie | znam cechy F1–F19 VMS i wyniki serii 16–23 (m.in. seria 20: ŻADNA dla 11 rodzin w 5 językach) | — |
| S2 | dane sprawdzone na danych (ES14-1) | `tools/build_ud24.py` → `data/controls/ud24/` z Universal Dependencies (GitHub, commity w `PROVENANCE.json`): czeski (PDT, dwa pliki), turecki (BOUN), fiński (TDT), baskijski (BDT), starofrancuski (PROFITEROLE), staroruski (TOROT), wietnamski (VTB + TueCL; sylaby), mandaryński (GSD, pinyin z numerami tonów; sylaby). Pobieranie z korpusów Leipzig było zablokowane, węgierski w UD jest za mały (ok. 42 tys. tokenów) — pominięty | języki jak w R28 §2 |
| S3 | wielkość pul | TGT ≥ 40 000 słów; REP ≥ 20 000 (niżej niż 25 000 w serii 17, bo każda rodzina tej serii pisze jeden token na słowo, a próbka TRAIN potrzebuje 18 916 słów). Najmniejsza pula REP: wietnamski 23 667 słów — repliki wietnamskie w dużej części dzielą tekst, więc ich zakresy będą węższe | ryzyko zapisane; dotyczy tylko konfiguracji wietnamskich |
| S4 | alfabety | litery po normalizacji (małe litery, NFC, tylko znaki alfabetyczne; pinyin z cyframi tonów): od 29 (EUS) do 134 (FIN, przez obce nazwy) znaków; R2 potrzebuje ≤ 314 ciągów — w porządku | — |
| S5 | przegląd generacji (D1 S17) | `docs/s24_proposal/pilot.py`: 80 nowych konfiguracji × (TRAIN, TEST z REP, para C1 z TGT): 0 błędów, maks. 2,6 s | — |
| S6 | progi adekwatności | progi serii 20 (13/17, 10/13) bez nowego pilotu adekwatności; nowe języki mogą mieć inny rozkład adekwatności celów C1 | ryzyko: niższe trafienia C1 rodzin R1–R3/M3; decyduje kalibracja |
| S7 | kalibracja po poszerzeniu rodzin | rodziny R1, R2, R3, M3 obejmują teraz 13 języków; cele C1 tych rodzin losowane z poszerzonej siatki | nowe cele (ziarna R28), stare repliki 11 rodzin z serii 20 bez zmian |
| S8 | liczby we wnioskach | — | `tools/s24_check_conclusions.py` |
