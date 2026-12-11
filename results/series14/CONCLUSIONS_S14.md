# Seria 14 — wnioski: rysunek rośliny a tekst strony (R18)

Rejestracja `R18_SERIES14.md` (commit 0e55995) przed kodem (commit 78becef); odstępstwo D1 (commit d9ace41) dopisane
przed etapem `vms`. Liczby z `results/series14/{check,calibration,k2ext,vms,decisions}.json`; tabele:
`SUMMARY_S14.md` (generowany). Seria 14 nie zawiera próby odczytu i nie przypisuje znaczenia żadnemu słowu.

## 0. Errata po przeglądzie (2026-12-11) — obowiązuje przed resztą dokumentu

Po przeglądzie Perplexity (`docs/s14_review/PERPLEXITY_REVIEW_2026-12-11.md`, odpowiedź `docs/s14_review/REVIEW_RESPONSE.md`)
sprawdziłem opisowo, co obejmuje „wycinek rośliny” z serii 7 (`results/series14/crop_check.json`, ES14-1). W 118 ze 119
stron prostokąt wycinka pokrywa ≥ 90% strony (mediana 100%), a wektor `dino_crop` jest identyczny z `dino_full`
(kosinus ≥ 0,9999). Wynika z tego:

- seria 14 porównała **obraz całej strony** (z blokiem pisma, układem akapitów, pergaminem) z tekstem strony, a nie
  rysunek rośliny z tekstem. Wszędzie, gdzie niżej stoi „rysunek rośliny” albo „wycinek”, należy czytać „obraz strony”;
- słaby dodatni trend (S-A 0,0758, S-B p 0,0051; T3 S-B p 0,0048) może wynikać z tego, że pismo widoczne na obrazie
  przewiduje cechy tego samego pisma. Nie wolno go opisywać jako możliwego śladu treści botanicznej;
- §1 zawierał przewidywania, których wynik nie rozstrzyga („tekst opisujący roślinę powinien…”, „tekst niezależny od
  rysunku nie powinien…”). Znaczący tekst może opisywać zastosowania słabo związane z wyglądem rośliny, a tekst bez treści
  może korelować z obrazem przez wspólne czynniki produkcji;
- §5.1 jest nieprawdziwy w obecnym brzmieniu. Poprawne brzmienie: **nie wykryto związku tą reprezentacją obrazu (cała
  strona) i tą procedurą; w symulacji procedura wykrywała z mocą ≥ 0,95 konkretny model jednego wspólnego tokenu wstawionego
  raz na stronę w grupie podobnych obrazów stron**. To czułość techniczna na jeden model sygnału, nie wykluczenie nazw
  roślin;
- zero (permutacja w warstwach język × ręka) nie zachowuje struktury składek ani kolejności, a pary z różnych składek nie
  usuwają sąsiedztwa, sesji pisania ani samokopiowania — wykluczają tylko pary w obrębie składki;
- decyzje (główna NIEROZSTRZYGNIĘTE, uzupełniająca wg D1 NIEWYKRYTY) i wszystkie liczby zostają bez zmian.

Poprawiony test rysunek–tekst (maska pisma, plansza kontrolna wycinków przed wynikiem, zero zachowujące strukturę
rękopisu, kontrola wspólnych zakłóceń, warianty K3) wymaga nowej serii.

## 1. Pytanie

Czy strony zielnika z podobnymi rysunkami roślin mają podobne słownictwo, przy wykluczeniu stron z tej samej składki i
przy kontroli języka Currier i ręki pisarza? Gdyby tekst opisywał roślinę z rysunku (nazwa, części, zastosowanie),
podobne rośliny powinny dzielić słowa. Gdyby tekst był niezależny od rysunku (np. wypełniacz generowany regułami),
związku nie powinno być poza tym, co tłumaczą warstwy.

## 2. Decyzje

| decyzja | reguła | wynik |
|---|---|---|
| **główna** | R18 §5 (K2 na 200 ziarnach, jak w rejestracji) | **NIEROZSTRZYGNIĘTE** |
| uzupełniająca | R18 §5 z K2 rozszerzoną do 1000 ziaren (D1) | **NIEWYKRYTY** |

