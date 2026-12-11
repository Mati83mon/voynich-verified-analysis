# Odpowiedź na przegląd Perplexity serii 14 (2026-12-11)

Przegląd: `PERPLEXITY_REVIEW_2026-12-11.md`. Perplexity ocenił **projekt** `docs/s14_proposal/R18_DRAFT.md`, a nie
rejestrację `R18_SERIES14.md` ani wyników, bo seria 14 była już wtedy wykonana i wypchnięta (`9e77c38`). Dlatego przy każdym
punkcie podaję trzy rzeczy: co z tego było już w rejestracji, czego nie było i co to zmienia w wynikach serii 14. Wyniki
serii 14 zostają w repozytorium bez zmian liczb. Zmienia się ich opis: erraty w `results/series14/CONCLUSIONS_S14.md`
§0, `negative_results/NEGATIVE_RESULTS_S14.md`, `negative_results/IMPLEMENTATION_ERRORS_S14.md` (I6) i README.

## Najważniejsze: punkt 2 przeglądu potwierdził się w danych (ES14-1)

Przegląd ostrzegał, że wycinek wyznaczony nasyceniem barwy może obejmować pismo i układ strony. Sprawdziłem to po
przeglądzie, opisowo, bez liczenia żadnej statystyki związku (`tools/s14_crop_check.py` →
`results/series14/crop_check.json`):

- w 118 ze 119 stron prostokąt „wycinka rośliny” z serii 7 pokrywa ≥ 90% strony (mediana 100%). Jedyny wyjątek to f94r
  (54%);
- wektor `dino_crop` jest identyczny z `dino_full` (kosinus ≥ 0,9999) w 118 ze 119 stron.

**Seria 14 nie porównała rysunku rośliny z tekstem.** Porównała obraz całej strony, razem z blokiem pisma, układem
akapitów, kolorem pergaminu i przebiciami, z tekstem tej strony. „Wycinek” i „cała strona” to w serii 14 ten sam test,
dlatego wyniki T1 × wycinek (S-A 0,0758) i T1 × cała strona (S-A 0,0767) są prawie równe. Słaby dodatni trend może więc
oznaczać, że **pismo widoczne na obrazie przewiduje cechy tego samego pisma**, a nie że roślina wiąże się z treścią. Dotyczy
to szczególnie T3 (bigramy glifów, S-B p 0,0048). Ten błąd (I6) przeoczyłem w serii 14: w rejestracji opisałem
`dino_crop` jako „wycinek rośliny” na podstawie nazwy pola, bez sprawdzenia prostokątów. Seria 7 zaznaczyła wprawdzie, że
sąsiedztwo VMS w przestrzeni DINOv2 to „układ strony, nie rośliny”, ale nie wyciągnąłem z tego wniosku dla serii 14.

## Punkt po punkcie

