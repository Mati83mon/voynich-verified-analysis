# Błędy implementacji i projektu — seria 13

Publikowane w całości, jak w seriach 8–12. Każdy wpis podaje, co się stało, kiedy (względem wyników) i co zmieniono.

## I1 — próbnik rozłącznych bloków (część B) nie znajdował ułożeń dla tekstów ledwo mieszczących bloki

- **Co:** pierwsza wersja `Stream.disjoint` losowała początki bloków niezależnie i odrzucała ułożenia nakładające się lub
  zbyt bliskie. Dla Gesta Romanorum (składka M), który mieści 2K − 1 bloków, akceptowalne ułożenie zdarza się zbyt
  rzadko. Po 10 000 prób funkcja zgłaszała błąd.
- **Kiedy:** pierwszy przebieg etapu `order` przerwał się, zanim policzył jakąkolwiek wartość
  (`results/series13/log_order_failed_run1.txt`).
- **Zmiana (commit 9ca2a01):** dokładne losowanie jednostajne ułożeń metodą „gwiazdek i kresek” na wolnym miejscu, z
  losową kolejnością bloków. Rozkład jest taki sam jak w próbniku z odrzucaniem, tylko bez odrzucania. To samo w
  `deu_disjoint`. Test jednostkowy sprawdza odstępy i to, że pojawia się każda kolejność bloków.

## I2 — zawieszenie etapu `het` po zabiciu procesów przez brak pamięci

- **Co:** prawda przy 2× dla komórek SMALL (200 kopii małego szablonu) zajmuje ok. 3,1 GB na proces. Dwa takie zadania
  naraz przekroczyły limit pamięci kontenera (8 GB): jądro zabiło oba procesy robocze (`dmesg`: „Memory cgroup out of
  memory”). Pula `multiprocessing` czekała potem bez końca na ich wyniki, przez ok. 3 h, aż do wykrycia.
- **Zmiana:** zabiłem zawieszony przebieg (log: `results/series13/log_het_hung_run1.txt`). Dwie brakujące prawdy
  (HET, NONE i PARTIAL, SMALL, 2×) policzyłem pojedynczym procesem przez tę samą funkcję z cache
  (`run_series13._htruth_job`, ten sam kod i te same ziarna; log: `log_het_truth_single.txt`). Potem etap `het` wznowiono
  z cache. Liczby są identyczne z tym, co dałby nieprzerwany przebieg (ziarna wyznacza etykieta zadania, nie kolejność).
- **Skutek:** opóźnienie ok. 3 h, bez wpływu na wyniki.

## I3 — kontrola NULL-SHUF jest nieodpowiednia dla H11 (błąd projektu rejestracji R17 A3)

- **Co:** H11 sprawdza związek słownictwa z sekcją. Tasowanie słów w obrębie wiersza nie przenosi słów między sekcjami,
  więc **zachowuje** dokładnie ten związek, który H11 mierzy. W kalibracji na podziale bifoliów H11 jest „istotny” w
  1000 z 1000 ziaren NULL-SHUF. To skutek konstrukcji kontroli, nie dowód błędu testu. W seriach 1–12 H11 miał kontrolę
  właściwą dla tego pytania: permutację etykiet sekcji (status DIAGNOSTYCZNA).
- **Kiedy wykryty:** po etapie `calibrate`, przy przeglądzie wyników.
- **Zmiana:** żadna. Reguła zapisana w R17 daje dla wiersza S13-A-H11 etykietę NIESKALIBROWANY i ta etykieta zostaje.
  Wniosek w tabeli i w CONCLUSIONS_S13 mówi wprost, że ta etykieta nie świadczy o kalibracji H11, bo kontrola z
  definicji nie usuwa badanego związku. Kontrola BANANA dla H11: 10/916 przy α = 0,01 (84 ziarna bez wyniku), siła
  ZWALIDOWANA. Właściwa kontrola (permutacja sekcji na podziale bifoliów) jest wpisana jako otwarta.

## I4 — kolejność pushu rejestracji (ujawnienie, nie błąd kodu)

Rejestracja R17 (`7ac59d6`) i kod (`7860c2b`) zostały zacommitowane lokalnie przed obliczeniami, ale na GitHub trafiły
dopiero razem z commitem `c07c5a2`. Właściciel wypchnął je ok. 13:45 UTC 8 XII, po sugestii trzeciego recenzenta. Przed
tym pushem policzone były już etapy `regress`, `splits`, `test`, `folds`, `leakage`, `order`, `rr` i `calibrate`
(zakończony 12:52 UTC). Zewnętrznym dowodem, że rejestracja była pierwsza, ten push jest więc tylko dla etapów `het`
(zakończony 17:59 UTC) i `prodcal`. Dla pozostałych dowodem jest wyłącznie lokalna historia gita (daty commitów można
ustawić dowolnie). W poprzedniej wiadomości do właściciela napisałem błędnie, że kalibracja części A będzie po pushu;
sprostowałem to, gdy tylko zauważyłem pomyłkę.

## I5 — restarty kontenera w etapie `prodcal` (środowisko, bez wpływu na wyniki)

Etap `prodcal` przerwały dwa restarty kontenera (ok. 00:16 i 00:42 UTC 9 XII). Wznowiono go z pamięci podręcznej
(fragmenty po 25 ziaren; log pierwszych przebiegów: `results/series13/log_prodcal_run1.txt`). Każdy fragment ma ziarna
wyznaczone etykietą, więc wynik jest identyczny z nieprzerwanym przebiegiem. Pełne odtworzenie z cache jest bajtowo
identyczne (`results/series13/reproduction_check.json`).

## I6 — poprawka sformułowań w raporcie po pierwszym wygenerowaniu (bez zmiany etykiet)

Po pierwszym przebiegu etapu `report` dodałem dwie rzeczy (commit po raporcie, przed ostatecznym wygenerowaniem).
W wierszach S13-A rubryka „estymata” pokazuje teraz efekt na podziale 1912 z `regression.json`. Wiersz S13-A-H11 dostał
uwagę o nieodpowiedniej kontroli (I3). Etykiety i liczby się nie zmieniły.
