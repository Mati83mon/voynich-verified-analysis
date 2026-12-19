# Rejestracja R22 — seria 18: turniej z rodzinami złożonymi i rodzinami lokalnego podobieństwa

Data: 2026-12-19. Rejestracja przed commitem kodu serii 18. Bramka jak w seriach 8–17.

Wejście:
- wynik serii 17 (`CONCLUSIONS_S17.md` §7);
- przegląd własny `docs/s18_proposal/SELF_REVIEW.md` (S1–S13);
- pilot `docs/s18_proposal/pilot.py` → `pilot.json` (drugi przebieg) i `pilot_run1.json` (pierwszy przebieg);
- decyzja właściciela repozytorium („kontynuuj”, 2026-12-19) po propozycji trzech kierunków.

Seria 18 nie zawiera próby odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- **Seria 17:** znam wszystkie wyniki, w tym cechy F1–F17 VMS na podziale po bifoliach i cechy VMS poza zakresem
  replik każdej rodziny. Najczęściej poza zakresem były F16, F2, F4, F8 i F12. Nowe rodziny projektowałem, znając te
  wyniki (SELF_REVIEW S10). Cecha F18 nie była liczona na VMS.
- **Pilot (bez VMS):**
  - wybór F18 opisany w SELF_REVIEW S5 — pierwsze dwa kandydaty zawiodły, trzeci (lag2) rozdziela TRANS od R1 i R2
    na nowych ziarnach;
  - progi adekwatności: H18 ≥ 12/16 (94,8% celów pilotu), W18 ≥ 8/12 (95,8%);
  - generacja wszystkich 160 nowych konfiguracji na obu pulach oraz AUTO i TRANSH: 0 błędów.
- **Kod** generatorów (`methods/s18_mechanisms.py`), cech (`methods/s18_features.py`), turnieju, runnera i testów
  powstał przed rejestracją. Wchodzi do repozytorium w commicie po niej. Moduły serii 16–17 są niezmienione.

## 1. Pytanie

Czy któraś z 16 rodzin mechanizmów zapisu (486 konfiguracji) odtwarza profil VMS wyraźnie lepiej niż pozostałe i
adekwatnie? 11 rodzin pochodzi z serii 16–17, a 5 jest nowych: dwie złożone i trzy z regułą lokalnego podobieństwa.

## 2. Dane (zamrożone)

- **VMS:** jak w R20 i R21 — ZL3b (główna), IT2a (tylko opis), podział po bifoliach.
- **Teksty jawne:** pule serii 17 (`methods/s17_plaintext.py`, R21 §2) bez zmian. Etap `check` przerywa, gdy opis pul
  albo wspólne 8-gramy różnią się od `results/series17/check.json`.
- **Źródła:** repliki biorą pulę REP; cele C1 oraz teksty jawne VIG, TRANS, AUTO i TRANSH w C2 biorą pulę TGT
  (łacina).

## 3. Rodziny, generatory, siatka

Generatory są w `methods/s18_mechanisms.py`. Rodziny M1–M7 i R1–R4 są bez zmian (R20 §3–§4 z D1 i D2, R21 D1;
326 konfiguracji) i są delegowane do `methods/s16_mechanisms.py`.

Nowe rodziny (160 konfiguracji, każda z warstwą wiersza L ∈ {0, 1}):

| rodzina | opis | parametry | języki | liczba |
|---|---|---|---|---|
| X1 ABBR+HOMO | łacina skracana jak w M2 (k, pa); pozostałe litery szyfrowane homofonicznie (S = max(40, ⌈1,5·|alfabet|⌉) ciągów, przydział homofonów wg częstości liter puli); znaki skrótów jako słowa kodu | k ∈ {2, 3}, pa ∈ {0,5; 1,0}, CW ∈ {RAND, SLOT} | LAT | 16 |
| X2 NOMEN | nomenklator: K najczęstszych słów puli dostaje słowa kodu, pozostałe słowa szyfrowane literami kluczem jednoalfabetowym (MONO) albo homofonicznym (HOMO, jak w X1) | K ∈ {50, 300}, C ∈ {MONO, HOMO}, CW ∈ {RAND, SLOT} | LAT, ITA | 32 |
| S1 VARSIM | kod M3 (a = 0 całe słowa, a = 1 rdzeń + końcówka) z h wariantami na pozycję książki; z prawdopodobieństwem λ wariant o najmniejszej znormalizowanej odległości Levenshteina do poprzedniego tokenu (remisy losowo), w przeciwnym razie losowy | a ∈ {0, 1}, h ∈ {3, 6}, λ ∈ {0,5; 1,0}, CW = SLOT | LAT, ITA, DEU | 48 |
| S2 HOMOSIM | homofonia z S = max(40, ⌈m·|alfabet|⌉) ciągów; z prawdopodobieństwem λ homofon litery na pozycji i to ten najbliższy ciągowi na pozycji i poprzedniego słowa (losowy, gdy poprzednie słowo jest krótsze) | m ∈ {1,5; 3,0}, λ ∈ {0,5; 1,0} | LAT, ITA, DEU, HEB, ARA | 40 |
| S3 NULLCIT | kod M3 (h = 1, SLOT); przed każdym słowem kodu (poza pierwszym), z prawdopodobieństwem q, puste słowo: kopia jednego z 5 ostatnich tokenów zmieniona operacjami samokopiowania serii 7 (liczba operacji ~ geometryczna, p = 0,7); gdy któryś kawałek przekracza limit długości D2 (jak w M7), puste słowo to kopia z jedną podmianą glifu (operacja I serii 7) | a ∈ {0, 1}, q ∈ {0,3; 0,6} | LAT, ITA, DEU | 24 |

