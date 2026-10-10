# Karta klucza „Cum Nicodemo Tranchedino de Pontremulo” — transkrypcja struktury (seria 10)

**Status: odczyt roboczy, niezweryfikowany przez paleografa.** Transkrypcja opisuje *strukturę* klucza (warstwy,
liczności, układ) dla generatora DIPL-15 (rejestracja R14). Kształty znaków szyfru podaję tylko orientacyjnie; generator
ich **nie używa**. Oznaczenia: `[?]` — odczyt niepewny; `[…]` — nieczytelne albo poza kadrem. Stopień pewności każdej
warstwy: **wysoki / średni / niski** (ocena własna, nie paleografa).

## Źródło

- Wiedeń, Österreichische Nationalbibliothek, **Cod. 2398** (zbiór kluczy szyfrowych kancelarii Sforzów, kompilacja
  Francesco Tranchedino, ok. 1475 — wg opisu wydawcy faksymile znalezionego wyszukiwarką; rękopisu nie badałem).
- Przeglądarka ONB: https://viewer.onb.ac.at/117E434F/ — **skan 17 / 358** (karta klucza). Skany 11 i 13 to spis
  korespondentów z odsyłaczami do foliów (np. „Cum Magnifico D(omi)no Tristano Sphortia … fo 42”); nie są używane.
- Podstawa odczytu: **zrzuty ekranu z telefonu** od użytkownika (1080 × 2340 px; strona ok. 1000 px szerokości), nie obraz
  pełnej rozdzielczości. Pasek nawigacji przeglądarki zasłania ok. 3 wiersze, dolna część nomenklatora jest poza kadrem.
  Pobranie strony i manifestu IIIF ONB z tej sesji nie powiodło się (błąd klienta), więc odczyt opiera się wyłącznie na zrzucie.
- Skróty SHA-256 zrzutów: `DATA_PROVENANCE.md` (seria 10). Zrzutów nie dołączam do repozytorium (prawa do obrazu ONB).

## Nagłówek (pewność: niska)

- Nad tytułem drobny dopisek: „14[?]7 · xp[?]” — prawdopodobnie data (cyfra środkowa nieczytelna) i inwokacja `[?]`.
- Tytuł: „Cum Nicodemo Tranchedino de Pontremulo” (pewny) + krótki dopisek na końcu wiersza `[?]`.

## Warstwa A — alfabet z homofonami (pewność: średnia)

- Wiersz nagłówkowy: `A b c d e f g h i L m n o p q r s t u x y z & 9 ꝶ[?]` — **25 kolumn**: 22 litery (bez osobnego `v`;
  `u` = `u/v`; bez `j`, `k`, `w`), `&` (et), `9` (con-/com-, znak skrótu `[?]`) i ostatni znak skrótu o niepewnej wartości
  (`ꝶ`/`R̸` — np. „-rum” albo „ver-” `[?]`).
- Pod nagłówkiem **dwa pełne wiersze znaków szyfru** (po jednym znaku w każdej z 25 kolumn) i **trzeci wiersz tylko pod
  samogłoskami** `a e i o u` (znaki ok. `∩`, `3`, `M`, `7`, `2`). Odczyt: **każda litera i znak ma 2 homofony, samogłoski 3**
  (55 znaków). Przypisanie pojedynczych znaków do kolumn na tej rozdzielczości jest miejscami niepewne (kolumny `q`–`u`
  i `x`–`ꝶ`); liczba wierszy — dość pewna.
- Kształty (orientacyjnie): znaki geometryczne, cyfry, litery łacińskie i greckie, ligatury (`ψ`, `‡`, `Ħ`, `∞`, `ω`, `2L`,
  `o+`, `♀`, `10`).

## Warstwa B — podwojenia „Duplicate” (pewność: wysoka)

`bb · cc · dd · ff · gg · ll · mm · nn · pp · rr · ss · tt` — **12** pozycji, każda z jednym znakiem.

## Warstwa C — nulle „Nulle” (pewność: wysoka)

**8** znaków bez wartości (orientacyjnie: `oto`, `φ`, `‡‡`, `÷`, `2#`, `pp`, `qq`, `ϖ`).

## Warstwa D — sylaby i częste słowa (pewność: średnia)

`Qua · que · qui · quo · che · p̃ · q̃n · come · p̄ma · nõ · semp̄ · Li · may · ꝑffecto[?] · cõcludo[?]` — **15** pozycji:
4 sylaby `qu`+samogłoska i 11 słów: `che`, `per` (p̃), `quando` (q̃n `[?]`), `come`, `prima` (`[?]`), `non`, `sempre`, `li`,
`mai` (may), `perfecto` `[?]`, `concludo` / `concludendo` `[?]`. Każda z jednym znakiem albo złożeniem dwóch znaków.

## Warstwa E — tabela par samogłoska + spółgłoska (pewność: średnia)

Cztery wiersze, **65** pozycji = 13 spółgłosek × 5 samogłosek:

```
Ab eb ib ob ub  ac ec ic oc uc  ad ed id od ud  af ef if
of uf  ag eg ig og ug  al el il ol ul  am em im om um
An en in on un  ap ep ip op up  aq eq iq oq uq  ar er ir
or ur  as es is os us  at et it ot ut
```

