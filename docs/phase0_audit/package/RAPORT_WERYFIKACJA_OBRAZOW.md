# Weryfikacja na skanach: `ytedy` i `yshedy` — pliki `_raw.txt` vs EVA vs obraz

**Kontynuacja audytu** `Mati83mon/voynich-morphemic-decryption` (commit `aa6dedc`). Data: 28.09.2026.
**Pytanie:** czy rozbieżność między Twoimi plikami `_raw.txt` a transliteracją ZL3b bierze się z rzeczywistych reduplikacji, których transliteracja tekstowa „nie oddała”?

## Odpowiedź w skrócie

**Hipoteza „niedoszacowania przez EVA z powodu reduplikacji” nie potwierdza się — ani w całości, ani częściowo.**

Sprawdziłem 7 stron i 2 strony kontrolne na pełnorozdzielczych skanach Beinecke. Na pięciu stronach receptur Twoje pliki podają od 298 do 1014 wystąpień `ytedy` na stronę. Na obrazie, w ZL3b, w IT2a i u każdego innego transkrybenta jest ich **0**. Na czterech z tych pięciu stron sama liczba `ytedy` w pliku przekracza liczbę **wszystkich** słów fizycznie obecnych na stronie. Źródło błędu to zawyżenie w plikach `_raw.txt`, czyli tekst wygenerowany przez model wizyjny. Nie jest to błąd OCR prawdziwych słów ani błąd segmentacji EVA.

---

## 1. Materiał i metoda

**Obrazy.**
- Skany z repozytorium (`images/pages/page-NNN.jpg`) mają 1275×1650 px. To zmniejszone strony PDF.
- Jako źródło nadrzędne użyłem faksymile **Beinecke Library** (IIIF, manifest `2002046`): 2559–2727 × 3697–3787 px, a fold-out 67v ma 5059×3753 px.
- Numeru pliku nie przyjmowałem na wiarę. Każdą stronę repo dopasowałem do folio Beinecke dopasowaniem cech obrazu (ORB + RANSAC).
- Wynik: **534–1133 wspólnych punktów** dla właściwej pary i **≤ 9** dla najlepszej niewłaściwej, więc przypisanie jest jednoznaczne. Obowiązuje reguła `page-NNN` = kanwa Beinecke nr NNN−1, np. `page-194` = f108r, `page-123` = f67v, `page-205` = f115v. Nagłówki Twoich plików podawały te przypisania poprawnie.

**Trzy niezależne pomiary na obrazie:**

1. **Pomiar bez rozpoznawania glifów** (klasyczne przetwarzanie obrazu): liczba wierszy tekstu i liczba „bloków słownych” na stronie.
   - Próg przerwy między słowami skalibrowałem na trzech stronach spoza testu (f103r, f113r, f116r) i zastosowałem bez zmian do stron testowych.
   - Błąd względem ZL3b na stronach testowych: średnio **10,3%**, maksymalnie 22,5%.
   - Ten pomiar nie zależy od żadnego transkrybenta, ani człowieka, ani modelu.
2. **Ręczny odczyt** ponumerowanych pasów po 7 wierszy (33 pasy na 5 stronach receptur), 6 wycinków fold-outu f67v i powiększenia. Liczyłem słowa zaczynające się glifem `y` z gallows (górna granica rodziny `ytedy`), kształty `y-t-e-d-y` i `y-sh-e-d-y` oraz sąsiadujące identyczne słowa.
   - Strony f108r, f114v, f115r, f115v i f67v czytałem **na ślepo**, przed sprawdzeniem ZL3b.
   - Strona f112v posłużyła do kalibracji. W pierwszym przejściu przeoczyłem na niej wszystkie 6 słów `y+k`, bo czytałem `y` jako `g`. Po tej korekcie czytałem pozostałe strony.
3. **Kontrole pozytywne**: miejsca, w których ZL3b notuje `ytedy`, `ytedy ytedy`, `yshedy` i najdłuższą serię powtórzeń w manuskrypcie. Sprawdziłem, czy te słowa są naprawdę widoczne na skanie.

**Transkrypcje ludzkie.** ZL3b (Zandbergen–Landini, 2025) i IT2a (Takahashi). Do tego Interlinear Archive (Landini–Stolfi, rel. 1.6e6), który zawiera niezależne odczyty: C = Currier (+ lista), F = First Study Group (Friedman, 1944–46), H = Takahashi, U = Stolfi, V = Grove, T = Tiltman — w zależności od tego, kto transkrybował daną stronę.

