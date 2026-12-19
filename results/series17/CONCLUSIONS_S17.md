# Seria 17 — wnioski: turniej mechanizmów zapisu z pulami tekstów jawnych (R21)

Rejestracja `R21_SERIES17.md` (commit bc67d84) przed kodem. Rejestracji towarzyszyły przegląd własny
`docs/s17_proposal/SELF_REVIEW.md` (S1–S10) i pilot bez VMS. Odstępstwo D1 (budżet słów Naibbe) wprowadziłem w etapie
replik, przed kalibracją i przed jakąkolwiek cechą VMS. Liczby z `results/series17/*.json`; tabele w `SUMMARY_S17.md`;
opis post hoc w `es17_1.json`. Seria 17 nie zawiera próby odczytu.

## 1. Decyzje

| profil | kalibracja | decyzja (R21 §5) |
|---|---|---|
| **H17** (15 cech, z efektami wiersza) — główny | C1 89/110 (0,81), fałszywi zwycięzcy C1 0; **C2 6/100** (wymagane ≤ 5) — **niezaliczona** | **NIEROZSTRZYGNIĘTE** |
| **W17** (11 cech słownych) — uzupełniający | C1 86/110 (0,78), fałszywi zwycięzcy C1 4/110 (0,036), C2 3/100 — **zaliczona** | **ŻADNA Z BADANYCH RODZIN** |

- H17 nie przeszedł kalibracji o jednego fałszywego zwycięzcę. Wszystkie 6 to przestawienie kolumnowe (TRANS)
  rozpoznane jako szyfr homofoniczny (R2). Szyfr Vigenère'a, który w serii 16 dał 7 fałszywych zwycięzców, teraz nie
  dał żadnego (0/25), dzięki F17.
- W17 przeszedł kalibrację. Na VMS żadna rodzina nie jest adekwatna: najlepsza adekwatność to 6/11 (M2 i M5), a
  najwyższą gęstość ma M4 z adekwatnością 4/11.

## 2. Co zmieniło się względem serii 16

- **Pule tekstów jawnych** usunęły główną przyczynę porażki serii 16. W profilu H17 trafienia C1 wzrosły z 56/110 do
  89/110, w W17 z 42/110 do 86/110. Udział celów, w których prawdziwa rodzina spada poniżej progu adekwatności,
  zmalał z 48/110 do 10/110 (H17; ES17-1).
- **F17 (okresowość)** usunęła pomyłkę Vigenère → homofonia.
- **Nowa słabość:** przestawienie kolumnowe (6/25 jako R2 w H17). W W17 tylko 1/25 TRANS → R1, a 2/25 VIG → M3.

## 3. Wynik na VMS

- **Profil słowny W17 (kalibrowany): ŻADNA Z BADANYCH RODZIN.** Żadna z 11 rodzin, w żadnej z 326 konfiguracji, przy
  tekstach jawnych z wielu dokumentów w 5 językach, nie odtwarza profilu słownego VMS.
- **ES17-1 (post hoc):** najlepsza adekwatność VMS (6/11) jest równa adekwatności prawdziwej rodziny albo od niej
  wyższa tylko w 4 ze 110 celów C1 (3,6%). W H17 tak jest w 7 ze 110 (6,4%; VMS 10/15). W serii 16 było to 21%.
  Porównanie jest ostrożne dla VMS: u VMS bierzemy najlepszą z 11 rodzin, a w C1 tylko jedną, prawdziwą. Słabe
  dopasowanie VMS nie wynika więc już głównie z innego tekstu jawnego.
- **Cechy VMS poza zakresem replik** (liczba rodzin z 11; profil H17):
  - F16 (lokalne podobieństwo słów) — 11;
  - F2, F4, F8 — po 10;
  - F12 — 9;
  - F6, F9, F11 — po 8.
  - F16 VMS (−0,072) leży poniżej zakresu u 10 rodzin, więc słowa VMS są do sąsiednich słów bardziej podobne niż w
    jakimkolwiek generatorze z tekstem jawnym. Jedynie samokopiowanie (M7) ma podobieństwo jeszcze silniejsze („powyżej”).
