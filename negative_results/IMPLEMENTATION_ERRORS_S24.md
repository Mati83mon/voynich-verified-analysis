# Błędy i zdarzenia — seria 24

## I1 — błąd generatora raportu

- **Co:** etap `report` zatrzymał się na `AttributeError`, bo generator raportu brał nazwy rodzin z modułu serii 24,
  który ich nie eksportuje. Poprawka w `tools/make_report_s24.py` (nazwy z `methods/s16_mechanisms.py`), osobny commit
  przed ponownym uruchomieniem etapu. Wyniki etapów `calibrate` i `vms` bez zmian.
- **Przegląd własny:** nie złapał; test generatora raportu na sztucznych danych by to złapał.

## I2 — ograniczenia danych (ujawnienie)

- Korpusy Leipzig (wortschatz) były z tego środowiska niedostępne; węgierski w UD jest za mały. Wietnamska pula REP ma
  tylko 23 667 słów, więc repliki wietnamskie dzielą dużą część tekstu.
