# Seria 18 — wyniki negatywne (NS18-1…NS18-7)

Liczby z `results/series18/*.json`; omówienie: `results/series18/CONCLUSIONS_S18.md`; tabele: `results/series18/SUMMARY_S18.md`.
Twierdzenia liczbowe sprawdza `tools/s18_check_conclusions.py`.

- **NS18-1 — kalibracja niezaliczona w obu profilach, decyzja NIEROZSTRZYGNIĘTE.**
  - H18: C1 119/160 (0,744 < 0,75), C2 11/150 (> 7).
  - W18: C1 107/160, 10/160 błędnych zwycięzców (> 8).
- **NS18-2 — dołożenie 5 rodzin zepsuło kalibrację turnieju.** X1 (skróty + homofonia) wygrywa 7/25 celów Vigenère'a
  (H18). Rodziny są gorzej rozpoznawane: R3 3/10, R2 4/10, M3, S1, S3 po 5/10. Post hoc (ES18-2): ten sam turniej
  tylko z 11 starymi rodzinami przeszedłby kalibrację (H18: C1 93/110, C2 0/150).
- **NS18-3 — żadna rodzina (stara ani nowa) nie jest adekwatna na VMS** (opis, bez decyzji):
  - H18: najlepsza adekwatność 11/16 (M5), najwyższe ℓ M2 8/16;
  - W18: M2 7/12.
- **NS18-4 — rodziny złożone i rodziny lokalnego podobieństwa pasują gorzej od starych:** najlepsza adekwatność VMS
  6/16 (nowe) wobec 11/16 (stare), H18.
- **NS18-5 — lokalne podobieństwo VMS (F16) poza zakresem replik wszystkich 16 rodzin.** S3 daje go za dużo, S1 i S2 za
  mało.
- **NS18-6 — pierwsze dwie kandydatki na F18 bezużyteczne** (pilot, przed rejestracją). Entropia końcówek i entropia
  początków słów zależą od losowego klucza tak mocno, że każdy cel z przestawieniem mieścił się w zakresie homofonii.
  Kandydat lag3 był nieokreślony dla M4.
- **NS18-7 — przewidywania R22 §6: chybione 6 z 6.**

Wyniki pozytywne dla procedury:
- F18 (zależność glifów odległych o 2) usuwa pomyłkę przestawienie → homofonia: TRANS 0/25 (w serii 17 6/25);
- F18 VMS = 0,631 bita, więcej niż w replikach wszystkich szyfrów podstawieniowych pilotu (opis).
