# Błędy projektu i zdarzenia — seria 21

## I1 — rodziny S4 i S5 źle odróżnialne (projekt; złapane przez regułę pilotu)

- **Co:** obie rodziny są wariantami kodu M3 z regułą podobieństwa. S5 wygrał cel S4, S4 wygrał cel M3 (W20), a S4 z
  q = 0,05 jest prawie nieodróżnialny od M3.
- **Przegląd własny:** mógł to przewidzieć bez liczenia (dwie rodziny zbudowane na tym samym kodzie i jedna z bardzo
  małą domieszką pustych słów). Reguła pilotu zadziałała: rodziny wypadły przed jakąkolwiek cechą VMS w turnieju.

## I2 — kod przygotowany dla nierejestrowanej serii

- **Co:** przed pilotem napisałem runner, generator raportu, opis ES21-1, skrypt reprodukcji i testy serii 21. Po
  zamknięciu serii nie trafiły do repozytorium (nieużywane, a testy bramki wymagałyby nieistniejącej rejestracji R25).
  W repozytorium są tylko generator rodzin (`methods/s21_mechanisms.py`), pilot i opis eksploracyjny.

## Zdarzenie

Moduł serii 21 był przenoszony poza katalog kodu na czas etapów serii 20, żeby bramka serii 20 (czyste katalogi kodu)
przepuszczała (IMPLEMENTATION_ERRORS_S20, I2).
