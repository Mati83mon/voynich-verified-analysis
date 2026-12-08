# PROJEKT (nie rejestracja) — R17 / seria 13: podział po kartach i bifoliach, hipoteza singulionów

Status: **projekt do akceptacji**. To nie jest rejestracja: nie ma jeszcze danych wejściowych o kolejności kart ani o
strukturze składek. Rejestracja R17 powstanie dopiero po (1) akceptacji zakresu, (2) pobraniu i zahashowaniu źródeł, (3)
zapisaniu mapy kart, bifoliów i kolejności singulionowej jako pliku danych. Kod serii 13 nie istnieje.

## 0. Co wiem przed rejestracją (ujawnienie)

- Zamrożony podział TRAIN/TEST (`data/split/folio_split.json`, ziarno 1912) ma jednostkę „strona folio” (f67v1+f67v2 →
  f67v), losowaną w warstwach (sekcja, język Currier). Policzone w trakcie serii 12 (zapytanie 7 XII; utrwalone po
  raporcie: `tools/leaf_split_leakage.py` → `results/series12/exploratory/leaf_split_leakage.json`): **46 z 99 kart** ma
  recto w jednej części, a verso w drugiej (29 kart tylko w TRAIN, 24 tylko w TEST). Liczba kart rozdzielonych między części przy
  podziale po bifoliach nie jest znana (brak mapy składek w repo).
- Wyniki serii 1–12 na TEST są znane. Seria 13 nie jest więc ślepa wobec VMS. Może co najwyżej sprawdzić, czy wnioski
  przetrwają zmianę jednostki podziału.
- Hipoteza singulionów: Layfield i Davis, *Digital Medievalist* (październik 2026). Krytyka metody porządkowania:
  preprint Rodríguez Morales (Zenodo, październik 2026). Żadnego z tekstów jeszcze nie czytałem w całości. Przed
  rejestracją oba zostaną pobrane, a proponowana kolejność kart zapisana z hashem.

## 1. Część A — podział po kartach i po bifoliach (najważniejsza)

A1. Nowe podziały: (i) **karta** (recto + verso razem), (ii) **bifolium** (obie karty arkusza razem). Warstwy (sekcja,
język) jak w ziarnie 1912. Nowe ziarno zapisane w rejestracji.
A2. Powtórzenie z tymi samymi regułami decyzji, budżetami produkcyjnymi i metodą N: H1a–c, P1-sel/P2-sel (wybór markera na
TRAIN), H8b, H11, H12/P5 (pełne blokowe CV z serii 12, bloki = bifolia), P4b z kryterium C.
A3. Pytanie: czy etykiety po serii 12 zmieniają się przy podziale bez przecieku. Raport: tabela „S12 (strona) vs S13
(karta) vs S13 (bifolium)”.
A4. Kontrola przecieku: dla każdego testu z modelem uczonym na TRAIN — różnica wyniku między podziałem po stronach a po
kartach. Do tego rozkład tej różnicy przy 200 losowych podziałach po stronach (czy różnica jest większa niż zmienność
samego losowania podziału).

## 2. Część B — ciągłość na granicy stron (singuliony)

B1. Miara: lokalne podobieństwo słów między końcem strony k (ostatnie n wierszy) a początkiem strony k+1 (pierwsze n
wierszy). Wariant główny: Jaccard typów, n = 3 (zamrożone w rejestracji). Wariant wtórny: miara F16 z serii 10. Bez LSA.
B2. Kolejności: obecna oprawa; kolejność singulionowa Layfield–Davis; losowe kolejności.
B3. **Rozkład zerowy z kontrolą ręki i sekcji:** permutacje kolejności tylko w obrębie (ręka Davis, sekcja). Statystyka =
średnie podobieństwo na granicach; p = odsetek permutacji ≥ obserwowane.
B4. **Kontrola ręki dla kart sprzężonych:** podobieństwo stron sprzężonych vs stron innych bifoliów tej samej ręki i
sekcji.
B5. **Walidacja procedury na tekstach o znanej kolejności** (zarzut Rodrígueza Moralesa): rękopisy diplomatyczne z
repo pocięte na „strony” o długości VMS. Warianty: (a) tekst ciągły, (b) strony z różnych tekstów (brak ciągłości),
(c) tasowanie w wierszu. Wymaganie: procedura odróżnia (a) od (b) przy błędzie I rodzaju ≤ α na (b) i (c) (1000
ziaren, osie A1 z serii 12). Jeśli nie odróżnia, B2–B4 zostają zgłoszone jako POZA ZAKRESEM METODY.

## 3. Przewidywania (do zapisania przed obliczeniem)

Do uzupełnienia w rejestracji. Szkic: A — część wyników TRAIN→TEST (H11, H12) słabnie przy podziale po kartach; B —
procedura na tekstach o znanej kolejności odróżnia ciągłość tylko przy długich fragmentach. Na VMS wynik
nierozstrzygnięty.

## 4. Czego seria 13 nie da

Odczytu. Kolejność kart nie dostarcza mechanizmu, cribu, języka ani niezależnego weryfikatora. Najlepszy możliwy wynik
to „kolejność kart jest / nie jest wiarygodnie inna” oraz wnioski serii 1–12 sprawdzone na podziale bez przecieku.

## 5. Potrzebne dane wejściowe (przed rejestracją)

1. Mapa składek, bifoliów i kart VMS z jawnego opisu kodykologicznego (źródło, wersja, hash).
2. Przypisanie rąk (Davis) na poziomie stron lub bifoliów.
3. Kolejność singulionowa z artykułu Layfield–Davis (tabela z artykułu przepisana do pliku danych, z hashem PDF).
4. Opis procedury i wyników z preprintu Rodrígueza Moralesa (do części B5).
