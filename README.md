# voynich-verified-analysis

Rzetelna, pre-rejestrowana analiza statystyczna tekstu Rękopisu Voynicha (Beinecke MS 408), wyłącznie na
zweryfikowanych transliteracjach (ZL3b, IT2a) i oficjalnych skanach Yale. Następca wycofanego repozytorium
`voynich-morphemic-decryption` — **errata:** [`docs/ERRATA_voynich-morphemic-decryption.md`](docs/ERRATA_voynich-morphemic-decryption.md).

## Status (2026-09-28)

**Manuskrypt nie został odczytany.** Nie ustalono znaczenia żadnego słowa, języka ani szyfru. Repozytorium dokumentuje,
które właściwości tekstu są realne (przetrwały test na odłożonych foliach, korektę na wielokrotne porównania i kontrole
negatywne), a które nie.

Najważniejsze wyniki (szczegóły i wszystkie liczby: [`results/positive_findings.md`](results/positive_findings.md),
[`results/negative_findings.md`](results/negative_findings.md), [`results/SUMMARY.md`](results/SUMMARY.md)):

| | wynik na TEST (92 folia nieużyte do budowy modeli) | kontrola negatywna | Naibbe (3 warianty) |
|---|---|---|---|
| końcowe `m` na końcu wiersza (H1b) | E = 12,4 (257/1852), p = 1·10⁻⁴ | NULL-SHUF E = 0,85; BANANA E = 1,24 | E ≤ 1,28 — nie odtwarza |
| galgant na początku akapitu (H1c) | E = 10,3 (283/316), p = 1·10⁻⁴ | 1,14; 1,02 | E ≤ 0,89 — nie odtwarza |
| `y` na początku wiersza (H1a) | E = 5,0, p = 1·10⁻⁴ — **formalnie negatywny** (BANANA p = 0,021) | | E ≤ 0,99 |
| granica wiersza zeruje zależność sąsiednich słów (H4) | MI 0,182 bita w wierszu vs −0,009 przez granicę | p = 0,55 / 0,76 | brak zależności do zerowania |
| krawędź wiersza zmienia glif słowa (H12) | +0,36 / +0,26 bita/token ponad pamięć słów pozycji | ΔLL ≈ 0 | ΔLL ≤ 0 |
| słowa przewidują sekcję (H11, jedyny test „znaczenia”) | trafność 0,64 vs 0,37 dla losowych słowników o tej samej częstości | permutacja sekcji 0,31 | — |
| odczyt skanów vs ZL3b (H0) | zgodność 100% / 99,2% / 95,7% (y / galgant / m), 123 wiersze | | — |

Wnioski w jednym akapicie: tekst VMS ma silną strukturę na poziomie wiersza — początek i koniec wiersza podnoszą
częstość charakterystycznych glifów brzegowych (na początku akapitu galganty; na początku zwykłego wiersza `p`, `y`, `t`,
`d`, `s`, przy wyraźnym niedoborze `k`, `ch`, `sh`; na końcu wiersza `m` i `g`), a przejście do nowego wiersza przerywa
zależność między sąsiednimi słowami. Opublikowany szyfr Naibbe (Greshko 2025) tego nie odtwarza
w żadnym z trzech sprawdzonych ustawień, łacińska proza też nie; wersety Dantego odtwarzają część tych cech. To są
ograniczenia dla każdej przyszłej hipotezy, nie odczytanie.

## Ograniczenia

- H1 (efekty pozycyjne) to replikacja: widziałem je na pełnym korpusie przed rejestracją (ujawnione w `PRE_REGISTRATIONS.md` §0).
- Brak kontroli z prawdziwego średniowiecznego rękopisu z zachowanymi łamaniami wierszy i skrótami skrybalnymi.
- Projekt H12 i przedział w H4 poprawiono (R2–R4); R4 powstała po obejrzeniu wyników TRAIN (przed TEST).
- Odczyt skanów (H0) wykonał model językowy znający hipotezę; wycinki są w `results/scan_check/` do weryfikacji.
- Jeden losowy podział foliów (ziarno 1912); H11 miesza sekcję z ręką pisarską tam, gdzie się pokrywają.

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