Złożoność (remisy w wyborze konfiguracji): X1 4, X2 4, S1 4, S2 3, S3 5, plus 1 za SLOT i 3 za L = 1. Pocięcie na
wiersze i akapity, pseudo-sekcje, pseudo-ręce i warstwa wiersza są takie jak w serii 16.

Ziarna:
- repliki `R22|<etykieta>|<część>|<r>`;
- cele `R22|C1|<rodzina>|<i>` i `R22|C2|<typ>|<i>`;
- wybór konfiguracji celów C1 `R22|C1|<rodzina>`.

## 4. Profil i reguła turnieju

- **Cechy:** F1–F17 jak w R21, plus F18 (`methods/s18_features.lag2`). W każdym wierszu jednostki glifów kolejnych
  tokenów tworzą jeden ciąg (UNK go przerywa). F18 = MI(u[i], u[i+2]) po wszystkich parach minus średnia MI tych samych
  par z drugim elementem permutowanym (5 permutacji, ziarno z etykiety próbki).
- **Profile:**
  - H18 = {F1–F12, F15, F16, F17, F18} (16 cech);
  - W18 = {F1–F8, F15, F16, F17, F18} (12 cech);
  - F13 i F14 tylko opisowo.
- **Reguła jak w R20 §5 i R21 §4:**
  - wybór konfiguracji na TRAIN przez D;
  - standaryzacja przez odchylenie wszystkich replik TEST;
  - gęstość Ledoita–Wolfa na 40 replikach TEST;
  - adekwatność = liczba cech w [min; max] replik.
- **Zwycięzca:** najwyższe ℓ, przy dwóch warunkach naraz:
  - przewaga ≥ ln 100 nad drugą rodziną;
  - adekwatność ≥ 12/16 (H18) albo ≥ 8/12 (W18). Progi z pilotu, reguła z R21.
- Repliki: 10 próbek TRAIN i 40 próbek TEST na konfigurację.

## 5. Kalibracja i decyzja

- **C1:** 10 celów na rodzinę (160), z puli TGT. Konfiguracja celu losowana z siatki rodziny.
- **C2:** po 25 celów BABBLE, VIG, TRANS, BANANA (jak w R20), AUTO i TRANSH (150 celów).
  - AUTO: łacina, autokey literowy — przesunięcie litery i to wartość litery tekstu jawnego i − 5 (pierwsze 5 przesunięć
    losowych), potem klucz jednoalfabetowy na ciągi.
  - TRANSH: łacina, przestawienie kolumnowe szerokości 11 (losowa kolejność kolumn), potem klucz homofoniczny jak w X1;
    tokeny cięte według długości słów tekstu jawnego.
  - AUTO i TRANSH nie były oglądane w pilocie (tylko jednorazowa generacja bez cech).
- **Kalibracja zaliczona,** gdy spełnione są trzy warunki:
  - trafienia C1 ≥ 0,75;
  - fałszywi zwycięzcy C1 ≤ 0,05;
  - fałszywi zwycięzcy C2 ≤ 0,05.
- **Decyzja:**
  - ZGODNY Z PROFILEM: <rodzina> — jest zwycięzca, kalibracja zaliczona, a rodzina ma w C1 ≥ 7/10. Gdy zwycięzca jest
    jedną z nowych rodzin (X1, X2, S1, S2, S3), decyzja dostaje dopisek „rodzina zaprojektowana po wynikach VMS serii
    17 — wymaga niezależnego potwierdzenia” (SELF_REVIEW S10);
  - ŻADNA Z BADANYCH RODZIN — brak zwycięzcy przy zaliczonej kalibracji;
  - w pozostałych przypadkach NIEROZSTRZYGNIĘTE.
- Decyzja główna dotyczy profilu H18, uzupełniająca W18. IT2a tylko opisowo.

## 6. Przewidywania

1. C2 (H18): 0/25 celów TRANS i 0/25 celów TRANSH wygrywa; łącznie fałszywi zwycięzcy C2 ≤ 7/150.
2. C1 (H18 i W18): trafienia ≥ 0,75 i fałszywi zwycięzcy ≤ 8/160 — kalibracja zaliczona w obu profilach.
3. VMS (H18): ŻADNA Z BADANYCH RODZIN.
4. VMS (W18): ŻADNA Z BADANYCH RODZIN.
5. Na VMS F16 leży w zakresie replik co najmniej jednej z rodzin S1–S3 (wybranej konfiguracji) w profilu H18.
6. Najlepsza adekwatność VMS wśród nowych rodzin jest wyższa niż wśród starych (H18).

## 7. Kolejność etapów

`check` (pule jak w serii 17, alfabety, 486 konfiguracji; bez cech VMS) → `reps` → `targets` → `calibrate` → `vms` →
`report`. Wynik każdego etapu commitowany przed następnym. W żadnym pliku wynikowym nie ma czasów; czasy są tylko w
logach i cache.
