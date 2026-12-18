# Błędy implementacji, projektu i zdarzenia — seria 15

Publikowane w całości, jak w seriach 8–14.

## I1 — przerwa sesji między rejestracją a kodem (zdarzenie)

- **Co:** rejestracja R19 i część kodu powstały 11 XII; rejestrację zacommitowano (83cffd3), a kod (trzy pliki) został
  niezacommitowany, bo sesja się urwała. Prace wznowiono 18 XII: przejrzałem kod, dopisałem testy, generator raportu i
  skrypt odtworzenia, zacommitowałem kod (c3db195) i dopiero potem uruchomiłem pierwszy etap. Między 11 a 18 XII nie było
  żadnych obliczeń serii 15 (katalog `results/series15/` nie istniał).
- **Skutek:** brak wpływu na wyniki; bramka rejestracja → kod zachowana.

## I2 — błędna liczba w opisie commitu etapu qc (poprawione przed pushem)

- **Co:** opis commitu etapu `qc` podawał 97 stron z `plant` = 0; `qc.json` mówi 98. Poprawiłem opis (`git commit --amend`)
  przed jakimkolwiek pushem, przed etapem V-CHECK. Plik wyników nie był zmieniany.

## I3 — oceny jakości i V-CHECK wykonał autor analizy (ograniczenie zapisane w rejestracji)

- Oceny `text`/`plant`/`edge`/`multi` i 40 wyborów V-CHECK wykonał model językowy prowadzący analizę, z plansz, przed
  jakąkolwiek statystyką związku (QC) i bez otwierania klucza (V-CHECK; skrót klucza zacommitowany przed ocenami, klucz
  po ocenach). Nie jest to ocena niezależna, a w V-CHECK oceniający znał hipotezę. Przypadki graniczne `text` są
  wypisane w `data/s15_qc/qc_labels.json` (`notes`).

## I4 — kontrola K2 niezaliczona (projekt zera)

- **Co:** pod zerem N-CS tekst generatora samokopiowania daje dla S-A 20/1000 alarmów (CP [0,012; 0,031]). Zero N-CS
  zostało zaprojektowane, żeby zachować strukturę składek i kolejności, ale nie wystarcza dla tekstu pisanego regułami w
  kolejności folio. Post hoc (ES15-1) hipoteza globalnego dryfu nie potwierdziła się; przyczyna pozostaje nieustalona.
- **Zmiana:** żadna. Reguła R19 §8 daje NIEROZSTRZYGNIĘTE i ta decyzja zostaje.

## I5 — K-SS bez autokorelacji kolejności (ograniczenie wyniku kontroli)

- Oszacowane φ = −0,020, więc syntetyczne obrazy K-SS mają strukturę składek, ale praktycznie nie mają zależności od
  kolejności stron. Zaliczenie K-SS nie dowodzi odporności procedury na wspólną autokorelację kolejności obrazu i tekstu.

## I6 — obrazy nie są w repozytorium

- 119 obrazów IIIF (1024 px) leży w `data/illustrations_cache/` (poza gitem); skróty SHA-256 każdego pliku są w
  `results/series15/images/images.json`. Odtworzenie pobiera je ponownie. Zmiana obrazów po stronie Beinecke zmieni skróty
  i zostanie wykryta przy porównaniu.
