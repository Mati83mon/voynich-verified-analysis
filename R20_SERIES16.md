# Rejestracja R20 — seria 16: turniej historycznych mechanizmów zapisu wobec profilu VMS

Data: 2026-12-18. Rejestracja przed commitem kodu serii 16. Bramka jak w seriach 8–15: commit rejestracji jest przodkiem
commitu kodu, tekst zarejestrowany jest bajtowym prefiksem pliku, katalogi kodu są czyste na starcie etapu, skróty danych
się zgadzają.

Wejście:
- projekt `docs/s16_proposal/TOURNAMENT_DRAFT.md`;
- przegląd własny `docs/s16_proposal/SELF_REVIEW.md` (P1–P13);
- decyzja właściciela repozytorium („przejdź do s16”, 2026-12-18).

Seria 16 nie zawiera próby odczytu. Zwycięstwo rodziny oznaczałoby tylko, że generator tej rodziny odtwarza profil
statystyczny VMS. Nie byłby to dowód mechanizmu ani odczyt.

## 0. Co wiem przed rejestracją (ujawnienie)

- **Seria 7, część D** (podział 1912, liczenie cech w przedziałach 95%):
  - 7 rodzin odtwarzało najwyżej 4/16 cech F1–F16;
  - efektów wiersza F9–F12 nie odtworzył żaden generator;
  - wartości F1–F16 VMS TEST z podziału 1912 są w `results/series7/ppc.json`.
- **Seria 10:** DIPL-15 najwyżej 5/16.
- **Serie 14–15:** obraz rośliny a tekst, decyzje NIEROZSTRZYGNIĘTE.
- **Podział po bifoliach (seria 13):** TRAIN 18 916 tokenów, TEST 15 910.
  - Inwentarz jednostek glifów TRAIN (udział ≥ 0,1%): 22.
  - Σ (jednostki + bigramy jednostek): 314 ciągów.
  - F1–F16 VMS na tym podziale nie są policzone.
- **Prototyp (przegląd własny, ostatni akapit):**
  - kod `methods/s16_mechanisms.py` napisałem i uruchomiłem przed tą rejestracją: 14 konfiguracji, 3 pary C1, 4 typy C2;
  - sprawdzałem tylko czas, liczby tokenów i wierszy, a także obejrzałem po kilka tokenów;
  - cech żadnej próbki nie liczyłem;
  - kod wchodzi do repozytorium dopiero w commicie po rejestracji.
- **Rozmiary tekstów jawnych (słowa):**
  - repliki: LAT 23 567, ITA 33 409, DEU 190 247, HEB 28 981, ARA 31 303;
  - cele C1 (teksty odłożone): LAT-D 61 147, ITA 68 192, DEU 201 722, HEB 39 813, ARA 109 883.

## 1. Pytanie

Czy któraś z 11 rodzin mechanizmów zapisu, zastosowana do tekstu w znanym języku i dopasowana na VMS TRAIN, odtwarza
profil VMS TEST wyraźnie lepiej niż pozostałe i adekwatnie w wartościach bezwzględnych?

Kalibracja ma odpowiedzieć na dwa pytania:
- czy procedura wskazuje prawdziwą rodzinę, gdy ją znamy (C1);
- czy nie wskazuje zwycięzcy, gdy żadna rodzina nie jest prawdziwa (C2).

## 2. Dane (zamrożone)

- **VMS:** ZL3b (główna), IT2a (tylko opis), jednostki `P`, podział po bifoliach (`data/split/bifolium_split.json`).
- **Rozkłady długości wierszy i akapitów:** z VMS TRAIN.
- **Pseudo-sekcje i pseudo-ręce:** udziały z VMS TRAIN dla próbek rozmiaru TRAIN, z VMS TEST dla próbek rozmiaru TEST.
- **Teksty jawne:**
  - repliki: `controls.languages.plaintext_stream(lang)`;
  - cele C1: LAT → `methods.lm_audit.model_words("LAT-D")`, pozostałe → `controls.languages.lm_corpus(lang)`.
