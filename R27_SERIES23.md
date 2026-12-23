# Rejestracja R27 — seria 23: z czego wynikają własności VMS (modele zastępcze) i replikacja dwóch twierdzeń z literatury

Data: 2026-12-23. Rejestracja przed commitem kodu serii 23. Bramka jak w seriach 8–20. Numery R25 i R26 nie zostały
użyte: serie 21 i 22 zamknięto w pilocie, przed rejestracją. Wejście: podsumowanie serii
16–22 (`docs/SUMMARY_S16_S22.md`), przegląd własny `docs/s23_proposal/SELF_REVIEW.md` (S1–S7), pilot
`docs/s23_proposal/pilot.py` → `pilot.json` (tylko pule tekstów jawnych). Seria 23 nie zawiera próby odczytu.

## 0. Ujawnienie

Patrz SELF_REVIEW S1. Kod modeli i miar (`methods/s23_models.py`) powstał przed rejestracją i wchodzi w commicie kodu
po niej.

## 1. Pytania

- **A.** Które z własności VMS odtwarza model zastępczy, który zachowuje tylko wybrane statystyki VMS TRAIN? Czy pięć
  własności z podsumowania (F2, F4, F8, F16, F19) to pięć osobnych zagadek, czy wynikają z mniejszej liczby źródeł?
- **B.** Czy na naszej transkrypcji (ZL3b, jednostki glifów serii 16) powtarzają się dwa opublikowane twierdzenia:
  wysoki odsetek par słów koniec→początek (E→S; arXiv:2604.19762) i dodatnia asymetria kierunku Δ (arXiv:2509.10573)?

## 2. Dane

VMS ZL3b, podział po bifoliach serii 13: modele części A dopasowane na TRAIN, porównanie z cechami TEST. Część B: VMS
ZL3b (całość, Currier A, Currier B wg pola $L), IT2a (opis); pule TGT serii 17 jako odniesienie (jak w pilocie).

## 3. Część A — modele zastępcze

Modele A0–A5 jak w `methods/s23_models.py`:
- A0 — jednostki i.i.d. przy długościach słów VMS;
- A1 — rozkłady jednostek na brzegach i wewnątrz słowa;
- A2 / A3 — łańcuch Markowa jednostek w słowie rzędu 1 / 2;
- A4 — słowa VMS losowane niezależnie według częstości;
- A5 — łańcuch Markowa słów rzędu 1 w wierszu.

Na model: 40 próbek wielkości VMS TEST (ziarna `R27|<model>|<r>`), cięte na wiersze i akapity rozkładami VMS TRAIN,
z pseudo-sekcjami i pseudo-rękami jak w serii 16. Cechy F1–F19 (`methods.s20_features.features`). Cechy VMS TEST
liczone z etykietą `R27|VMS|ZL3b|test`.

**Miara:** własność k jest „odtworzona” przez model, gdy wartość VMS TEST leży w [min; max] 40 próbek.

## 4. Reguła interpretacji (z góry)

Dla każdej z pięciu własności (F2, F4, F8, F16, F19) i dla F11, F12 (efekty wiersza):
- odtworzona przez A3 → „wynika z gramatyki słowa” (zależności glifów wewnątrz słowa rzędu ≤ 2);
- nie przez A3, ale przez A4 → „wynika ze słownika” (częstości całych słów);
- nie przez A4, ale przez A5 → „wynika z zależności sąsiednich słów”;
- przez żaden → „poza tymi modelami”.

To opis, nie decyzja o mechanizmie.

## 5. Część B — miary i reguła

- **E→S** i **Δ** jak w `methods/s23_models.py`.
- Dla VMS słowa to tokeny ZL3b w jednostkach glifów, pary sąsiednich słów w obrębie wiersza. Δ ma 200 replikacji
  bootstrapowych (ziarno `R27|delta|<korpus>`).
- **Replikacja E→S:** potwierdzona, gdy E→S VMS (całość) > maksimum pięciu pul (0,506).
- **Replikacja Δ:** potwierdzona, gdy Δ VMS > 0, dolna granica przedziału 95% > 0 i Δ VMS > maksimum pięciu pul
  (0,0015).

## 6. Przewidywania

1. A3 odtwarza F2, F4 i F19.
2. A3 nie odtwarza F16 ani F8.
3. A4 nie odtwarza F16.
4. A5 nie odtwarza F16.
5. E→S VMS > 0,506 (replikacja potwierdzona).
6. Δ VMS: replikacja potwierdzona.

## 7. Kolejność

`surrogates` (część A, z cechami VMS TEST) → `literature` (część B) → `report`. Wynik każdego etapu commitowany przed
następnym.