Spółgłoski: `b c d f g l m n p q r s t`. Układ **wspólna baza spółgłoski + znak samogłoski** (litera samogłoski albo
kropki/kreska nad bazą) wyraźny dla `g` (baza ~`b`), `l` (~`n`), `n` (~`p`), `p` (~`c`), `q` (~`m`), `r` (~`2`),
`s` (~`4`), `t` (~`9`); dla `f` prawdopodobny (baza ~`t` `[?]`); dla `b`, `c`, `d`, `m` znaki **nie** mają jednej wspólnej
bazy (np. `ab` ~`x̄`, `eb` ~`ẋ`, `ib` ~`ℒ`, `ob` ~`on`).

## Warstwa F — nomenklator (pewność: średnia; dolna część poza kadrem)

Cztery kolumny nazw, każda z kodem z 1–3 znaków:

| kolumna 1 | kolumna 2 | kolumna 3 | kolumna 4 |
|---|---|---|---|
| Papa | Luchesi | Marchese de Mantua | Governatore |
| Imperatore | Bolognesi | Marchese de Monferrà | Italia |
| Re de Franza | S. Constantio[?] | Nave | Lombardia |
| Re Ferrando | Conte d'Urbino | Galee | Franza |
| Re de Aragona | Napoleon Orsino | Turco | Toscana |
| Re de Inghilterra | S. Roberto | Capitaneo | Reame |
| Re de Hungaria | D. Nicolò da Esti | Gente d'arme | Romagna |
| Re Renato | S.re Roberto Malatesta | Campo | Marca |
| Duca de Milano | Bartolomeo Coleone | Pace | Milano |
| Duca de Berri | S. de Imola | Liga | Roma |
| Duca de Bergogna | S. de Faenza | Guerra | Fiorenza |
| Duca de Bretagna | S. de Forlì | Pratica | Venetia |
| Duca Johanne | V. S.re[?] | Ambasciatore | Arimine |
| Duca de Ferrara | V. Celsitudine[?] | Ambasciata[?] | Ill.mo S.re mio |
| Fiorentini | Sig.re | Car(dina)le | Ill.ma S.ria[?] |
| Venetiani | Sig.ri | Car(dina)li | […] |
| Senesi[?] / […] | […] | […] | […] |

Widocznych pozycji: **≈ 63** (+ niewidoczna reszta) i 2 formuły obok tabeli: „Ill(ustrissi)mo D(omino) Duci n(ost)ro”
(kod ~`M#`) i „D(omi)no meo” (kod `[?]`).

**Struktura kodów:** pozycje jednej kategorii mają wspólny element kodu (prefiks albo sufiks) i znak rozróżniający:
- Papa / Imperatore / Re de Franza / Re Ferrando — wspólny prefiks ~`ʋ` (`ʋφ`, `ʋ#`, `ʋ+o`, `ʋᵘ`);
- Re de Aragona / Inghilterra / Hungaria / Renato — prefiks `a` (`a+o`, `a+`, `a¨`, `ã`);
- Duca de Berri / Bergogna / Bretagna / Johanne / Ferrara — wspólny sufiks ~`tφ` (`atφ`, `1tφ`, `otφ`, `utφ`, `btφ`);
  Duca de Milano — osobne słowo-kod `Sol`;
- S. Constantio / Conte d'Urbino / Napoleon Orsino / S. Roberto — sufiks ~`Lφ` (`aLφ`, `eLφ`, `HLφ`, `oLφ`);
- S. de Imola / Faenza / Forlì — prefiks `IL` (`ILφ`, `IL+`, `IL¨`);
- Fiorentini / Venetiani / Luchesi — prefiks `Λ`; Marchese de Mantua / Monferrà — prefiks `b` (`bφ`, `b+`);
- Pace / Liga / Guerra / Pratica — prefiks `u` (`uφ`, `u#`, `u:`, `u¨`); Ambasciatore / Ambasciata — prefiks `m`;
- Toscana / Reame — prefiks ~`σ`; Romagna / Marca — prefiks ~`C`.
Kody 2-znakowe przeważają; znaki rozróżniające powtarzają się między kategoriami (`φ`, `+`, `#`, `¨`, `:`).

## Co z karty przejmuje generator DIPL-15 (R14 §2), a czego nie

Przejmuje: warstwy i liczności (22 litery + `&` + `9`; 2 homofony, samogłoski 3 — jako środkowy punkt siatki; 12 podwojeń;
8 nulli; 4 sylaby `qu`+V i 11 słów; 65 par V+C w układzie baza + znak samogłoski; nomenklator ≈ 64 pozycji w kategoriach
ze wspólnym prefiksem/sufiksem kodu i kodami 2–3 znaków). Nie przejmuje: kształtów znaków, przypisań znak → litera, nazw
własnych nomenklatora (teksty jawne LAT-D i ITA-V ich praktycznie nie zawierają), ostatniego znaku skrótu warstwy A
(wartość niepewna), układu na karcie.

## Uwaga po weryfikacji faktów (2026-10-10)

Sekcja „Co przejmuje generator” upraszcza kartę: układ „baza + znak samogłoski” jest na karcie wyraźny dla 8 spółgłosek
(prawdopodobny dla `f`, nieobecny dla `b`, `c`, `d`, `m`), a generator stosuje go do wszystkich 13; kody nomenklatora na
karcie mają 1–3 znaki (np. `Sol`), w generatorze 2–3 jednostki; widocznych pozycji nomenklatora jest ≈ 63 (generator:
N_nom ∈ {64, 256}).
