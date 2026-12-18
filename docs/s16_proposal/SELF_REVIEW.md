# Przegląd własny projektu turnieju (przed rejestracją R20, 2026-12-18)

Ten przegląd zrobiłem sam, przed rejestracją. Nie czekałem na zewnętrzną recenzję. Lekcje z serii 14–15:
- dane wejściowe sprawdzać, a nie ufać nazwie pola (ES14-1);
- policzyć rozdzielczość kontroli, zanim się ją zarejestruje (I1 S14);
- moc liczyć dla realistycznych wariantów sygnału, a nie tylko dla najczystszego (K3 S15);
- zera zachowujące strukturę też trzeba kalibrować (K2 S15).

Niżej są problemy znalezione w `TOURNAMENT_DRAFT.md` i to, co zmieniam w R20.

| nr | problem w projekcie | dlaczego to błąd | zmiana w R20 |
|---|---|---|---|
| P1 | wynik rodziny = liczba cech w przedziale 95% replik | rodzina o dużej zmienności między replikami „odtwarza” więcej cech, bo ma szersze przedziały; kryterium nagradza rozrzut | ranking przez wielowymiarową gęstość (Gauss z kowariancją Ledoita–Wolfa na cechach standaryzowanych); większy rozrzut obniża gęstość w każdym punkcie; liczba cech zostaje jako opis i kryterium adekwatności |
| P2 | brak bezwzględnej oceny dopasowania przy rankingu | najlepsza z kiepskich rodzin wygrałaby | adekwatność: ≥ 12/14 cech głównych w zakresie [min; max] 40 replik |
| P3 | F13/F14 (V Craméra sekcja/ręka × słowo) w profilu | mierzą zmianę tematu tekstu jawnego między sekcjami, nie mechanizm; generatory dostają pseudo-sekcje jako bloki ciągłego tekstu, więc każda rodzina przegra na tych cechach z tego samego powodu | profil główny: F1–F12, F15, F16 (14 cech); F13/F14 tylko opisowo; ujawniam, że wyniki serii 7 są znane |
| P4 | C1 = 4 cele na rodzinę, C2 = 3 cele na typ | rozdzielczość: przy 12 celach C2 jeden fałszywy zwycięzca daje górną granicę CP 0,38; to ten sam błąd co K2 w serii 14 | C1: 10 celów na rodzinę (110), C2: 25 na typ (100); progi ≤ 0,05 dla fałszywych zwycięzców; liczone przed rejestracją |
| P5 | cele C1 wybierane bez zwracania z siatki | R4 ma 4 konfiguracje, więc 10 celów bez zwracania nie istnieje | losowanie ze zwracaniem, każdy cel z nowym kluczem i blokiem tekstu |
| P6 | M7 (samokopiowanie) w serii 7 był cięty na wiersze drugi raz, co niszczyło jego regułę początku wiersza | generator tracił mechanizm, który miał być testowany | M6 i M7 tworzą wiersze same; brak ponownego cięcia |
| P7 | M4 z 3 rzędami dziesiętnymi | suma wartości liter słowa arabskiego przekracza 999 | 5 rzędów (do 99 999), zapis ADD 10 znaków, CIPH 45 znaków; wartość poza zakresem → błąd |
| P8 | M3: pula końcówek „osobna”, ale bez warunku rozłączności | kod końcówki mógłby być identyczny z kodem rdzenia | pula końcówek losowana z wykluczeniem kodów rdzeni |
| P9 | R2/R3 w serii 7 zapisane symbolami PUA, nie jednostkami VMS | cechy glifowe (F3, F4) liczone na innym alfabecie niż pozostałe rodziny; warstwa L dokleja glify VMS do PUA | wszystkie rodziny piszą ciągami Σ z jednostek VMS TRAIN |
| P10 | brak jawnego sprawdzenia, że teksty jawne mieszczą się w alfabetach i tabelach wartości | litera spoza tabeli abdżad zatrzymałaby etap w połowie | `normalise_check` przed etapem `reps` (sprawdzone w prototypie: wszystkie litery w alfabetach, abdżad pokrywa wszystkie litery ARA) |
| P11 | ograniczenie, którego nie usunę: repliki mają jeden tekst jawny na język (LAT 23 567 słów), więc ich rozrzut nie obejmuje zmienności tekstu jawnego | prawdziwa rodzina z innym tekstem jawnym może wypaść poza zakres replik | C1 używa odłożonych tekstów (LAT-D itd.), więc mierzy dokładnie ten efekt; jeśli C1 nie przejdzie, decyzja = NIEROZSTRZYGNIĘTE |
| P12 | ograniczenie: cele C1 dla M6/M7 i R4 pochodzą z konfiguracji z siatki | identyfikacja w siatce jest łatwiejsza niż poza nią | zapisane jako ograniczenie; dla rodzin z językiem tekst jawny celu jest spoza replik |
| P13 | koszt | 326 konfiguracji × 50 próbek ≈ 16 300 próbek; prototyp: generacja 0,1–1,8 s, cechy ok. 0,8 s | ok. 3–4 h na 2 rdzeniach, cache na konfigurację |

Prototyp przed rejestracją (ujawniony w R20 §0): kod generatorów `methods/s16_mechanisms.py` napisałem i uruchomiłem na
14 konfiguracjach, 3 parach C1 i 4 typach C2. Mierzyłem tylko czas, liczby tokenów i wierszy oraz obejrzałem po 4–6
tokenów. **Nie liczyłem cech F1–F16 żadnej próbki ani VMS na podziale po bifoliach.**
