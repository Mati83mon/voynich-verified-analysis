# Podsumowanie serii 16–22: turniej mechanizmów zapisu (generowane przez `tools/make_summary_s16_s22.py`)

Wszystkie liczby pochodzą z plików wynikowych serii (`results/series16`–`series22`, `docs/s21_proposal`, `docs/s22_proposal`). Szczegóły, rejestracje i błędy: `R20_SERIES16.md`–`R24_SERIES20.md`, `results/seriesNN/CONCLUSIONS_SNN.md`, `negative_results/`. Żadna seria nie zawiera próby odczytu; wniosek projektu pozostaje **2** (struktura tak, odczyt nie).

## 1. Pytanie i metoda

Czy tekst VMS pasuje do któregoś z historycznie możliwych mechanizmów zapisu? Każdy mechanizm (rodzina) to generator, który zapisuje prawdziwy tekst w pięciu językach (łacina, włoski, niemiecki, hebrajski, arabski) glifami VMS, z siatką parametrów. Dla każdej konfiguracji liczymy repliki i cechy profilu (długości słów, entropie glifów, prawo Zipfa, powtórzenia, efekty wiersza, lokalne podobieństwo słów, okresowość, cechy brzegów słów). Turniej: wybór konfiguracji na VMS TRAIN, ranking gęstości na VMS TEST, adekwatność = liczba cech VMS w zakresie replik. Zwycięzca musi mieć przewagę ≥ ln 100 i adekwatność ≥ progu.

Decyzja ma sens tylko wtedy, gdy turniej przechodzi kalibrację: na celach o znanej rodzinie (C1) trafia prawdziwą rodzinę w ≥ 75% przy ≤ 5% błędnych zwycięzców, a na tekstach z mechanizmów spoza turnieju (C2: bełkot z modelu trigramowego, Vigenère, przestawienie kolumnowe, BANANA, autokey, przestawienie + homofonia) daje ≤ 5% fałszywych zwycięzców. Każda seria: przegląd własny i pilot bez VMS, rejestracja przed kodem, etapy commitowane po kolei, odtworzenie w czystym klonie.

## 2. Serie

| seria | rodziny / konfiguracje | co zmieniono | kalibracja i decyzja | przewidywania |
|---|---|---|---|---|
| 16 | 11 / 326 | pierwszy turniej: 11 rodzin, cechy F1–F16, jeden tekst jawny na język | H: C1 56/110, błędni 2, C2 7/100 — niezaliczona → **NIEROZSTRZYGNIĘTE**<br>W: C1 42/110, błędni 0, C2 2/100 — niezaliczona → **NIEROZSTRZYGNIĘTE** | 1/6 |
| 17 | 11 / 326 | pule wielu dokumentów na język (bez wspólnego tekstu), cecha okresowości F17, progi z pilotu | H17: C1 89/110, błędni 0, C2 6/100 — niezaliczona → **NIEROZSTRZYGNIĘTE**<br>W17: C1 86/110, błędni 4, C2 3/100 — zaliczona → **ŻADNA Z BADANYCH RODZIN** | 4/6 |
| 18 | 16 / 486 | 5 nowych rodzin (złożone i lokalnego podobieństwa), cecha F18 (zależność glifów odległych o 2) | H18: C1 119/160, błędni 7, C2 11/150 — niezaliczona → **NIEROZSTRZYGNIĘTE**<br>W18: C1 107/160, błędni 10, C2 6/150 — niezaliczona → **NIEROZSTRZYGNIĘTE** | 0/6 |
| 19 | 11 / 326 | powtórka 11 rodzin z F18 na nowych ziarnach (sprawdzenie kontrfaktu z serii 18) | H18: C1 82/110, błędni 6, C2 0/150 — niezaliczona → **NIEROZSTRZYGNIĘTE**<br>W18: C1 84/110, błędni 5, C2 6/150 — zaliczona → **ŻADNA Z BADANYCH RODZIN** | 3/6 |
| 20 | 11 / 326 | cecha F19 (specjalizacja brzegów słów; jeden klucz vs klucze pozycyjne), 20 replik TRAIN | H20: C1 92/110, błędni 1, C2 1/150 — zaliczona → **ŻADNA Z BADANYCH RODZIN**<br>W20: C1 91/110, błędni 1, C2 0/150 — zaliczona → **ŻADNA Z BADANYCH RODZIN** | 6/6 |
| 21 | 11 + 2 / 370 | rodziny lokalnego podobieństwa o sile pośredniej (S4, S5) | zamknięta w pilocie: S4 własne 2/5 (H20), S5 wygrywa cel S4 — bez rejestracji | — |
| 22 | 11 + 1 / 398 | pismo z formami pozycyjnymi i ligaturami brzegowymi (P1) | zamknięta w pilocie: P1 własne 2/5 (W20) — bez rejestracji | — |