> **Zastrzeżenie wprost:** sam jestem modelem wizyjnym, czyli narzędziem tej samej klasy co to, które wygenerowało Twoje pliki. Dlatego mój ręczny odczyt jest tylko jednym z trzech pomiarów. Na czterech stronach czytanych na ślepo zgodność z ZL3b przy słowach `y+gallows` wynosi ±2: 12 vs 10, 7 vs 6, 3 vs 3, 11 vs 10. Rozstrzygają jednak pomiar bez rozpoznawania glifów oraz zgodność pięciu niezależnych ludzkich transkrybentów. Pasy i powiększenia są w paczce (`results/visual/`), więc każdą liczbę możesz sprawdzić sam na obrazie.

---

## 2. Tabela wyników

| Strona (repo) | Folio | `ytedy` w `_raw.txt` | `ytedy` w ZL3b | `ytedy` na obrazie | `yshedy` w `_raw.txt` | `yshedy` w ZL3b | `yshedy` na obrazie | Wniosek |
|---|---|---|---|---|---|---|---|---|
| page-194 | f108r (receptury) | **298** | 0 | 0 | 0 | 0 | 0 | Zawyżenie w pliku; słów `y+gallows`: ZL3b 10, obraz ≈12 — głównie `yk…`, żadnego `ytedy` |
| page-199 | f112v (receptury) | **842** | 0 | 0 | 0 | 0 | 0 | Zawyżenie; 842 > 439 słów zmierzonych na całej stronie |
| page-203 | f114v (receptury) | **993** | 0 | 0 | 0 | 0 | 0 | Zawyżenie; 993 > 354 słów na stronie. Są formy podobne (`yteedy`, `ytedshedy`), ale jest ich 5 |
| page-204 | f115r (receptury) | **1014** | 0 | 0 | 0 | 0 | 0 | Zawyżenie; 1014 > 388 słów na stronie |
| page-205 | f115v (receptury) | **954** | 0 | 0 | 0 | **1** | **1** | Zawyżenie `ytedy` (954 > 494 słów). `yshedy` rzeczywiście jest 1× (wiersz 19) — ZL3b je notuje, plik LLM nie |
| page-123 | f67v (astronomia, fold-out) | 0 | 0 | 0 | **6** (plik), **8** („rodzina” w tabeli YSHEDY) | 0 | 0 | Zawyżenie `yshedy`; na tekście promienistym, w pierścieniu i etykietach brak słowa `y-sh-e-d-y` |
| page-052 | f26r (zielnik) — kontrola + | **48** | 4 | **4** | 0 | 0 | 0 | 4 `ytedy` widoczne dokładnie tam, gdzie ZL3b (w. 2, 4×2, 8). Plik LLM ma ich 12 razy więcej |
| page-149 | f81v — kontrola + | — | 4 | 3 w obejrzanych w. 11–14 | — | 0 | 0 | Jedyne w całym MS `ytedy ytedy` (w. 13) jest na skanie i jest w ZL3b oraz IT2a |
| page-136 | f75r — kontrola + | — | 0 | — | — | 2 | — | Najdłuższa seria w MS, `qokedy` ×4 (w. 13, przerwana rysunkiem), jest na skanie i jest w ZL3b oraz IT2a |

**Pozostali transkrybenci** na tych samych stronach dla `ytedy`:

| Folio | Wyniki |
|---|---|
| f108r | F = 0, H = 0, T = 0 |
| f112v | F = 0, H = 0, T = 0, U = 0 |
| f114v | F = 0, H = 0, U = 0 |
| f115r | F = 0, H = 0, U = 0 |
| f115v | F = 0, H = 0 |
| f26r | C = 4, F = 3, H = 3 |
| f67v | C, H, U, V = 0 |

Cały manuskrypt: `ytedy` = 22–24, a `yshedy` = 7–11, u każdego z pięciu pełnych lub prawie pełnych transkrypcji (Currier 22/9, FSG 23/11, Takahashi 24/10, ZL3b 24/7, IT2a 24/10), od Friedmana (lata 40.) po ZL3b (2025).

![Liczby na stronach receptur](results/figures/fig4_recipe_pages_counts.png)

**Pomiary pomocnicze na stronach receptur:**

