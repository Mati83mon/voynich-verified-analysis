# Seria 21 — wynik pilotu: seria zamknięta przed rejestracją (2026-12-23)

## Co było planowane

Dwie rodziny lokalnego podobieństwa o sile pośredniej, dołożone do 11 rodzin turnieju serii 20 (profile H20/W20):
- **S4 NULLCIT-L:** kod z rzadkimi pustymi słowami z przeróbek sąsiednich słów, q ∈ {0,05; 0,10; 0,20};
- **S5 VARSIM-H:** kod z 12 albo 24 wariantami na rdzeń, zawsze wariant najbliższy poprzedniemu słowu.

Kod: `methods/s21_mechanisms.py`.

## Reguła pilotu (zapisana w `pilot.py` przed uruchomieniem; lekcja I5 serii 18)

Mini-kalibracja: repliki 44 nowych konfiguracji (20 TRAIN + 40 TEST), repliki 11 starych rodzin z serii 20, cele
pilotowe na ziarnach `PILOT21`: C1 po 5 na rodzinę (65), C2 po 10 na typ (60). Nowa rodzina wchodzi do rejestracji
tylko wtedy, gdy w **obu** profilach spełnia trzy warunki:
- (a) żaden cel C2 nie wygrywa jako ona;
- (b) żaden cel C1 innej rodziny nie wygrywa jako ona;
- (c) wygrywa co najmniej 3 z 5 własnych celów C1.

## Wynik (`pilot.json`)

| rodzina | profil | C2 wygrane jako rodzina | cudze C1 wygrane jako rodzina | własne trafienia (z 5) | warunki |
|---|---|---|---|---|---|
| S4 | H20 | 0 | 0 | 2 | niespełnione (c) |
| S4 | W20 | 0 | 1 (cel M3) | 3 | niespełnione (b) |
| S5 | H20 | 0 | 1 (cel S4) | 4 | niespełnione (b) |
| S5 | W20 | 0 | 1 (cel S4) | 4 | niespełnione (b) |

Obie rodziny wypadają. Bez nowych rodzin turniej serii 21 byłby powtórką serii 20, więc **serii 21 nie rejestruję**.
Nie zmieniam projektu rodzin pod wynik pilotu: każda kolejna iteracja byłaby dopasowywaniem rodzin do kalibracji.

Przyczyny widać w danych pilotu:
- S4 i S5 to dwa warianty tego samego kodu M3 z regułą podobieństwa, więc mylą się ze sobą;
- S4 z q = 0,05 to prawie czysty M3.

## Opis eksploracyjny po zamknięciu (nie rejestrowany, bez decyzji)

`tools/s21_explore.py` → `results/series21/explore_f16.json`. Bez turnieju pyta tylko, czy lokalne podobieństwo VMS (F16
z serii 20) mieści się w zakresie replik którejś konfiguracji S4 lub S5:
- tak w 14 z 44 konfiguracji;
- ale w każdej z tych 14 VMS leży poza zakresem replik w F2, F4, F8, F9–F12 i F19;
- najwyżej 6 z 17 cech profilu H20 VMS mieści się w zakresie którejkolwiek konfiguracji S4/S5.

Lokalne podobieństwo samo w sobie da się odtworzyć regułą pośredniej siły. Nie da się go odtworzyć razem z pozostałymi
własnościami VMS.
