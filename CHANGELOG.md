# CHANGELOG

Format: każdy wpis ma datę UTC i odpowiada commitowi w historii gita.

## [0.1.0] — 2026-09-28 — rejestracja (`87ccba0`)
- Surowe dane: ZL3b, IT2a (`data/raw/`), teksty źródłowe kontroli, kod Naibbe (Greshko, commit f2675ec), parser IVTFF.
- Zamrożony podział foliów TRAIN/TEST (`tools/make_split.py`, ziarno 1912).
- `PRE_REGISTRATIONS.md` R1: hipotezy H0–H12 z progami, zapisane przed napisaniem kodu analiz.

## [0.2.0] — 2026-09-28 — poprawka R2 i korpusy kontrolne (`b9968a3`)
- R2: w H12 wygładzanie M_voc wybierane przez leave-one-out, model M_both, kontrola NULL-SHUF — zapisane przed wynikami.
  Commit o 17:32 UTC (tekst z 12:40 UTC; kilkugodzinna niedostępność powłoki, w tym czasie brak obliczeń).
- `tools/build_controls.py`: LAT-R, LAT-P, ITA-V, NAI-P, NAI-V, NAI-R, NULL-SHUF, BANANA (deterministyczne ziarna).
- Pierwsze wersje modułów statystycznych (`stats.py`, `controls.py`, H1, H3, H4, H5, H8, H10, H11, H12) — napisane,
  nieuruchomione na danych.
- Albertanus z Brescii wyłączony przed analizą (sklejone słowa w źródle).

## [0.3.0] — 2026-09-28 — poprawka R3, kod analiz, testy (`66b9af5`)
- R3: statystyka rozstrzygająca H12 zmieniona na ΔLL(M_both − M_voc) po tym, jak test jednostkowy wykazał, że kryterium
  R1/R2 faworyzuje model przekształceń na danych bez efektu pozycji (+0,27 bita). Zapisane przed wynikami na VMS.
- `run_all.py`, poprawki H11 (sąsiednie kosze częstości) i H12 (projekt R3); 34 testy z wszczepionym efektem,
  „banana” i tasowaniem.
- Bramka: etap TEST wymaga zacommitowanych wyników TRAIN z tym samym SHA-256 rejestracji.

## [0.4.0] — 2026-09-28 — wyniki TRAIN i poprawka R4 (`f82357e`)
- R4 (po TRAIN, przed TEST): przedział H4 z podpróbek 50% foliów bez zwracania (bootstrap ze zwracaniem dawał przedziały
  nieobejmujące estymat punktowych), zaostrzony warunek ważności H4 (LAT-R), nieograniczone sąsiednie kosze częstości
  w losowych słownikach H11. Progi i hipotezy bez zmian.
- Uwaga o proweniencji: końcowe wyniki TRAIN policzono kodem z R4 przed jego commitem; kod i wyniki weszły razem do
  `f82357e` (manifest TRAIN wskazuje poprzedni HEAD `66b9af5`).

## [0.5.0] — 2026-09-28 — wyniki TEST (`61c36cc`)
- `results/test/decisions.json`: pozytywne H1b, H1c, H3, H4, H5b-s, H11, H12a, H12b; negatywne H1a (kontrola BANANA),
  H5a, H5b-d/o/q, H6, H7, H8. H9 i H10 spełnione; H2: żaden wariant Naibbe nie odtwarza H1a–c.

## [0.6.0] — 2026-09-28 — analizy eksploracyjne (`fd791ab`)
- E1: rozkład p kontroli BANANA dla 50 ziaren; E2: H5b-s bez słów sh-; E3: artefakt wygładzania w H8.

## [0.7.0] — 2026-09-28 — H0: skany Beinecke (`fb9ce21` i następny)
- Odczyty 123 wierszy z 4 foliów TEST zacommitowane przed porównaniem; kalibracja czytelnika na foliu TRAIN f108r.
- Porównanie z ZL3b: zgodność 100% / 99,2% / 95,7% dla cech y / galgant / m.

## [1.0.0] — 2026-09-28 — raport
- `results/positive_findings.md`, `results/negative_findings.md`, `results/SUMMARY.md` (generowany przez
  `tools/make_report.py`), README, errata starego repozytorium (`docs/`).

## [1.1.0] — 2026-09-28 — seria 2: dane i rejestracja R5 (`a43f87e`, `3825979`)
- `data/controls/diplomatic/`: 111 rękopisów (HTRomance, CREMMA Medii Aevi, HTRogène, CIHAM Liber — ALTO; ReF — CorA-XML),
  rejestr z sygnaturami, datami, licencjami i powodami wyłączeń; `tools/build_diplomatic.py`, `tools/diplomatic_registry.py`,
  `analysis/diplomatic_text.py` (grafemy, tokenizacja). Rejestracja R5 przed kodem analiz serii 2.

## [1.2.0] — 2026-09-28 — seria 2: kod, testy, poprawka R6 (`dbea108`, `07c29b5`)
- P1-sel/P2-sel (`analysis/s2_markers.py`), przedziały P3 (`s2_position_mi.py`), jednostki analizy (`s2_units.py`),
  H8b (`h8b_backoff_lm.py`), Naibbe-L (`naibbe_l.py`), BANANA-50 (`banana_multi.py`), runner z bramką TRAIN→TEST
  (`run_series2.py`). H12 uogólniony na dowolny alfabet (wyniki serii 1 odtworzone co do bitu); H4 obsługuje akapit
  zaczynający się w środku wiersza. 14 nowych testów (tylko dane syntetyczne). Poprawka R6 przed wynikami.
- Poprawka obliczeniowa: kwantyle przedziału E z wartościami ∞ (przed zapisaniem jakiegokolwiek wyniku).

## [1.3.0] — 2026-09-28 — seria 2: wyniki TRAIN (`530fef9`)
- Wyniki TRAIN (w próbie, tylko raport); w tym samym commicie: `tools/fetch_diplomatic.sh`, `tools/make_report_s2.py`,
  sekcja serii 2 w `DATA_PROVENANCE.md`.

