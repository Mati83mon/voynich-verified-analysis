# DATA_PROVENANCE — skąd pochodzi każdy plik danych

Wszystkie skróty SHA-256 są w `data/SHA256SUMS` i sprawdzane przez `python -m tools.verify_data`
(oraz na starcie `analysis/run_all.py`). Niezgodność skrótu przerywa działanie.
`tools/fetch_data.sh` pobiera wszystko od nowa i porównuje skróty.

Repozytorium **nie zawiera** żadnych danych z ekstrakcji Vision API ani plików `*_raw.txt`
z `Mati83mon/voynich-morphemic-decryption`. Pliki tamtego repo zostały odrzucone w audycie
(zgodność z ZL3b: cosinus 0,159 wobec 0,912 dla niezależnej transliteracji IT2a).

## data/raw/ — transliteracje manuskryptu (jedyne dane VMS)

| Plik | Źródło | URL | Wersja | Pobrano (UTC) | SHA-256 |
|---|---|---|---|---|---|
| `ZL3b-n.txt` | R. Zandbergen, G. Landini — transliteracja ZL, format IVTFF 2.0, alfabet EVA | https://www.voynich.nu/data/ZL3b-n.txt | „Version 3b of 13/05/2025” (nagłówek pliku) | 2026-09-28 10:25 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `IT2a-n.txt` | T. Takahashi — transliteracja wyodrębniona z Landini–Stolfi Interlinear (`LSI_ivtff_0d.txt`) | https://www.voynich.nu/data/IT2a-n.txt | „Version 2a of 02/02/2023 modified 25/06/2025” | 2026-09-28 10:25 | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

Opis formatu: R. Zandbergen, *IVTFF — Intermediate Voynich Transliteration File Format*, voynich.nu/transcr.html.
Zmienne stron używane w analizie: `$I` (sekcja), `$L` (język Currier), `$H` (ręka pisarska wg L. F. Davis).

## data/split/

| Plik | Pochodzenie |
|---|---|
| `folio_split.json` | wygenerowany przez `tools/make_split.py` (ziarno 1912) z `ZL3b-n.txt`, 2026-09-28 12:0x UTC, przed jakąkolwiek analizą; zamrożony skrótem w `data/SHA256SUMS` |

## data/controls/sources/ — teksty źródłowe kontroli

| Plik | Źródło | URL | Pobrano (UTC) | Uwagi |
|---|---|---|---|---|
| `latin_gesta_romanorum.txt` | *Gesta Romanorum* (wybór), The Latin Library | https://www.thelatinlibrary.com/gestarom.shtml (+ podstrony) | 2026-09-28 10:29 | HTML → tekst; domena publiczna |
| `latin_apicius.txt` | Apicius, *De re coquinaria*, The Latin Library | https://www.thelatinlibrary.com/apicius.html (+ podstrony) | 2026-09-28 10:29 | HTML → tekst; domena publiczna |
| `latin_pliny_nh16_printed_lines.txt` | Pliniusz Starszy, *Naturalis Historia* XVI, z łamaniem wierszy wydania drukowanego — plik wejściowy M. Greshko | https://github.com/greshko/naibbe-cipher/blob/f2675ec5dd275268bc64dd48ea64fc0e0e9827a2/input/examples/nathist_book16.txt | 2026-09-28 10:27 | commit `f2675ec5…`; tekst łaciński domena publiczna |
| `italian_dante_commedia.txt` | Dante, *Divina Commedia* — plik wejściowy M. Greshko | https://github.com/greshko/naibbe-cipher/blob/f2675ec5dd275268bc64dd48ea64fc0e0e9827a2/input/examples/divina_commedia.txt | 2026-09-28 10:27 | domena publiczna |
| `naibbe_greshko_nathist16_ciphertext.txt` | szyfrogram Naibbe opublikowany przez autora (NH XVI, wiersz po wierszu) | https://github.com/greshko/naibbe-cipher/blob/f2675ec5dd275268bc64dd48ea64fc0e0e9827a2/encrypted/nathist_output_ciphertext.txt | 2026-09-28 10:27 | licencja MIT z obowiązkiem cytowania (Greshko 2025) |

