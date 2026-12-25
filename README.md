# voynich-verified-analysis

Rzetelna, pre-rejestrowana analiza statystyczna tekstu Rękopisu Voynicha (Beinecke MS 408), wyłącznie na
zweryfikowanych transliteracjach (ZL3b, IT2a) i oficjalnych skanach Yale. Następca wycofanego repozytorium
`voynich-morphemic-decryption` — **errata:** [`docs/ERRATA_voynich-morphemic-decryption.md`](docs/ERRATA_voynich-morphemic-decryption.md).

**Wszystkie kroki badania po kolei (audyt → seria 27):** [`RESEARCH_LOG.md`](RESEARCH_LOG.md); historia commitów:
[`docs/COMMIT_HISTORY.md`](docs/COMMIT_HISTORY.md); audyt starego repozytorium (krok 0): [`docs/phase0_audit/`](docs/phase0_audit/).

## Status (2026-12-23, po seriach 23–25)

**Angielskie podsumowanie dla innych badaczy: [`docs/SUMMARY_EN.md`](docs/SUMMARY_EN.md)** (generowane z plików
wynikowych przez `tools/make_summary_en.py`).

- **Seria 23** (rejestracja `R27_SERIES23.md`; wnioski [`results/series23/CONCLUSIONS_S23.md`](results/series23/CONCLUSIONS_S23.md)):
  modele zastępcze uczone na VMS TRAIN rozkładają własności VMS na trzy poziomy:
  - specjalizacja brzegów słów wynika z rozkładu pierwszych i ostatnich glifów;
  - mały rozrzut długości słów wymaga kontroli długości całego słowa (łańcuchy glifów dają 2,1–3,4 wobec 1,8);
  - powtórzenia sąsiednie wynikają z zależności sąsiednich słów;
  - lokalnego podobieństwa słów i efektów wiersza nie odtwarza żaden z sześciu modeli.

  Literatura: odsetek par koniec→początek (Parisel 2026) powtarza się (VMS 0,800 wobec 0,068–0,506 w pięciu
  językach); asymetria kierunku formalnie też, ale jest znikoma.
- **Seria 24** (rejestracja `R28_SERIES24.md`; wnioski [`results/series24/CONCLUSIONS_S24.md`](results/series24/CONCLUSIONS_S24.md)):
  osiem dodatkowych języków (czeski, turecki, fiński, baskijski, starofrancuski, staroruski, wietnamski, mandaryński w
  pinyinie). Obie kalibracje zaliczone, decyzja **ŻADNA Z BADANYCH RODZIN** w obu profilach. Najbliżej jest
  mandaryński z kluczami pozycyjnymi (9/17): odtwarza budowę słowa, ale nie bogactwo słownika VMS ani zależności słów.
- **Seria 25** ([`docs/s25_proposal/FEASIBILITY.md`](docs/s25_proposal/FEASIBILITY.md)): test kształtów glifów na
  skanach jest niewykonalny prostą segmentacją (dokładna liczba słów tylko w 19% wierszy); potrzebne byłyby ręcznie
  oznaczone ramki słów.
- **Seria 26 — w toku** (rejestracja `R29_SERIES26.md`, przegląd `docs/s26_proposal/SELF_REVIEW.md`): formy
  pozycyjne znaków na skanach z ręcznych ramek. Gotowe: projekt 867 zadań (827 instancji, 40 ukrytych powtórzeń) na
  sześciu stronach, narzędzie HTML (`tools/s26_build_annotator.py`, instrukcja
  `docs/s26_proposal/INSTRUKCJA_OZNACZANIA.md`), test przeglądarkowy, przebieg na sucho z losowymi ramkami (0 z 6
  porównań istotnych). Przebieg na sucho wykrył dwa błędy projektu, poprawione przed oznaczeniami (odstępstwa D1, D2).
  Analiza ruszy po otrzymaniu oznaczeń.
- **Seria 27** (rejestracja `R30_SERIES27.md`; wnioski [`results/series27/CONCLUSIONS_S27.md`](results/series27/CONCLUSIONS_S27.md)):
  kształty atramentu VMS (ręce 2 i 3) wobec 123 rękopisów ośmiu pism z DigiVatLib i Heidelbergu (cechy DINOv2,
  wyszukiwanie najbliższych sąsiadów). Kalibracja niespełniona (C1 22,6%, C2a 95,2%, C2b 65%) — decyzja
  **NIEROZSTRZYGNIĘTE (narzędzie)**: metoda nie rozróżnia pism (efekt magnesu tradycji łacińskiej). Opisy „najbliżej
  łaciny” i „36 kandydatów” są skutkiem tej wady, nie wynikami o VMS.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po seriach 20–22 (2026-12-23; zapis historyczny)

**Podsumowanie serii 16–22 (turniej mechanizmów zapisu): [`docs/SUMMARY_S16_S22.md`](docs/SUMMARY_S16_S22.md)**
(generowane z plików wynikowych przez `tools/make_summary_s16_s22.py`).

**Seria 22 zamknięta na etapie pilotu** ([`docs/s22_proposal/PILOT_OUTCOME.md`](docs/s22_proposal/PILOT_OUTCOME.md)).
Rodzina pisma z formami pozycyjnymi liter i ligaturami brzegowymi (P1, 72 konfiguracje) nie „kradnie” celów, ale w
profilu słownym rozpoznaje tylko 2 z 5 własnych celów; zgodnie z regułą zapisaną przed pilotem — bez rejestracji.
Eksploracja (bez decyzji): pismo z rozłącznymi glifami brzegowymi osiąga specjalizację brzegów VMS (F19), ale wtedy
mieści najwyżej 6 z 17 cech VMS.


**Seria 21 zamknięta na etapie pilotu** ([`docs/s21_proposal/PILOT_OUTCOME.md`](docs/s21_proposal/PILOT_OUTCOME.md)).
Dwie rodziny lokalnego podobieństwa o sile pośredniej (S4, S5) nie przeszły zapisanej z góry mini-kalibracji: mylą się
ze sobą i z kodem M3. Turnieju nie rejestrowałem. Opis eksploracyjny (bez decyzji): lokalne podobieństwo VMS da się
odtworzyć w 14 z 44 konfiguracji, ale żadna z nich nie odtwarza jednocześnie F2, F4, F8, efektów wiersza i F19.


**Seria 20 — turniej 11 rodzin z cechą F19** (rejestracja `R24_SERIES20.md`; przegląd własny i pilot bez VMS:
[`docs/s20_proposal/`](docs/s20_proposal/)). F19 rozróżnia jeden klucz podstawienia od kluczy pozycyjnych; 20 replik
TRAIN. Wnioski: [`results/series20/CONCLUSIONS_S20.md`](results/series20/CONCLUSIONS_S20.md).

- **pierwsza skalibrowana decyzja dla profilu z efektami wiersza:** H20 (C1 92/110, 1 błędny zwycięzca, C2 1/150) —
  **ŻADNA Z BADANYCH RODZIN**. Najwyższe ℓ M2 z adekwatnością 8/17 (próg 13). Żaden ze 110 celów kalibracji nie
  dopasował się do swojej rodziny tak słabo;
- profil słowny W20 (C1 91/110, 1 błędny, C2 0/150): **ŻADNA Z BADANYCH RODZIN** (trzeci raz, po W17 i W18);
- cechy VMS, których nie odtwarza żaden generator: lokalne podobieństwo sąsiednich słów (F16), mały rozrzut długości
  słów (F2), niska entropia warunkowa glifów (F4), mało powtórzeń sąsiednich (F8), bardzo silna specjalizacja glifów na
  brzegach słów (F19 0,516 — więcej niż szyfr z kluczami pozycyjnymi);
- przewidywania R24 §7: 6 z 6.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 19 (2026-12-22; zapis historyczny)

**Seria 19 — zarejestrowana powtórka turnieju 11 rodzin z F18 na nowych ziarnach** (rejestracja `R23_SERIES19.md`;
przegląd własny: [`docs/s19_proposal/`](docs/s19_proposal/)). Sprawdza kontrfakt post hoc z serii 18: turniej bez
nowych rodzin miał przejść kalibrację. Repliki i cele policzone od nowa. Wnioski:
[`results/series19/CONCLUSIONS_S19.md`](results/series19/CONCLUSIONS_S19.md).

- **profil słowny W18 (kalibracja zaliczona: C1 84/110, 5 błędnych, C2 6/150): ŻADNA Z BADANYCH RODZIN.** Najlepsza
  adekwatność VMS 7/12 (próg 8). To drugi skalibrowany wynik „żadna” dla profilu słownego, po W17 z serii 17;
- profil główny H18: **NIEROZSTRZYGNIĘTE** — C1 82/110 (0,745) i 6/110 błędnych zwycięzców; podstawienie
  jednoalfabetowe (R1) nierozpoznane (0/10). C2 0/150;
- wybór konfiguracji zależy od ziaren replik (ta sama w 6/11 rodzin), adekwatność VMS jest stabilna (±1 w 9/11);
- przewidywania R23 §7: 3 z 6.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 18 (2026-12-20; zapis historyczny)

**Seria 18 — turniej z rodzinami złożonymi i rodzinami lokalnego podobieństwa** (rejestracja `R22_SERIES18.md`;
przegląd własny i pilot bez VMS: [`docs/s18_proposal/`](docs/s18_proposal/)). Do 11 rodzin serii 17 doszło 5 nowych
(486 konfiguracji):
- X1: skróty łacińskie + homofonia;
- X2: nomenklator;
- S1: kod z wariantami wybieranymi przez podobieństwo do poprzedniego słowa;
- S2: homofonia z wyborem homofonu podobnego do poprzedniego słowa;
- S3: kod z pustymi słowami z przeróbek sąsiednich słów.

Doszła też cecha F18 (zależność glifów odległych o 2), która ma odróżniać przestawienie od homofonii. Wnioski:
[`results/series18/CONCLUSIONS_S18.md`](results/series18/CONCLUSIONS_S18.md).

- decyzja (R22 §5): **NIEROZSTRZYGNIĘTE** w obu profilach.
  - H18: C1 119/160 (0,744), C2 11/150, w tym Vigenère → X1 7/25.
  - W18: 10/160 błędnych zwycięzców.
- F18 zadziałała: przestawienie kolumnowe 0/25 (w serii 17 6/25).
- Kalibrację zepsuło dołożenie nowych rodzin. Post hoc (ES18-2, nie decyzja): turniej 11 starych rodzin z F18
  przeszedłby kalibrację (H18: C1 93/110, C2 0/150).
- VMS (opis): żadna rodzina nie jest adekwatna (H18: najlepsza 11/16; nowe rodziny najwyżej 6/16). Lokalne podobieństwo
  F16 leży poza zakresem replik wszystkich 16 rodzin. F18 VMS = 0,631 bita, więcej niż w szyfrach podstawieniowych.
- przewidywania R22 §6: 0 z 6.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 17 (2026-12-19; zapis historyczny)

**Seria 17 — turniej mechanizmów zapisu z pulami tekstów jawnych** (rejestracja `R21_SERIES17.md`; przegląd własny i
pilot bez VMS: [`docs/s17_proposal/`](docs/s17_proposal/)). Ten sam turniej co w serii 16 (11 rodzin, 326
konfiguracji), ale:
- repliki i cele kalibracji pochodzą z pul wielu dokumentów (2–94 dokumentów na język, bez wspólnego tekstu między
  pulami);
- doszła cecha okresowości F17;
- progi adekwatności ustalono pilotem.

Wnioski: [`results/series17/CONCLUSIONS_S17.md`](results/series17/CONCLUSIONS_S17.md).

- **profil słowny W17 (kalibracja zaliczona: C1 86/110, C2 3/100): ŻADNA Z BADANYCH RODZIN.** Żaden z 326 generatorów
  nie odtwarza profilu słownego VMS (najlepsza adekwatność 6/11). Post hoc: tylko 3,6% celów prawdziwej rodziny ma
  adekwatność tak niską;
- profil główny H17 (z efektami wiersza): **NIEROZSTRZYGNIĘTE**; kalibracja nie przeszła o jednego fałszywego zwycięzcę
  (C2 6/100: przestawienie kolumnowe → homofonia). C1 89/110;
- cechy VMS poza zakresem prawie wszystkich generatorów:
  - lokalne podobieństwo sąsiednich słów (F16, 11/11);
  - rozrzut długości słów (F2), entropia warunkowa glifów (F4), powtórzenia sąsiednie (F8) — po 10/11;
  - efekty wiersza.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 16 (2026-12-18; zapis historyczny)

**Seria 16 — turniej historycznych mechanizmów zapisu** (rejestracja `R20_SERIES16.md` z przeglądem własnym
[`docs/s16_proposal/SELF_REVIEW.md`](docs/s16_proposal/SELF_REVIEW.md) przed kodem). Turniej obejmował 11 rodzin i 326
konfiguracji:
- kod sylabiczny;
- skróty łacińskie;
- kod tachygraficzny;
- zapis liczbowy (gematria/abdżad);
- szyfr słowny z tablic;
- tabela z kratką;
- samokopiowanie;
- podstawienie mono-, homofoniczne i pozycyjne;
- Naibbe.

Repliki dopasowano na VMS TRAIN, a ranking i adekwatność oceniano na VMS TEST. Wnioski:
[`results/series16/CONCLUSIONS_S16.md`](results/series16/CONCLUSIONS_S16.md).

- decyzja (R20 §7): **NIEROZSTRZYGNIĘTE** dla obu profili, bo kalibracja nie przeszła. Prawdziwa rodzina wygrywa
  ranking w 95/110 celów, ale na innym tekście jawnym spada poniżej progu adekwatności w 48/110. Test nie odróżnia złego
  mechanizmu od złego tekstu jawnego;
- VMS: żadna rodzina nie jest adekwatna (najlepsza 9/14). Najtrudniejsze dla wszystkich generatorów są lokalne
  podobieństwo sąsiednich słów (F16), powtórzenia sąsiednie (F8) i efekty wiersza (F9, F11, F12);
- odstępstwa:
  - D1 (sylabizacja) — złapane testem przed kodem;
  - D2 (wzrost tokenów w samokopiowaniu) — w trakcie replik, przed jakąkolwiek cechą VMS.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 15 (2026-12-18; zapis historyczny)

**Seria 15 — rysunek rośliny bez pisma a tekst strony** (poprawiony test serii 14 po przeglądzie; rejestracja
`R19_SERIES15.md` przed kodem). Maska oddziela roślinę od pisma (119/119 stron, 3 wyłączone za pismo w obrazie). Zero
N-CS zachowuje strukturę składek, języka, ręki i kolejności. Kontrole: K1, K-SS (wspólna struktura bez związku), K2,
5 wariantów K3. Wnioski: [`results/series15/CONCLUSIONS_S15.md`](results/series15/CONCLUSIONS_S15.md).

