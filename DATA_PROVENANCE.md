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
| `quire_split.json` | seria 9 (R13 §C): wygenerowany przez `methods/quire_split.py` z nagłówków stron `ZL3b-n.txt` (`$Q`) i liczby czytelnych tokenów tekstu akapitowego; permutacja składek ziarnem `R13\|QUIRE`, próg 55% tokenów; 2026-10-04 23:46 UTC, przed obliczeniami planu 5; skrót w `data/SHA256SUMS`; przy ponownym uruchomieniu porównywany z konstrukcją deterministyczną |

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

## data/controls/diplomatic/ — seria 2: transkrypcje dyplomatyczne rękopisów średniowiecznych

Zbudowane przez `python -m tools.build_diplomatic --sources DIR` z klonów źródeł przypiętych w
`tools/diplomatic_registry.py` (pobranie i przebudowa: `bash tools/fetch_diplomatic.sh DIR`; skrypt sprawdza
commity, SHA-256 archiwum ReF i na końcu skróty plików wynikowych z `data/SHA256SUMS`). Pobrano 2026-09-28,
22:00–22:50 UTC. Budowa jest deterministyczna (dwukrotna przebudowa → identyczne skróty).

| Plik | Zawartość |
|---|---|
| `lines.tsv` | 70 721 wierszy tekstu w kolejności czytania: rękopis, język, strona, indeks strony, indeks wiersza w rękopisie, numer akapitu (pierwszego i ostatniego tokenu), flaga i powód początku akapitu (¶ / nagłówek / inicjał / inicjał ReF), jawny łącznik na końcu wiersza, pozycje ¶ w środku wiersza (`midline_breaks`), tokeny (NFC) |
| `manuscripts.csv` | rejestr 140 rozpatrzonych rękopisów: instytucja i sygnatura, wiek i data, typ i gatunek wg źródła, treść, licencja, URL źródła i commit, link do katalogu/digitalizacji, przynależność do zbiorów, powód wyłączenia (111 włączonych) |
| `source_files.tsv` | SHA-256 każdego pliku XML, z którego pochodzą wiersze, i liczba użytych wierszy |
| `build_summary.json` | liczebności (wiersze, tokeny na rękopis; statystyki parsera: inicjały, nagłówki, wiersze puste) — bez żadnej statystyki pozycyjnej |

| Źródło | Repozytorium / DOI | Wersja | Licencja | Rękopisy włączone |
|---|---|---|---|---|
| HTRomance, Medieval Latin | https://github.com/HTRomance-Project/medieval-latin (doi:10.5281/zenodo.8288817) | `fe25eb9f` | CC BY 4.0 | 5 |
| HTRomance, Medieval Italian | https://github.com/HTRomance-Project/medieval-italian | `af3644de` | CC BY 4.0 | 5 |
| HTRomance, Medieval Spain | https://github.com/HTRomance-Project/middle-ages-in-spain | `6a5f7d0a` | CC BY 4.0 | 9 |
| HTRomance, Medieval French | https://github.com/HTRomance-Project/medieval-french | `b7a1a7db` | CC BY 4.0 | 8 |
| CREMMA Medii Aevi | https://github.com/HTR-United/CREMMA-Medieval-LAT | `29252596` | CC BY 4.0 | 14 |
| HTRogène, Latin | https://github.com/HTRogene/latin | `c2bed97d` | CC BY 4.0 | 8 |
| HTRogène, Italian | https://github.com/HTRogene/italian | `617dd9f2` | CC BY 4.0 | 3 |
| HTRogène, Spanish | https://github.com/HTRogene/spanish | `febc846c` | CC BY 4.0 | 3 |
| CIHAM Liber | https://github.com/CIHAM-HTR/Liber | `c4d4d3e3` | CC BY 4.0 | 4 |
| ReF — Referenzkorpus Frühneuhochdeutsch 1.0.2 | https://doi.org/10.5281/zenodo.5793616 (`ReF-v1.0.2.tar.gz`, SHA-256 `288a478d…99f0e`, MD5 `65673554…cfd48e`) | 1.0.2 | CC BY-SA 4.0 wg README wydania (metadane rekordu Zenodo: CC BY 4.0; stosuję surowszą) | 52 |

