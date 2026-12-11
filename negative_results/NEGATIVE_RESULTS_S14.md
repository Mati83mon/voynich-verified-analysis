# Seria 14 — wyniki negatywne (NS14-1…NS14-7)

Liczby z `results/series14/*.json`; omówienie: `results/series14/CONCLUSIONS_S14.md`; tabele: `results/series14/SUMMARY_S14.md`.

**Errata (2026-12-11, po przeglądzie):** „wycinek rośliny” to w 118 ze 119 stron cała strona (`results/series14/crop_check.json`,
I6). Wszystkie wpisy niżej dotyczą obrazu całej strony, nie rysunku rośliny. NS14-2 w pierwotnym brzmieniu było
nadinterpretacją — poprawione brzmienie w nawiasie kwadratowym.

- **NS14-1 — związek rysunku rośliny z tekstem strony nie został wykryty.** T1 × wycinek: S-A 0,0758 (p_Holm 0,0435),
  S-B 0,5802 (p_Holm 0,0102); próg p_Holm < 0,01 nieosiągnięty. Decyzja główna NIEROZSTRZYGNIĘTE (K2), uzupełniająca
  wg D1 NIEWYKRYTY.
- **NS14-2 — brak powtarzanej „nazwy” na stronach z podobnymi rysunkami.** [Errata: nie wykryto związku tą reprezentacją i procedurą; moc dotyczy tylko modelu jednego wspólnego tokenu w grupach podobnych obrazów stron, nie wyklucza nazw roślin.] Przy mocy K3 ≥ 0,948 dla jednego wstawienia na
  stronę taki związek zostałby wykryty (z zastrzeżeniem, że K3 jest optymistyczna: grupy z tych samych wektorów obrazu).
- **NS14-3 — pierwsze słowa akapitów (T2) nie łączą się z rysunkiem:** S-A 0,0003 (p 0,573), S-B 0,5081 (p 0,066).
- **NS14-4 — kontrola K2 nie zaliczyła w zarejestrowanym wariancie** (200 ziaren: S-B 2/200, CP [0,001; 0,036],
  NIEROZSTRZYGNIĘTA) z powodu błędu projektu (rozdzielczość, I1). Na 1000 ziarnach ZWALIDOWANA (D1).
- **NS14-5 — słaby dodatni trend (ρ ≈ 0,07) ani potwierdzony, ani wykluczony.** Ten sam kierunek w T1 × cała strona
  (S-B p 0,0057) i T3 (S-B p 0,0048; wynik pomocniczy, bez korekty między reprezentacjami).
- **NS14-6 — przewidywania R18 §6: chybione 4 z 5** (2 — K2 na 200 ziarnach; 3 — moc przy m = 1 wyższa niż 0,8;
  4 — decyzja główna; 5 — T3 S-B p < 0,05).
- **NS14-7 — seria 14 nie izolowała rysunku od pisma** (ES14-1): prostokąt wycinka ≥ 90% strony w 118/119 stron,
  `dino_crop` = `dino_full` w 118/119. Słaby trend może wynikać z pisma widocznego na obrazie.

Wyniki pozytywne dla procedury: K1 ZWALIDOWANA (S-A 0/1000, S-B 5/1000); K2 na 1000 ziarnach ZWALIDOWANA (3/1000,
5/1000); K3 moc 0,948–1,000 we wszystkich sześciu wariantach.