## [1.4.0] — 2026-09-29 — seria 2: wyniki TEST i raport (`2c22cae` i następne)
- `results/series2/test/` (decyzje), E4–E7 (post hoc, `analysis/exploratory_s2.py` + 1 test), `SUMMARY_S2.md`,
  `PER_MANUSCRIPT.md`, `MANUSCRIPTS.md`, sekcje serii 2 w `positive_findings.md` i `negative_findings.md`, README.
- Weryfikacja faktów (niezależny przegląd tylko do odczytu): 15 rozbieżności poprawionych w tekstach; liczby w JSON bez zmian.
- Werdykt R5.4: „mieszane” (REF-LAT), „niewyjątkowe” (REF-ALL); H8b negatywny; Naibbe-L nie odtwarza P4.

## [1.5.0] — 2026-10-03 — seria 3: rejestracja R7 (`20fcd5e`)
- R7.0 ujawnienia (znane wyniki E1/E4/BANANA-50, pochodzenie post hoc, korekta przesłanki: H1a nie przeszedł BANANA,
  nie NULL-SHUF); R7.1 reguła NULL-SHUF-50 (+ BANANA-50) stosowana symetrycznie; R7.2 metryka P4b (różnica Δ, pary
  ≥ 2 glify, linia bazowa z tasowania, warunki ważności V1–V3, reguła odpowiedzi „0 z N”); R7.3 przewidywania.

## [1.6.0] — 2026-10-03 — seria 3: kod i testy (`d5008f8`)
- `analysis/p4b_reset.py`, `analysis/nullshuf50.py`, `analysis/run_series3.py` (bramka TRAIN→TEST, reklasyfikacja,
  R5.4 z P4b, odpowiedź „0 z N”); 7 testów w `tests/test_series3.py` (m.in. kalibracja P4b tam, gdzie permutacja H4
  daje fałszywy wynik).

## [1.7.0] — 2026-10-03 — seria 3: wyniki (`9714cf5`, `6151738`, `1553b85`)
- TRAIN (tylko raport), TEST i decyzje; `tools/make_report_s3.py`, `results/series3/SUMMARY_S3.md`.
- Reklasyfikacja wg R7: H1a i H8b → pozytywne; H4/P4 i H12a → negatywne; P5a pozostaje negatywny (6/50); werdykty
  R5.4 bez zmian. P4b: VMS reset; 3 z 96 rękopisów spełnia kryterium → „0 z N” nie utrzymuje się; P4b nieważny na
  `LAT-DIPL` (V3 9/50).

## [1.8.0] — 2026-10-03 — seria 3: analiza eksploracyjna E8 (`47d9625`, `d0dbfc3`, `3ce4b57` i następny)
- Kod E8 i E8e zacommitowany przed uruchomieniem (post hoc względem TEST). `p4b_reset.py`: opcjonalna linia bazowa
  warstwowa (`shuffle="strat"`), `pair_count_imbalance`, `perm_p`; ścieżka rejestrowana bez zmian (sprawdzone na dwóch
  jednostkach). 2 nowe testy (razem 62).
- Wynik: przyczyna niezaliczonej V3 — nierówna liczba par przy filtrze ≥ 2 glify; P4b-S przechodzi wszystkie sprawdzone
  kalibracje i daje 2 z 96 rękopisów z resetem (Runtingerbuch, Landregister Sorau); „0 po Holmie” w wyniku rejestrowanym było
  artefaktem rozdzielczości (B = 400). Dokumentacja: `positive_findings.md` S3-1–S3-2, `negative_findings.md`
  N17–N19, README.

## [1.9.0] — 2026-10-03 — bramka rejestracji „tylko dopisywanie” (`2359dfc`)
- `analysis/paths.py: registration_intact` — tekst zapisany przy TRAIN musi pozostać bajt w bajt prefiksem
  `PRE_REGISTRATIONS.md`. Poprzednie porównanie skrótu całego pliku blokowało ponowne uruchomienie etapów TEST serii 1
  i 2 po dopisaniu R7. 2 testy (dopisanie dozwolone, edycja i obcięcie wykrywane; skróty wszystkich trzech serii
  zgodne).

## [2.0.0] — 2026-10-03 — seria 4: formuły wierszowe a mechanizm resetu (`025fab6`, `9158b6c`, `630fa24` i następny)
- Rejestracja R8 przed kodem; `analysis/formula_lines.py` (formuły pozycyjne Φ_init/Φ_fin, powtórzenia frazowe R3,
  test podziału par przez granicę formuła/kontynuacja z permutacją etykiet, reguła decyzji),
  `analysis/run_series4.py` (bramka: R8 obecna, kod zacommitowany; kontrole NC-D — kopie tasowane w wierszu — i NC-S —
  podział po parzystości), `tools/make_report_s4.py`; 6 testów (razem 70).
- Wynik: Runtingerbuch i Landregister Sorau mają najwyższy odsetek formuł w zbiorze, ale formuła nie wyjaśnia resetu
  (BRAK MECHANIZMU FORMUŁOWEGO we wszystkich jednostkach decyzyjnych, TEST i TRAIN); VMS jako całość i zielnik A bez
  formuł, receptury i balneologia z niewielkim ich odsetkiem, powtarzanych fraz brak; reset w zielniku A, recepturach
  i balneologii.
- Poprawki po niezależnej weryfikacji faktów (13 pozycji w tekstach; liczby w JSON bez zmian); `SUMMARY_S4.md` podaje
  teraz NC-S dla wszystkich rękopisów.

