# Seria 11 (rejestracja R15, `R15_SERIES11.md`) — wnioski

> **Dopisek po serii 12 (2026-12-08):** część stwierdzeń tego dokumentu zmieniła status. Przedział N nie przeszedł
> niezależnej walidacji przy heterogeniczności folio, a kryterium resetu C jest nieskalibrowane, więc **reset VMS ma teraz
> etykietę NIESKALIBROWANY**. H1a i H8b mają siłę „nierozstrzygnięta”, a „POTWIERDZONA” zastąpiono siłą wnioskowania na
> dwóch osiach. Obowiązuje [`results/series12/STATUS_TABLE_S12.md`](../../results/series12/STATUS_TABLE_S12.md) i
> [`results/series12/CONCLUSIONS_S12.md`](../../results/series12/CONCLUSIONS_S12.md). Sformułowanie „zależność zeruje
> się” jest wycofane; H12 serii 11 to „krzyżowo dopasowany backoff do wyboru b′ (LOO tokenowe w części pamięciowej)”.

Seria 11 to korekta metodologiczna po zewnętrznym przeglądzie (Perplexity, 2026-12-07; tekst:
[`docs/s11_review/PERPLEXITY_REVIEW_2026-12-07.md`](../../docs/s11_review/PERPLEXITY_REVIEW_2026-12-07.md); odpowiedź punkt po
punkcie: [`docs/s11_review/REVIEW_RESPONSE.md`](../../docs/s11_review/REVIEW_RESPONSE.md)). Nie zawiera próby odczytu.
Liczby: [`SUMMARY_S11.md`](SUMMARY_S11.md) i [`STATUS_TABLE.md`](STATUS_TABLE.md) (generowane z JSON) oraz pliki JSON w tym
katalogu. Chronologia w git (UTC, 7 XII 2026): rejestracja `1fa7740` (04:54) → kod + odstępstwo D1 `5818d09` → regresja
(05:13; po I1) → pokrycie (06:21) → kalibracja (12:58; dwa restarty kontenera, I2; przyspieszenie bez zmiany wyników, I3)
→ zastosowanie (13:01; po I4) → raport → odtworzenie jednym poleceniem (kod wyjścia 0, wszystkie JSON identyczne co do
bajtu) → testy: 236 zaliczonych, 1 pominięty (brak pakietu `transformers`, test ilustracji serii 7). Zdarzenia i błędy:
[`negative_results/IMPLEMENTATION_ERRORS_S11.md`](../../negative_results/IMPLEMENTATION_ERRORS_S11.md).

## Wniosek końcowy (reguła R15 §10)

**2 — „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.** Siedem wyników VMS ma po serii 11 etykietę WYKRYTY
z kalibracją potwierdzoną na 1000 ziarnach przy α = 0,01: H1a, H1b, H12b, P1-sel, P5b, H8b i reset P4b
(`decisions.json`). Żaden wynik nie jest odczytem.

## Co się zmieniło (najważniejsze)

1. **Przedziały P4b (zarzut nr 3 przeglądu) — zarzut potwierdzony, naprawione.** Zarejestrowana metoda Q (surowe kwantyle
   podpróbek połówkowych) **nie przeszła** symulacji pokrycia: najmniejsze jednostronne pokrycie decyzyjne 0,926 (górna
   granica ρ, P4b-S, scenariusz bez resetu, mały rękopis); trzy komórki poniżej 0,95. Dopuszczalne: P (0,952), N (0,954),
   BC (0,951); wybrana wg zarejestrowanej reguły **N** (przedział normalny wokół estymaty; najmniejszy średni zapas górnej
   granicy ρ, 0,381). Zastosowana do 598 zapisanych wyników: decyzji „reset” 73 → 70; zmieniły się 3 (zielnik A VMS na
   TRAIN w serii 4 — dwa zapisy tej samej analizy — i wariant usuwania C1-S w Algorismus, seria 5). **Reset VMS
   utrzymuje się:** Δ = 0,180 [0,147; 0,212], górna granica ρ 0,009 (próg 0,8). Uzasadnienie z R4 („przedział
   konserwatywny”) było błędne — zakres Q jest przesunięty względem estymaty.