Plik `lines.tsv` jest utworem zależnym tych zbiorów i podlega ich licencjom (CC BY 4.0; wiersze ReF — CC BY-SA 4.0);
kod repozytorium pozostaje na licencji MIT. Cytowania wymagane przez źródła: `tools/diplomatic_registry.py` (pole
`citation`) i `CITATION` poniżej w README.

Konwencje transkrypcji: CREMMA/HTRomance/HTRogène/Liber — transkrypcja grafematyczna wg Pinche (2023), *Guidelines
for the Transcription of Medieval Manuscripts* (JOHD, hal-03828353), normalizacja „chocomufin” (m.in. v→u, j→i,
brak rozróżnienia s długiego i okrągłego — **formy końcowe liter nie są zachowane**); ReF — warstwa dyplomatyczna
(ſ/s, znaki skrótów, rubryki, podział słowa na końcu wiersza) wg wytycznych ReF.

### Źródła sprawdzone i niewykorzystane (z powodem)

| Źródło | Co oferuje | Powód |
|---|---|---|
| DISTINGUO (Nakala, doi:10.34847/nkl.48ad8b8d), 8 rękopisów łac. XIII–XV w. | PAGE XML z liniami | skróty **rozwinięte**, interpunkcja znormalizowana (opis zbioru) — nie jest dyplomatyczna |
| e-NDP (Zenodo 7575693), rejestry kapituły Notre-Dame 1326–1504 | PAGE XML, 914 MB | te same rejestry AN LL co w HTRogène (LL 106B–125); nie dodaje nowej instytucji |
| OSTA (Zenodo 18931376 / hispanicseminary/OSTA) | półpaleograficzne transkrypcje staro-hiszpańskie, wiersz po wierszu | licencja CC BY-NC-SA 4.0 i osobny format; hiszpański pokrywa już 12 rękopisów ALTO |
| MEG-C (Stavanger), 320 próbek ang. 1350–1500 | wiersze zachowane, skróty odtwarzalne | CC BY-NC-SA 3.0, osobny format — nie włączone w tej serii |
| Menota | transkrypcje nordyckie „line for line”, skróty nierozwinięte | materiał nordycki, katalog niedostępny do automatycznego pobrania |
| Faithful Transcriptions (Zenodo 5582483) | 12 rękopisów niem./niderl./łac. | 3 z nich już w CREMMA Medii Aevi (oznaczone ‡); reszta nie sprawdzona pod kątem skrótów |
| CATMuS Medieval (Hugging Face) | 195 tys. par obraz–wiersz | wiersze bez kolejności i bez akapitów; pochodzą z tych samych repozytoriów |
| Gallicorpora HTR-MSS-15e-Siècle | ALTO, rękopisy franc. XV w. | brak metadanych proza/wiersz i wieku na rękopis (jeden rękopis XVI w.) |
| HTRogène French, cremma-medieval | ALTO | brak typu proza/wiersz w tabelach dla większości rękopisów |
| Paris Bible Project | TEI | XIII w. (poza oknem), tylko Biblia |
| TranscriboQuest 2025 (Zenodo) | ALTO | licencja NC lub zbiory mieszane; nie włączone |
| Königsfelden (Zenodo 5179361) | PAGE, dokumenty 1292–1570 | przekroczenie czasu pobrania; dokumenty praktyki |
| e-codices, Digital Scriptorium, British Library, Gallica, DigiVatLib, Digital Bodleian, Europeana | obrazy (IIIF) i opisy katalogowe (TEI/CSV) | brak warstwy transkrypcji do pobrania hurtowo |
| TITUS, Corpus Corporum, Internet Archive | teksty z wydań krytycznych / skany wydań | nie są transkrypcjami rękopisów (łamanie wierszy wydania) |
| DEAF, ARLIMA, manuscripts.org.uk, Sexy Codicology (DMMapp) | bibliografie, katalogi, katalog linków | nie są korpusami tekstu |
| Cambridge Digital Library (Curious Cures), Leiden, Bologna | CUDL: 1 179 transkrypcji tekstów medycznych do oglądania; Leiden/Bologna: obrazy | CUDL nie udostępnia eksportu hurtowego (stan na 2026-09-28) |

