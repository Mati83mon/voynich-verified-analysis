# Seria 11 — błędy implementacji i zdarzenia

Każdy wpis: kiedy, co, wpływ na wyniki, naprawa (commit). Wpisy w kolejności wykrycia.

## I1 — porównanie regresji flagowało pola nieobecne w zapisanym widoku (etap `regress`, 2026-12-07 05:09 UTC)

**Co:** `analysis/s11_p4b.compare_to_stored` porównywało każde pole z listy, także te, których zapisany wynik nie
zawiera. `results/series4/mechanism.json` przechowuje tylko podzbiór pól P4b-S (`evaluated, adj_w, adj_a, delta, rho,
p_w, p_delta, rho_ci, reset, n_across, crit_within_dependence`), więc pola `n_within, MI_w, MI_a, null_mean_*, *_ci
(poza rho_ci), n_half_used, crit_delta, crit_rho` wychodziły jako „niezgodne” (porównanie wartości z `None`).
**Skala:** 108 z 598 rekordów, wyłącznie `s4-mech`; we wszystkich 108 każde pole obecne w zapisie było zgodne
(żadne z pól zapisanych nie znalazło się na liście niezgodności). Pozostałe 490 rekordów oraz 220 przebiegów H12 i
7 testów H5 — zgodne z tolerancją 10⁻¹².
**Wpływ na wyniki:** żaden (etap zatrzymał się przed jakimkolwiek dalszym obliczeniem, zgodnie z R15 A1).
**Naprawa:** porównanie tylko pól obecnych w zapisanym widoku + test jednostkowy
`test_compare_ignores_fields_absent_from_stored_view`; ponowny etap `regress` z cache (te same przeliczenia).

## I2 — restart kontenera w trakcie etapu `calibrate` (2026-12-07 ok. 07:25 UTC)

**Co:** środowisko obliczeniowe zostało zrestartowane w trakcie etapu `calibrate` (po zakończeniu NULL-SHUF i BANANA,
w trakcie ważności P4b: 46 ze 160 paczek po 25 ziaren w cache). Proces zginął; repozytorium i cache przetrwały
(zapis cache jest atomowy: plik tymczasowy + `replace`, brak plików `.tmp` po restarcie; `git fsck` bez błędów).
**Wpływ na wyniki:** żaden — etap wznowiony 07:29:49 tym samym poleceniem; zakończone paczki wczytane z cache, pozostałe
policzone tymi samymi ziarnami (każda paczka zależy tylko od swoich ziaren). Log pierwszej części:
`results/series11/log_calibrate_part1.txt`.

## I3 — czas obliczeń kontroli serii 6 (wydajność, bez zmiany wyników; 2026-12-07 ok. 08:40 UTC)

**Co:** pomiar przed etapem D3(c) pokazał ok. 48 s na jedno ziarno wszystkich 8 kombinacji (wariant × kontrola),
najwolniej ARA-AL BANANA 19 s (sumy podstawień Σ_h P_I(h + reszta) liczone słowo po słowie w Pythonie dla dużego alfabetu
arabskiego) — ok. 7 h pracy procesora dla 1000 ziaren.
**Naprawa (tylko szybkość):** `FastTransformModel` w `analysis/s11_h12.py` wypełnia pamięć podręczną sum podstawień
wsadowo, wykonując te same działania zmiennoprzecinkowe w tej samej kolejności (iloczyn bigramów od lewej, suma po
alfabecie w kolejności alfabetu, start od 0), oraz współdzieloną pamięć sum między modelami na tej samej bazie.
**Sprawdzenie bitowej zgodności:** pełne wyniki `H.run` dla VMS (krawędź F) i 10 przebiegów serii 6 identyczne co do
bitu z wynikami w cache etapu `regress` (liczonymi starym kodem); ziarno 0 NULL-SHUF VMS identyczne z cache etapu
`calibrate`; test `test_fast_transform_model_is_bit_identical`. Czas ARA-AL BANANA: 19,1 s → 8,3 s na ziarno (przy
równoległym obciążeniu).
**Wpływ na wyniki:** żaden. Etap `calibrate` przerwany przed częścią D3(c) i wznowiony z cache z nowym kodem.
**Uzupełnienie I3 (09:30 UTC):** druga wersja przyspieszenia (`subst_sums`: macierze indeksów reszt budowane raz,
mnożenie czynników bigramów kolumnami w tej samej kolejności, liczności ze słownika bazy); sprawdzenie bitowej zgodności
powtórzone: 2 przebiegi VMS, 10 przebiegów serii 6, ziarno 0 NULL-SHUF i BANANA VMS, ziarna 0–2 HEB-L NULL-SHUF z cache
— wszystkie identyczne. ARA-AL BANANA: 5,4 s na ziarno. Etap `calibrate` wznowiony z cache.

## I4 — etap `apply`: jednostka bez decyzji R9 (2026-12-07 13:02 UTC)

**Co:** `results/series5/removal.json` zawiera `ITA-V|test` i `ITA-V|train` (opisowo), których nie ma w
`results/series5/decisions.json["per_unit"]`; odczyt klasy R9 rzucał `KeyError` po części P4b etapu `apply`.
**Wpływ:** żaden wynik nie został zapisany (etap przerwany). **Naprawa:** klasa R9 = brak (`None`) dla jednostek bez
decyzji R9; ponowny etap `apply`.