## 3. Co ustalono (skalibrowane)

- **Profil słowny:** żadna z 11 rodzin (podstawienia mono-, homofoniczne i pozycyjne, Naibbe, kod sylabiczny i jednoczęściowy, skróty łacińskie, zapis liczbowy, tablice słowne, kratka, samokopiowanie) nie odtwarza VMS — trzy zaliczone kalibracje na różnych ziarnach (seria 17 W17, seria 19 W18, seria 20 W20).
- **Profil z efektami wiersza:** ta sama odpowiedź po raz pierwszy z zaliczoną kalibracją w serii 20 (C1 92/110, 1 błędny zwycięzca, C2 1/150). Najlepsza adekwatność VMS 9/17; żaden ze 110 celów kalibracji nie dopasował się do swojej rodziny tak słabo (0 z 110).

## 4. Pięć własności VMS, których nie odtwarza żaden badany generator (seria 20, profil H20)

| cecha | VMS | rodziny z VMS poza zakresem replik (z 11) |
|---|---|---|
| F16 lokalne podobieństwo sąsiednich słów | -0,072 | 11 |
| F2 rozrzut długości słów | 1,796 | 10 |
| F4 entropia warunkowa glifu w słowie | 2,054 | 10 |
| F8 powtórzenia sąsiednie w wierszu | 0,010 | 10 |
| F19 specjalizacja glifów na brzegach słów | 0,516 | 8 (R3: 0,269–0,463) |

Serie 21–22 (eksploracja, bez decyzji) pokazały, że pojedyncze własności da się odtworzyć osobno:
- lokalne podobieństwo — rzadkie puste słowa albo wybór wariantu najbliższego poprzedniemu słowu (14 z 44 konfiguracji), ale wtedy najwyżej 6 z 17 cech VMS w zakresie;
- specjalizacja brzegów — pismo z rozłącznymi glifami brzegowymi i środkowymi (19 z 72 konfiguracji), ale wtedy najwyżej 6 z 17.

Własności VMS występują razem, a żaden badany mechanizm nie daje ich razem. To jest „punkt zaczepienia” w sensie negatywnym: każda przyszła hipoteza mechanizmu musi wyjaśnić wszystkie pięć jednocześnie.

## 5. Czego te wyniki nie wykluczają

- mechanizmów spoza turnieju i ich kombinacji (rodziny złożone serii 18 nie przeszły kalibracji, więc nie są rozstrzygnięte);
- innych parametrów niż w siatkach, innych języków niż pięć badanych, tekstów jawnych innego typu niż dokumenty z pul;
- naturalnego języka zapisanego nieznanym pismem z regułami ortograficznymi, których nie modeluje żadna rodzina;
- tekstu bez treści wytworzonego procedurą inną niż samokopiowanie i kratka z turnieju.

## 6. Lekcje metodyczne (z błędów serii)

- adekwatność trzeba kalibrować na tekście jawnym innym niż repliki (seria 16 → pule serii 17);
- cechę rozdzielającą wybiera się w pilocie na świeżych celach, a cecha musi być określona dla każdej konfiguracji (serie 17, 18, 20);
- dołożenie rodzin zmienia kalibrację całego turnieju; nowe rodziny przechodzą mini-kalibrację w pilocie przed rejestracją (seria 18 → reguła serii 21–22);
- kontrfakt post hoc przeszacowuje jakość kalibracji; trzeba go powtórzyć zarejestrowanym testem (seria 19);
- liczby we wnioskach sprawdza skrypt, nie pamięć (serie 17–20).