Decyzja główna jest NIEROZSTRZYGNIĘTE wyłącznie dlatego, że kontrola K2 (tekst z reguł samokopiowania) nie osiągnęła
wymaganej siły na 200 ziarnach: S-B 2/200 istotnych przy α = 0,01, przedział CP [0,001; 0,036], siła NIEROZSTRZYGNIĘTA.
To błąd projektu rejestracji: przy 200 ziarnach już 1/200 daje górną granicę CP 0,0275 > 2α, więc K2 mogła zaliczyć
tylko przy 0/200 (`negative_results/IMPLEMENTATION_ERRORS_S14.md`, I1). Na 1000 ziarnach (D1, zapisane przed etapem
`vms`) K2 ma S-A 3/1000 i S-B 5/1000, obie ZWALIDOWANA.

## 3. Wynik na VMS (T1 × wycinek rośliny, reprezentacja główna)

- **S-A** (Spearman podobieństwa obrazu i tekstu na 3866 parach dozwolonych) = **0,0758**, p = 0,0435
  (p_Holm 0,0435). Zero (permutacje w warstwach język × ręka): mediana −0,0015, q95 0,0727, q99 0,1035.
- **S-B** (średnia ranga tekstowa wizualnie najbliższego partnera, 118 stron) = **0,5802**, p = 0,0051
  (p_Holm 0,0102). Zero: mediana 0,5004, q95 0,5520, q99 0,5724.
- Żadna statystyka nie przechodzi progu p_Holm < 0,01. S-B mija go o 0,0002 w p_Holm, co przy 10 000 permutacji
  odpowiada różnicy kilku permutacji. Nie traktuję tego jako „prawie wykrytego” efektu: próg był ustalony z góry.

Wyniki pomocnicze (bez decyzji, bez korekty między reprezentacjami):

| reprezentacja | S-A (p) | S-B (p; p_Holm w obrębie reprezentacji) |
|---|---|---|
| T1 × cała strona | 0,0767 (0,0436) | 0,5802 (0,0057; 0,0114) |
| T2 (pierwsze słowa akapitów, Jaccard) | 0,0003 (0,573) | 0,5081 (0,066; 0,131) |
| T3 (bigramy glifów w słowach) | 0,0592 (0,248) | 0,5817 (0,0048; 0,0096) |

T3 S-B ma p_Holm 0,0096 w obrębie własnej pary statystyk, ale to wynik pomocniczy: rejestracja nie przewidziała dla
niego decyzji, a przy korekcie na cztery reprezentacje × dwie statystyki nie byłby istotny. Kierunek jest ten sam co
w T1. Pierwsze słowa akapitów (T2), czyli miejsce, gdzie spodziewałbym się nazwy rośliny, nie pokazują nic
(S-A 0,0003).

Analiza czułości (wszystkie pary tego samego języka, także z tej samej składki, n = 4446): ρ surowe 0,0753,
ρ częściowe po kontroli odległości folio i tej samej składki 0,0553. Część korelacji wiąże się z bliskością stron w
kodeksie, ale nie cała.

## 4. Co kalibracja mówi o tym wyniku

- **K1** (tokeny przetasowane między stronami zielnika w warstwach): S-A 0/1000, S-B 5/1000 — ZWALIDOWANA. Test nie
  daje fałszywych alarmów, gdy tekst nie zależy od strony.
- **K2** (generator samokopiowania w duchu Timma–Schinnera): na 1000 ziarnach ZWALIDOWANA. Tekst powstający z
  kopiowania poprzednich wierszy z drobnymi zmianami **nie** wytwarza związku z rysunkami tej skali, mimo że ma lokalną
  ciągłość słownictwa. Zastrzeżenie: mój generator jest uproszczeniem, nie implementacją Timma i Schinnera.
- **K3** (wstawiona „nazwa” wspólna dla grupy wizualnie podobnych stron): moc ≥ 0,948 już przy jednym wstawieniu na
  stronę (k = 10 i 20 grup), 1,000 przy dwóch i trzech.

