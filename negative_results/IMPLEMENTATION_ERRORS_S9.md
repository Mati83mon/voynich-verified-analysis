# Błędy implementacji i zdarzenia serii 9 (rejestracja R13)

Wszystkie zdarzenia, także te bez wpływu na wyniki. Kolejność chronologiczna (UTC, 4–5 X 2026).

## I1. Błędne liczności materiału w `PLAN_S9.md` (przed obliczeniami) → D1

PLAN_S9 podawał 33 rękopisy łacińskie i 7 medycznych. Sprawdzenie strukturalne przed pierwszym pomiarem: w `lines.tsv`
jest 29 rękopisów łacińskich (wszystkie `included = 1`), 85 662 surowe tokeny = 81 975 słów po normalizacji, `med = 1` —
8. Definicje modeli (reguły) bez zmian; poprawka zapisana jako D1 (`b4df871`).

## I2. Błąd w kodzie testu okresowości wykryty testem jednostkowym (przed obliczeniami) → D2 (viii)

`positions()` brało początek wiersza z pozycji pierwszego tokenu w kolejności sprzed tasowania; po potasowaniu słów
w wierszu dawało to pozycje ujemne. Test `test_shuffle_keeps_line_totals_and_edges` zawiódł; poprawka: początek wiersza
z sum długości wierszy (niezmiennych przy tasowaniu). Żaden wynik nie był liczony starszym kodem.

## I3. Błędne oczekiwanie w teście jednostkowym (test, nie kod)

`test_vigenere_key_restarts_per_paragraph_but_not_for_x` oczekiwał złego fragmentu klucza dla szyfru z kluczem ciągłym
(przesunięcie o 7 liter przy okresie 3 to przesunięcie o 1, nie o 0). Poprawiono oczekiwanie; kod szyfru był poprawny.

## I4. Wolny profil IC (optymalizacja przed obliczeniami)

Pierwsza wersja `ic_profile` liczyła 30 histogramów po pełnym strumieniu (pomiar w konsoli, niezapisany: około 10 razy
wolniej niż obecna). Zastąpiona równoważnym składaniem histogramu pozycji; test zgodności z liczeniem bezpośrednim
(`test_ic_profile_matches_brute_force`) przechodzi. Przed jakimkolwiek obliczeniem planu 1.

## I5. Restart kontenera przerwał Fazę 0.5 (ok. 23:05 UTC)

Proces audytu (według liczby plików cache przed wznowieniem: 26/26 przebiegów m3 i 44/48 przebiegów kalibracji m4) został zabity przy restarcie środowiska. Wznowienie z cache.
Pierwsza próba wznowienia została zatrzymana przez bramkę (niezacommitowany `tools/make_report_s9.py`); po commicie
generatora (sam kod raportu, bez wyników) etap ruszył ponownie. Deterministyczność: dwa przebiegi przeliczone od zera
w osobnym procesie (jeden policzony przed przerwaniem, jeden po) — identyczne pole po polu
(`results/series9/resume_check.json`).

## I6. Błędna uwaga arytmetyczna w D2 (v)

Zapisałem przed kalibracją, że C-ALB-W w ARA (okres 41) i C-ALB-n (okresy „≥ 110”; w rzeczywistości ≥ 55 — HEB, N = 22,
przy parzystym r) są niewykrywalne przy p ≤ 30. Kalibracja wykryła je 19–20/20 (C-ALB-W 20/20 w obu wariantach; C-ALB-5/15
20/20 w wariancie C, w wariancie W C-ALB-15 19/20 w LAT i DEU): przy krótkich wierszach i akapitach kolumna zawiera litery
tylko kilku przesunięć (częściowa okresowość — wyjaśnienie nietestowane osobno).
Uwaga nie była regułą — nie zmieniła decyzji; prognoza oznaczona jako chybiona.

## I7. Etap TEST planu 5 zatrzymany na H11 → D3

Zarejestrowany podział po składkach dał TEST z jednej składki; `h11_section_lexicon.run` zgłosił „fewer than two sections”.
Zgodnie z regułą fail-fast etap się zatrzymał. Przed obejrzeniem wyników TEST zapisałem D3 (H11 nieobliczalna, p = 1 w
rodzinie Holma, wyłączona z licznika replikacji), usunąłem częściowe pliki TEST i uruchomiłem etap ponownie (wyniki H1–H10
deterministyczne).

## I8. Werdykt prognozy o F (generator raportu)

Pierwsza wersja `stage_report` oceniała prognozę „F VMS w zakresie C-MONO, wyraźnie powyżej polialfabetu” tylko po pierwszej
części (dawała „trafna”). Poprawione przed publikacją: obie części (`04c545a`) → „częściowo trafna”.

## I9. Drobne

- Tekst D3 podaje „ok. 23:52 UTC”, commit ma 23:50 UTC (uwaga po obliczeniach w R13).
- Ostrzeżenie numpy „invalid value encountered in scalar subtract” w H2 na podziale po składkach — ten sam NaN
  (`LAT-R/H1a/null_q99`) występuje w wynikach serii 1 (`results/train/H2.json`, `results/test/H2.json`); bez wpływu na
  decyzje.

## I10. Kolejność wierszy w `lm_audit.json` zależała od kolejności ukończenia zadań (wykryte przy przygotowaniu odtworzenia)

`pool_map` zwraca wyniki w kolejności ukończenia; `lm_audit.json` (m3, przebiegi kalibracji, VMS) nie był więc
odtwarzalny bajt w bajt, a etapy planów sprawdzają, czy ten plik nie ma niezacommitowanych zmian — ponowne uruchomienie
`--all` mogło zostać zablokowane. Poprawka (`_run` sortuje po etykiecie), plik wygenerowany ponownie z cache: zawartość
identyczna z poprzednią po uporządkowaniu (sprawdzone porównaniem), zmieniła się tylko kolejność. Decyzje bez zmian.

## I11. Plik `quire/train/summary.json` zapisany kodem sprzed D3 (wykryte przez test odtworzenia jednym poleceniem)

Etap TRAIN planu 5 został policzony przed dodaniem pola `not_computable` (D3). Ponowne uruchomienie `tools/reproduce_series9.sh`
zapisało ten plik z nowym, pustym polem (`"not_computable": {}`), więc etap TEST odmówił pracy (plik TRAIN „ma
niezacommitowane zmiany”). Pozostałe pliki TRAIN (H1–H12, corpora) zostały odtworzone bajt w bajt. Zacommitowano plik
w wersji z nowym polem (żadna liczba się nie zmieniła) i powtórzono odtworzenie.