## [2.1.0] — 2026-10-03 — seria 5: powtarzane zwroty w wierszu a reset (`eba8523`, `5bb44e9`, `5b84596` i następne)
- Rejestracja R9 przed kodem; `analysis/collocations.py` (zbiory zwrotów C1/C2 z progiem częstości R3, maski usunięcia,
  P4b-S na pozostałych pozycjach — wariant „przed” odtwarza E8b (warunek przerwania sprawdza Δ i reset; pełne
  porównanie pól w weryfikacji: zero różnic), kontrole NC-R i NC-F, reguły decyzji
  i odpowiedzi), `analysis/run_series5.py` (bramka: commit rejestracji jest przodkiem commitu kodu, tekst rejestracji
  nietknięty, kod zacommitowany), `tools/make_report_s5.py`; 7 testów (razem 77).
- Wynik: odpowiedź R9.4 NIEPOTWIERDZONA (TEST i TRAIN) — usunięcie zwrotów obniża zależność w wierszu rejestrów
  o 16–26% (TEST, przy ≥ 1% usuniętych par), ale reset zostaje; VMS nie ma zwrotów o tej częstości (NIEINFORMATYWNY).
  Poprawki po niezależnej weryfikacji faktów (16 pozycji w tekstach, liczby bez zmian). Ujawniona wada reguły
  swoistości (warunek na ρ przy adj_a ≤ 0).

## [2.2.0] — 2026-10-03 — seria 6: alografia pozycyjna jako kontrola P5 (`dc4f18e`, `5e152b3`, `b80d84a` i następne)
- Dane `data/controls/allograph/` (BiblIA — 94 rękopisy hebrajskie, CC BY-NC-SA 4.0; RASAM — 18 arabskich, Apache-2.0;
  ArabicShaping 15.1) z `tools/build_allograph.py` i `tools/fetch_allograph.sh`; rejestracja R10 w tym samym commicie,
  przed commitem kodu analiz.
- `analysis/allograph_text.py` (warianty HEB-AL / HEB-L / HEB-0 / ARA-AL / ARA-0, formy pozycyjne z typów łączenia),
  `analysis/run_series6.py` (P5 z kontrolami NULL-SHUF-50 i BANANA-50, kontrola pozytywna z wszczepem, rękopisy,
  bramka chronologii git), `tools/make_report_s6.py`; 7 testów (razem 84).
- Wynik: Q1 = NIE (alografia słowna nie wytwarza P5; kontrola pozytywna zaliczona w obu pismach); ARA P5a — mały efekt
  niealograficzny; kontrole P5 na tych korpusach często niezaliczone (P5a w hebrajskim, BANANA-50 dla P5b we wszystkich
  wariantach); wypełniacze i znaki BiblIA P5b 0,104, BANANA-50 niezaliczona (Q2: nie). Poprawki po niezależnej
  weryfikacji faktów (16 pozycji w tekstach; liczby bez zmian).

## [3.0.0] — 2026-10-03 — seria 7: metody AI i kryptoanalizy (rejestracja R11, `R10_AI_DECIPHERMENT.md`; `48fab9e`, `cd25481` i następne)
- Zadanie A: `methods/REVIEW.md` — źródłowy przegląd metod i wybór dwóch do implementacji; `illustration_analysis/COLLECTIONS.md`
  — inwentarz kolekcji ze statusem dostępności. Rejestracja R11 przed jakimkolwiek kodem; odsyłacz w `PRE_REGISTRATIONS.md`.
- Nowe katalogi: `methods/` (HMM klas słów z jądrem forward–backward w numbie, model języka Kneser–Neya, solver
  z wyżarzaniem V1/V2/V3, generatory D0–D7, cechy F1–F16 i reguła PPC), `controls/` (normalizacja LAT/ITA/DEU/HEB/ARA,
  BANANA-V, MONO-LAT, NAI-L, pseudo-sekcje), `calibration/` (szyfry K1–K4, protokół i kryteria C1–C6),
  `illustration_analysis/` (moduł obrazów: pule IIIF/Wellcome, DINOv2-small, kalibracja retrieval, poziomy 1–3),
  `negative_results/`. `analysis/run_series7.py` (bramka chronologii git, cache przebiegów), `tools/make_report_s7.py`,
  `tools/reproduce_series7.sh`, `methods/exploratory_s7.py` (ES7-1, post hoc). 51 testów (razem 135).
- Odchylenia D1–D9 zapisane przed policzeniem jakiejkolwiek statystyki, której dotyczą (m.in. D2: S = 18 < każdy alfabet → D3/D4/D7 z liczbą
  symboli kalibracji; D8: statystyka poziomu 1 zmieniona po teście syntetycznym wykazującym brak mocy zarejestrowanej).
- Wyniki: kalibracja solvera zaliczona dla 11 z 15 par; na VMS 0/22 konfiguracji „solve-like”; HMM wykrywa klasy,
  pozycję w wierszu i rękę, ale klasy są niestabilne, a „zależność sąsiednia” to współwystępowanie (NULL-SHUF-10 10/10);
  PPC nierozstrzygnięte (najlepiej 4/16 cech); ilustracje: poziom 2 zablokowany, poziom 1 = układ strony. Wniosek
  R11: **„Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”**.
- Błędy implementacji (opisane w `negative_results/IMPLEMENTATION_ERRORS_S7.md`): E1 — tytuły Wellcome w NFD (naprawione
  przed jakąkolwiek statystyką E); E2 — manifest etapu `calibrate` zapisał HEAD z końca etapu (bez wpływu na liczby;
  runner zapisuje teraz `head_at_start`). Test DINOv2 korzysta z rewizji zapisanej przez przebieg E.
- Poprawki po niezależnej weryfikacji faktów: E3 — kryterium (b) kalibracji odsprzężone od (a) (`calibration.json`
  przeliczony z zapisanych przebiegów; decyzje bez zmian); E4 — VMS-H ma 119 ze 129 stron sekcji H (ujawnione); E5 — D0
  losuje glify z bloku (ujawnione); E6 — `--all` obejmuje etapy tekstowe, pełne odtworzenie `tools/reproduce_series7.sh`;
  E7 — kosmetyczne. Raport: HEAD na starcie etapów, rozmiary kontrol B, konkretny powód blokady poziomu 2; teksty
  wniosków zawężone (m.in. „nie znaleziony” zamiast „wykluczony”, pula EUR-MS jako jedyna pula stron rękopisów,
  niebotaniczne podpisy w puli CHN). Uwagi po obliczeniach (erratum §8, chronologia ES7-1) dopisane do R10.