- Przed etapem `reps` funkcja `normalise_check` sprawdza, że każda litera mieści się w alfabecie i w tabeli wartości.

## 3. Elementy wspólne

Wszystko w `methods/s16_mechanisms.py` (`Ctx16`), oszacowane na VMS TRAIN po bifoliach.

- **Σ:** 22 jednostki (`cth|ckh|cph|cfh|ch|sh|.`, udział ≥ 0,1%) w kolejności częstości, po nich bigramy sąsiednich
  jednostek wewnątrz słów, też w kolejności częstości. Odwzorowanie liter na Σ to losowa bijekcja na pierwsze |A|
  ciągów, nowa w każdej próbce.
- **Fabryka kodów CW:** pula K różnych kodów, rosnąco według długości w jednostkach (remisy losowo). Pula jest
  przydzielana pozycjom według malejącej częstości w tekście źródłowym.
  - `RAND`: długość z rozkładu długości typów VMS TRAIN, jednostki niezależnie według ich częstości.
  - `SLOT`: łańcuch Markowa 1. rzędu na typach VMS TRAIN (wygładzanie +0,5, stany początku i końca, ≤ 15 jednostek).
  - Mniej niż K kodów po 50·K losowaniach → błąd.
- **Warstwa wiersza L = 1:** reguły krawędzi `naibbe_l.fit_edge_rules` z VMS TRAIN.
  - Pierwszy token wiersza: reguła P (akapit) albo F.
  - Ostatni token wiersza: reguła L.
- **Próbka:**
  - blok tekstu jawnego z początkiem jednostajnym w [0, |tekst| − n];
  - strumień tokenów, potem cięcie na akapity i wiersze, pseudo-grupy i warstwa L;
  - M6 i M7 tworzą wiersze same i nie są cięte ponownie;
  - każda próbka ma własny klucz i książkę kodową.
  - Ziarna: repliki `R20|<etykieta>|<część>|<r>`, cele `R20|C1|<rodzina>|<i>`, `R20|C2|<typ>|<i>`.
- **Złożoność:** wartość rodziny, +1 za `CW=SLOT`, +3 za L = 1.

## 4. Rodziny i siatki (zamrożone; definicje w kodzie są częścią rejestracji)

Każda rodzina poniżej ma też warstwę L ∈ {0, 1}.

- **M1 SYL — kod sylabiczny** (złożoność 3).
  - Siatka: LAT/ITA/DEU × B ∈ {WORD, SYL} × h ∈ {1, 3} × CW = 48.
  - Sylabizacja: jądro = ciąg samogłosek (u po q = spółgłoska). Między jądrami jedna spółgłoska idzie do następnej
    sylaby. Przy ≥ 2 spółgłoskach zwarta + l/r idzie do następnej, w pozostałych przypadkach do następnej idzie ostatnia.
- **M2 ABBR — skróty pisarskie łaciny** (złożoność 3).
  - Siatka: LAT × k ∈ {2, 3} × p_a ∈ {0,5; 1,0} × CW = 16.
  - Znaki: przedrostki prae/pre/pro/per/con/com, przyrostki orum/arum/ibus/tur/que/bus/us/um/ur/er/re/is/nt, NAS,
    SUSP (17 znaków z fabryki CW).
- **M3 CODE — kod tachygraficzny rdzeń + końcówka (a = 1) i kod jednoczęściowy (a = 0)** (złożoność 3).
  - Siatka: LAT/ITA/DEU × a ∈ {0, 1} × h ∈ {1, 3} × CW = 48.
  - Pula końcówek jest rozłączna z pulą rdzeni.
- **M4 NUM — zapis liczbowy liter** (złożoność 2).
  - Siatka: 5 języków × N ∈ {ADD, CIPH} × W ∈ {LETTER, WORD, SUM} = 60.
  - Wartości: gematria HEB, abdżad ARA, numer litery dla LAT/ITA/DEU.
  - Pięć rzędów dziesiętnych: ADD ma 10 znaków, CIPH 45.
