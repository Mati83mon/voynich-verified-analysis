# Przegląd własny przed rejestracją R30 (seria 27, 2026-12-25)

Seria 27: porównanie kształtów atramentu VMS z datowanymi rękopisami wielu pism („atlas pism”), na wzór rozpoznawania
twarzy: każdy fragment atramentu zamieniony na wektor cech, wyszukiwanie najbliższych sąsiadów, kalibracja na
rękopisach znanego pisma i na pismach wymyślonych.

| nr | sprawdzenie | wynik | skutek dla R30 |
|---|---|---|---|
| S1 | ujawnienie | Znam wygląd znaków VMS i twierdzenia z literatury o podobieństwie do łacińskich znaków skrótu. Przed projektem oglądałem binaryzację f103r i jednej strony Vat.ar.1 (wybór Otsu zamiast Sauvoli: Sauvola dawała szum tła na arabskiej stronie), montaż 60 fragmentów na tradycję (pilot). Żadnej odległości VMS–tradycja nie liczyłem | — |
| S2 | dostępność źródeł | British Library, Gallica, e-codices, Library of Congress niedostępne; działają DigiVatLib (jeden fond na pismo) i Heidelberg | pula z dwóch bibliotek; „cała sieć” niewykonalna — zapisane wprost |
| S3 | daty | Wschodnie fondy DigiVatLib prawie nie mają dat w manifestach (np. 227 z 630 sond Vat.ar. bez daty). Pierwsza reguła (tylko daty 1200–1700) odrzucała arabskie, ormiańskie, etiopskie, słowiańskie. Zmiana reguły po pierwszym przebiegu, przed jakimkolwiek porównaniem: najpierw daty w oknie, potem szerzej (1000–1900), na końcu niedatowane z flagą | ARA 12/15, ARM 13/16, ETH 11/12, SLA 11/16 niedatowanych; wniosek dotyczy tradycji pisma, nie epoki |
| S4 | odrzucone pisma | koptyjskie 11 (próg 12), gruzińskie 2, samarytańskie 3 | 8 tradycji: LAT, GRC, HEB, ARA, SYR, ARM, ETH, SLA |
| S5 | biblioteka zamiast pisma | Wszystkie pisma poza łacińskim pochodzą z Watykanu, VMS z Beinecke. Klasyfikator mógłby rozpoznawać sposób skanowania | binaryzacja i normalizacja rozmiaru usuwają kolor i skalę; kontrola ES27-4: łacińskie z Watykanu i z Heidelbergu muszą trafiać do LAT; brak kontroli dla Beinecke (wyszukiwarka Yale niedostępna) — ograniczenie w §8 |
| S6 | baner Watykanu, tablice kolorów | Szare banery z tekstem drukowanym na dole obrazów Watykanu | stała ramka (dolne 18%, boki i góra 4%) i reguła białe/czarne; montaż pilota bez banerów |
| S7 | obce pismo w rękopisie | Montaż: w ETH drukowane litery łacińskie (h, e, d, n), w ARA łacińska notatka. Bez rozpoznawania pisma nie da się ich odfiltrować | zapisane; C1 na tradycję pokaże, czy tradycja jest spójna |
| S8 | fragment ≠ litera | Pisma kursywne (arabskie, syryjskie) dają fragmenty słów, VMS dzieli się na kreski i zlepki | jednostką jest „kształt atramentu”, ta sama reguła wszędzie; wniosek o kształtach, nie o literach |
| S9 | ręce VMS | Strony VMS z ≥ 250 słowami to tylko działy biologiczny (ręka 2) i receptur (ręka 3) + po jednej stronie rąk 5 i A. Losowe grupy mieszałyby ręce, a rękopisy puli są zwykle jednej ręki | pseudo-rękopisy z kolejnych stron po sortowaniu wg ręki; wniosek dotyczy rąk 2 i 3 (język B), nie całego VMS |
| S10 | rysunki na stronach | Gwiazdki receptur, rury i postacie działu biologicznego; zdobienia w puli | duże składowe odrzucane regułą rozmiaru; reszta zostaje — ograniczenie |
| S11 | pisma pokrewne | Cyrylica wywodzi się z greki, arabskie pismo z kursywy syryjsko-nabatejskiej | w C2a pary GRC–SLA, ARA–SYR (i GRC–COP, COP–SLA, choć COP odpadło) nie liczą się jako fałszywe |
| S12 | progi z maksimum | τ = maksimum odległości odłożonych rękopisów tradycji; dla nowego rękopisu tej samej tradycji szansa przyjęcia ok. (n−1)/n ≈ 0,86 | C1 ≥ 0,75 osiągalne tylko przy dobrze rozdzielonych tradycjach |
| S13 | pisma wymyślone łatwe | Renderowane czysto (stałe pióro, bez przebić atramentu); mogą być łatwiejsze do odrzucenia niż realne nieznane pismo | C2b słabsza, główną kontrolą fałszywego przypisania jest C2a (pominięta tradycja) |
| S14 | model | DINOv2-small uczony na zdjęciach, nie na piśmie; rewizja `ed25f3a31f01632728cabb09d1542f84ab7b0056`; 4,8 ms na fragment | C1 sprawdza, czy rozróżnia pisma |
| S15 | stabilność danych | Ponowne pobranie 4 losowych obrazów — identyczne SHA-256 | analiza odmawia pracy przy innym skrócie |
| S16 | liczby we wnioskach | — | `tools/s27_check_conclusions.py` |