## [4.0.0] — 2026-10-04 — seria 8: dekoder szyfru rozwlekłego i criby z wnętrza manuskryptu (rejestracja R12, `R12_VERBOSE_CRIB.md`; `3ff24b2`, `13b8955` i następne)
- Przegląd S8-A (przypadki „Astra” 2026, Naibbe, dekodowanie szyfrów homofonicznych, MDL) i inwentarz cribów VMS
  (strony zodiaku, dopiski miesięcy, „key-like sequences”, f57v, f116v) — inspekcja bez statystyk. Prototyp S8-B na danych
  nierejestrowanych (`docs/s8_prototypes/`, ujawniony w R12 §0). Rejestracja R12 przed kodem produkcyjnym; odsyłacz
  w `PRE_REGISTRATIONS.md`.
- Nowy kod: `calibration/verbose_ciphers.py` (Naibbe K4 z prawdą tokenów, uogólniony K5 z losowymi tablicami),
  `methods/verbose_decoder.py` (segmentacja MDL ≤ 2 morfy, kara KL, siatka 16 wyżarzań + 2 × parallel tempering w numbie,
  ponowna segmentacja z modelem języka, CER, zgodność odszyfrowań), `calibration/protocol_s8.py` (kalibracja, 68 przebiegów
  zerowych, V1–V5), `cribs/` (strony zodiaku, listy cribów, H-K1, H-K2 z dokładną maksymalną kliką, H-K3, inwentarz, mapa
  „Astra”), `analysis/run_series8.py` (bramka, cache), `tools/make_report_s8.py`, `tools/reproduce_series8.sh`,
  `methods/exploratory_s8.py` (ES8-1, post hoc). 21 testów (razem 156).
- Odchylenia D1–D8 przed obliczeniami (m.in. D1: 999 derangementów w kalibracji H-K2; D2: ujawniony test dymny), D9
  (równoważne, szybsze przeszukiwanie H-K2) przed wynikami H-K2 na VMS.
- Wyniki: kalibracja dekodera zaliczona dla łaciny, włoskiego, arabskiego (CER 0,014–0,080), niezaliczona dla niemieckiego
  (0/10) i hebrajskiego (3/5, brak separacji); na VMS G_TEST < 0 w 30/30 przebiegach (V1: 0/3); H-K1 odrzucona (S1 0,188 /
  0,156); H-K2 0/20 (kalibracja 10/10 list); H-K3 i V5 nieliczone. Wniosek R12: **„Metoda wykrywa strukturę/statystykę,
  ale nie daje odczytu”**.
- Zdarzenia (`negative_results/IMPLEMENTATION_ERRORS_S8.md`): I1 — kalibracja przerwana limitem sesji i wznowiona z cache
  (bez wpływu na liczby; sprawdzone przeliczeniem jednego przebiegu); I2 — wolne przeszukiwanie H-K2 (D9); I5 — sprostowanie
  opisu liczby tokenów TRAIN w R12 §1.

## [5.0.0] — 2026-10-05 — seria 9: audyt modeli języka i ocena planów (rejestracja R13, `R13_SERIES9.md`; `56890bd` i następne)
- Faza 0: `PLAN_S9.md` — ocena 7 planów (hipoteza, kalibracja, kontrola dodatnia, koszt, prognoza); wybrane 1, 5, 3;
  odrzucone 2, 4, 6, 7 z uzasadnieniem. Rejestracja R13 przed kodem i obliczeniami; odchylenia D1 (liczności materiału),
  D2 (implementacja planów), D3 (H11 nieobliczalna na podziale po składkach, przed obejrzeniem wyników TEST planu 5).
- Faza 0.5 (`methods/lm_audit.py`, `calibration/protocol_s9.py`): modele LAT-D, LAT-DM, ITA-D, DEU-0-15 z istniejących
  korpusów; entropia krzyżowa, G prawdy, odzysk VD na odłożonych rękopisach; pełna kalibracja R12 i VMS dla nowych modeli
  łaciny. LAT-D zalicza (τ = 0,275), LAT-DM nie; VMS z LAT-D: V1 nie (10/10 G_TEST < 0).
- Plan 1 (`methods/periodicity.py`, `calibration/protocol_s9_p1.py`): IC kolumn, warianty C/W, jednostki U1/U2; kalibracja
  niezaliczona — niezastosowany do VMS. Plan 5 (`methods/quire_split.py`, `data/split/quire_split.json`): potok serii 1 na
  podziale po składkach; replikacja 4/6 hipotez w centrum. Plan 3a (`methods/unit_inventories.py`): bramka zamknięta.
- `analysis/run_series9.py` (etapy audit, p1_cal, p1_vms, quire_train, quire_test, units_3a, report; bramki commitów),
  `tools/make_report_s9.py`, `tools/reproduce_series9.sh`; 44 nowe testy (razem 200).
- Dokumentacja: `results/series9/CONCLUSIONS_S9.md` (z sekcją zależności wniosków serii 7–8 od modelu języka),
  `negative_results/NEGATIVE_RESULTS_S9.md` (NS9-1…NS9-11), `negative_results/IMPLEMENTATION_ERRORS_S9.md` (I1–I10),
  findings S9-1, S9-2, N46–N52. Wniosek R13: **„Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”**.

