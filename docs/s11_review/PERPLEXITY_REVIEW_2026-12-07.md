# Zewnętrzny przegląd metodologii (Perplexity, deep research) — tekst źródłowy serii 11

Tekst przeglądu przekazany przez właściciela repozytorium 2026-12-07 (repozytorium na `24e020a`). Zapisany bez zmian
treści (usunięto tylko znaczniki formatowania wklejki), jako wejście rejestracji R15 (`R15_SERIES11.md`). Odpowiedź punkt
po punkcie: `docs/s11_review/REVIEW_RESPONSE.md` (powstaje po obliczeniach serii 11).

---

Mateusz, przejrzałem dokumentację wszystkich dziesięciu serii oraz wybrane moduły statystyczne. Moja ocena: projekt ma wartościowy rdzeń empiryczny i dobrze dokumentuje własne ograniczenia, ale część reguł rozstrzygania wymaga poprawy, zanim wyniki można traktować jako mocne testy potwierdzające.

Najważniejszy problem nie polega na braku kontroli — masz ich dużo. Polega na tym, że niektóre kontrole, przedziały i etykiety wyników nie odpowiadają dokładnie pytaniu, które mają rozstrzygać.

Muszę też poprawić swoją poprzednią odpowiedź: po samym README oceniłem metodologię zbyt kategorycznie. Obecny przegląd daje podstawy do bardziej konkretnej, ale też bardziej krytycznej oceny.

## Zakres przeglądu

Przeczytałem:

- `PRE_REGISTRATIONS.md` — dostępna odpowiedź narzędzia obejmowała R1–R4 i część R5; dalszy tekst był ucięty.
- Raport główny serii 1 oraz raporty `SUMMARY_S2`–`SUMMARY_S6`.
- Dokumenty `CONCLUSIONS_S7`–`CONCLUSIONS_S10`, zawierające wyniki, ograniczenia i opis odstępstw.
- Kod `stats.py`, `p4b_reset.py`, `h12_affix_models.py`, `split.py`, `allograph_text.py`.

Nie uruchamiałem obliczeń, nie zweryfikowałem całej historii git ani wszystkich plików JSON. Dla serii 7–10 jest to przede wszystkim audyt projektu i interpretacji wyników, nie pełny audyt implementacji solverów.

Poniżej rozdzielam problemy widoczne bezpośrednio w kodzie lub raportach od zagrożeń wymagających dodatkowego testu.

## Podsumowanie wykonawcze

| Obszar | Ocena |
|---|---|
| Jawność wyników negatywnych i ograniczeń | Mocna strona projektu |
| Rozdzielenie struktury tekstu od odczytania | Na ogół bardzo dobre |
| Efekty początku i końca wiersza | Najbardziej przekonujący rdzeń wyników |
| Status „niezależnego TEST” w późniejszych seriach | Wymaga osłabienia |
| Kalibracja oparta na 50 ziarnach | Użyteczna diagnostyka, zbyt słaba jako certyfikat |
| Przedziały w analizach resetu | Wymagają naprawy lub zmiany nazwy |
| Wnioski „brak mechanizmu” / „brak efektu” | W kilku miejscach za mocne |
| Wykluczanie rodzin szyfrów | Obecne metody nie dają szerokich wykluczeń |
| Publikacja jako badanie porównawcze i diagnostyczne | Sensowna po uporządkowaniu najważniejszych kwestii |

Najważniejsze rozróżnienie: problemy z testem lub jego kalibracją nie oznaczają automatycznie, że obserwowany efekt jest fałszywy. Oznaczają, że nie masz jeszcze wiarygodnego sposobu nadania mu określonej siły dowodowej.

# Problemy przekrojowe

## 1. TEST pozostaje odłożony dla modeli, ale nie dla całego procesu badawczego

Repozytorium uczciwie ujawnia, że wyniki TEST były znane przy projektowaniu następnych serii. To istotne.

Można nie dopasowywać parametrów modelu do TEST, a mimo to pośrednio dopasowywać do niego:

- wybór następnego modelu;
- rodzaj kontroli;
- statystykę rozstrzygającą;
- progi i reguły klasyfikacji;
- kierunek kolejnej hipotezy.

Dlatego późniejsze serie nie są niezależnymi potwierdzeniami w takim samym sensie jak pierwszy, wcześniej nietknięty test.

Dodatkowo R1 ujawnia, że efekty H1 oglądałeś wcześniej na całym ZL3b. Podział 99/92 nie przywraca tym danym pierwotnej ślepoty. To nadal wartościowa analiza odporności, ale „niezależna replikacja na niewidzianych danych” byłaby określeniem za mocnym.

Co zmienić:

- osobno oznaczać „niewykorzystany do dopasowania modelu” i „niewykorzystany do projektowania badania”;
- serie późniejsze przedstawiać jako sekwencyjne rozwijanie i sprawdzanie metod;
- nowy podział już oglądanego korpusu nazywać analizą odporności, nie odzyskaniem czystego hold-outu.

Podstawa: `PRE_REGISTRATIONS.md` §0–1 oraz ograniczenia serii 7–10.

## 2. Reguła „≤5 istotnych wyników na 50” nie dowodzi poprawnej kalibracji

Wielokrotne ziarna są zdecydowanie lepsze od jednego. Jednak granica 5/50 to reguła operacyjna, a nie dowód, że rzeczywisty odsetek fałszywych alarmów wynosi najwyżej 5%.

W szczególności:

- 5/50 daje empirycznie 10% alarmów;
- 5/50 i 6/50 dzieli jeden wynik, a w repo zmienia to kategorię;
- 0/50 nie oznacza zerowego ryzyka;
- te same powtórzenia na jednym korpusie nie sprawdzają wszystkich możliwych źródeł błędu.