2. **Detektor resetu jako całość (Priorytet 2).** Na danych o znanej zależności: bez resetu (λ_a = λ_w) fałszywe „reset”
   0,000 (duży tekst) i 0,002–0,012 (mały rękopis); z pełnym resetem 1,000 / 0,879; ale także przy **częściowym** resecie
   (ρ prawdziwe 0,286) kryterium daje „reset” w 99,8% dużych tekstów — kryterium znaczy „zależność przez granicę poniżej
   połowy zależności w wierszu”, nie „zero”. Kryterium bez ilorazu (3′) jest dużo ostrzejsze (54,8% przy częściowym
   resecie); w danych 4 z 70 decyzji „reset” zależą od ilorazu.
3. **Trzy różne hipotezy zerowe (zarzut nr 4) — potwierdzony, rozdzielone.** Względem niezależności przy zachowanych
   marginesach zależność przez granicę: VMS −0,009 bita (p = 0,92), Algorismus 0,030 (p = 0,20), ale Runtingerbuch 0,172
   i Landregister Sorau 0,318 (p = 0,0005) oraz Dante 0,016 (p = 0,002). Względem tasowania w wierszu wszystkie pięć
   jednostek ma nadwyżkę przez granicę ≤ 0. „Reset” dwóch rejestrów niemieckich jest więc w części skutkiem linii bazowej
   z tasowania; brak zależności ostatni glif → pierwszy glif następnego wiersza (względem marginesów) mają VMS
   i Algorismus.
4. **Kalibracja kontroli na 1000 ziarnach (zarzut nr 2) — zarzut potwierdzony w dwóch testach.** H4/P4 (NULL-SHUF
   171/1000 przy α = 0,05; 44/1000 przy 0,01) i H12a/P5a (NULL-SHUF 80/1000 i 25/1000) są **liberalne** → etykieta
   NIESKALIBROWANY. Potwierdzone przy α = 0,01: H1a, H1b, H12b/P5b, P1-sel, H8b. Nierozstrzygnięte przy 0,01 (odsetek
   1,2–1,5%): H1c, H3/P3, P2-sel. P4b na VMS: fałszywe p_Δ < 0,01 5/1000 (tasowanie) i 11/1000 (BANANA), fałszywe
   „reset” 0/1000. Na `LAT-DIPL` p_Δ pod BANANA jest liberalne (77/1000 przy 0,01), choć fałszywych „reset” wg N jest 0 —
   dlatego klasa P4 w R5.4 zostaje „nierozstrzygnięta”.
5. **H12 z zagnieżdżonym LOO (uwaga do H12) — uwaga słuszna co do konstrukcji, wpływ zerowy na VMS.** Wybrane b′ jest
   takie samo jak pierwotnie (2048 dla H12a, 4096 dla H12b), więc ΔLL VMS bez zmian (0,364 i 0,256). W 208 przebiegach
   jednostek serii 2 b′ zmieniło się w 6; największa zmiana ΔLL 0,063 bita.
6. **H5–H7 (test Fishera) — odporne.** Permutacja w obrębie folio: H5b-s p = 1,0·10⁻⁴ (najmniejsze możliwe przy 10 000
   permutacji), p_Holm 0,0011 → WYKRYTY (z zastrzeżeniem z serii 1: efekt znika bez słów `sh-`). H5a, H5b-d, H5b-o,
   H5b-q, H6, H7: górna granica RR z bootstrapu po foliach 0,972–1,175 < 1,5 → **efekt o wielkości progu wykluczony**.
7. **Seria 4 — etykiety rozdzielone.** „BRAK MECHANIZMU FORMUŁOWEGO” → NIE DOTYCZY (Φ_init < 0,2: 104 analizy, w tym VMS,
   zielnik A, receptury i Algorismus) albo NIE POTWIERDZONO (4 analizy: Runtingerbuch i Landregister, TEST i TRAIN).
8. **Seria 5 — swoistość bez ilorazu.** Z warunkiem Δ i adj_w poniżej 5. percentyla kontroli (zamiast warunku na ρ)
   usunięcie zwrotów **swoiście osłabia** zależność w rejestrach (Runtingerbuch C1, C2 na TEST i TRAIN; Landregister C2
   TEST, C1 i C2 TRAIN: OSŁABIA), ale resetu nie likwiduje w żadnym wariancie; odpowiedź R9.4 bez zmian:
   NIEPOTWIERDZONA. VMS: nic nie usunięto → ZA MAŁO DANYCH (nie „brak udziału zwrotów”).
