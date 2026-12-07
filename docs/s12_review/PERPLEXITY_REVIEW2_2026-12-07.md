# Drugi przegląd zewnętrzny (Perplexity) — ocena serii 11 — tekst źródłowy serii 12

Tekst przekazany przez właściciela repozytorium 2026-12-07 (repozytorium na `a51ddd9`), zapisany bez zmian treści
(wzory LaTeX zachowane w postaci tekstowej; tekst urywa się w ostatnim zdaniu — tak został przekazany). Wejście
rejestracji R16 (`R16_SERIES12.md`). Pierwszy przegląd: `docs/s11_review/`.

---

Mateusz, seria 11 rzeczywiście poprawia projekt, ale nie zamyka jeszcze całego audytu. Najważniejsze zmiany — jawna reklasyfikacja wyników, większa liczba kontroli, sprawdzenie pokrycia i ograniczenie wniosków solverów — są merytoryczne, nie kosmetyczne.

Moja odpowiedź na cztery pytania:

| Pytanie | Ocena |
|---|---|
| Czy symulacja poprawnie sprawdza przedziały P4b? | Jest sensownym testem w określonym generatorze, ale nie wystarcza do ogólnego statusu „przedziały skalibrowane”. |
| Czy wybór metody N jest uzasadniony? | Tak według zapisanej reguły wyboru; jeszcze nie jako niezależnie zwalidowana metoda dla wszystkich zastosowań P4b. |
| Czy reguła CP i D1 są rozsądne? | Obliczenie CP jest poprawne. Reguła to jednak akceptacja tolerancji do 2α, nie potwierdzenie nominalnej kalibracji przy α. |
| Czy etykiety są już dostatecznie ostrożne? | Znacznie lepsze, ale kilka nadal przekracza to, co wykazano — zwłaszcza „zeruje się”, „niezależność zachodzi”, „mechanizm nie może działać” i część wykluczeń. |

Poniżej oddzielam ustalenia z plików, własne sprawdzenia oraz kwestie, których nie odtworzyłem.

## 1. Co dokładnie sprawdziłem

Przeczytałem wskazane pliki w podanej kolejności: `docs/s11_review/REVIEW_RESPONSE.md`; `results/series11/STATUS_TABLE.md` — odpowiedź narzędzia została ucięta w części dotyczącej serii 7; `results/series11/CONCLUSIONS_S11.md`; całe `R15_SERIES11.md`.

Następnie sprawdziłem kod: `analysis/s11_coverage.py`; `analysis/s11_p4b.py`; `analysis/s11_calibration.py`; `analysis/s11_h12.py`; `analysis/allograph_text.py`.

Odczytałem również początkową część `coverage.json`, obejmującą komórki `line`; dalszą część narzędzie ucięło. Wybór N i wyniki dla `strat` znam więc z raportu, rejestracji, kodu wyboru i opisu commitu, a nie z pełnego niezależnego przeliczenia całego JSON.

Sprawdziłem historię commitów: rejestracja `1fa7740` jest zapisana o 04:54 UTC, a kod i D1 w `5818d09` o 05:02 UTC. To potwierdza kolejność zapisania rejestracji i kodu w dostępnej historii. Nie dowodzi, kiedy kod powstał lokalnie ani czy wcześniej nie wykonano obliczeń — i nie traktuję tego jako zarzutu, tylko granicę weryfikacji.

Samodzielnie przeliczyłem regułę CP dla wszystkich k = 0,…,1000 przy obu poziomach oraz przykłady niepewności oszacowanego pokrycia. Nie uruchamiałem całego pipeline’u, testów repo ani symulacji P4b od zera.

## 2. Symulacja pokrycia i wybór N

### 2.1. Co jest zrobione dobrze

W `s11_coverage.py` widać rzeczywistą próbę sprawdzenia właściwości procedury: generator korzysta ze słownika i skojarzeń z TRAIN; treść TEST nie służy do generowania tokenów; zachowane są długości wierszy i pozycje nieczytelne; rozdzielasz pełny, częściowy i brak resetu oraz brak zależności; sprawdzasz dwa rozmiary i dwa tasowania; przedziały powstają z tej samej procedury podpróbkowania co w zastosowaniach; oceniasz zarówno pokrycie, jak i decyzję końcową.

