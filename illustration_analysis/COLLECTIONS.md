# Zdigitalizowane kolekcje instytucjonalne do porównań ilustracji (zadanie E)

Moduł `illustration_analysis/` jest **oddzielony** od kryptoanalizy tekstu: nie importuje niczego z `methods/`
ani z wyników tekstowych, a jego wyniki nie wchodzą do żadnej decyzji o tekście.

Status sprawdzony w tej sesji (2026-10-03) z sieci środowiska Cowork:
**OK** — serwer/manifest odpowiedział 200 i zawartość została przeczytana; **host OK** — odpowiada serwer instytucji, konkretny
obiekt nieotwarty; **blokada** — 403/„Access Blocked” dla tej sesji (nie znaczy, że kolekcja nie istnieje);
**katalog** — tylko wpis katalogowy/pośredni (np. Biblissima), bez pobrania obrazów.

## 1. Źródło VMS (jedyne dopuszczalne dla obrazów VMS)

| Obiekt | Instytucja / URL | Status |
|---|---|---|
| Beinecke MS 408 (Voynich) | Beinecke Rare Book & Manuscript Library, Yale — manifest IIIF https://collections.library.yale.edu/manifests/2002046 | **OK** (używany od serii 1, `tools/fetch_scans.py`) |

## 2. Zielniki europejskie XIV–XV w.

