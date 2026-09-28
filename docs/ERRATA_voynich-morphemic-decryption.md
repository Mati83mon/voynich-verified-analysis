# ERRATA — `Mati83mon/voynich-morphemic-decryption` (hipoteza YSHEDY / „ytedy = deinde”)

Ten plik jest przeznaczony do skopiowania jako `ERRATA.md` do starego repozytorium
(https://github.com/Mati83mon/voynich-morphemic-decryption), z odnośnikiem na początku jego README.
Źródło wszystkich liczb: niezależny audyt z 28.09.2026 (paczka `voynich_audit`, raport `RAPORT_AUDYT_VOYNICH.md`
i `RAPORT_WERYFIKACJA_OBRAZOW.md`), policzony na transliteracjach ZL3b (Zandbergen–Landini, v3b 13.05.2025)
i IT2a (Takahashi) oraz skanach Beinecke MS 408. Stan repozytorium w audycie: commit `aa6dedc5b46d`.

## Status

**Hipoteza jest wycofana.** Jej dane wejściowe nie są tekstem manuskryptu, a statystyki wyprowadzone z tych danych
nie mają oparcia w żadnej niezależnej transliteracji.

## Co jest błędne

| # | Twierdzenie w starym repo | Stan faktyczny (ZL3b / IT2a / skany) |
|---|---|---|
| 1 | Pliki `data/v2/transcriptions/**/*_raw.txt` to transkrypcje folio | Wygenerowane przez modele wizyjne (Claude Vision, Gemini, Perplexity). Podobieństwo kosinusowe do deklarowanego folio 0,159; do losowego **innego** folio tej samej sekcji 0,339; niezależna transliteracja ludzka (IT2a) 0,912. Deklarowane folio jest najlepiej dopasowane w 3/60 plików. |
| 2 | `ytedy` występuje 6421× (41,3% tekstu), „najczęstsze słowo receptur” | 24× w ZL3b i 24× w IT2a (ranga ok. 238); w sekcji receptur (11 586 tokenów) 1×. Liczba 6421 to wynik `grep -o -w ytedy …/voynich_1*_raw.txt \| wc -l` na plikach LLM dla f108r–f116v. |
| 3 | Pliki LLM stron receptur mają 76–101 wierszy (f108r, f112v, f114v, f115r, f115v) | Na tych samych stronach ZL3b ma 41–50 wierszy, a pomiar obrazu bez rozpoznawania glifów 42–48 (błąd detektora ±3). |
| 4 | „EVA zaniża `ytedy` przez reduplikację” | Nie potwierdzone: na skanach stron f108r–f116v nie ma ciągów `ytedy ytedy`; jedyne `ytedy ytedy` w całym MS (f81v w. 13) mają wszyscy transkrybenci. |
| 5 | YSHEDY = 11% sekcji zodiakalnej (54 wystąpienia) | 0 wystąpień w zodiaku; 7 w całym MS (ZL3b), wszystkie na początku wiersza — co odpowiada ogólnemu wzbogaceniu słów na `y-` na początku wiersza. |
| 6 | Słowniki pokrywają 85% tekstu | Wszystkie słowniki łącznie: 25,7% tokenów, 1,26% typów; 356 z 456 haseł nie występuje w ZL3b. Żaden słownik nie pokrywa więcej niż losowy słownik o tej samej częstości (p = 0,48–0,87). |
| 7 | Glosy mają sens (spójność semantyczna) | Testy permutacyjne p = 0,087–0,99; ten sam test wykrywa prawdziwy słownik na łacinie (z = 4,95). |
| 8 | „99,8% pewności” (Wenecja, nomenklator) | Ilorazy wiarygodności wpisane ręcznie, arytmetyka na prawdopodobieństwach zamiast szans, dowody zależne; po korekcie posterior = prior (5%). |
| 9 | `FOLIO_58r_COMPLETE_UPDATED_ANALYSIS.md`: „✅ POTWIERDZONE w oficjalnym EVA” (`ollar`, `ollor`) | Oba słowa: 0 wystąpień w ZL3b. |
| 10 | `tests/test_smoking_guns.py` „dowodzi” odczytu | Test najpierw wstrzykuje `ytedy → deinde` z pewnością 0,998, potem sprawdza, że funkcja zwraca „deinde” — jest tautologią (test mutacyjny). |
| 11 | Rysunek Zipfa w `Claude_Arxiv/generate_figure1_zipf.py` | Dane oznaczone w kodzie jako SAMPLE DATA i ekstrapolowane. |
| 12 | `VOYNICH_UNIFIED_CLEAN_COMPLETE.json` | Plik zawiera znaczniki konfliktu gita (6 wierszy) — nie jest poprawnym JSON. |

## Co przetrwało

Tylko ogólne, znane w literaturze regularności tekstu: efekty pozycji w wierszu i akapicie. Zostały one ponownie
sprawdzone na odseparowanych foliach, z pre-rejestracją i kontrolami, w nowym repozytorium `voynich-verified-analysis`
(`results/positive_findings.md`). Proste hipotezy „przedrostek/przyrostek na krawędzi wiersza” (H5–H7) wypadły tam
negatywnie; pozytywny jest tylko model podwyższonej częstości dopisywania/podmiany glifu brzegowego (H12). Żaden z tych
wyników nie wspiera konkretnej hipotezy odczytu.

## Zalecenie

Nie cytować liczb, słowników ani wniosków starego repozytorium. Pliki `*_raw.txt` oznaczyć jako „LLM output, not a
transcription” albo usunąć z katalogu danych.
