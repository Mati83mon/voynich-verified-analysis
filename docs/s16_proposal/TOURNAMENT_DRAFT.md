# PROJEKT (nie rejestracja) — turniej historycznych mechanizmów zapisu wobec profilu VMS (planowana seria 16, R20)

Status: projekt. Pierwotnie napisany jako rejestracja R19 serii 15 (2026-12-11), niezacommitowany. Po przeglądzie serii 14
właściciel repozytorium wybrał najpierw poprawiony test rysunek–tekst (seria 15, R19). Ten tekst wróci jako rejestracja
R20 po przeglądzie; numery R19/„seria 15” w tekście niżej należy czytać jako R20/„seria 16”. Nic z poniższego nie było
liczone.

Data: 2026-12-11. Rejestracja przed kodem serii 15; bramka jak w seriach 8–14 (commit rejestracji jest przodkiem commitu
kodu, tekst zarejestrowany jest bajtowym prefiksem pliku, czyste katalogi kodu na starcie etapu, skróty danych).
Wejście: część A projektu `docs/s14_proposal/R18_DRAFT.md` §7 i zgoda właściciela repozytorium na serię 15 (2026-12-11).
Seria 15 nie zawiera próby odczytu. Zwycięstwo rodziny w turnieju oznaczałoby tylko tyle, że generator tej rodziny
odtwarza profil statystyczny VMS. Nie byłby to dowód mechanizmu ani odczyt.

## 0. Co wiem przed rejestracją (ujawnienie)

- Seria 7 (część D, podział 1912): 7 rodzin generatorów (język, homofonia, szyfr pozycyjny, Naibbe, Naibbe-L,
  samokopiowanie, hybryda) odtwarzało najwyżej 4/16 cech F1–F16 VMS TEST. Seria 10: DIPL-15 najwyżej 5/16. Efektów wiersza
  (F9–F12) nie odtworzył żaden generator. Wartości F1–F16 VMS TEST (podział 1912) są opublikowane w `results/series7/ppc.json`.
- Seria 13: podział TRAIN/TEST po bifoliach (`data/split/bifolium_split.json`, ziarno 2027). Sprawdziłem przed rejestracją
  tylko rozmiary: TRAIN 18 916 tokenów (2268 wierszy), TEST 15 910 (1851 wierszy). Na tym podziale nie liczyłem F1–F16.
- Inwentarz jednostek glifów (wyrażenie `cth|ckh|cph|cfh|ch|sh|.`) w ZL3b TRAIN po bifoliach, udział ≥ 0,1%: 22 jednostki
  (o, e, y, a, d, i, ch, l, k, r, n, q, t, sh, s, p, ckh, m, cth, f, cph, h).
- Pomiar czasu: `methods.ppc.features` na VMS TEST (podział 1912) trwa ok. 0,75 s. Wartości nie oglądałem (są już znane
  z serii 7).
- Rozmiary tekstów jawnych (słowa): `plaintext_stream` LAT 23 567, ITA 33 409, DEU 190 247, HEB 28 981, ARA 31 303;
  teksty odłożone: LAT-D (`methods.lm_audit.model_words("LAT-D")`) 61 147, `lm_corpus` ITA 68 192, DEU 201 722,
  HEB 39 813, ARA 109 883 (LAT `lm_corpus` = Pliniusz, 8 998 słów, za mały na parę TRAIN+TEST).
- Seria 14: decyzja główna NIEROZSTRZYGNIĘTE, uzupełniająca NIEWYKRYTY (związek rysunku z tekstem).

## 1. Pytanie

Czy któraś z historycznie poświadczonych rodzin mechanizmów zapisu, zastosowana do tekstu w znanym języku i
dopasowana na VMS TRAIN, odtwarza profil VMS TEST (F1–F16) lepiej niż pozostałe? Czy sama procedura turnieju wskazuje
prawdziwą rodzinę, gdy odpowiedź jest znana (kalibracja C1)? Czy nie wskazuje fałszywie zwycięzcy, gdy żadna rodzina nie
jest prawdziwa (C2)?

## 2. Dane (zamrożone)

