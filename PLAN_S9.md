# PLAN_S9 — Faza 0: ocena planów serii 9 (przed jakimkolwiek kodem i obliczeniem serii 9)

Kontekst: seria 8 (R12) zakończona wnioskiem 2. Najważniejsze luki z serii 7–8 (CONCLUSIONS_S8 „czego nie sprawdzono”,
NS8-2, N38, N45): (i) moc dekodera tylko dla tablic rzędu Naibbe/K5 (VMS wymaga ≈ 1450–1510 morfów), (ii) Naibbe z
regułami krawędzi (NAI-L) nieodzyskany, (iii) DEU i HEB nietestowane, (iv) model łaciny = Pliniusz NH XVI (druk
klasyczny, 52 641 liter), (v) szyfry polialfabetyczne nigdy nie testowane, (vi) podział TRAIN/TEST tylko po foliach.
Środowisko: 2 rdzenie, 7 GB RAM, bez GPU; limit tygodniowy użytkownika ≈ 25% — praca w punktach kontrolnych (każdy etap:
commit + cache + raport cząstkowy), bez cichego okrajania.

Koszty CPU szacuję z serii 8: jeden przebieg dekodera VD ≈ 171 s (mediana; `results/series8/calibration.json`).

## Faza 0.5 (obowiązkowa, poza limitem planów): audyt domeny modeli języka

Szczegóły i reguły: R13 §A. Koszt ≈ 90 przebiegów VD ≈ 4,5 h CPU (≈ 2,3 h na 2 rdzeniach) + pomiary entropii (minuty).
Materiał: łacina średniowieczna — 33 rękopisy (85 662 tokeny) w korpusie dyplomatycznym serii 2, w tym 7 medycznych
i 3 scholastyczne; włoski średniowieczny — 8 rękopisów (15 330 tokenów); niemiecki — ten sam korpus dyplomatyczny co
w serii 8 (ReF); hebrajski i arabski — brak drugiego korpusu (BiblIA, RASAM). **Wersji z rozwiązanymi skrótami nie ma
w repozytorium** (transkrypcje dyplomatyczne zachowują skróty); pozyskanie wymagałoby nowego źródła — w serii 9 tego nie
robię i zaznaczam w raporcie.

## Tabela ocen kandydatów

Skala wartości informacyjnej (WI): 1 (znikoma) – 5 (rozstrzyga lukę). Koszt sesji (KS): ile mojej pracy (kod, analiza,
dokumentacja) — główny konsument limitu; koszt CPU osobno.

