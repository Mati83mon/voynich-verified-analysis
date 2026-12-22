# Błędy projektu i zdarzenia — seria 19

Każdy wpis mówi, czy przegląd własny przed rejestracją (`docs/s19_proposal/SELF_REVIEW.md`) mógł błąd złapać.

## I1 — założenie „te same cechy VMS” w ES19-1 (D1)

- **Co:** R23 §6 i S6 zakładały, że cechy VMS w seriach 18 i 19 są identyczne. Tasowania w F11, F12, F16 i F18 są
  ziarnowane etykietą zawierającą numer rejestracji, więc wartości różnią się w 3.–4. miejscu po przecinku. Kod ES19-1
  sprawdzał to założenie i przerwał etap `report`.
- **Zmiana:** D1 — ES19-1 zapisuje różnice zamiast przerywać. Decyzje (etapy `calibrate`, `vms`) bez zmian.
- **Przegląd własny:** mógł złapać. Sposób ziarnowania cech jest w `methods/ppc.py` od serii 11. Różnica F16 VMS między
  seriami 17 i 18 (−0,073 i −0,070) była widoczna w moich raportach i jej nie zauważyłem. Dobrze zadziałało za to
  przerwanie na niespełnionym założeniu zamiast cichego porównania.

## I2 — zbyt optymistyczna szansa zaliczenia H18 (S2)

- **Co:** przegląd szacował P(zaliczenia H18) > 0,95 z wartości punktowych kontrfaktu ES18-2 (93/110, 1 błędny).
  Wynik: 82/110 i 6 błędnych.
- **Przegląd własny:** mógł złapać. Kontrfakt był wybrany po obejrzeniu wyników, więc należało liczyć z dolnej granicy
  przedziału (np. Cloppera–Pearsona) i uwzględnić zmienność replik, a nie tylko celów. To ten sam typ błędu co
  optymizm przewidywań w seriach 16–18.

## I3 — usunięte nieużywane importy przed commitem kodu

- **Co:** runner serii 19 powstał z kopii runnera serii 18; trzy importy modułu generatorów zostały bez użycia (pyflakes).
- **Przegląd własny:** nie dotyczy (styl; złapane przed commitem).

## Zdarzenie — restart procesu sesji w etapie `reps`

Proces roboczy sesji został zrestartowany po 51 z 326 konfiguracji. Procesy liczące działały dalej, a pliki cache są
zapisywane atomowo. Pełna reprodukcja w czystym klonie (`reproduction_check.json`) potwierdza wyniki.
