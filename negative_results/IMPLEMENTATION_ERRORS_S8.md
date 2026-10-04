# Błędy implementacji i zdarzenia serii 8 (rejestracja R12)

Każdy wpis: co się stało, kiedy wykryte (przed / po obliczeniu, którego dotyczy) i czy wpłynęło na liczby.

### I1 — przerwanie obliczeń kalibracji przez limit sesji (bez wpływu na liczby)

Etap `calibrate` wystartował o 14:23 UTC (HEAD `13b8955`); ok. 15:15 UTC środowisko zostało przerwane (limit sesji
użytkownika, reset 15:50 UTC). W cache były 32 z 110 przebiegów (zapisy atomowe: plik tymczasowy → zmiana nazwy; żadnych
plików `.tmp` po przerwaniu). Wznowione o 16:26 UTC (HEAD `a89cd6a`; między tymi commitami zmieniły się tylko
`tools/make_report_s8.py` i `DATA_PROVENANCE.md`, bez kodu obliczeń) — runner pominął przebiegi z cache. Wszystkie ziarna
wynikają z etykiet przebiegów, więc wynik nie zależy od podziału na dwie części; ES8-1 przeliczył przebieg
`R12|A|cal-K4|DEU|1` od zera i dostał ten sam CER_TEST (0,809). `manifest.json` zawiera czas i HEAD tylko drugiej części;
opisuje to pole `notes` (dopisane ręcznie po obliczeniach).

### I2 — przeszukiwanie H-K2 zbyt wolne dla krótkich cribów (odchylenie D9; bez wpływu na liczby)

Rekurencyjny branch-and-bound z łączeniem słowników potrzebował ≈ 0,05 s na statystykę dla list hebrajskich (≈ 80 000
statystyk na listę w kalibracji). Wykryte w pierwszym przebiegu etapu `cribs` (start 18:23 UTC; kalibracja H-K2 od 18:27),
gdy HEB-S liczył się już ok. 20 min (start najwcześniej 18:34:28), a HEB-M ok. 17 min (start najwcześniej 18:37:58); procesy
robocze miały wtedy 27 min czasu CPU, bo liczyły też wcześniejsze listy — w R12 D9 omyłkowo „27 min liczenia HEB-S i HEB-M”.
Przed jakimkolwiek wynikiem H-K2 na VMS; etap przerwany ręcznie. Log pierwszego przebiegu nie został zachowany (nadpisany
przez drugi). Zastąpione równoważnym przeszukiwaniem maksymalnej kliki z bitsetami (`CliqueIndex`; pomiar na jednej
replice HEB-S, 999 derangementów, jeden proces: 1,3 s; w przebiegu rejestrowanym na 2 procesach 1,8–3,6 s na replikę,
wcześniej ≈ 50 s) — ta sama statystyka, te same derangementy i ziarna. Test
równoważności na losowych instancjach; ponowne przeliczenie kalibracji LAT-M dało wyniki identyczne z zapisanymi starą
implementacją (wszystkie M i p; potwierdzone też przez niezależną weryfikację). H-K1 przeliczone w drugim przebiegu
deterministycznie (S1 0,188 / 0,156 — te same wartości widziałem w logu pierwszego przebiegu, który nie zachował się).

### I3 — test dymny kalibracji H-K2 przed obliczeniem rejestrowanym (odchylenie D2)

`calibrate_list("LAT-S", n_rep=2, n_null=200)` uruchomione przy sprawdzaniu szybkości (repliki 1–2, dane syntetyczne,
nie VMS). Wynik rejestrowany policzony od nowa (999 derangementów, D1); zgodny co do wykryć (P1 20/20, N1 0/20).

### I4 — niedostępność klasyfikatora bezpieczeństwa powłoki (bez wpływu na liczby)

Między ok. 14:30 a 15:15 UTC commity były odrzucane przez niedostępny klasyfikator narzędzia powłoki; obliczenia w tle
trwały. Generator raportu (`tools/make_report_s8.py`) został zacommitowany dopiero o 16:26 UTC, przed wznowieniem
kalibracji; nie jest kodem obliczeniowym.

### I5 — błąd opisu w R12 §1 (bez wpływu na liczby)

R12 §1 podaje „TRAIN ZL3b 19 136 tokenów (przed usunięciem `UNK`)”. Poprawnie: 19 136 tokenów **po** usunięciu 126
tokenów nieczytelnych (19 262 z nimi); szyfrogramy kalibracyjne obcinano do 19 136 / 15 690, więc długości są zgodne z
faktycznym wejściem VMS. Sprostowanie w uwagach po obliczeniach w R12.

### I6 — sformułowanie w `tools/make_report_s8.py` (poprawione przed publikacją)

Pierwsza wersja raportu wstawiała nazwy przebiegów zerowych z pionową kreską (`SCR-K5|1`) do tabeli Markdown (psuło
kolumny) i notę H-K3 po angielsku z `cribs.json`. Poprawione w generatorze; liczby bez zmian.
