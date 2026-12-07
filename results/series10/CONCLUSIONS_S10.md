# Seria 10 (rejestracja R14, `R14_SERIES10.md`) — wnioski

> **Dopisek serii 11 (2026-12-07):** aktualny status każdego wyniku tej serii (etykieta, siła kalibracji, niezależność danych, dopuszczalny wniosek) — [`results/series11/STATUS_TABLE.md`](../series11/STATUS_TABLE.md); poprawione sformułowania — [`results/series11/TERMINOLOGY_ERRATA.md`](../series11/TERMINOLOGY_ERRATA.md). Tekst poniżej jest zapisem historycznym; gdzie mówi „VMS nie zachowuje się jak…”, obowiązuje „solver/dekoder nie odzyskał … w skalibrowanych warunkach”.

Liczby: [`SUMMARY_S10.md`](SUMMARY_S10.md) (generowane z JSON) i pliki JSON w tym katalogu (`calibration.json`,
`calibration_k4_bitwise_7f2994e.json`, `vms.json`, `decisions.json`, `manifest.json`; każda próbka w `cache/test/`,
`cache/train/`, `cache/pseudo/`). Transkrypcja karty: [`docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`](../../docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md).
Chronologia w git (UTC, 10 X 2026): rejestracja + transkrypcja `fa6072d` (20:10) → kod + D1 `7f2994e` → start kalibracji
(20:16:02) → D2 `3e66d12` (20:16:58; po wyniku K4, przed wynikami K1–K3 z 21:07) → kalibracja `a7e7b80` (przed VMS) → porównanie z VMS `5dcd019` →
decyzja `a4a484e` → dokumentacja i weryfikacja faktów. Kolejność commitów jest w git; to, że R14 powstało przed kodem,
deklaruję. Wyniki negatywne: [`negative_results/NEGATIVE_RESULTS_S10.md`](../../negative_results/NEGATIVE_RESULTS_S10.md);
zdarzenia: [`negative_results/IMPLEMENTATION_ERRORS_S10.md`](../../negative_results/IMPLEMENTATION_ERRORS_S10.md).

**Zastrzeżenie (R14):** generator, który odtwarza cechy statystyczne VMS, nie jest dowodem mechanizmu — a w tej serii nic
nie jest dekodowane.

## Wniosek końcowy (reguła R14 §6)

**2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

Procedura porównania zaliczyła kalibrację (K2–K4; K4 według odchylenia D2) i została zastosowana do VMS. Najlepsza z 48
konfiguracji DIPL-15 odtwarza 5/16 cech VMS TEST (ZL3b), daleko od progu 13/16 — bramka Fazy 2 (kalibracja dekodera)
**nie otworzyła się** i Faza 2 nie jest planowana.

## Co wykryto

1. **Procedura PPC nie odrzuca prawdziwego generatora DIPL-15 w 4 sprawdzonych konfiguracjach** (K1): pseudo-VMS z DIPL-15 (replika spoza 40) mieści się
   w przedziałach swojej konfiguracji w 13–16 z 16 cech (ITA `H32-q0.05-N64-p1` 16, ITA `H42-q0.2-N256-p0.5` 15,
   LAT `H32-q0.05-N64-p1` 15, LAT `H42-q0.2-N256-p0.5` 13), a rodziny serii 7 odtwarzają te pseudo-VMS najwyżej w 8/16
   (K2), konfiguracje DIPL-15 odtwarzają pseudo-VMS serii 7 (D3 LAT, D7 DEU) najwyżej w 7/16 (K3). Moc sprawdzono tylko
   dla 4 z 48 konfiguracji (po jednej próbce pseudo-VMS; minimum dokładnie na progu: LAT `H42-q0.2-N256-p0.5` 13/16), a
   żadna z pięciu konfiguracji najlepszych na VMS nie należała do K1 — dla pozostałych moc jest nieznana.
2. **VMS nie wygląda jak próbki DIPL-15** w żadnej z 48 konfiguracji: LAT 2–5/16, ITA 1–3/16 cech (ZL3b; IT2a tak samo
   LAT 2–5, ITA 1–3). Najlepsza: 5/16 — pięć konfiguracji LAT (m.in. `H21-q0.05-N64-p0.5`, wybrana też na TRAIN);
   wybrana na TRAIN dla ITA `H21-q0.05-N256-p1`: 3/16. Rodziny serii 7: najlepsza D7 4/16 — DIPL-15 przewyższa ją o 1
   cechę (próg bramki: ≥ 13/16 i przewaga ≥ 2).
3. **Które cechy się zgadzają (ZL3b):** F3 (entropia unigramów) w 48/48 konfiguracjach, F15 (gęstość wariantów) w 31, F14
   i F13 (zależność słownictwa od pseudo-ręki i pseudo-sekcji) w 22 i 21, F5 (nachylenie Zipfa) w 19, F1 (średnia długość
   tokenu) w 1 (IT2a: F3 48, F15 31, F5 21, F13 21, F14 21, F1 1). **Nigdy:** F2, F4, F6–F12, F16.