- **M5 POLY — szyfr słowny z tablic (typ Trytemiusza; anachronizm)** (złożoność 3).
  - Siatka: 5 języków × P ∈ {1, 24} × h ∈ {1, 4} × CW = 80.
  - Jedna pula P·|A|·h kodów jest losowo dzielona na tablice.
- **M6 GRILLE — tabela i kratka (Rugg 2004), bez treści** (złożoność 4).
  - Siatka: R ∈ {36, 120} × T ∈ {VMS, RAND} × n_g ∈ {1, 3} = 16.
- **M7 SELFCIT — samokopiowanie (Timm i Schinner)** (złożoność 4).
  - Siatka: (p0, g_line) ∈ `D6_GRID` = 24.
  - Wiersze startowe pochodzą z VMS TRAIN.
- **Rodziny odniesienia**, wszystkie w Σ:
  - R1 MONO (1) — 5 języków;
  - R2 HOMO (2) — 5 języków, max(40, ⌈1,5|A|⌉) ciągów;
  - R3 POS (2) — 5 języków;
  - R4 NAIBBE (1) — LAT/ITA.
  - Razem 34 konfiguracje.

Razem 326 konfiguracji.

## 5. Profil, dopasowanie, ranking i adekwatność

- **Cechy:** `methods.ppc.features`.
  - Profil główny H = {F1–F12, F15, F16} (14).
  - Profil słowny W = {F1–F8, F15, F16} (10).
  - F13 i F14 tylko opisowo (P3).
- **Repliki:** każda konfiguracja ma 10 próbek rozmiaru TRAIN i 40 rozmiaru TEST.
- **Dopasowanie na celu TRAIN:**
  - D(c) = średnia po cechach profilu z min(|x − med| / s, 5);
  - med = mediana 10 replik TRAIN, s = max(1,4826·MAD, 10⁻³·max(1, |med|));
  - rodzina wybiera konfigurację o najmniejszym D (remis: mniejsza złożoność, potem etykieta).
- **Standaryzacja:** każda cecha dzielona przez odchylenie standardowe wszystkich replik TEST wszystkich konfiguracji.
  Wartość 0 → błąd.
- **Ranking na celu TEST:** ℓ_F = log gęstości N(x; μ, Σ_LW) celu, gdzie μ i Σ (Ledoit–Wolf, `sklearn`) liczone są z 40
  replik TEST wybranej konfiguracji.
- **Adekwatność A_F:** liczba cech profilu, dla których cel leży w [min; max] 40 replik TEST.
- **Zwycięzca:** rodzina o największym ℓ, jeśli spełnia oba warunki:
  - ℓ₁ − ℓ₂ ≥ ln 100;
  - A ≥ 12/14 (profil H) albo A ≥ 9/10 (profil W).
  - W przeciwnym razie brak zwycięzcy.
- **Opis dla porównania z serią 7:** liczba cech F1–F16 w przedziale [q2,5; q97,5] i `methods.ppc.decide`.

## 6. Kalibracja (przed wynikiem na VMS)

- **C1 — identyfikowalność:**
  - 10 celów na rodzinę (110), konfiguracja losowana ze zwracaniem z siatki rodziny;
  - jeden klucz i jeden blok tekstu odłożonego na parę: strumień 18 916 + 15 910 tokenów, czyli pseudo-TRAIN i
    pseudo-TEST;
  - na parze pełny turniej;
  - miary: odsetek trafień na rodzinę i ogółem, odsetek fałszywych zwycięzców (inna rodzina), macierz pomyłek.
- **C2 — mechanizmy spoza turnieju:** po 25 celów typów BABBLE, VIG, TRANS i BANANA (100).
  - BABBLE: trigramy jednostek typów VMS TRAIN;
  - VIG: Vigenère z okresem 7 na LAT-D;
  - TRANS: przestawienie kolumnowe o szerokości 7 na LAT-D, długości tokenów jak w słowach;
  - BANANA: tasowanie glifów bloków VMS TRAIN.
  - Poprawny wynik: brak zwycięzcy.