| # | plan | (a) hipoteza / czego NIE wykluczy | (b) kalibracja na syntetyce długości VMS, zasięg mocy | (c) kontrola dodatnia? | (d) koszt CPU / sesji | (e) prognoza | WI | WI / koszt |
|---|---|---|---|---|---|---|---|---|
| 1 | szyfr polialfabetyczny (Vigenère, tarcza Albertiego): IC kolumnowe dla okresów 2–30, okresowość w obrębie wiersza, Kasiski opisowo | „strumień glifów VMS jest szyfrem polialfabetycznym o okresie ≤ 30 (ciągłym albo resetowanym na początku wiersza)”; nie wykluczy tarczy z nieregularną zmianą klucza (ślepa plamka — moc mierzona) ani okresu > 30 | tak: Vigenère p ∈ {3, 7, 13, 26}, Alberti z obrotem co n liter, Alberti z resetem w wierszu, Alberti nieregularny; 5 języków; oczekiwana moc ≈ 1 dla okresowych, niska dla nieregularnego | tak (Vigenère, Alberti regularny) | CPU ≈ 0,3 h; sesja: mała–średnia | VMS bez okresowości; IC VMS wysokie (niespłaszczone), niezgodne z polialfabetem; dekoder nieuruchamiany | 3 | **wysoka** |
| 2 | „key-like sequences” (f1r, f49v, f57v, f58r, f66r, f76r, f116v) i diagramy kołowe — opis struktury alfabetu/tablicy | opisowa: czy sekwencja wygląda jak alfabet/tablica (permutacja glifów, uporządkowanie); nie mówi nic o znaczeniu | brak sensownej kalibracji (nie ma szyfru o znanym rozwiązaniu, którego tablica byłaby tak zapisana); kontrola dodatnia możliwa tylko sztucznie | nie (wynik dodatni nie ma zdefiniowanej interpretacji) | CPU ≈ 0; sesja: mała | — | 1 | — |
| 3 | inne jednostki niż glif EVA (inwentarze w stylu Lindemann–Bowern: U1, U2 = `ch`/`sh`/galowe złożone, U3 = U2 + `aiin`/`ain`/`iin`/`air`… jako jednostki) — czy liczba morfów VMS spada do zasięgu mocy VD | etap 3a (opis): liczba morfów MDL VMS vs szyfry kalibracyjne przy tym samym inwentarzu; 3b (warunkowo): VD na VMS z tym inwentarzem; nie wykluczy szyfrów z > 2 morfami na token | 3a nie wymaga kalibracji; 3b: K4/K5 z S8 przy nowym inwentarzu (ten sam protokół) | tak (3b: K4/K5) | 3a: CPU ≈ 0,3 h, sesja mała; 3b: ≈ 3 h CPU, sesja średnia | 3a: VMS nadal > 1200 morfów → 3b nieuruchomiony | 3 | **średnia–wysoka** (tani etap bramkujący) |
| 4 | zwiększenie mocy VD: odzysk NAI-L jako warunek | „VMS = Naibbe z regułami krawędzi wiersza w ℓ”; wymaga nowego składnika (model glifów krawędziowych), kalibracji na NAI-L dla LAT/ITA i ponownego VMS | tak, ale moc nieznana (w S8 NAI-L: G −0,073 < τ) | tak (NAI-L) | CPU ≈ 4–6 h; sesja: **duża** (nowy algorytm, iteracje na prototypie) | odzysk NAI-L niepewny | 4 | niska (przy limicie) |
| 5 | odporność wyników serii 1 na podział po składkach (quire) zamiast po foliach | „efekty H1a/H1b/H1c, H4, H11, H12a/H12b nie są artefaktem przecieku między sąsiednimi foliami tej samej składki”; nie dotyczy odczytu | tak: te same testy i kontrole co w serii 1 (NULL-SHUF, BANANA, korpusy kontrolne) na nowym podziale | tak (replikacja wyników dodatnich) | CPU ≈ 0,3 h; sesja: średnia | H1b, H1c, H12b replikują; H11 słabnie (składki są jednolite tematycznie); H1a, H4 jak w serii 1 | 3 | **wysoka** |
| 6 | nowy materiał zewnętrzny (criby, glosy w znanych językach) — przegląd źródeł z linkami | nie jest testem; lista źródeł | nie | nie | CPU 0; sesja: średnia (wyszukiwanie) | — | (wysoka dla przyszłości, ale bez testu) | — |
| 7 (własny) | poprawka celu dekodera dla DEU (kara KL względem unigramów tekstu jawnego / β = 0) | „DEU nietestowany z powodu celu dekodera” — zmiana metody, nie hipoteza o VMS | tak (K4/K5 DEU) | tak | CPU ≈ 2 h; sesja średnia | — | 2 | niska |

## Wybór (maksymalnie 3) i uzasadnienie

Ranking WI / koszt: **1 (polialfabet)** > **5 (składki)** > **3 (jednostki, z bramką 3a)** > 4 > 7 > 2, 6.

**Wybrane: 1, 5, 3.**
- **1** zamyka nigdy nietestowaną rodzinę szyfrów tanim, dobrze skalibrowanym testem; dekoder tylko przy wyniku dodatnim.
- **5** sprawdza ważność dotychczasowych wyników dodatnich (ograniczenie z serii 1–3); tani, ma kontrolę dodatnią
  (replikacja) i możliwy wynik ujemny (brak replikacji).
- **3** bezpośrednio adresuje NS8-2 (VMS poza zasięgiem mocy); etap 3a jest tani i rozstrzyga, czy kosztowny 3b ma sens.

**Odrzucone:**
- **2** — nie da się skalibrować ani zdefiniować wyniku dodatniego (struktura „jak alfabet” nie ma interpretacji
  testowalnej); reguła Fazy 0 → odrzucony.
- **4** — najwyższa wartość merytoryczna spośród odrzuconych, ale wymaga nowego składnika algorytmu i iteracji na
  prototypie; przy ≈ 25% limitu ryzyko niedokończenia jest wysokie. Rekomendowany jako główny plan kolejnej serii.
- **6** — nie jest testem (nie może dać wyniku dodatniego w sensie reguły); rekomendowany jako osobne zadanie
  przeglądowe poza seriami testowymi.
- **7** — zmiana metody bez nowej hipotezy o VMS; niski stosunek WI/koszt.

## Kolejność i punkty kontrolne

1. **PK1:** ten plik + rejestracja R13 (`R13_SERIES9.md`) — commit przed kodem.
2. **PK2:** Faza 0.5 — kod, testy, pomiary, kalibracja i VMS dla LAT z nowymi modelami, wyniki + raport cząstkowy;
   commit. Żadna kalibracja planów 1, 3, 5 przed PK2.
3. **PK3–PK5:** plany 1, 5, 3 (w tej kolejności) — kod + testy → kalibracja (commit) → VMS (commit).
4. **PK6:** raport końcowy (SUMMARY/NEGATIVE/IMPLEMENTATION_ERRORS/CONCLUSIONS_S9), weryfikacja faktów, testy,
   paczka. Jeżeli limit skończy się wcześniej, stan po ostatnim PK jest kompletny i wznawialny.
