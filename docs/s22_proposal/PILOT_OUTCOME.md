# Seria 22 — wynik pilotu: seria zamknięta przed rejestracją (2026-12-23)

## Co było planowane

Rodzina **P1 POSFORM** dołożona do 11 rodzin turnieju serii 20 (profile H20/W20). Prawdziwy tekst (LAT, ITA, DEU,
pule serii 17) jest zapisany pismem z formami pozycyjnymi liter i ligaturami brzegowymi (`methods/s22_mechanisms.py`):
- 6 najczęstszych końcówek jako jeden znak końcowy;
- opcjonalnie 4 najczęstsze początki słów jako jeden znak początkowy (PFX);
- opcjonalnie pismo spółgłoskowe (V = ABJ);
- trzy stopnie specjalizacji zestawu glifów (R): 0 — cztery niezależne klucze pozycyjne jak w R3; 1 — środek słowa bez
  glifów znaków brzegowych; 2 — rozłączne zestawy glifów brzegowych i środkowych.

Razem 72 konfiguracje. Motywacja: specjalizacja brzegów słów VMS (F19 0,516) jest wyższa niż w szyfrze z kluczami
pozycyjnymi (seria 20). Rodzina była projektowana po obejrzeniu wyników VMS serii 20.

## Reguła pilotu (jak w serii 21, zapisana w `pilot.py` przed uruchomieniem)

Repliki 72 konfiguracji P1 (20 TRAIN + 40 TEST), repliki 11 starych rodzin z serii 20, cele pilotowe `PILOT22` (C1 po 5 na
rodzinę: 60; C2 po 10 na typ: 60). P1 wchodzi do rejestracji tylko wtedy, gdy w **obu** profilach spełnia trzy warunki:
- (a) żaden cel C2 nie wygrywa jako P1;
- (b) żaden cel C1 innej rodziny nie wygrywa jako P1;
- (c) P1 wygrywa co najmniej 3 z 5 własnych celów C1.

Generacja wszystkich 72 konfiguracji na puli TGT: 0 błędów.

## Wynik (`pilot.json`)

| profil | C2 wygrane jako P1 | cudze C1 wygrane jako P1 | własne trafienia P1 (z 5) | warunki |
|---|---|---|---|---|
| H20 | 0 | 0 | 4 | spełnione |
| W20 | 0 | 0 | 2 | niespełnione (c) |

P1 nie „kradnie” celów, ale w profilu słowym rozpoznaje tylko 2 z 5 własnych celów. Reguła wymaga obu profili, więc **P1
wypada i serii 22 nie rejestruję**. Nie zmieniam reguły po wyniku: rejestracja tylko profilu H20 byłaby wyborem po
obejrzeniu danych.

## Opis eksploracyjny po zamknięciu (nie rejestrowany, bez decyzji)

`tools/s22_explore.py` → `results/series22/explore_p1.json`. Cechy VMS z serii 20 porównane z zakresem replik każdej z
72 konfiguracji P1, bez turnieju:
- F19 VMS mieści się w zakresie 19 z 72 konfiguracji (15 z R = 2, 4 z R = 1). Specjalizację brzegów VMS da się więc
  odtworzyć pismem z rozłącznymi zestawami glifów brzegowych i środkowych;
- ale te 19 konfiguracji mieści najwyżej 6 z 17 cech profilu H20;
- najlepsza konfiguracja P1 mieści 8/17 (H20; tyle samo co M2 w serii 20) i 7/13 (W20);
- F8, F11, F12, F16 i F18 VMS leżą poza zakresem wszystkich 72 konfiguracji P1, F2 poza zakresem 69, F4 66.

Tak jak w serii 21: pojedynczą własność VMS da się odtworzyć osobnym mechanizmem, ale żaden badany mechanizm nie
odtwarza ich razem.
