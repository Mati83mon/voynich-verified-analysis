# Błędy implementacji i projektu — seria 12

Publikowane w całości, jak w seriach 8–11. Każdy wpis podaje, co się stało, kiedy (względem wyników) i co zmieniono.

## I1 — scenariusz RR = 2,0 niewykonalny (błąd projektu rejestracji R16 E1)

- **Co:** R16 E1 zarejestrowała scenariusze RR ∈ {1,0; 1,5; 2,0} z μ_B dobranym tak, by odsetek trafień B był równy
  odsetkowi H5a VMS TEST. Ten odsetek wynosi 0,652. Dla RR = 2,0 oczekiwany odsetek A byłby równy 1,30, a to nie jest
  prawdopodobieństwo. Rejestracja nie sprawdziła tego przed zapisaniem.
- **Kiedy wykryty:** pierwszy przebieg etapu `exclusion` (20:51–20:54 UTC) zatrzymał się wyjątkiem
  `ValueError: RR scenario needs a rate above 1`. Log zachowano w `results/series12/log_exclusion_failed_run1.txt`.
  Wyników scenariuszy, które zdążyły się policzyć, nie oglądałem przed zmianą.
- **Zmiana:** odstępstwo D2 w `R16_SERIES12.md` (commit e7d4283) i poprawka kodu (commit 08ba67f). Scenariusz o
  RR · odsetek_B ≥ 1 jest zapisywany jako NIEWYKONALNY (z powodem) i nie wchodzi do statusu rodziny RR. Nie dodano
  scenariusza zastępczego.
- **Skutek:** rodzina RR jest oceniona na RR ∈ {1,0; 1,5} × σ ∈ {0; 0,5}. Fałszywe wykluczenie liczy się tylko przy
  RR = 1,5, więc część decyzyjna reguły E3 jest kompletna. Brakuje informacji o pokryciu przy dużych efektach.
- **Korekta zapisu:** tekst D2 podaje czas „ok. 20:58 UTC”. Faktyczny czas commitu D2 to 20:55:23 UTC (`git log`), a
  ponowny etap `exclusion` wystartował o 20:55:25 UTC. Rejestracji nie poprawiałem (dopisuje się ją tylko na końcu, a
  etap `calibrate` już działał). Korekta jest tutaj.

## I2 — restart kontenera (środowisko, bez wpływu na wyniki)

Etapy są wznawialne dzięki pamięci podręcznej `results/series12/cache/`. Każdy fragment (25 ziaren albo 50 powtórzeń) ma
własny plik JSON z ziarnem wyznaczonym przez etykietę, więc wznowienie daje identyczne liczby. Test zgodności bajtowej
(`tools/reproduce_series12.sh`) przelicza etap `report` z zacommitowanych wyników.

## I3 — dwa błędy generatora raportu wykryte przed commitem wyników (bez wpływu na liczby)

- `tools/make_report_s12.py`, pierwsza wersja: tabela pokrycia odwoływała się do pól `two_sided`/`upper`, których nie ma w
  rekordzie scenariusza NIEWYKONALNY. Skutek: `KeyError` przy pierwszym uruchomieniu. Poprawka: wiersz z powodem
  niewykonalności. Wykryte przed commitem kodu raportu.
- `analysis/s12_status.py`, pierwsza wersja (nie zacommitowana): reguła D1 obniżała etykietę tylko wtedy, gdy przed nią
  wychodziło WYKRYTY. Przy sile kalibracji NIEROZSTRZYGNIĘTA wiersz P4b dostawał „KRYTERIUM SPEŁNIONE, KALIBRACJA
  NIEROZSTRZYGNIĘTA”, choć D1 wymaga NIESKALIBROWANY, gdy którakolwiek rodzina jest NIEZWALIDOWANE. Wykryte przy
  przeglądzie wierszy przed commitem. Poprawione zgodnie z D1.
- `SUMMARY_S12.md` zawierał czas etapu `report` z poprzedniego przebiegu, więc ponowne generowanie nie było bajtowo
  identyczne. Poprawka (commit po raporcie): lista etapów pomija sam `report`. Sprawdzone podwójną regeneracją i pełnym
  odtworzeniem (`results/series12/reproduction_check.json`).

## I4 — ujawnione w trakcie serii 12: podział TRAIN/TEST rozdziela strony jednej karty (projekt serii 1, nie błąd kodu)

Zamrożony podział z serii 1 (ziarno 1912) ma jednostkę „strona folio”. Recto i verso 46 z 99 kart leżą w różnych
częściach (`results/series12/exploratory/leaf_split_leakage.json`, `tools/leaf_split_leakage.py`; policzone eksploracyjnie
po etapie `report` serii 12, w odpowiedzi na pytanie właściciela repozytorium). Podział był udokumentowany od serii 1, ale
jego skutku — wspólnej ręki i tematu karty po obu stronach podziału — nie analizowano. Dotyczy niezależności „TRAIN →
TEST” w P1/P2-sel, H8b, H11, H12/P5. Nie zmieniam tabeli statusów serii 12 (reguły zapisano przed tą informacją).
Sprawdzenie — projekt R17 (`docs/s13_proposal/R17_DRAFT.md`).
