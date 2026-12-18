# Błędy implementacji, projektu i zdarzenia — seria 16

Publikowane w całości. Od tej serii każdy wpis mówi też, czy przegląd własny przed rejestracją
(`docs/s16_proposal/SELF_REVIEW.md`) mógł błąd złapać.

## I1 — sylabizacja „qu” (złapane przed kodem, D1)

- **Co:** dosłowna reguła rejestracji dzieliła *quoque* na *quoq|ue*.
- **Kiedy:** test jednostkowy przed commitem kodu.
- **Zmiana:** odstępstwo D1 (dwuznak *qu* = jedna spółgłoska), zacommitowane przed kodem.
- **Skutek:** brak (żaden etap nie był uruchomiony).

## I2 — wykładniczy wzrost tokenów w M7 (samokopiowanie), D2

- **Co:** reguła IV dokleja do tokenu inny token, a wydłużone tokeny są dalej kopiowane. Średnia długość tokenu w
  replikach wynosiła 55–136 znaków (maksimum 29 088). Cechy F15/F16 (Levenshtein) przestały się liczyć w rozsądnym
  czasie: dwie konfiguracje liczyły się ponad 40 minut.
- **Kiedy:** w etapie `reps`, po 7 z 24 konfiguracji M7, przed celami kalibracji i przed jakąkolwiek cechą VMS.
- **Zmiana:** D2 — wynik modyfikacji dłuższy niż najdłuższy token VMS TRAIN (13 jednostek) jest odrzucany. Repliki M7
  policzone od nowa; pozostałe 302 konfiguracje bez zmian (kod innych rodzin się nie zmienił, co potwierdza odtworzenie).
- **Czy przegląd własny mógł to złapać:** tak. Seria 7 opisała ten dryf w `NEGATIVE_RESULTS_S7.md` (średnia długość
  tokenu 11–302 glifów). Nie przeniosłem tej wiedzy do przeglądu własnego, a prototyp M7 objął jedną próbkę przy
  p0 = 0,2. To mój błąd przeglądu.
- **Skutek:** M7 nie jest już generatorem D6 serii 7. Wynik serii 7 dla D6 (1/16) był zdominowany przez ten dryf, co
  seria 7 już zapisała.

## I3 — prototyp przed rejestracją był za wąski

- **Co:** prototyp sprawdzał tylko czas i liczbę tokenów na 14 konfiguracjach, po jednej próbce. Nie wykrył I2 ani
  zmienności czasu między próbkami.
- **Lekcja:** prototyp każdej rodziny przed rejestracją powinien mieć kilka próbek na skrajnych parametrach siatki i
  kontrolę długości tokenów. Nie wymaga to liczenia cech VMS.

## I4 — próg adekwatności nieskalibrowany przed rejestracją (błąd projektu)

- **Co:** przegląd własny (P11) wskazał, że repliki mają jeden tekst jawny na język, a cele C1 tekst odłożony. Nie
  oszacowałem jednak, jak bardzo to obniży adekwatność prawdziwej rodziny. W C1 48/110 celów (H) ma adekwatność
  prawdziwej rodziny poniżej progu 12/14, więc kalibracja nie przeszła.
- **Czy przegląd własny mógł to złapać:** tak. Mały pilot C1 (np. jedna rodzina, kilka konfiguracji, bez VMS) przed
  rejestracją pokazałby problem i pozwolił zarejestrować repliki z wieloma tekstami jawnymi albo inny próg.
- **Zmiana:** żadna. Decyzja zgodnie z R20 §7 = NIEROZSTRZYGNIĘTE.

## I5 — kolejność etapów a plik manifestu (zdarzenie, bez skutków)

- Etapy `reps` i `targets` zapisują ten sam `manifest.json` (odczyt na starcie, zapis na końcu). Uruchomienie ich
  równolegle nadpisałoby wpis wcześniejszego etapu, więc uruchamiałem je po kolei.

## I6 — niedeterministyczny `reps.json` blokował skrypt odtworzenia

- **Co:** `reps.json` zawierał sumaryczny czas liczenia. W świeżym klonie plik się zmieniał, a etap `calibrate` (wymaga
  zacommitowanego, niezmienionego `reps.json`) przerwał odtworzenie.
- **Zmiana (commit 60b6103):** czasy tylko w logu. `reps` uruchomiony ponownie z cache (bez przeliczeń) i zacommitowany;
  odtworzenie w świeżym klonie przeszło (`results/series16/reproduction_check.json`). Liczby bez zmian.
- **Czy przegląd własny mógł to złapać:** tak — test „zawartość wyników jest deterministyczna” przed pierwszym etapem.