- decyzja (R19 §8): **NIEROZSTRZYGNIĘTE** — kontrola K2 (tekst z reguł samokopiowania) daje dla S-A 20/1000 fałszywych
  alarmów przy α = 0,01 (NIEWYSTARCZAJĄCA); K1 i K-SS ZWALIDOWANA;
- VMS: S-A −0,0153 (p 0,638), S-B 0,4846 (p 0,634) — obie przy medianie zera. Po usunięciu pisma nie ma śladu zgodności
  rysunku rośliny ze słownictwem strony; trend serii 14 niosły cechy całej strony (pismo, układ, położenie w kodeksie);
- moc pełnej reguły jest wysoka tylko dla najczystszego sygnału (ta sama „nazwa” 2 razy na stronę: 0,951); dla jednej
  „nazwy” na stronę, z odmianami, częściowej lub z niedokładnym dopasowaniem: 0,000–0,003. Brak wyniku nie wyklucza
  tekstu opisującego rośliny;
- V-CHECK: najbliższy sąsiad w wektorach rośliny był botanicznie bardziej podobny w 32 z 40 ślepych porównań (ocena
  autora analizy, nie niezależna).

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 14 (2026-12-11; zapis historyczny — test poprawiony w serii 15)

**Errata do serii 14 (2026-12-11, po przeglądzie Perplexity):** „wycinek rośliny” z serii 7 to w 118 ze 119 stron cała
strona (`results/series14/crop_check.json`; I6). Seria 14 porównała **obraz całej strony z pismem** z tekstem strony, nie
rysunek rośliny. Słaby trend może być artefaktem pisma widocznego na obrazie. Odpowiedź na przegląd:
[`docs/s14_review/REVIEW_RESPONSE.md`](docs/s14_review/REVIEW_RESPONSE.md).

**Seria 14 — rysunek rośliny a tekst strony** (rejestracja `R18_SERIES14.md` przed kodem; projekt
[`docs/s14_proposal/R18_DRAFT.md`](docs/s14_proposal/R18_DRAFT.md)). Czy strony zielnika z podobnymi rysunkami roślin
(wektory DINOv2 z serii 7, 119 stron) mają podobne słownictwo, przy wykluczeniu par z tej samej składki i permutacji w
warstwach język Currier × ręka? Wnioski: [`results/series14/CONCLUSIONS_S14.md`](results/series14/CONCLUSIONS_S14.md).

- decyzja główna (R18 §5): **NIEROZSTRZYGNIĘTE** — kontrola K2 na 200 ziarnach nie mogła osiągnąć wymaganej siły (błąd
  projektu, I1); decyzja uzupełniająca z K2 na 1000 ziarnach (odstępstwo D1, zapisane przed wynikiem VMS): **NIEWYKRYTY**;
- S-A (Spearman) 0,0758, p_Holm 0,0435; S-B 0,5802, p_Holm 0,0102 — próg 0,01 nieosiągnięty. Słaby dodatni trend,
  ani potwierdzony, ani wykluczony;
- w symulacji procedura wykrywała z mocą ≥ 0,95 konkretny model jednego wspólnego tokenu wstawionego raz na stronę w
  grupie podobnych obrazów stron (K3). To czułość techniczna, nie wykluczenie nazw roślin (errata). Pierwsze słowa akapitów
  nie łączą się z obrazem strony (S-A 0,0003).

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 13 (2026-12-09; tabela statusu serii 13 nadal obowiązuje dla wyników strukturalnych)

**Seria 13 — podział bez przecieku między kartami, kolejność bifoliów, domknięcie serii 12** (rejestracja
`R17_SERIES13.md` przed kodem; trzeci przegląd [`docs/s13_review/PERPLEXITY_REVIEW3_2026-12-08.md`](docs/s13_review/PERPLEXITY_REVIEW3_2026-12-08.md),
odpowiedź [`docs/s13_review/REVIEW_RESPONSE.md`](docs/s13_review/REVIEW_RESPONSE.md)). **Aktualny status każdego wyniku:**
[`results/series13/STATUS_TABLE_S13.md`](results/series13/STATUS_TABLE_S13.md) (zastępuje tabelę serii 12); wnioski
[`results/series13/CONCLUSIONS_S13.md`](results/series13/CONCLUSIONS_S13.md). Najważniejsze:

- na podziale TRAIN/TEST **po bifoliach** (żadna karta ani bifolium po obu stronach) wszystkie 11 testów strukturalnych
  spełnia kryterium. 7 z nich (H1b, H1c, P1-sel, P2-sel, P3-last, H8b, P5b) ma siłę zwalidowaną w badanych kontrolach,
  co daje **4 z 5 zjawisk**. Struktura krawędzi wiersza nie jest artefaktem przecieku;
- przy 5000 ziarnach wszystkie testy krawędzi i pozycji (w tym H1a, H8b) mają siłę „zwalidowana”; H4 i P5a pozostają
  nieskalibrowane;
- przyczyna niepowodzenia metody przedziału P4b: rozkłady pozycyjne obciążają kryterium C, a efekt folio zaniża
  wariancję. „Reset” pozostaje **NIESKALIBROWANY**;
- test hipotezy singulionów (Layfield–Davis) dla składek M i T: **NIEROZSTRZYGNIĘTE**, bo metoda podobieństwa stron ma moc
  6–8% na tekstach o znanej ciągłości. W składce T najlepsza kolejność niezależnej miary jest identyczna z kolejnością L-D,
  ale nie odróżnia się od zer bez ciągłości.

Wniosek końcowy: **2** (struktura tak, odczyt nie). Rękopis nie został odczytany.

### Status po serii 12 (2026-12-08; zapis historyczny — obowiązuje tabela serii 13)

**Seria 12 — domknięcie warstwy wnioskowania po drugim przeglądzie** (rejestracja `R16_SERIES12.md` przed kodem; przegląd
[`docs/s12_review/PERPLEXITY_REVIEW2_2026-12-07.md`](docs/s12_review/PERPLEXITY_REVIEW2_2026-12-07.md), odpowiedź
[`docs/s12_review/REVIEW_RESPONSE.md`](docs/s12_review/REVIEW_RESPONSE.md)). **Aktualny status każdego wyniku:**
[`results/series12/STATUS_TABLE_S12.md`](results/series12/STATUS_TABLE_S12.md) (zastępuje tabelę serii 11); wnioski
[`results/series12/CONCLUSIONS_S12.md`](results/series12/CONCLUSIONS_S12.md). Najważniejsze zmiany:

- metoda przedziału N dla P4b **nie przeszła niezależnej walidacji** przy heterogeniczności folio. Kryterium resetu C też
  nie jest skalibrowane. Dlatego **„reset” na granicy wiersza w VMS ma teraz etykietę NIESKALIBROWANY**;
- przy budżecie produkcyjnym H1a i H8b mają siłę „nierozstrzygnięta”. H1c, H3/P3 i P2-sel mają siłę „zwalidowana w
  badanych kontrolach”;
- kontrast D serii 6 jest nieskalibrowany dla hebrajskiego.

Wniosek końcowy nadal brzmi **2** („metoda wykrywa strukturę/statystykę, ale nie daje odczytu”). Opiera się wyłącznie na
**7 różnych analizach efektów krawędzi i pozycji w wierszu** (H1b, H1c, P1-sel, P2-sel, P3-first, P3-last, P5b = H12b).
Nowe ograniczenie: podział TRAIN/TEST rozdziela recto i verso 46 z 99 kart (`negative_results/IMPLEMENTATION_ERRORS_S12.md`,
I4). Projekt sprawdzenia: [`docs/s13_proposal/R17_DRAFT.md`](docs/s13_proposal/R17_DRAFT.md).

### Status po serii 11 (2026-12-07; zapis historyczny — obowiązuje tabela serii 13)

**Seria 11 — korekta metodologiczna po zewnętrznym przeglądzie** (rejestracja `R15_SERIES11.md` przed kodem): przegląd
[`docs/s11_review/PERPLEXITY_REVIEW_2026-12-07.md`](docs/s11_review/PERPLEXITY_REVIEW_2026-12-07.md), odpowiedź punkt po
punkcie [`docs/s11_review/REVIEW_RESPONSE.md`](docs/s11_review/REVIEW_RESPONSE.md), **aktualny status każdego wyniku serii
1–10:** [`results/series11/STATUS_TABLE.md`](results/series11/STATUS_TABLE.md), wnioski
[`results/series11/CONCLUSIONS_S11.md`](results/series11/CONCLUSIONS_S11.md). Najważniejsze zmiany: przedział P4b z
surowych kwantyli podpróbek nie przeszedł symulacji pokrycia (zastąpiony przedziałem normalnym; reset VMS się utrzymuje);
na 1000 ziarnach kontrole H4/P4 i H12a/P5a są liberalne (te testy są teraz „nieskalibrowane”); etykiety „brak
mechanizmu” / „brak efektu” rozdzielone na „nie dotyczy”, „nie potwierdzono”, „nieskalibrowany”, „efekt o wielkości progu
wykluczony”. Wniosek końcowy bez zmian: **2**. Tabela niżej i opisy serii 1–10 są zapisem historycznym; tam, gdzie
słownictwo zostało poprawione, obowiązuje `STATUS_TABLE.md` i `results/series11/TERMINOLOGY_ERRATA.md`.

### Status serii 1–10 (2026-10-10)

**Manuskrypt nie został odczytany.** Nie ustalono znaczenia żadnego słowa, języka ani szyfru. Seria 7 (metody AI
i kryptoanalizy, rejestracja R11) i seria 8 (dekoder szyfru rozwlekłego rodziny Naibbe i criby z wnętrza manuskryptu,
rejestracja R12) kończą się wnioskiem **„Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”**; seria 9 (audyt modeli
języka, test okresowości polialfabetu, podział po składkach, inne jednostki; rejestracja R13) i seria 10 (generator szyfru
dyplomatycznego XV w. wg karty klucza Tranchedino; rejestracja R14) — tym samym wnioskiem. Repozytorium dokumentuje,
które właściwości tekstu są realne (przetrwały test na odłożonych foliach, korektę na wielokrotne porównania i kontrole
negatywne), a które nie.

Najważniejsze wyniki (szczegóły i wszystkie liczby: [`results/positive_findings.md`](results/positive_findings.md),
[`results/negative_findings.md`](results/negative_findings.md), [`results/SUMMARY.md`](results/SUMMARY.md)):

| | wynik na TEST (92 folia nieużyte do budowy modeli) | kontrola negatywna | Naibbe (3 warianty) |
|---|---|---|---|
| końcowe `m` na końcu wiersza (H1b) | E = 12,4 (257/1852), p = 1·10⁻⁴ | NULL-SHUF E = 0,85; BANANA E = 1,24 | E ≤ 1,28 — nie odtwarza |
| galgant na początku akapitu (H1c) | E = 10,3 (283/316), p = 1·10⁻⁴ | 1,14; 1,02 | E ≤ 0,89 — nie odtwarza |
| `y` na początku wiersza (H1a) | E = 5,0, p = 1·10⁻⁴ — w serii 1 formalnie negatywny (BANANA, 1 ziarno: p = 0,021); **wg R7 (seria 3) pozytywny**; seria 11: kalibracja potwierdzona (1000 ziaren) | NULL-SHUF-50 2/50; BANANA-50 1/50 | E ≤ 0,99 |
| granica wiersza zeruje nadwyżkę zależności glifów sąsiednich słów nad tasowaniem w wierszu (H4; seria 3: P4b; seria 11: przedział N, reset utrzymany, H4 nieskalibrowany) | MI 0,182 bita w wierszu vs −0,009 przez granicę; **test H4 wg R7 negatywny**; P4b: Δ = 0,180 bita, reset — ale też w 3 rękopisach niemieckich (w poprawionym post hoc P4b-S: 2) i u Dantego | H4: NULL-SHUF-50 **7/50**; P4b: kalibracja 4/50, BANANA-50 2/50 | brak zależności do zerowania |
| krawędź wiersza zmienia glif słowa (H12) | +0,36 / +0,26 bita/token ponad pamięć słów pozycji; **wg R7: H12a negatywny, H12b pozytywny**; seria 11: H12a nieskalibrowany, H12b potwierdzony | NULL-SHUF-50 **6/50** / 0/50 | ΔLL ≤ 0 |
| związek słownictwa z sekcją (H11; nie dotyczy znaczenia) | trafność 0,64 vs 0,37 dla losowych słowników o tej samej częstości | permutacja sekcji 0,31 | — |
| odczyt skanów vs ZL3b (H0) | zgodność 100% / 99,2% / 95,7% (y / galgant / m), 123 wiersze | | — |

Wnioski w jednym akapicie: tekst VMS ma silną strukturę na poziomie wiersza — początek i koniec wiersza podnoszą
częstość charakterystycznych glifów brzegowych (na początku akapitu galganty; na początku zwykłego wiersza `p`, `y`, `t`,
`d`, `s`, przy wyraźnym niedoborze `k`, `ch`, `sh`; na końcu wiersza `m` i `g`), a przejście do nowego wiersza przerywa
zależność między sąsiednimi słowami. Opublikowany szyfr Naibbe (Greshko 2025) tego nie odtwarza
w żadnym z trzech sprawdzonych ustawień, łacińska proza też nie; wersety Dantego odtwarzają część tych cech, a zerowanie
zależności na granicy wiersza — także dwa niemieckie rejestry z formułowymi początkami wierszy (seria 3; w wariancie
rejestrowanym dodatkowo podręcznik rachunków). To są
ograniczenia dla każdej przyszłej hipotezy, nie odczytanie. (Seria 11: „zerowanie” = nadwyżka nad tasowaniem w wierszu
poniżej połowy tej w wierszu; względem niezależności przy marginesach brak zależności przez granicę mają VMS
i Algorismus, a rejestry niemieckie ją mają — `results/series11/CONCLUSIONS_S11.md`.)

## Seria 2 (2026-09-28/29): czy to zwykła konwencja skrybalna? — kontrola na 111 prawdziwych rękopisach

