# Seria 18 — wnioski: turniej z rodzinami złożonymi i rodzinami lokalnego podobieństwa (R22)

Rejestracja `R22_SERIES18.md` (commit 9fec0f1) przed kodem. Rejestracji towarzyszyły przegląd własny
`docs/s18_proposal/SELF_REVIEW.md` (S1–S13) i pilot bez VMS (dwa przebiegi). Bez odstępstw.

Źródła liczb:
- `results/series18/*.json`;
- tabele w `SUMMARY_S18.md`;
- opisy post hoc w `es18_1.json` i `es18_2.json`.

Każde twierdzenie liczbowe tego pliku sprawdza `tools/s18_check_conclusions.py` (SELF_REVIEW S13). Seria 18 nie zawiera
próby odczytu.

## 1. Decyzje

| profil | kalibracja | decyzja (R22 §5) |
|---|---|---|
| **H18** (16 cech, z efektami wiersza) — główny | C1 119/160 (0,744; wymagane ≥ 0,75), błędni zwycięzcy 7/160; **C2 11/150** (wymagane ≤ 7) — **niezaliczona** | **NIEROZSTRZYGNIĘTE** |
| **W18** (12 cech słownych) — uzupełniający | C1 107/160 (0,669), **błędni zwycięzcy 10/160** (wymagane ≤ 8); C2 6/150 — **niezaliczona** | **NIEROZSTRZYGNIĘTE** |

Obie kalibracje nie przeszły, więc wynik na VMS nie daje decyzji. Seria 18 nie potwierdza i nie unieważnia wyniku W17 z
serii 17 (ŻADNA z 11 rodzin): to inny turniej, z 16 rodzinami.

## 2. Co zadziałało, a co nie

- **F18 rozwiązała problem przestawienia.** W H18 0/25 celów TRANS wygrywa (w serii 17 6/25 jako R2). TRANSH, typ
  niewidziany w pilocie, wygrał 1/25 (jako X1), AUTO 2/25 (jako X1).
- **Nowe rodziny zepsuły kalibrację.**
  - X1 (skróty + homofonia) wygrywa 7/25 celów Vigenère'a w H18 i 4/25 w W18. W 6 z 7 przypadków (H18) F17 celu leży w
    zakresie replik wybranej konfiguracji X1 (ES18-2).
  - Pięć dodatkowych rodzin to więcej bliskich sąsiadów. W H18 z 41 chybionych celów C1:
    - 20 to zła rodzina na pierwszym miejscu;
    - 13 to prawdziwa rodzina na pierwszym miejscu, ale z przewagą < ln 100 (drugie miejsce: 5 razy nowa rodzina, w tym
      S2 4 razy);
    - 8 to prawdziwa rodzina na pierwszym miejscu, ale z adekwatnością poniżej progu.
  - Najsłabiej rozpoznawane rodziny celu (H18, trafienia z 10): R3 3, R2 4, M3 5, S1 5, S3 5.
- **Kontrfakt post hoc (ES18-2, nie decyzja):** te same repliki i cele, ale turniej tylko z 11 starymi rodzinami i z
  F18. H18 przeszłoby kalibrację: C1 93/110, 1 błędny zwycięzca, C2 0/150. W18 też: C1 89/110, 4 błędnych, C2 6/150.
  Porażka serii 18 wynika więc z dołożenia nowych rodzin, nie z F18. Tego kontrfaktu nie rejestrowałem; to wskazówka do
  następnej rejestracji, nie wynik.

## 3. Wynik na VMS (opis, bez decyzji)

- **Żadna rodzina nie jest adekwatna.**
  - H18: najwyższe ℓ ma M2 (skróty łacińskie) z adekwatnością 8/16 i przewagą 23,84 (próg adekwatności 12). Najlepsza
    adekwatność to 11/16 (M5).
  - W18: najwyższe ℓ i najlepsza adekwatność to M2, 7/12 (próg 8).
  - IT2a (opis): brak zwycięzcy w obu profilach.