## data/controls/allograph/ — seria 6: pisma z alografią pozycyjną (hebrajski, arabski)

Zbudowane przez `python -m tools.build_allograph --rasam DIR --biblia ZIP --shaping FILE` (pobranie i przebudowa:
`bash tools/fetch_allograph.sh DIR`; skrypt sprawdza commit RASAM, MD5 archiwum BiblIA z rekordu Zenodo i na końcu
skróty plików wynikowych z `data/SHA256SUMS`). Pobrano 2026-10-03, 16:40–16:45 UTC.

| Plik | Zawartość |
|---|---|
| `lines.tsv` | 22 875 wierszy tekstu głównego w kolejności regionów/bloków i wierszy w pliku XML (bez elementu ReadingOrder PAGE): pismo, rękopis, strona, indeks strony w rękopisie, indeks bloku, indeks wiersza w bloku, flaga początku bloku, tekst transkrypcji (znaki sterujące i tabulatory zamienione na spacje, ciągi spacji skrócone, końce przycięte; BiblIA: wiersz złożony z elementów `String` ALTO połączonych spacją) |
| `manuscripts.tsv` | 112 rękopisów: sygnatura, strony, wiersze, typ pisma, gatunek, data (wg katalogu BiblIA), źródło, licencja |
| `ArabicShaping.txt` | Unicode 15.1.0, typy łączenia liter arabskich (do form pozycyjnych) |
| `build_summary.json` | liczebności (rękopisy, strony, wiersze) — bez żadnej statystyki pozycyjnej |

| Źródło | Repozytorium / DOI | Wersja | Licencja | Zawartość |
|---|---|---|---|---|
| RASAM 1+2 (GIS MOMM, Calfa, BULAC) | https://github.com/calfa-co/rasam-dataset | `c670eb6e` | Apache-2.0 | 18 rękopisów arabskich pismem magrebijskim, 547 plików PAGE XML (463 strony z transkrybowanymi wierszami tekstu głównego); regiony `text`/`MainZone` |
| BiblIA (Stökl Ben Ezra, Brown-DeVost, Jablonski, Kiessling, Lolli, Lapin 2021) | https://doi.org/10.5281/zenodo.5167263 (`BiblIA_dataset.zip`, MD5 `8cef38c1…bf05`) | 1.0 | CC BY-NC-SA 4.0 | 94 rękopisy hebrajskie BnF/BAV, 202 strony ALTO 4.2; bloki `Main` |
| Unicode Character Database | https://www.unicode.org/Public/15.1.0/ucd/ArabicShaping.txt | 15.1.0 | Unicode License | typy łączenia |

Wiersze HEB w `lines.tsv` są utworem zależnym BiblIA i podlegają CC BY-NC-SA 4.0 (użycie niekomercyjne, z uznaniem
autorstwa, na tych samych warunkach); wiersze ARA — Apache-2.0. Cytowania: Stökl Ben Ezra D. i in., „BiblIA — a General
Model for Medieval Hebrew Manuscripts and an Open Annotated Dataset”, HIP@ICDAR 2021; Vidal-Gorène C., Lucas N., Salah C.,
Decours-Perez A., Dupin B., „RASAM — A Dataset for the Recognition and Analysis of Scripts in Arabic Maghrebi”,
ICDAR 2021 Workshops (ASAR).
Konwencje: BiblIA — spółgłoskowa transkrypcja z formami końcowymi (osobne znaki Unicode), wypełniacze wiersza
w nawiasach kwadratowych, wstawki w okrągłych, znaki `'` `˙` `/` `:`; RASAM — litery bazowe Unicode (formy kontekstowe
nie są kodowane, wyprowadzane z typów łączenia), `#` = nieczytelne.

## Seria 7 (rejestracja R11) — źródła bez nowych plików danych tekstowych

Seria 7 nie dodaje danych tekstowych: korzysta z ZL3b, IT2a, korpusów kontrolnych (`data/controls/`), korpusu
dyplomatycznego (niemiecki, seria 2) i korpusu `allograph` (hebrajski, arabski, seria 6). Podziały tekstów jawnych
i korpusów modeli języka: `controls/languages.py` i R11 §1. Żadnych danych z `voynich-morphemic-decryption`, z Vision API
ani słowników YSHEDY.