Wyłączony: `latin_albertanus.txt` (The Latin Library) — źródło ma sklejone słowa na utraconych łamaniach wierszy
(np. `diligatfilialem`), wykryte przed jakąkolwiek analizą.

## third_party/naibbe/ — kod szyfru Naibbe

| Plik | Źródło | Commit | SHA-256 |
|---|---|---|---|
| `naibbe_greshko.py` | `naibbe.py` (wersja z artykułu) | `f2675ec5dd275268bc64dd48ea64fc0e0e9827a2` (2026-05-29) | `3f5e353d…a6003` |
| `references/naibbe_tables.csv` | tabele szyfru | j.w. | `4e7cfd54…dcec` |
| `LICENSE` | zmodyfikowana licencja MIT | j.w. | `e8fb5c11…46bc` |

Cytowanie wymagane licencją: Greshko, M. A. (2025). *The Naibbe cipher: a substitution cipher that encrypts
Latin and Italian as Voynich Manuscript-like ciphertext.* Cryptologia. https://doi.org/10.1080/01611194.2025.2566408

## data/controls/ — pliki generowane

Generowane deterministycznie przez `python -m tools.build_controls` z plików powyżej (ziarna w skrypcie);
skróty zapisuje `data/controls/CONTROLS_SHA256SUMS`. Format: `doc<TAB>akapit<TAB>tokeny`.

| Plik | Zawartość |
|---|---|
| `lat_r.tsv` | `LAT-R`: Gesta + Apicius, pocięte wg rozkładu długości wierszy/akapitów VMS TRAIN (ziarno 101) |
| `lat_p.tsv` | `LAT-P`: Pliniusz NH XVI z oryginalnymi wierszami, akapity = rozdziały |
| `ita_v.tsv` | `ITA-V`: Dante, wiersz = werset, akapit = tercyna |
| `nai_p.tsv` | `NAI-P`: szyfrogram Greshko NH XVI, wiersz = wiersz |
| `nai_v.tsv` | `NAI-V`: Naibbe (kod Greshko, ziarno 2025) wiersz po wierszu na wersetach Dantego |
| `nai_r.tsv` | `NAI-R`: Naibbe (ziarno 2026) na strumieniu LAT-R, pocięty wg długości wierszy VMS TRAIN (ziarno 102) |
| `vms_test_null_shuf.tsv`, `vms_test_banana.tsv` | kopie kontroli NULL-SHUF i BANANA dla VMS TEST (ziarna 103, 104) do wglądu; analizy generują je same z własnymi ziarnami |
| `random_dictionaries/h11_VMS_test.json` | pierwsze 20 z 1000 losowych słowników o dopasowanej częstości użytych w H11 (pełny zbiór odtwarza deterministycznie `analysis/h11_section_lexicon.py`) |
| `CONTROLS_SHA256SUMS` | skróty plików `.tsv` powyżej (sprawdzane przez `python -m tools.verify_data`) |

## Skany (H0)

Beinecke Rare Book & Manuscript Library, Yale University, MS 408. IIIF manifest
https://collections.library.yale.edu/manifests/2002046 , pobrane 2026-09-28 między 18:03 a 18:10 UTC w pełnej rozdzielczości
(`/full/full/0/default.jpg`): f2v (2771×3797), f26r (2727×3743), f111r (2622×3783), f113r (2582×3787) oraz f108r
(folio TRAIN, tylko do kalibracji czytelnika). Skany **nie są** dołączone (warunki Yale); `tools/fetch_scans.py`
pobiera je do `data/scans/` (ignorowane przez git). Do repo trafia tylko materiał odczytu w obniżonej jakości:
pasy wierszy (`results/scan_check/strips/`), arkusze lewych krawędzi (`results/scan_check/sheets/`) i wycinek
kalibracyjny (`results/scan_check/calibration/`).