## [6.0.0] — 2026-10-10 — seria 10: generator szyfru dyplomatycznego XV w. DIPL-15 (rejestracja R14, `R14_SERIES10.md`; `fa6072d` i następne)
- Transkrypcja struktury karty klucza „Cum Nicodemo Tranchedino de Pontremulo” (ÖNB Cod. 2398, skan 17) ze zrzutu ekranu:
  `docs/s10_key_card/KEY_CARD_TRANSCRIPTION.md`, `data/key_card/tranchedino_nicodemo.json` (odczyt roboczy, do weryfikacji
  paleografa). Rejestracja R14 przed kodem; odchylenia D1 (implementacja, przed obliczeniami), D2 (tolerancja K4, po wyniku
  K4, przed K1–K3).
- `methods/dipl15.py` (warstwy A–F karty, siatka 24 wariantów, zapis jednostkami VMS, kontrola DIPL-15-R),
  `analysis/run_series10.py` (etapy calibrate, vms, report; bramka; cache każdej próbki; stałe ziarno haszowania),
  `tools/make_report_s10.py`, `tools/reproduce_series10.sh`; 14 testów (razem 214).
- Wyniki: kalibracja procedury zaliczona (K1 13–16/16, K2 ≤ 8, K3 ≤ 7, K4 w tolerancji); VMS: najlepsza konfiguracja 5/16
  cech (LAT), ITA ≤ 3/16, rodziny serii 7 ≤ 4/16; bramka Fazy 2 zamknięta. Wniosek R14: **„Metoda wykrywa
  strukturę/statystykę, ale nie daje odczytu”**.
- Dokumentacja: `results/series10/CONCLUSIONS_S10.md`, `negative_results/NEGATIVE_RESULTS_S10.md` (NS10-1…NS10-8),
  `negative_results/IMPLEMENTATION_ERRORS_S10.md` (I1–I9), `results/series10/reproduction_check.json`, findings S10-1,
  N53–N56; poprawki po niezależnej weryfikacji faktów (CONCLUSIONS_S10, ostatnia sekcja).

## [7.0.0] — 2026-12-07 — seria 11: korekta metodologiczna po przeglądzie zewnętrznym (`1fa7740` → następne)
- Rejestracja R15 (`R15_SERIES11.md`) z tekstem przeglądu (`docs/s11_review/PERPLEXITY_REVIEW_2026-12-07.md`) przed kodem;
  odstępstwo D1 (nakładanie się kategorii statusu kalibracji) przed obliczeniami.
- Kod: `analysis/s11_p4b.py` (repliki P4b/P4b-S z zachowaniem replik podpróbek, 5 metod przedziałów),
  `analysis/s11_coverage.py` (generator o znanej zależności, pokrycie, reguła wyboru), `analysis/s11_h12.py` (H12 z
  zagnieżdżonym LOO, szybkie i bitowo identyczne sumy podstawień, kontrast parowany), `analysis/s11_h5.py`,
  `analysis/s11_calibration.py`, `analysis/s11_status.py`, `analysis/run_series11.py`, `tools/make_report_s11.py`,
  `tools/reproduce_series11.sh`; 22 testy (razem 236).
- Wyniki: przedział Q niedopuszczalny (pokrycie 0,926), wybrany N; reset VMS utrzymany, decyzji „reset” 73 → 70;
  kontrole H4/P4 i H12a/P5a liberalne na 1000 ziarnach; H5–H7 odporne (6 testów: efekt o wielkości progu wykluczony);
  etykiety serii 4–6 rozdzielone; tabela statusów serii 1–10 (67 wierszy) i erraty terminologiczne. Wniosek R15: 2.
- Dokumentacja: `results/series11/CONCLUSIONS_S11.md`, `docs/s11_review/REVIEW_RESPONSE.md`,
  `negative_results/NEGATIVE_RESULTS_S11.md`, `negative_results/IMPLEMENTATION_ERRORS_S11.md` (I1–I4),
  `results/series11/reproduction_check.json`; dopiski w README, RESEARCH_LOG i CONCLUSIONS_S7–S10.

## [8.0.0] — 2026-12-08 — seria 12: domknięcie warstwy wnioskowania po drugim przeglądzie (`5275bd2` → następne)
- Rejestracja R16 (`R16_SERIES12.md`) z tekstem drugiego przeglądu (`docs/s12_review/PERPLEXITY_REVIEW2_2026-12-07.md`)
  przed kodem. Odstępstwa: D1 (bramkowanie etykiet resetu statusem walidacji N i kalibracji C; przed walidacją), D2
  (scenariusz RR = 2,0 niewykonalny; przed wynikami `exclusion`).
- Kod: `analysis/s12_core.py` (dwie osie kalibracji, siła wnioskowania, kryterium C), `analysis/s12_generators.py` (HET,
  MASK), `analysis/s12_validate.py` (strojenie scenariuszy granicznych, walidacja N na nowych ziarnach, błąd MC,
  wrażliwość na prawdę), `analysis/s12_exclusion.py` (pokrycie RR i ΔLL), `analysis/s12_cv_h12.py` (pełne blokowe CV),
  `analysis/s12_calibration.py` (budżet produkcyjny, kalibracja kontrastu D, p randomizacyjne), `analysis/s12_status.py`,
  `analysis/run_series12.py`, `tools/make_report_s12.py`, `tools/reproduce_series12.sh`; 9 testów (razem 246).
- Wyniki: N — HOM częściowo zwalidowane, HET i MASK niezwalidowane; kryterium C nieskalibrowane; reset VMS →
  NIESKALIBROWANY; „0 z N” z C: 2 z 96; budżet produkcyjny: H1a, H8b → nierozstrzygnięta, H1c, H3/P3, P2-sel →
  zwalidowana; P5a nieskalibrowany po pełnym CV; RR zwalidowane, ΔLL częściowo; kontrast D: HEB nieskalibrowany, ARA
  niewykryty; seria 4 → „NIE SPEŁNIONO WARUNKU WSTĘPNEGO”; tabela statusów S12 (67 wierszy, kolumny „kryterium” i
  „siła”, 7 różnych analiz z siłą zwalidowaną). Wniosek R16: 2.
