# Rejestracja R30 — seria 27: kształty atramentu VMS a datowane rękopisy ośmiu pism

Data: 2026-12-25. Rejestracja przed commitem kodu analizy serii 27. Bramka jak w seriach 8–26. Wejście: przegląd
własny `docs/s27_proposal/SELF_REVIEW.md` (S1–S16), pilot `docs/s27_proposal/pilot.py` → `pilot.json`, `montage.png`,
dane `data/s27/pool.json` (SHA-256 `b1c661d5d6e084e7872bca92fb71f2c1c24d8782d7e3a339df321e7cf766c52e`, commit
`8607630`). Seria 27 nie zawiera próby odczytu.

## 0. Ujawnienie

SELF_REVIEW S1. Moduły `methods/s27_embed.py`, `methods/s27_synth.py`, runner `analysis/run_series27.py`, raport i
testy powstały przed rejestracją (pilot używa dwóch pierwszych) i wchodzą w commicie kodu po niej. Żadnej odległości
między VMS a pulą nie policzono.

## 1. Pytanie

Czy kształty atramentu VMS (ręce 2 i 3, strony gęstego tekstu) mieszczą się w zakresie którejś z ośmiu tradycji pisma
rękopisów, tak jak mieszczą się w nim odłożone rękopisy tej tradycji? Czy któryś rękopis puli jest pod tym względem
podobny do VMS tak jak VMS sam do siebie?

## 2. Dane

- Pula: 8 tradycji pisma — LAT (16; 8 Watykan, 8 Heidelberg), GRC 16, HEB 16, ARA 15, SYR 16, ARM 16, ETH 12, SLA 16 —
  razem 123 rękopisy po 4 strony tekstu; reguły w `tools/s27_build_pool.py`. Daty: SELF_REVIEW S3 (część niedatowana).
- VMS: 40 stron z ≥ 250 słowami akapitów w ZL3b (ziarno `R30|POOL|VMS`), Beinecke IIIF.
- Pisma wymyślone: 20 pism × 4 strony (`methods/s27_synth.py`, ziarna `R30|SYN|…`).

## 3. Jednostki i podział

- Rękopis = 4 strony. VMS: 10 pseudo-rękopisów po 4 kolejne strony po sortowaniu według ręki ($H w ZL3b), potem
  kolejności kart.
- Każda tradycja: połowa rękopisów referencyjna (R, ⌊n/2⌋), reszta odłożona (Q); ziarna `R30|SPLIT|<tradycja>|<grupa>`;
  LAT warstwowo według biblioteki (4 + 4 w R).
- Zbiór referencyjny tradycji: fragmenty jej rękopisów R, podpróbkowane do równej liczby we wszystkich tradycjach
  (minimum z tradycji, najwyżej 9600; ziarno `R30|REF|<tradycja>`).

## 4. Fragmenty i cechy

- `methods/s27_glyphs.py`: obraz zmniejszony do najwyżej 2500 px dłuższego boku, region strony (reguła białe/czarne +
  stała ramka 4% / 4% / 18% dół), tło wyrównane, Otsu, składowe spójne, h_med, reguły rozmiaru, wycinek 56 × 56 z
  zachowaniem względnego rozmiaru. Do 300 fragmentów na stronę (ziarno `R30|COMP|<strona>`).
- Cechy: DINOv2-small (`facebook/dinov2-small`, rewizja `ed25f3a31f01632728cabb09d1542f84ab7b0056`), wyjście CLS,
  wektory jednostkowe; odległość = 1 − podobieństwo kosinusowe.

## 5. Statystyka, kalibracja, bramki

- d_T(m): mediana po fragmentach rękopisu m odległości do najbliższego fragmentu referencyjnego tradycji T.
- τ_T: maksimum d_T po rękopisach odłożonych tradycji T.
- Przypisanie m: tradycje przyjęte A(m) = {T: d_T(m) ≤ τ_T}; puste → ŻADNA; inaczej T z A(m) o najmniejszym d_T/τ_T.
- C1 (trafność): każdy rękopis odłożony, z τ własnej tradycji liczonym bez niego (leave-one-out); trafny, gdy
  przypisany do swojej tradycji. Bramka: odsetek ≥ 0,75.
