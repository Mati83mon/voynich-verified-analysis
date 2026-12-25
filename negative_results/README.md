# negative_results/ — wyniki negatywne i błędy implementacji (od serii 7)

| plik | zawartość |
|---|---|
| `NEGATIVE_RESULTS_S7.md` | wszystkie wyniki negatywne serii 7: brak wyniku „solve-like”, pary niezaliczone w kalibracji, podatność miary G, niestabilne klasy, brak zwycięskiego mechanizmu, ograniczenia modułu ilustracji |
| `NEGATIVE_RESULTS_S8.md` | wyniki negatywne serii 8: dekoder szyfru rozwlekłego bez dopasowania na VMS, VMS poza obszarem kalibracji, DEU i HEB niezaliczone, H-K1 odrzucona, H-K2 0/20, prognozy chybione |
| `IMPLEMENTATION_ERRORS_S8.md` | zdarzenia i błędy serii 8 (I1: przerwanie przez limit sesji i wznowienie z cache; I2: wolne przeszukiwanie H-K2 → D9; I3–I6) |
| `IMPLEMENTATION_ERRORS_S7.md` | błędy implementacji serii 7 (E1: normalizacja Unicode tytułów Wellcome; E2: HEAD w manifeście) — kiedy wykryte i czy wpłynęły na liczby |
| `NEGATIVE_RESULTS_S12.md` | wyniki negatywne serii 12 (NS12-1…9): N niezwalidowane w HET/MASK, kryterium C nieskalibrowane, reset VMS nieskalibrowany i nieunikatowy, H1a/H8b nierozstrzygnięte przy budżecie produkcyjnym, P5a i kontrast D (HEB) nieskalibrowane, przewidywania 4/7 chybione |
| `IMPLEMENTATION_ERRORS_S12.md` | błędy serii 12: I1 scenariusz RR = 2,0 niewykonalny (D2), I2 restarty kontenera, I3 błędy generatora raportu przed commitem, I4 podział TRAIN/TEST rozdziela strony 46 z 99 kart |
| `NEGATIVE_RESULTS_S13.md` | wyniki negatywne serii 13 (NS13-1…8): test kolejności bifoliów bez mocy, przyczyna niepowodzenia N (efekty pozycyjne, folio), H4 i P5a nieskalibrowane, pokrycie RR częściowe, H11 bez właściwej kontroli, przewidywania 3/8 chybione |
| `IMPLEMENTATION_ERRORS_S13.md` | zdarzenia i błędy serii 13: I1 próbnik bloków, I2 brak pamięci w puli, I3 kontrola NULL-SHUF nieodpowiednia dla H11, I4 kolejność pushu rejestracji, I5 restarty, I6 poprawka sformułowań raportu |
| `NEGATIVE_RESULTS_S14.md` | wyniki negatywne serii 14 (NS14-1…7; errata 2026-12-11: obraz strony zamiast wycinka rośliny): związek rysunku rośliny z tekstem niewykryty (decyzja główna nierozstrzygnięta przez K2), brak powtarzanej „nazwy”, pierwsze słowa akapitów bez związku, K2 na 200 ziarnach bez siły, słaby trend otwarty, przewidywania 4/5 chybione |
| `IMPLEMENTATION_ERRORS_S14.md` | zdarzenia i błędy serii 14: I1 rozdzielczość K2 (D1), I2 przerwanie k2ext limitem czasu, I3 próbne przebiegi przed commitem kodu, I4 ograniczenie konstrukcji K3, I5 poprawki generatora raportu, I6 „wycinek rośliny” był całą stroną (po przeglądzie) |
| `NEGATIVE_RESULTS_S15.md` | wyniki negatywne serii 15 (NS15-1…7): brak zgodności rysunku rośliny bez pisma z tekstem (decyzja nierozstrzygnięta przez K2), trend serii 14 nie dotyczy rośliny, K2 niezaliczona przy 1000 ziaren, niska moc poza czystym sygnałem, pierwsze słowa bez związku, K-SS bez autokorelacji, przewidywania 3/6 chybione |
| `IMPLEMENTATION_ERRORS_S15.md` | zdarzenia i ograniczenia serii 15: I1 przerwa sesji między rejestracją a kodem, I2 poprawiony opis commitu, I3 oceny QC i V-CHECK wykonane przez autora analizy, I4 K2 niezaliczona, I5 K-SS bez autokorelacji kolejności, I6 obrazy poza repozytorium |
| `NEGATIVE_RESULTS_S16.md` | wyniki negatywne serii 16 (NS16-1…6): kalibracja turnieju niezaliczona, adekwatność nie odróżnia mechanizmu od tekstu jawnego, żadna z 11 rodzin nie odtwarza profilu VMS, Vigenère mylony z homofonią, cechy VMS poza zakresem replik, przewidywania 5/6 chybione |
| `IMPLEMENTATION_ERRORS_S16.md` | błędy i zdarzenia serii 16: I1 sylabizacja qu (D1), I2 wzrost tokenów w M7 (D2), I3 za wąski prototyp, I4 nieskalibrowany próg adekwatności, I5 manifest, I6 niedeterministyczny reps.json |
| `NEGATIVE_RESULTS_S17.md` | wyniki negatywne serii 17 (NS17-1…6): profil słowny VMS poza wszystkimi 11 rodzinami (W17, kalibracja zaliczona), H17 nierozstrzygnięty (C2 6/100), cechy VMS poza zakresem, F17 VMS wysokie bez szyfru okresowego, samokopiowanie za silne lokalnie, przewidywania 2/6 chybione |
| `IMPLEMENTATION_ERRORS_S17.md` | błędy i zdarzenia serii 17: I1 przeciek tekstu HEB (złapany przed rejestracją), I2 budżet słów Naibbe (D1), I3 przestawienie → homofonia, I4 poprawiona interpretacja F17, I5 zmiany w kodzie serii 16 |
| `NEGATIVE_RESULTS_S18.md` | wyniki negatywne serii 18 (NS18-1…7): obie kalibracje niezaliczone, nowe rodziny zepsuły kalibrację (VIG → X1), żadna rodzina adekwatna na VMS, nowe rodziny gorsze od starych, F16 poza zakresem wszystkich 16 rodzin, dwie pierwsze kandydatki na F18 bezużyteczne, przewidywania 6/6 chybione |
| `IMPLEMENTATION_ERRORS_S18.md` | błędy i zdarzenia serii 18: I1 kandydat lag3 nieokreślony, I2 kandydaci zależni od klucza, I3 opis S3 w rejestracji, I4 błędy testów, I5 nowe rodziny bez mini-kalibracji w pilocie, I6 kierunek F18 we wnioskach (złapany przez S13); restart procesu sesji |
| `NEGATIVE_RESULTS_S19.md` | wyniki negatywne serii 19 (NS19-1…5): profil słowny VMS poza 11 rodzinami (W18, kalibracja zaliczona), kontrfakt ES18-2 niepotwierdzony dla H18, R1 nierozpoznane, wybór konfiguracji zależny od ziaren, przewidywania 3/6 chybione |
| `IMPLEMENTATION_ERRORS_S19.md` | błędy i zdarzenia serii 19: I1 założenie identycznych cech VMS (D1), I2 zbyt optymistyczna szansa zaliczenia, I3 nieużywane importy; restart procesu sesji |
| `NEGATIVE_RESULTS_S20.md` | wyniki negatywne serii 20 (NS20-1…4): profil z efektami wiersza i profil słowny poza 11 rodzinami (obie kalibracje zaliczone), cechy VMS poza zakresem, specjalizacja brzegów słów silniejsza niż w szyfrze pozycyjnym |
| `IMPLEMENTATION_ERRORS_S20.md` | błędy i zdarzenia serii 20: I1 przypadkowy etap check w tle, I2 spowolnienie i restarty środowiska, I3 błędny test syntetyczny F19 |
| `NEGATIVE_RESULTS_S21.md` | wyniki negatywne serii 21 (NS21-1…2): rodziny S4/S5 nie przechodzą mini-kalibracji pilotu (seria zamknięta), lokalne podobieństwo nie jest wąskim gardłem (eksploracja) |
| `IMPLEMENTATION_ERRORS_S21.md` | błędy serii 21: I1 rodziny S4/S5 źle odróżnialne (złapane regułą pilotu), I2 nieużywany kod serii nierejestrowanej |
| `NEGATIVE_RESULTS_S22.md` | wyniki negatywne serii 22 (NS22-1…2): pismo z formami pozycyjnymi nie przechodzi reguły pilotu (seria zamknięta), specjalizacja brzegów osiągalna tylko kosztem pozostałych cech (eksploracja) |
| `IMPLEMENTATION_ERRORS_S22.md` | błędy serii 22: I1 fałszywe „running” przy starcie pilotu, I2 projekt P1 zmieniany przed pilotem ze znajomością F19 VMS (ujawnienie) |
| `NEGATIVE_RESULTS_S23.md` | wyniki negatywne serii 23: długości słów nie z gramatyki glifów, F16/F17/efekty wiersza poza modelami zastępczymi, Δ znikome |
| `IMPLEMENTATION_ERRORS_S23.md` | błędy serii 23: I1 przewidywanie o łańcuchu glifów, I2 wąskie zakresy TRAIN → TEST |
| `NEGATIVE_RESULTS_S24.md` | wyniki negatywne serii 24: żaden z 13 języków przy prostym zapisie, mandaryński 9/17, wietnamski 3/17 |
| `IMPLEMENTATION_ERRORS_S24.md` | błędy serii 24: I1 generator raportu, I2 ograniczenia danych |
| `NEGATIVE_RESULTS_S25.md` | wynik serii 25: test kształtów glifów niewykonalny prostą segmentacją (19% wierszy) |
| `IMPLEMENTATION_ERRORS_S25.md` | seria 25: trzy podejścia do segmentacji (ujawnienie) |
| `IMPLEMENTATION_ERRORS_S26.md` | seria 26 przed oznaczeniami: dwa błędy projektu wykryte przebiegiem na sucho (D1, D2), błąd przewijania w narzędziu |
| `NEGATIVE_RESULTS_S27.md` | seria 27: porównanie kształtów VMS z 8 pismami — kalibracja niespełniona (C1 22,6%, C2a 95,2%, C2b 65%), NIEROZSTRZYGNIĘTE |
| `IMPLEMENTATION_ERRORS_S27.md` | seria 27: efekt magnesu tradycji łacińskiej, zmiana reguł puli przed rejestracją, grupy VMS według ręki |

Wyniki negatywne serii 1–6: `results/negative_findings.md` (N1–N29); seria 7 ma tam skrócone wpisy N30–N38, seria 8 — N39–N45, z odsyłaczami tutaj.