Te same testy P1–P5 na transkrypcjach dyplomatycznych (łamanie wierszy i skróty zachowane) 111 rękopisów łacińskich,
włoskich, ibero-romańskich, francuskich i niemieckich; główny zbiór `LAT-DIPL` = 23 rękopisy łacińskie prozą
z XIV–XV w. Rejestracja R5 zacommitowana przed napisaniem kodu analiz i przed jakąkolwiek statystyką pozycyjną na tych
danych (wcześniej policzone były tylko liczebności — ujawnione w R5.0).
Źródła i sygnatury: [`results/series2/MANUSCRIPTS.md`](results/series2/MANUSCRIPTS.md); liczby:
[`results/series2/SUMMARY_S2.md`](results/series2/SUMMARY_S2.md); rękopis po rękopisie:
[`results/series2/PER_MANUSCRIPT.md`](results/series2/PER_MANUSCRIPT.md).

| TEST | VMS | `LAT-DIPL` (łacina XIV–XV w.) | najsilniejszy rękopis (pozytywny) | klasa R5.4: REF-LAT / REF-ALL (seria 11: „wyjątkowy” = przekracza wszystkie badane jednostki) |
|---|---|---|---|---|
| P1 znacznik końca wiersza | `g`, E = 22,3 | `u`, E = 2,7 | Hartlieb, cpg 478: `n̄`, E = ∞ | nierozstrz. / **niewyjątkowy** |
| P2 znacznik początku akapitu | `p`, E = 22,4 | `E`, E = 14,4 (2 tokeny) | Megenberg, cgm 38: `D`, E = ∞ | nierozstrz. / **niewyjątkowy** |
| P3 U pierwszego glifu | 0,060 | 0,004 | Runtingerbuch: 0,095 | **wyjątkowy** / **niewyjątkowy** |
| P3 U ostatniego glifu | 0,033 | 0,006 | Runtingerbuch: 0,095 | nierozstrz. / **niewyjątkowy** |
| P4 R (zerowanie zależności) | −0,05 | 2,56 (brak zerowania) | żaden (0/93 pozytywnych); **seria 3, P4b: 3/96; wariant post hoc P4b-S: 2/96** | nierozstrz. / nierozstrz. |
| P5a dopisanie glifu na początku wiersza | +0,364 | +0,015 (n.s.) | BnF esp. 65: +0,125 | **wyjątkowy** / **wyjątkowy** |
| P5b zmiana glifu na końcu wiersza | +0,256 | **+0,032** | Nürnberg Cent. IV 38: +0,278 | nierozstrz. / **niewyjątkowy** |

**Konkluzja serii 2 (jedno zdanie):** według pre-rejestrowanej reguły wynik jest **mieszany** — na tle badanych łacińskich
rękopisów XIV–XV w. dwa z siedmiu efektów VMS przekraczają wszystkie badane jednostki (P3-first, P5a; P5a po serii 11
nieskalibrowany), a pięć nierozstrzygniętych, a na tle
wszystkich 92 rękopisów XIV–XV w. (werdykt raportowany obok: „niewyjątkowe”) pięć z siedmiu ma w co najmniej jednym
prawdziwym rękopisie odpowiednik równie silny i statystycznie potwierdzony, więc pojedyncze efekty brzegowe VMS mieszczą
się w średniowiecznych konwencjach skrybalnych, a nietypowe jest ich łączne natężenie (oba ostatnie stwierdzenia
eksploracyjnie, E6: w P1, P3 i P5 VMS jest silniejszy niż 94–100% z 96 rękopisów, a żaden rękopis nie dorównuje mu
w więcej niż 3 z 7 testów).

Pozostałe zadania serii 2: **H8b** (naprawione H8, wygładzanie przez wycofanie) — negatywny (G = 0,050 na progu,
kontrola NULL-SHUF p = 0,04); **Naibbe-L** (Naibbe + reguła krawędzi z parametrami z VMS TRAIN) — odtwarza końcowe
`m`, galgant i P5, **nie** odtwarza P4 i psuje słownictwo (TTR +18%, hapaksy +76%); **BANANA-50** — wszystkie testy
pozycyjne VMS przechodzą (≤ 5/50 ziaren p < 0,05); H1a z serii 1 przeszłaby tę regułę (1/50), ale to reklasyfikacja
post hoc. Szczegóły: `results/positive_findings.md` (S2-1–S2-3), `results/negative_findings.md` (N10–N16).
Reklasyfikacje H8b, P4 i P5a wg reguły wieloziarnowej — seria 3 poniżej.

## Seria 3 (2026-10-03): kontrole wieloziarnowe i poprawiony test zerowania zależności (rejestracja R7)

Rejestracja R7 zacommitowana przed kodem i obliczeniami serii 3 (`20fcd5e`). Liczby:
[`results/series3/SUMMARY_S3.md`](results/series3/SUMMARY_S3.md); omówienie: `positive_findings.md` (S3-1, S3-2),
`negative_findings.md` (N17–N19).

**1. NULL-SHUF wieloziarnowy (R7.1).** Kontrola zaliczona, gdy ≤ 5 z 50 ziaren daje p < 0,05 (jak BANANA-50); reguła
stosowana symetrycznie do wszystkich decyzji kontrolnych (VMS z serii 1 i 2, `LAT-DIPL`, jednostki odniesienia R5.4
o estymacie co najmniej tak silnej jak VMS).
Korekta przesłanki zlecenia: H1a w serii 1 nie przeszedł jednoziarnowej **BANANA** (p = 0,021), nie NULL-SHUF (p = 0,81).

| VMS TEST | było | NULL-SHUF-50 | BANANA-50 | **wg R7** |
|---|---|---|---|---|
| H1a `y` na początku wiersza | negatywny | 2/50 | 1/50 | **pozytywny** |
| P5a dopisanie glifu na początku wiersza (= H12a) | negatywny | **6/50** | 0/50 | **negatywny** (bez zmiany) |
| H8b informacja pozycyjna o słowie | negatywny | 4/50 | 0/50 | **pozytywny** (G = 0,0502 przy progu 0,05) |
| H4 / P4 zerowanie zależności (stary test) | pozytywny | **7/50** | 4/50 | **negatywny** |
| H12a (seria 1; ta sama kontrola co P5a) | pozytywny | **6/50** | — | **negatywny** |

Pozostałe pozytywy VMS bez zmian (H1b, H1c, H3/P3, H12b/P5b, P1-sel, P2-sel). Werdykty R5.4 bez zmian: REF-LAT
„mieszane”, REF-ALL „niewyjątkowe”.

**2. P4b zamiast ilorazu R (R7.2).** Δ = adj_w − adj_a (zależność ostatni glif → pierwszy glif sąsiada ponad linię bazową
z tasowania w wierszach), pary tylko z tokenów ≥ 2 glify.

| TEST | Δ [bity] | ρ = adj_a/adj_w | reset (P4b) | reset (P4b-S, E8) |
|---|---|---|---|---|
| VMS | **0,180** [0,150; 0,213] | −0,14 | **tak** | **tak** |
| `LAT-DIPL` / `ALL-DIPL` | −0,110 / −0,063 | 5,4 / 2,8 | nie | nie |
| Dante, wersety (`ITA-V`) | 0,181 | −0,54 | tak | tak |
| Runtingerbuch (księga handlowa, XIV w.) | 0,591 | −0,31 | tak | tak |
| Landregister Sorau (rejestr gruntów, XIV w.) | 0,581 | −0,10 | tak | tak |
| Algorismus Ratisbonensis (Clm 14908, XV w.) | 0,272 | −0,29 | tak | **nie** |
| pozostałe 93 z 96 rękopisów | — | — | nie | nie |

**Odpowiedź:** wniosek „0 z 93 rękopisów zeruje zależność tak jak VMS” **nie utrzymuje się** — wg pre-rejestrowanej reguły
3 z 96 rękopisów (93 + 3, w których stary iloraz był nieokreślony) spełnia kryterium. Rejestrowana korekta Holma dała
0, ale to artefakt rozdzielczości (B = 400, najmniejsze p = 0,0025 > 0,01/96); przy B = 20 000 (E8c, post hoc) wszystkie
trzy ją przechodzą. Zastrzeżenie: P4b nie spełnił warunku ważności V3 (BANANA-50) na
`LAT-DIPL` (9/50), dlatego klasa P4 w R5.4 pozostaje „nierozstrzygnięty”. Analiza post hoc E8 wskazała przyczynę (filtr
≥ 2 glify zmienia liczbę par między porządkiem obserwowanym a tasowaniem, gdy długość tokenu zależy od pozycji);
wariant z tasowaniem warstwowym (P4b-S) przechodzi wszystkie sprawdzone kalibracje (V2 na VMS i `LAT-DIPL`, V3
dodatkowo na trzech rękopisach; Runtingerbuch na granicy, 5/50) i daje **2 z 96** (oba rejestry; ok. 40% ich wierszy
zaczyna się od „Item”). Zerowanie zależności na granicy wiersza nie jest więc cechą wyłącznie VMS: mają je wersy Dantego i rejestry
z formułowymi początkami wierszy, nie ma go żaden z korpusów zbiorczych (we wszystkich Δ < 0). Eksploracyjnie (E8e) VMS różni się od obu
rejestrów brakiem wykrywalnej zależności przez granicę (p = 0,92 względem niezależności; rejestry p = 0,0005) — brak
wykrycia przy 1456 parach, nie dowód braku.

## Seria 4 (2026-10-03): czy reset w rejestrach wyjaśniają formuły wierszowe? (rejestracja R8)

Rejestracja R8 (`025fab6`) przed kodem i obliczeniami; liczby: [`results/series4/SUMMARY_S4.md`](results/series4/SUMMARY_S4.md);
omówienie: `positive_findings.md` (S4-1, S4-2), `negative_findings.md` (N20–N22). Dane były oglądane w seriach 2–3 —
seria wyjaśnia znany wynik, nie jest niezależną replikacją (analiza obserwacyjna — formułowość nie jest losowo przydzielona).

| TEST | Φ_init (wiersze od formuły) | R3 (powtórzenia fraz) | test podziału: formuła vs kontynuacja | decyzja R8.2 → seria 11 |
|---|---|---|---|---|
| Runtingerbuch | **0,468** (`It̄` 42%) — 1. z 96 | 0,117 — 1. z 84 | D = 0,097, p = 0,13; ρ*_kontynuacji 0,31 | brak mech. → **nie potwierdzono** |
| Landregister Sorau | **0,424** (`Jt̄` 38%) — 2. z 96 | 0,055 — 5. z 84 | D = −0,111, p = 0,91; ρ*_kontynuacji 0,29 | brak mech. → **nie potwierdzono** |
| Algorismus | 0,070 | 0,007 | podzbiór formułowy < 30 par | brak mech. → **nie dotyczy** (Φ_init < 0,2) |
| VMS | **0** | **0,000** | brak formuł | brak mech. → **nie dotyczy** |
| VMS receptury (S/B) | 0,138 (`daiin`, `saiin`, `y`, `dain`) | 0,000 | D = 0,024, p = 0,42 | brak mech. → **nie dotyczy** (Φ_init < 0,2) |

**Odpowiedź:** tak — dwa rejestry z resetem mają najwyższy odsetek formuł wierszowych w całym zbiorze (90. percentyl
populacji = 0,035), ale pre-rejestrowany test **nie potwierdził**, że formuła wytwarza reset: na TEST wiersze-kontynuacje
też mają zależność przez granicę poniżej połowy zależności w wierszu (ρ* = 0,31 i 0,29; na TRAIN w Landregister 0,51),
a różnica formuła/kontynuacja jest nieistotna i odwraca kierunek między TEST i TRAIN (przewidywanie chybione). VMS
jako całość i zielnik A nie mają formuł wierszowych (Φ_init = 0), receptury i balneologia mają ich niewiele (0,138
i 0,110 — formalnie „wysoki odsetek” wg R8.1, bo 70 z 96 rękopisów ma zero, ale 3–4 razy mniej niż rejestry),
powtarzanych fraz nie ma w żadnej sekcji. Reset występuje w zielniku A, recepturach i balneologii (TEST i TRAIN) —
„listowość” receptur nie jest jego warunkiem; zielnik B (159 par) nie resetuje. Opisowo (R8.4, bez progu decyzyjnego)
Δ w rękopisach rośnie z gęstością powtórzeń fraz wewnątrz wiersza (Spearman 0,31, p = 0,023), nie z formułą
początkową (0,12, p = 0,35) — kandydat na mechanizm w rejestrach, nietestowany.

## Seria 5 (2026-10-03): czy reset w rejestrach wytwarzają stałe zwroty w wierszu? (rejestracja R9)

Rejestracja R9 (`eba8523`) przed kodem (`5bb44e9`; bramka sprawdza tę kolejność w historii git) i obliczeniami;
liczby: [`results/series5/SUMMARY_S5.md`](results/series5/SUMMARY_S5.md); omówienie: `negative_findings.md` (N23–N25).
Hipoteza pochodzi z opisowej korelacji serii 4 (post hoc).

| TEST | usunięto par w wierszu (C1 trigramy / C2 bigramy) | Δ przed → po (C1 / C2) | reset po usunięciu | klasa R9.4 (C1 / C2) |
|---|---|---|---|---|
| Runtingerbuch | 6,3% / 12,9% | 0,548 → 0,474 / 0,455 | **tak / tak** | NIE LIKWIDUJE / NIE LIKWIDUJE |
| Landregister Sorau | 0,9% / 9,2% | 0,543 → 0,542 / 0,409 | **tak / tak** | NIEINFORMATYWNY / NIE LIKWIDUJE |
| VMS | 0% / 0% (brak zwrotów o tej częstości) | bez zmian | tak / tak | NIEINFORMATYWNY / NIEINFORMATYWNY |

**Odpowiedź (TEST i TRAIN): NIEPOTWIERDZONA.** Usunięcie powtarzanych zwrotów obniża zależność w wierszu rejestrów
o 16–26% (TEST, analizy z ≥ 1% usuniętych par), a spadek Δ jest większy niż w 95% losowych usunięć tej samej liczby
par w 7 z 8 analiz (wyjątek: Landregister C1 TEST, 0,9% usuniętych par) — ale reset zostaje we wszystkich wariantach
i w obu połówkach; losowe usunięcie nie zlikwidowało go w żadnym ze 100 losowań. Formalna klasa to „nie likwiduje”,
a nie „osłabia”, bo zarejestrowane kryterium swoistości wymagało też wzrostu ρ, a przy adj_a ≤ 0 (TEST) osłabienie
przesuwa ρ w dół — opisane w N23. **Seria 11 (R9.2′, bez ilorazu):** Runtingerbuch C1, C2 i Landregister C2 (TEST) →
„osłabia”; reset zostaje; VMS — nic nie usunięto, więc test w VMS jest nieinformatywny. VMS nie ma ani jednego trigramu czy bigramu o częstości, przy której rejestry mają
20–25 typów bigramów i 1–6 typów trigramów, więc jego reset nie pochodzi od zwrotów o tej częstości (rzadszych
powtórzeń, np. `or aiin` 23× w 1893 wierszach, nie testowano). Po serii 4 (formuły na początku wiersza) i serii 5
(zwroty w wierszu) mechanizm resetu — w rejestrach i w VMS — pozostaje niewyjaśniony.

