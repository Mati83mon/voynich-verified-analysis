# voynich-verified-analysis

Rzetelna, pre-rejestrowana analiza statystyczna tekstu Rękopisu Voynicha (Beinecke MS 408), wyłącznie na
zweryfikowanych transliteracjach (ZL3b, IT2a) i oficjalnych skanach Yale. Następca wycofanego repozytorium
`voynich-morphemic-decryption` — **errata:** [`docs/ERRATA_voynich-morphemic-decryption.md`](docs/ERRATA_voynich-morphemic-decryption.md).

## Status (2026-09-29)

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

## Seria 2 (2026-09-28/29): czy to zwykła konwencja skrybalna? — kontrola na 111 prawdziwych rękopisach

Te same testy P1–P5 na transkrypcjach dyplomatycznych (łamanie wierszy i skróty zachowane) 111 rękopisów łacińskich,
włoskich, ibero-romańskich, francuskich i niemieckich; główny zbiór `LAT-DIPL` = 23 rękopisy łacińskie prozą
z XIV–XV w. Rejestracja R5 zacommitowana przed napisaniem kodu analiz i przed jakąkolwiek statystyką pozycyjną na tych
danych (wcześniej policzone były tylko liczebności — ujawnione w R5.0).
Źródła i sygnatury: [`results/series2/MANUSCRIPTS.md`](results/series2/MANUSCRIPTS.md); liczby:
[`results/series2/SUMMARY_S2.md`](results/series2/SUMMARY_S2.md); rękopis po rękopisie:
[`results/series2/PER_MANUSCRIPT.md`](results/series2/PER_MANUSCRIPT.md).

| TEST | VMS | `LAT-DIPL` (łacina XIV–XV w.) | najsilniejszy rękopis (pozytywny) | klasa R5.4: REF-LAT / REF-ALL |
|---|---|---|---|---|
| P1 znacznik końca wiersza | `g`, E = 22,3 | `u`, E = 2,7 | Hartlieb, cpg 478: `n̄`, E = ∞ | nierozstrz. / **niewyjątkowy** |
| P2 znacznik początku akapitu | `p`, E = 22,4 | `E`, E = 14,4 (2 tokeny) | Megenberg, cgm 38: `D`, E = ∞ | nierozstrz. / **niewyjątkowy** |
| P3 U pierwszego glifu | 0,060 | 0,004 | Runtingerbuch: 0,095 | **wyjątkowy** / **niewyjątkowy** |
| P3 U ostatniego glifu | 0,033 | 0,006 | Runtingerbuch: 0,095 | nierozstrz. / **niewyjątkowy** |
| P4 R (zerowanie zależności) | −0,05 | 2,56 (brak zerowania) | żaden (0/93 pozytywnych) | nierozstrz. / nierozstrz. |
| P5a dopisanie glifu na początku wiersza | +0,364 | +0,015 (n.s.) | BnF esp. 65: +0,125 | **wyjątkowy** / **wyjątkowy** |
| P5b zmiana glifu na końcu wiersza | +0,256 | **+0,032** | Nürnberg Cent. IV 38: +0,278 | nierozstrz. / **niewyjątkowy** |

**Konkluzja serii 2 (jedno zdanie):** według pre-rejestrowanej reguły wynik jest **mieszany** — na tle łacińskich
rękopisów XIV–XV w. dwa z siedmiu efektów VMS są wyjątkowe (P3-first, P5a), a pięć nierozstrzygniętych, a na tle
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

## Ograniczenia