- VMS: ZL3b (główna), IT2a (tylko opis), jednostki `P` jak w seriach 1–14; podział po bifoliach z serii 13.
- Rozkłady długości wierszy i liczby wierszy w akapicie: z VMS TRAIN. Pseudo-sekcje i pseudo-ręce
  (`controls.corpora_s7.assign_pseudo_groups`): udziały grup z VMS TRAIN dla próbek rozmiaru TRAIN, z VMS TEST dla próbek
  rozmiaru TEST.
- Teksty jawne replik: `controls.languages.plaintext_stream(lang)`. Teksty jawne celów kalibracji C1/C2 (odłożone, inny
  tekst tego samego języka): LAT → LAT-D, pozostałe → `controls.languages.lm_corpus(lang)`.

## 3. Elementy wspólne

- **Σ (ciągi znaków):** 22 jednostki VMS TRAIN (udział ≥ 0,1%) w kolejności częstości, potem bigramy sąsiednich jednostek
  wewnątrz słów VMS TRAIN (oba elementy z tych 22) w kolejności częstości. Odwzorowanie liter alfabetu A na Σ: losowa
  bijekcja liter na pierwsze |A| elementów Σ (nowa w każdej próbce).
- **Fabryka kodów CW** (rodziny z kodami): pula K różnych kodów, posortowana rosnąco według długości (remisy losowo),
  przydzielana pozycjom według malejącej częstości w tekście źródłowym (krótsze kody dla częstszych pozycji). Kody różne
  od ciągów liter z Σ.
  - `RAND`: długość w jednostkach losowana z rozkładu długości typów VMS TRAIN (typy zawierające wyłącznie 22 jednostki),
    jednostki niezależnie według częstości jednostek w tokenach VMS TRAIN.
  - `SLOT`: łańcuch Markowa 1. rzędu nad 22 jednostkami ze stanami początku i końca, oszacowany na typach VMS TRAIN
    (każdy typ raz, wygładzanie +0,5); kody dłuższe niż 15 jednostek odrzucane.
  - Jeśli po 50·K losowaniach pula ma mniej niż K kodów — błąd (bez wartości domyślnej).
- **Warstwa wiersza L** (L = 1): reguły krawędzi `analysis.naibbe_l.fit_edge_rules` oszacowane na VMS TRAIN (po
  bifoliach), stosowane jak w `naibbe_l.build` (pierwszy token wiersza: reguła P w wierszu otwierającym akapit, F w
  pozostałych; ostatni token wiersza: reguła L), ale z generatorem losowym próbki. L = 0: brak warstwy.
- **Złożoność** (rozstrzyganie remisów w `methods.ppc.decide`): liczba podana przy rodzinie, +1 dla `CW=SLOT`, +3 dla L = 1.
- **Próbka:** strumień tokenów z bloku tekstu jawnego (początek jednostajnie z [0, |tekst| − n]; n = liczba tokenów próbki,
  co wystarcza, bo każda rodzina daje ≥ 1 token na słowo), cięcie na akapity i wiersze rozkładami z VMS TRAIN
  (`analysis.controls.reline`), pseudo-grupy, warstwa L. Rodziny M6 i M7 tworzą wiersze same (z tymi samymi rozkładami) i
  nie są ponownie cięte; ostatni wiersz skracany do dokładnie n tokenów. Każda próbka ma własny klucz, książkę kodową i
  blok tekstu. Ziarno: `R19|<etykieta konfiguracji>|<część>|<r>`.

## 4. Rodziny (zamrożone siatki)

Etykieta konfiguracji: `<rodzina>|<język lub ->|<parametry>|CW=<…>|L=<0/1>`.

- **M1 SYL — kod sylabiczny** (złożoność 3; LAT, ITA, DEU). Sylabizacja: samogłoski LAT/DEU {a, e, i, o, u, y}, ITA
  {a, e, i, o, u}; „u” po „q” jest spółgłoską; jądro = maksymalny ciąg samogłosek; spółgłoski między jądrami: 1 → do
  następnej sylaby; ≥ 2 → jeśli dwie ostatnie to zwarta {b, c, d, f, g, k, p, t} + {l, r}, obie do następnej, reszta do
  poprzedniej; w przeciwnym razie ostatnia do następnej, reszta do poprzedniej; spółgłoski początkowe do pierwszej,
  końcowe do ostatniej sylaby; słowo bez samogłoski = jedna sylaba. Książka kodowa: typy sylab tekstu źródłowego, h kodów na
  typ, homofon wybierany jednostajnie przy każdym wystąpieniu. Granica: B=WORD (token = sklejone kody sylab słowa) lub
  B=SYL (token = kod jednej sylaby). Siatka: B {WORD, SYL} × h {1, 3} × CW {RAND, SLOT} × L {0, 1} × 3 języki = 48.