| § przeglądu | uwaga | stan w serii 14 | co zmienia / co dalej |
|---|---|---|---|
| 1 | usunąć przewidywania „tekst opisujący rośliny powinien…”, „tekst bez treści nie powinien…” | w rejestracji §1 neutralnie (H1/H0), ale w CONCLUSIONS §1 te zdania były | **przyjęte**: errata CONCLUSIONS §0; wynik nie rozstrzyga „treść kontra mistyfikacja” (było już w §5.4) |
| 1 | pierwsze słowo strony ≠ pierwsze słowa akapitów | T2 = zbiór pierwszych tokenów akapitów | **przyjęte** jako ograniczenie T2; w następnej wersji jeden wariant główny z góry |
| 2 | odizolować obraz od tekstu, plansza kontrolna, maska pisma, reprezentacja tła jako kontrola | **niezrobione**; ES14-1 pokazuje, że „wycinek” to cała strona | **najważniejsza poprawka**; wymaga nowej serii z nowymi wektorami (maska pisma, wycinki sprawdzone na planszy przed jakimkolwiek wynikiem związku) |
| 2 | ślepa ocena zgodności wizualnej sąsiadów DINO | niezrobione | do nowej serii (ocena przez człowieka, której sam nie mogę wykonać jako niezależny oceniający — zapisuję wprost) |
| 3 | „różne składki” nie usuwa sąsiedztwa, sesji, samokopiowania | rejestracja nie zawierała tego zdania (było w projekcie) | **przyjęte** jako sformułowanie: „wyklucza pary w obrębie składki, ogranicza część lokalnych zależności” |
| 3 | zależność par (test typu Mantela), wymienialność | p z permutacji wektorów obrazu w warstwach, nie z liczby par — zależność par obsłużona przy wymienialności w warstwach | **przyjęte**: wymienialność w warstwach język × ręka nie zachowuje struktury składek ani kolejności; korelacja częściowa nie naprawia zera. Do nowej serii: permutacja ograniczona do bloków kodykologicznych z jawnym raportem liczby dopuszczalnych przestawień i stron nieruchomych |
| 4 | S-B: ten sam zbiór kandydatów, ranga znormalizowana, kierunek, remisy, wagi | spełnione w rejestracji (§3: partnerzy dozwoleni do wyboru i do rangi; ranga = odsetek; większa = zgodniej; remisy po połowie; strony równe wagi) | bez zmian |
| 4 | odsetek par T2 z Jaccardem 0 | nieraportowany | do nowej serii |
| 4 | zamrożony preprocessing | IDF i 50 typów z testowanego korpusu, UNK usunięte — w rejestracji; minimalna ilość tekstu, puste wektory, niepewne spacje — tylko w kodzie | częściowo; w nowej serii zapisane w rejestracji |
| 5 | K1 za łatwe; potrzebna kontrola „niezależne obraz i tekst ze wspólną strukturą ręki/składki/kolejności” | **brak** takiej kontroli (K2 generuje tekst w kolejności folio, ale obraz zostaje prawdziwy, więc nie jest to kontrola wspólnych zakłóceń po obu stronach) | **przyjęte**; główna kontrola nowej serii |
| 5 | K2: parametry zamrożone, status tylko dla badanej implementacji, skokowość CP przy 200 ziarnach | parametry zamrożone w rejestracji §4; skokowość CP **dokładnie się zmaterializowała** (I1, D1) | status K2 dotyczy tylko mojej implementacji (CONCLUSIONS §4 to mówiło) |
| 5 | K3: warianty z zakłóceniem, odmianami pod-słownymi, niedokładnym dopasowaniem wizualnym; liczba klastrów łączących składki | tylko wariant dokładny; KMeans zamrożony (`n_init` 10, ziarno), klastrów międzyskładkowych nie liczyłem | **przyjęte**: moc K3 to czułość techniczna na jeden model sygnału, nie wykluczenie nazw roślin (errata NS14-2) |
| 6 | werdykt tylko T1; T2/T3 wtórne; kalibracja całej reguły; sformułowanie ujemnego wniosku | T1 główne, T2/T3 bez decyzji (było); K1/K2 liczone na pojedynczych statystykach, moc K3 na regule „obie” | **przyjęte**: nowe sformułowanie wniosku w erracie: „Nie wykryto związku tą reprezentacją obrazu (cała strona) i tą procedurą; w symulacji procedura wykrywała z mocą ≥ 0,95 konkretny model jednego wspólnego tokenu wstawionego raz na stronę” |
| 7 | nie łączyć z turniejem szyfrów | rozdzielone: turniej to seria 15 (R19) | bez zmian |
| 7 | wyższa rozdzielczość dopiero, gdy model wykorzystuje szczegół; sekcja farmaceutyczna osobno | nie robiłem | zgoda |

## Co z tego wynika

1. Decyzje serii 14 (główna NIEROZSTRZYGNIĘTE, uzupełniająca NIEWYKRYTY) zostają, bo wynikają z zarejestrowanej reguły.
   Zmienia się to, czego dotyczą: **obraz całej strony ↔ tekst strony**, a nie rysunek rośliny ↔ tekst.
2. Słabego trendu nie wolno opisywać jako możliwego śladu treści botanicznej, dopóki pismo nie zostanie usunięte z obrazu.
3. Poprawiony test rysunek–tekst wymaga nowej serii z: (a) maską pisma i planszą kontrolną 119 wycinków zapisaną przed
   jakimkolwiek wynikiem związku; (b) zerem zachowującym strukturę rękopisu i raportem wymienialności; (c) kontrolą
   wspólnych zakłóceń po stronie obrazu i tekstu; (d) wariantami K3; (e) węższymi sformułowaniami wniosków. Wektory trzeba
   policzyć od nowa (DINOv2 z przypiętą rewizją), co wymaga obrazów i modelu z sieci; wykonalność sprawdzę przed
   rejestracją.