- H1 (efekty pozycyjne) to replikacja: widziałem je na pełnym korpusie przed rejestracją (ujawnione w `PRE_REGISTRATIONS.md` §0).
- Kontrola średniowieczna (seria 2) nie obejmuje form końcowych liter poza ReF (normalizacja transkrypcji CREMMA/HTRomance),
  jest zdominowana przez niemiecki ReF (52 ze 105 rękopisów) i ma tylko 15 rękopisów medyczno-astrologicznych; test P4
  jest źle skalibrowany na rękopisach (N14).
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
| `a43f87e` 23:07 UTC | **seria 2:** korpusy dyplomatyczne (111 rękopisów) + rejestracja R5 — przed kodem analiz serii 2 i przed jakąkolwiek statystyką pozycyjną na tych danych |
| `3825979` | R5: poprawka znacznika czasu na czas commitu (treść bez zmian) |
| `dbea108` | kod serii 2, testy (tylko dane syntetyczne), poprawka R6 (przed wynikami) |
| `07c29b5` | poprawka obliczeniowa (kwantyle z wartościami ∞), przed zapisaniem jakiegokolwiek wyniku |
| `530fef9` | wyniki TRAIN serii 2 (zacommitowane przed TEST) |
| `2c22cae` | wyniki TEST serii 2 i rozstrzygnięcia — bez zmian w kodzie i progach |
| `6e86652` → następne | analizy eksploracyjne E4–E7 (post hoc), raport serii 2, poprawki po weryfikacji faktów |

Etap TEST odmawia uruchomienia, jeśli wyniki TRAIN nie są zacommitowane albo zmienił się plik rejestracji.

## Struktura

```
voynich-verified-analysis/
├── README.md, LICENSE, CHANGELOG.md
├── PRE_REGISTRATIONS.md         hipotezy H0–H12 z progami + poprawki R2–R4; seria 2: rejestracja R5 i poprawka R6
├── DATA_PROVENANCE.md           źródło, URL, data pobrania i SHA-256 każdego pliku danych
├── data/
│   ├── raw/                     ZL3b-n.txt, IT2a-n.txt (jedyne dane manuskryptu)
│   ├── controls/                korpusy kontrolne (łacina, Dante, 3× Naibbe, NULL-SHUF, BANANA), losowe słowniki
│   │   └── diplomatic/          seria 2: 111 rękopisów (lines.tsv), rejestr rękopisów, skróty plików źródłowych
│   ├── split/folio_split.json   zamrożony podział foliów
│   └── SHA256SUMS
├── analysis/                    kod analiz (każdy moduł statystyczny ma test „wykrywa efekt / nie wykrywa na losowych danych”)
├── tests/                       53 testy pytest (dane syntetyczne z wszczepionym efektem, „banana”, tasowanie)
├── tools/                       podział, budowa kontroli, pobieranie danych i skanów, H0, raport
├── third_party/naibbe/          oryginalny kod szyfru Naibbe (M. Greshko, licencja MIT z obowiązkiem cytowania)
├── docs/ERRATA_voynich-morphemic-decryption.md
└── results/
    ├── positive_findings.md     tylko wyniki, które przeszły kontrolę negatywną
    ├── negative_findings.md     wszystko, co nie przeszło, i ograniczenia
    ├── SUMMARY.md               wszystkie liczby (generowane z JSON)
    ├── train/, test/            surowe wyniki JSON każdego etapu + manifest (commit, SHA-256 rejestracji)
    ├── exploratory/             E1–E3
    ├── scan_check/              H0: pasy i wycinki skanów, odczyty, porównanie
    └── series2/                 seria 2: train/, test/ (JSON + manifest), exploratory/ (E4–E7),
                                 SUMMARY_S2.md, PER_MANUSCRIPT.md, MANUSCRIPTS.md
```

## Odtworzenie

```bash
pip install -r requirements.txt
python -m tools.verify_data                  # SHA-256 wszystkich wejść
python -m pytest -q                          # 53 testy, ok. 3 min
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
- Seria 2 (licencje i pełne cytowania w `DATA_PROVENANCE.md` i `tools/diplomatic_registry.py`): HTRomance
  (Clérice, Chagué i in., doi:10.5281/zenodo.8288817); CREMMA Medii Aevi (wytyczne: Pinche 2023, JOHD, hal-03828353);
  HTRogène (Hermand, Brootcorne, Vlachou-Efstathiou, Boschetti, Fischer, Chagué, Clérice); CIHAM Liber; ReF — Wegera,
  Solms, Demske, Dipper (2021), Referenzkorpus Frühneuhochdeutsch 1.0.2, doi:10.5281/zenodo.5793616.