- Eksploracyjnie po raporcie: `tools/leaf_split_leakage.py` — recto i verso 46 z 99 kart w różnych częściach podziału.
- Dokumentacja: `results/series12/CONCLUSIONS_S12.md`, `docs/s12_review/REVIEW_RESPONSE.md`,
  `negative_results/NEGATIVE_RESULTS_S12.md`, `negative_results/IMPLEMENTATION_ERRORS_S12.md` (I1–I4), projekt serii 13
  `docs/s13_proposal/R17_DRAFT.md` (nie jest rejestracją).

## [9.0.0] — 2026-12-09 — seria 13: podział bez przecieku, kolejność bifoliów, domknięcie serii 12 (`7ac59d6` → następne)
- Rejestracja R17 (`R17_SERIES13.md`) z trzecim przeglądem (`docs/s13_review/PERPLEXITY_REVIEW3_2026-12-08.md`) i
  kolejnościami Layfielda i Davis jako danymi z hashem (`data/codicology/layfield_davis_2026.json`) przed kodem.
- Kod: `analysis/s13_codicology.py` (karty, bifolia, ręce z ZL3b; podziały warstwowe, fałdy, ręka wyłączona),
  `analysis/s13_tests.py` (11 testów z budżetami produkcyjnymi, kalibracja na podziale, badanie przecieku, 5000 ziaren,
  H4), `analysis/s13_order.py` (Z_gap z pełną optymalizacją w każdej replice, zera N1–N3, kolacja syntetyczna),
  `analysis/s13_het.py` (warianty HET-F/L/P), `analysis/s13_status.py`, `analysis/run_series13.py`,
  `tools/make_report_s13.py`, `tools/reproduce_series13.sh`; podziały `data/split/bifolium_split.json`,
  `data/split/leaf_split.json`; 10 testów (razem 256).
- Wyniki: podział bifoliów — 11/11 testów z kryterium, 7 ZWALIDOWANA (4/5 zjawisk); kolejność bifoliów M i T —
  NIEROZSTRZYGNIĘTE (moc 0,06/0,08); HET-P i HET-F psują N, HET-L nie; 5000 ziaren — wszystkie testy krawędzi i pozycji
  ZWALIDOWANA, H4 i P5a NIEWYSTARCZAJĄCA; rodzina RR częściowo zwalidowana. Wniosek R17: 2.
- Dokumentacja: `results/series13/CONCLUSIONS_S13.md`, `docs/s13_review/REVIEW_RESPONSE.md`,
  `negative_results/NEGATIVE_RESULTS_S13.md`, `negative_results/IMPLEMENTATION_ERRORS_S13.md` (I1–I6).

## [10.0.0] — 2026-12-11 — seria 14: rysunek rośliny a tekst strony (`0e55995` → następne)
- Projekt `docs/s14_proposal/R18_DRAFT.md` i rejestracja R18 (`R18_SERIES14.md`) z hashami wektorów obrazu serii 7
  przed kodem.
- Kod: `analysis/s14_imagetext.py` (strony zielnika, pary dozwolone, T1/T2/T3, S-A/S-B, permutacja w warstwach, Holm,
  korelacja częściowa, kontrole K1/K2/K3), `analysis/run_series14.py` (etapy check, calibrate, k2ext, vms, report),
  `tools/make_report_s14.py`, `tools/reproduce_series14.sh`, `tests/test_series14.py` (7 testów; razem 263).
- Odstępstwo D1 (po kalibracji, przed VMS): K2 na 200 ziarnach nie rozdziela tolerancji 2α; decyzja uzupełniająca z K2 na
  1000 ziarnach.
- Wyniki: K1 ZWALIDOWANA; K2 200 ziaren NIEROZSTRZYGNIĘTA, 1000 ziaren ZWALIDOWANA; K3 moc 0,948–1,000. VMS: S-A 0,0758
  (p_Holm 0,0435), S-B 0,5802 (p_Holm 0,0102). Decyzja główna NIEROZSTRZYGNIĘTE, uzupełniająca wg D1 NIEWYKRYTY.
  Wniosek: 2.
- Dokumentacja: `results/series14/CONCLUSIONS_S14.md`, `negative_results/NEGATIVE_RESULTS_S14.md`,
  `negative_results/IMPLEMENTATION_ERRORS_S14.md` (I1–I5); odtworzenie `results/series14/reproduction_check.json`.

## [11.0.0] — 2026-12-18 — seria 15: rysunek rośliny bez pisma a tekst strony (`ae01bbf` → następne)
- Odpowiedź na przegląd Perplexity projektu R18 i erraty serii 14 (`docs/s14_review/`, `tools/s14_crop_check.py`,
  ES14-1: „wycinek rośliny” = cała strona w 118/119 stron; I6, NS14-7).
- Rejestracja R19 (`R19_SERIES15.md`) przed kodem; projekt turnieju mechanizmów przeniesiony do `docs/s16_proposal/`.
- Kod: `illustration_analysis/s15_mask.py` (maska rośliny, IMG-P, IMG-B), `analysis/s15_imagetext.py` (bloki, zera
  N-CS/N-Q/N-S14, T2p, K1 w blokach, K-SS, warianty K3), `analysis/run_series15.py` (etapy images, qc, vcheck, vreveal,
  check, calibrate, vms, report), `tools/make_report_s15.py`, `tools/reproduce_series15.sh`, `tests/test_series15.py`
  (9 testów; razem 272), `tools/s15_es1.py` (ES15-1, post hoc).
- Dane z ocen: `data/s15_qc/qc_labels.json`, `data/s15_vcheck/ratings.json`, `data/s15_vcheck/key.json`.
- Wyniki: 3 strony wyłączone; V-CHECK 32/40; K1 i K-SS ZWALIDOWANA, K2 S-A NIEWYSTARCZAJĄCA (20/1000); moc K3 EXACT2
  0,951, pozostałe ≤ 0,003; VMS S-A −0,0153 (p 0,638), S-B 0,4846 (p 0,634). Decyzja NIEROZSTRZYGNIĘTE. Wniosek: 2.