Wątek mechanizmu resetu zamknięty po serii 5 (decyzja użytkownika): mechanizm opisany jako nierozwiązany.

## Seria 6 (2026-10-03): pismo z alografią pozycyjną (hebrajski, arabski) jako kontrola P5 (rejestracja R10)

Rejestracja R10 razem z danymi (`dc4f18e`) przed commitem kodu analiz (`5e152b3`) i obliczeniami; liczby:
[`results/series6/SUMMARY_S6.md`](results/series6/SUMMARY_S6.md); omówienie: `positive_findings.md` (S6-1, S6-2),
`negative_findings.md` (N26–N29). Dane: 94 rękopisy hebrajskie (BiblIA, CC BY-NC-SA 4.0) i 18 arabskich pismem
magrebijskim (RASAM, Apache-2.0); formy końcowe / kontekstowe zachowane albo wyprowadzone z typów łączenia Unicode.

| ΔLL na TEST | z alografią | bez alografii | VMS |
|---|---|---|---|
| P5a (początek wiersza) | HEB 0,019 / ARA 0,015 | HEB 0,019 / ARA 0,018 | 0,364 (formalnie negatywny) |
| P5b (koniec wiersza) | HEB 0,001 / ARA −0,003 | HEB 0,005 / ARA 0,008 | 0,256 (pozytywny) |
| kontrola pozytywna (wszczep o natężeniu VMS) | P5a 0,445 / 0,603; P5b 0,276 / 0,543 | — | — |

**Odpowiedź Q1: NIE** (seria 11: hebrajski P5a/P5b i arabski P5b mają liberalne kontrole na 1000 ziarnach —
„nieskalibrowane”, nie „brak efektu”; we wszystkich czterech przypadkach efekt w skali VMS wykluczony; wniosek dotyczy
standardowych form pozycyjnych w badanych reprezentacjach, nie „alografii jako takiej”) — alografia słowna nie wytwarza
efektu P5: z formami końcowymi i bez nich ΔLL jest praktycznie taki
sam (różnica co do wartości bezwzględnej ≤ 0,012 bita), a ten sam test wykrywa na tych tekstach wszczepiony efekt
o natężeniu VMS. Efekt P5b VMS (jedyny z pary P5, który w VMS przechodzi kontrole) nie jest więc alografią słowną —
w obu sprawdzonych pismach; jest zjawiskiem poziomu wiersza. Przy okazji: kontrole P5 na tych korpusach zawodzą często
(NULL-SHUF-50 i BANANA-50 dla P5a w hebrajskim 16–50 z 50 ziaren; BANANA-50 dla P5b we wszystkich wariantach) — P5 bywa
antykonserwatywny na nowych korpusach (N27); wypełniacze i znaki końca wiersza w BiblIA dają P5b 0,104, ale nie
przechodzą BANANA-50 (Q2: nie, N28). Jedyny wynik pozytywny serii: bardzo mały P5a w zbiorczym korpusie arabskim
(0,015–0,018), niezależny od alografii i niewidoczny w pojedynczych rękopisach (S6-2).

Zaległe zadania (iluminowane zielniki, podział po składkach, Naibbe z regułą międzysłowną) — niewykonane, czekają na
osobne zlecenie.

## Seria 7 (2026-10-03): metody AI i kryptoanalizy (rejestracja R11, plik `R10_AI_DECIPHERMENT.md`)

Zlecenie nazywało tę fazę „serią 6” i plikiem `R10_AI_DECIPHERMENT.md`; w numeracji repozytorium to seria 7 / R11.
Rejestracja (`48fab9e`) przed kodem (`cd25481`) i obliczeniami; odchylenia D1–D9 zapisane przed policzeniem jakiejkolwiek
statystyki, której dotyczą; ES7-1 post hoc; błędy implementacji E1–E7 w `negative_results/`. Liczby: [`results/series7/SUMMARY_S7.md`](results/series7/SUMMARY_S7.md); wnioski:
[`results/series7/CONCLUSIONS_S7.md`](results/series7/CONCLUSIONS_S7.md); wyniki negatywne:
[`negative_results/`](negative_results/); przegląd metod: [`methods/REVIEW.md`](methods/REVIEW.md); kolekcje ilustracji:
[`illustration_analysis/COLLECTIONS.md`](illustration_analysis/COLLECTIONS.md).

| część | metoda | wynik |
|---|---|---|
| A | przegląd metod (odczyt nienadzorowany, MCMC/wyżarzanie, CipherGAN, seq2seq, języki zaginione, HMM, PCFG, VAE/MLM, modele generatywne) | wybrane 2: HMM klas słów (B) i solver podstawieniowy z wyżarzaniem (C) |
| B | HMM klas słów bez języka docelowego (pozycja w wierszu, sekcja, ręka) | wykryte: klasy (Δ 1,317 bita/token), pozycja w wierszu (0,107), ręka (0,068); niewykryte: kolejność sąsiadów (NULL-SHUF-10 10/10), sekcja; klasy niestabilne |
| C | solver: monoalfabetyczny, homofoniczny, pozycyjny × LM łaciny, włoskiego, niemieckiego, hebrajskiego, arabskiego | kalibracja zaliczona dla 11 z 15 par; na VMS **0/22** konfiguracji przekracza próg „solve-like” |
| D | kontrole predykcyjne 7 rodzin mechanizmów (język, homofonia, reguła pozycyjna, Naibbe, Naibbe-L, self-citation, hybryda) | **nierozstrzygnięte** — najlepiej 4/16 cech; efektów wiersza VMS nie odtwarza żaden model |
| E | ilustracje (DINOv2): 3 poziomy twierdzeń, kontrola losowych niepowiązanych roślin | poziom 2 zablokowany (kalibracja przednowoczesna niewykonalna); poziom 1: strony VMS najbliższe jedynej puli stron rękopisów — także strony bez roślin, więc to układ strony, nie rośliny |

**Wniosek końcowy R11 (jeden z trzech zarejestrowanych): 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje
odczytu”.** Szczegóły „co model wykrył / czego nie wykrył / czego nie wolno wnioskować”: `CONCLUSIONS_S7.md`.

## Seria 8 (2026-10-04): dekoder szyfru rozwlekłego i criby z wnętrza manuskryptu (rejestracja R12, plik `R12_VERBOSE_CRIB.md`)

Rejestracja (`3ff24b2`) przed kodem (`13b8955`) i obliczeniami; prototyp wykonalności na danych nierejestrowanych
ujawniony w R12 §0 i `docs/s8_prototypes/`; odchylenia D1–D8 zapisane przed obliczeniami rejestrowanymi (D2 ujawnia test
dymny), D9 (równoważne, szybsze przeszukiwanie H-K2) — po kalibracji H-K2 dla 7 list, przed wynikami H-K2 na VMS; ES8-1
post hoc. Kolejność rejestracja → kod jest w git; to, że R12 powstało przed napisaniem kodu, jest deklaracją.
Liczby: [`results/series8/SUMMARY_S8.md`](results/series8/SUMMARY_S8.md); wnioski i mapa warunków „Astra”:
[`results/series8/CONCLUSIONS_S8.md`](results/series8/CONCLUSIONS_S8.md); wyniki negatywne i zdarzenia:
[`negative_results/`](negative_results/).

| metoda | co zrobiono | wynik |
|---|---|---|
| A — dekoder szyfru rozwlekłego (token VMS → 1–2 litery, rodzina Naibbe) | segmentacja MDL ≤ 2 morfy + wyszukiwanie klucza z modelem języka bez spacji; kalibracja na Naibbe (K4) i uogólnionym K5 w 5 językach, 68 przebiegów zerowych | kalibracja zaliczona: łacina, włoski, arabski (CER 0,01–0,08 na TEST); niezaliczona: niemiecki (0/10), hebrajski (3/5); Naibbe z regułami krawędzi (NAI-L) nieodzyskany; na VMS **G_TEST < 0 w 30/30 przebiegach** (V1: 0/3 języków); VMS wymaga ≈ 1500 morfów — 2,4–4,2 raza więcej niż szyfry kalibracyjne |
| B — criby z wnętrza (etykiety zodiaku, nazwy znaków i miesięcy) | H-K1: etykiety jako stały kod dni; H-K2: izomorfy nazw w 10 listach (dopiski miesięcy, LAT, ITA, DEU, HEB, ARA) ze wspólnym kluczem; H-K3: criby w odszyfrowaniu | H-K1 **odrzucona** (S1 0,188 / 0,156, mniej niż zwykłe słowa); H-K2 **0/20** (p_Holm 1,0); H-K3 nieliczony (brak V1) |
| mapa warunków „Astra” (Enigma MVUEH, ADFGVX 1918) | znany mechanizm, crib, weryfikator, język, metadane | VMS nie spełnia żadnego z trzech warunków kluczowych |

**Wniosek końcowy R12: 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

## Seria 9 (2026-10-04/05): audyt modeli języka, ocena nowych planów (rejestracja R13, plik `R13_SERIES9.md`)

Faza 0 (ocena 7 planów, wybór 1, 5, 3; [`PLAN_S9.md`](PLAN_S9.md)) i rejestracja (`56890bd`) przed kodem (`b4df871`) i
obliczeniami (git pokazuje kolejność commitów; to, że R13 powstało przed napisaniem kodu, deklaruję); D1 przed
obliczeniami; D2 przed obliczeniami planów 1, 5, 3 (w trakcie Fazy 0.5 — dziennik postępu zawierał już wyniki 6 przebiegów
m3); D3 po błędzie etapu TEST planu 5 (przed obejrzeniem jego wyników).
Liczby: [`results/series9/SUMMARY_S9.md`](results/series9/SUMMARY_S9.md); wnioski, ślepe plamki, mapa „Astra” i sekcja
„Zależność wniosków serii 7–8 od wyboru modelu języka”: [`results/series9/CONCLUSIONS_S9.md`](results/series9/CONCLUSIONS_S9.md);
wyniki negatywne i zdarzenia: [`negative_results/`](negative_results/).

| etap | co zrobiono | wynik |
|---|---|---|
| Faza 0.5 — audyt domeny modeli języka | modele łaciny średniowiecznej z korpusu dyplomatycznego (LAT-D, LAT-DM), włoski (ITA-D), niemiecki XV w. (DEU-0-15); całe rękopisy odłożone (HM, HU, IM, DM15); entropia krzyżowa, G prawdy, odzysk VD; pełna kalibracja R12 i VMS dla nowych modeli łaciny | LAT-P (Pliniusz) poza domeną: H na HM 4,308 vs 3,710 (LAT-D); **LAT-D zalicza kalibrację** (τ = 0,275), LAT-DM nie; **VMS z LAT-D: G_TEST < 0 w 10/10** (V1 nie); łacina medyczno-scholastyczna (HM) nieodzyskiwana przez VD przy żadnym modelu (CER 0,816–0,916); pod LAT-P poprawne odszyfrowania HU mają G < τ |
| Plan 1 — szyfr polialfabetyczny (IC kolumn, p ≤ 30) | kalibracja: Vigenère, Alberti (3 odmiany), mono, 5 języków × 20 replik; zerowe: BANANA-V, NAI-R, NAI-L, K4 | **kalibracja niezaliczona** (wariant C wykrywa NAI-L; wariant W: 2/20 fałszywych w ITA) — **nie zastosowany do VMS** |
| Plan 5 — podział po składkach | potok serii 1 bez zmian na podziale `R13\|QUIRE` (TEST = składka T) | replikacja 4/6 hipotez w centrum (H1b, H1c, H4, H12b); H1a i H12a zmieniły kategorię przez kontrole ujemne; H11 nieobliczalna (jedna sekcja) |
| Plan 3a — inne jednostki (U1/U2/U3) | liczba morfów MDL VMS vs szyfry kalibracyjne | VMS 1449–1494 morfów vs limit 721–763 — **bramka zamknięta**, 3b nieuruchomiony |

**Wniosek końcowy R13: 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

## Seria 10 (2026-10-10): generator szyfru dyplomatycznego XV w. DIPL-15 (rejestracja R14, plik `R14_SERIES10.md`)

Wzorzec: karta klucza „Cum Nicodemo Tranchedino de Pontremulo” (ÖNB Cod. 2398, skan 17; transkrypcja struktury
[`docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`](docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md) — odczyt roboczy ze zrzutu
ekranu, **niezweryfikowany przez paleografa**). Rejestracja (`fa6072d`) przed kodem (`7f2994e`); D1 przed obliczeniami,
D2 (tolerancja K4) po wyniku K4, przed K1–K3. Liczby: [`results/series10/SUMMARY_S10.md`](results/series10/SUMMARY_S10.md);
wnioski: [`results/series10/CONCLUSIONS_S10.md`](results/series10/CONCLUSIONS_S10.md).

| etap | co zrobiono | wynik |
|---|---|---|
| generator DIPL-15 | warstwy karty: homofony, 12 podwojeń, 8 nulli, sylaby `qu`+V i częste słowa, 65 par samogłoska+spółgłoska, nomenklator; siatka 24 wariantów × LAT-D / Dante; znaki zapisane jednostkami VMS | 1920 próbek długości VMS TEST + 480 długości TRAIN |
| kalibracja procedury (K1–K4) | pseudo-VMS z DIPL-15 i z generatorów serii 7 | K1 13–16/16, K2 ≤ 8, K3 ≤ 7, K4 (D2) — zaliczona |
| porównanie z VMS TEST | cechy F1–F16 serii 7, przedział 2,5–97,5% z 40 replik | najlepsza konfiguracja **5/16** (LAT; ITA ≤ 3/16); rodziny serii 7 ≤ 4/16; **bramka Fazy 2 zamknięta**; efekty wiersza F9–F12 nieodtworzone w żadnej z 48 konfiguracji; VMS ma zwarty słownik (1306 morfów vs mediany 4768–9444,5) |

**Wniosek końcowy R14: 2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.** Generator, który odtwarza cechy
statystyczne, nie jest dowodem mechanizmu.

## Seria 11 (2026-12-07): korekta metodologiczna po przeglądzie zewnętrznym (rejestracja R15, plik `R15_SERIES11.md`)