**Obrazy (tylko część E; pobierane na żądanie, nieredystrybuowane, pamięć podręczna `data/illustrations_cache/` poza git):**

| źródło | dostęp | co zapisano w repozytorium |
|---|---|---|
| Beinecke MS 408 (Yale), manifest IIIF 2002046 | https://collections.library.yale.edu/manifests/2002046 | identyfikatory stron, adresy IIIF, wektory cech |
| Heidelberg, Cod. Pal. germ. 311 i 583 | https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg311/manifest.json, …/cpg583/manifest.json | jw. |
| Wellcome Collection, Catalogue API (obrazy) | https://api.wellcomecollection.org/catalogue/v2/images (zapytania w `illustration_analysis/sources.py`) | identyfikatory, tytuły źródeł, etykiety z tytułów, adresy IIIF, wektory cech |
| Model `facebook/dinov2-small` (Hugging Face) | rewizja `ed25f3a31f…` (pełny skrót w `results/series7/illustrations/features_meta.json`) | tylko nazwa i rewizja; wagi w lokalnej pamięci podręcznej HF |

Stan pul z chwili uruchomienia (2026-10-03): `results/series7/illustrations/pools.json`. API Wellcome może w przyszłości
zwrócić inne rekordy — odtworzenie wymaga wtedy użycia zapisanego `pools.json` (runner używa go, jeśli istnieje).

## Seria 8 (rejestracja R12) — bez nowych plików danych

Seria 8 nie dodaje danych: metoda A korzysta z ZL3b, IT2a, korpusów LM i tekstów jawnych R11 (`controls/languages.py`),
kontroli BANANA-V, NAI-R, NAI-L oraz tablic Naibbe (`third_party/naibbe/references/naibbe_tables.csv`, bez zmian);
metoda B — ze stron zodiaku ZL3b i IT2a (`cribs/zodiac.py`) i z list cribów wpisanych w rejestrację (`cribs/lists.py`).
Żadnych danych z `voynich-morphemic-decryption`, z Vision API ani słowników YSHEDY.

| źródło | użycie | co zapisano w repozytorium |
|---|---|---|
| Beinecke MS 408, manifest IIIF 2002046, płótna 127–134 (strony zodiaku), 114 (f57v), 206 (f116v) | obejrzane przed rejestracją (1600 px) i jeden wycinek podpisu miesiąca na f73r — inspekcja, nie dane | nic (ujawnione w R12 §0.3) |
| S. Bax (2014), „Month names in the Voynich zodiac pages”, https://stephenbax.net/?p=1226 | odczyty nazw miesięcy (E. Schwerdtfeger) → lista GLOSS | warianty w `cribs/lists.py` |
| Przypadki „Astra” 2026: https://www.schneier.com/?p=72666, https://www.drweb.de/gpt-6-astra-enigma-nachricht-geknackt/, https://www.theneuron.ai/explainer-articles/astra-1918-wwi-message-recovery-evidence/ | wzorzec warunków (mechanizm, crib, weryfikator) | opis w R12 §0.2 i §4.5 |

## Seria 9 — modele języka z istniejących korpusów (bez nowych pobrań)

Audyt modeli języka (R13 §A) **nie pobiera nowych danych**. Nowe modele powstają z plików już zamrożonych w repozytorium:
LAT-D i LAT-DM — łacińska część `data/controls/diplomatic/lines.tsv` (rękopisy wg `manuscripts.csv`, bez odłożonych HM
i HU); ITA-D — włoska część tego pliku (bez IM); DEU-0-15 — rękopisy niemieckie (ReF) z XV w. o parzystym indeksie.
Wersji z rozwiniętymi skrótami w repozytorium nie ma (transkrypcje dyplomatyczne), więc ten wariant audytu nie był
wykonywany; dla hebrajskiego i arabskiego nie ma drugiego korpusu.

## Seria 10 — karta klucza (ÖNB Cod. 2398, skan 17 / 358)