Etap TEST odmawia uruchomienia, jeśli wyniki TRAIN nie są zacommitowane albo zmienił się plik rejestracji.

## Struktura

```
voynich-verified-analysis/
├── README.md, LICENSE, CHANGELOG.md
├── PRE_REGISTRATIONS.md         hipotezy H0–H12 z progami + poprawki R2–R4 z datami i powodami
├── DATA_PROVENANCE.md           źródło, URL, data pobrania i SHA-256 każdego pliku danych
├── data/
│   ├── raw/                     ZL3b-n.txt, IT2a-n.txt (jedyne dane manuskryptu)
│   ├── controls/                korpusy kontrolne (łacina, Dante, 3× Naibbe, NULL-SHUF, BANANA), losowe słowniki
│   ├── split/folio_split.json   zamrożony podział foliów
│   └── SHA256SUMS
├── analysis/                    kod analiz (każdy moduł statystyczny ma test „wykrywa efekt / nie wykrywa na losowych danych”)
├── tests/                       38 testów pytest (dane syntetyczne z wszczepionym efektem, „banana”, tasowanie)
├── tools/                       podział, budowa kontroli, pobieranie danych i skanów, H0, raport
├── third_party/naibbe/          oryginalny kod szyfru Naibbe (M. Greshko, licencja MIT z obowiązkiem cytowania)
├── docs/ERRATA_voynich-morphemic-decryption.md
└── results/
    ├── positive_findings.md     tylko wyniki, które przeszły kontrolę negatywną
    ├── negative_findings.md     wszystko, co nie przeszło, i ograniczenia
    ├── SUMMARY.md               wszystkie liczby (generowane z JSON)
    ├── train/, test/            surowe wyniki JSON każdego etapu + manifest (commit, SHA-256 rejestracji)
    ├── exploratory/             E1–E3
    └── scan_check/              H0: pasy i wycinki skanów, odczyty, porównanie
```

## Odtworzenie

```bash
pip install -r requirements.txt
python -m tools.verify_data                  # SHA-256 wszystkich wejść
python -m pytest -q                          # 38 testów, ok. 1 min
python -m tools.build_controls               # deterministyczne korpusy kontrolne (już w repo)
python -m analysis.run_all --stage train     # ok. 4 min
git add results/train && git commit -m "train"   # etap TEST wymaga zacommitowanego TRAIN
python -m analysis.run_all --stage test      # ok. 4 min, zapisuje results/test/decisions.json
python -m analysis.exploratory               # E1–E3
python -m tools.fetch_scans                  # skany Yale (nie są w repo)
python -m tools.scan_check crops && python -m tools.scan_check strips && python -m tools.scan_check compare
python -m tools.make_report                  # results/SUMMARY.md
```

Brak pliku wejściowego, niezgodny skrót lub brak zacommitowanego etapu TRAIN przerywa działanie wyjątkiem;
nie ma wartości domyślnych. Wszystkie losowania mają stałe ziarna (`analysis/stats.py`).

## Cytowanie danych i kodu

- ZL3b: R. Zandbergen, G. Landini; IT2a: T. Takahashi — przez https://www.voynich.nu (format IVTFF).
- Skany: Beinecke Rare Book & Manuscript Library, Yale University, MS 408 (IIIF, manifest 2002046).
- Naibbe: Greshko, M. A. (2025). *The Naibbe cipher…* Cryptologia. https://doi.org/10.1080/01611194.2025.2566408
- Literatura o efektach pozycyjnych: P. Currier (1976); E. Vogt (2012) *The Line as a Functional Unit in the Voynich
  Manuscript*; P. Feaster (2022) *Rightward and Downward Grapheme Distributions in the Voynich Manuscript*, CEUR-WS Vol-3313.
- Porównanie: F. Stalnecker, https://github.com/Frederick-Stalnecker/voynich-evidence (H10).