Rejestracja `1fa7740` (z tekstem przeglądu) przed kodem `5818d09` (bramka w git); liczby:
[`results/series11/SUMMARY_S11.md`](results/series11/SUMMARY_S11.md); status każdego wyniku serii 1–10:
[`results/series11/STATUS_TABLE.md`](results/series11/STATUS_TABLE.md); wnioski:
[`results/series11/CONCLUSIONS_S11.md`](results/series11/CONCLUSIONS_S11.md); odpowiedź na przegląd:
[`docs/s11_review/REVIEW_RESPONSE.md`](docs/s11_review/REVIEW_RESPONSE.md). Nie zawiera próby odczytu.

| część | co zrobiono | wynik |
|---|---|---|
| A — przedziały P4b | regresja 598 zapisanych wyników (zgodność 10⁻¹²); symulacja pokrycia 5 metod na danych o znanej zależności (16 komórek, 1000/500 powtórzeń) | zarejestrowana metoda Q **niedopuszczalna** (min. pokrycie 0,926); wybrana N; „reset” 73 → 70; **reset VMS utrzymany** (Δ = 0,180 [0,147; 0,212]) |
| A8 — hipotezy zerowe | MI surowa / nadwyżka nad marginesami / nadwyżka nad tasowaniem | przez granicę wg marginesów: VMS −0,009 (p = 0,92), rejestry 0,172 i 0,318 (p = 0,0005) |
| B — kalibracja | 1000 ziaren NULL-SHUF i BANANA, α = 0,05 i 0,01, przedziały Cloppera–Pearsona | potwierdzona przy 0,01: H1a, H1b, H12b/P5b, P1-sel, H8b, reset P4b; **liberalne: H4/P4, H12a/P5a** |
| C — H12 | zagnieżdżone LOO po foliach | b′ i ΔLL VMS bez zmian |
| D — serie 4–6 | etykiety rozdzielone; swoistość bez ilorazu; kontrast parowany D | seria 4: „nie dotyczy” 104 / „nie potwierdzono” 4; seria 5: rejestry „osłabia”; seria 6: hebrajski i arabski P5b nieskalibrowane, skala VMS wykluczona 4/4 |
| E — H5–H7 | permutacja w obrębie folio, bootstrap po foliach, typy | H5b-s odporny; 6 testów: efekt o wielkości progu wykluczony |
| F, G — H0, H11, słownictwo | macierze pomyłek; tabela statusów (67 wierszy, 7 etykiet, 2 kolumny niezależności); erraty | wniosek końcowy **2** bez zmian |

Otwarte: kalibracja pełnych potoków solverów i generatorów (serie 7–10, z wyborem konfiguracji), test równoważności dla
mechanizmów serii 4–5, walidacja H0 przez człowieka.

## Seria 12 (2026-12-07/08): domknięcie warstwy wnioskowania po drugim przeglądzie (rejestracja R16, plik `R16_SERIES12.md`)

Rejestracja `5275bd2` (z tekstem przeglądu) przed kodem `bce4f4e`; odstępstwa D1 (przed wynikami walidacji) i D2 (przed
wynikami `exclusion`). Liczby: [`results/series12/SUMMARY_S12.md`](results/series12/SUMMARY_S12.md); status:
[`results/series12/STATUS_TABLE_S12.md`](results/series12/STATUS_TABLE_S12.md); wnioski:
[`results/series12/CONCLUSIONS_S12.md`](results/series12/CONCLUSIONS_S12.md); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S12.md`](negative_results/NEGATIVE_RESULTS_S12.md). Nie zawiera próby odczytu.

| część | co zrobiono | wynik |
|---|---|---|
| A — etykiety | dwie osie kalibracji (nadwyżka nad α; tolerancja 2α) → siła wnioskowania; kolumny „kryterium” i „siła”; liczba różnych analiz | 19 wierszy WYKRYTY (z dopiskami) = 16 analiz; z siłą ZWALIDOWANA 10 = **7 analiz** |
| B — walidacja N | N zamrożone; nowe ziarna; 42 komórki × 1000; generatory HOM, HET (efekt folio), MASK (zwroty) | HOM częściowo; **HET i MASK niezwalidowane** (pokrycie górnej granicy C 0,85–0,91) |
| C — kryterium C | C = adj_a − 0,5·adj_w, górna granica < 0; scenariusze graniczne ρ 0,45–0,80 | HOM w normie; **HET: 10,9–14,2% fałszywych resetów przy ρ ≈ 0,49** → nieskalibrowane; reset VMS → **NIESKALIBROWANY** |
| D — budżet produkcyjny | 1000 NULL-SHUF + 1000 BANANA z n jak w wyniku VMS | H1c, H3/P3, P2-sel → zwalidowana; **H1a, H8b → nierozstrzygnięta**; P5a nadal nieskalibrowany |
| E — pokrycie górnych granic | RR (H5–H7) i ΔLL (seria 6) na znanych efektach | RR **zwalidowane** (fałszywe wykluczenie 3,0% i 3,6%); ΔLL częściowo; RR = 2,0 niewykonalne (D2) |
| F — seria 5 | kontrola NC-M dopasowana do długości, pozycji, glifu | swoistość 3/3, ale duży niedobór par; wiersze „osłabia” → nieskalibrowane |
| G — H12 | pełne blokowe CV wszystkich komponentów | b, b′, ΔLL VMS bez zmian; P5a nieskalibrowany, P5b zwalidowany |
| H — seria 6 | p randomizacyjne kontrastu D + kalibracja 1000 ziaren | ARA zwalidowany (niewykryty), **HEB nieskalibrowany** |

Przewidywania R16 §10: trafione 3 z 7. Otwarte: kalibracja solverów 7–9, reguła 13/16 z selekcją, łączny profil miar,
walidacja H0 przez ludzi, testy równoważności, metoda przedziału P4b odporna na heterogeniczność folio, podział po kartach
(seria 13 — projekt).

## Seria 13 (2026-12-08/09): podział bez przecieku, kolejność bifoliów, domknięcie serii 12 (rejestracja R17, plik `R17_SERIES13.md`)

Rejestracja `7ac59d6` (z tekstem trzeciego przeglądu i kolejnościami Layfielda i Davis jako danymi z hashem) przed kodem
`7860c2b`. Pierwszy push rejestracji na GitHub: `c07c5a2` (ok. 13:45 UTC 8 XII), po części obliczeń (I4). Liczby:
[`results/series13/SUMMARY_S13.md`](results/series13/SUMMARY_S13.md); status:
[`results/series13/STATUS_TABLE_S13.md`](results/series13/STATUS_TABLE_S13.md); wnioski:
[`results/series13/CONCLUSIONS_S13.md`](results/series13/CONCLUSIONS_S13.md); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S13.md`](negative_results/NEGATIVE_RESULTS_S13.md). Nie zawiera próby odczytu.

| część | co zrobiono | wynik |
|---|---|---|
| A — przeciek | podział po bifoliach i po kartach (ZL3b `$Q`/`$B`), kalibracja 1000 + 1000 ziaren, 5 fałd, ręka wyłączona, 200 + 200 losowych podziałów | 11/11 testów z kryterium; 7 ZWALIDOWANA (4/5 zjawisk); przeciek zaniża P1/P2/H8b, lekko zawyża H11 i P5 |
| B — singuliony | Z_gap po wszystkich 120/720 kolejnościach w każdej replice; zera N1–N3; kolacja syntetyczna z ciągłością | moc 0,06/0,08 → **NIEROZSTRZYGNIĘTE**; T: najlepsza kolejność = L-D, ale p 0,11–0,63 |
| C1 — rozbicie HET | efekt folio / modele A/B / rozkłady pozycyjne osobno | pozycyjne psują C (obciążenie −0,012…−0,048), folio zaniża wariancję w małych tekstach |
| C2 — 5000 ziaren | testy krawędzi i pozycji; H4 z budżetem produkcyjnym | wszystkie ZWALIDOWANA (H1a, H8b też); H4 NIEWYSTARCZAJĄCA |
| C3 — RR | scenariusze 1,25 i 1,45 | rodzina RR CZĘŚCIOWO ZWALIDOWANE |

Przewidywania R17 §5: trafione 5 z 8. Błędy i zdarzenia: I1–I6
(`negative_results/IMPLEMENTATION_ERRORS_S13.md`), w tym nieodpowiednia kontrola NULL-SHUF dla H11 (I3).

## Seria 14 (2026-12-10/11): rysunek rośliny a tekst strony (rejestracja R18, plik `R18_SERIES14.md`)

