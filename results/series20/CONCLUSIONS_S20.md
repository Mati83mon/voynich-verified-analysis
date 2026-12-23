# Seria 20 — wnioski: turniej 11 rodzin z cechą F19 (R24)

Rejestracja `R24_SERIES20.md` (commit c7f8a5a) przed kodem. Przegląd własny `docs/s20_proposal/SELF_REVIEW.md`
(S1–S9) i pilot bez VMS. Bez odstępstw.

Źródła liczb:
- `results/series20/*.json`;
- tabele w `SUMMARY_S20.md`;
- zarejestrowany opis w `es20_1.json`.

Twierdzenia liczbowe sprawdza `tools/s20_check_conclusions.py`. Seria 20 nie zawiera próby odczytu.

## 1. Decyzje

| profil | kalibracja | decyzja (R24 §5) |
|---|---|---|
| **H20** (17 cech, z efektami wiersza) — główny | C1 92/110 (0,836; CP 0,754–0,900), błędni zwycięzcy 1/110, C2 1/150 — **zaliczona** | **ŻADNA Z BADANYCH RODZIN** |
| **W20** (13 cech słownych) — uzupełniający | C1 91/110 (0,827), błędni zwycięzcy 1/110, C2 0/150 — **zaliczona** | **ŻADNA Z BADANYCH RODZIN** |

- **Pierwsza skalibrowana decyzja projektu dla profilu z efektami wiersza** (H17, H18 w seriach 17–19 bez zaliczonej
  kalibracji).
- F19 rozwiązała problem serii 19: R1 rozpoznane w 6/10 celów H20 (w serii 19: 0/10), R3 w 7/10. Żaden cel R1 nie
  wygrał już jako R3.
- Profil słowny: trzeci skalibrowany wynik „żadna” dla 11 rodzin (W17, W18 w serii 19, W20).

## 2. Wynik na VMS

- **H20:** najwyższe ℓ ma M2 (skróty łacińskie, LAT k = 2) z przewagą 5,48 nad drugą rodziną, ale z adekwatnością
  8/17 przy progu 13. Najlepsza adekwatność to 9/17 (M5).
- **W20:** najwyższe ℓ M4 (adekwatność 5/13), najlepsza adekwatność 7/13 (M2); próg 10.
- **ES20-1:** żaden ze 110 celów C1 nie ma adekwatności prawdziwej rodziny ≤ 9/17 (najlepszej adekwatności VMS) w
  H20. W W20 takich celów jest 3 ze 110 (≤ 7/13). Porównanie jest ostrożne dla VMS: u VMS bierzemy najlepszą z 11
  rodzin, w C1 tylko prawdziwą.
- **Cechy VMS poza zakresem replik wybranej konfiguracji (H20, liczba rodzin z 11):** F16 11; F2, F4, F8 po 10; F19 8.
- **F19 VMS = 0,516.** To powyżej zakresu replik wybranej konfiguracji u 8 z 11 rodzin (H20), także u R3 (klucze
  pozycyjne, ITA, 0,269–0,463).
  - Rozkład pierwszego i ostatniego glifu słowa VMS różni się od rozkładu glifów wewnątrz słowa silniej niż w szyfrze
    z osobnymi kluczami dla początku, środka i końca słowa (R3).
  - Opis, nie wniosek o mechanizmie: tak silną specjalizację brzegów może dać zarówno pismo z formami pozycyjnymi
    znaków, jak i morfologia z ustalonymi prefiksami i sufiksami.
- IT2a (opis): brak zwycięzcy w obu profilach.

## 3. Co z tego wynika (w granicach danych)

1. Żaden z badanych mechanizmów zapisu nie odtwarza VMS ani w profilu słownym, ani w profilu z efektami wiersza. Badane
   rodziny:
   - podstawienie: jedno- i wieloalfabetowe pozycyjne, homofoniczne;
   - Naibbe;
   - kody: sylabiczny i jednoczęściowy;
   - skróty łacińskie;
   - zapis liczbowy;
   - tablice słowne;
   - kratka;
   - samokopiowanie.

   Wynik dotyczy 326 konfiguracji, 5 języków i dokumentów z pul. Kalibracja identyfikuje prawdziwą rodzinę w 84% celów
   przy 1% błędnych zwycięzców.
2. Najbardziej „nie do podrobienia” własności VMS (nie odtwarza ich żaden generator):
   - lokalne podobieństwo sąsiednich słów (F16);
   - mały rozrzut długości słów (F2);
   - niska entropia warunkowa glifów (F4);
   - mała liczba powtórzeń sąsiednich (F8);
   - bardzo silna specjalizacja glifów na brzegach słów (F19).

   Każda przyszła hipoteza mechanizmu musi je wyjaśnić naraz. Te cechy są „punktem zaczepienia” w sensie negatywnym:
   wyznaczają, czego szukać, a nie co tekst znaczy.
3. Wniosek nie wyklucza mechanizmów spoza turnieju, kombinacji, języków spoza pięciu badanych ani naturalnego języka
   w nieznanym piśmie z regułami ortograficznymi, których nie modeluje żadna rodzina.

## 4. Przewidywania R24 §7

Trafione 6 z 6 (szczegóły w `SUMMARY_S20.md` §6).

## 5. Wniosek projektu

Bez zmian: **2** — metoda wykrywa strukturę i statystykę, ale nie daje odczytu. Rękopis nie został odczytany.
