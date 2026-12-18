# SUMMARY_S15 — seria 15: rysunek rośliny bez pisma a tekst strony (generowane przez `tools/make_report_s15.py`)

Rejestracja `R19_SERIES15.md` (commit 83cffd3) → kod (commit c3db195). Etapy: images 2026-12-18T02:38:19+00:00, qc 2026-12-18T02:42:12+00:00, vcheck 2026-12-18T02:42:25+00:00, vreveal 2026-12-18T02:43:46+00:00, check 2026-12-18T02:43:53+00:00, calibrate 2026-12-18T04:39:54+00:00, vms 2026-12-18T04:43:03+00:00.

**Decyzja (R19 §8): NIEROZSTRZYGNIĘTE.** Seria 15 nie zawiera próby odczytu.

## 1. Obrazy i kontrola jakości (R19 §2–3)

Stron: 119; pustych masek: 0; plansz kontrolnych: 30. Wyłączone (`text` = 2 lub `plant` = 2): 3 — f35r, f44v, f87v. Analizowane: 116; w analizie czułości (`plant` = 0): 98. Wejście adekwatne (≤ 23 wyłączonych): tak.

| etykieta | 0 | 1 | 2 |
|---|---|---|---|
| text | 56 | 60 | 3 |
| plant | 100 | 19 | — |
| edge | 43 | 76 | — |

Liczba roślin na stronie (`multi`): 1 — 116, 2+ — 3.

## 2. Kontrola wizualna sąsiadów V-CHECK (R19 §4, opis)

NN wybrany w 32/40 ocen (0,800), przedział CP [0,644; 0,909], p jednostronne 9,1·10⁻5. Oceniał autor analizy (model językowy), bez dostępu do klucza; ocena nie jest niezależna.

## 3. Bloki i zero N-CS (R19 §6)

Stron: 116; par dozwolonych: 3614; stron w S-B: 115; bloków (składka × język × ręka): 17; stron nieruchomych: 3; liczba różnych przypisań N-CS: 10^15,5. Model K-SS: φ = −0,020, 20 składowych wyjaśnia 0,640 wariancji.

| blok | stron |
|---|---|
| A/A/1 | 15 |
| B/A/1 | 14 |
| C/A/1 | 16 |
| D/A/1 | 12 |
| D/B/2 | 4 |
| E/A/1 | 7 |
| E/B/2 | 8 |
| F/A/1 | 7 |
| F/B/2 | 4 |
| F/B/5 | 4 |
| G/A/1 | 12 |
| G/B/2 | 4 |
| H/?/3 | 1 |
| H/B/5 | 2 |
| O/A/1 | 1 |
| Q/A/1 | 4 |
| Q/B/3 | 1 |

## 4. Kontrole (R19 §7)

| kontrola | ziaren | S-A: p < 0,01 (CP; siła) | S-B: p < 0,01 (CP; siła) | alarmy pełnej reguły | zaliczona |
|---|---|---|---|---|---|
| K1 | 1000 | 4/1000 [0,001; 0,010] — ZWALIDOWANA | 7/1000 [0,003; 0,014] — ZWALIDOWANA | 0 | tak |
| K-SS | 1000 | 11/1000 [0,006; 0,020] — ZWALIDOWANA | 3/1000 [6,2·10⁻4; 0,009] — ZWALIDOWANA | 0 | tak |
| K2 | 1000 | 20/1000 [0,012; 0,031] — NIEWYSTARCZAJĄCA | 5/1000 [0,002; 0,012] — ZWALIDOWANA | 0 | nie |


K3 — moc pełnej reguły (obie p_Holm < 0,01), grupy k = 20 z IMG-P:

| wariant | moc reguły | moc S-A | moc S-B | grup łączących składki (mediana) |
|---|---|---|---|---|
| EXACT m = 1 | 0,000 | 0,000 | 0,574 | 18,0 |
| EXACT m = 2 | 0,951 | 0,951 | 1,000 | 17,0 |
| NOISY m = 2 | 0,000 | 0,000 | 0,307 | 18,0 |
| PARTIAL m = 2 | 0,000 | 0,000 | 0,040 | 17,0 |
| MISMATCH m = 2 | 0,003 | 0,003 | 0,485 | 17,0 |


Ograniczenie zapisane w rejestracji: grupy K3 pochodzą z tej samej reprezentacji, którą mierzy test (moc optymistyczna).

