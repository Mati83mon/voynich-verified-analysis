# Prototypy serii 8 (S8-B) — przed rejestracją R12

Kod eksploracyjny użyty **przed** commitem `R12_VERBOSE_CRIB.md` do sprawdzenia wykonalności dekodera szyfru
rozwlekłego i testu cribów. Nie jest częścią potoku produkcyjnego i nie jest uruchamiany przez `analysis/run_series8.py`.
Pliki są w stanie z chwili rejestracji (ścieżki `sys.path` wskazują na katalog roboczy sesji, w którym powstały).

**Dane prototypu (żadne nie jest danymi rejestrowanymi R12):** Dante Inferno (LM) / Purgatorio (tekst jawny); połówki
korpusów LM DEU (dyplomatyczny, rękopisy parzyste), HEB i ARA (rękopisy nieparzyste), LAT (Pliniusz, „LATP”, 10 000 /
7000 tokenów); w `proto_verbose.py` łaciński korpus dyplomatyczny (porzucony: klucz zdegenerowany). Nie użyto tekstów
jawnych kalibracji R12, BANANA-V, NAI-R, NAI-L ani VMS.

| plik | co sprawdza | wynik (log) |
|---|---|---|
| `proto_verbose.py` | solver V2 na Naibbe przy segmentacji-wyroczni, LAT dyplomatyczny | klucz zdegenerowany: G_TEST 1,52 przy G prawdy 0,12 (wypis w rozmowie) |
| `proto_verbose2.py` | to samo na ITA z karą KL; numba `anneal_kl` | acc_TEST 0,999 (β = 0 i 1) |
| `proto_seg.py` | segmentacja MDL ≤ 2 morfy | start „wszystko unigram”: 0 zmian; start losowy: 94,3% tokenów (waga leksykonu 1,0), 87,7% (0,3) |
| `proto4.py` | MDL → solver → ponowna segmentacja; TEST przez leksykony; CER | Naibbe-ITA: CER 0,067 → 0,060; LM 50 000 liter: 0,062; ziarno 4242: 0,058 |
| `proto5.py`, `proto5b.py` | przebiegi zerowe | losowe −1,69; Pliniusz powtórzony między TRAIN/TEST 0,52 (artefakt powtórzenia); słowa DEU −1,12, LAT −1,15; zły język −0,13; LM przetasowany −0,03 |
| `proto6.py` | szyfr K5 (losowe tablice z inwentarza glifów Naibbe), HEB/ARA/ITA | ITA 0,011; ARA niestabilnie (0,70 → 0,03; potem 0,04 / 0,86); HEB 0,77–0,93 (G prawdy ≈ 0,05) — `logs/p6_*.txt` |
| `proto7.py` | cel klucza-wyroczni vs znalezionego (ARA); start zachłanny | wyrocznia lepsza (problem wyszukiwania); zachłanny + β = 3: 4/4 restartów |
| `proto8.py` | potok skonsolidowany; kolejne wersje siatki restartów | `logs/p8_*.jsonl` (zachłanny β 3: ITA 777 nieudany), `p8g_*` (siatka 12 wyżarzań: 9/11 przypadków z CER ≤ 0,20, bez HEB; nieudane K5 DEU 2, K4 LATP), `p8pt_*` (sam PT: 8/12; nieudane K4 DEU 777, K4 DEU 5, K5 DEU 1, K5 ARA 3), `p8c_*` (12 + 2 PT: 7/8), `p8d_*` (16 + 2 PT, konfiguracja zarejestrowana: 3/4) |
| `proto9.py` | skuteczność pojedynczych restartów dla ustawień (β, start, c, iteracje) | `logs/p9*.txt`; **uwaga:** `p9_deu_t.txt` i `p9_ita_t.txt` mają błąd (zmienna `sc` nadpisywała skalę temperatury po pierwszym restarcie; restarty 12–14 liczone przy T0 = 1,0) — poprawione w `p9b_*` |
| `proto10.py` | EM (forward-backward, bigramy liter) jako start | zgodność 5% — porzucone |
| `proto11.py` | wyżarzanie heat-bath (Gibbs) | utyka jak Metropolis (zgodność ≈ 0,2) — porzucone |
| `proto12.py` | obraz złego optimum (K5 DEU 2) | płynny „niemiecki” nonsens; zgodność ról U 0,03, P 0,03, S 0,18 |
| `proto13.py` | parallel tempering | `logs/p13*.txt`: β = 1, c = 0,5, stosunek 0,02 — 7/8 na czterech trudnych przypadkach |
| `proto14.py` | diagnostyka etapów (K5 DEU 1) | runda 0 CER 0,834 → po segmentacji 0,837 → runda 1 0,787 (porażka wyszukiwania w rundzie 0) |
| `proto_crib.py` | test izomorficzny cribów, strony syntetyczne (Pliniusz, K1) | z cribem M = 10, p = 0,005 (200 derangementów); bez cribu M = 2, p = 1,0 |
