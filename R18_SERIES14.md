# Rejestracja R18 — seria 14: związek rysunku rośliny z tekstem strony w zielniku VMS

Data: 2026-12-11. Rejestracja przed kodem serii 14; bramka jak w seriach 8–13 (commit rejestracji jest przodkiem commitu
kodu, tekst zarejestrowany jest bajtowym prefiksem pliku, czyste katalogi kodu na starcie etapu, skróty danych).
Wejście: projekt `docs/s14_proposal/R18_DRAFT.md`, decyzja właściciela repozytorium („najpierw B”, 2026-12-11). Część A
(turniej mechanizmów szyfru) będzie osobną serią. Seria 14 nie zawiera próby odczytu.

## 0. Co wiem przed rejestracją (ujawnienie)

- Wektory obrazów z serii 7 (`results/series7/illustrations/features.npz`, SHA-256 `d8504e35…f6e77`;
  `features_meta.json`, SHA-256 `99c6cea2…e923fa2`; commit 883fcf0): DINOv2-small, rewizja
  `ed25f3a31f01632728cabb09d1542f84ab7b0056`, obrazy IIIF Beinecke 512 px. Dla 119 stron sekcji H mam wektor całej strony
  (`dino_full`) i wektor wycinka rośliny (`dino_crop`). Kalibracja E-CAL-1 serii 7: wektory grupują ten sam rodzaj rośliny
  (recall@10 0,51 wobec 0,054 w zerze).
- Sprawdzone przed rejestracją (bez żadnego testu związku obraz–tekst): wszystkie 119 stron ma tekst w ZL3b. Warstwy
  (język Currier × ręka): A/1 — 91, B/2 — 20, B/5 — 6, ?/3 — 1, B/3 — 1. Składki: A 15, B 14, C–G po 16, Q 5, H 3, O 2.
- Zdjęcia w starym repo właściciela to eksport PDF z Yale (214 obrazów z etykietą folio). W serii 14 ich nie używam.
- Wyniki serii 1–13 są znane (H11: słownictwo zależy od sekcji; efekty krawędzi wiersza; ręce Davis; składki).

## 1. Pytanie i hipotezy

Czy strony o podobnych rysunkach roślin mają podobny tekst ponad to, co tłumaczą język Currier, ręka, składka i
bliskość stron? H1: tak (tekst niesie informację skorelowaną z rysunkiem). H0: nie.

## 2. Dane i cechy (zamrożone)

- Strony: 119 rekordów `pool == "VMS-H"` z `features_meta.json` (kolejność wierszy w `features.npz` = kolejność
  rekordów). Atrybuty strony z ZL3b: język (`$L`), ręka (`$H`), składka (`$Q`), indeks w kolejności folio.
- Obraz (główny): `dino_crop` po normalizacji L2; podobieństwo = kosinus. Pomocniczy: `dino_full`.
- Tekst strony: tokeny ZL3b strony (bez UNK). Reprezentacje:
  - **T1 (główna):** TF-IDF typów słów po usunięciu 50 najczęstszych typów **korpusu, który jest testowany** (VMS albo
    wariant kontrolny, wszystkie strony wszystkich sekcji); IDF = log(N stron korpusu / df). Kosinus.
  - T2: zbiór pierwszych tokenów akapitów strony (linia z `para_start`). Jaccard.
  - T3: profil bigramów glifów wewnątrz słów (z granicami słowa), TF-IDF jak T1, bez usuwania. Kosinus.
- Pary dozwolone w S-A/S-B: strony z **różnych składek** i z **tym samym językiem Currier** (A albo B; strona „?”
  nie wchodzi do par).

## 3. Statystyki

- **S-A (główna):** korelacja Spearmana podobieństwa obrazów i podobieństwa tekstu T1 na parach dozwolonych.
- **S-B:** dla każdej strony i z co najmniej 5 dozwolonymi partnerami: j* = partner najbardziej podobny wizualnie;
  r_i = odsetek dozwolonych partnerów j, dla których sim_T1(i, j) < sim_T1(i, j*), plus połowa remisów. S-B = średnia r_i.