- **Nowe rodziny pasują gorzej od starych:** najlepsza adekwatność VMS wśród nowych to 6/16, wśród starych 11/16 (H18,
  ES18-1).
- **Lokalne podobieństwo (F16) nadal poza zasięgiem:** F16 VMS leży poza zakresem replik wybranej konfiguracji u 16 z
  16 rodzin (H18).
  - S3 (puste słowa z przeróbek sąsiednich słów) daje podobieństwo silniejsze niż VMS, czyli VMS „powyżej” zakresu.
  - S1 i S2 (wybór wariantu lub homofonu podobnego do poprzedniego słowa) dają podobieństwo słabsze niż VMS, czyli VMS
    „poniżej”.
  - VMS leży więc między wybranymi konfiguracjami tych reguł. Siatka nie zawiera wartości pośrednich, a turniej nie
    mówi, czy zmiana parametrów by wystarczyła.
- **F18 VMS = 0,631 bita** (IT2a: 0,627). To więcej niż w replikach R1 (maks. 0,407 w pilocie) i R2 (0,177). F18 VMS
  leży poza zakresem replik u 13 z 16 rodzin (H18): u 12 powyżej, u 1 (M6) poniżej.
  - Glify VMS odległe o dwie pozycje są od siebie silniej zależne niż litery w szyfrach podstawieniowych pięciu badanych
    języków.
  - To zgodne z niską entropią warunkową F4 i sztywną budową słów. Nie jest to dowód żadnego mechanizmu.
- **Najczęściej poza zakresem (H18, liczba rodzin z 16):** F16 — 16; F2, F8, F11, F12 — po 15; F9 — 14; F18 — 13.

## 4. Co z tego wynika (w granicach danych)

1. Seria 18 nie daje decyzji (obie kalibracje niezaliczone). Wniosek o mechanizmie zostaje taki jak po serii 17. Profil
   słowny VMS nie pasuje do żadnej z 11 rodzin serii 17 (W17, kalibracja zaliczona). Pięć nowych rodzin też nie jest
   adekwatnych na VMS, ale bez zaliczonej kalibracji to tylko opis.
2. Rodziny „projektowane pod VMS” (SELF_REVIEW S10) nie pasują. Reguła wyboru wariantu podobnego do poprzedniego słowa
   (S1, S2) daje za mało podobieństwa, a puste słowa z przeróbek (S3) — za dużo. Żadna nie poprawia F2, F4 i F8. To
   wynik opisowy dla zarejestrowanej siatki.
3. Lekcja metodyczna: dołożenie rodzin do turnieju zmienia kalibrację całego turnieju, nie tylko nowych rodzin. Mini-
   kalibracja nowych rodzin na typach C2 w pilocie pokazałaby pomyłkę Vigenère → X1 przed rejestracją (I5).

## 5. Przewidywania R22 §6

Trafione 0 z 6 (szczegóły w `SUMMARY_S18.md` §6):
- 1: TRANSH 1/25 i C2 11/150;
- 2: obie kalibracje niezaliczone;
- 3 i 4: decyzje NIEROZSTRZYGNIĘTE zamiast ŻADNA;
- 5: F16 VMS poza zakresem wszystkich S1–S3;
- 6: nowe rodziny 6/16, stare 11/16.

## 6. Wniosek projektu

Bez zmian: **2** — metoda wykrywa strukturę i statystykę, ale nie daje odczytu. Rękopis nie został odczytany.

## 7. Co dalej (otwarte, niezarejestrowane)

- Powtórka turnieju 11 rodzin z F18 (profil H18) na nowych ziarnach celów, żeby potwierdzić kontrfakt ES18-2
  zarejestrowanym testem.
- Nowe rodziny tylko po mini-kalibracji w pilocie (C1 i wszystkie typy C2 widziane w pilocie, poza typami trzymanymi na
  bok).
- Reguły lokalnego podobieństwa o sile pośredniej (między S1/S2 a S3).
