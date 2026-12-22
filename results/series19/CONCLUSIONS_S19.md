# Seria 19 — wnioski: powtórka turnieju 11 rodzin z F18 na nowych ziarnach (R23)

Rejestracja `R23_SERIES19.md` (commit 1f030c4) przed kodem. Przegląd własny `docs/s19_proposal/SELF_REVIEW.md`
(S1–S9). Odstępstwo D1 wprowadziłem w etapie `report`, po decyzjach, i nie zmienia decyzji.

Źródła liczb:
- `results/series19/*.json`;
- tabele w `SUMMARY_S19.md`;
- zarejestrowany opis w `es19_1.json`.

Twierdzenia liczbowe sprawdza `tools/s19_check_conclusions.py`. Seria 19 nie zawiera próby odczytu.

## 1. Decyzje

| profil | kalibracja | decyzja (R23 §5) |
|---|---|---|
| **H18** (16 cech, z efektami wiersza) — główny | C1 82/110 (0,745; wymagane ≥ 0,75), **błędni zwycięzcy 6/110** (0,055; wymagane ≤ 0,05), C2 0/150 — **niezaliczona** | **NIEROZSTRZYGNIĘTE** |
| **W18** (12 cech słownych) — uzupełniający | C1 84/110 (0,764), błędni zwycięzcy 5/110, C2 6/150 — **zaliczona** | **ŻADNA Z BADANYCH RODZIN** |

- **H18 nie przeszedł o jedno trafienie i o jednego błędnego zwycięzcę.** Kontrfakt ES18-2 (C1 93/110, 1 błędny) się nie
  potwierdził. Słabą stroną jest R1 (podstawienie jednoalfabetowe): 0/10 trafień, w tym 3 cele wygrane przez R3
  (klucze pozycyjne). R1 jest szczególnym przypadkiem R3 (jeden klucz zamiast czterech).
- **W18 przeszedł na granicy:** 5/110 błędnych zwycięzców przy dozwolonych 5, C2 6/150 przy dozwolonych 7.
- **C2 w H18: 0/150 fałszywych zwycięzców.** F18 i F17 razem zatrzymały przestawienie, Vigenère'a, autokey i
  przestawienie z homofonami.

## 2. Wynik na VMS

- **W18 (kalibracja zaliczona): ŻADNA Z BADANYCH RODZIN.** Najwyższe ℓ ma M2 (skróty łacińskie) z adekwatnością 6/12
  przy progu 8; najlepsza adekwatność to 7/12 (M5).
  - To drugi skalibrowany wynik „żadna” dla profilu słownego: po W17 w serii 17 (11 cech, bez F18), teraz W18 (12
    cech, z F18), na innych ziarnach replik i celów.
- **H18 (opis, bez decyzji):** najwyższe ℓ M2 (7/16), najlepsza adekwatność 11/16 (M5), próg 12.
- **Cechy VMS poza zakresem replik wybranej konfiguracji (H18):** F16 u 11 z 11 rodzin, F2 i F8 u 10, F18 u 8.
- IT2a (opis): brak zwycięzcy w obu profilach.

## 3. Odporność na ziarna (ES19-1, zarejestrowany opis)

- Wybór konfiguracji na VMS TRAIN zależy od ziaren replik: ta sama konfiguracja w 6 z 11 rodzin (H18) i w 3 z 11 (W18).
- Adekwatność VMS jest stabilna: różnica ≤ 1 w 9 z 11 rodzin (H18) i w 11 z 11 (W18).
- M2 jest na pierwszym miejscu ℓ w obu seriach i obu profilach.
- Cechy VMS z tasowaniami różnią się między seriami w 3.–4. miejscu po przecinku (D1). Największa różnica: F16 TEST,
  0,0019.

## 4. Co z tego wynika (w granicach danych)

1. **Profil słowny:** dwa niezależne skalibrowane turnieje (W17, W18) dają ŻADNA Z BADANYCH RODZIN dla 11 rodzin i 326
   konfiguracji. To najmocniejszy wynik projektu dotyczący mechanizmu. Obejmuje tylko badane rodziny, siatkę parametrów,
   5 języków i dokumenty z pul.
2. **Profil z efektami wiersza** nadal nie ma skalibrowanej decyzji (seria 17: C2 6/100; seria 18: nowe rodziny; seria
   19: C1 0,745 i 6 błędnych). Przeszkodą jest teraz rozróżnienie R1 od R3, a nie przestawienie.
3. **Lekcja metodyczna:** kontrfakt post hoc (ES18-2) przeszacował jakość kalibracji. Szansę zaliczenia liczyłem z
   wartości punktowych kontrfaktu, bez ich niepewności. Przy jednym trafieniu więcej H18 i tak nie przeszedłby przez
   błędnych zwycięzców.

## 5. Przewidywania R23 §7

Trafione 3 z 6 (2, 3, 5). Chybione:
- 1 — H18 niezaliczony;
- 4 — decyzja H18 NIEROZSTRZYGNIĘTE zamiast ŻADNA (adekwatność 11/16 w przewidywanym limicie);
- 6 — ta sama konfiguracja tylko w 6/11 rodzin (adekwatność w 9/11 w granicy ±1).

## 6. Wniosek projektu

Bez zmian: **2** — metoda wykrywa strukturę i statystykę, ale nie daje odczytu. Rękopis nie został odczytany.

## 7. Co dalej (otwarte, niezarejestrowane)

- Cecha albo zmiana reguły, która odróżnia podstawienie jednoalfabetowe od kluczy pozycyjnych; potem powtórka H18.
- Mniejsza wrażliwość wyboru konfiguracji na ziarna (więcej replik TRAIN niż 10).
