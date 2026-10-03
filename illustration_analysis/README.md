# illustration_analysis/ — analiza ilustracji (oddzielona od kryptoanalizy tekstu)

Moduł nie importuje niczego z `methods/` ani `calibration/`, a jego wyniki nie wchodzą do żadnej decyzji o tekście.

| plik | co robi |
|---|---|
| `COLLECTIONS.md` | lista instytucjonalnych kolekcji cyfrowych (zielniki europejskie, Tractatus de herbis, Circa instans, Pseudo-Apuleius, Macer floridus, arabska materia medica, Badianus, bencao, rękopisy astrologiczne) ze statusem dostępności z tej sesji |
| `sources.py` | budowa pul obrazów z manifestów IIIF i API Wellcome (tylko metadane): VMS-H, VMS-OTHER, EUR-MS, EUR-PRINT, CHN, MOD-BOT |
| `images.py` | pobieranie przez IIIF (najdłuższy bok 512 px; pamięć podręczna `data/illustrations_cache/`, poza repozytorium), dopełnienie do kwadratu, wycinek rośliny |
| `embed.py` | cechy DINOv2-small (CLS, rewizja zapisana) i pomocnicze HSV + HOG |
| `analysis.py` | kalibracja retrieval (E-CAL-1, E-CAL-2), poziom 1 (układ/styl), poziom 2 (konkretna roślina) z kontrolą losowych niepowiązanych roślin |
| `run.py` | `python -m illustration_analysis.run --all` |

**Trzy poziomy twierdzeń:** (1) podobieństwo układu/stylu, (2) podobieństwo konkretnej rośliny, (3) identyfikacja gatunku.
Nigdy nie przechodzę z poziomu 1 do 3 bez niezależnych dowodów; poziom 3 w tej serii nie jest wykonywany. CV jest
wyłącznie generatorem kandydatów. Obrazy nie są redystrybuowane — w repozytorium są tylko identyfikatory, adresy i wektory cech.