Rejestracja `0e55995` przed kodem `78becef`; odstępstwo D1 `d9ace41` po kalibracji, przed etapem `vms`. Liczby:
[`results/series14/SUMMARY_S14.md`](results/series14/SUMMARY_S14.md); wnioski:
[`results/series14/CONCLUSIONS_S14.md`](results/series14/CONCLUSIONS_S14.md); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S14.md`](negative_results/NEGATIVE_RESULTS_S14.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| dane | 119 stron zielnika z wektorem `dino_crop` (seria 7); 3866 par dozwolonych (różne składki, ten sam język) | — |
| K1 | tokeny przetasowane między stronami w warstwach, 1000 ziaren | S-A 0/1000, S-B 5/1000 — ZWALIDOWANA |
| K2 | tekst z reguł samokopiowania, 200 ziaren (rejestracja) / 1000 (D1) | 200: S-B 2/200 NIEROZSTRZYGNIĘTA; 1000: 3/1000 i 5/1000 ZWALIDOWANA |
| K3 | wstawiona „nazwa” grupy wizualnej, k ∈ {10, 20}, m ∈ {1, 2, 3}, 1000 ziaren na wariant | moc 0,948–1,000 |
| VMS T1 × wycinek | S-A, S-B, 10 000 permutacji w warstwach, Holm, α = 0,01 | S-A 0,0758 (p_Holm 0,0435); S-B 0,5802 (p_Holm 0,0102) |
| decyzja | R18 §5 / wg D1 | **NIEROZSTRZYGNIĘTE** / **NIEWYKRYTY** |

Przewidywania R18 §6: trafione 1 z 5. Błędy i zdarzenia: I1–I5
(`negative_results/IMPLEMENTATION_ERRORS_S14.md`), w tym błąd rozdzielczości K2 (I1).

## Seria 15 (2026-12-11/18): rysunek rośliny bez pisma a tekst strony (rejestracja R19, plik `R19_SERIES15.md`)

Przegląd projektu R18 i odpowiedź: [`docs/s14_review/`](docs/s14_review/). Rejestracja `83cffd3` przed kodem `c3db195`.
Liczby: [`results/series15/SUMMARY_S15.md`](results/series15/SUMMARY_S15.md); wnioski:
[`results/series15/CONCLUSIONS_S15.md`](results/series15/CONCLUSIONS_S15.md); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S15.md`](negative_results/NEGATIVE_RESULTS_S15.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| obrazy | 119 stron IIIF 1024 px; maska rośliny (farba + kreski stykające się z rośliną), IMG-P bez pisma, IMG-B sama warstwa pisma; DINOv2 jak w serii 7 | 0 pustych masek |
| kontrola jakości | 30 plansz ocenionych przed statystyką związku | wyłączone 3 (f35r, f44v, f87v); 19 stron z utratą dużej części rośliny (analiza czułości) |
| V-CHECK | 40 ślepych porównań NN / losowy partner, klucz zahashowany przed oceną | NN w 32/40 (CP [0,64; 0,91]) |
| zero N-CS | przesunięcie cykliczne (± odbicie) w 17 blokach składka × język × ręka | 10^15,5 przypisań, 3 strony nieruchome |
| K1 / K-SS / K2 | 1000 ziaren każda | ZWALIDOWANA / ZWALIDOWANA / **S-A 20/1000 — NIEWYSTARCZAJĄCA** |
| K3 | 5 wariantów „nazwy”, 1000 ziaren każdy | moc reguły: EXACT2 0,951; EXACT1, NOISY, PARTIAL 0,000; MISMATCH 0,003 |
| VMS T1 × IMG-P | S-A, S-B, 10 000 losowań N-CS, Holm, α = 0,01 | S-A −0,0153 (p 0,638); S-B 0,4846 (p 0,634) |
| decyzja | R19 §8 | **NIEROZSTRZYGNIĘTE** (K2) |

Pomocniczo: obraz całej strony pod N-CS S-A 0,0752 (p 0,213), sama warstwa pisma S-A 0,0480 (p 0,070). ES15-1 (post hoc):
podobieństwo obrazu całej strony i tekstu maleje z odległością folio, podobieństwo rośliny bez pisma nie. Przewidywania
R19 §9: trafione 3 z 6. Zdarzenia i ograniczenia: I1–I6 (`negative_results/IMPLEMENTATION_ERRORS_S15.md`).

## Seria 16 (2026-12-18): turniej historycznych mechanizmów zapisu (rejestracja R20, plik `R20_SERIES16.md`)

Projekt [`docs/s16_proposal/TOURNAMENT_DRAFT.md`](docs/s16_proposal/TOURNAMENT_DRAFT.md); przegląd własny przed
rejestracją (P1–P13) [`docs/s16_proposal/SELF_REVIEW.md`](docs/s16_proposal/SELF_REVIEW.md). Rejestracja `dcf5954` →
D1 `2f39513` → kod `9aaca0d`; D2 `004b0f8` w trakcie replik. Liczby:
[`results/series16/SUMMARY_S16.md`](results/series16/SUMMARY_S16.md); wnioski:
[`results/series16/CONCLUSIONS_S16.md`](results/series16/CONCLUSIONS_S16.md); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S16.md`](negative_results/NEGATIVE_RESULTS_S16.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| generatory | 11 rodzin, 326 konfiguracji, ciągi jednostek VMS TRAIN, warstwa wiersza z VMS TRAIN | 16 300 replik |
| dopasowanie i ranking | wybór konfiguracji na TRAIN; gęstość Gaussa (Ledoit–Wolf) i adekwatność na TEST | — |
| C1 | 110 celów o znanej rodzinie, teksty jawne odłożone | H: 56/110 (ranking: 95/110); W: 42/110 |
| C2 | 100 celów spoza turnieju (BABBLE, VIG, TRANS, BANANA) | H: 7/100 fałszywych (VIG → R2); W: 2/100 |
| VMS | profil H i W | najwyższa gęstość R1 (adekwatność 6/14); najlepsza adekwatność 9/14 (M5) |
| decyzja | R20 §7 | **NIEROZSTRZYGNIĘTE** (kalibracja) |

Przewidywania R20 §8: trafione 1 z 6. Zdarzenia: I1–I6 (`negative_results/IMPLEMENTATION_ERRORS_S16.md`), w tym dwa
błędy, które przegląd własny mógł złapać (I2, I4).

## Seria 17 (2026-12-18/19): turniej z pulami tekstów jawnych (rejestracja R21, plik `R21_SERIES17.md`)

Przegląd własny (S1–S10) i pilot bez VMS: [`docs/s17_proposal/`](docs/s17_proposal/). Rejestracja `bc67d84` → kod
`ad00cc3`; D1 (budżet słów Naibbe) `ac94f81` w trakcie replik. Liczby:
[`results/series17/SUMMARY_S17.md`](results/series17/SUMMARY_S17.md); wnioski:
[`results/series17/CONCLUSIONS_S17.md`](results/series17/CONCLUSIONS_S17.md); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S17.md`](negative_results/NEGATIVE_RESULTS_S17.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| pule | dokumenty na język podzielone na pulę replik i pulę celów; kopie tego samego tekstu razem | wspólne 8-gramy: 0 (LAT, ITA, DEU), 16 (HEB), 2 (ARA) |
| pilot | 7 konfiguracji, bez VMS | adekwatność prawdziwej konfiguracji ≥ 12/15: 93% (seria 16: 45%) |
| C1 / C2, profil H17 | 110 / 100 celów | 89/110, 0 fałszywych / **6/100** (TRANS → R2) — niezaliczona |
| C1 / C2, profil W17 | jw. | 86/110, 4 fałszywych / 3/100 — **zaliczona** |
| VMS | H17 i W17 | H17: najlepsza adekwatność 10/15; W17: 6/11, brak zwycięzcy |
| decyzja | R21 §5 | H17 **NIEROZSTRZYGNIĘTE**; W17 **ŻADNA Z BADANYCH RODZIN** |

Przewidywania R21 §6: trafione 4 z 6. Zdarzenia: I1–I5 (`negative_results/IMPLEMENTATION_ERRORS_S17.md`).

## Seria 18 (2026-12-19/20): rodziny złożone i lokalnego podobieństwa (rejestracja R22, plik `R22_SERIES18.md`)

Przegląd własny (S1–S13) i pilot bez VMS (dwa przebiegi): [`docs/s18_proposal/`](docs/s18_proposal/). Rejestracja
`9fec0f1` → kod `dd6376c`; bez odstępstw. Liczby: [`results/series18/SUMMARY_S18.md`](results/series18/SUMMARY_S18.md);
wnioski: [`results/series18/CONCLUSIONS_S18.md`](results/series18/CONCLUSIONS_S18.md) (twierdzenia liczbowe sprawdzane
przez `tools/s18_check_conclusions.py`); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S18.md`](negative_results/NEGATIVE_RESULTS_S18.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| F18 | 3 kandydatów w pilocie; dwa pierwsze zależne od klucza | lag2: przestawienie 0,000–0,022, homofonia 0,025–0,177 |
| turniej | 16 rodzin, 486 konfiguracji, 24 300 próbek replik | — |
| C1 / C2, profil H18 | 160 / 150 celów (6 typów C2, w tym AUTO i TRANSH niewidziane w pilocie) | 119/160, 7 błędnych / **11/150** (VIG → X1 7/25) — niezaliczona |
| C1 / C2, profil W18 | jw. | 107/160, **10 błędnych** / 6/150 — niezaliczona |
| VMS | H18 i W18 (opis) | H18: najwyższe ℓ M2 (8/16), najlepsza adekwatność 11/16; W18: M2 7/12 |
| decyzja | R22 §5 | **NIEROZSTRZYGNIĘTE** (obie kalibracje) |

Przewidywania R22 §6: trafione 0 z 6. Zdarzenia: I1–I6 (`negative_results/IMPLEMENTATION_ERRORS_S18.md`); najważniejszy
I5 — przegląd własny nazwał ryzyko nowych rodzin, ale pilot go nie zmierzył.

## Seria 19 (2026-12-22): powtórka turnieju 11 rodzin z F18 (rejestracja R23, plik `R23_SERIES19.md`)

Przegląd własny (S1–S9): [`docs/s19_proposal/`](docs/s19_proposal/). Rejestracja `1f030c4` → kod; D1 (różnice cech VMS
między seriami, w etapie `report`, decyzje bez zmian). Liczby:
[`results/series19/SUMMARY_S19.md`](results/series19/SUMMARY_S19.md); wnioski:
[`results/series19/CONCLUSIONS_S19.md`](results/series19/CONCLUSIONS_S19.md) (sprawdzane przez
`tools/s19_check_conclusions.py`); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S19.md`](negative_results/NEGATIVE_RESULTS_S19.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| turniej | 11 rodzin, 326 konfiguracji, profile H18/W18, ziarna R23 | 16 300 próbek replik |
| C1 / C2, profil H18 | 110 / 150 celów | 82/110, **6 błędnych** / 0/150 — niezaliczona |
| C1 / C2, profil W18 | jw. | 84/110, 5 błędnych / 6/150 — **zaliczona** |
| VMS | H18 i W18 | W18: najlepsza adekwatność 7/12, brak zwycięzcy; H18: 11/16 |
| decyzja | R23 §5 | H18 **NIEROZSTRZYGNIĘTE**; W18 **ŻADNA Z BADANYCH RODZIN** |

Przewidywania R23 §7: trafione 3 z 6. Zdarzenia: I1–I3 (`negative_results/IMPLEMENTATION_ERRORS_S19.md`).

## Seria 20 (2026-12-22/23): turniej 11 rodzin z F19 (rejestracja R24, plik `R24_SERIES20.md`)

Przegląd własny (S1–S9) i pilot bez VMS: [`docs/s20_proposal/`](docs/s20_proposal/). Rejestracja `c7f8a5a` → kod;
bez odstępstw. Liczby: [`results/series20/SUMMARY_S20.md`](results/series20/SUMMARY_S20.md); wnioski:
[`results/series20/CONCLUSIONS_S20.md`](results/series20/CONCLUSIONS_S20.md) (sprawdzane przez
`tools/s20_check_conclusions.py`); wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S20.md`](negative_results/NEGATIVE_RESULTS_S20.md). Nie zawiera próby odczytu.

| element | co zrobiono | wynik |
|---|---|---|
| F19 | 3 kandydatów, wszyscy określeni dla 326 konfiguracji | edgemid: cele R1 w zakresie R3 20%, R3 w zakresie R1 4% |
| turniej | 11 rodzin, 326 konfiguracji, 20 replik TRAIN + 40 TEST, ziarna R24 | 19 560 próbek |
| C1 / C2, profil H20 | 110 / 150 celów | 92/110, 1 błędny / 1/150 — **zaliczona** |
| C1 / C2, profil W20 | jw. | 91/110, 1 błędny / 0/150 — **zaliczona** |
| VMS | H20 i W20 | H20: M2 8/17 (najlepsza adekwatność 9/17); W20: M4 5/13 (najlepsza 7/13) |
| decyzja | R24 §5 | H20 i W20 **ŻADNA Z BADANYCH RODZIN** |

Przewidywania R24 §7: trafione 6 z 6. Zdarzenia: I1–I3 (`negative_results/IMPLEMENTATION_ERRORS_S20.md`).

## Seria 21 (2026-12-23): rodziny lokalnego podobieństwa o sile pośredniej — zamknięta przed rejestracją

Generator: `methods/s21_mechanisms.py`; pilot i reguła: [`docs/s21_proposal/`](docs/s21_proposal/); opis
eksploracyjny: `results/series21/explore_f16.json`; wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S21.md`](negative_results/NEGATIVE_RESULTS_S21.md). Obie rodziny wypadły w
mini-kalibracji pilotu (S5 wygrywa cele S4, S4 wygrywa cel M3, S4 2/5 własnych w H20), więc nie ma rejestracji R25 ani
decyzji.

## Seria 22 (2026-12-23): pismo z formami pozycyjnymi — zamknięta przed rejestracją

Generator: `methods/s22_mechanisms.py` (testy: `tests/test_series22.py`); pilot i reguła:
[`docs/s22_proposal/`](docs/s22_proposal/); eksploracja: `results/series22/explore_p1.json`; wyniki negatywne:
[`negative_results/NEGATIVE_RESULTS_S22.md`](negative_results/NEGATIVE_RESULTS_S22.md). P1 nie przeszła reguły pilotu
(W20: 2/5 własnych celów), więc nie ma rejestracji ani decyzji.

## Serie 23–25 (2026-12-23)

| seria | rejestracja | co zrobiono | wynik |
|---|---|---|---|
| 23 | `R27_SERIES23.md` | 6 modeli zastępczych VMS (TRAIN → TEST); E→S i Δ z literatury | F19: budowa słowa; F2: słownik całych słów; F8, F11, F18: sąsiednie słowa; F16, F17, efekty wiersza: żaden model. E→S 0,800 (replikacja), Δ znikome. Przewidywania 5/6 |
| 24 | `R28_SERIES24.md` | 8 dodatkowych języków (UD) w R1, R2, R3, M3; 406 konfiguracji | kalibracja H20 97/110, W20 92/110 (zaliczone); **ŻADNA Z BADANYCH RODZIN**; najbliżej mandaryński pinyin (9/17). Przewidywania 6/6 |
| 25 | — (wykonalność) | segmentacja słów na 6 skanach | 19% wierszy z dokładną liczbą słów — test kształtów niewykonalny |

Wyniki negatywne i błędy: `negative_results/NEGATIVE_RESULTS_S23.md`–`S25.md`, `IMPLEMENTATION_ERRORS_S23.md`–`S25.md`.

## Ograniczenia

- H1 (efekty pozycyjne) to replikacja: widziałem je na pełnym korpusie przed rejestracją (ujawnione w `PRE_REGISTRATIONS.md` §0).
- Kontrola średniowieczna (seria 2) nie obejmuje form końcowych liter poza ReF (normalizacja transkrypcji CREMMA/HTRomance),
  jest zdominowana przez niemiecki ReF (52 ze 105 rękopisów) i ma tylko 15 rękopisów medyczno-astrologicznych; test P4
  jest źle skalibrowany na rękopisach (N14), a jego następca P4b ma wadę obciążenia przy filtrze ≥ 2 glify (N18, N19).
- Reguła wieloziarnowa R7 i wariant P4b-S powstały po obejrzeniu wyników (ujawnione w R7.0 i w E8).
- Projekt H12 i przedział w H4 poprawiono (R2–R4); R4 powstała po obejrzeniu wyników TRAIN (przed TEST). Uzasadnienie
  „przedział z podpróbek jest konserwatywny” (R4) okazało się błędne — seria 11, część A.
- Testy VMS serii 2–11 używają TEST znanego z serii 1 (projekt sekwencyjny): to sprawdzanie metod i analiza odporności,
  nie niezależne potwierdzenia (kolumny niezależności w `results/series11/STATUS_TABLE.md`).
- Odczyt skanów (H0) wykonał model językowy znający hipotezę; wycinki są w `results/scan_check/` do weryfikacji.
- Jeden losowy podział foliów (ziarno 1912); H11 miesza sekcję z ręką pisarską tam, gdzie się pokrywają.
- Jednostką podziału jest strona, nie karta: recto i verso 46 z 99 kart leżą w różnych częściach (seria 12, I4), więc
  „TRAIN → TEST” dla modeli i wyborów uczonych na TRAIN nie jest niezależne na poziomie karty, ręki ani tematu.
- Przedział N dla P4b nie przeszedł walidacji przy heterogeniczności folio (seria 12, NS12-1); wszystkie decyzje „reset”
  są nieskalibrowane.
- Seria 13 sprawdziła podział po bifoliach na jednym ziarnie (plus 5 fałd i opisy). Kalibracja na tym podziale ma 1000
  ziaren, a kontrola NULL-SHUF nie nadaje się do kalibracji H11 (I3).
- Kolejności bifoliów nie da się rozstrzygnąć podobieństwem stron (moc 6–8%). Brak kontroli na kodeksach o znanej
  kolacji fizycznej.
- Serie 23–24: modele zastępcze uczone na TRAIN nie odtworzą cech, w których TRAIN i TEST się różnią; teksty
  ośmiu nowych języków są współczesne (poza starofrancuskim i staroruskim), a wietnamska pula replik jest mała.
- Seria 20: F19 rozdziela R1 i R3 tylko częściowo (pilot: 20% celów R1 w zakresie R3); wynik „żadna” dotyczy 11 rodzin
  i 326 konfiguracji, nie mechanizmów spoza turnieju.
- Seria 19: W18 przeszedł kalibrację na granicy (5/110 błędnych przy dozwolonych 5); wybór konfiguracji na VMS zależy
  od ziaren replik (ES19-1). Cechy z tasowaniami (F11, F12, F16, F18) różnią się między seriami w 3.–4. miejscu po
  przecinku (ziarno z etykiety).
- Seria 18: obie kalibracje niezaliczone, więc wynik na VMS jest tylko opisem. Kontrfakt „turniej bez nowych rodzin”
  (ES18-2) jest post hoc i wymaga zarejestrowanej powtórki. Nowe rodziny projektowałem, znając cechy VMS z serii 17.
- Seria 17: wynik „żadna z badanych rodzin” (W17) dotyczy tylko 326 zarejestrowanych konfiguracji, 5 języków i badanych
  dokumentów; nie obejmuje mechanizmów złożonych ani spoza turnieju. H17 nie przeszedł kalibracji (przestawienie →
  homofonia).
- Seria 16: repliki mają jeden tekst jawny na język, więc test adekwatności nie odróżnia złego mechanizmu od złego tekstu
  jawnego (I4); generator samokopiowania z limitem długości (D2) nie jest już generatorem D6 serii 7.
- Seria 15: oceny jakości obrazów i V-CHECK wykonał autor analizy (model językowy), nie niezależni ludzie; zero N-CS nie
  usuwa fałszywych alarmów S-A dla tekstu generowanego regułami w kolejności folio (K2, przyczyna nieustalona); moc
  procedury jest niska poza najczystszym modelem sygnału.
- Seria 14 mierzy podobieństwo rysunków wektorami DINOv2, nie identyczność gatunku; moc K3 jest optymistyczna (grupy z
  tych samych wektorów, wstawienia do prawdziwego tekstu VMS). K2 to uproszczony generator samokopiowania, nie
  implementacja Timma i Schinnera. Decyzja główna serii 14 jest NIEROZSTRZYGNIĘTE z powodu błędu projektu K2 (I1).
