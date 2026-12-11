# Przegląd Perplexity serii 14 (2026-12-11) — tekst przekazany przez właściciela repozytorium

Uwaga redakcyjna: Perplexity ocenił **projekt** `docs/s14_proposal/R18_DRAFT.md` (wklejony przed odpowiedzią), nie
rejestrację `R18_SERIES14.md` ani wyników serii 14. Sam pisze: „Oceniam tutaj przedstawiony projekt, nie implementację ani
pliki cech”. Odpowiedź punkt po punkcie i to, co z tego wynika dla wykonanej serii 14: `REVIEW_RESPONSE.md`.

Tekst przeglądu (bez zmian):

---

To jest wartościowy kierunek następnego badania — bliższy szukaniu punktu zaczepienia do odczytu niż dalsze samo porównywanie statystyk tekstu. **R18** jednak jeszcze bym nie rejestrował w obecnej postaci.

Najważniejsze problemy są trzy:

1. wektor „rysunku” może nadal zawierać informację o tekście i układzie strony;
2. zaproponowane permutacje nie gwarantują usunięcia wpływu składki i kolejności;
3. sztuczne tokeny w K3 sprawdzają wykrywalność konkretnego sygnału, ale nie pozwalają wykluczyć rzeczywistego związku tekstu z rośliną.

Oceniam tutaj przedstawiony projekt, nie implementację ani pliki cech — ich w tej odpowiedzi nie sprawdzałem.

## 1. Pytanie jest dobre, ale wymaga słabszych założeń

Zostawiłbym główne pytanie:

> Czy podobieństwo przedstawień roślin współzmienia się z podobieństwem tekstu po uwzględnieniu określonych cech produkcji rękopisu?

Usunąłbym natomiast dwa zdania:

- „Tekst opisujący rośliny powinien taki związek dawać”.
- „Tekst wytworzony regułami bez treści nie powinien go dawać między odległymi stronami”.

To nie są dostatecznie pewne przewidywania.

Znaczący tekst może opisywać zastosowania lecznicze, receptury albo dawkowanie, które słabo odpowiadają wyglądowi rośliny. Z kolei tekst bez znaczenia może korelować z rysunkiem, jeśli oba zależą od wspólnego wzorca kopiowania, warsztatu, sesji albo układu strony.

Dlatego dodatni wynik nie rozstrzyga „treść kontra mistyfikacja”, a ujemny nie rozstrzyga „opis roślin kontra brak opisu”.

Historycznie sugerowano, że pierwsze słowo strony może być nazwą rośliny, ale jest to hipoteza, nie ustalona własność VMS. Nie utożsamiałbym jej też automatycznie z pierwszym słowem każdego akapitu.[1]

## 2. Najpierw odizoluj obraz od tekstu

To najważniejszy warunek wstępny.

Wycinek wyznaczony nasyceniem koloru może być prostokątem obejmującym roślinę, ale również:

- fragmenty pisma między liśćmi;
- liczbę i rozmieszczenie akapitów;
- kolor pergaminu i przebicia z odwrotnej strony;
- skalę rysunku i ilość miejsca pozostawionego na tekst.

Wówczas korelacja obraz–tekst mogłaby w części oznaczać „tekst widoczny na obrazie przewiduje cechy tego samego tekstu”.

### Proponowana kontrola wejścia

Przed połączeniem z cechami tekstowymi:

1. Ustal i zahashuj mapę obraz–strona–transliteracja, również dla rozkładanych kart.
2. Obejrzyj wszystkie 119 wycinków na planszy kontrolnej.
3. Zapisz według ustalonej instrukcji: tekst obecny/nieobecny, jedna/wiele roślin, wycinek poprawny/niepoprawny.
4. Dla analizy głównej użyj reprezentacji z usuniętym pismem albo wycinków, dla których jego brak rzeczywiście sprawdzono.
5. Zachowaj osobno reprezentację samego tła/układu jako kontrolę zakłócającą.

Maskowanie nie może być poprawiane po obejrzeniu wyników korelacji.

