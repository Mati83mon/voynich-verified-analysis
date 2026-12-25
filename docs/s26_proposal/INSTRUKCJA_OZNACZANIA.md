# Seria 26 — instrukcja oznaczania (dla osoby oznaczającej)

Narzędzie: jeden plik `voynich_s26_annotator.html` (ok. 19 MB, sześć skanów w środku, działa bez internetu). Plik
buduje `python -m tools.s26_build_annotator --scans <katalog ze skanami> --out <plik.html>`; skany pobiera
`python -m tools.s26_fetch_scans <katalog>`.

## Przed startem

- Otwórz plik w **Chrome albo Edge** na komputerze (nie na telefonie): podwójne kliknięcie albo przeciągnięcie do okna
  przeglądarki. Potrzebna mysz albo touchpad.
- Postęp zapisuje się sam w przeglądarce, więc możesz przerwać i wrócić. Mimo to co 100–200 zadań kliknij
  **Eksportuj JSON** i zachowaj plik. Po wyczyszczeniu danych przeglądarki wrócisz przez **Importuj JSON**.
- Czas: etap A ok. 15–20 minut, etap B ok. 1–1,5 godziny (867 zadań po kilka sekund). Można w kilku podejściach.

## Etap A — początki wierszy (276 wierszy, wszystkie strony)

1. Zakładka **A. Początki wierszy**, wybierz stronę.
2. Nad skanem jest tekst bieżącego wiersza w EVA. Kliknij na skanie **lewą krawędź pierwszego znaku tego wiersza, w
   połowie wysokości małych liter**. Narzędzie przejdzie do następnego wiersza.
3. Wiersz, którego nie da się wskazać → **Pomiń wiersz**. Pomyłka → kliknij wiersz na liście po lewej i kliknij
   jeszcze raz na skanie.
4. Zrób **wszystkie sześć stron**. Analiza nie przyjmie pliku, w którym któryś wiersz nie ma kliknięcia ani pominięcia.

## Etap B — ramki znaków (867 zadań)

1. Zakładka **B. Ramki znaków**. Na górze: wiersz z podświetlonym słowem i rozbicie słowa na znaki; czerwony to znak
   do oznaczenia.
2. W pasku podglądu kliknij miejsce, gdzie jest to słowo. Niżej pojawi się powiększenie.
3. W powiększeniu przeciągnij prostokąt wokół **całego znaku** razem z ogonkami i zawijasami, bez sąsiednich znaków.
   Rysuj **jednakowo starannie dla każdego znaku**, bez względu na to, czy jest na początku, w środku czy na końcu
   słowa — to najważniejsza zasada całej serii.
4. **Enter** zatwierdza. Prostokąt można narysować od nowa przed zatwierdzeniem.
5. Gdy się nie da: **1** nie mogę znaleźć słowa, **2** skan nie zgadza się z transliteracją, **3** znak nieczytelny.
   Nie zgaduj: lepsze uczciwe pominięcie niż ramka na niewłaściwym znaku.
6. **←/→** przesuwają powiększenie, **Z** wraca do poprzedniego zadania.
7. Część zadań się powtarza — to celowe sprawdzenie zgodności. Oznacz je normalnie, bez szukania poprzedniej ramki.

Jednostki EVA: `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` to po jednym znaku; każda inna litera to jeden znak (np. `aiin`
= a · i · i · n).

## Na końcu

Kliknij **Eksportuj JSON** i prześlij ten plik. Trafi do `data/s26/annotations.json`, zostanie zatwierdzony z sumą
SHA-256, a dopiero potem ruszy analiza (R29 §10).