- Seria 7: TEST VMS był wcześniej używany do ewaluacji (nie do dopasowania); progi ARI a priori; K HMM na górnej granicy
  siatki; generatory D6 i D7 obciążone wadami implementacji; najważniejsze zielniki referencyjne niedostępne z tej sesji
  (pełna lista: `results/negative_findings.md`, N38; szczegóły: `negative_results/NEGATIVE_RESULTS_S7.md`).
- Seria 8: parametry dekodera ustalone na prototypie (dane nierejestrowane); VMS poza skalibrowanym obszarem dekodera
  (liczba morfów, reguły krawędzi); niemiecki i hebrajski nietestowane; testy cribów ślepe na szyfr rozwlekły i częściowo
na homofonię (0–12/20 wykryć); odczyty nazw
  miesięcy z literatury; kalibracja przerwana limitem sesji i wznowiona z cache (N45, `IMPLEMENTATION_ERRORS_S8.md`).
- Seria 9: łacina średniowieczna tylko w transkrypcjach dyplomatycznych (skróty nierozwinięte; wariantu z rozwiniętymi
  skrótami brak); brak drugiego korpusu HEB/ARA; m3 to pojedyncze przebiegi; podział po składkach dał TEST z jednej
  składki; test okresowości nieskalibrowany; etap audytu przerwany restartem kontenera i wznowiony z cache
  (N46–N52, `IMPLEMENTATION_ERRORS_S9.md`).
- Seria 10: transkrypcja karty klucza ze zrzutu ekranu, bez paleografa; zapis znaków klucza w jednostkach VMS i granice
  słów to założenia; włoski tekst jawny to Dante (ITA-D za krótki); K4 zaliczone po odchyleniu D2 (N53–N56,
  `IMPLEMENTATION_ERRORS_S10.md`).

## Jak to jest zbudowane (chronologia w historii gita)

| commit | treść |
|---|---|
| `87ccba0` 12:11 UTC | dane surowe, parser IVTFF (`analysis/corpus.py`), zamrożony podział TRAIN/TEST, `PRE_REGISTRATIONS.md` R1 — przed napisaniem jakiegokolwiek kodu statystycznego |
| `b9968a3` 17:32 UTC | poprawka R2 (przed jakimkolwiek wynikiem), korpusy kontrolne, pierwsze moduły statystyczne (jeszcze nieuruchamiane) |
| `66b9af5` 17:39 UTC | poprawka R3 (wymuszona przez test jednostkowy, przed wynikami), `run_all.py`, testy, poprawki H11/H12 |
| `f82357e` | wyniki TRAIN + poprawka R4 (po TRAIN, przed TEST) |
| `61c36cc` | wyniki TEST i rozstrzygnięcia — bez zmian w kodzie i progach |
| `fd791ab` | analizy eksploracyjne E1–E3 (oznaczone, nie zmieniają rozstrzygnięć) |
| `fb9ce21` → następny | H0: odczyty ze skanów zacommitowane przed porównaniem z ZL3b |
| `a43f87e` 23:07 UTC | **seria 2:** korpusy dyplomatyczne (111 rękopisów) + rejestracja R5 — przed kodem analiz serii 2 i przed jakąkolwiek statystyką pozycyjną na tych danych |
| `3825979` | R5: poprawka znacznika czasu na czas commitu (treść bez zmian) |
| `dbea108` | kod serii 2, testy (tylko dane syntetyczne), poprawka R6 (przed wynikami) |
| `07c29b5` | poprawka obliczeniowa (kwantyle z wartościami ∞), przed zapisaniem jakiegokolwiek wyniku |
| `530fef9` | wyniki TRAIN serii 2 (zacommitowane przed TEST) |
| `2c22cae` | wyniki TEST serii 2 i rozstrzygnięcia — bez zmian w kodzie i progach |
| `6e86652` → następne | analizy eksploracyjne E4–E7 (post hoc), raport serii 2, poprawki po weryfikacji faktów |
| `20fcd5e` 10:48 UTC 3.10 | **seria 3:** rejestracja R7 (NULL-SHUF-50, P4b) — przed kodem i jakimkolwiek obliczeniem serii 3 |
| `d5008f8` | kod serii 3 i testy (tylko dane syntetyczne) |
| `9714cf5` | wyniki TRAIN serii 3 (P4b na połówkach TRAIN, tylko raport), przed TEST |
| `6151738` | wyniki TEST serii 3 i decyzje — bez zmian w kodzie i progach |
| `1553b85` | generator raportu i `SUMMARY_S3.md` (wyniki rejestrowane) |
| `47d9625`, `d0dbfc3` | kod E8 / E8e (post hoc) zacommitowany przed uruchomieniem |
| `3ce4b57` → następne | wyniki E8, sekcja 4 raportu, dokumentacja serii 3 |
| `2359dfc` | bramka rejestracji „tylko dopisywanie” (naprawa blokady ponownego uruchomienia serii 1–2) — przed R8 |
| `025fab6` | **seria 4:** rejestracja R8 — przed kodem i obliczeniami serii 4 |
| `9158b6c` | kod serii 4 i testy (tylko dane syntetyczne) |
| `630fa24` → następne | wyniki serii 4, raport, dokumentacja |
| `eba8523` | **seria 5:** rejestracja R9 — przed kodem i obliczeniami serii 5 |
| `5bb44e9` | kod serii 5 i testy (tylko dane syntetyczne); bramka sprawdza kolejność rejestracja → kod w git |
| `5b84596` → następne | wyniki serii 5, raport, dokumentacja |
| `dc4f18e` | **seria 6:** dane hebrajskie i arabskie (tylko wybór wierszy i liczności) + rejestracja R10 — przed kodem analiz |
| `5e152b3` | kod serii 6 i testy (tylko dane syntetyczne) |
| `b80d84a` → następne | wyniki serii 6, raport, dokumentacja |
| `48fab9e` 18:36 UTC | **seria 7:** rejestracja R11 (`R10_AI_DECIPHERMENT.md`), przegląd metod, inwentarz kolekcji — przed kodem i obliczeniami |
| `cd25481` 20:18 UTC | kod serii 7 i testy (dane syntetyczne; testy generatorów D i tekstów jawnych czytają też parametry VMS TRAIN, udziały sekcji/rąk VMS TEST i korpusy kontrolne — bez cech VMS TEST) + odchylenia D1–D8 zapisane przed obliczeniami |
| `3adac99` | naprawa błędu E1 (pula ilustracji) przed jakąkolwiek statystyką E; odchylenie D9 |
| `7b938f6` 22:33 UTC | ES7-1 (post hoc) zapisana po dopasowaniu D6 na TRAIN; zacommitowana ok. 3 min po zapisaniu wyników D na TEST (`ppc.json`, 22:30:45) — że ich wcześniej nie oglądałem, deklaruję; git tego nie dowodzi |
| `883fcf0` → następne | wyniki serii 7, raport, dokumentacja; poprawki po niezależnej weryfikacji faktów (E3–E7) |
| `3ff24b2` 14:13 UTC 4.10 | **seria 8:** rejestracja R12 (`R12_VERBOSE_CRIB.md`) + prototypy wykonalności (`docs/s8_prototypes/`) — przed kodem produkcyjnym i obliczeniami |
| `13b8955` 14:23 UTC | kod serii 8 i testy (dane syntetyczne) + odchylenia D1–D8; start kalibracji |
| `9f2ece8` 16:37 UTC | ES8-1 (post hoc) zapisana po wynikach kalibracji, przed przebiegami zerowymi i VMS |
| `82e21d6` → `d9560cd` | wyniki kalibracji (zacommitowane przed VMS) → wyniki VMS |
| `49f0a40` | odchylenie D9 (równoważne przeszukiwanie H-K2) — przed wynikami H-K2 na VMS |
| `aae27c3` → następne | wyniki cribów, raport, dokumentacja |
| `56890bd` 21:22 UTC 4.10 | **seria 9:** ocena planów (`PLAN_S9.md`) i rejestracja R13 — przed kodem i obliczeniami |
| `b4df871` 21:30 / `40c44c4` 21:41 | kod Fazy 0.5 + D1; kod planów 1, 5, 3a + D2 (testy syntetyczne i strukturalne na korpusach, bez statystyk audytu i planów) |
| `b687f20` 23:22 | wyniki Fazy 0.5 (PK2) — przed jakąkolwiek kalibracją planów |
| `d6807e2` → `b66c754` | kalibracja planu 1 (przed VMS) → etap VMS planu 1 (tylko opis) |
| `4fc2671` → `ffae23d` → `5422db8` | podział po składkach + TRAIN → D3 → TEST planu 5 |
| `56878ab` → `9ff7e15` → następne | plan 3a → decyzja → dokumentacja |
| `fa6072d` 20:10 UTC 10.10 | **seria 10:** rejestracja R14 + transkrypcja karty klucza — przed kodem i generowaniem tekstów |
| `7f2994e` → `3e66d12` → `a7e7b80` | kod + D1 → D2 (po wyniku K4) → kalibracja (przed VMS) |
| `5dcd019` → `a4a484e` → następne | porównanie z VMS → decyzja → dokumentacja |
| `1fa7740` 04:54 UTC 7.12 | **seria 11:** rejestracja R15 + tekst przeglądu zewnętrznego — przed kodem i obliczeniami |
| `5818d09` → `8e3789c` → `2ab9f25` | kod + D1 → regresja (po I1) → symulacja pokrycia (M* = N) |
| `87cb791` → następne | kalibracja 1000 ziaren (I2, I3) → zastosowanie (I4) → raport → odtworzenie → dokumentacja |
| `5275bd2` 14:43 UTC 7.12 | **seria 12:** rejestracja R16 + tekst drugiego przeglądu — przed kodem i obliczeniami |
| `bce4f4e` → `fedbbbb` → `ed9b971` → `eaddf70` | kod → D1 (przed walidacją) → regresja + strojenie → walidacja N (42 × 1000) |
| `e7d4283` → `08ba67f` → `a1d45fa` → `7f98ed1` → `3b83bde` | D2 (RR = 2,0 niewykonalne; I1) → poprawka → pokrycie RR/ΔLL → kalibracja produkcyjna → zastosowanie |
| `083480c` → następne | kod raportu → raport → odtworzenie (bajtowo identyczne) → dokumentacja |
| `7ac59d6` 10:01 UTC 8.12 | **seria 13:** rejestracja R17 + trzeci przegląd + kolejności L-D (dane z hashem) — przed kodem |
| `7860c2b` → `dd8f967` → `9ca2a01` → `ab1aa19` → `c07c5a2` | kod → regresja + podziały → poprawka próbnika (I1) → testy, fałdy, przeciek → kolejność, RR (**pierwszy push**) |
| `3af3cc9` → `b3e3e76` → `7918270` → następne | kalibracja A → rozbicie HET (I2) → 5000 ziaren → raport → odtworzenie → dokumentacja |
| `0e55995` 10.12 | **seria 14:** rejestracja R18 (rysunek a tekst) — przed kodem |
| `78becef` → `e0fcad8` → `d9ace41` | kod → check + kalibracja (K2 nie zalicza; I1) → odstępstwo D1 (przed VMS) |
| `e06506a` → `4a936a6` → `39cfb4f` → `dc8cee0` → następne | etap k2ext → K2 na 1000 ziarnach → wynik VMS → raport → odtworzenie → dokumentacja |
| `ae01bbf` 11.12 | odpowiedź na przegląd serii 14, ES14-1 („wycinek” = cała strona), erraty |
| `83cffd3` 11.12 | **seria 15:** rejestracja R19 (rysunek bez pisma a tekst) — przed kodem; turniej przesunięty do serii 16 |
| `c3db195` → `f5b0f9f` → `258896c` → `2e8181a` | kod (18.12, I1) → obrazy i maski → oceny jakości → etap qc |
| `6534aea` → `b68379c` → `43b062a` → `8b40f08` | V-CHECK (skrót klucza) → oceny → odsłonięcie klucza → check |
| `b67657c` → `34f3d39` → `2a3c6a4` → `cc39a10` → `8535484` → następne | kalibracja (K2 nie zalicza) → VMS → raport → ES15-1 (post hoc) → odtworzenie → dokumentacja |
| `dcf5954` 18.12 | **seria 16:** rejestracja R20 + przegląd własny P1–P13 — przed kodem |
| `2f39513` → `9aaca0d` → `dae9da5` → `004b0f8` → `f817fe6` | D1 → kod → check → D2 (M7) → poprawka kodu M7 |
| `cafdf35` → `4c0c7b8` → `b1c5f5d` → `1cbd2e1` → `27df42b` → `3254ca6` → następne | repliki → cele → kalibracja (niezaliczona) → VMS → raport → ES16-1 → odtworzenie → dokumentacja |
| `bc67d84` 18.12 | **seria 17:** rejestracja R21 + przegląd własny S1–S10 + pilot (bez VMS) — przed kodem |
| `ad00cc3` → `245e6f3` → `ac94f81` → `43ecd0d` | kod → check → D1 (Naibbe) → poprawka kodu |
| `471f280` → `91dac5f` → `805de7c` → `3146113` → `fb12741` → `a41f8cb` → następne | repliki → cele → kalibracja (W17 zaliczona) → VMS → raport → ES17-1 → odtworzenie → dokumentacja |

Etap TEST odmawia uruchomienia, jeśli wyniki TRAIN nie są zacommitowane albo zmienił się tekst rejestracji zapisany
przy TRAIN. `PRE_REGISTRATIONS.md` jest dopisywany: kolejne serie dodają sekcje na końcu, a tekst zarejestrowany wcześniej
musi pozostać bajt w bajt prefiksem pliku (`analysis/paths.py: registration_intact`). Do 2026-10-03 bramka porównywała
skrót całego pliku, więc po dopisaniu R7 ponowne uruchomienie etapów TEST serii 1 i 2 było blokowane — poprawione
przed rejestracją R8. Seria 4 ma jeden etap; jej bramka (`run_series4.check_gate`) sprawdza obecność rejestracji R8
i brak niezacommitowanych zmian w `analysis/`, `tools/`, `tests/`.

## Struktura

