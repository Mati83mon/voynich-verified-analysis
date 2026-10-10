# Błędy implementacji i zdarzenia serii 10 (rejestracja R14)

Wszystkie zdarzenia, także bez wpływu na wyniki. Kolejność chronologiczna (UTC, 10 X 2026).

## I1. Pierwsza próba serii przerwana limitem sesji (przed rejestracją)

Pierwsze podejście do zadania napisało szkic R14 i transkrypcji karty (bez kodu i obliczeń), po czym zostało przerwane
limitem sesji (ok. 17:00). Po wznowieniu (20:04) szkic przeczytałem w całości, poprawiłem odczyt karty (2 homofony,
samogłoski 3; słowa warstwy D: `quando`, `perfecto` zamiast `con`, `presso`) i dopisałem do R14 §0 ujawnienie pomiarów
wykonanych przed rejestracją (m.in. E2 VMS TEST ZL3b = 1289 przy ziarnie 1).

## I2. Brak dostępu do oficjalnego obrazu ONB

Pobranie strony przeglądarki i manifestu IIIF ONB z sesji nie powiodło się (błąd klienta). Transkrypcja oparta wyłącznie
na zrzucie ekranu z telefonu (1080 × 2340 px). Zapisane w R14 §0 i w transkrypcji.

## I3. Błędne oczekiwanie w teście jednostkowym (test, nie kod)

Test warstw szyfrowania używał słów `questo`, `conto`, `terra`, które są w nomenklatorze (najczęstsze słowa), więc kodowały
się całym kodem F. Poprawka: słowa testowe wybierane spoza nomenklatora i warstwy D. Kod generatora bez zmian.

## I4. Test strukturalny porównywał klucz sam ze sobą

Pierwsza wersja testu kontroli DIPL-15-R porównywała długości kodów nomenklatora tego samego klucza (zawsze prawda).
Zastąpiona sprawdzeniem, że w DIPL-15-R kody par V+C nie mają wspólnej bazy spółgłoski. Przed obliczeniami.

## I5. K4 bitowo niespełnione → odchylenie D2

Cechy VMS TEST przeliczone w serii 10 różnią się od `results/series7/ppc.json` w ostatnim bicie (≤ 5,6·10⁻¹⁷). Sprawdzenie
przed rejestracją używało tolerancji 10⁻¹², a R14 §5 zapisało „identyczne”. Pierwszy przebieg etapu kalibracji (kod
`7f2994e`) policzył K4 bitowo i zapisał `passes = false` (plik zachowany jako `calibration_k4_bitwise_7f2994e.json`).
D2 (tolerancja 10⁻¹²) zacommitowane o 20:16:58 — po wyniku K4 (20:16:04), przed wynikami K1–K3 (21:07). Etap ponowiony
z cache kodem `3e66d12`.

## I6. Niedeterminizm ostatniego bitu cech

Dwa przeliczenia cech VMS TEST IT2a dały różnicę względem serii 7 1,4·10⁻¹⁷ i 2,8·10⁻¹⁷ (prawdopodobnie kolejność sumowania
zależna od wyrównania pamięci w numpy — nie badane). Bez wpływu na decyzje; wartości cech VMS w `vms.json` mogą się różnić
w ostatnim bicie przy ponownym uruchomieniu (cechy próbek DIPL-15 są czytane z cache).

## I7. Tabele raportu łamane przez `|` w kluczach konfiguracji

Klucze `LAT|H21-…` rozbijały tabele Markdown w SUMMARY_S10; generator zamienia `|` między znakami na „ · ”
(`0a4b1e9`). Bez wpływu na liczby.

## I8. Przyczyna I6: losowe haszowanie napisów w Pythonie (wykryte przy przygotowaniu odtworzenia)

Różnice ostatniego bitu dotyczą tylko F9 i F10 (`methods.ppc._jsd` sumuje po zbiorze glifów, a kolejność iteracji zbioru
napisów zależy od losowego ziarna haszowania procesu). Skutek dla odtwarzalności: `calibration.json` (pole `max_abs_diff`
K4) i cechy VMS w `vms.json` nie były bajtowo stałe między uruchomieniami, więc `--all` mógł zatrzymać się na kontroli
„zacommitowanej kalibracji”. Poprawka (`analysis/run_series10.py`): runner uruchamia się ze stałym `PYTHONHASHSEED=0`
(ponowne wywołanie procesu). Kodu cech serii 7 nie zmieniałem. Etapy ponowiono z cache; decyzje i liczby cech odtworzonych
bez zmian (różnice ≤ 5,6·10⁻¹⁷ w F9/F10 VMS). Cechy próbek DIPL-15 w cache policzono przy losowych ziarnach haszowania —
zimne przeliczenie może różnić się od nich w ostatnim bicie F9/F10.

## I9. Kolejność kluczy w `calibration.json` zależała od kolejności ukończenia zadań (wykryte testem odtworzenia)

Pierwszy test `tools/reproduce_series10.sh` zatrzymał się na kontroli zacommitowanej kalibracji: `calibration.json` różnił
się wyłącznie kolejnością pseudo-VMS (słownik budowany w kolejności ukończenia zadań w puli procesów). Poprawka: wyniki
puli sortowane po etykiecie; plik wygenerowany ponownie z cache (zawartość bez zmian), test odtworzenia powtórzony.
