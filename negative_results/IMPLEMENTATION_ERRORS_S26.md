# Błędy i zdarzenia — seria 26 (przed oznaczeniami)

Każdy wpis mówi, czy przegląd własny (`docs/s26_proposal/SELF_REVIEW.md`) mógł błąd wyłapać przed rejestracją.

## I1 — losowe ramki przebiegu na sucho trafiały w pusty pergamin (odstępstwo D1)

- **Co:** pierwszy przebieg na sucho losował ramki jednostajnie w obszarze tekstu strony. 257 z 827 ramek (31%) nie
  zawierało atramentu, więc żadne porównanie nie miało 45 ważnych instancji i potok w ogóle nie został sprawdzony.
- **Poprawka:** ponowne losowanie z tego samego strumienia, aż ramka zawiera atrament (najwyżej 50 prób). Zapisane w
  R29 jako D1 przed jakimikolwiek oznaczeniami.
- **Czy przegląd własny mógł to wyłapać:** tak. S12 wymieniał przebieg na sucho, ale nie sprawdziłem, ile losowych
  ramek będzie pustych (strony mają marginesy i rysunki).

## I2 — próg 45 ważnych instancji wykluczał kontrole ujemne (odstępstwo D2)

- **Co:** R29 §6 wymagał co najmniej 45 ważnych instancji w klasie. Kontrole ujemne KN1 i KN2 to połowy jednej klasy
  (30/30 i 31/29), więc nigdy nie mogły zostać policzone. Bramka G2 nie przeszłaby nigdy i cała seria zawsze kończyłaby
  się NIEROZSTRZYGNIĘTE (narzędzie), niezależnie od danych. Wykrył to drugi przebieg na sucho.
- **Poprawka:** próg to 75% wylosowanej liczebności klasy (dla 60 nadal 45; dla połówek 22–24). Zapisane jako D2 przed
  oznaczeniami.
- **Czy przegląd własny mógł to wyłapać:** tak, prostym zestawieniem liczebności KN z progiem. To był najpoważniejszy
  błąd tej serii: bez przebiegu na sucho zostałby odkryty dopiero po kilku godzinach pracy oznaczającego.

## I3 — narzędzie: po zmianie strony zostawało przewinięcie poprzedniej

- **Co:** w etapie A po przejściu na nową stronę obszar przewijania zostawał w miejscu z poprzedniej strony. Kliknięcia
  w początki pierwszych wierszy trafiały poza widoczny skan, a kolejne kliknięcia przypisywały się do złych wierszy.
- **Wykrycie i poprawka:** automatyczny test w przeglądarce (`tools/s26_tool_check.py`) przed wydaniem narzędzia;
  nowa strona zaczyna od góry.
- **Czy przegląd własny mógł to wyłapać:** nie czytaniem projektu; od tego jest test przeglądarkowy.

## I4 — test przeglądarkowy: wyścig z rysowaniem i błędne dane syntetyczne

- **Co:** pierwsze wersje testu klikały, zanim narzędzie skończyło rysować stronę, a syntetyczny plik „kompletny”
  miał początki wierszy poza skanem (licznik wierszy wspólny dla wszystkich stron). Błędy były w teście, nie w
  narzędziu.
- **Poprawka:** narzędzie udostępnia testowi obietnicę zakończenia rysowania (`__s26.settled()`); licznik wierszy
  syntetycznych liczony na stronę.
- **Czy przegląd własny mógł to wyłapać:** nie dotyczy projektu badania.

## I5 — testy zależały od ziarna haszowania napisów (błąd sprzed serii 26)

- **Co:** pełny zestaw testów uruchomiony bez `PYTHONHASHSEED=0` dał jeden błąd:
  `test_old_families_reproduce_the_series17_cache` (seria 18). Cechy F9 i F10 różniły się od zapisanych w cache na
  ostatnich bitach (np. 0,0015103248204920406 wobec …384). Ten sam błąd występuje na commicie `8251c91` (przed serią
  26), więc nie wprowadził go kod serii 26. Przyczyna: suma liczb zmiennoprzecinkowych po zbiorze napisów, którego
  kolejność zależy od ziarna haszowania. Runnery ustawiają `PYTHONHASHSEED=0` same; testy tego nie robiły, a
  wcześniejsze logi testów powstały przy ustawionej zmiennej.
- **Poprawka:** `tests/conftest.py` przerywa sesję testów, jeśli `PYTHONHASHSEED` nie jest równe 0; polecenia w
  README i RESEARCH_LOG uzupełnione. Wyniki serii bez zmian (runnery zawsze używały ziarna 0).
- **Czy przegląd własny mógł to wyłapać:** to błąd sprzed serii 26; wyszedł przy pełnym przebiegu testów przed
  wydaniem.
