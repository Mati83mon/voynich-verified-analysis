# Błędy implementacji, projektu i zdarzenia — seria 17

Każdy wpis mówi, czy przegląd własny przed rejestracją (`docs/s17_proposal/SELF_REVIEW.md`) mógł błąd złapać.

## I1 — przeciek tekstu między pulami w HEB (złapane przed rejestracją)

- **Co:** pierwszy podział dokumentów dał 1688 wspólnych 8-gramów słów między pulą replik a pulą celów w HEB (kopie tych
  samych tekstów w różnych rękopisach).
- **Zmiana:** grupowanie dokumentów o ≥ 20 wspólnych 8-gramach przed podziałem (R21 §2). Zostało 16 wspólnych 8-gramów.
- **Przegląd własny:** złapał (S2).

## I2 — za mało tokenów Naibbe na łacińskiej puli (D1)

- **Co:** R4 LAT na puli REP dał 18 538 < 18 916 tokenów; etap `reps` stanął po 321 konfiguracjach.
- **Zmiana:** D1 (budżet słów ×1,25 do skutku). Przed wznowieniem wygenerowałem po jednej próbce TRAIN i jednej parze C1
  dla wszystkich 326 konfiguracji na obu pulach oraz wszystkie typy C2, bez cech; wszystko przeszło.
- **Przegląd własny:** mógł złapać. S6 sprawdzał tylko 5 konfiguracji; pełny przegląd generacji trwa ok. 10 minut i
  powinien być standardem przed etapem `reps`.

## I3 — przestawienie kolumnowe mylone z homofonią (C2 H17 6/100)

- **Co:** F17 usunęła pomyłkę Vigenère'a, ale 6 z 25 celów TRANS wygrało jako R2 w H17. Kalibracja H17 nie przeszła
  o jednego fałszywego zwycięzcę.
- **Przegląd własny:** pilot sprawdzał tylko VIG (S5), bo to była pomyłka z serii 16. Pilot wszystkich typów C2 na
  rodzinach odniesienia mógł to pokazać.
- **Zmiana:** żadna; decyzja H17 = NIEROZSTRZYGNIĘTE.

## I4 — błędna interpretacja F17 w pierwszej wersji wniosków (poprawione przed commitem)

- **Co:** pierwsza wersja `CONCLUSIONS_S17.md` mówiła, że F17 VMS jest „daleko od celów VIG”. Sprawdzenie liczby przed
  commitem pokazało F17 = 0,276, w zakresie celów VIG. Dopisałem analizę κ (ES17-1) i poprawiłem tekst.
- **Przegląd własny:** złapane przy sprawdzaniu liczb w dokumentacji, przed commitem.

## I5 — zmiany w kodzie serii 16

- **Co:** seria 17 dodała do `methods/s16_mechanisms.py` źródła s17, jawny parametr źródła w `pseudo_pair`/`c2_pair` oraz
  poprawkę D1 (Naibbe). Do `analysis/s16_tournament.py` dodała atrybuty klasy profili.
- **Sprawdzenie:** cele serii 16 C1_M4_3 i C2_VIG_7 policzone nowym kodem są identyczne z zacommitowanymi. Test
  `test_s16_sources_unchanged_by_the_hooks` przechodzi. Poprawka D1 zachowuje losowość, gdy pierwszy budżet wystarcza
  (tak było we wszystkich próbkach serii 16).