- C2a (pominięta tradycja): każdy rękopis odłożony oceniany bez swojej tradycji; fałszywe przypisanie = przypisanie do
  innej tradycji spoza par pokrewnych {GRC–COP, GRC–SLA, COP–SLA, ARA–SYR}. Bramka: odsetek ≤ 0,10.
- C2b (pisma wymyślone): 20 pseudo-rękopisów; fałszywe = przypisanie inne niż ŻADNA. Bramka: odsetek ≤ 0,05.

## 6. Decyzja dla VMS

Każdy z 10 pseudo-rękopisów VMS przypisany jak w §5 (τ ze wszystkich odłożonych). Jeśli którakolwiek bramka §5 nie
przejdzie → NIEROZSTRZYGNIĘTE (narzędzie). Inaczej:
- ZGODNY Z TRADYCJĄ T: co najmniej 8 z 10 pseudo-rękopisów przypisanych do T;
- ŻADNA Z BADANYCH TRADYCJI: co najmniej 8 z 10 przypisanych do ŻADNA;
- NIEROZSTRZYGNIĘTE: pozostałe przypadki.

## 7. Opis zarejestrowany z góry (bez wpływu na decyzję)

- ES27-1: mediana d_T/τ_T dla pseudo-rękopisów VMS (ranking tradycji) i udział tradycji wśród 10 najbliższych sąsiadów
  fragmentów VMS w połączonym zbiorze referencyjnym.
- ES27-2: 40 skupień k-średnich fragmentów VMS (ziarno `R30|KMEANS`), dla każdego 8 fragmentów VMS i 8 najbliższych
  fragmentów puli z tradycją; strona HTML do oceny przez człowieka.
- ES27-3 (wyszukiwanie): τ_VMS = maksimum mediany odległości pseudo-rękopisu VMS do pozostałych 9; każdy z 123
  rękopisów puli z d_VMS ≤ τ_VMS to kandydat do obejrzenia przez człowieka; lista 10 najbliższych.
- ES27-4: trafność C1 łacińskich odłożonych osobno dla Watykanu i Heidelbergu.

## 8. Granice wniosku

- Wynik dotyczy kształtów atramentu, nie wartości znaków: zgodność kształtów z tradycją T nie znaczy, że VMS zapisano
  w języku tej tradycji ani że jego znaki mają te same wartości.
- VMS reprezentują ręce 2 i 3 (język Currier B); herbarz (ręka 1) nie wchodzi.
- Kontrola biblioteki istnieje tylko dla Watykan/Heidelberg; dla Beinecke (VMS) nie ma rękopisu kontrolnego.
- ŻADNA nie wyklucza pism spoza ośmiu tradycji ani rękopisów spoza dwóch bibliotek.
- Wniosek końcowy projektu pozostaje „2” (struktura tak, odczyt nie) niezależnie od wyniku.

## 9. Przewidywania (oceniane po wyniku)

1. C1 spełniona.
2. C2a spełniona.
3. C2b spełniona.
4. Decyzja: ŻADNA Z BADANYCH TRADYCJI.
5. ES27-1: najbliższa tradycja (najmniejsza mediana d/τ) to LAT.
6. ES27-3: 0 kandydatów.

## 10. Kolejność

1. Commit R30 (ten plik) i `docs/s27_proposal/`.
2. Commit kodu (moduły, runner, raport, sprawdzenie wniosków, testy).
3. Etapy `check`, `extract`, `embed`, `calibrate` → commit `calibration.json`.
4. Etap `vms` → commit; potem `search`, `gallery`, `report`; sprawdzenie wniosków; odtworzenie w czystym klonie.

## Odstępstwa
