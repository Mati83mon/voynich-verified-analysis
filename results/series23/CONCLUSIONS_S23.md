# Seria 23 — wnioski: z czego wynikają własności VMS i dwa twierdzenia z literatury (R27)

Rejestracja `R27_SERIES23.md` (commit 214b3c2) przed kodem. Bez odstępstw. Liczby: `results/series23/*.json`, tabele w
`SUMMARY_S23.md`. Twierdzenia liczbowe sprawdza `tools/s23_check_conclusions.py`. Seria 23 nie zawiera próby odczytu i
nie ma decyzji o mechanizmie — to opis.

## 1. Część A: które własności VMS odtwarzają modele zastępcze (dopasowane na VMS TRAIN, porównane z VMS TEST)

| własność | co ją odtwarza | szczegół |
|---|---|---|
| **F19** specjalizacja brzegów słów | już sam rozkład brzegów (A1), też gramatyka rzędu 2 (A3) i słownik (A4) | VMS 0,516; A1 0,514–0,525 |
| **F4** entropia warunkowa glifu | prawie gramatyka słowa: A2–A4 dają 2,059–2,085, VMS 2,054 (o 0,005 bita niżej); w zakresie dopiero A5 | reguła R27 §4 daje „zależność sąsiednich słów”, ale różnica wobec gramatyki słowa jest bardzo mała |
| **F2** rozrzut długości słów | **nie gramatyka glifów**: łańcuchy A2 i A3 dają za duży rozrzut (3,31–3,43 i 2,14–2,23 wobec VMS 1,796). Słownik słów VMS (A4) daje 1,758–1,796, VMS tuż nad górną granicą | długość słowa jest kontrolowana na poziomie całego słowa, a nie lokalnymi przejściami glifów |
| **F8** powtórzenia sąsiednie, **F11** MI przez granicę słów, **F18** zależność glifów odległych o 2 | tylko łańcuch słów rzędu 1 (A5) | część „zagadek” to zależność **sąsiednich słów** |
| **F16** lokalne podobieństwo słów, **F17** okresowość, **F12** reset na granicy wiersza, **F9/F10** brzegi wiersza | żaden model | A5 daje F16 −0,023 – −0,017, VMS −0,072: podobieństwo sięga dalej niż do sąsiedniego słowa |

**Wniosek opisowy:** pięć własności z podsumowania serii 16–22 rozkłada się na trzy poziomy:
- **budowa słowa:** F19 i prawie F4 wynikają z reguł budowy słowa;
- **słownik całych słów:** F2 wymaga kontroli długości na poziomie całego słowa;
- **kolejność słów:** F8 wynika z zależności sąsiednich słów, a F16 z czegoś o dalszym zasięgu, plus struktura wiersza.

Każda hipoteza musi więc mieć co najmniej:
- słownik lub gramatykę całych słów;
- mechanizm zależności między słowami w oknie kilku słów;
- reguły wiersza.

Ograniczenie: modele uczone na TRAIN nie odtworzą cech, w których TRAIN i TEST różnią się sekcją lub ręką. Dotyczy to
zwłaszcza wąskich zakresów (F2, F4).

## 2. Część B: replikacja twierdzeń z literatury

- **E→S (arXiv:2604.19762): potwierdzone.** VMS ZL3b 0,800 (Currier A 0,771, B 0,816; IT2a 0,808), wobec 0,068–0,506
  w pięciu pulach. Zgodne z 80,6% podanym przez autora na innej transkrypcji.
- **Δ (arXiv:2509.10573): potwierdzone formalnie według reguły R27, ale słabe.** VMS 0,0019 bita na symbol (przedział
  0,0017–0,0022), najwyższa pula (ITA) 0,0015 (0,0013–0,0017). Currier A daje 0,0068. Δ mierzy niedoskonałość modelu
  n-gramowego, a nie kierunek pisma (dla modelu dokładnego Δ = 0; SELF_REVIEW S4). Nie traktuję tego jako dowodu
  odczytu od prawej.

## 3. Przewidywania R27 §6

Trafione 5 z 6. Chybione nr 1: A3 odtwarza F19, ale nie F2 ani F4.

## 4. Wniosek projektu

Bez zmian: **2**. Rękopis nie został odczytany.
