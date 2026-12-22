# Rejestracja R23 — seria 19: powtórka turnieju 11 rodzin z F18 na nowych ziarnach

Data: 2026-12-22. Rejestracja przed commitem kodu serii 19. Bramka jak w seriach 8–18.

Wejście:
- wynik serii 18 i opis post hoc ES18-2 (`results/series18/es18_2.json`);
- przegląd własny `docs/s19_proposal/SELF_REVIEW.md` (S1–S9);
- decyzja właściciela repozytorium („tak”, 2026-12-22) po propozycji powtórki.

Seria 19 nie zawiera próby odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- **ES18-2 (post hoc):** turniej tylko 11 starych rodzin z profilami serii 18, na replikach i celach serii 18,
  przeszedłby kalibrację:
  - H18: C1 93/110, 1 błędny zwycięzca, C2 0/150;
  - W18: C1 89/110, 4 błędnych, C2 6/150.

  Seria 19 sprawdza to zarejestrowanym testem na nowych ziarnach.
- **VMS:** znam cechy F1–F18 VMS i wynik 11 rodzin na replikach serii 18 (najwyższe ℓ M2 z adekwatnością 8/16 w H18
  i 7/12 w W18; najlepsza adekwatność 11/16, M5). Repliki serii 19 liczę od nowa, ale wynik VMS jest w dużej mierze
  przewidywalny (SELF_REVIEW S1).

## 1. Pytanie

Czy turniej 11 rodzin serii 16–17 z profilem zawierającym F18 przechodzi kalibrację na nowych ziarnach? Jeśli tak, to
czy któraś rodzina odtwarza profil VMS (H18 — z efektami wiersza, W18 — słowny)?

## 2. Dane (zamrożone)

Jak w R22 §2:
- VMS: ZL3b (główna), IT2a (tylko opis), podział po bifoliach;
- pule tekstów jawnych serii 17 bez zmian (etap `check` przerywa, gdy różnią się od `results/series17/check.json`);
- repliki z puli REP, cele C1 i teksty jawne C2 z puli TGT.

## 3. Rodziny i siatka

Rodziny M1–M7 i R1–R4, 326 konfiguracji, generatory bez zmian (`methods/s18_mechanisms.py`, delegacja do
`methods/s16_mechanisms.py`; R20 D1, D2; R21 D1). Rodziny X1, X2 i S1–S3 serii 18 nie biorą udziału.

Ziarna:
- repliki `R23|<etykieta>|<część>|<r>`;
- cele `R23|C1|<rodzina>|<i>` i `R23|C2|<typ>|<i>`;
- wybór konfiguracji celów C1 `R23|C1|<rodzina>`.

## 4. Profil i reguła turnieju

Jak w R22 §4:
- cechy F1–F18 (`methods/s18_features.features`);
- profile H18 (16 cech) i W18 (12 cech);
- progi adekwatności ≥ 12/16 (H18) i ≥ 8/12 (W18);
- zwycięzca: najwyższe ℓ, przewaga ≥ ln 100 i adekwatność ≥ progu;
- 10 replik TRAIN i 40 replik TEST na konfigurację.

## 5. Kalibracja i decyzja

- **C1:** 10 celów na rodzinę (110).
- **C2:** po 25 celów BABBLE, VIG, TRANS, BANANA, AUTO, TRANSH (150), generatory jak w R22.
- **Kalibracja zaliczona,** gdy spełnione są trzy warunki:
  - trafienia C1 ≥ 0,75;
  - błędni zwycięzcy C1 ≤ 0,05;
  - fałszywi zwycięzcy C2 ≤ 0,05.
- **Decyzja:**
  - ZGODNY Z PROFILEM: <rodzina> — jest zwycięzca, kalibracja zaliczona, a rodzina ma w C1 ≥ 7/10;
  - ŻADNA Z BADANYCH RODZIN — brak zwycięzcy przy zaliczonej kalibracji;
  - w pozostałych przypadkach NIEROZSTRZYGNIĘTE.
- Decyzja główna dotyczy profilu H18, uzupełniająca W18. IT2a tylko opisowo.
- Gdy kalibracja nie przejdzie, kontrfakt ES18-2 uznaję za niepotwierdzony. W tej serii nie będzie dalszych prób.

## 6. Opis zarejestrowany z góry (ES19-1, bez wpływu na decyzję)

Dla każdej z 11 rodzin i obu profili porównanie z serią 18 (te same cechy VMS, inne repliki):
- czy wybrana na TRAIN konfiguracja jest ta sama;
- adekwatność VMS w serii 18 i 19;
- czy kolejność rodzin według ℓ jest ta sama dla pierwszych trzech miejsc.

## 7. Przewidywania

1. H18: kalibracja zaliczona (prawdopodobieństwo wg SELF_REVIEW S2 > 0,95).
2. W18: kalibracja zaliczona (≈ 0,55 — niepewne).
3. C2 (H18): 0/25 celów TRANS wygrywa, a Vigenère wygrywa najwyżej 1/25.
4. VMS (H18): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 11/16.
5. VMS (W18): ŻADNA Z BADANYCH RODZIN.
6. ES19-1: ta sama wybrana konfiguracja w ≥ 8 z 11 rodzin (H18), a adekwatność VMS różni się o ≤ 1 w ≥ 8 z 11 rodzin.

## 8. Kolejność etapów

`check` → `reps` → `targets` → `calibrate` → `vms` → `report`. Wynik każdego etapu commitowany przed następnym. W
plikach wynikowych nie ma czasów.

## Odstępstwa

- **D1 (2026-12-22, w etapie `report`, po etapach `calibrate` i `vms`; decyzje bez zmian):** §6 i SELF_REVIEW S6
  zakładały, że cechy VMS w seriach 18 i 19 są te same. Nie są: tasowania i permutacje w F11, F12, F16 i F18 są
  ziarnowane etykietą próbki, a etykieta zawiera numer rejestracji (`R22|VMS|…` wobec `R23|VMS|…`). Różnice pojawiają
  się w 3.–4. miejscu po przecinku (największa: F16 TEST, 0,0019). Kod ES19-1 przerwał się na tym założeniu. Poprawka:
  ES19-1 nie przerywa, tylko zapisuje różnice cech VMS między seriami. Porównanie konfiguracji i adekwatności zostaje
  bez zmian; obejmuje teraz zarówno inne repliki, jak i inną realizację tasowań w cechach VMS.
