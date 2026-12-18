# Seria 15 — wnioski: rysunek rośliny bez pisma a tekst strony (R19)

Rejestracja `R19_SERIES15.md` (commit 83cffd3) przed kodem (commit c3db195). Seria jest poprawionym testem serii 14 po
przeglądzie Perplexity (`docs/s14_review/`) i po ES14-1, który pokazał, że „wycinek rośliny” serii 14 był w 118 ze 119
stron całą stroną. Liczby z `results/series15/*.json`; tabele w `SUMMARY_S15.md` (generowany). Seria 15 nie zawiera próby
odczytu i nie przypisuje znaczenia żadnemu słowu.

## 1. Decyzja

**NIEROZSTRZYGNIĘTE (R19 §8).** Powód jest jeden. Kontrola K2 (tekst z reguł samokopiowania, obraz prawdziwy) dała dla
S-A 20 alarmów na 1000 ziaren przy α = 0,01. Przedział CP to [0,012; 0,031], siła NIEWYSTARCZAJĄCA. Tym razem nie jest
to problem rozdzielczości, jak w serii 14 (I1 S14), bo ziaren było 1000. Procedura daje na takim tekście około dwa razy
więcej fałszywych alarmów S-A, niż powinna. Wynik na VMS nie wpływa na tę decyzję.

## 2. Wynik na VMS (T1 × IMG-P, zero N-CS)

- **S-A = −0,0153** (p 0,638) i **S-B = 0,4846** (p 0,634). Obie wartości leżą przy medianie zera (−0,0031 i 0,4956).
  Po usunięciu pisma z obrazu nie ma śladu zgodności podobieństwa rysunków roślin z podobieństwem tekstu stron.
- Tak samo przy dwóch innych zerach: N-Q (p 0,639 / 0,631) i N-S14, czyli zerze serii 14 (p 0,667 / 0,706). Wartość
  statystyk nie zależy od zera; zmienia się tylko jego rozkład.
- Analiza czułości: tylko 98 stron z pełną rośliną (`plant` = 0) daje S-A −0,0098 i S-B 0,5083 (p_Holm 0,641). Korelacja
  częściowa z kontrolą warstwy pisma wynosi −0,0134.
- Reprezentacje pomocnicze (bez decyzji): T2 (pierwsze tokeny akapitów) i T2p (pierwszy token strony) — p ≥ 0,16. W T2
  99,1% par ma Jaccard 0, więc ta reprezentacja jest prawie bez informacji. Tak ostrzegał przegląd. T3 × IMG-P — p 0,44 /
  0,16.

## 3. Co się stało ze słabym trendem serii 14

| obraz | zero | S-A (p) | S-B (p) |
|---|---|---|---|
| IMG-F (cała strona, wektor serii 7/14) | N-CS | 0,0752 (0,213) | 0,5893 (0,020; p_Holm 0,040) |
| IMG-B (sama warstwa pisma) | N-CS | 0,0480 (0,070) | 0,4547 (0,970) |
| IMG-P (roślina bez pisma) | N-CS | −0,0153 (0,638) | 0,4846 (0,634) |
| IMG-P | N-S14 (zero serii 14) | −0,0153 (0,667) | 0,4846 (0,706) |

Seria 14 miała S-A 0,0758 dla obrazu całej strony. Ta sama wartość pojawia się tu dla IMG-F (0,0752; 116 zamiast 119
stron). Pod zerem zachowującym strukturę składek przestaje być istotna (p 0,21). Po usunięciu pisma znika całkiem
(−0,015), także pod zerem serii 14. Trend serii 14 niosły więc cechy całej strony, nie rysunek rośliny.

ES15-1 (post hoc, opis) pokazuje jedną taką cechę. Podobieństwo obrazu całej strony i podobieństwo tekstu VMS maleją z
odległością stron w kodeksie (ρ −0,109 i −0,163 na parach dozwolonych). Podobieństwo IMG-P od tej odległości nie zależy
(ρ 0,007). Dwie rzeczy zależne od miejsca w rękopisie korelują ze sobą, nawet gdy nie łączy ich treść. Przed tym
ostrzegał przegląd (§3, §5).

## 4. Co mówią kontrole

- **K1** (tasowanie tokenów w blokach): S-A 4/1000, S-B 7/1000 — ZWALIDOWANA. **K-SS** (syntetyczne obrazy ze
  strukturą składek i AR(1) w blokach, tekst prawdziwy): S-A 11/1000 [0,006; 0,020], S-B 3/1000 — ZWALIDOWANA. Przy
  tekście prawdziwym i obrazie ze wspólną strukturą składek procedura nie daje nadmiaru alarmów. Model K-SS miał jednak
  φ = −0,02, więc w praktyce testował tylko średnie składek, nie autokorelację kolejności.