- **M2 ABBR — skróty pisarskie łaciny** (złożoność 3; tylko LAT). Znaki: przedrostki (najdłuższe dopasowanie, reszta ≥ 2
  litery) prae/pre → PRAE, pro → PRO, per → PER, con/com → CON; przyrostki (najdłuższe dopasowanie, rdzeń ≥ 1 litera)
  orum → o+RUM, arum → a+RUM, ibus → i+BUS, tur → TUR, que → QUE, bus → BUS, us → US, um → UM, ur → UR, er → ER,
  re → RE, is → IS, nt → NT; gdy brak przyrostka, a słowo kończy się na m lub n — litera usunięta, znak NAS; zawieszenie:
  rdzeń dłuższy niż k liter skracany do k liter + znak SUSP. Słowo ≥ 4 litery skracane z prawdopodobieństwem p_a, krótsze
  nigdy. Token = znak przedrostka + litery rdzenia (Σ) + SUSP + znak przyrostka/NAS. 17 znaków z fabryki CW, przydział według
  częstości znaku w tekście źródłowym przy p_a = 1. Siatka: k {2, 3} × p_a {0,5; 1,0} × CW × L = 16.
- **M3 CODE — kod tachygraficzny (typ not tyrońskich) i kod jednoczęściowy** (złożoność 3; LAT, ITA, DEU). a=1: słowo =
  rdzeń + końcówka (najdłuższe dopasowanie z listy, rdzeń ≥ 2 litery; inaczej końcówka pusta); token = kod rdzenia
  (h homofonów) + kod końcówki (osobna pula; pusta końcówka bez kodu). a=0: token = kod całego słowa (h homofonów).
  Końcówki: LAT {ibus, orum, arum, ntur, tur, mus, que, unt, ant, ent, us, um, is, es, em, am, ae, as, os, at, it, et, ur,
  er, re, a, e, i, o, u}; ITA {zione, zioni, mente, ando, endo, are, ere, ire, ato, ata, ati, ate, ito, ita, ano, ono, o,
  a, i, e}; DEU {ungen, schaft, heit, keit, lich, ung, en, er, es, em, et, st, e, n, s, t}. Siatka: a {0, 1} × h {1, 3} ×
  CW × L × 3 języki = 48.
- **M4 NUM — zapis liczbowy liter** (złożoność 2; LAT, ITA, DEU, HEB, ARA). Wartości: HEB gematria (א 1 … ט 9, י 10 … צ 90,
  ק 100 … ת 400); ARA abdżad (ا 1, ب 2, ج 3, د 4, ه 5, و 6, ز 7, ح 8, ط 9, ي 10, ك 20, ل 30, م 40, ن 50, س 60, ع 70, ف 80,
  ص 90, ق 100, ر 200, ش 300, ت 400, ث 500, خ 600, ذ 700, ض 800, ظ 900, غ 1000; ء أ إ آ → 1, ؤ → 6, ئ → 10, ة → 5, ى → 10;
  inna litera → błąd); LAT/ITA/DEU: numer litery w alfabecie. Zapis N=ADD: dla rzędów od najwyższego cyfra d = 5q + s,
  znak PIĘĆ_rzędu q razy, znak JEDEN_rzędu s razy (tysiące: JEDEN_k); N=CIPH: jeden znak na niezerową cyfrę w każdym rzędzie
  (9 × 3 + 1). Znaki → losowa bijekcja na pierwsze elementy Σ. Token: W=LETTER (liczba jednej litery), W=WORD (sklejone
  liczby liter słowa), W=SUM (liczba sumy wartości liter słowa; zapis stratny). Siatka: N {ADD, CIPH} × W {LETTER, WORD,
  SUM} × L × 5 języków = 60 (bez CW).