To odpowiada właściwej logice badań symulacyjnych: należy zdefiniować generator, estymand, metody oraz miary skuteczności, a nie ograniczać się do obejrzenia kilku przykładów.[1]

Odrzucenie Q nie wygląda na arbitralne: raportujesz konkretne niedopokrycie i nie ukrywasz niekorzystnych wyników.

### 2.2. Poprawka do mojego poprzedniego przeglądu: brak skalowania nie musi być błędem

Twoje uzasadnienie poprawką na skończoną populację ma sens jako argument pierwszego rzędu. Dla średniej z m grup wybranych bez zwracania spośród G: Var(X̄_m | X_1,…,X_G) = (1 − m/G)·S²/m. Gdy m = G/2, dostajemy S²/G, czyli skalę odpowiadającą wariancji średniej pełnej próby w prostym modelu niezależnych grup. Poprawka na skończoną populację jest tu istotna.[2]

Dlatego nie podtrzymuję sugestii, że mechaniczne zastosowanie dodatkowego czynnika √(m/G) byłoby konieczną naprawą.

Natomiast: P4b nie jest zwykłą średnią; grupy mają różne rozmiary; MI jest nieliniowe; występują pary przechodzące między wierszami; ρ jest ilorazem. Argument dla średniej nie jest dowodem poprawności przedziałów P4b. Właśnie dlatego symulacja jest potrzebna.

Zdanie z R15, że „skalowanie sprawdza wariant P vs N”, poprawiłbym: oba warianty używają tej samej skali replik. Porównujesz raczej kształt i centrowanie przedziału, nie osobny wariant skalowania.

### 2.3. Najważniejszy brak: wybór metody i jej walidacja używają tych samych symulacji

W `select_method()`: (1) oceniasz dopuszczalność pięciu metod; (2) spośród dopuszczalnych wybierasz najciaśniejszą według zapasu górnej granicy ρ; (3) na podstawie tych samych wyników nadajesz status `SKALIBROWANY`.

To prawidłowo realizuje zarejestrowany algorytm wyboru. Nie jest jednak niezależną walidacją wybranej metody. Można to naprawić bez zmiany dotychczasowych wyników: obecne symulacje nazwać zbiorem projektowym/wyboru; zamrozić N; wykonać nową rodzinę ziaren walidacyjnych; ocenić tylko N, bez kolejnej zmiany metody po wyniku.

Badania symulacyjne dostarczają wyników dla konkretnych scenariuszy, a ich oszacowania same mają niepewność Monte Carlo. Obie kwestie powinny towarzyszyć deklaracji walidacji.[1]

### 2.4. Próg pokrycia jest oceniany bez uwzględnienia jego niepewności

R15 przyjmuje dopuszczalność, gdy oszacowane pokrycie jednostronne wynosi co najmniej 0,95 w każdej komórce. Raportowane minimum dla N to 0,954. To nie dowodzi, że rzeczywiste pokrycie w najgorszej komórce wynosi co najmniej 0,95.

Przeliczyłem przykłady: 954/1000 — 95,4%, dwustronny 95% przedział CP około 93,9–96,6%; 477/500 — 95,4%, około 93,2–97,1%. To przykłady dla takiego odsetka, nie twierdzenie, że wskazana najgorsza komórka N ma konkretnie jeden z tych liczników.

Przy R = 1000 błąd standardowy Monte Carlo w pobliżu 95,4% wynosi około 0,66 punktu procentowego; przy R = 500 około 0,94 punktu. Różnice rzędu 0,952 kontra 0,954 są więc zbyt małe do mocnego rankingu bez analizy parowanych różnic.

