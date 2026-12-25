# Przegląd własny przed rejestracją R29 (seria 26, 2026-12-25)

Seria 26: czy ten sam znak EVA ma inny kształt na początku, w środku i na końcu słowa. Dane to ramki znaków oznaczone
ręcznie na skanach przez człowieka w narzędziu HTML. Seria 25 pokazała, że automatyczny podział na słowa nie wystarcza
(19% wierszy z dokładną liczbą słów).

| nr | sprawdzenie | wynik | skutek dla R29 |
|---|---|---|---|
| S1 | ujawnienie | Nie znam kształtów glifów w żadnym z porównań. Przed projektem obejrzałem jeden wycinek f58r (wiersze ok. 700–1000 px), żeby ocenić wielkość znaków (ok. 20–30 px) i odstęp wierszy (ok. 60 px). Znam liczby instancji w komórkach znak × pozycja (pilot) i wyniki serii 1–25 | — |
| S2 | strona jako czynnik zakłócający | Znaki z pozycji I i F nierówno rozkładają się na strony (np. y-I głównie na f58r, f58v, f105r; strony A i B różnią się ręką i atramentem). Bez wyrównania klasyfikator mógłby rozpoznawać stronę, a nie pozycję | kwoty stron równe dla obu klas w każdym porównaniu (R29 §2) |
| S3 | efekty brzegu wiersza | Pierwsze i ostatnie słowa wierszy VMS mają znane osobliwości (seria 23: efekty wierszowe) | wykluczone słowa pierwsze i ostatnie w wierszu |
| S4 | niepewne spacje | ZL3b oznacza niepewny podział słów przecinkiem; pozycja znaku w takim słowie jest niepewna | wykluczone słowa sąsiadujące z ',' lub znacznikiem |
| S5 | oznaczający zna pozycję | Pełne zaślepienie jest niemożliwe: żeby znaleźć znak, trzeba widzieć słowo. Ryzyko: ramki rysowane inaczej zależnie od pozycji (np. ogon końcowego y) | kolejka zadań losowa (strony i komórki przemieszane); cechy z atramentu w ramce, nie z wymiarów ramki; 40 ukrytych powtórzeń (IoU); opis ES26-2 wielkości ramek według klas; ograniczenie zapisane w §8 |
| S6 | atrament sąsiadów w ramce | Znaki VMS się stykają; ramka może złapać fragment sąsiada | instrukcja: ramka obejmuje cały znak razem z ogonkami i nic więcej; usuwane składowe < 12 px; ryzyko zapisane |
| S7 | pismo ręczne a alografy | W każdym piśmie ręcznym kształt zależy trochę od pozycji (pociągnięcia łączące, zamaszysty koniec słowa). Istotna różnica sama w sobie nic nie mówi o systemie pisma | dwa poziomy: STOPNIOWA (oczekiwana w każdym piśmie) i KATEGORIALNA (AUC ≥ 0,90, rozdzielność jak dwa różne znaki); kontrola dodatnia a/o pokazuje, ile daje prawdziwa różnica znaków |
| S8 | czułość metody | Pilot syntetyczny: różnica kategorialna AUC 1,00; wydłużenie o 5% AUC 0,84; brak różnicy AUC 0,59 (p 0,07). Szum syntetyczny jest mniejszy niż na skanach, więc próg 0,90 jest umowny | próg 0,90 + bramka kontroli dodatniej; wynik względem kontroli dodatniej opisowo |
| S9 | wielokrotne testy | Sześć porównań testowych | Holm na sześciu; kontrole poza rodziną |
| S10 | koszt permutacji | 0,38 s na statystykę (pilot) → 1000 permutacji × 9 porównań ≈ 1 h | 1000 permutacji |
| S11 | błędy transliteracji i oznaczeń | Skan może nie zgadzać się z ZL3b; oznaczający może pomylić znak w trudnym słowie (tego nie wykryje żadna kontrola bez wzorca) | trzy powody pominięcia w narzędziu; liczby pominięć według klas w wynikach; porównanie z < 45 ważnymi instancjami w klasie → NIEROZSTRZYGNIĘTE |
| S12 | narzędzie pomiarowe | Bez sprawdzenia, że metoda widzi prawdziwe różnice i nie widzi fałszywych, wynik byłby nieinterpretowalny | bramki: kontrola dodatnia a-M/o-M, dwie ujemne (losowe połowy o-M i y-F), zgodność powtórzeń, wysokość wiersza; przebieg na sucho z losowymi ramkami na prawdziwych skanach przed danymi |
| S13 | tożsamość skanów | Narzędzie i analiza muszą używać tych samych pikseli | SHA-256 sześciu skanów w R29; ponowne pobranie f58r 2026-12-25 dało identyczny plik; analiza odmawia pracy przy innym skrócie |
| S14 | wyciek w walidacji krzyżowej | Standaryzacja poza fałdą zawyżyłaby AUC | standaryzacja i model tylko na części uczącej każdej fałdy; brak selekcji cech |
| S15 | powiązanie danych z projektem | Plik z oznaczeniami mógłby pochodzić z innej wersji listy zadań | narzędzie zapisuje skrót SHA-256 projektu; analiza sprawdza go i kompletność (każde zadanie oznaczone albo pominięte) |
| S16 | liczby we wnioskach | — | `tools/s26_check_conclusions.py` |
| S17 | moc | Przy 60 + 60 błąd standardowy AUC ≈ 0,045 — wykrywalne mniej więcej AUC ≥ 0,65–0,70 (szacunek analityczny, nie symulacja). Mniejsze różnice dadzą BRAK | zapisane w §8 jako granica wniosku BRAK |