- **Zero:** permutacja przypisania wektorów obrazu do stron w obrębie warstw (język × ręka; warstwy jednoelementowe stoją
  w miejscu); 10 000 permutacji (`S14-PERM`); p = (1 + #{null ≥ obs}) / (1 + n). Atrybuty par (składka, język) zostają
  przy tekście.
- **Decyzja na T1:** Holm po S-A i S-B, α = 0,01. T2, T3 i `dino_full` — wyniki pomocnicze, bez decyzji.
- **Analiza czułości (opis):** częściowa korelacja Spearmana na wszystkich parach tego samego języka, z kontrolą
  bezwzględnej odległości indeksu folio i wskaźnika tej samej składki.

## 4. Kalibracja (wymagana przed decyzją na VMS)

- **K1 — fałszywe alarmy:** 1000 ziaren (`S14-K1|i`). Tokeny 119 stron H są tasowane między stronami w obrębie warstw,
  z zachowaniem liczby tokenów na stronę i struktury wierszy (pozostałe strony VMS bez zmian). S-A i S-B z 1000 permutacji
  każde. Wymaganie: siła wg R16 A1 (dwie osie, α = 0,01) co najmniej OGRANICZONA dla obu statystyk.
- **K2 — tekst z reguł bez treści:** 200 ziaren (`S14-K2|i`) generatora samokopiowania na strukturze wszystkich stron
  VMS w kolejności folio (te same długości wierszy, tokeny UNK w tych samych miejscach). Każdy token: z p = 0,9 kopia
  losowego tokenu z ostatnich 10 wygenerowanych wierszy, zmodyfikowana z p = 0,5 jedną operacją z tabeli edycji
  (wstawienie, usunięcie, zamiana glifu) wyestymowanej z par typów VMS o odległości edycyjnej 1 (wśród 2000 najczęstszych
  typów), losowanej proporcjonalnie do częstości; z p = 0,1 losowanie z rozkładu typów VMS języka strony. Pierwsze 3
  wiersze każdej sekcji: losowanie z rozkładu typów. Generator nie widzi obrazów. Wymaganie jak w K1.
- **K3 — moc:** 1000 ziaren na wariant (`S14-K3|k|m|i`). Strony H dzielone są k-średnimi na `dino_crop` (k ∈ {10; 20},
  scikit-learn, `n_init = 10`, `random_state` z ziarna). Do tekstu każdej strony wstawiany jest m razy (m ∈ {1; 2; 3}),
  w losowe pozycje, token „nazwa” wspólny dla grupy (ciąg spoza słownika VMS). Wynik: moc S-A i S-B (Holm, α = 0,01) z 1000
  permutacji.

## 5. Decyzja

- **ZWIĄZEK OBRAZ–TEKST WYKRYTY** — p_Holm < 0,01 dla S-A i dla S-B na VMS, a K1 i K2 spełniają wymaganie.
- **NIEWYKRYTY** — któraś z p_Holm ≥ 0,01, a moc K3 dla (k = 20, m = 2) ≥ 0,8, przy zaliczonych K1 i K2. Wniosek: „brak
  związku wykrywalnego z mocą X; nie wyklucza słabszego związku”.
- **NIEROZSTRZYGNIĘTE** — w pozostałych przypadkach, w tym gdy K1 lub K2 niezaliczone.
- Wykrycie nie jest odczytem. Przy wykryciu raport podaje opisowo 20 par stron z innych składek o największym iloczynie
  rang podobieństwa obrazu i T1 oraz ich wspólne typy (kandydaci do dalszej analizy, bez interpretacji).

## 6. Przewidywania (przed obliczeniem)

1. K1: siła ZWALIDOWANA dla S-A i S-B.
2. K2: siła ZWALIDOWANA (brak pozornego związku między składkami).
3. K3: moc ≥ 0,8 dla (k = 20, m = 2); dla m = 1 < 0,8.
4. VMS: S-A dodatnia, ale p_Holm ≥ 0,01; decyzja NIEWYKRYTY.
5. T2 i T3: p > 0,05.

## 7. Wniosek końcowy projektu

Bez zmiany reguły z R17 §6 (wniosek 2). Seria 14 dodaje ustalenie o związku obraz–tekst, nie o strukturze.

## 8. Etapy, bramka, odtworzenie

`python -m analysis.run_series14 --stage <etap>`: `check` (hashe wektorów, 119 stron, zgodność atrybutów z ZL3b) →
`calibrate` (K1, K2, K3) → `vms` (S-A, S-B, T2, T3, `dino_full`, analiza czułości; wymaga zacommitowanej kalibracji) →
`report`. `PYTHONHASHSEED=0`; cache w `results/series14/cache/`; `tools/reproduce_series14.sh`; pełny `pytest`.

## Odstępstwa

(dopisywane poniżej)

**D1 (2026-12-11 ok. 04:05 UTC; po etapie `calibrate`, przed etapem `vms` — wyniku S-A/S-B na VMS nie znam).**
K2 z 200 ziarnami ma za małą rozdzielczość dla osi tolerancji 2α: już 1/200 alarmów daje CP górną 0,0275 > 0,02, a 0/200
tylko 0,0183. Rejestracja tego nie przeliczyła (błąd projektu, `negative_results/IMPLEMENTATION_ERRORS_S14.md`). Wynik
K2: S-A 0/200 (ZWALIDOWANA), S-B 2/200 (NIEROZSTRZYGNIĘTA) — K2 niezaliczona.
Zmiana: (1) **decyzja główna zostaje według §5 bez zmian** (K2 z 200 ziaren; przy niezaliczonej K2 wynik może być tylko
NIEROZSTRZYGNIĘTE); (2) dodatkowo — **decyzja uzupełniająca**: K2 rozszerzona do 1000 ziaren (te same rodziny ziaren
`S14-K2|i`, i = 200…999, ten sam generator); jeśli K2 na 1000 ziarnach ma siłę co najmniej OGRANICZONA dla S-A i S-B,
decyzja uzupełniająca stosuje §5 z tą K2. Raport podaje obie decyzje i nazywa uzupełniającą wprost „wg D1”.