- **Kalibracja zaliczona (osobno dla H i W):**
  - C1: trafienia ≥ 0,75 i fałszywi zwycięzcy ≤ 0,05;
  - C2: fałszywi zwycięzcy ≤ 0,05.
  - Raport z przedziałami CP.

## 7. Decyzja na VMS (ZL3b, TEST po bifoliach)

- **ZGODNY Z PROFILEM: <rodzina>** — wszystkie trzy warunki naraz:
  - jest zwycięzca;
  - kalibracja jest zaliczona;
  - rodzina ma w C1 ≥ 7/10 trafień.
- **ŻADNA Z BADANYCH RODZIN** — brak zwycięzcy przy zaliczonej kalibracji.
- **NIEROZSTRZYGNIĘTE** — w pozostałych przypadkach.
- Decyzja główna dotyczy profilu H, uzupełniająca profilu W. IT2a daje tylko opis.

## 8. Przewidywania

1. C1 (H): trafienia ogółem ≥ 0,75; pomyłki głównie M1 (B = WORD) ↔ M3 i R2 ↔ R3.
2. C2 (H): fałszywi zwycięzcy ≤ 5/100.
3. VMS (H): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 10/14.
4. VMS (W): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 8/10.
5. Rodzina z najwyższym ℓ na VMS (H) ma wybraną konfigurację z L = 1.
6. Opis porównawczy (przedziały 95%, F1–F16): najlepsza rodzina ≤ 8/16.

## 9. Kolejność etapów

1. `check`: kontrola alfabetów, lista konfiguracji, opis `Ctx16`. Cech VMS w tym etapie nie liczę; liczy je dopiero
   etap `vms`.
2. `reps`: repliki.
3. `targets`: cele C1 i C2.
4. `calibrate`: wymaga zacommitowanych `reps` i `targets`.
5. `vms`: wymaga zacommitowanej kalibracji.
6. `report`.

Wynik każdego etapu jest commitowany przed następnym.

## Odstępstwa

- **D1 (2026-12-18, przed commitem kodu i przed jakimkolwiek etapem):** test jednostkowy sylabizacji wykazał, że
  dosłowna reguła §4 M1 („u po q = spółgłoska”, „przy ≥ 2 spółgłoskach do następnej sylaby idzie ostatnia”) dzieli
  *quoque* na *quoq|ue*. Poprawka: dwuznak *qu* jest jedną spółgłoską, więc *quo|que*. Pozostałe reguły bez zmian.
- **D2 (2026-12-18, w trakcie etapu `reps`, przed etapami `targets`, `calibrate` i `vms`; żadna cecha VMS nie była
  policzona):** generator M7 (reguły samokopiowania z serii 7, D6) bez ograniczenia długości daje tokeny rosnące
  wykładniczo. Reguła IV dokleja do tokenu cały inny token, a wydłużone tokeny są dalej kopiowane. Skutki:
  - w 7 ukończonych konfiguracjach średnia długość tokenu wynosiła 55–136 znaków, maksimum 3013;
  - w próbie diagnostycznej jeden token miał 29 088 znaków;
  - obliczenie cech (F15, F16 — odległości Levenshteina) dla takich próbek przestało się kończyć: dwie konfiguracje
    liczyły się ponad 40 minut bez wyniku.

  Etap przerwałem. Poprawka: wynik modyfikacji M7 dłuższy niż najdłuższy token VMS TRAIN (13 jednostek) jest
  odrzucany i kopiowany jest token źródłowy bez zmian. Przedrostek wiersza (galowy / LINE_PREFIX) jest dodawany tylko
  wtedy, gdy nie przekracza tej długości. Repliki M7 liczę od nowa (7 gotowych plików usunięte). Pozostałe 268
  konfiguracji bez zmian. M7 nie jest już dokładnie generatorem D6 serii 7. Ta sama wada dotyczyła D6 w serii 7, gdzie
  dopasowanie wybrało p0 = 0,2; opisuję to w `negative_results/IMPLEMENTATION_ERRORS_S16.md`.