4. **Gdzie różnica jest największa:** efekty wiersza — F9 (początek wiersza) VMS 0,188 wobec q97,5 replik ≤ 0,004 we
   wszystkich konfiguracjach; F10 0,077 wobec ≤ 0,004; F11 0,177 wobec ≤ 0,052; F12 0,183 wobec ≤ 0,032 (DIPL-15 nie ma
   mechanizmu wiersza; R14 przewidziało nieodtworzenie F9, F10, F12 — F11 nie było w prognozie). Poza wierszem: VMS ma niższą entropię warunkową znaku w słowie (F4 2,068 wobec
   median 2,92–3,10), krótsze i mniej zróżnicowane tokeny (F1 4,991 wobec median 5,10–8,91; F2 1,794), mniej typów
   (F6 0,284) i mniej hapaksów (F7 0,684) niż którakolwiek konfiguracja; więcej powtórzeń sąsiednich słów w wierszu
   (F8 0,009 — powyżej przedziału we wszystkich 48) i silniejsze lokalne podobieństwo słów w akapicie (F16 −0,072 —
   poniżej przedziału we wszystkich 48).
5. **Opisowo (E1–E5):** VMS ZL3b ma 25 typów znaków EVA (DIPL-15: 18 we wszystkich replikach — zapis w 22 jednostkach A_U
   daje tylko 18 różnych znaków EVA) i 1306 morfów MDL (DIPL-15: mediany 4768–9444,5, czyli 3,65–7,23 razy więcej) —
   słownik VMS jest znacznie bardziej zwarty niż słownik DIPL-15 w badanej siatce. Nachylenie Zipfa (E4 = F5) i R² Zipfa (E5) mieszczą się
   w zakresie części konfiguracji.
6. **Kontrola zerowa DIPL-15-R** (kody par V+C i nomenklatora losowe zamiast „baza + znak” i wspólnych afiksów), liczona
   dla 2 konfiguracji wybranych na TRAIN: LAT 4/16 wobec 5/16, ITA 2/16 wobec 3/16 — w obu przypadkach -R traci tę samą cechę,
   F15 (gęstość wariantów): struktura karty ma więc spójny, mierzalny wpływ na F15; na pozostałe cechy wpływu nie widać.

## Czego nie wykryto / czego nie sprawdzono

1. **Mechanizmu.** Żadna konfiguracja nie zbliża się do 13/16; wynik 5/16 to o 1 cechę więcej niż najlepsza rodzina serii 7.
2. **Wariantów spoza siatki:** zapis bez granic słów, inne odwzorowanie znaków klucza na jednostki VMS (np. znak = grupa
   jednostek dobrana do częstości VMS), nomenklator z prawdziwymi nazwami, teksty jawne kancelaryjne (korespondencja
   dyplomatyczna) — siatka obejmowała tylko liczbę homofonów, udział nulli, rozmiar nomenklatora i udział kodów.
3. **Włoskiej prozy XV w.:** korpus ITA-D jest krótszy niż VMS TEST, więc tekst włoski to Dante (ITA-V).
4. **Fazy 2** — bramka zamknięta.
5. **Weryfikacji paleograficznej karty** — transkrypcja jest robocza (zrzut ekranu z telefonu).

## Czego nie wolno wnioskować

- Z 5/16 cech — że VMS „częściowo jest” szyfrem dyplomatycznym: konfiguracje DIPL-15 odtwarzają 1–5/16 cech, rodziny serii 7
  w najlepszym języku 2–4/16 (wszystkie pary rodzina·język 0–4/16), a F3, F5, F13–F15 to cechy ogólne.
- Z nieodtworzenia — że VMS nie jest szyfrem dyplomatycznym XV w.: zapis znaków w jednostkach VMS, granice słów, zastępczy
  nomenklator i teksty jawne są założeniami tej serii; karta jest jedną z ok. 300 w Cod. 2398 (opis wydawcy faksymile).
- Z transkrypcji — czegokolwiek o konkretnych znakach karty.
- Z odtworzenia jakiejkolwiek cechy — mechanizmu (zastrzeżenie R14).

## Ślepe plamki (moc z kalibracji)

| obszar | wynik kalibracji | konsekwencja |
|---|---|---|
| rozpoznanie prawdziwego DIPL-15 (K1) | 13–16/16 na pseudo-VMS (4 z 48 konfiguracji; minimum na progu) | moc wykazana tylko dla 4 sprawdzonych konfiguracji; dla pozostałych 44 i dla wariantów spoza siatki — nieznana |
| odróżnienie od rodzin serii 7 (K2, K3) | rodziny ≤ 8/16 na DIPL-15; DIPL-15 ≤ 7/16 na D3/D7 | brak fałszywych „zwycięzców” przy progu 13 |
| efekty wiersza | DIPL-15 nie ma mechanizmu wiersza | F9–F12 nieodtworzone w żadnej z 48 konfiguracji (prognoza R14: F9, F10, F12) |
| zapis znaków | 22 jednostki A_U → 18 znaków EVA | E1 wynika wyłącznie z zapisu; F1/F2 zależą od zapisu i od parametrów klucza (mediany F1 5,10–8,91 zależnie od H i q) |