```
voynich-verified-analysis/
├── README.md, LICENSE, CHANGELOG.md
├── PRE_REGISTRATIONS.md         hipotezy H0–H12 z progami + poprawki R2–R4; seria 2: R5, R6; seria 3: R7; seria 4: R8; seria 5: R9; seria 6: R10; seria 7: odsyłacz R11; seria 8: odsyłacz R12; seria 9: odsyłacz R13; seria 10: odsyłacz R14
├── R10_AI_DECIPHERMENT.md       seria 7: rejestracja R11 (metody AI i kryptoanalizy) + odchylenia D1–D9 + ES7-1
├── R12_VERBOSE_CRIB.md          seria 8: rejestracja R12 (dekoder szyfru rozwlekłego, criby) + odchylenia D1–D9 + ES8-1
├── PLAN_S9.md, R13_SERIES9.md   seria 9: ocena planów (Faza 0) i rejestracja R13 + odchylenia D1–D3 + uwagi po obliczeniach
├── R14_SERIES10.md              seria 10: rejestracja R14 (generator DIPL-15) + odchylenia D1–D2 + uwagi po obliczeniach
├── DATA_PROVENANCE.md           źródło, URL, data pobrania i SHA-256 każdego pliku danych
├── data/
│   ├── raw/                     ZL3b-n.txt, IT2a-n.txt (jedyne dane manuskryptu)
│   ├── controls/                korpusy kontrolne (łacina, Dante, 3× Naibbe, NULL-SHUF, BANANA), losowe słowniki
│   │   ├── diplomatic/          seria 2: 111 rękopisów (lines.tsv), rejestr rękopisów, skróty plików źródłowych
│   │   └── allograph/           seria 6: 94 rękopisy hebrajskie + 18 arabskich (lines.tsv), rejestr, ArabicShaping.txt
│   ├── split/folio_split.json   zamrożony podział foliów; quire_split.json — podział po składkach (seria 9)
│   ├── key_card/                seria 10: struktura karty klucza Tranchedino (JSON, odczyt roboczy; opis: docs/s10_key_card/)
│   └── SHA256SUMS
├── analysis/                    kod analiz (każdy moduł statystyczny ma test „wykrywa efekt / nie wykrywa na losowych danych”)
├── methods/                     seria 7: przegląd metod (REVIEW.md), HMM klas słów, model języka KN, solver, generatory, PPC;
│                                seria 8: dekoder szyfru rozwlekłego (verbose_decoder.py), ES8-1;
│                                seria 9: audyt modeli języka (lm_audit.py), test okresowości (periodicity.py),
│                                podział po składkach (quire_split.py), inwentarze jednostek (unit_inventories.py)
│                                seria 10: generator szyfru dyplomatycznego DIPL-15 (dipl15.py)
├── controls/                    seria 7: normalizacja tekstów 5 języków, BANANA-V, MONO-LAT, NAI-L, pseudo-sekcje
├── calibration/                 seria 7: szyfry o znanym kluczu K1–K4, protokół kalibracji i kryteria C1–C6;
│                                seria 8: szyfry rozwlekłe K4/K5 z prawdą tokenów, protokół i kryteria V1–V5;
│                                seria 9: protokół audytu (protocol_s9.py), szyfry polialfabetyczne (protocol_s9_p1.py)
├── cribs/                       seria 8: strony zodiaku, listy cribów, H-K1, H-K2, H-K3, inwentarz, mapa „Astra”
├── illustration_analysis/       seria 7: moduł obrazów (oddzielny), COLLECTIONS.md, pule IIIF/Wellcome, DINOv2, 3 poziomy twierdzeń
├── negative_results/            serie 7–10: wyniki negatywne i błędy implementacji
├── tests/                       214 testów pytest (dane syntetyczne z wszczepionym efektem, „banana”, tasowanie)
├── tools/                       podział, budowa kontroli, pobieranie danych i skanów, H0, raport
├── third_party/naibbe/          oryginalny kod szyfru Naibbe (M. Greshko, licencja MIT z obowiązkiem cytowania)
├── docs/ERRATA_voynich-morphemic-decryption.md, docs/s8_prototypes/ (prototypy serii 8 sprzed rejestracji)
└── results/
    ├── positive_findings.md     tylko wyniki, które przeszły kontrolę negatywną
    ├── negative_findings.md     wszystko, co nie przeszło, i ograniczenia
    ├── SUMMARY.md               wszystkie liczby (generowane z JSON)
    ├── train/, test/            surowe wyniki JSON każdego etapu + manifest (commit, SHA-256 rejestracji)
    ├── exploratory/             E1–E3
    ├── scan_check/              H0: pasy i wycinki skanów, odczyty, porównanie
    ├── series2/                 seria 2: train/, test/ (JSON + manifest), exploratory/ (E4–E7),
    │                            SUMMARY_S2.md, PER_MANUSCRIPT.md, MANUSCRIPTS.md
    ├── series3/                 seria 3: train/, test/ (P4b, NULL-SHUF-50, decyzje, manifest), exploratory/ (E8),
    │                            SUMMARY_S3.md
    ├── series4/                 seria 4: profiles, mechanism, sections_P4bS, nc_detector, decisions, manifest (JSON),
    │                            SUMMARY_S4.md
    ├── series5/                 seria 5: removal, controls, population, decisions, manifest (JSON), SUMMARY_S5.md
    ├── series6/                 seria 6: p5_main, positive_control, controls_runs, p5_manuscripts, decisions, manifest,
    │                            SUMMARY_S6.md
    ├── series7/                 seria 7: structure, calibration, solve_vms, ppc, d6_fit, exploratory_d6b, decisions, manifest
    │                            (JSON), cache/ (każdy przebieg), illustrations/ (pule, wektory cech, wyniki),
    │                            SUMMARY_S7.md, CONCLUSIONS_S7.md
    ├── series8/                 seria 8: calibration, vms, cribs, decisions, exploratory_es8_1, manifest (JSON), cache/A
    │                            (każdy przebieg dekodera), cache/B (testy H-K2), logi, SUMMARY_S8.md, CONCLUSIONS_S8.md
    ├── series9/                 seria 9: lm_audit, p1_calibration, p1_vms, quire/{train,test}, units_3a, decisions,
    │                            resume_check, manifest (JSON), cache/ (A9, m3, p1, u3a), logi, SUMMARY_S9.md, CONCLUSIONS_S9.md
    └── series10/                seria 10: calibration (+ przebieg bitowy K4), vms, decisions, reproduction_check, manifest (JSON), cache/ (test,
                                 train, pseudo — każda próbka), logi, SUMMARY_S10.md, CONCLUSIONS_S10.md
```

## Odtworzenie

```bash
pip install -r requirements.txt
python -m tools.verify_data                  # SHA-256 wszystkich wejść
PYTHONHASHSEED=0 python -m pytest -q         # 214 testów, ok. 7 min (test DINOv2 wymaga wag z przebiegu części E)
python -m tools.build_controls               # deterministyczne korpusy kontrolne (już w repo)
python -m analysis.run_all --stage train     # ok. 4 min
git add results/train && git commit -m "train"   # etap TEST wymaga zacommitowanego TRAIN
python -m analysis.run_all --stage test      # ok. 4 min, zapisuje results/test/decisions.json
python -m analysis.exploratory               # E1–E3
python -m tools.fetch_scans                  # skany Yale (nie są w repo)
python -m tools.scan_check crops && python -m tools.scan_check strips && python -m tools.scan_check compare
python -m tools.make_report                  # results/SUMMARY.md

# seria 2
bash tools/fetch_diplomatic.sh /tmp/diplo    # klony źródeł (przypięte commity, bez obrazów) + przebudowa i kontrola skrótów
python -m analysis.run_series2 --stage train # ok. 35 min na 2 rdzeniach
git add results/series2/train && git commit -m "series 2 train"
python -m analysis.run_series2 --stage test  # ok. 50 min (w tym BANANA-50)
python -m analysis.exploratory_s2            # E4–E7 (post hoc)
python -m tools.make_report_s2               # SUMMARY_S2.md, PER_MANUSCRIPT.md, MANUSCRIPTS.md

# seria 3
python -m analysis.run_series3 --stage train # ok. 3 min
git add results/series3/train && git commit -m "series 3 train"
python -m analysis.run_series3 --stage test  # ok. 35 min (P4b, kalibracja, NULL-SHUF-50, reklasyfikacja)
python -m analysis.exploratory_s3            # E8a-E8d (post hoc), ok. 25 min
python -m analysis.exploratory_s3 --part e8e # E8e, ok. 1 min
python -m tools.make_report_s3               # SUMMARY_S3.md

# seria 4
python -m analysis.run_series4               # ok. 20 min na 2 rdzeniach (wymaga zacommitowanego kodu)
python -m tools.make_report_s4               # SUMMARY_S4.md

# seria 5
python -m analysis.run_series5               # ok. 12 min na 2 rdzeniach (bramka: rejestracja R9 przed kodem w git)
python -m tools.make_report_s5               # SUMMARY_S5.md

# seria 6
bash tools/fetch_allograph.sh /tmp/allo      # RASAM (przypięty commit), BiblIA (MD5 z Zenodo), ArabicShaping 15.1
python -m analysis.run_series6               # ok. 56 min na 2 rdzeniach (w tym NULL-SHUF-50 i BANANA-50)
python -m tools.make_report_s6               # SUMMARY_S6.md

# seria 7 — jedno polecenie (bramka: R10_AI_DECIPHERMENT.md przed kodem w git; przebiegi w results/series7/cache/)
bash tools/reproduce_series7.sh              # calibrate (ok. 56 min) → structure (31 min) → solve (9 min) → ppc (29 min)
                                             # → ilustracje (sieć + torch CPU, ok. 16 min) → ES7-1 (5 min) → raport

# seria 8 — jedno polecenie (bramka: R12_VERBOSE_CRIB.md przed kodem w git; przebiegi w results/series8/cache/)
bash tools/reproduce_series8.sh              # calibrate (110 przebiegów, ok. 2,5 h na 2 rdzeniach) → vms (21 min)
                                             # → cribs (ok. 30 min od zera; 12 min z cache 7 list) → raport;
                                             # ES8-1: python -m methods.exploratory_s8 (ok. 10 min)

# seria 9 — jedno polecenie (bramka: R13_SERIES9.md przed kodem w git; etapy planów wymagają zacommitowanej Fazy 0.5)
bash tools/reproduce_series9.sh              # audit (z cache: sekundy; od zera ok. 3,4 h CPU) → p1_cal → p1_vms
                                             # → quire_train + quire_test (razem ok. 6–12 min) → units_3a → report

# seria 10 — jedno polecenie (bramka: R14_SERIES10.md przed kodem w git; etap vms wymaga zacommitowanej kalibracji)
bash tools/reproduce_series10.sh             # calibrate (od zera ok. 50 min na 2 rdzeniach; z cache sekundy) → vms → report
# seria 11 — jedno polecenie (bramka: R15_SERIES11.md przed kodem w git; etap apply wymaga zacommitowanych coverage i calibration)
bash tools/reproduce_series11.sh             # regress → coverage → calibrate → apply → report (z cache ok. 1 min; od zera ok. 8 h)
# seria 12 — jedno polecenie (bramka: R16_SERIES12.md przed kodem w git; validate wymaga zacommitowanego tune, apply — tune, validate, exclusion, calibration)
bash tools/reproduce_series12.sh             # regress → tune → validate → exclusion → calibrate → apply → report (z cache minuty; od zera ok. 12 h)
# seria 13 — jedno polecenie (bramka: R17_SERIES13.md przed kodem w git; pliki podziałów zacommitowane przed etapem test)
bash tools/reproduce_series13.sh             # regress → splits → test → calibrate → folds → leakage → order → het → prodcal → rr → report (z cache minuty; od zera ok. 11–12 h)
# seria 14 — jedno polecenie (bramka: R18_SERIES14.md przed kodem w git; vms wymaga zacommitowanych calibration i k2ext)
bash tools/reproduce_series14.sh             # check → calibrate → k2ext → vms → report (z cache ok. 3 min; od zera ok. 1,5–2 h)
# seria 15 — jedno polecenie (bramka: R19_SERIES15.md przed kodem w git; sieć do IIIF Beinecke; oceny QC i V-CHECK zacommitowane)
bash tools/reproduce_series15.sh             # images → qc → vcheck → vreveal → check → calibrate → vms → report (z cache ok. 10 min; od zera ok. 2,5 h)
# seria 16 — jedno polecenie (bramka: R20_SERIES16.md przed kodem w git)
bash tools/reproduce_series16.sh             # check → reps → targets → calibrate → vms → report (z cache minuty; od zera ok. 3–4 h)
# seria 17 — jedno polecenie (bramka: R21_SERIES17.md przed kodem w git)
bash tools/reproduce_series17.sh             # check → reps → targets → calibrate → vms → report (z cache minuty; od zera ok. 2,5–3 h)
```

Brak pliku wejściowego, niezgodny skrót lub brak zacommitowanego etapu TRAIN przerywa działanie wyjątkiem;
nie ma wartości domyślnych. Wszystkie losowania mają stałe ziarna (`analysis/stats.py`).

## Cytowanie danych i kodu

- ZL3b: R. Zandbergen, G. Landini; IT2a: T. Takahashi — przez https://www.voynich.nu (format IVTFF).
- Skany: Beinecke Rare Book & Manuscript Library, Yale University, MS 408 (IIIF, manifest 2002046).
- Naibbe: Greshko, M. A. (2025). *The Naibbe cipher…* Cryptologia. https://doi.org/10.1080/01611194.2025.2566408
- Seria 8: odczyty nazw miesięcy — E. Schwerdtfeger, cytowany przez S. Baxa (2014), https://stephenbax.net/?p=1226;
  przypadki „Astra” (2026) — B. Schneier, https://www.schneier.com/?p=72666; The Neuron,
  https://www.theneuron.ai/explainer-articles/astra-1918-wwi-message-recovery-evidence/; dekodowanie szyfrów
  homofonicznych — Knight i in. (2006), Ravi & Knight (2011), Berg-Kirkpatrick & Klein (2013); MDL — Creutz & Lagus (2007).
- Literatura o efektach pozycyjnych: P. Currier (1976); E. Vogt (2012) *The Line as a Functional Unit in the Voynich
  Manuscript*; P. Feaster (2022) *Rightward and Downward Grapheme Distributions in the Voynich Manuscript*, CEUR-WS Vol-3313.
- Porównanie: F. Stalnecker, https://github.com/Frederick-Stalnecker/voynich-evidence (H10).
- Seria 2 (licencje i pełne cytowania w `DATA_PROVENANCE.md` i `tools/diplomatic_registry.py`): HTRomance
  (Clérice, Chagué i in., doi:10.5281/zenodo.8288817); CREMMA Medii Aevi (wytyczne: Pinche 2023, JOHD, hal-03828353);
  HTRogène (Hermand, Brootcorne, Vlachou-Efstathiou, Boschetti, Fischer, Chagué, Clérice); CIHAM Liber; ReF — Wegera,
  Solms, Demske, Dipper (2021), Referenzkorpus Frühneuhochdeutsch 1.0.2, doi:10.5281/zenodo.5793616.