9. **Seria 6 — „BRAK EFEKTU” zastąpione.** Hebrajski P5a i P5b oraz arabski P5b: kontrole na 1000 ziarnach liberalne
   (np. HEB-L P5a NULL-SHUF 245/1000 przy 0,01) → NIESKALIBROWANY. Arabski P5a: kalibracja potwierdzona, kontrast
   parowany D = −0,003 [−0,009; 0,003] → NIEWYKRYTY. We wszystkich czterech przypadkach **efekt w skali VMS wykluczony**
   (górna granica ΔLL w wariancie z alografią 0,003–0,028 wobec progów R10.4 0,300 / 0,188).
10. **H0 — macierze pomyłek** (ZL3b jako odniesienie): `y` na początku TP 19, FP 0, FN 0, TN 103 (κ = 1,000); galgant
    TP 32, FP 1, FN 0, TN 89 (precyzja 0,970, κ = 0,979); `m` na końcu TP 20, FP 2, FN 3, TN 91 (czułość 0,870, precyzja
    0,909, κ = 0,862). Nadal tylko 4 folia i odczyt przez model znający hipotezy.
11. **Tabela statusów** (`STATUS_TABLE.md`, 67 wierszy, serie 1–10) z siedmioma etykietami, dwiema kolumnami
    niezależności i jednym zdaniem dopuszczalnego wniosku dla każdego wyniku; **erraty terminologiczne**
    (`TERMINOLOGY_ERRATA.md`, 113 miejsc) — rejestracje i raporty generowane nie są edytowane.

## Przewidywania R15 §9 a wyniki

| # | przewidywanie | wynik | ocena |
|---|---|---|---|
| 1 | Q niedopuszczalna; P albo BC dopuszczalna | Q 0,926 (niedopuszczalna); dopuszczalne P, N, BC; wybrana N | trafne |
| 2 | reset VMS się utrzyma; ≤ 3 zmiany decyzji | reset VMS utrzymany; 3 zmiany (z 73 decyzji „reset”) | trafne (na granicy) |
| 3 | przy 0,05 większość POTWIERDZONA; przy 0,01 część NIEROZSTRZYGNIĘTA; H4/P4 i H12a/P5a nierozstrz. albo liberalne | 16/18 POTWIERDZONA przy 0,05; 6 NIEROZSTRZYGNIĘTA przy 0,01; H4/P4 i H12a/P5a LIBERALNA | trafne |
| 4 | H12-N zmieni ΔLL VMS o < 0,05; efekty zostaną | zmiana 0 (to samo b′) | trafne |
| 5 | H5b-s p_Holm < 0,01; pozostałe „2 + 5” | 0,0011; sześć testów „2 + 5” | trafne |
| 6 | hebrajski NIESKALIBROWANY ≥ 1 krawędź; skala VMS wykluczona wszędzie | obie krawędzie; 4/4 wykluczone | trafne |
| 7 | R9.2′ zmieni F002/F281 TEST na OSŁABIA w ≥ 1 wariancie | F002 C1, C2; F281 C2 | trafne |

## Czego seria 11 nie zrobiła (otwarte)

- **Pełna kalibracja procedur solverów i generatorów** (Priorytet 3 przeglądu: projektowanie / progi / walidacja na nowych
  tekstach i kluczach, z wyborem konfiguracji w pętli) — nie wykonana; wymaga nowych symulacji całych potoków serii 7–10.
  W tabeli statusów te wyniki mają kalibrację „diagnostyczną” i zawężone wnioski.
- **Reguła 13/16 serii 10** (zależne cechy, wybór najlepszej z 48 konfiguracji) — niekalibrowana jako całość; wniosek
  zawężony do „negatywny wynik tego symulatora”.
- **Test równoważności** dla mechanizmu formułowego (seria 4) i dla wkładu zwrotów (seria 5) — niezarejestrowany, więc
  żadna z tych hipotez nie ma etykiety „wykluczony”.
- **H0** — walidacja transliteracji na większej liczbie foliów przez człowieka.
