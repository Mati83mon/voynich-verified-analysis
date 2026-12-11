# SUMMARY_S14 — seria 14: rysunek rośliny a tekst strony (generowane przez `tools/make_report_s14.py`)

Rejestracja `R18_SERIES14.md` (commit 0e55995) → kod (commit 78becef). Etapy: check 2026-12-11T02:40:41+00:00, calibrate 2026-12-11T03:49:14+00:00, k2ext 2026-12-11T04:17:12+00:00, vms 2026-12-11T04:18:09+00:00.

**Decyzja główna (R18 §5): NIEROZSTRZYGNIĘTE.** Decyzja uzupełniająca wg D1 (K2 na 1000 ziarnach): **NIEWYKRYTY**. Seria 14 nie zawiera próby odczytu.

## 1. Dane

Stron zielnikowych z wektorem obrazu: 119; warstwy (język × ręka): A/1 91, B/2 20, B/5 6, ?/3 1, B/3 1; par dozwolonych (różne składki, ten sam język): 3866; stron w S-B: 118.

## 2. Kalibracja (R18 §4)

| kontrola | ziaren | S-A: p < 0,01 (CP; siła) | S-B: p < 0,01 (CP; siła) | zaliczona |
|---|---|---|---|---|
| K1 — tokeny przetasowane między stronami | 1000 | 0/1000 [0,000; 0,004] — ZWALIDOWANA | 5/1000 [0,002; 0,012] — ZWALIDOWANA | tak |
| K2 — tekst z reguł samokopiowania (rejestracja: 200 ziaren) | 200 | 0/200 [0,000; 0,018] — ZWALIDOWANA | 2/200 [0,001; 0,036] — NIEROZSTRZYGNIĘTA | nie |
| K2 rozszerzona wg D1 (1000 ziaren) | 1000 | 3/1000 [6,2·10⁻4; 0,009] — ZWALIDOWANA | 5/1000 [0,002; 0,012] — ZWALIDOWANA | tak |


K3 — moc (wstawiona „nazwa” wspólna dla grupy wizualnej; Holm, α = 0,01):

| k grup | m wstawień | moc S-A | moc S-B | moc obu |
|---|---|---|---|---|
| 10 | 1 | 0,948 | 1,000 | 0,948 |
| 10 | 2 | 1,000 | 1,000 | 1,000 |
| 10 | 3 | 1,000 | 1,000 | 1,000 |
| 20 | 1 | 0,964 | 1,000 | 0,964 |
| 20 | 2 | 1,000 | 1,000 | 1,000 |
| 20 | 3 | 1,000 | 1,000 | 1,000 |


Uwaga: K3 wstawia „nazwy” do prawdziwego tekstu VMS, więc moc jest liczona na tle ewentualnego istniejącego związku (zapisane w rejestracji; ograniczenie omówione w CONCLUSIONS_S14).

## 3. Wynik na VMS (R18 §3)

| reprezentacja | S-A | p | p_Holm | S-B | p | p_Holm | zero S-A (mediana; q95; q99) | zero S-B (mediana; q95; q99) |
|---|---|---|---|---|---|---|---|---|
| T1 × wycinek (główna) | 0,0758 | 0,0435 | 0,0435 | 0,5802 | 0,0051 | 0,0102 | −0,0015; 0,0727; 0,1035 | 0,5004; 0,5520; 0,5724 |
| T2 × wycinek | 0,0003 | 0,5730 | 0,5730 | 0,5081 | 0,0656 | 0,1312 | 0,0039; 0,0353; 0,0488 | 0,4991; 0,5085; 0,5164 |
| T3 × wycinek | 0,0592 | 0,2481 | 0,2481 | 0,5817 | 0,0048 | 0,0096 | 0,0279; 0,1036; 0,1380 | 0,5010; 0,5537; 0,5746 |
| T1 × cała strona | 0,0767 | 0,0436 | 0,0436 | 0,5802 | 0,0057 | 0,0114 | −0,0005; 0,0735; 0,1034 | 0,4997; 0,5521; 0,5735 |


Analiza czułości (wszystkie pary tego samego języka, n = 4446): ρ surowe 0,0753, ρ częściowe (kontrola odległości folio i tej samej składki) 0,0553.


## 4. Pary kandydackie

Nie wypisano (R18 §5: lista tylko przy decyzji WYKRYTY).


## 5. Przewidywania R18 §6

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | K1: siła ZWALIDOWANA dla S-A i S-B | S-A ZWALIDOWANA, S-B ZWALIDOWANA | trafione |
| 2 | K2: siła ZWALIDOWANA | S-A ZWALIDOWANA, S-B NIEROZSTRZYGNIĘTA (200 ziaren; poza rejestracją, wg D1 na 1000 ziarnach: S-A ZWALIDOWANA, S-B ZWALIDOWANA) | chybione |
| 3 | K3: moc ≥ 0,8 dla (k=20, m=2); dla m=1 < 0,8 | (20,2) 1,000; (20,1) 0,964 | chybione |
| 4 | VMS: S-A dodatnia, p_Holm ≥ 0,01; decyzja NIEWYKRYTY | S-A 0,0758, p_Holm 0,0435; decyzja główna NIEROZSTRZYGNIĘTE (uzupełniająca wg D1: NIEWYKRYTY) | chybione |
| 5 | T2 i T3: p > 0,05 | T2 p_A 0,5730, p_B 0,0656; T3 p_A 0,2481, p_B 0,0048 | chybione |
