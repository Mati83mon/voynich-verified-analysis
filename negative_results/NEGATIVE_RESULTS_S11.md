# Seria 11 — wyniki negatywne (NS11-1…NS11-8)

> **Dopisek po serii 12 (2026-12-08):** część stwierdzeń tego dokumentu zmieniła status. Przedział N nie przeszedł
> niezależnej walidacji przy heterogeniczności folio, a kryterium resetu C jest nieskalibrowane, więc **reset VMS ma teraz
> etykietę NIESKALIBROWANY**. H1a i H8b mają siłę „nierozstrzygnięta”, a „POTWIERDZONA” zastąpiono siłą wnioskowania na
> dwóch osiach. Obowiązuje [`results/series12/STATUS_TABLE_S12.md`](../results/series12/STATUS_TABLE_S12.md) i
> [`results/series12/CONCLUSIONS_S12.md`](../results/series12/CONCLUSIONS_S12.md). Sformułowanie „zależność zeruje
> się” jest wycofane; H12 serii 11 to „krzyżowo dopasowany backoff do wyboru b′ (LOO tokenowe w części pamięciowej)”.

Liczby z `results/series11/*.json`; omówienie: `results/series11/CONCLUSIONS_S11.md`.

- **NS11-1 — przedział P4b z serii 3–5 (metoda Q) nie ma deklarowanego pokrycia.** Najmniejsze jednostronne pokrycie
  decyzyjne 0,926 (górna granica ρ, P4b-S, brak resetu, mały rękopis); komórki poniżej 0,95: 3. Także metoda B
  niedopuszczalna (0,934). Uzasadnienie „konserwatywności” z R4 było błędne.
- **NS11-2 — kontrola NULL-SHUF dla H4/P4 jest liberalna:** 171/1000 ziaren p < 0,05, 44/1000 p < 0,01. Test H4 (miara R)
  jest nieskalibrowany; reset ocenia się wyłącznie przez P4b.
- **NS11-3 — kontrola NULL-SHUF dla H12a/P5a jest liberalna:** 80/1000 i 25/1000; po poprawce H12-N 81/1000 i 26/1000.
  H12a jest nieskalibrowany mimo ΔLL = 0,364 [0,300; 0,440].
- **NS11-4 — P4b na `LAT-DIPL`: p_Δ pod BANANA liberalne** (231/1000 przy 0,05, 77/1000 przy 0,01), choć fałszywych
  „reset” wg N jest 0/1000. Klasa P4 w R5.4 pozostaje nierozstrzygnięta.
- **NS11-5 — kryterium „reset” nie oznacza zerowej zależności przez granicę:** przy częściowym resecie (ρ prawdziwe
  0,286) daje „reset” w 99,8% dużych tekstów (N; Q tak samo).
- **NS11-6 — P5 na korpusach alograficznych:** kontrole liberalne dla hebrajskiego P5a i P5b (np. HEB-0 P5b BANANA
  263/1000 przy 0,01) i arabskiego P5b (ARA-0 BANANA 762/1000). Wyniki R10 dla tych przypadków są nieinterpretowalne
  jako „brak efektu”.
- **NS11-7 — kontrast alograficzny niewykryty** w jedynym skalibrowanym przypadku (arabski P5a): D = −0,003
  [−0,009; 0,003], p = 0,856.
- **NS11-8 — H12 z zagnieżdżonym LOO nie zmienia wyników VMS** (to samo b′): uwaga przeglądu słuszna co do konstrukcji,
  bez skutku dla liczb.