- Dokumentacja: `results/series15/CONCLUSIONS_S15.md`, `negative_results/NEGATIVE_RESULTS_S15.md`,
  `negative_results/IMPLEMENTATION_ERRORS_S15.md` (I1–I6).

## [12.0.0] — 2026-12-18 — seria 16: turniej historycznych mechanizmów zapisu (`dcf5954` → następne)
- Przegląd własny projektu przed rejestracją (`docs/s16_proposal/SELF_REVIEW.md`, P1–P13) i rejestracja R20
  (`R20_SERIES16.md`); odstępstwa D1 (sylabizacja *qu*, przed kodem) i D2 (limit długości tokenu w M7, w trakcie replik).
- Kod: `methods/s16_mechanisms.py` (11 rodzin, 326 konfiguracji, fabryka kodów, warstwa wiersza, pary C1, mechanizmy C2),
  `analysis/s16_tournament.py` (wybór na TRAIN, gęstość Ledoita–Wolfa, adekwatność, reguła zwycięzcy),
  `analysis/run_series16.py`, `tools/make_report_s16.py`, `tools/reproduce_series16.sh`, `tools/s16_es1.py` (ES16-1,
  post hoc), `tests/test_series16.py` (8 testów; razem 280).
- Wyniki: kalibracja niezaliczona (H: C1 56/110, C2 7/100; W: 42/110, 2/100); VMS: najwyższa gęstość R1 (adekwatność
  6/14), najlepsza adekwatność 9/14. Decyzja NIEROZSTRZYGNIĘTE. Wniosek: 2.
- Dokumentacja: `results/series16/CONCLUSIONS_S16.md`, `negative_results/NEGATIVE_RESULTS_S16.md`,
  `negative_results/IMPLEMENTATION_ERRORS_S16.md` (I1–I6).

## [13.0.0] — 2026-12-19 — seria 17: turniej z pulami tekstów jawnych (`bc67d84` → następne)
- Przegląd własny (S1–S10) i pilot bez VMS (`docs/s17_proposal/`); rejestracja R21 (`R21_SERIES17.md`); odstępstwo D1
  (budżet słów Naibbe, w trakcie replik).
- Kod: `methods/s17_plaintext.py` (pule dokumentów, grupy kopii, podział REP/TGT), `methods/s17_features.py` (F17),
  `analysis/s17_tournament.py`, `analysis/run_series17.py`, `tools/make_report_s17.py`, `tools/reproduce_series17.sh`,
  `tools/s17_es1.py` (ES17-1, post hoc), `tests/test_series17.py` (10 testów; razem 290); w modułach serii 16 jawne źródła tekstu i profile
  jako atrybuty klasy (wyniki serii 16 bez zmian).
- Wyniki: H17 — C1 89/110, C2 6/100, NIEROZSTRZYGNIĘTE; W17 — C1 86/110, C2 3/100, **ŻADNA Z BADANYCH RODZIN**
  (najlepsza adekwatność VMS 6/11). Wniosek: 2.
- Dokumentacja: `results/series17/CONCLUSIONS_S17.md`, `negative_results/NEGATIVE_RESULTS_S17.md`,
  `negative_results/IMPLEMENTATION_ERRORS_S17.md` (I1–I5).

## [14.0.0] — 2026-12-20 — seria 18: rodziny złożone i lokalnego podobieństwa (`9fec0f1` → następne)
- Przegląd własny (S1–S13) i pilot bez VMS w dwóch przebiegach (`docs/s18_proposal/`); rejestracja R22
  (`R22_SERIES18.md`); bez odstępstw.
- Kod: `methods/s18_mechanisms.py` (X1, X2, S1, S2, S3; C2 AUTO i TRANSH; stare rodziny delegowane bez zmian),
  `methods/s18_features.py` (F18 = lag2), `analysis/s18_tournament.py`, `analysis/run_series18.py`,
  `tools/make_report_s18.py`, `tools/reproduce_series18.sh`, `tools/s18_es1.py`, `tools/s18_es2.py` (post hoc),
  `tools/s18_check_conclusions.py` (sprawdzenie twierdzeń wniosków), `tests/test_series18.py` (12 testów; razem 302).
- Wyniki: H18 — C1 119/160, C2 11/150; W18 — C1 107/160, 10 błędnych, C2 6/150; obie NIEROZSTRZYGNIĘTE. Na VMS żadna
  rodzina adekwatna. Wniosek: 2.
- Dokumentacja: `results/series18/CONCLUSIONS_S18.md`, `negative_results/NEGATIVE_RESULTS_S18.md`,
  `negative_results/IMPLEMENTATION_ERRORS_S18.md` (I1–I6).

## [15.0.0] — 2026-12-22 — seria 19: powtórka turnieju 11 rodzin z F18 (`1f030c4` → następne)
- Przegląd własny (S1–S9, `docs/s19_proposal/`); rejestracja R23 (`R23_SERIES19.md`); odstępstwo D1 (ES19-1 zapisuje
  różnice cech VMS między seriami zamiast przerywać).
- Kod: `analysis/run_series19.py`, `tools/make_report_s19.py`, `tools/reproduce_series19.sh`, `tools/s19_es1.py`
  (zarejestrowany opis), `tools/s19_check_conclusions.py`, `tests/test_series19.py` (4 testy; razem 306).
- Wyniki: W18 — C1 84/110, 5 błędnych, C2 6/150, **ŻADNA Z BADANYCH RODZIN**; H18 — C1 82/110, 6 błędnych, C2 0/150,
  NIEROZSTRZYGNIĘTE. Wniosek: 2.
- Dokumentacja: `results/series19/CONCLUSIONS_S19.md`, `negative_results/NEGATIVE_RESULTS_S19.md`,
  `negative_results/IMPLEMENTATION_ERRORS_S19.md` (I1–I3).