## 5. Wynik na VMS (R19 §8)

| test | S-A | p | p_Holm | S-B | p | p_Holm | zero S-A (mediana; q95; q99) | zero S-B (mediana; q95; q99) |
|---|---|---|---|---|---|---|---|---|
| **T1 × IMG-P, N-CS (główny)** | −0,0153 | 0,6375 | 1,0000 | 0,4846 | 0,6339 | 1,0000 | −0,0031; 0,0530; 0,0739 | 0,4956; 0,5487; 0,5683 |
| T1 × IMG-B (sama warstwa pisma), N-CS | 0,0480 | 0,0699 | 0,1398 | 0,4547 | 0,9699 | 0,9699 | −0,0127; 0,0549; 0,0822 | 0,5083; 0,5549; 0,5736 |
| T1 × IMG-F (cała strona, seria 7), N-CS | 0,0752 | 0,2125 | 0,2125 | 0,5893 | 0,0200 | 0,0400 | 0,0434; 0,1093; 0,1349 | 0,5274; 0,5780; 0,6000 |
| T1 × IMG-P, zero N-Q | −0,0153 | 0,6392 | 1,0000 | 0,4846 | 0,6312 | 1,0000 | −0,0032; 0,0535; 0,0772 | 0,4955; 0,5496; 0,5717 |
| T1 × IMG-P, zero N-S14 (jak seria 14) | −0,0153 | 0,6668 | 1,0000 | 0,4846 | 0,7055 | 1,0000 | 0,0022; 0,0706; 0,0992 | 0,5017; 0,5556; 0,5794 |
| T2 (pierwsze tokeny akapitów) × IMG-P, N-CS | −0,0055 | 0,6525 | 0,6525 | 0,5040 | 0,1633 | 0,3266 | 0,0021; 0,0343; 0,0468 | 0,4991; 0,5086; 0,5135 |
| T2p (pierwszy token strony) × IMG-P, N-CS | 0,0078 | 0,6450 | 1,0000 | 0,4814 | 0,8291 | 1,0000 | 0,0223; 0,0885; 0,1144 | 0,5101; 0,5601; 0,5789 |
| T3 (bigramy glifów) × IMG-P, N-CS | 0,0660 | 0,4385 | 0,4385 | 0,5492 | 0,1633 | 0,3266 | 0,0586; 0,1314; 0,1599 | 0,5171; 0,5706; 0,5940 |
| T3 × IMG-B, N-CS | 0,0708 | 0,0479 | 0,0958 | 0,5456 | 0,0915 | 0,0958 | −0,0083; 0,0698; 0,1010 | 0,5036; 0,5555; 0,5767 |


Analiza czułości: tylko strony z `plant` = 0 — S-A −0,0098 (p_Holm 0,6407), S-B 0,5083 (p_Holm 0,6407). Korelacja częściowa S-A z kontrolą podobieństwa IMG-B: ρ −0,0134 (surowe −0,0153; IMG-P↔IMG-B −0,0385; tekst↔IMG-B 0,0480; par 3614). Odsetek par z podobieństwem 0: T2 0,991, T2p 0,382.


## 6. Pary kandydackie

Nie wypisano (R19 §8: lista tylko przy decyzji WYKRYTA ZGODNOŚĆ).


## 7. Przewidywania R19 §9

| nr | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | kontrola jakości wyłącza ≤ 10 stron | wyłączonych 3 | trafione |
| 2 | K1, K-SS, K2: siła ZWALIDOWANA dla S-A i S-B | K1: S-A ZWALIDOWANA, S-B ZWALIDOWANA; K-SS: S-A ZWALIDOWANA, S-B ZWALIDOWANA; K2: S-A NIEWYSTARCZAJĄCA, S-B ZWALIDOWANA | chybione |
| 3 | moc: EXACT m = 2 ≥ 0,8; NOISY ≥ 0,8; MISMATCH < 0,8 | EXACT2 0,951; NOISY2 0,000; MISMATCH2 0,003 | chybione |
| 4 | VMS T1 × IMG-P: decyzja NIEWYKRYTA | decyzja NIEROZSTRZYGNIĘTE | chybione |
| 5 | IMG-F × T1 pod N-CS: p_Holm ≥ 0,01 dla obu | p_Holm S-A 0,2125, S-B 0,0400 | trafione |
| 6 | V-CHECK: NN wybrany w ≥ 60% ocen | 32/40 (0,800) | trafione |
