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
