# PROJEKT (nie rejestracja) — R18 / seria 14: czy rysunek i tekst tej samej strony są ze sobą związane?

Status: **projekt do akceptacji**. Rejestracja powstanie po akceptacji zakresu. Kod serii 14 nie istnieje. Nic z poniższego
nie było liczone na danych.

## 0. Co wiem przed rejestracją (ujawnienie)

- Seria 7 (część E) policzyła i zacommitowała wektory DINOv2-small (`facebook/dinov2-small`, rewizja
  `ed25f3a31f01632728cabb09d1542f84ab7b0056`) dla **119 stron zielnikowych VMS** (sekcja H w ZL3b) i 30 stron innych sekcji.
  Każda strona ma wektor całej strony i wektor wycinka rośliny (wycinek wg nasycenia barwy; obrazy IIIF Beinecke,
  512 px). Plik: `results/series7/illustrations/features.npz`.
- Kalibracja serii 7 (E-CAL-1): na rycinach botanicznych z nazwą rodzaju te wektory grupują ten sam rodzaj (recall@10
  0,51 wobec 0,054 w zerze). Niosą więc informację botaniczną. Związku z tekstem VMS nie badano.
- Zdjęcia w starym repo właściciela (`voynich-morphemic-decryption/images/pages`) to eksport PDF z Yale Digital
  Collections: 214 obrazów 1275 × 1650 px z etykietą folio w nagłówku (sprawdzone OCR-em na całym zbiorze). To te same
  skany Beinecke. W serii 14 służą tylko do kontroli w wyższej rozdzielczości (opcja D).
- Wyniki serii 1–13 są znane: H11 (słownictwo zależy od sekcji), efekty krawędzi wiersza, kolejność stron i bifoliów,
  ręce Davis. Właściwego testu obraz–tekst jeszcze nie było.

## 1. Pytanie

Czy strony z **podobnymi rysunkami roślin** mają **podobny tekst** w większym stopniu, niż tłumaczą to sekcja, język
Currier, ręka, składka i bliskość stron? Tekst opisujący rośliny (nazwy, cechy) powinien taki związek dawać. Tekst
wytworzony regułami bez treści, na przykład przez samokopiowanie z sąsiednich wierszy, nie powinien go dawać między
odległymi stronami.

## 2. Dane i cechy

- Strony: 119 stron H z wektorem DINOv2 (wycinek rośliny = główny, cała strona = pomocniczy).
- Tekst strony (ZL3b, tokeny bez UNK), trzy reprezentacje zapisane z góry:
  - T1 (główna) — TF-IDF typów słów, bez 50 najczęstszych typów VMS (jak w S13);
  - T2 — pierwszy token każdego akapitu strony (miejsce, gdzie w zielnikach stoi nazwa rośliny);
  - T3 — profil bigramów glifów wewnątrz słów (poziom pod-słowny, odporny na odmianę).
- Podobieństwo: kosinus dla wektorów, Jaccard dla T2.

## 3. Statystyki i zera

- **S-A (główna):** korelacja rang Spearmana między podobieństwem obrazów a podobieństwem tekstu, liczona tylko dla par
  stron z **różnych składek i tego samego języka Currier**. Wyklucza to sąsiedztwo, sesję pisania i samokopiowanie.
- **S-B:** dla każdej strony brana jest najbliższa wizualnie strona z innej składki. Statystyka to średnia ranga jej
  podobieństwa tekstowego wśród wszystkich stron z innych składek w tym samym języku.
- **Zero:** permutacja przypisania wektorów obrazu do stron w obrębie warstw (język × ręka), 10 000 permutacji;
  p jednostronne.
- **Kowarianty (analiza czułości):** regresja podobieństwa tekstu na podobieństwo obrazu z kontrolą odległości folio,
  tej samej ręki, tej samej sekcji podrzędnej; bootstrap blokowy po składkach.

## 4. Kalibracja (warunek wstępny, przed wynikiem na VMS)

- **K1 — fałszywe alarmy:** 1000 ziaren tekstu VMS, w którym słowa przetasowano między stronami w obrębie warstw (związek
  obraz–tekst zniszczony, statystyka słów zachowana). Wymaganie: odsetek p < 0,01 ma CP górną ≤ 0,02 (osie R16 A1).
- **K2 — mistyfikacja regułami:** tekst z generatora samokopiowania (Timm–Schinner, implementacja zapisana w rejestracji),
  rozłożony na strukturę stron VMS bez dostępu do obrazów; 200 ziaren. Wymaganie jak K1. Sprawdza, czy sama mechanika
  pisania nie tworzy pozornego związku przez kolejność stron.
- **K3 — moc:** do tekstu każdej strony wstawiany jest token-„nazwa”, wspólny dla stron z tej samej grupy wizualnej
  (k-średnich na wektorach, k ∈ {10; 20}), 1, 2 lub 3 razy na stronę; 1000 ziaren na wariant. Wynik: moc S-A i S-B przy
  α = 0,01 w funkcji siły wstawienia.

## 5. Decyzja

- **ZWIĄZEK OBRAZ–TEKST WYKRYTY** — p_S-A < 0,01 i p_S-B < 0,01 (Holm), K1 i K2 zaliczone.
- **NIEWYKRYTY** — p ≥ 0,01 przy mocy K3 ≥ 0,8 dla wstawienia 2× (k = 20). Wniosek: „brak śladu powtarzanych nazw przy
  podobnych roślinach, wykrywalnego z mocą X”.
- **NIEROZSTRZYGNIĘTE** — w pozostałych przypadkach.
- Wykrycie **nie jest odczytem**. Pokazuje tylko, że tekst niesie informację skorelowaną z rysunkiem. Dopiero wtedy
  pary stron o podobnych rysunkach i wspólnych słowach stają się kandydatami na criby (lista opisowa, bez interpretacji).

## 6. Przewidywania (do zapisania w rejestracji)

Szkic: K1 i K2 zaliczone; moc K3 ≥ 0,8 dopiero przy wstawieniu 3×; na VMS S-A słaby dodatni lub zerowy, wynik
NIEROZSTRZYGNIĘTE albo NIEWYKRYTY.

## 7. Opcje (do decyzji właściciela)

- **D:** powtórzenie dla wyższej rozdzielczości (zdjęcia z eksportu Yale) i dla sekcji farmaceutycznej (naczynia i
  korzenie z etykietami); wymaga nowego liczenia wektorów (torch + model z rewizją przypiętą jak w serii 7).
- **Część A (osobna seria, R19): turniej mechanizmów** — 6–8 historycznych rodzin szyfrów i kodów (szyfry słowne typu Ave
  Maria, szyfr sylabiczny, nomenklator, metody z traktatu al-Qalqashandiego, notarikon, stenografia typu not tyrońskich)
  jako generatory na znanych tekstach. Pytanie: czy któraś rodzina odtwarza cały profil VMS (E1–E4, P5b, entropia,
  budowa słów)? Większy nakład: kilka dni pracy i obliczeń.

## 8. Czego seria 14 nie da

Odczytu. Najlepszy możliwy wynik to niezależny od modeli językowych dowód, że tekst niesie treść związaną z rysunkami,
oraz lista par stron do dalszej analizy.