- **Okresowość:** F17 VMS = 0,276, czyli tyle, ile mają cele Vigenère'a w pilocie (0,22–0,53). Leży w zakresie replik
  rodziny z najwyższym ℓ (M4); u 5 rodzin jest „powyżej”. Sprawdzenie post hoc (κ dla kolejnych przesunięć na VMS TEST)
  pokazuje maksimum przy przesunięciu 6 (κ 0,118) i 5 (0,107), a nie przy wielokrotnościach jednego okresu. Średnia
  długość tokenu to 4,4 jednostki. Najprostsze wyjaśnienie (niesprawdzone testem) to regularna budowa słów VMS: te
  same glify wracają na tych samych pozycjach w kolejnych słowach. Nie wskazuje to na szyfr okresowy. F17 rozdziela
  Vigenère'a od homofonii w kalibracji, ale na VMS mierzy coś innego.

## 4. Co z tego wynika (w granicach danych)

1. **Najmocniejszy wynik negatywny projektu dotyczący mechanizmu:** przy kalibracji, która identyfikuje prawdziwą
   rodzinę w 78% celów i daje ≤ 5% fałszywych zwycięzców, profil słowny VMS nie pasuje do żadnej z badanych rodzin.
   Badane rodziny to:
   - podstawienie mono-, homofoniczne i pozycyjne;
   - Naibbe;
   - kod sylabiczny i kod jednoczęściowy;
   - skróty łacińskie;
   - zapis liczbowy;
   - szyfr słowny z tablic;
   - tabela z kratką;
   - samokopiowanie.
2. **Czego to nie wyklucza:**
   - mechanizmów spoza turnieju i ich kombinacji (np. skróty + kod, kod + warstwa wiersza o innej regule);
   - innych parametrów niż w siatce;
   - języków spoza 5 badanych;
   - tekstu jawnego zupełnie innego typu niż badane dokumenty.

   Nie wyklucza też naturalnego języka zapisanego nieznanym pismem z regułami ortograficznymi, których nie modeluje
   żadna rodzina. R1 (podstawienie jednoalfabetowe) jest najbliżej tego przypadku i też nie pasuje, ale tylko dla
   języków i tekstów z pul.
3. Własności, które musi wyjaśnić każda hipoteza mechanizmu: lokalne podobieństwo sąsiednich słów (F16), mała liczba
   powtórzeń sąsiednich (F8), mały rozrzut długości słów (F2), niska entropia warunkowa glifów (F4) i efekty wiersza.

## 5. Przewidywania R21 §6

Trafione 4 z 6 (1, 4, 5, 6). Nr 5 jest trafione według reguły (F17 w zakresie replik M4), ale nawias „brak
okresowości” się nie potwierdził: F17 VMS jest wysokie z innego powodu (§3). Chybione:
- 2 — C2 6/100, choć bez pomyłek VIG;
- 3 — decyzja H17 NIEROZSTRZYGNIĘTE zamiast ŻADNA; adekwatność 10/15 mieści się w przewidywanym limicie ≤ 11.

## 6. Wniosek projektu

Bez zmian: **2** — metoda wykrywa strukturę i statystykę, ale nie daje odczytu. Rękopis nie został odczytany.

## 7. Co dalej (otwarte, niezarejestrowane)

- Rozróżnienie przestawienia od homofonii (np. cecha bigramów liter wewnątrz słów) i powtórka profilu H17.
- Rodziny złożone (dwa etapy) i rodziny z regułą „lokalnego podobieństwa” (np. kod z wariantami zależnymi od
  poprzedniego słowa), bo F16 to cecha, której nie odtwarza nic poza samokopiowaniem.