## [16.0.0] — 2026-12-23 — seria 20: turniej 11 rodzin z F19 (`c7f8a5a` → następne)
- Przegląd własny (S1–S9) i pilot bez VMS (`docs/s20_proposal/`); rejestracja R24 (`R24_SERIES20.md`); bez odstępstw.
- Kod: `methods/s20_features.py` (F19 = edgemid), `analysis/s20_tournament.py` (20 replik TRAIN), liczba replik jako
  atrybut klasy w `analysis/s16_tournament.py` (wyniki serii 16–19 bez zmian), `analysis/run_series20.py`,
  `tools/make_report_s20.py`, `tools/reproduce_series20.sh`, `tools/s20_es1.py`, `tools/s20_check_conclusions.py`,
  `tests/test_series20.py` (5 testów; razem 311).
- Wyniki: H20 — C1 92/110, 1 błędny, C2 1/150, **ŻADNA Z BADANYCH RODZIN**; W20 — C1 91/110, 1 błędny, C2 0/150,
  **ŻADNA Z BADANYCH RODZIN**. Wniosek: 2.

## [16.1.0] — 2026-12-23 — seria 21 zamknięta na etapie pilotu
- `methods/s21_mechanisms.py` (S4 NULLCIT-L, S5 VARSIM-H), `docs/s21_proposal/pilot.py` (mini-kalibracja nowych rodzin,
  reguła zapisana przed uruchomieniem), `pilot.json`, `PILOT_OUTCOME.md`; repliki 44 konfiguracji w
  `results/series21/cache/`.
- Obie rodziny nie przeszły reguły pilotu; bez rejestracji R25 i bez decyzji.
- `tools/s21_explore.py` → `results/series21/explore_f16.json` (eksploracja, nie rejestrowana).
- Dokumentacja: `negative_results/NEGATIVE_RESULTS_S21.md`, `negative_results/IMPLEMENTATION_ERRORS_S21.md`.

## [16.2.0] — 2026-12-23 — seria 22 zamknięta na etapie pilotu; podsumowanie serii 16–22
- `methods/s22_mechanisms.py` (P1 POSFORM, 72 konfiguracje), `tests/test_series22.py` (5 testów; razem 316),
  `docs/s22_proposal/pilot.py` (mini-kalibracja, reguła jak w serii 21), `pilot.json`, `PILOT_OUTCOME.md`; repliki P1 w
  `results/series22/cache/`.
- P1 nie przeszła reguły pilotu (W20: 2/5 własnych celów); bez rejestracji i bez decyzji.
- `tools/s22_explore.py` → `results/series22/explore_p1.json` (eksploracja, nie rejestrowana).
- `tools/make_summary_s16_s22.py` → `docs/SUMMARY_S16_S22.md` (podsumowanie serii 16–22, liczby z plików wynikowych).

## [17.0.0] — 2026-12-23 — serie 23–25 i podsumowanie angielskie
- Seria 23: rejestracja R27, `methods/s23_models.py`, `analysis/run_series23.py`, `tests/test_series23.py`,
  `tools/s23_check_conclusions.py`, `tools/reproduce_series23.sh`; wyniki w `results/series23/`.
- Seria 24: dane `data/controls/ud24/` (`tools/build_ud24.py`, Universal Dependencies), rejestracja R28,
  `methods/s24_languages.py`, `analysis/run_series24.py`, `tools/make_report_s24.py`, `tools/s24_es1.py`,
  `tools/s24_check_conclusions.py`, `tools/reproduce_series24.sh`, `tests/test_series24.py`; wyniki w `results/series24/`.
- Seria 25: `tools/s25_feasibility.py`, `results/series25/feasibility.json`, `docs/s25_proposal/FEASIBILITY.md`.
- `tools/make_summary_en.py` → `docs/SUMMARY_EN.md`.

## [18.0.0] — 2026-12-25 — seria 26: rejestracja, narzędzie do oznaczania, przebieg na sucho
- Rejestracja `R29_SERIES26.md` (odstępstwa D1, D2 przed oznaczeniami), `docs/s26_proposal/` (przegląd własny, pilot,
  instrukcja oznaczania).
- `methods/s26_glyphs.py` (instancje, próbkowanie, projekt zadań o SHA-256 z rejestracji), `methods/s26_shapes.py`
  (maska, cechy, AUC, permutacje, Holm), `methods/s26_annot.py` (walidacja pliku z oznaczeniami).
- `tools/s26_annotator.html`, `tools/s26_build_annotator.py`, `tools/s26_fetch_scans.py`, `tools/s26_tool_check.py`,
  `tools/make_report_s26.py`; `analysis/run_series26.py` (etapy design, dryrun, analyse, report);
  `tests/test_series26.py`.
- Wyniki przed danymi: `results/series26/design.json`, `design_summary.json`, `dryrun.json`, `tool_check.json`,
  `tool_build.json`. `negative_results/IMPLEMENTATION_ERRORS_S26.md`.

## [19.0.0] — 2026-12-25 — seria 27: atlas pism (wynik nierozstrzygnięty, narzędzie)
- Dane: `data/s27/pool.json` (`tools/s27_build_pool.py`, `methods/s27_glyphs.py`), wpis w `DATA_PROVENANCE.md`.
- Rejestracja `R30_SERIES27.md`, `docs/s27_proposal/` (przegląd własny, pilot, montaż).
- `methods/s27_embed.py`, `methods/s27_synth.py`, `analysis/run_series27.py`, `tools/make_report_s27.py`,
  `tools/s27_check_conclusions.py`, `tools/reproduce_series27.sh`, `tests/test_series27.py`; wyniki w
  `results/series27/` (kalibracja niespełniona, decyzja NIEROZSTRZYGNIĘTE (narzędzie)).
- `negative_results/NEGATIVE_RESULTS_S27.md`, `IMPLEMENTATION_ERRORS_S27.md`.