Co proponuję: raportować liczniki pokrycia, przedziały i Monte Carlo SE; osobno podać wynik nominalny oraz tolerancję; nie używać samego `min ≥ 0.95` jako certyfikatu; przy deklaracji „wszystkie komórki spełniają” rozważyć jednoczesne granice albo jasno zaznaczyć punktowy charakter przedziałów.

### 2.5. „Prawda” jest przybliżona, nie znana dokładnie

W `truth()` prawda pochodzi ze średniej dziesięciu dużych próbek, liczonych estymatorem z B = 100. To jest dopuszczalna metoda przybliżenia trudnego estymandu. Nie nazywałbym jednak wyniku po prostu „danymi o znanej zależności” bez dopisku: „Parametry generatora są znane; docelowe wielkości P4b są przybliżone przez niezależną symulację dużych prób.”

Wynik pokrycia zależy wtedy od: błędu losowego przybliżonej prawdy; pozostałego obciążenia estymatora w dużej próbie; błędu Monte Carlo tasowań. Zapisujesz odchylenia standardowe dziesięciu estymat, co jest dobrą podstawą. Brakuje pokazania, że ich niepewność nie zmienia decyzji dopuszczalności.

Najtańsza kontrola: (1) zwiększyć rozmiar próbek prawdy w kilku najtrudniejszych komórkach; (2) zwiększyć B; (3) przeliczyć pokrycie przy prawdzie przesuniętej w granicach jej niepewności; (4) sprawdzić, czy wybór N pozostaje bez zmian.

### 2.6. Symulacja jest zbyt jednorodna dla wszystkich późniejszych zastosowań

Generator ma wspólny słownik i wspólną macierz skojarzeń. Nie widzę w nim losowych efektów folio, zmiany rozkładów między rękami, lokalnych formuł ani specjalnych reguł glifów na brzegach.

To ogranicza przenoszenie wyniku na: heterogeniczne korpusy rękopiśmienne; formułowe rejestry; podzbiory sekcji; analizę po usuwaniu zwrotów i maskowaniu par. Sprawdzenie dwóch rozmiarów i dwóch tasowań nie zastępuje sprawdzenia tych mechanizmów.

Wniosek, który obecnie akceptuję: „N przeszła zapisane kryterium w badanej rodzinie półsyntetycznych tekstów.” Wniosek za mocny: „N jest skalibrowana dla wszystkich 598 przeliczonych zastosowań.”

### 2.7. Najważniejszy problem z samym „resetem” nadal pozostaje

W `s11_p4b.decide()` warunek ilorazowy nadal wymaga: ρ̂ < 0,5, U_ρ < 0,8. To nie jest test wykazujący, że prawdziwe ρ < 0,5. Oszacowanie punktowe ma być poniżej połowy, ale granica niepewności może dopuszczać wartości do 0,8. Nie jest to również dowód zależności równej zeru.

Symulacja przy ρ ≈ 0,286 dobrze ujawnia, że procedura nie oznacza „zera”. Brakuje jednak scenariuszy w pobliżu granic, np. ρ ≈ 0,45; 0,50; 0,55; 0,65; 0,80. Testowanie głównie zera i około jedności nie sprawdza właściwie zachowania przy granicy decyzji.

Lepszy główny kontrast to: C = adj_a − 0,5·adj_w. Następnie sprawdzasz jednostronnie, czy górna granica C jest poniżej zera. Repliki obu wielkości już masz, więc możesz zachować ich współzmienność zamiast osobno składać dwie granice.

Do czasu takiej zmiany proponuję nazwę: „spełniono operacyjne kryterium osłabienia zależności na granicy wiersza.” Nie „wykazano wyzerowanie” ani „wykazano spadek poniżej połowy”.

## 3. Reguła Cloppera–Pearsona i odstępstwo D1

### 3.1. Implementacja CP jest poprawna

Funkcja `clopper_pearson()` używa właściwych kwantyli beta i poprawnie obsługuje k = 0 oraz k = n. Jest zgodna ze standardową konstrukcją dokładnego przedziału dwumianowego.[3][4] Nie znalazłem tu błędu rachunkowego.

