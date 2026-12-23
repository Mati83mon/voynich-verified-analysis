# Seria 24 — wnioski: osiem dodatkowych języków naturalnych (R28)

Rejestracja `R28_SERIES24.md` (commit 613c6df) przed kodem. Bez odstępstw. Liczby: `results/series24/*.json`, tabele w
`SUMMARY_S24.md`. Twierdzenia liczbowe sprawdza `tools/s24_check_conclusions.py`. Seria 24 nie zawiera próby odczytu.

## 1. Decyzje

| profil | kalibracja | decyzja (R28 §4) |
|---|---|---|
| **H20** (17 cech) — główny | C1 97/110 (0,882; CP 0,806–0,936), błędni zwycięzcy 3/110, C2 2/150 — **zaliczona** | **ŻADNA Z BADANYCH RODZIN** |
| **W20** (13 cech) — uzupełniający | C1 92/110 (0,836), błędni 2/110, C2 1/150 — **zaliczona** | **ŻADNA Z BADANYCH RODZIN** |

Rodziny R1, R2, R3 i M3 obejmują teraz 13 języków: łacinę, włoski, niemiecki, hebrajski, arabski oraz czeski, turecki,
fiński, baskijski, starofrancuski, staroruski, wietnamski i mandaryński (pinyin). Żaden z nich, zapisany jednym
kluczem, homofonicznie, kluczami pozycyjnymi ani jednym słowem kodu na słowo, nie odtwarza profilu VMS.

## 2. Co pokazał opis ES24-1 (bez wyboru konfiguracji, bez decyzji)

- **Najbliższy z nowych języków: mandaryński w pinyinie, zapisany kluczami pozycyjnymi** (R3, z warstwą wiersza): 9/17
  cech VMS w zakresie replik. W turnieju H20 ta konfiguracja ma też najwyższą gęstość, ale z przewagą 4,50 < ln 100 i
  adekwatnością 9/17 < 13.
- Mandaryński odtwarza cechy budowy słowa: F2 VMS mieści się w zakresie 5 konfiguracji mandaryńskich (żadnej
  wietnamskiej), F4 i F19 w zakresie R3. Zakresy replik mandaryńskich są jednak szerokie (np. F2 1,40–2,59), bo
  losowy klucz silnie zmienia długość słów w glifach. Zgodność w tych cechach jest więc słabym świadectwem.
- Mandaryński **nie** odtwarza bogactwa słownika VMS: TTR 0,288 wobec 0,148–0,165, udział hapaksów 0,672 wobec
  0,525–0,571, bo sylab jest za mało. Nie odtwarza też zależności i podobieństwa słów (F8, F11, F12, F16).
- Wietnamski, mimo jednosylabowych słów, pasuje słabo (3/17). Najlepsza konfiguracja w ogóle to M5 (szyfr słowny z
  tablic) dla niemieckiego i włoskiego: 11/17, ta sama co w serii 20.

## 3. Co z tego wynika (w granicach danych)

1. Scenariusz „zwykły język w nieznanym piśmie” przy prostym zapisie (litera → ciąg glifów, także pozycyjnie albo
   homofonicznie, albo słowo → kod) nie pasuje dla żadnego z 13 języków.
2. Budowa słowa VMS jest zgodna z zapisem sylab języka jednosylabowego, ale słownik VMS jest dużo bogatszy niż zbiór
   sylab. Słowa VMS musiałyby więc nieść więcej niż jedną sylabę albo dodatkowe znaczniki.

   To opis, nie test.

## 4. Przewidywania R28 §6

Trafione 6 z 6.

## 5. Wniosek projektu

Bez zmian: **2**. Rękopis nie został odczytany.
