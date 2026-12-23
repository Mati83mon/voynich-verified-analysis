# Seria 25 — badanie wykonalności: kształty glifów na skanach (2026-12-23)

## Cel

Sprawdzić bezpośrednio na skanach, czy pismo VMS ma formy pozycyjne znaków: czy ten sam znak na początku, w środku i
na końcu słowa ma inne kształty. Test wymaga przypisania każdego słowa na skanie do tokenu transliteracji, żeby wiedzieć,
który glif jest pierwszy, a który ostatni w słowie.

## Co zrobiłem (eksploracja, bez rejestracji; nie testuje żadnej hipotezy o VMS)

`tools/s25_feasibility.py` → `results/series25/feasibility.json`. Sześć stron o gęstym tekście (f58r, f58v, f103r,
f105r, f107r, f111r), pełna rozdzielczość IIIF Beinecke (skany pobrane lokalnie, nie trafiają do repozytorium). Maska
atramentu przez próg adaptacyjny, potem wiersze i słowa z profili atramentu. Wynik porównałem z liczbą wierszy i słów
w transliteracji ZL3b.

| podejście | wynik |
|---|---|
| 1: lokalne maksima profilu poziomego | 1,4–1,9 raza za dużo wierszy (laski, wysokie znaki) |
| 2: okres wiersza z autokorelacji | liczba wierszy ±2–3 od transliteracji (tytuły, gwiazdki, numer strony) |
| 3: + monotoniczne dopasowanie wierszy według liczby słów | dokładna liczba słów w **19%** wierszy transliteracji, różnica ≤ 1 w **32%** |

## Wniosek

Prosta segmentacja nie wystarcza. Odstępy między słowami VMS są nieregularne (ZL3b ma osobny znak dla niepewnej
spacji), a znaki często się stykają. Przy 19% dobrze podzielonych wierszy test form pozycyjnych mieszałby glify z
różnych pozycji. **Test kształtów glifów nie jest wykonalny tą metodą w tym środowisku.** Nie skracam go do wersji
niewiarygodnej.

Co by go umożliwiło:
- ręcznie oznaczone ramki słów lub glifów na kilkudziesięciu stronach;
- albo model rozpoznawania pisma ręcznego wytrenowany na takich oznaczeniach.

Obie rzeczy wymagają pracy człowieka przy skanach albo istniejącego zbioru oznaczeń, którego nie znalazłem.