### 3.2. Problem dotyczy znaczenia kategorii

Przyjmujesz: `POTWIERDZONA`, gdy U ≤ 2α; `LIBERALNA`, gdy L > α; D1 daje pierwszeństwo pierwszej kategorii.

Przeliczenie wszystkich możliwych wyników dla n = 1000 daje: α = 0,01 — POTWIERDZONA 0–11 alarmów, NIEROZSTRZYGNIĘTA 12–17, LIBERALNA 18–1000; α = 0,05 — POTWIERDZONA 0–81 alarmów, NIEROZSTRZYGNIĘTA brak, LIBERALNA 82–1000.

Przy α = 0,05 dla 65–81 alarmów zachodzą jednocześnie: dolna granica przekracza 0,05; górna granica nie przekracza 0,10. D1 klasyfikuje je jako `POTWIERDZONA`, choć istnieje dowód nadwyżki ponad nominalne 5%. Flaga ujawnia ten fakt — to dobrze — ale nazwa nadal jest myląca.

Reguła jest rozsądna jako sprawdzenie: „czy częstość fałszywych alarmów mieści się w przyjętym budżecie do 2α?” Nie jako: „czy test jest poprawnie skalibrowany na poziomie α?”

### 3.3. Jak to poprawić bez zmiany obliczeń

Rozdzieliłbym dwie osie: zgodność z poziomem nominalnym α — wykryta nadwyżka / brak wykrytej nadwyżki; zgodność z tolerancją 2α — wykazana / nierozstrzygnięta / przekroczona. Na przykład: „Tolerancja 10% spełniona; wykryta nadwyżka ponad nominalne 5%.” Wtedy nie ma konfliktu kategorii i D1 przestaje być potrzebne.

Jeśli zostawiasz jedną kolumnę, zmieniłbym `POTWIERDZONA` na: „SPEŁNIA TOLERANCJĘ 2α”.

To istotne także dla dalszego Holma: dopuszczenie dwukrotnej inflacji błędu surowych testów nie daje automatycznie gwarancji nominalnego błędu całej rodziny.

### 3.4. Kalibracja nie zawsze odtwarza dokładnie procedurę końcową

W kodzie widzę różnice budżetów: kalibracja P4b: B = 100; symulacja pokrycia i część zastosowań: B = 400; P5 w kalibracji: 300 bootstrapów; ocena główna: większy budżet.

To nie dowodzi wadliwości wyników. Oznacza jednak, że sprawdzasz przybliżony wariant procedury. Dla końcowego raportu wykonałbym przynajmniej podzbiór walidacji z dokładnie produkcyjnymi ustawieniami. Przy progach 0,01 rozdzielczość p i liczba bootstrapów mają znaczenie.

Dodatkowo: CP dotyczy częstości alarmów w zadanej kontroli i przy danym korpusie; nowe ziarna nie są nowymi rękopisami; kalibracja pojedynczych p nie jest kalibracją całej reguły wraz z wyborem konfiguracji; w serii 6 kontrole osobnych P5 nie są bezpośrednią kalibracją parowanego kontrastu D.

## 4. Etykiety, które nadal wymagają korekty

### 4.1. „Zależność zeruje się” — nadal za mocne

W wierszu `S3-P4b-VMS` dopuszczalny wniosek nadal mówi, że zależność „zeruje się”. Zmień na: „VMS spełnia operacyjne kryterium osłabienia nadwyżki zależności względem tasowania wewnątrz wierszy.”

Dodatkowo w `REVIEW_RESPONSE.md` pojawia się „niezależność … zachodzi”, a we wnioskach „brak zależności … mają VMS i Algorismus”. Wyniki p = 0,92 i p = 0,20 oznaczają brak wykrycia, nie potwierdzenie niezależności. Do wykazania praktycznie pomijalnej zależności potrzebujesz zdefiniowanego progu oraz odpowiedniej granicy niepewności.

### 4.2. „Formuł za mało, by mechanizm mógł działać” — nadal za mocne