| Folio | Słowa: `_raw.txt` / ZL3b / obraz | Wiersze: `_raw.txt` / ZL3b / obraz* | Pary `w w`: `_raw.txt` / ZL3b / obraz | Najdłuższa seria: `_raw.txt` / ZL3b / obraz | Słowa podobne do `ytedy` (`*te(e)dy`) w ZL3b |
|---|---|---|---|---|---|
| f108r | 1124 / 493 / 382 | 98 / 50 / 45 | 138 / 7 / 3 | 9 / 2 / 2 | 23 |
| f112v | 1074 / 418 / 439 | 76 / 47 / 47 | 682 / 1 / 3 | 25 / 2 / 2 | 6 |
| f114v | 1440 / 373 / 354 | 101 / 41 / 42 | 746 / 1 / 1 | 22 / 2 / 2 | 5 |
| f115r | 1291 / 460 / 388 | 88 / 45 / 42 | 816 / 4 / 4 | 18 / 2 / 2 | 7 |
| f115v | 1214 / 408 / 494 | 84 / 45 / 48 | 772 / 2 / 4 | 21 / 2 / 2 | 6 |

\* Detektor wierszy myli się o ±3, np. na f112v i f115v dolicza 2 „wiersze” na krawędzi karty. Pary `w w` na obrazie to pary zauważone przeze mnie: część się pokrywa z ZL3b (np. `daiin daiin`, `qokain qokain`, `qokeey qokeey`), część to fałszywe alarmy.

![Kontrole pozytywne](results/figures/fig5_positive_controls.jpg)

---

## 3. Gdzie dokładnie leży błąd

Rozważyłem trzy możliwe źródła rozbieżności. Pierwsze dwa trzeba odrzucić.

1. **Błędny OCR prawdziwych słów — odpada.** Nawet gdyby model pomylił z `ytedy` *każde* słowo podobne do niego (wszystkie kończące się na `-tedy` / `-teedy`, np. `otedy`, `qoteedy`, `yteedy`), dałoby to 5–23 wystąpienia na stronę, a nie 298–1014. Wszystkich słów zaczynających się od `y` z gallows jest na tych stronach 3–10.
2. **Błędna segmentacja EVA — odpada.**
   - Liczba słów zmierzona na obrazie bez rozpoznawania glifów zgadza się z ZL3b średnio co do 10%.
   - Pliki `_raw.txt` mają **2,4–4,1 razy więcej słów, niż zmierzono na stronie** (2,3–3,9 razy więcej niż w ZL3b) i **76–101 wierszy przy 41–50 rzeczywistych**.
   - Żaden podział na słowa nie „schowa” 1014 słów na stronie, która ma ich ok. 400.
3. **Zawyżenie w Twoich plikach — tak.** Pliki zawierają serie do **25 kolejnych `ytedy`** i 127–815 par `ytedy ytedy` na stronę. Na skanach tych stron najdłuższa seria identycznych słów ma długość 2. To typowy tryb awarii generatywnego modelu wizyjnego: przy nieczytelnym skrypcie model „dopisuje” wiarygodnie wyglądający tekst i wpada w pętlę powtórzeń. Nie jest to pomiar, lecz generacja.

**Reduplikacja w Voynichu jest faktem — ale transkrypcje ją rejestrują.**
- ZL3b notuje 297 par sąsiadujących identycznych słów (0,8% par) i serię do 4 (`qokedy qokedy qokedy qokedy`, f75r w. 13). Obie rzeczy zweryfikowałem na skanie.
- Jedyna para `ytedy ytedy` w całym manuskrypcie (f81v w. 13) jest widoczna na skanie i obecna w ZL3b, IT2a, u Currier/listy, Takahashiego i Grove'a.
- Nie ma więc mechanizmu, przez który EVA miałaby systematycznie gubić powtórzenia akurat tego słowa.

## 4. Które źródło było systematycznie najbliższe rzeczywistości

**ZL3b i IT2a**, a tam, gdzie są dostępne, także FSG, Takahashi i Currier.
- Zgadzają się ze sobą i z obrazem we wszystkich trzech pomiarach.
- W kontrolach pozytywnych, gdy słowo lub powtórzenie jest na skanie, jest też w transliteracji: `ytedy` na f26r, `ytedy ytedy` na f81v, `yshedy` na f115v, `qokedy` ×4 na f75r.
- Pliki `_raw.txt` były systematycznie najdalej od obrazu. Ich liczby nie mają oparcia w skanach.