Właściwa kalibracja pyta o częstość fałszywych odrzuceń i jej niepewność, najlepiej w niezależnej walidacji. Taką logikę stosuje literatura dotycząca empirycznej kalibracji na kontrolach negatywnych. [ohdsi.github](https://ohdsi.github.io/EmpiricalCalibration/articles/EmpiricalPCalibrationVignette.html)

Co zmienić:

1. Raportować odsetek alarmów wraz z przedziałem.
2. Z góry ustalić akceptowalny poziom błędu.
3. Dla kluczowych testów zwiększyć liczbę symulacji.
4. Oddzielić symulacje służące projektowaniu testu od symulacji oceniających jego kalibrację.
5. Sprawdzać również poziom 0,01, skoro na nim podejmujesz główne decyzje.

Nie proponuję wyrzucenia BANANA-50. Proponuję obniżenie jej statusu z „certyfikatu poprawności” do „testu diagnostycznego”.

## 3. Kwantyle połówek danych nie są automatycznie 95-procentowym przedziałem ufności

To najważniejsza konkretna uwaga do kodu.

W `p4b_reset.py`:

- losujesz połowę grup bez zwracania;
- przeliczasz estymatę;
- bierzesz kwantyle 2,5% i 97,5%;
- wykorzystujesz ich granice w decyzji o resecie.

Taki rozrzut jest użyteczną miarą stabilności. Nie ma jednak automatycznie 95-procentowego pokrycia parametru pełnej próby. Metody subsamplingu wymagają odpowiedniego centrowania i skalowania, zależnego od estymatora i schematu losowania. [stat.umn](https://www.stat.umn.edu/geyer/s06/5601/examp/subboot.html)

Problem jest widoczny w raportach. Przykładowo:

- seria 3, Dante: Δ = 0,1813, przedział `[0,212; 0,260]`;
- seria 5, Runtingerbuch TEST przed usuwaniem: Δ = 0,548, przedział `[0,590; 0,856]`.

Samo niewłączenie estymaty punktowej nie dowodzi błędu przedziału. Powtarzalne przesunięcie podpróbek, przy nieliniowym i obciążonym estymatorze MI, jest jednak mocnym sygnałem, że nie należy bez sprawdzenia traktować tych zakresów jako klasycznych CI.

W R4 pojawia się wyjaśnienie, że zakresy połówek są konserwatywne. Nie uznałbym tego za wykazane dla tej procedury: występują tu korekta MI, zmiana liczebności i ilorazy.

Co zmienić:

- tymczasowo nazwać je „95-procentowymi zakresami podpróbkowania”;
- zasymulować dane o znanej zależności i sprawdzić pokrycie;
- sprawdzić osobno pokrycie dla Δ, `adj_w`, `adj_a` i ρ;
- nie opierać mocnego werdyktu na górnej granicy ρ, dopóki procedura nie przejdzie tego testu.

## 4. Różne tasowania odpowiadają na różne pytania

W P4b tasujesz tokeny wewnątrz wiersza i odejmujesz średnią MI z takich tasowań.

To nie izoluje wyłącznie sąsiedztwa. Tasowanie zmienia także to, jakie słowa i glify trafiają na początek oraz koniec wiersza — a właśnie tam masz silne efekty.

Dlatego:

> `adj_a ≈ 0` względem tasowania wewnątrz wierszy

nie jest tym samym co:

> pierwszy glif kolejnego wiersza jest niezależny od ostatniego glifu poprzedniego wiersza.

W serii 4 rozdzielasz to częściowo przez `adj′_a`, liczone wobec niezależności przy zachowaniu rozkładów brzegowych. To dobry kierunek.

Co zmienić: konsekwentnie osobno raportować:

1. surową zależność;
2. zależność ponad niezależność przy zachowanych marginesach;
3. nadwyżkę względem tasowania tokenów wewnątrz wierszy.

Nie nazywać wszystkich trzech po prostu „zależnością sąsiednich słów”.

# Ocena poszczególnych serii

## Seria 1 — efekty pozycyjne, modele słów, sekcje, skany

Podstawa: `results/SUMMARY.md`, R1–R4, `stats.py`, `h12_affix_models.py`.

### Co jest dobre

- Zachowujesz pozycje nieczytelnych tokenów zamiast przesuwać wiersz.
- Modele słownikowe i predykcyjne uczysz na TRAIN.
- Rozdzielasz wielkość efektu od istotności.
- Sprawdzasz transliterację IT2a, ręce pisarskie i niepewne spacje.
- W H12 poprawiałeś model po wykryciu problemów syntetycznych, zamiast ignorować fałszywe pozytywy.

### Co wymaga poprawy

H0: wysoka zgodność binarna nie wystarcza sama w sobie. Przy rzadkim znaku można osiągnąć wysoką zgodność, stale odpowiadając „nie”.

Masz już liczby trafień dodatnich — to dobrze. Warto uczynić głównymi miarami czułość, precyzję i macierz pomyłek dla każdej cechy. Cztery folia oraz odczyt wykonany przez model znający hipotezę nie stanowią pełnej walidacji transliteracji.

H5–H7: test Fishera traktuje wystąpienia jako niezależne. Powtarzające się typy słów i skupienie na foliach mogą naruszać to założenie. Należy sprawdzić wrażliwość wyników na blokowanie po foliach oraz analizę na typach.

H11: nie nazywałbym go „jedynym testem semantycznym”. Pokazuje związek słownictwa z sekcją, nie znaczenie. Wynik może odzwierciedlać temat, rękę, konwencję zapisu lub kombinację tych czynników. Sam raport pokazuje, że kontrola wewnątrz ręki 3 nie daje przewagi.

H12: w kodzie `MemoryModel` wybiera wagę przez LOO, ale model przekształceń używany jako backoff był dopasowany do wszystkich tokenów krawędzi TRAIN. To nie jest pełne LOO całego modelu złożonego. Nie unieważnia to odłożonego TEST, ale może wpływać na wybór hiperparametru. Lepsze byłoby wewnętrzne cross-validation blokowane po foliach.

Ponadto dodatni H12 to przewaga predykcyjna określonej rodziny modeli, nie identyfikacja historycznej operacji dopisywania glifów.

### Werdykt

Efekty H1b/H1c i opisowa struktura pozycyjna są mocnym elementem projektu. Semantykę i mechanizm należy opisywać znacznie ostrożniej.

## Seria 2 — porównanie z rękopisami średniowiecznymi

Podstawa: `results/series2/SUMMARY_S2.md` oraz dostępna część R5.

### Co jest dobre

To jedno z najbardziej wartościowych rozszerzeń: porównujesz Voynicha z rękopisami zachowującymi rzeczywiste wiersze i skróty, a nie tylko z nowoczesnymi tekstami przełamanymi sztucznie.

Wybór znacznika na TRAIN i ocena na TEST ograniczają wybieranie najlepszego glifu po wyniku.

### Główne problemy

- Korpusy różnią się rozmiarem, gatunkiem, normalizacją i jakością oznaczeń.
- Dla P2 masz bardzo niewiele kwalifikujących się łacińskich jednostek.
- W zbiorach odniesienia mieszasz rękopisy indywidualne i agregaty ich danych. To nie są niezależne jednostki.
- „Niewyjątkowy” oznacza w praktyce: znaleziono co najmniej jeden odpowiednik według reguły R5.4. Nie oznacza „typowy dla średniowiecza”.
- P5a ma status „wyjątkowy” w porównaniach, mimo że jego własna kontrola VMS nie przechodzi późniejszej kalibracji. Trzeba wyraźnie oddzielić ranking estymaty od potwierdzenia efektu.

Wniosek o nietypowym łącznym profilu jest interesujący, ale pozostaje eksploracyjny. Siedem miar nie musi reprezentować siedmiu niezależnych informacji.

### Werdykt

Dobry materiał porównawczy. Za mocne są uogólnienia o populacji średniowiecznych rękopisów. Bezpieczniej pisać „na tle badanego zbioru”.

## Seria 3 — wieloziarnowe kontrole i P4b

Podstawa: `results/series3/SUMMARY_S3.md`, `p4b_reset.py`.

### Co jest dobre

- Ujawniasz zmianę reguły po wcześniejszych wynikach.
- Stosujesz ją także wtedy, gdy odbiera pozytywny status H4 i H12a.
- Wykrywasz problem zmiany liczby użytecznych par po tasowaniu.
- Wariant warstwowy zachowujący maskę użytecznych tokenów jest sensowną poprawą.

### Główne problemy

Oprócz kalibracji 50 ziaren i przedziałów opisanych wyżej:

- ρ nadal jest ilorazem i pozostaje niestabilne przy małym `adj_w`.
- 400 permutacji daje minimalne p około 0,0025. Przy Holmie dla 96 rękopisów nie wystarcza to do pierwszego progu 0,01/96.
- Późniejsze 20 000 permutacji naprawia rozdzielczość, ale nie zamienia analizy w pierwotnie potwierdzającą.
- Nawet 20 000 daje ograniczoną dokładność tuż przy tak małych progach.

### Werdykt

Wartościowa seria naprawcza. Nie traktowałbym jej jeszcze jako ostatecznej walidacji „resetu”.

## Seria 4 — formuły początkowe jako wyjaśnienie resetu

Podstawa: `results/series4/SUMMARY_S4.md`.

### Co jest dobre

Sprawdzasz konkretną hipotezę mechanizmu, a nie tylko korelację. Osobno analizujesz wiersze formułowe i kontynuacje.

### Główny problem: etykieta wniosku

Tabela przypisuje „BRAK MECHANIZMU FORMUŁOWEGO” także przypadkom, w których testu nie dało się wykonać. W raporcie:

- test podziału oceniono w 3 z 96 rękopisów;
- decyzję „BRAK MECHANIZMU” przypisano wszystkim 96.

To miesza:

1. brak wystarczających danych;
2. brak wykrycia efektu;
3. dowód wykluczający efekt określonej wielkości.

Nieistotność nie rozstrzyga automatycznie między brakiem efektu i zbyt małą mocą; do wykluczania efektów określonej wielkości służą m.in. testy równoważności. [pmc.ncbi.nlm.nih](https://pmc.ncbi.nlm.nih.gov/articles/PMC13486523/)

Drugi problem: formułowość nie jest losowo przydzielona. Podzbiory różnią się doborem słownictwa i marginesami glifów, więc to analiza zgodności z mechanizmem, nie eksperyment przyczynowy.

### Werdykt

Zmień konkluzję na „nie potwierdzono badanego mechanizmu formułowego”, a przypadki nieobliczalne oznacz osobno.

## Seria 5 — usuwanie powtarzanych zwrotów

Podstawa: `results/series5/SUMMARY_S5.md`.

### Co jest dobre

- Usuwasz konkretne pary związane ze zwrotami.
- Porównujesz z losowym usuwaniem.
- Raportujesz wielkość faktycznej interwencji.
- Ujawniasz problem kierunku ilorazu.

### Główne problemy

Warunek wzrostu ρ jest wadliwy w części badanego obszaru.

Jeżeli:

ρ = a / w, a < 0,

to zmniejszenie dodatniego w może uczynić ρ bardziej ujemnym, mimo osłabienia zależności wewnątrzwierszowej. Kryterium może więc nie rozpoznać osłabienia, którego szukasz.

Druga sprawa: w VMS nie usuwasz nic przy przyjętym progu. Brak zmiany wyniku nie jest wtedy eksperymentalnym sprawdzeniem usuwania zwrotów w Voynichu.

Trzecia: losowe usuwanie dobrze byłoby dopasować również do długości i częstości słów, położenia oraz glifów brzegowych. Raport ujawnia niedobory kontroli dopasowanej częstościowo.

### Werdykt

Wniosek „reset pozostaje po usunięciu najczęstszych zwrotów w dwóch rejestrach” jest uzasadniony opisowo. „Zwroty nie mają udziału” byłoby za mocne — raportujesz przecież spadki zależności.

## Seria 6 — alografia hebrajska i arabska

Podstawa: `results/series6/SUMMARY_S6.md`, `allograph_text.py`.

### Co jest dobre

Porównanie tych samych tekstów z formami pozycyjnymi i po ich normalizacji to dobry projekt. Kontrole pozytywne pokazują, że procedura potrafi wykryć silny wszczepiony efekt.

### Główne problemy

W arabskim formy są wyprowadzane z reguł łączenia Unicode. Kod sprawdza model standardowej alografii kontekstowej, nie pełne bogactwo rzeczywistych wariantów rękopiśmiennych.

W hebrajskim wiele kontroli P5 zdecydowanie zawodzi. W takiej sytuacji „BRAK EFEKTU” nie jest właściwą ogólną etykietą. Estymaty można pokazać, ale formalny test ma ograniczoną ważność.

Również odrębne testy dla wersji „z alografią” i „bez” nie zastępują bezpośredniego testu różnicy:

D = ΔLL_AL − ΔLL_BASE.

Ten kontrast powinien być parowany po tych samych stronach.

### Werdykt

Bezpieczny wniosek: standardowe formy słowne w badanych reprezentacjach nie odtwarzają obserwowanego efektu VMS. Nie: „alografia jako taka została wykluczona”.

## Seria 7 — HMM, solver, generatory, ilustracje

Podstawa: `results/series7/CONCLUSIONS_S7.md`.

### Co jest dobre

Bardzo dobrze oddzielasz:

- przewidywalność od odczytu;
- klasy statystyczne od części mowy;
- dodatni wynik solvera od degeneracji klucza;
- podobieństwo strony od rozpoznania rośliny.

Ograniczenia DINOv2 są opisane uczciwie.

### Główne problemy

- Dziesięć ziaren kontroli daje słabą ocenę częstości błędów.
- Niestabilne klasy HMM ograniczają interpretację komponentów modelu.
- Przewaga modelu HMM nie dowodzi, że istotne są przejścia, jeśli pozostaje po tasowaniu.
- Progi solvera zależą od dopasowania języka i domeny — co później pokazuje seria 9.
- Minimalne generatory nie reprezentują całych rodzin hipotez; szczególnie implementacja self-citation nie nadaje się do szerokiego obalenia tej hipotezy.

### Werdykt

Dobra seria diagnostyczna. Wnioski końcowe są przeważnie właściwie ograniczone. Warto konsekwentnie zastępować „VMS nie zachowuje się jak…” przez „solver nie odzyskał… w skalibrowanych warunkach”.

## Seria 8 — dekoder rozwlekły i criby

Podstawa: `results/series8/CONCLUSIONS_S8.md`.

### Co jest dobre

Kalibrujesz odzysk tekstu jawnego przez CER, nie tylko przez atrakcyjny wynik modelu językowego. Ujawniasz języki, dla których dekoder nie działa, i ograniczenia testów nazw.

### Główne problemy

Najważniejsze: VMS leży poza sprawdzonym obszarem dekodera:

- znacznie większy słownik morfów;
- reguły pozycyjne, przy których już NAI-L nie został odzyskany;
- nieznana domena języka.

Ujemny wynik jest więc głównie wynikiem próby dekodowania, nie mocnym dowodem przeciw rodzinie szyfrów.

Pięć ziaren mierzy też przede wszystkim zmienność solvera dla danych ustawień. Nie zastępuje testów na wielu niezależnych tekstach i kluczach.

Dla H-K1 „odrzucony stały kod dni” wymaga utrzymania w opisie konkretnych założeń o kompletności i powtarzalności etykiet. Niska powtarzalność nie wyklucza każdego sposobu kodowania dni.

### Werdykt

Dobre ograniczenia interpretacji, ale niektóre nagłówki są szersze od rzeczywistego zasięgu testu.

## Seria 9 — audyt domeny i nowe plany

Podstawa: `results/series9/CONCLUSIONS_S9.md`.

### Co jest dobre

To jedna z metodologicznie najważniejszych serii, bo sprawdzasz własne narzędzie zamiast wyłącznie rękopisu.

Pokazujesz, że:

- lepszy model języka nie gwarantuje odzysku;
- poprawny tekst może nie przejść progu;
- domena wpływa na interpretację wcześniejszych wyników negatywnych.

### Główne problemy

- Audyt powinien formalnie ograniczyć zakres dawnych wniosków, nie tylko dodać przypis.
- Pojedyncze przebiegi m3 są za słabe do rozstrzygania przyczyny porażki.
- Jedna składka TEST nie jest replikacją całego manuskryptu.
- Ponowne zastosowanie reguł serii 1 oznacza, że dodatni H4 na składce nie usuwa problemów kalibracyjnych H4 ujawnionych później.

Bramka liczby morfów jest rozsądnym powodem, aby nie interpretować dekodera poza zakresem. Sama liczba morfów powinna jednak pozostać cechą konkretnego algorytmu segmentacji, nie „rzeczywistą liczbą morfemów”.

### Werdykt

Bardzo wartościowy audyt wewnętrzny. Powinien mocniej aktualizować podsumowania serii 7–8.

## Seria 10 — DIPL-15 i Tranchedino

Podstawa: `results/series10/CONCLUSIONS_S10.md`.

### Co jest dobre

- Jawna siatka parametrów.
- Pseudo-VMS do sprawdzenia procedury.
- Brak utożsamiania zgodnych statystyk z odczytem.
- Ujawnienie uproszczeń karty i ograniczonej kalibracji.

### Główne problemy

Część porażki jest konstrukcyjnie przewidywalna: generator bez mechanizmu wiersza nie odtworzy silnych cech wierszowych. Wynik jest informatywny dla tego generatora, mniej dla ogólnej hipotezy szyfru dyplomatycznego.

Zliczanie zgodnych cech do progu 13/16 wymaga kalibracji całej reguły:

- cechy są zależne;
- mają różne znaczenie;
- zakresy 2,5–97,5% z 40 replik są niestabilne na ogonach;
- moc sprawdzono na czterech konfiguracjach, po jednej próbce;
- wybór najlepszego z 48 wariantów musi być uwzględniony w ocenie procedury.

Warto oddzielić cechy zależne od arbitralnego zapisu znaków klucza w EVA od cech bardziej odpornych na reprezentację.

Zmiana tolerancji do 10⁻¹² dla zgodności numerycznej nie jest sama w sobie poważnym problemem. Trzeba odróżnić tolerancję błędów zmiennoprzecinkowych od zmiany progu naukowego.

### Werdykt

Rzetelnie opisany negatywny wynik konkretnego symulatora. Nie jest szerokim testem wykluczającym XV-wieczne szyfry dyplomatyczne.

# Co naprawić najpierw

## Priorytet 1 — jedna aktualna tabela statusów

Każdy wynik powinien mieć osobne kolumny:

- estymata i jej niepewność;
- reguła pierwotna;
- późniejsza reklasyfikacja;
- status kalibracji;
- status niezależności danych;
- dopuszczalny wniosek.

Rozdziel etykiety:

1. efekt wykryty;
2. efekt niewykryty;
3. test nieskalibrowany;
4. niewystarczające dane;
5. efekt określonej wielkości wykluczony;
6. metoda poza sprawdzonym zakresem.

Obecne słowo „negatywny” obejmuje zbyt wiele odmiennych sytuacji.

## Priorytet 2 — naprawa wnioskowania o resecie

To ważniejsze niż kolejny solver.

- Uporządkować różne hipotezy zerowe.
- Skalibrować przedziały przez pokrycie na symulacjach.
- Ograniczyć rolę ilorazu ρ.
- Sprawdzić cały detektor resetu na danych z wbudowanym resetem i bez niego.
- Ustalić liczbę permutacji odpowiednią do liczby porównań.

## Priorytet 3 — kalibracja pełnych procedur

Dla solverów i generatorów potrzebujesz trzech niezależnych etapów:

1. projektowanie i strojenie;
2. wyznaczanie progów;
3. końcowa walidacja na nowych tekstach, kluczach i ziarnach.

Kalibracja powinna obejmować cały pipeline — wraz z wyborem konfiguracji — a nie tylko pojedyncze uruchomienia.

## Priorytet 4 — korekta języka wniosków

Zamieniłbym:

| Obecne sformułowanie | Bezpieczniejsze |
|---|---|
| „test semantyczny” | „test związku słownictwa z sekcją” |
| „brak mechanizmu” | „nie potwierdzono badanego mechanizmu” |
| „brak efektu” przy nieskalibrowanym teście | „nierozstrzygnięte” |
| „wyjątkowy” | „przekracza badane jednostki według reguły…” |
| „specyficzny dla VMS” | „nieodtworzony przez badane kontrole” |
| „95% CI” z surowych kwantyli połówek | „95% zakres podpróbkowania”, dopóki pokrycie nie zostanie wykazane |

## Konkluzja

Najmocniejszym wynikiem twojego repo nie jest wykluczenie kolejnych języków lub szyfrów. Jest nim udokumentowanie silnej struktury pozycyjnej tekstu oraz pokazanie, gdzie stosowane metody przestają być wiarygodne.

Najpoważniejsze rzeczy do poprawy to **przedziały resetu**, rozróżnienie braku efektu od nieważności testu oraz status wielokrotnie używanego TEST. To nie są kosmetyczne uwagi — wpływają na formalne werdykty.

Jednocześnie nie widzę podstaw, by przez te problemy odrzucić cały projekt. Widziałbym go jako wartościowe badanie porównawcze i audyt metod, które po naprawieniu tych elementów może przedstawiać znacznie bardziej obronne wnioski — bez powrotu do deklaracji o „odczytaniu” Voynicha.