## Prognozy zapisane przed obliczeniem a wyniki

6 prognoz (tabela w `SUMMARY_S10.md` §3, werdykty liczone w kodzie zacommitowanym przed obliczeniami): trafne 4
(≤ 6/16 i bramka zamknięta — wynik 5/16; DIPL-15-R w granicach ±1; K1–K4 — z K4 według D2; wniosek 2), częściowo trafna 1
(F9, F10, F12 nieodtworzone w żadnej z 48 konfiguracji; F13, F14 i F1 odtworzone w 21, 22 i 1), chybiona 1 (E2 DIPL-15
miało być poniżej VMS — jest wielokrotnie powyżej; E1 miało być w zakresie VMS — jest poza nim: 18 wobec 25).

## Mapa warunków przypadków „Astra” (2026) — których VMS nie spełnia

| warunek | Enigma MVUEH | ADFGVX 1918 | VMS po serii 10 |
|---|---|---|---|
| znany mechanizm | tak | tak | **nie**: szyfr dyplomatyczny wg karty Tranchedino w tym zapisie i tej siatce odtwarza ≤ 5/16 cech |
| crib w znanym miejscu | „ROSENOW ROSENOW” | klucz z akt | **nie** |
| weryfikator niezależny | jednoznaczny tekst | dziennik HMS Canterbury | **nie** |
| znany język tekstu jawnego | niemiecki | niemiecki | **nie** |
| metadane | tak | tak | **częściowo**: datowanie, proweniencja, składki — bez treści |

## Ograniczenia

1. Transkrypcja karty ze zrzutu ekranu, bez weryfikacji paleografa; oficjalny obraz ONB niedostępny z sesji.
2. Zapis znaków klucza w jednostkach VMS i granice słów to założenia; siatka 24 wariantów × 2 języki.
3. Rodziny odniesienia serii 7 mają inne teksty jawne (LAT: Gesta + Apicius; ITA: Paradiso; DEU, HEB, ARA) niż DIPL-15
   (LAT-D; ITA: Inferno + Purgatorio).
4. K4 spełnione dopiero po odchyleniu D2 (tolerancja 10⁻¹²; bitowo — nie; przy ścisłym odczycie wniosek byłby 1).
5. Cechy F9/F10 (kod serii 7) zależą w ostatnim bicie od losowego ziarna haszowania napisów w procesie; runner serii 10
   ustala je teraz (`PYTHONHASHSEED=0`, I8), a etapy ponowiono z cache bez zmiany decyzji. Cechy próbek DIPL-15 w cache
   policzono przy losowych ziarnach — zimne przeliczenie może różnić się od nich w ostatnim bicie F9/F10.
6. TEST VMS był używany do ewaluacji w seriach 1–9 (nigdy do dopasowania parametrów tej serii; wybór konfiguracji — na TRAIN).
7. Generator stosuje układ „baza + znak samogłoski” do wszystkich 13 spółgłosek, choć na karcie jest on wyraźny tylko dla 8
   (prawdopodobny dla `f`, nieobecny dla `b`, `c`, `d`, `m`), a kody nomenklatora mają 2–3 jednostki (na karcie 1–3 znaki) —
   uproszczenia ujawnione dopiero po weryfikacji faktów (R14, uwagi po weryfikacji).

## Poprawki po niezależnej weryfikacji faktów (2026-10-10)

Niezależny agent sprawdził dokumenty serii 10 względem JSON, kodu i git (rdzeń liczb zgodny; 3 błędy, kilka uogólnień).
Poprawiono: prognozę „częściowo trafną” (F1 odtworzona w 1 konfiguracji — zdanie było sprzeczne); CHANGELOG (I1–I9);
„Wniosek serii 10” w `negative_findings.md` (5/16 to o 1 więcej niż najlepsza rodzina serii 7, nie „tyle co”); ślepą plamkę
zapisu (F1/F2 zależą też od klucza); DIPL-15-R (wpływ struktury karty na F15, nie „brak wpływu”); zakresy w „czego nie wolno
wnioskować”; NS10-3 (kierunek F6/F7, krotność, wyjaśnienie przyczynowe oznaczone jako nietestowane); F11 nie była w prognozie;
zasięg K1 ograniczony do 4 sprawdzonych konfiguracji; uwagę R14 o E1; nazwy pieśni Dantego; wiersz K4 w SUMMARY (wynik
bitowy) i nagłówek SUMMARY (bieżący etap report); ujawnienie uproszczeń zapisu karty (pkt 7 ograniczeń) i trzech
szczegółów implementacji (R14, uwagi po weryfikacji); uogólnienia poza siatkę.