Kalibracja rodzaju botanicznego z serii 7, zgodnie z twoim opisem, pokazuje przydatność reprezentacji na tamtym zbiorze. Nie dowodzi jeszcze, że w odległościach między rysunkami VMS dominuje botanika, a nie styl lub układ strony. Przyda się mała, ślepa ocena ludzkiej zgodności wizualnej: np. czy sąsiedzi DINO są podobni budową liści, korzeni lub kwiatów, czy głównie kolorem i kompozycją.

## 3. Różne składki nie usuwają automatycznie zakłóceń

W S-A zdanie:

> „Wyklucza to sąsiedztwo, sesję pisania i samokopiowanie”

należy zastąpić:

> „Wyklucza pary wewnątrz tej samej składki; ogranicza część lokalnych zależności”.

Strony z różnych składek mogą pozostawać blisko siebie, pochodzić od tej samej ręki albo powtarzać ten sam wzorzec. Dodatkowo cechy składki mogą wpływać na podobieństwa między składkami, mimo że pary wewnątrz składki usuniesz.

### S-A jest testem zależnych macierzy

Pary stron nie są niezależnymi obserwacjami: jedna strona występuje w wielu parach. Nie wolno więc używać zwykłego p dla Spearmana, liczonego tak, jakby liczebnością była liczba par.

Permutowanie całych identyfikatorów stron może to obsłużyć, ale tylko przy odpowiedniej wymienialności stron w przyjętym zerze. Zależność przestrzenna lub porządkowa w obu macierzach może zawyżać istotność testów typu Mantela. Samo dodanie macierzy odległości jako kowariantu nie gwarantuje naprawy.[2]

### Co zmienić w zerze

Permutacja tylko w obrębie `(język × ręka)` jest za słaba dla deklaracji „ponad składkę i bliskość”.

Przed rejestracją trzeba ustalić:

- jaki dokładnie wpływ składki ma pozostać zachowany w zerze;
- czy permutujesz strony, całe karty czy bifolia;
- jak zachowujesz zależność między stronami tej samej jednostki;
- ile rzeczywistych przestawień dopuszcza każda warstwa;
- które strony zostają nieruchome z powodu zbyt małych warstw.

Sensownym kandydatem jest ograniczone przestawianie stron wewnątrz odpowiednich bloków kodykologicznych, z zachowaniem ręki i języka — ale jego wykonalność trzeba najpierw sprawdzić w samej mapie metadanych. Jeśli bloki okażą się zbyt małe, uczciwym wynikiem może być „brak wystarczającej wymienialności do tego testu”, a nie poszerzanie permutacji aż do uzyskania p.

Nie twierdzę, że istnieje tu jedna prosta, zawsze poprawna permutacja. To właśnie element wymagający dopracowania i symulacji.

## 4. Doprecyzuj S-B i reprezentacje tekstu

### S-B: kandydaci muszą być ci sami przy wyborze i ocenianiu

Obecnie najbliższa strona wizualna pochodzi „z innej składki”, a ranking tekstowy dotyczy stron „z innych składek w tym samym języku”.

Zapisz jeden zbiór kandydatów:

$$
\mathcal C_i=\{j:\ Q_j\ne Q_i,\ L_j=L_i,\ j\text{ spełnia pozostałe warunki}\}.
$$

W nim wybierasz najbliższego sąsiada wizualnego i w nim oceniasz rangę tekstową.

Ustal też:

- rangę znormalizowaną względem liczby kandydatów;
- kierunek statystyki — czy większa wartość oznacza większą zgodność;
- sposób obsługi remisów;
- czy strony mają równe wagi, czy wagi wyrównujące wkład składek.

### T2: pierwsza strona i pierwszy akapit to różne hipotezy

Wybrałbym z góry jeden wariant główny tej analizy pomocniczej:

- pierwszy token strony;
- albo zbiór pierwszych tokenów wszystkich akapitów.

Pierwszy jest bliższy konkretnej hipotezie „nazwa na początku opisu”. Drugi może zbierać przede wszystkim mechanizm początku akapitu, który już wykryłeś.