- **K2:** S-A 20/1000 — niezaliczona. Przyczyny nie ustaliłem. Hipotezę globalnego dryfu wzdłuż kodeksu ES15-1 obala:
  tekst K2 nie zależy od odległości folio (mediana ρ −0,012 dla 20 ziaren), obraz IMG-P też nie. Możliwa, niesprawdzona
  przyczyna to lokalna zależność na granicy składek. Ostatnia strona jednej składki i pierwsza następnej są w K2
  podobne, a N-CS przesuwa pozycje w blokach. Sprawdzenie wymaga osobnej, zarejestrowanej analizy.
- **K3 — moc pełnej reguły jest wysoka tylko dla najczystszego sygnału.** EXACT m = 2 (ta sama „nazwa” dwa razy na
  każdej stronie grupy wizualnej): 0,951. Wszystkie inne warianty: EXACT m = 1 — 0,000; NOISY — 0,000; PARTIAL — 0,000;
  MISMATCH — 0,003. Słabym ogniwem jest S-A. S-B wykrywa EXACT m = 1 w 57% ziaren, NOISY w 31%, MISMATCH w 49%. W serii
  14 EXACT m = 1 (k = 20) miał moc 0,964. Możliwe przyczyny różnicy (niesprawdzone osobno): zero N-CS zachowuje strukturę
  składek, więc jest szersze, a grupy K3 pochodzą z IMG-P zamiast z obrazu całej strony. Gdyby kontrole przeszły i zapadła decyzja NIEWYKRYTA, dotyczyłaby więc tylko
  bardzo silnego sygnału.

## 5. Kontrola obrazów

- Maska oddzieliła roślinę od pisma na wszystkich 119 stronach. Wyłączyłem 3 strony z blokiem pisma w obrazie rośliny:
  f35r i f87v (tekst w bladej plamie przebitej z drugiej strony, liczonej jako farba) oraz f44v. W 60 stronach zostały
  pojedyncze glify lub fragmenty krótsze niż wiersz. W 19 maska zgubiła dużą część rośliny, zwykle łodygę lub korzeń
  rysowane samym atramentem przez blok pisma.
- V-CHECK: najbliższy sąsiad IMG-P był botanicznie bardziej podobny niż losowy partner w 32 z 40 ślepych porównań (0,80;
  CP [0,64; 0,91]). Wektory niosą więc informację o kształcie rośliny. Brak związku z tekstem nie wynika z tego, że
  obrazy byłyby szumem. Zastrzeżenie: oceniał autor analizy (model językowy), nie niezależny botanik. Ślepota dotyczyła
  tylko klucza.

## 6. Interpretacja (w granicach danych)

1. **Tą procedurą nie widać związku między rysunkiem rośliny a słownictwem strony.** Statystyki są przy medianie zera,
   a nie tylko poniżej progu. Decyzja formalna to jednak NIEROZSTRZYGNIĘTE, bo kontrola K2 nie przeszła.
2. Moc procedury jest niska dla realistycznych modeli sygnału (§4, K3). Brak wyniku nie wyklucza więc tekstu opisującego
   rośliny. Nazwa zapisywana raz na stronę, z odmianami, tylko na części stron albo przy niedokładnym dopasowaniu
   rysunków byłaby dla tej procedury niewidoczna.
3. Słaby trend serii 14 to cecha całej strony (pismo, układ, położenie w kodeksie), nie rośliny. To potwierdza punkt 2
   przeglądu.
4. Wynik nie rozstrzyga „treść kontra mistyfikacja”.

## 7. Przewidywania R19 §9

Trafione 3 z 6: 1 (QC wyłącza ≤ 10 stron — 3), 5 (IMG-F pod N-CS bez istotności po Holmie), 6 (V-CHECK ≥ 60% — 80%).
Chybione: 2 (K2 niezaliczona), 3 (NOISY 0,000 zamiast ≥ 0,8), 4 (decyzja NIEROZSTRZYGNIĘTE zamiast NIEWYKRYTA).

## 8. Wniosek projektu

Bez zmian: **2** — metoda wykrywa strukturę i statystykę, ale nie daje odczytu. Rękopis nie został odczytany.

## 9. Co dalej (otwarte, niezarejestrowane)

- Przyczyna nadmiaru alarmów K2 pod N-CS (zależność na granicach składek) — osobna analiza z rejestracją.
- Test o większej mocy niż S-A: dopasowanie par stron, np. słowa wspólne dla par najbliższych wizualnie zamiast
  korelacji na wszystkich parach. Wymaga nowej rejestracji i tych samych kontroli.
- Identyfikacje gatunków od botaników zamiast wektorów DINOv2; ocena V-CHECK przez niezależnych ludzi.
- Turniej mechanizmów zapisu — projekt `docs/s16_proposal/TOURNAMENT_DRAFT.md` (seria 16).