| Tradycja | Rękopis | Instytucja / URL | Status |
|---|---|---|---|
| Tractatus de herbis | London, BL, Egerton MS 747 (ok. 1280–1310) | British Library, Digitised Manuscripts (wpis katalogowy: https://searcharchives.bl.uk/catalog/032-001983805) | **blokada** (BL 403 z tej sesji) |
| Tractatus de herbis (Manfredus de Monte Imperiali) | Paris, BnF, latin 6823 | Gallica, manifest https://gallica.bnf.fr/iiif/ark:/12148/btv1b6000517p/manifest.json (adres z Biblissimy) | **katalog**; Gallica **blokada** |
| Livre des simples médecines (tradycja Circa instans / Tractatus) | Wellcome Collection (rękopis francuski) — API https://api.wellcomecollection.org/catalogue/v2/images?query=Livre%20des%20simples | **OK** (API, 11 rekordów obrazów pod tym tytułem) |
| Kräuterbuch Johannesa Hartlieba | Heidelberg, Cod. Pal. germ. 311 (ok. 1455/60), zakres „Johannes Hartlieb, Kräuterbuch” (173 strony) | https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg311/manifest.json | **OK** |
| Kräuterbuch Nikolausa Frauenloba | Heidelberg, Cod. Pal. germ. 583 (1482–1486), zakres „Buch 1. Kräuter und Wurzen” (69 stron) | https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg583/manifest.json | **OK** |
| Kräuter- und Rezeptbuch (Rascalon, ok. 1580; późny, do kontroli chronologii) | Heidelberg, Cod. Pal. germ. 231 | https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg231/manifest.json | **OK** |
| Pseudo-Apuleius, Herbarius | Leiden, UB, VLQ 9 (VI w.) | https://digitalcollections.universiteitleiden.nl/view/item/851469 | **blokada** („Access Blocked”) |
| Pseudo-Apuleius | Kassel, UB, 2° Ms. phys. et hist. nat. 10 (IX w.) | ORKA, https://orka.bibliothek.uni-kassel.de | **host OK** |
| Pseudo-Apuleius (fotografie stron) | Wellcome Images, np. „M0009269: Two pages of a herbal, 7th century Pseudo-Apuleius manuscript” | API Wellcome (works `xqpaugvp`) | **OK** (rekord) |
| Macer floridus | brak zweryfikowanej kopii cyfrowej w tej sesji | — | **nie znaleziono** (zapytanie „Macer” w API Wellcome zwraca nazwiska, nie rękopis) |
| Druki zielnikowe XV w. (Herbarius, Hortus/Ortus sanitatis 1491/1497) | Wellcome Collection — „Ortus sanitatis.” (61 obrazów), „Hortus Sanitatis, Strasbourg, c. 1497”, „Herbarius” | API Wellcome | **OK** |

## 3. Arabska materia medica

| Rękopis | Instytucja / URL | Status |
|---|---|---|
| Dioskurides arabski, Leiden Or. 289 (1083) | https://digitalcollections.universiteitleiden.nl/view/item/3641201 ; blog: https://www.leidenspecialcollectionsblog.nl/articles/greek-learning-in-the-arab-world-the-materia-medica-of-dioscorides | **blokada** |
| Dioskurides arabski, BnF arabe 4947 | Gallica | **blokada** (Gallica) |
| Wellcome — zapytania „Arabic materia medica”, „Persian herbal” | API Wellcome | **0 rekordów** obrazów |

## 4. Kodeks Badianus i źródła meksykańskie

| Obiekt | Instytucja / URL | Status |
|---|---|---|
| Libellus de medicinalibus Indorum herbis (1552, „Badianus”) | oryginał: INAH, Meksyk; w Wellcome tylko 3 obrazy (fotografie faksymile, np. „species of Datura”) | **OK**, ale **za mało** do analizy (3 obrazy) |
| Kodeks Florencki (Sahagún) | Biblioteca Medicea Laurenziana / Library of Congress (World Digital Library) | **host OK** (loc.gov), obiekt nieotwarty; wdl.org **blokada** |

## 5. Chińska tradycja bencao

| Obiekt | Instytucja / URL | Status |
|---|---|---|
| „Ming herbal (painting): …” — malowany zielnik z epoki Ming, podpisy z nazwą rośliny | Wellcome Collection, API | **OK** (126 trafień zapytania „Ming herbal”) |
| „Chinese Materia Medica illustration, Ming: …” | Wellcome Collection, API | **OK** (68 trafień) |
| Bencao gangmu (1590 i późniejsze) | Wellcome Collection, API („Bencao”: 148 trafień) | **OK** |
| Harvard-Yenching | https://iiif.lib.harvard.edu/ | HTTP 429 (limit), nieotwarte |

## 6. Rękopisy astrologiczne i astronomiczne (do porównań sekcji astro/kosmologicznej — poza zakresem tej serii)

| Obiekt | Instytucja / URL | Status |
|---|---|---|
| „Zodiac man” i diagramy astrologiczne | Wellcome Collection, API („zodiac man”: 50 obrazów) | **OK** |
| Heidelberg — rękopisy astrologiczne Cod. Pal. germ. (np. księgi planet) | https://digi.ub.uni-heidelberg.de | **host OK** |
| e-codices (Szwajcaria) | https://www.e-codices.unifr.ch (manifest testowy `csg-0044` odpowiedział 200) | **host OK** |
| BSB / MDZ Monachium | https://api.digitale-sammlungen.de/iiif/presentation/v2/… (manifest testowy odpowiedział 200) | **host OK** |
| Biblioteca Apostolica Vaticana | https://digi.vatlib.it/iiif/… (manifest testowy odpowiedział 200) | **host OK** |

## 7. Ilustracje roślin **niepowiązane** z VMS (pula kontrolna)

| Obiekt | Instytucja / URL | Rola |
|---|---|---|
| Ryciny i akwarele botaniczne XVIII–XIX w. z podpisem gatunkowym (np. „Plantain or ribwort (Plantago sp.): flowering plant…”) | Wellcome Collection, API (np. zapytanie „plant, coloured etching”: 400 trafień) | kontrola „przypadkowych niepowiązanych ilustracji roślin” i kalibracja na podpisanych rodzajach |

## 8. Ograniczenia, które z góry ograniczają poziomy twierdzeń

- Najważniejsze zielniki referencyjne (Egerton 747, BnF lat. 6823, Leiden VLQ 9, Leiden Or. 289) są w tej sesji **zablokowane**.
  Porównanie z nimi wymaga pracy poza tym środowiskiem; w tej serii nie twierdzę nic o podobieństwie do tych konkretnych rękopisów.
- Dla zielników europejskich w dostępnych kolekcjach **nie ma instytucjonalnych etykiet gatunku na poziomie ilustracji**
  (manifesty Heidelberga mają strukturę na poziomie tekstu, nie rośliny). Kalibracja „ten sam gatunek w dwóch niezależnych
  przedstawieniach” jest możliwa tylko na pulach z podpisami (Wellcome: ryciny XVIII–XIX w., bencao) — zasady w R11, część E.
