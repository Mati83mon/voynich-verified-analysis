# Seria 16 — wnioski: turniej historycznych mechanizmów zapisu (R20)

Rejestracja `R20_SERIES16.md` (commit dcf5954, z przeglądem własnym `docs/s16_proposal/SELF_REVIEW.md`) przed kodem
(commit 9aaca0d). Odstępstwa:
- D1 (sylabizacja *qu*) — przed kodem;
- D2 (limit długości tokenu w M7) — w trakcie etapu `reps`, przed celami kalibracji i przed jakąkolwiek cechą VMS.

Liczby z `results/series16/*.json`; tabele: `SUMMARY_S16.md` (generowany); opis post hoc: `es16_1.json`. Seria 16 nie
zawiera próby odczytu.

## 1. Decyzja

**NIEROZSTRZYGNIĘTE dla obu profili (R20 §7).** Kalibracja nie przeszła, więc wynik na VMS nie może dać ani
zwycięzcy, ani orzeczenia „żadna z badanych rodzin”.

| profil | C1: trafienia | C1: fałszywi zwycięzcy | C2: fałszywi zwycięzcy | zaliczona |
|---|---|---|---|---|
| H (14 cech) | 56/110 (0,51; wymagane ≥ 0,75) | 2/110 | 7/100 (wymagane ≤ 5) | nie |
| W (10 cech) | 42/110 (0,38) | 0/110 | 2/100 | nie |

## 2. Dlaczego kalibracja nie przeszła (ES16-1, post hoc)

- **Ranking działa, test adekwatności nie.** Prawdziwa rodzina celu ma najwyższą gęstość w 95 ze 110 celów (H) i w 92
  ze 110 (W). Większość chybień to cele, w których prawdziwa rodzina wygrywa ranking, ale ma adekwatność poniżej progu.
  Tak było w 48 ze 110 celów dla H i w 67 ze 110 dla W.
- **Przyczyna:** repliki każdej konfiguracji używają jednego tekstu jawnego na język, a cele C1 tekstu odłożonego.
  Zmiana tekstu jawnego przesuwa cechy poza zakres replik nawet wtedy, gdy mechanizm jest właściwy. Przewidziałem to
  ryzyko w przeglądzie własnym (P11), ale nie sprawdziłem jego wielkości przed rejestracją (I4).
- **C2:** 7 ze 100 fałszywych zwycięzców (H), wszystkie to szyfr Vigenère'a rozpoznany jako homofoniczny (R2). Oba
  mechanizmy spłaszczają rozkład liter przy zachowaniu granic słów, więc pomyłka jest zrozumiała, ale dyskwalifikuje
  kalibrację H.
- **Ranking zawsze kogoś wskazuje.** W C2 najwyższą gęstość mają głównie rodziny odniesienia R1–R3 (76 ze 100 dla H).
  „Najwyższa gęstość” bez adekwatności nie jest więc dowodem, że dana rodzina pasuje.

## 3. Wynik na VMS (opis, bez decyzji)

- **Profil H:** najwyższa gęstość dla R1 (podstawienie jednoalfabetowe, tekst niemiecki, warstwa wiersza), z przewagą
  83 nat nad drugą rodziną. Jej adekwatność to tylko 6/14, a cechy VMS poza zakresem replik R1 to F1, F2, F8, F9, F11,
  F12, F15 i F16. Najlepszą adekwatność ma M5 (szyfr słowny z tablic): 9/14.
- **Profil W:** najwyższa gęstość znów dla R1 (adekwatność 3/10); najlepsza adekwatność 5/10 (M6, M3).
- **Cechy VMS poza zakresem replik u większości rodzin** (liczba rodzin z 11, ES16-1):
  - F8 (powtórzenia sąsiednie) — 11;
  - F16 (lokalne podobieństwo słów) — 11;
  - F2 (rozrzut długości tokenu) — 10;
  - F1 (średnia długość tokenu) i F9 (efekt początku wiersza) — po 9;
  - F4, F11, F12 — po 8.

  Najtrwalsze są te same własności co w seriach 7 i 10: lokalne podobieństwo słów i efekty wiersza. Warstwa wiersza z
  VMS TRAIN ich nie odtwarza.
- **Jak czytać tę adekwatność:** najlepsza adekwatność VMS (9/14) nie jest niższa niż u prawdziwych rodzin na innym
  tekście jawnym. W C1 21% celów ma adekwatność prawdziwej rodziny ≤ 9 (W: 14% ≤ 5). Ta procedura nie odróżnia więc
  „VMS nie pochodzi z żadnej z tych rodzin” od „VMS pochodzi z jednej z nich, ale z innym tekstem jawnym”.
- **Opis porównawczy z serią 7** (przedziały 95%, F1–F16): najlepsza rodzina 9/16 (M5); w serii 7 było 4/16, w serii
  10 5/16. Kryterium jest to samo, ale podział, generatory i liczba konfiguracji są inne. Wynik nie przechodzi progu
  13/16.
- **Samokopiowanie (M7) po poprawce D2** jest na przedostatnim miejscu (H) z adekwatnością 1/14.

## 4. Co ta seria pokazuje

1. Żadna z 11 rodzin (326 konfiguracji) nie odtwarza profilu VMS. Nie wolno jednak z tego wnioskować, że VMS nie
   pochodzi z żadnej z nich: kalibracja pokazała, że ten test nie odróżnia złego mechanizmu od złego tekstu jawnego.
2. Ranking gęstości identyfikuje mechanizm, gdy cel na pewno pochodzi z jednej z rodzin (86% w C1). Na VMS wskazuje R1,
   ale rodziny R1–R3 są też domyślnym wyborem dla tekstów spoza turnieju (C2). Wskazanie R1 nie jest więc dowodem.
3. Własności VMS najtrudniejsze dla wszystkich generatorów to lokalne podobieństwo sąsiednich słów (F16), powtórzenia
   sąsiednie (F8) i efekty wiersza (F9, F11, F12). Każda przyszła hipoteza mechanizmu musi je wyjaśnić.

## 5. Przewidywania R20 §8

Trafione 1 z 6: tylko nr 5 (rodzina z najwyższą gęstością ma warstwę wiersza). Chybione:
- 1 i 2 — kalibracja;
- 3 i 4 — decyzja NIEROZSTRZYGNIĘTE zamiast ŻADNA;
- 6 — 9/16 zamiast ≤ 8.

## 6. Wniosek projektu

Bez zmian: **2** — metoda wykrywa strukturę i statystykę, ale nie daje odczytu. Rękopis nie został odczytany.

## 7. Co dalej (otwarte, niezarejestrowane)

- Repliki z wieloma tekstami jawnymi na język (pula tekstów, losowany tekst w każdej replice), żeby ich rozrzut
  obejmował zmienność tekstu jawnego. Wymaga to większych korpusów; dla łaciny dostępne są Gesta+Apicius, Pliniusz i
  LAT-D.
- Kalibracja progu adekwatności na celach C1 przed rejestracją: mała seria pilotażowa bez VMS.
- Rozróżnienie Vigenère / homofonia: cecha okresowości (seria 9 miała test niezaliczony w kalibracji).