Przyjmuję twoją korektę mojego wcześniejszego przeglądu: 93 etykiety wynikały z bramki Φ_init < 0,2, a nie po prostu z nieobliczalności testu. Natomiast próg 20% nie dowodzi, że mechanizm nie może działać. Oznacza, że nie spełniono twojego operacyjnego warunku uruchomienia analizy.

Lepsza etykieta: „NIE SPEŁNIONO WARUNKU WSTĘPNEGO: Φ_init < 0,2.” Lepszy wniosek: „Nie testowano mechanizmu w ramach reguły wymagającej co najmniej 20% wierszy formułowych.” Nawet Φ = 0 oznacza brak formuł wykrytych przy zastosowanych progach i tokenizacji, nie brak wszelkiej formułowości.

### 4.3. „EFEKT ≥ PROGU WYKLUCZONY” — warunkowo dopuszczalne

Dla H5–H7 jest to znacznie lepsze od utożsamiania nieistotności z brakiem efektu. Trzeba jednak dopisać: chodzi o tokenowy RR, nie wynik na typach; granica jest z bootstrapu po foliach; wykluczenie zależy od poprawności tego przedziału; przedziały są punktowe, jeśli nie wprowadzono korekty jednoczesnej.

Dla serii 6 problem jest większy. Stwierdzenie: „wykluczenie można zrobić niezależnie od kalibracji p” jest prawdziwe tylko wtedy, gdy masz osobno uzasadnioną poprawność przedziału. Niepoprawne p nie unieważnia automatycznie CI, ale CI również nie jest automatycznie poprawne. Obecna symulacja pokrycia dotyczy P4b, nie przedziałów ΔLL w korpusach alograficznych.

Bezpieczniejsza etykieta: „Górna granica przyjętego przedziału poniżej progu R10.4; pokrycie tego przedziału niezwalidowane osobno.”

Dodatkowo próg 0,300 dla P5a pochodzi od wyniku VMS, którego test oznaczasz obecnie jako nieskalibrowany. Może pozostać ustalonym progiem liczbowym, ale nie należy przedstawiać go jako niezależnie potwierdzonej „skali prawdziwego efektu VMS”.

### 4.4. „WYKRYTY” przy nierozstrzygniętej kalibracji

To nie jest formalna sprzeczność, bo R15 jawnie dopuszcza taką etykietę. W odbiorze tabela nadal jednak miesza: spełnienie kryterium pierwotnego; ocenę wiarygodności testu.

Proponuję dwie kolumny: (1) `kryterium efektu spełnione: tak/nie`; (2) `siła wnioskowania: zwalidowana w badanych kontrolach / nierozstrzygnięta / diagnostyczna`. Nie musisz wyrzucać wyników H1c lub H3. Wystarczy, by wyróżniona etykieta nie przesłaniała nierozstrzygniętej kalibracji.

### 4.5. Dwa drobne, ale konkretne problemy tabeli

- `S5-deu-ref-F281-C1` pokazuje usunięcie 0,9% par, ale wniosek brzmi „Nic nie usunięto”. To błąd szablonu. Powinno być „interwencja poniżej przyjętego progu informatywności”.
- „Siedem wyników” nie oznacza siedmiu niezależnych potwierdzeń: H12b i P5b są powtórzeniem tej samej statystyki. Raportuj liczbę wierszy oddzielnie od liczby odrębnych analiz.

## 5. Dodatkowe uwagi do implementacji

### 5.1. H12 poprawione, ale nie jest to pełne blokowe CV całego pipeline’u

W `oof_backoff()` ponownie uczysz θ_E bez bloku. Natomiast: bazowy `InteriorModel` pozostaje dopasowany na całym odpowiednim TRAIN; `MemoryModel` nadal stosuje licznik c(w) − 1, a nie usunięcie wszystkich wystąpień z odłożonego bloku; `M_voc` nie jest strojony symetrycznie pełną procedurą blokową.