- **M5 POLY — szyfr słowny z tablic (typ Trytemiusza; anachronizm: Polygraphia 1508/1518)** (złożoność 3; 5 języków).
  P tablic, w każdej litera → h kodów; j-ta litera tekstu (bez granic słów) → kod z tablicy j mod P, homofon jednostajnie;
  token = jeden kod. Każda tablica ma własną pulę |A|·h kodów, przydział według częstości liter. Siatka: P {1, 24} ×
  h {1, 4} × CW × L × 5 języków = 80.
- **M6 GRILLE — tabela i kratka (Rugg 2004), tekst bez treści** (złożoność 4; bez języka). Tabela 3 kolumn (przedrostek,
  rdzeń, przyrostek) × R wierszy. T=VMS: komórki losowane z rozkładów części typów VMS TRAIN (token z n jednostek:
  a = ⌊n/3⌋, przedrostek = pierwsze a, przyrostek = ostatnie a, rdzeń = reszta; wagi = częstość tokenów); T=RAND: długości
  z tych samych rozkładów, jednostki niezależnie według częstości. n_g kratek, każda z przesunięciami (0, o2, o3)
  losowanymi z [0, R); wiersz tekstu używa kratki (numer wiersza mod n_g), początku s ~ U[0, R), t-ty token = komórki
  wierszy (s+t, s+t+o2, s+t+o3) mod R; pusty token pomijany. Siatka: R {36, 120} × T {VMS, RAND} × n_g {1, 3} × L = 16.
- **M7 SELFCIT — samokopiowanie (Timm i Schinner)** (złożoność 4; bez języka). Reguły z `methods.generators` (seria 7, D6),
  wiersze startowe z pierwszego akapitu VMS TRAIN (po bifoliach); wiersze zachowane (inaczej niż w serii 7, gdzie strumień
  cięto ponownie). Siatka: (p0, g_line) ∈ `D6_GRID` (12) × L = 24.
- **Rodziny odniesienia z serii 7, znaki w Σ:** R1 MONO (język przez podstawienie jednoalfabetowe; złożoność 1; 5 języków;
  odpowiednik D1/2), R2 HOMO (homofoniczny, max(40, ⌈1,5·|A|⌉) ciągów Σ, liczby homofonów jak `calibration.ciphers`;
  złożoność 2; 5 języków; D3), R3 POS (4 klucze pozycyjne I/M/F/S jak D4; złożoność 2; 5 języków), R4 NAIBBE (Greshko,
  `calibration.ciphers.encipher_k4`, ⌈n/2,5⌉ słów; złożoność 1; LAT, ITA). Każda × L {0, 1}: 10 + 10 + 10 + 4 = 34.

Razem 326 konfiguracji w 11 rodzinach.

## 5. Profil, dopasowanie i wynik rodziny

- Cechy F1–F16 (`methods.ppc.features`, etykieta = etykieta próbki). Profil słowny W = {F1–F8, F13–F16} (12 cech).
- Repliki: każda konfiguracja ma R_FIT = 10 próbek rozmiaru TRAIN (18 916 tokenów) i R_TEST = 40 próbek rozmiaru TEST
  (15 910 tokenów).
- **Dopasowanie na celu TRAIN** (VMS TRAIN albo pseudo-TRAIN): D(c) = średnia po k ∈ F1–F16 z min(|x_k − med_k| / s_k, 5),
  gdzie med_k = mediana 10 replik TRAIN, s_k = max(1,4826·MAD_k, 10⁻³·max(1, |med_k|)). Rodzina wybiera konfigurację o
  najmniejszym D (remis: mniejsza złożoność, potem etykieta). Dla profilu słownego to samo na W.
- **Wynik na celu TEST:** liczba cech k, dla których wartość celu leży w [q2,5; q97,5] 40 replik TEST wybranej konfiguracji
  (jak `count_reproduced` w serii 10): n_F (z 16) i n_F^W (z 12).
- **Zwycięzca:** `methods.ppc.decide` (≥ 13/16, przewaga ≥ 2 z regułą złożoności). Profil słowny: ta sama reguła z progiem
  ≥ 10/12.