Dla T2 raportuj odsetek par z Jaccardem równym zero. Duża liczba remisów może znacznie ograniczyć informacyjność tej reprezentacji.

### Zamroź cały preprocessing

Przed rejestracją dopisz:

- korpus służący do IDF i wyznaczenia 50 najczęstszych typów;
- minimalną ilość tekstu strony;
- obsługę pustych wektorów;
- normalizację T3;
- sposób traktowania niepewnych spacji i alternatyw transliteracji.

Nie dobieraj liczby usuwanych słów po wyniku.

## 5. K1–K3 wymagają przebudowy, nie tylko większej liczby ziaren

### K1 sprawdza zbyt łatwe zero

Tasowanie słów między stronami niszczy nie tylko związek obraz–tekst, ale także wiele lokalnych właściwości słownictwa stron, kart i składek.

Procedura może przejść K1, a mimo to dawać fałszywe alarmy wtedy, gdy tekst i obraz mają niezależne, ale podobnie uporządkowane zależności od miejsca w rękopisie.

Potrzebujesz przynajmniej dwóch typów kontroli:

| Kontrola | Co sprawdza |
|---|---|
| Proste losowe przypisanie | Czy procedura nie daje alarmów w łatwym, wymienialnym zerze |
| Niezależne obraz i tekst ze wspólną strukturą ręki/składki/kolejności | Czy procedura myli wspólne zakłócenia ze związkiem obraz–tekst |

To drugie jest ważniejsze dla twojego pytania. Literatura o testach macierzowych pokazuje właśnie problem zachowania wewnętrznej autokorelacji w zerze.[2]

### K2: brak dostępu do obrazów nie wystarcza

Generator bez wejścia obrazowego może nadal wytworzyć tekst zależny od numeru strony, który koreluje z uporządkowaniem ilustracji.

To dobry stres-test, ale zaliczenie jednego generatora Timm–Schinner nie oznacza wykluczenia całej klasy tekstów beztreściowych.

Dopisz:

- zestaw parametrów generatora zamrożony przed wynikiem;
- sposób inicjalizacji i przenoszenia pamięci między stronami;
- relację generatora do składek i rąk;
- status odnoszący się wyłącznie do badanych implementacji.

Przy 200 ziarnach reguła CP będzie też bardzo skokowa: przejście wymaga wyjątkowo małej liczby alarmów. Nie planowałbym interpretować niewielkiej różnicy liczników jako dużej różnicy jakości.

### K3: „sztuczna nazwa” to tylko jedna alternatywa

Dokładnie wspólny, nowy token dla grupy DINO tworzy korzystny sygnał:

- grupy tekstowe są z definicji zgodne z badaną reprezentacją obrazu;
- token nie ma odmiany ani błędów odczytu;
- nie występuje przypadkowo poza swoją grupą.

To test technicznej czułości, nie realistyczna symulacja nazw w nieznanym systemie pisma.

Zostawiłbym go, ale dodał z góry:

1. wariant z zakłóceniem części „nazw”;
2. wariant z pod-słownymi odmianami;
3. wariant z podobieństwem wizualnym niedokładnie zgodnym z nazwą;
4. osobną definicję miejsca wstawienia dla T2.

Dla k-średnich zamroź normalizację, ziarna, liczbę inicjalizacji i sposób obsługi małych klastrów. Sprawdź również, ile klastrów w ogóle łączy strony z różnych składek tego samego języka — bo tylko takie połączenia mogą tworzyć sygnał dla S-A.

## 6. Reguła decyzji musi rozdzielać brak wykrycia od wykluczenia modelu

Zapisz jednoznacznie, czy główny werdykt dotyczy wyłącznie **T1**, czy dowolnej z T1–T3. W drugim przypadku trzeba uwzględnić cały wybór reprezentacji w regule wielokrotnego testowania.

Dla przejrzystości proponuję:

- główna para testów: S-A/T1 i S-B/T1;
- T2 i T3: jawnie wtórne, z własną ustaloną rodziną korekty;
- testy kalibracyjne stosują całą regułę końcową, nie tylko każde p osobno;
- moc również dotyczy całej reguły wymagającej obu wyników, jeśli tak definiujesz wykrycie.