## 5. Interpretacja (w granicach danych)

1. **Silnego związku typu „powtarzana nazwa rośliny” nie ma** w tym, co widzi DINOv2. Gdyby strony z wizualnie
   podobnymi roślinami dzieliły choć jedno słowo-nazwę na stronę, test wykryłby to z mocą ≥ 0,95 (K3).
2. **Słaby dodatni trend istnieje w danych, ale nie przechodzi zarejestrowanego progu.** S-A leży między q95 a q99
   zera, S-B tuż ponad progiem po Holmie; T1 na całej stronie i T3 dają ten sam kierunek. Wynik nie pozwala ani
   stwierdzić związku, ani go wykluczyć na poziomie efektu tej wielkości (ρ ≈ 0,07).
3. **Ograniczenia mocy K3 (wynik jest optymistyczny dla wykrywalności):**
   - grupy K3 powstają przez KMeans na tych samych wektorach `dino_crop`, którymi mierzy test, więc wstawiony sygnał
     jest idealnie zgodny z przestrzenią obrazu. Prawdziwa nazwa rośliny byłaby zgodna z gatunkiem, który DINOv2 oddaje
     tylko częściowo (seria 7, E-CAL-1: recall@10 0,51 przy zerze 0,054). Moc wobec prawdziwego związku
     „gatunek ↔ nazwa” jest więc niższa niż w K3;
   - K3 wstawia słowa do prawdziwego tekstu VMS, a nie do tekstu bez związku, więc moc obejmuje ewentualny istniejący
     słaby związek (zapisane w rejestracji §4);
   - 119 stron, warstwa A/1 obejmuje 91 z nich; pary z różnych składek wykluczają sąsiedztwo, ale też odcinają część
     możliwych par tej samej rośliny narysowanej dwa razy blisko siebie.
4. **Hipoteza falsyfikatu.** Wynik nie rozstrzyga sporu. Brak silnego związku jest zgodny z tekstem niezależnym od
   rysunku, ale też z szyfrem, który niszczy powtarzalność nazw (np. homofony, zmienne zapisy), albo z tekstem, który
   nie powtarza nazw roślin. Słaby trend jest zgodny z tekstem związanym z treścią, ale też z czynnikami wspólnymi dla
   obrazu i tekstu, których warstwy język × ręka nie usuwają (etap pracy pisarza, styl rysunku i zapisu w obrębie
   jednej sesji). K2 pokazuje tylko, że **mój** model samokopiowania takiego trendu nie wytwarza.

## 6. Przewidywania R18 §6

Trafione 1 z 5 według rejestracji (1 — K1). Chybione: 2 (K2 na 200 ziarnach; na 1000 trafione, ale to poza
rejestracją), 3 (moc przy m = 1 była już ≥ 0,8, czyli test jest czulszy, niż zakładałem), 4 (decyzja główna
NIEROZSTRZYGNIĘTE zamiast NIEWYKRYTY; trafione tylko dla decyzji uzupełniającej wg D1), 5 (T3 S-B p 0,0048 < 0,05).

## 7. Wniosek projektu

Wniosek końcowy bez zmian: **2** — metoda wykrywa strukturę i statystykę tekstu, ale nie daje odczytu. Seria 14 dodaje
ograniczenie dla każdej hipotezy treściowej: jeśli tekst zielnika opisuje rośliny z rysunków, to nie przez powtarzanie
tego samego słowa na stronach z podobnymi rysunkami (w granicach mocy z §5.3); słaby związek o ρ ≈ 0,07 pozostaje
otwarty. Rękopis nie został odczytany.

## 8. Co dalej (otwarte, niezarejestrowane)

- Etykiety gatunków od botaników zamiast wektorów DINOv2 (test na identyczności rośliny, nie podobieństwie obrazu).
- Część A z projektu (`docs/s14_proposal/R18_DRAFT.md`): turniej mechanizmów szyfrów historycznych — planowana jako
  seria 15 (R19).
