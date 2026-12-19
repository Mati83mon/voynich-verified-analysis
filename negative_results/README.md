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

Wyniki negatywne serii 1–6: `results/negative_findings.md` (N1–N29); seria 7 ma tam skrócone wpisy N30–N38, seria 8 — N39–N45, z odsyłaczami tutaj.