Transkrypcja struktury (`docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`, `data/key_card/tranchedino_nicodemo.json`) powstała
z **zrzutów ekranu z telefonu** przekazanych przez użytkownika 2026-10-10 (przeglądarka https://viewer.onb.ac.at/117E434F/);
obrazy nie są w repozytorium (prawa ONB). Pobranie strony i manifestu IIIF ONB z sesji nie powiodło się.

| zrzut | treść | SHA-256 |
|---|---|---|
| skan 17 / 358 | karta klucza „Cum Nicodemo Tranchedino de Pontremulo” (podstawa transkrypcji) | `bd7bc0cd14c52eb5e65cb68fa3080788ca0be1ff277a8f587835a38d99a26f47` |
| skan 11 / 358 | spis korespondentów (niewykorzystany) | `9c31c63b99c85db11dab6264a531a8d77a8c79d6828fd927456b687c78cf60c0` |
| skan 13 / 358 | spis korespondentów (niewykorzystany) | `b985e0a4cf6f9bbc1a4c86cd206fc3ce21cebafbd87f812379c7dc75b3603ebd` |

Teksty jawne generatora: korpus modelu LAT-D (seria 9, z `data/controls/diplomatic/lines.tsv`) i korpus ITA-V (Dante,
`data/controls/sources/italian_dante_commedia.txt`) — bez nowych pobrań.

## Seria 24 — teksty ośmiu języków z Universal Dependencies (`data/controls/ud24/`)

- Źródło: repozytoria Universal Dependencies na GitHubie (licencje CC BY-SA 4.0 lub zgodne; szczegóły w README każdego
  repozytorium). Commity i pliki: `data/controls/ud24/PROVENANCE.json`.
  - CES: UD_Czech-PDT, `cs_pdtc-ud-train-ca.conllu` i `cs_pdtc-ud-train-ct.conllu`;
  - TUR: UD_Turkish-BOUN; FIN: UD_Finnish-TDT; EUS: UD_Basque-BDT; FRO: UD_Old_French-PROFITEROLE;
    ORV: UD_Old_East_Slavic-TOROT; VIE: UD_Vietnamese-VTB + UD_Vietnamese-TueCL; ZHO: UD_Chinese-GSD.
- Przetwarzanie (`tools/build_ud24.py`): forma powierzchniowa tokenów (tokeny wielowyrazowe jako jedna forma), NFC,
  małe litery, tylko ciągi alfabetyczne; wietnamski dzielony na sylaby (spacje w formie), mandaryński zamieniony na
  pinyin z numerami tonów (pypinyin 0.56.0, styl TONE3), sylaby jako słowa; pseudo-dokumenty po 200 zdań.
- Pobranie: 2026-12-23. Korpusy Leipzig (wortschatz) były niedostępne z tego środowiska; węgierski UD (Szeged) za mały.

## Seria 27 — pula datowanych rękopisów wielu pism (`data/s27/pool.json`)

- Źródła (dostępne z tego środowiska 2026-12-25): Biblioteca Apostolica Vaticana, DigiVatLib IIIF (fondy Vat.lat.,
  Pal.lat., Vat.gr., Vat.ebr., Vat.ar., Vat.pers., Vat.turc., Vat.sir., Vat.arm., Borg.arm., Vat.iber., Vat.et.,
  Borg.et., Vat.copt., Vat.slav., Borg.ill., Vat.sam.) i Universitätsbibliothek Heidelberg (Cod. Pal. germ., IIIF).
  VMS: Beinecke MS 408, manifest https://collections.library.yale.edu/manifests/2002046. Niedostępne: British Library,
  Gallica, e-codices, Library of Congress.
- Budowa: `tools/s27_build_pool.py` (reguły w nagłówku pliku; ziarna `R30|POOL|…`, `R30|PAGES|…`). Wynik: 8 tradycji
  pisma, 123 rękopisy po 4 strony tekstu, 40 stron VMS; koptyjskie (11), gruzińskie (2) i samarytańskie (3) odrzucone
  (< 12 rękopisów). Wschodnie fondy DigiVatLib w większości nie mają daty w manifeście; takie rękopisy uzupełniają
  tradycje z flagą `undated`.
- Obrazy (452 MB) poza repozytorium; `pool.json` zapisuje adres IIIF i SHA-256 każdego obrazu. Ponowne pobranie
  czterech losowych obrazów 2026-12-25 dało identyczne pliki.
