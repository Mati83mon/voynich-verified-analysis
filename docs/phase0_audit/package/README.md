# voynich_audit — niezależny audyt `Mati83mon/voynich-morphemic-decryption`

Raporty:

- **`RAPORT_AUDYT_VOYNICH.md`** — audyt statystyczny i metodologiczny;
- **`RAPORT_WERYFIKACJA_OBRAZOW.md`** — weryfikacja `ytedy`/`yshedy` na skanach Beinecke.

Poniżej opis, jak odtworzyć każdą liczbę z raportów.

## Szybki start

```bash
git clone https://github.com/Mati83mon/voynich-morphemic-decryption.git
pip install -r requirements.txt
export VOYNICH_REPO=$PWD/voynich-morphemic-decryption
python3 fetch_beinecke.py   # ~40 MB skanów MS 408 z IIIF Yale (nie są dołączone do paczki)
python3 run_all.py          # ~6 min (dopasowanie obrazów ORB ~4,5 min), deterministyczne
python3 -m pytest -q tests  # 9 testów sanity
```

Brak `VOYNICH_REPO` albo brak któregoś pliku wejściowego przerywa działanie wyjątkiem. Nie ma wartości domyślnych.

## Struktura

| Ścieżka | Zawartość |
|---|---|
| `audit/common.py` | parser IVTFF (ZL3b/IT2a), korpusy, ekstraktor tokenów z plików LLM, loader słowników |
| `audit/a1_transcription_fidelity.py` | pliki `*_raw.txt` z repo vs ZL3b (+ kontrole: IT2a, inne folio) |
| `audit/a2_frequency_claims.py` | 24 twierdzenia liczbowe vs ZL3b / IT2a / pliki LLM |
| `audit/a3_dictionary_coverage.py` | pokrycie słowników + modele zerowe |
| `audit/a4_semantic_tests.py` | testy permutacyjne S1–S3 + kontrola pozytywna mocy |
| `audit/a5_entropy_ngrams.py` | entropia / n-gramy: VMS vs łacina, włoski, Naibbe, generatory zerowe |
| `audit/a6_morphology_oos.py` | reguły morfologiczne poza próbą, efekty pozycyjne |
| `audit/a7_zipf_bayes.py` | Zipf na danych realnych/zerowych, przeliczenie „99,8%” |
| `audit/a8_repo_tests_mutation.py` | test mutacyjny `tests/test_smoking_guns.py` z repo |
| `audit/gen_naibbe.py` | szyfrogramy Naibbe (oryginalny kod Greshko w `audit/third_party/`) |
| `audit/figures.py` | wykresy do raportu |
| `audit/v1_page_mapping.py` | przypisanie `images/pages/page-NNN.jpg` z repo do folio Beinecke (ORB + RANSAC) |
| `audit/v2_interlinear.py` | `ytedy`/`yshedy`/powtórzenia u każdego transkrybenta Interlinear Archive (C, F, H, U, V, T…) |
| `audit/v3_image_metrics.py` | wiersze i słowa zmierzone na skanach bez rozpoznawania glifów (kalibracja na f103r/f113r/f116r) |
| `audit/v4_visual_strips.py`, `audit/v5_zoom.py` | ponumerowane pasy wierszy i powiększenia do ręcznej weryfikacji |
| `audit/v6_visual_table.py` | tabela zbiorcza: plik LLM vs ZL3b/IT2a/inni vs obraz (w tym zapis odczytu ręcznego) |
| `audit/v7_figures.py` | wykresy do raportu weryfikacji obrazów |
| `fetch_beinecke.py` | pobranie skanów MS 408 (IIIF, manifest 2002046) |
| `audit/v8_theos_check.py` | niezależne sprawdzenie `Frederick-Stalnecker/voynich-evidence`: korpus, które moduły czytają dane, test mutacyjny R = 14, commity pre-rejestracji (wymaga `THEOS_REPO=<klon>`, uruchamiany osobno) |
| `audit/v9_render_theos_site.py` | render thevoynichproject.com i /dashboard w headless Chromium (Playwright), uruchamiany osobno |
| `data/` | kopie wejść: ZL3b, IT2a, korpusy łacińskie/włoskie, tabele Naibbe; `fetch_data.sh` pobiera je od nowa |
| `results/` | wyniki `*.json` i `*.md` każdego kroku, `figures/`, `run_log.json` (commit audytowanego repo) |

## Licencje i cytowania danych

- ZL3b, IT2a: R. Zandbergen, G. Landini, T. Takahashi, via voynich.nu. Interlinear Archive (LSI_ivtff_0d): J. Stolfi, G. Landini i in.
- Skany: Beinecke Rare Book & Manuscript Library, Yale University, MS 408 (IIIF). Nie są dołączone; `fetch_beinecke.py` je pobiera.
- Szyfr Naibbe: Greshko, M. A. (2025), *Cryptologia*, doi:10.1080/01611194.2025.2566408. Kod na zmodyfikowanej licencji MIT z obowiązkiem cytowania (`audit/third_party/NAIBBE_LICENSE`).
- Teksty łacińskie: The Latin Library (domena publiczna). Dante: z repozytorium naibbe-cipher.