To jest celowana, sensowna poprawka konkretnego problemu self-fit backoffu. Nazwa „pełne zagnieżdżone LOO blokowane po foliach” sugeruje jednak więcej, niż robi kod. Proponowana nazwa: „krzyżowo dopasowany backoff do wyboru b′, przy zachowaniu tokenowego LOO części pamięciowej.” Jeżeli chcesz pełne blokowe CV, trzeba w każdym foldzie od nowa zbudować wszystkie uczone komponenty i liczniki z danych spoza foldu.

### 5.2. Potencjalny problem identyfikatorów w kontrastach parowanych

W `paired_contrast()` tworzysz słowniki według `line_id`. W `allograph_text.py` identyfikator ma postać `page | block_idx | line_idx` bez jawnego identyfikatora rękopisu. Jeżeli `page` nie jest globalnie unikatowe między rękopisami, wpisy mogą się nadpisywać. Nie sprawdziłem liczby rzeczywistych kolizji w danych, więc to ryzyko do sprawdzenia, nie potwierdzony błąd wyników.

Dodaj asercję unikatowości i użyj klucza zawierającego rękopis, stronę i wiersz. To powinno być zrobione przed uznaniem kontrastów serii 6 za ostateczne.

## 6. Co pozostało niewykonane i jak to zrobić

| Zadanie | Stan po moim sprawdzeniu | Najlepszy następny krok |
|---|---|---|
| Niezależna walidacja wybranej N | Brak | Zamrozić N i uruchomić nowe ziarna, bez ponownego wyboru metody |
| Symulacje przy granicy decyzji resetu | Brak | Dodać scenariusze blisko ρ = 0,5 i 0,8, słabą zależność i heterogeniczne folia |
| Pokrycie po maskowaniu/usuwaniu zwrotów | Niewykazane | Symulować cały etap wyboru zwrotów i maskowania, potem liczyć przedziały |
| Pokrycie przedziałów ΔLL i RR | Niewykazane osobno | Symulować znane efekty, ocenić pokrycie i częstość fałszywych wykluczeń |
| Pełna kalibracja solverów 7–9 | Jawnie otwarte | Nowe teksty i klucze, cały wybór języka, jednostek i restartów wewnątrz powtórzenia |
| Reguła 13/16 i wybór z 48 konfiguracji | Jawnie otwarte | W każdym pseudoeksperymencie powtórzyć kompletną selekcję i decyzję |
| Kontrole usuwania dopasowane do długości, pozycji i glifów | Jawnie otwarte w odpowiedzi | Warstwowe losowanie par z takim samym profilem usuwania |
| Łączny profil siedmiu miar | Nadal eksploracyjny | Z góry ustalić statystykę łączną i zwalidować ją na odłożonych rękopisach |
| Ludzka walidacja H0 | Jawnie otwarte | Losowa, warstwowa próbka, dwóch niezależnych czytelników, rozstrzyganie rozbieżności |
| Testy równoważności mechanizmów | Jawnie otwarte | Najpierw ustalić minimalny istotny wkład; dopiero potem testować jego wykluczenie |

### Kolejność, którą wybrałbym praktycznie

1. Poprawić sformułowania i asercje unikatowości — mały koszt.
2. Zmienić opis CP na tolerancję błędu — bez nowych symulacji.
3. Zamrozić N i przeprowadzić niezależną walidację, szczególnie przy granicach decyzji.
4. Przejść z ilorazu na bezpośredni kontrast C.
5. Sprawdzić przedziały używane do „wykluczeń”.
6. Dopiero potem inwestować w pełną kalibrację solverów.

Nie proponuję teraz kolejnej próby odczytu. Największą korzyść da domknięcie warstwy wnioskowania.

## Konkluzja

Seria 11 uczciwie potwierdziła część problemów, ograniczyła listę mocnych wyników i zachowała historię wcześniejszych decyzji. To jest rzeczywisty postęp.

Nie zaakceptowałbym jeszcze trzech deklaracji:

- „przedziały P4b są już ogólnie skalibrowane”;
- „POTWIERDZONA oznacza kalibrację na poziomie 0,01 lub 0,05”;
- „wykazano wyzerowanie