## 6. Kalibracja (przed wynikiem na VMS)

- **C1 — identyfikowalność:** dla każdej z 11 rodzin 4 konfiguracje-cele losowane bez zwracania z jej siatki (ziarno
  `R19|C1|<rodzina>`). Dla każdej: jeden klucz i jeden blok tekstu odłożonego (§2) → strumień 18 916 + 15 910 tokenów;
  pierwsza część = pseudo-TRAIN, druga = pseudo-TEST, każda cięta na wiersze osobno (M6, M7: wiersze generowane, potem
  podział w tym samym miejscu); warstwa L jak w konfiguracji. Pełny turniej (dopasowanie na pseudo-TRAIN, wynik na
  pseudo-TEST, `decide`). Trafienie = zwycięzca jest rodziną celu. Miary: odsetek trafień na rodzinę (z 4) i ogółem (z 44),
  odsetek fałszywych zwycięzców, macierz pomyłek; osobno dla profilu pełnego i słownego.
- **C2 — mechanizmy spoza turnieju** (3 cele każdego, ziarna `R19|C2|<typ>|<i>`): BABBLE (tokeny z modelu trigramów
  jednostek typów VMS TRAIN, bez tekstu jawnego), VIG (Vigenère z kluczem 7 liter na LAT-D, litery → Σ, granice słów
  zachowane), TRANS (przestawienie kolumnowe o szerokości 7 liter bloku LAT-D, potem Σ, długości tokenów = długości słów
  oryginału), BANANA (D0 z serii 7: bloki akapitów VMS TRAIN z tasowaniem glifów). Poprawny wynik: brak zwycięzcy.
- **Kalibracja zaliczona**, jeśli: C1 ogółem ≥ 0,75 trafień i ≤ 0,10 fałszywych zwycięzców oraz C2: brak zwycięzcy w ≥ 11
  z 12 celów. Ocena osobno dla profilu pełnego i słownego.

## 7. Decyzja na VMS (ZL3b, TEST po bifoliach)

- **ZGODNY Z PROFILEM: <rodzina>** — `decide` wskazuje zwycięzcę, kalibracja zaliczona, a rodzina zwycięzcy ma w C1 ≥ 3/4
  trafień.
- **ŻADNA Z BADANYCH RODZIN** — brak zwycięzcy, kalibracja zaliczona.
- **NIEROZSTRZYGNIĘTE** — kalibracja niezaliczona albo zwycięzca z < 3/4 trafień w C1.
- Decyzja główna: profil pełny (F1–F16). Decyzja uzupełniająca: profil słowny (W). IT2a: wyniki bez decyzji.
- Raport: wybrane konfiguracje, D, n_F, n_F^W, cechy odtworzone i nie, osobno F9–F12.

## 8. Przewidywania

1. C1 ogółem ≥ 0,75 dla profilu pełnego; pomyłki głównie między M1 (B=WORD) i M3 oraz między R2 i R3.
2. C2: brak zwycięzcy w ≥ 11/12.
3. VMS, profil pełny: decyzja ŻADNA Z BADANYCH RODZIN; najlepsza rodzina ≤ 8/16.
4. VMS, profil słowny: decyzja ŻADNA Z BADANYCH RODZIN; najlepsza rodzina ≤ 9/12.
5. Konfiguracje wybrane na VMS TRAIN mają L = 1 w co najmniej 6 z 11 rodzin.

## 9. Czego seria 15 nie da

Odczytu ani klucza. Wynik ŻADNA Z BADANYCH RODZIN dotyczy tylko zarejestrowanych siatek i tekstów jawnych. Wynik ZGODNY Z
PROFILEM oznaczałby tylko kierunek do dalszych testów (np. criby), nie dowód mechanizmu.

## 10. Kolejność etapów

`check` (cechy VMS, Σ, reguły L, lista konfiguracji) → `reps` (repliki wszystkich konfiguracji) → `calibrate` (C1, C2;
wymaga zacommitowanych `check.json` i `reps.json`) → `vms` (wymaga zacommitowanej kalibracji) → `report`. Wyniki każdego
etapu commitowane przed następnym.