## 5. Werdykt w sprawie hipotezy reduplikacji

**Nie potwierdza się — ani w całości, ani częściowo.** Prawdziwe jest tylko zdanie ogólne: w manuskrypcie występują reduplikacje. Są one jednak rzadkie (0,8% par, maksymalnie 4 słowa), dotyczą głównie `qokedy`/`qokeey`/`daiin`, a transliteracje EVA je zapisują. `ytedy` powtórzone występuje w całym manuskrypcie **raz**, a zapisała je każda transliteracja.

---

## 6. Źródła instytucjonalne — co wniosły

- **Beinecke Library, Yale (MS 408)**
  - Obrazy nadrzędne: manifest IIIF 2002046, kanwy 51, 122, 135, 148, 183, 193–205.
  - Metadane Beinecke w tym manifeście opisują tekst jako „In unidentified cipher”, a język jako „Undetermined”.
  - Skany repo są zgodne treściowo z Beinecke, ale mają ok. 2× niższą rozdzielczość.
- **voynich.nu (R. Zandbergen)**: ZL3b v3b (13.05.2025) i IT2a — podstawa liczeń. Datowanie radiowęglowe pergaminu 1404–1435/1438, co dotyczy materiału, a nie treści.
- **Voynich Interlinear Archive (Landini–Stolfi, IVTFF)**: rozbieżność `ytedy` nie jest specyficzna dla jednego pliku. Wszyscy transkrybenci od lat 40. XX w. dają 0 na stronach receptur.
- **Cryptologia**
  - Greshko (2025, opublikowane): szyfr Naibbe odtwarza statystykę znakową VMS, ale ma za mało reduplikacji (0,1–0,2% par wobec 0,8% w VMS — patrz raport główny, A5).
  - Mechanizm powtórzeń bliskich słów opisuje model „self-citation” Timma i Schinnera (*Cryptologia* 2020).
  - Praca Stalneckera jest według jego własnej strony „under review at *Cryptologia*” (ID zgłoszenia 264889452). Strona sama zaznacza, że nie oznacza to akceptacji ani publikacji.
- **THEOS Research Institute / Stalnecker** — zaktualizowane po wskazaniu właściwego repozytorium `Frederick-Stalnecker/voynich-evidence`:
  - **Repozytorium:** HEAD `60536d3` (25.07.2026), 79 commitów, pierwszy publiczny commit 26.05.2026. Zawartość jest identyczna z tym, co analizowałem wcześniej pod nazwą `VoynichPapers` (ten sam HEAD, zero różnic w plikach).
  - **Dashboard:** `thevoynichproject.com/dashboard` otworzyłem w prawdziwej przeglądarce (headless Chromium) 28.09.2026. Wyświetla stronę główną: tekst jest identyczny co do znaku (8913 znaków), a kod strony ma tylko trasy `/` i `/join`. Osobnej dokumentacji reprodukcji tam nie ma; jest nią `REPRODUCTION_REPORT.md` w repozytorium. Zrzut i tekst są w `results/theos/`.
  - **Reprodukcja:** `./reproduce.sh` daje 6/6 PASS w 0,4 s, na korpusie identycznym z moim ZL3b (ten sam SHA-256). PASS oznacza jednak powtarzalność obliczeń, a nie niezależny test:
    - 4 z 6 modułów (szyfr, sylabariusz, botanika, gradient) **nie czytają korpusu**, tylko przeliczają tabele wpisane przez autora;
    - moduł 3 liczy tokeny (poprawnie);
    - moduł 6 mierzy efekty pozycyjne: `p`-początkowe słowa na starcie akapitu ×6,5 i `-m` na końcu wiersza ×5,0. Są one prawdziwe (niezależnie zmierzyłem ×5,9 i 77%), ale nie odróżniają mongolskiego od łaciny, szyfru czy mistyfikacji.
  - **Test szyfru R = 14:** pozycje 9 „cribów” są w kodzie wpisane jako `DISK_POS + 14 (mod 17)`, a PASS/FAIL porównuje tylko pozycje — etykiety fonemów nie są używane. Test mutacyjny:
    - 200 losowych przetasowań etykiet pierścienia daje zawsze „unikalne R = 14”;
    - cribs zbudowane dla dowolnego R′ (0–16) dają zawsze „unikalne R′” i to samo p = 8,43·10⁻¹².
    - Liczba p opisuje więc arytmetykę układu, a nie przypadek w danych. Sam paper przyznaje, że R = 14 „confirms internal consistency… does not constitute independent cryptanalytic validation”.
  - **Pre-rejestracja:** 5 commitów cytowanych jako dowód (`f4a4b59`, `1660e75`, `c03ed14c`, `3dc19ad6`, `7afca4d7`) nie istnieje w publicznym repozytorium, które zaczyna się 4 dni po deklarowanej dacie pre-rejestracji. Łańcucha nie da się publicznie zweryfikować.
  - **Własny test na odłożonych foliach (paper, batch 5168):** średnie dopasowanie 0,426 (R = 14) i 0,475 (R = 9), przy ok. 0,45 dla losowych ciągów fonemów. To praktycznie wynik zerowy, co autor sam nazywa „small”.
  - **Wobec YSHEDY — zgodność co do danych, sprzeczność co do znaczenia:**
    - jego pełna transkrypcja (oparta na ZL3b) ma `yshedy` = 7, wszystkie na początku wiersza, i `ytedy` = 20;
    - jego dekodowanie f108r (494 tokeny) ma **0** `ytedy`;
    - oba słowa glosuje jako **[CONSTITUTION]** (konstytucja humoralna), a nie jako „wykonaj procedurę”/„deinde”;
    - łacinę uznaje za sfalsyfikowaną (NR-07).
    - Obie interpretacje tego samego faktu pozycyjnego są nietestowane. Jego projekt potwierdza moje liczby, ale nie wspiera YSHEDY.