Przede wszystkim zmień ujemny wniosek na:

> Nie wykryto związku tymi reprezentacjami i procedurą. W symulacji procedura wykrywała z mocą X konkretny model wspólnych tokenów wstawianych dwukrotnie.

Nie:

> Brak śladu powtarzanych nazw roślin.

Moc wobec sztucznego tokenu nie daje takiego wykluczenia.

Dodatni wniosek też powinien pozostać ograniczony:

> Wykryto zgodność podobieństwa obrazu i tekstu niewyjaśnioną przez zastosowane kontrole.

Nie jest to jeszcze „dowód treści związanej z rysunkiem”.

## 7. Jak ograniczyłbym zakres tej serii

Nie łączyłbym R18 z turniejem szyfrów. To osobne pytanie, inne zera i zupełnie inna walidacja.

Wyższą rozdzielczość potraktowałbym jako kontrolę odporności dopiero po upewnieniu się, że rzeczywisty sposób wejścia do modelu wykorzystuje dodatkowy szczegół. Większy plik źródłowy sam w sobie tego nie gwarantuje.

Sekcję farmaceutyczną zostawiłbym na odrębny projekt: etykiety, korzenie i wiele obiektów na stronie wymagają innej jednostki analizy niż cała strona zielnikowa.

### Moja decyzja o projekcie

Akceptowałbym kierunek R18 po czterech poprawkach:

1. kontrola obecności pisma w cechach obrazowych;
2. zdefiniowanie wymienialności i zera zachowującego strukturę rękopisu;
3. walidacja całej reguły decyzyjnej przy wspólnych zakłóceniach;
4. zawężenie interpretacji wyniku dodatniego i ujemnego.

To może być bardzo użyteczna seria nawet bez „trafienia”: pokaże, czy masz wiarygodne narzędzie do szukania par rysunek–tekst. Dopiero takie narzędzie uzasadnia późniejsze wytypowanie kandydatów na criby — jeszcze nie przypisanie im znaczenia.

Citations:
[1] Voynich MS - The illustrations https://www.voynich.nu/illustr.html
[2] Testing the Mantel statistic with a spatially‐constrained ... https://besjournals.onlinelibrary.wiley.com/doi/full/10.1111/2041-210X.13141
[3] DINOv2 Meets Text: A Unified Framework for Image- and Pixel-Level Vision-Language Alignment https://arxiv.org/html/2412.16334v1
[4] Mantel Test – Applied Multivariate Statistics in R https://uw.pressbooks.pub/appliedmultivariatestatistics/chapter/mantel-test/
[5] Harness DINOv2 Embeddings for Accurate Image Classification https://towardsai.com/p/computer-vision/harness-dinov2-embeddings-for-accurate-image-classification
[6] Mantel test - Wikipedia https://en.wikipedia.org/wiki/Mantel_test
[7] The Linguistics of the Voynich Manuscript https://alumniacademy.yale.edu/sites/default/files/2021-07/The%20Linguistics%20of%20the%20Voynich%20Manuscript.pdf
[8] The 600-Year-Old Book That No One Can Read—and How Computers May Finally Crack the World’s Most Baffling Code https://www.yahoo.com/news/science/articles/600-old-book-no-one-190038932.html
[9] Mantel Test: How It Works, Interpretation & R Tutorial https://statfas.com/blogs/mantel-network-analysis-explained-when-and-how
[10] The Voynich Manuscript: https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/misc/voynich_manuscript.pdf
[11] Mantel tests in R: correlating distance matrices - Tidy Ecology https://tidyecology.com/posts/mantel-tests-distance-correlation/
[12] Keywords and Co-Occurrence Patterns in the Voynich Manuscript - PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC3689824/
[13] 2.1 The Voynich Plants and their Names Folio 1r-19v https://crackingthevoynichcipher.com/wp-content/uploads/2022/10/2_1_the_voynich_plants_and_their_names_part_1.pdf
[14] 104 plant names uncovered in The Voynich Manuscript https://www.voynich.ninja/thread-3671.html
