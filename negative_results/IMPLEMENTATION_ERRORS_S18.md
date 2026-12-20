# Błędy implementacji, projektu i zdarzenia — seria 18

Każdy wpis mówi, czy przegląd własny przed rejestracją (`docs/s18_proposal/SELF_REVIEW.md`) mógł błąd złapać.

## I1 — kandydat lag3 nieokreślony dla M4 (złapane przed rejestracją)

- **Co:** pierwszy przebieg pilotu zatrzymał się błędem. MI wewnątrz tokenu na odstępie 3 nie ma par dla M4 z jedną
  liczbą na literę (tokeny ≤ 2 jednostki).
- **Zmiana:** kandydat odrzucony przed jakimkolwiek porównaniem.
- **Przegląd własny:** mógł złapać przed pilotem. Długość tokenów M4 LETTER była znana z serii 16, a każda cecha
  profilu musi być określona dla każdej rodziny.

## I2 — kandydaci fin i ini zależni od klucza (złapane przed rejestracją)

- **Co:** entropie jednostek na początku i końcu słowa zmieniają się z losowym kluczem tak bardzo, że zakresy replik R1
  i R2 obejmowały wszystkie cele TRANS (wynik pilotu 1,0).
- **Zmiana:** dodany kandydat lag2, niezależny od klucza dla szyfrów mieszających kolejność liter. Drugi przebieg
  pilotu na nowych ziarnach. Pierwszy przebieg zachowany (`pilot_run1.json`).
- **Przegląd własny:** mógł złapać rozumowaniem, bo szerokie zakresy replik R2 były widoczne w serii 17. Pilot
  zadziałał tak, jak powinien: złapał to przed rejestracją.

## I3 — opis reguły S3 w rejestracji niezgodny z kodem (złapane przed rejestracją)

- **Co:** szkic R22 mówił „limit D2 jak w M7”. M7 przy przekroczeniu limitu bierze kopię bez zmian, a kod S3 robi kopię
  z jedną podmianą glifu.
- **Zmiana:** opis w R22 §3 poprawiony przed commitem rejestracji. Kod bez zmian.
- **Przegląd własny:** złapał przy porównaniu tekstu rejestracji z kodem.

## I4 — błędy w testach (złapane przed commitem kodu)

- **Co:**
  - test autokey używał litery „v”, której nie ma w alfabecie łacińskim projektu;
  - test pustych słów S3 liczył słowa kodu po prefiksie. Syntetyczne „słowa kodu” bez glifów EVA nie zmieniają się
    operacją podmiany, więc kopie wyglądały jak słowa kodu.
- **Zmiana:** test autokey na słowach z alfabetu; test S3 liczy wywołania funkcji kodu.
- **Przegląd własny:** nie dotyczy (błędy testów, złapane uruchomieniem testów).

## I5 — nowe rodziny zepsuły kalibrację (najważniejszy błąd projektu serii 18)

- **Co:** X1 wygrywa 7/25 celów Vigenère'a, a więcej rodzin to mniejsze przewagi. Obie kalibracje nie przeszły.
  Kontrfakt post hoc (ES18-2): bez nowych rodzin kalibracja przeszłaby.
- **Przegląd własny:** S11 nazwał ryzyko, ale go nie zmierzył („pilot tego nie mierzy”). **Mógł złapać:** mini-turniej
  w pilocie (repliki nowych rodzin i rodzin odniesienia + widziane typy C2) pokazałby pomyłkę VIG → X1. Na przyszłość:
  każda nowa rodzina przechodzi przed rejestracją mini-kalibrację wobec wszystkich jawnych typów C2.

## I6 — źle przypisany kierunek F18 we wnioskach (złapane przed commitem wniosków)

- **Co:** w szkicu wniosków napisałem, że F18 VMS leży poniżej zakresu u M5 i M6. Wpis o M5 pochodził z profilu W18 (inna
  wybrana konfiguracja). W H18 poniżej jest tylko M6, a powyżej u 12 rodzin.
- **Zmiana:** poprawione przy pisaniu `tools/s18_check_conclusions.py` (SELF_REVIEW S13), przed commitem.
- **Przegląd własny:** S13 zadziałał. To ten sam typ błędu co I4 w serii 17 (liczba z pamięci zamiast z pliku).

## Zdarzenie — restart procesu sesji w trakcie etapu `reps`

Proces roboczy sesji został zrestartowany po 299 z 486 konfiguracji. Procesy liczące działały dalej, a pliki cache są
zapisywane atomowo (plik tymczasowy, potem zmiana nazwy). Wynik bez zmian. Pełna reprodukcja w czystym klonie
(`reproduction_check.json`) dała pliki identyczne bajtowo.
