# Błędy i zdarzenia — seria 23

## I1 — przewidywanie nr 1 oparte na błędnym założeniu

- **Co:** przewidziałem, że łańcuch jednostek rzędu 2 (A3) odtworzy F2 i F4. Nie odtworzył F2, bo łańcuch nie
  kontroluje długości słowa. To było przewidywalne: łańcuch Markowa daje geometryczny ogon długości.
- **Przegląd własny:** mógł złapać, gdybym przed rejestracją zapytał, jaki rozkład długości daje łańcuch z przejściem do
  końca słowa.

## I2 — wąskie zakresy przy porównaniu TRAIN → TEST

- **Co:** F2 i F4 VMS TEST leżą tuż obok zakresów modeli (0,0004 i 0,005). Reguła „w [min; max]” daje tu wynik zero-
  jedynkowy przy różnicach porównywalnych z różnicą TRAIN–TEST. Opisuję to we wnioskach zamiast zmieniać regułę.
- **Przegląd własny:** S2 opisywał rozdział TRAIN/TEST, ale nie oszacował jego wpływu na wąskie zakresy.
