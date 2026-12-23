# Błędy i zdarzenia — seria 20

Każdy wpis mówi, czy przegląd własny przed rejestracją (`docs/s20_proposal/SELF_REVIEW.md`) mógł błąd złapać.

## I1 — przypadkowe uruchomienie etapu `check` w tle

- **Co:** polecenie powłoki łączące commit kodu, testy, etap `check` i start etapu `reps` zostało w całości wysłane w
  tło (znak `&` na końcu łańcucha). Etap `check` wystartował równolegle; zatrzymałem go, usunąłem jego niepełne
  wyniki i uruchomiłem `check` ponownie, osobno. Z przerwanego przebiegu nic nie trafiło do repozytorium.
- **Przegląd własny:** nie dotyczy (błąd obsługi). Od tej pory etapy w tle uruchamiam osobnym skryptem
  (`ensure.sh` poza repozytorium), który sprawdza, czy etap już działa lub się skończył.

## I2 — spowolnienie i restarty środowiska w etapie `reps`

- **Co:** po restarcie środowiska maszyna liczyła ok. 3–4 razy wolniej niż w serii 19 (42 558 s CPU wobec
  przewidywanych ok. 19 000 s). Etap `reps` uruchamiałem ponownie trzy razy po restartach środowiska; pliki cache są
  zapisywane atomowo, więc gotowe konfiguracje nie były liczone drugi raz. Na czas etapów serii 20 nieskomitowany moduł
  serii 21 był przeniesiony poza katalog kodu, żeby bramka (czyste katalogi kodu) przepuszczała.
- **Przegląd własny:** S5 szacował ok. 3 h; szacunek nie uwzględniał zmiany maszyny. Wynik bez zmian (odtworzenie w
  czystym klonie, `reproduction_check.json`).

## I3 — błędny test syntetyczny F19 (złapane przed commitem kodu)

- **Co:** pierwszy test F19 używał liter o równych częstościach. Wtedy klucze pozycyjne tylko permutują rozkład
  jednostajny i F19 nie ma czego wykryć. Poprawka: litery o skośnych częstościach.
- **Przegląd własny:** nie dotyczy (błąd testu, złapany uruchomieniem).