## 7. Co z tym zrobić

1. Usuń z analiz wszystkie `*_raw.txt`, `*_RAW.txt` i `ZODIAC_SECTION_COMPLETE_RAW.json` i zastąp je ZL3b lub IT2a. Ta paczka ma gotowy parser (`audit/common.py`).
2. Jeśli chcesz mieć własną transkrypcję, wprowadź twardą bramkę jakości. Każdą stronę porównaj automatycznie z ZL3b (skrypt `a1_transcription_fidelity.py`) i odrzuć, jeśli podobieństwo kosinusowe < 0,8. Druga ludzka transliteracja IT2a osiąga średnio 0,91, a pliki LLM 0,16.
3. Każdą liczbę w README i paperze odtwarzaj skryptem na ZL3b, np. `ytedy` = 24, `yshedy` = 7, pokrycie typów ≈ 1%.

## Pliki (w paczce `voynich_audit.zip`)

- `results/v1_page_mapping.json` — przypisanie `page-NNN` ↔ folio (liczba inlierów)
- `results/v2_interlinear.{json,md}` — `ytedy`/`yshedy`/powtórzenia u każdego transkrybenta i w plikach LLM
- `results/v3_image_metrics.{json,md}` — wiersze i słowa zmierzone na skanach, kalibracja
- `results/v6_visual_table.{json,md}` — tabela zbiorcza z notatkami do odczytu ręcznego
- `results/visual/strips/*.jpg` — 33 ponumerowane pasy stron receptur (sprawdzisz każdą liczbę na obrazie)
- `results/visual/zoom/*.jpg` — powiększenia: f26r, f81v, f115v w. 19, f75r, f67v (6 wycinków)
- `results/figures/fig4_recipe_pages_counts.png`, `fig5_positive_controls.jpg`
- Skrypty: `audit/v1_page_mapping.py` … `audit/v7_figures.py`; skany: `python3 fetch_beinecke.py` (nie są dołączone, pobierają się z IIIF Yale)

## Źródła

- Beinecke MS 408, IIIF: https://collections.library.yale.edu/catalog/2002046 (manifest: https://collections.library.yale.edu/manifests/2002046)
- ZL3b / IT2a: https://www.voynich.nu/data/ZL3b-n.txt, https://www.voynich.nu/data/IT2a-n.txt
- Interlinear Archive (LSI): https://www.voynich.nu/data/beta/LSI_ivtff_0d.txt
- Radiowęgiel: https://voynich.nu/extra/carbon.html
- Greshko, Naibbe (*Cryptologia* 2025): https://www.tandfonline.com/doi/full/10.1080/01611194.2025.2566408
- THEOS / Stalnecker: https://thevoynichproject.com/ (w tym /dashboard) ; https://github.com/Frederick-Stalnecker/voynich-evidence
