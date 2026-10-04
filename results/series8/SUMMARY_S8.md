# Seria 8 (rejestracja R12) — podsumowanie liczbowe

Rejestracja `3ff24b2`, kod `13b8955`; etapy: calibrate 5410.2 s (HEAD na starcie `a89cd6a`), vms 1246.8 s (HEAD na starcie `82e21d6`), cribs 709.2 s (HEAD na starcie `49f0a40`), report 0.0 s (HEAD na starcie `b60d1a4`).

Uwaga: etap calibrate liczony w dwóch częściach: 14:23–ok. 15:15 UTC (32 przebiegi zapisane w cache, potem przerwanie sesji przez limit) i 16:26–17:57 UTC (pozostałe 78); podany czas i HEAD dotyczą drugiej części (IMPLEMENTATION_ERRORS_S8, I1). Pierwsza część startowała z HEAD 13b8955.
Uwaga: etap cribs uruchomiony dwa razy: pierwszy przebieg (18:23 UTC) przerwany ręcznie po kalibracji 7 list H-K2 z powodu wolnego przeszukiwania (odchylenie D9); podany czas dotyczy drugiego przebiegu (18:57 UTC).

**Wniosek 2: „Metoda wykrywa strukturę/statystykę, ale nie daje odczytu”.**

## A. Dekoder szyfru rozwlekłego (VD) — kalibracja (przed VMS)

CER_TEST = błąd znakowy odszyfrowania TEST kluczem z TRAIN (wyrównanie po tokenach), 5 ziaren; (a) CER ≤ 0,20 w ≥ 4/5 ziaren dla każdej rodziny szyfru języka; (b) min G_TEST udanych przebiegów > max G_TEST przebiegów zerowych; τ = środek. VMS tylko, gdy zaliczony LAT lub ITA.

| język | rodzina | CER_TEST (ziarna 1–5) | udane | G_TEST (ziarna 1–5) |
|---|---|---|---|---|
| łacina | K4 | 0,068, 0,067, 0,074, 0,065, 0,063 | 5/5 | 0,212, 0,215, 0,199, 0,218, 0,247 |
| łacina | K5 | 0,036, 0,036, 0,034, 0,058, 0,031 | 5/5 | 0,320, 0,327, 0,332, 0,251, 0,332 |
| włoski | K4 | 0,080, 0,060, 0,063, 0,053, 0,061 | 5/5 | 0,677, 0,784, 0,742, 0,782, 0,751 |
| włoski | K5 | 0,019, 0,014, 0,021, 0,015, 0,026 | 5/5 | 0,995, 1,041, 0,985, 1,047, 0,984 |
| niemiecki | K4 | 0,809, 0,846, 0,863, 0,860, 0,880 | 0/5 | 0,028, −0,034, −0,020, 0,009, 0,020 |
| niemiecki | K5 | 0,825, 0,821, 0,842, 0,835, 0,850 | 0/5 | 0,017, 0,005, 0,021, −0,048, −0,049 |
| hebrajski | K5 | 0,074, 0,075, 0,540, 0,089, 0,522 | 3/5 | 0,247, 0,235, 0,046, 0,224, 0,057 |
| arabski | K5 | 0,030, 0,039, 0,033, 0,036, 0,033 | 5/5 | 0,420, 0,379, 0,424, 0,399, 0,409 |

| język | (a) | min G udanych | max G zerowych | (b) | τ | zalicza | zastosowany do VMS |
|---|---|---|---|---|---|---|---|
| łacina | tak | 0,199 | −0,056 | tak | 0,071 | tak | tak |
| włoski | tak | 0,677 | 0,033 | tak | 0,355 | tak | tak |
| niemiecki | nie | — | 0,121 | nie | — | nie | nie |
| hebrajski | nie | 0,224 | 0,252 | nie | — | nie | nie |
| arabski | tak | 0,379 | 0,045 | tak | 0,212 | tak | tak |

### Przebiegi zerowe (G_TEST)

BANANA-V — losowe tokeny o długościach i rozkładzie glifów VMS; NAT — niezaszyfrowany tekst jawny kalibracji jako tokeny; NAI-R, NAI-L — Naibbe łaciny (zerowe dla ℓ ≠ LAT); WL-Kx-ℓ′ — szyfr Kx innego języka ℓ′; SCR-Kx — szyfr Kx języka ℓ dekodowany modelem z literami przetasowanymi w słowach (G pod tym modelem).

| język | przebieg zerowy | G_TEST |
|---|---|---|
| łacina | SCR-K5 (ziarno 1) | −0,056 |
| łacina | SCR-K4 (ziarno 1) | −0,088 |
| łacina | WL-K5-ITA (ziarno 1) | −0,170 |
| łacina | WL-K4-ITA (ziarno 1) | −0,235 |
| łacina | WL-K4-DEU (ziarno 1) | −0,292 |
| łacina | WL-K5-DEU (ziarno 1) | −0,315 |
| łacina | WL-K5-ARA (ziarno 1) | −0,425 |
| łacina | WL-K5-HEB (ziarno 1) | −0,448 |
| łacina | BANANA-V (ziarno 3) | −0,809 |
| łacina | BANANA-V (ziarno 1) | −0,829 |
| łacina | BANANA-V (ziarno 2) | −1,089 |
| łacina | NAT (ziarno 1) | −1,278 |
| włoski | SCR-K5 (ziarno 1) | 0,033 |
| włoski | SCR-K4 (ziarno 1) | 0,023 |
| włoski | WL-K5-LAT (ziarno 1) | −0,094 |
| włoski | WL-K4-LAT (ziarno 1) | −0,095 |
| włoski | NAI-R (ziarno 1) | −0,114 |
| włoski | NAI-L (ziarno 1) | −0,142 |
| włoski | WL-K4-DEU (ziarno 1) | −0,163 |
| włoski | WL-K5-DEU (ziarno 1) | −0,290 |
| włoski | WL-K5-ARA (ziarno 1) | −0,375 |
| włoski | WL-K5-HEB (ziarno 1) | −0,451 |
| włoski | BANANA-V (ziarno 2) | −0,644 |
| włoski | BANANA-V (ziarno 1) | −0,739 |
| włoski | BANANA-V (ziarno 3) | −0,745 |
| włoski | NAT (ziarno 1) | −0,845 |
| niemiecki | SCR-K5 (ziarno 1) | 0,121 |
| niemiecki | SCR-K4 (ziarno 1) | 0,112 |
| niemiecki | WL-K5-ITA (ziarno 1) | 0,103 |
| niemiecki | WL-K4-ITA (ziarno 1) | 0,100 |
| niemiecki | NAI-R (ziarno 1) | 0,081 |
| niemiecki | WL-K5-LAT (ziarno 1) | 0,045 |
| niemiecki | WL-K4-LAT (ziarno 1) | −0,025 |
| niemiecki | NAI-L (ziarno 1) | −0,109 |
| niemiecki | WL-K5-ARA (ziarno 1) | −0,116 |
| niemiecki | WL-K5-HEB (ziarno 1) | −0,141 |
| niemiecki | BANANA-V (ziarno 2) | −0,958 |
| niemiecki | BANANA-V (ziarno 3) | −1,159 |
| niemiecki | NAT (ziarno 1) | −1,221 |
| niemiecki | BANANA-V (ziarno 1) | −1,300 |
| hebrajski | WL-K5-ITA (ziarno 1) | 0,252 |
| hebrajski | NAI-R (ziarno 1) | 0,240 |
| hebrajski | WL-K4-ITA (ziarno 1) | 0,230 |
| hebrajski | WL-K4-LAT (ziarno 1) | 0,229 |
| hebrajski | WL-K5-LAT (ziarno 1) | 0,225 |
| hebrajski | NAI-L (ziarno 1) | 0,163 |
| hebrajski | WL-K4-DEU (ziarno 1) | 0,138 |
| hebrajski | WL-K5-DEU (ziarno 1) | 0,088 |
| hebrajski | SCR-K5 (ziarno 1) | 0,048 |
| hebrajski | WL-K5-ARA (ziarno 1) | 0,044 |
| hebrajski | NAT (ziarno 1) | −0,124 |
| hebrajski | BANANA-V (ziarno 2) | −0,282 |
| hebrajski | BANANA-V (ziarno 3) | −0,301 |
| hebrajski | BANANA-V (ziarno 1) | −0,326 |
| arabski | NAI-R (ziarno 1) | 0,045 |
| arabski | WL-K4-LAT (ziarno 1) | 0,034 |
| arabski | WL-K4-ITA (ziarno 1) | 0,034 |
| arabski | SCR-K5 (ziarno 1) | 0,032 |
| arabski | WL-K5-ITA (ziarno 1) | 0,024 |
| arabski | WL-K5-LAT (ziarno 1) | 0,003 |
| arabski | WL-K5-DEU (ziarno 1) | −7,9·10⁻⁴ |
| arabski | WL-K4-DEU (ziarno 1) | −0,002 |
| arabski | NAI-L (ziarno 1) | −0,006 |
| arabski | WL-K5-HEB (ziarno 1) | −0,062 |
| arabski | BANANA-V (ziarno 3) | −0,785 |
| arabski | BANANA-V (ziarno 2) | −0,878 |
| arabski | BANANA-V (ziarno 1) | −0,935 |
| arabski | NAT (ziarno 1) | −1,159 |

Opisowo (dodatnie): Naibbe łaciny z LM łaciny — NAI-R: G_TEST = 0,187; NAI-L: G_TEST = −0,073.

Czas jednego przebiegu VD: mediana 171 s (min 24, max 297).

## A. VD na VMS

| język | G_TEST ZL3b (ziarna 1–5) | G_TEST IT2a | V1 | zgodność odszyfrowań (średnia) | V2 | V3 | V4 | V5 |
|---|---|---|---|---|---|---|---|---|
| łacina | −0,488, −0,480, −0,478, −0,486, −0,523 | −0,450, −0,470, −0,500, −0,500, −0,485 | nie | 0,313 | nie | nie | nie | — |
| włoski | −0,366, −0,381, −0,316, −0,330, −0,337 | −0,358, −0,317, −0,354, −0,342, −0,312 | nie | 0,254 | nie | nie | nie | — |
| arabski | −0,290, −0,185, −0,261, −0,298, −0,207 | −0,274, −0,261, −0,359, −0,304, −0,188 | nie | 0,228 | nie | nie | nie | — |

## B. Criby z wnętrza manuskryptu

### Inwentarz

Etykiety zodiaku: 299 (z nieczytelnym tokenem: 6 w ZL3b). Strony z „key-like sequence”: f116v, f1r, f49v, f57v, f58r, f66r, f76r. Strony z pismem obcym/niewoynichowym: f116v, f17r, f1r, f57v, f66r, f66v, f86v3.

### H-K1 — etykiety zodiaku jako stały kod dni

| transliteracja | etykiet | S1 | S1 zero (średnia) | S1 zero (kwantyl 0,99) | p_high | S2 (suma, pary 30-etykietowe) |
|---|---|---|---|---|---|---|
| ZL3b | 293 | 0,188 | 0,230 | 0,300 | 0,9319 | 6 (10 par) |
| IT2a | 295 | 0,156 | 0,224 | 0,288 | 0,9932 | 2 (15 par) |

Mapa mechanizmów (liczebniki porządkowe dni, 20 replik): K1: S1 średnio 1,000 [1,000; 1,000]; K2: S1 średnio 0,003 [0,000; 0,014]; K4: S1 średnio 3,4·10⁻⁴ [0,000; 0,007].

**Decyzja H-K1: ODRZUCONA.**

Etykiety występujące przy ≥ 2 znakach (ZL3b; ×N = łączna liczba wystąpień przy wszystkich znakach): `oeedy` ×2, `oeeodaiin` ×2, `okal` ×4, `okalar` ×2, `okaldy` ×2, `okaly` ×4, `okam` ×2, `okaram` ×2, `okary` ×2, `okeey` ×2, `okeey.ary` ×2, `okeody` ×3, `okeoly` ×2, `okeos` ×2, `oky` ×3, `okydy` ×2, `otal` ×2, `otalaiin` ×2, `otaldar` ×2, `otaly` ×5, `otaraldy` ×2, `otedy` ×2, `ykeedy` ×2.

### H-K2 — izomorfy nazw znaków/miesięcy

Kalibracja (strony syntetyczne, 20 replik):

| lista | P1 (crib na 10 stronach, K1) | P2 (5 stron) | N1 (bez cribu) | B1-K2 | B1-K4 | zalicza |
|---|---|---|---|---|---|---|
| GLOSS | 20/20 | 20/20 | 0/20 | 5/20 | 0/20 | tak |
| LAT-S | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | tak |
| LAT-M | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | tak |
| ITA-S | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | tak |
| ITA-M | 20/20 | 20/20 | 0/20 | 1/20 | 0/20 | tak |
| DEU-S | 20/20 | 20/20 | 0/20 | 10/20 | 0/20 | tak |
| DEU-M | 20/20 | 20/20 | 0/20 | 12/20 | 0/20 | tak |
| HEB-S | 20/20 | 4/20 | 0/20 | 1/20 | — | tak |
| HEB-M | 20/20 | 6/20 | 0/20 | 0/20 | — | tak |
| ARA-S | 20/20 | 0/20 | 0/20 | 0/20 | — | tak |

VMS (listy po kalibracji):

| lista | jednostki | M ZL3b | p ZL3b | p Holm | M IT2a | p IT2a | dodatnia |
|---|---|---|---|---|---|---|---|
| GLOSS | U1 | 3 | 0,4290 | 1,0000 | 3 | 0,5340 | nie |
| GLOSS | U2 | 2 | 1,0000 | 1,0000 | 3 | 0,6475 | nie |
| LAT-S | U1 | 2 | 0,9930 | 1,0000 | 2 | 0,9936 | nie |
| LAT-S | U2 | 2 | 1,0000 | 1,0000 | 2 | 1,0000 | nie |
| LAT-M | U1 | 1 | 1,0000 | 1,0000 | 1 | 1,0000 | nie |
| LAT-M | U2 | 1 | 1,0000 | 1,0000 | 1 | 1,0000 | nie |
| ITA-S | U1 | 1 | 1,0000 | 1,0000 | 1 | 1,0000 | nie |
| ITA-S | U2 | 2 | 0,4554 | 1,0000 | 1 | 1,0000 | nie |
| ITA-M | U1 | 2 | 0,7510 | 1,0000 | 2 | 0,5799 | nie |
| ITA-M | U2 | 2 | 0,6512 | 1,0000 | 2 | 0,6249 | nie |
| DEU-S | U1 | 2 | 1,0000 | 1,0000 | 2 | 1,0000 | nie |
| DEU-S | U2 | 2 | 1,0000 | 1,0000 | 2 | 1,0000 | nie |
| DEU-M | U1 | 3 | 0,9195 | 1,0000 | 3 | 0,9517 | nie |
| DEU-M | U2 | 3 | 0,9966 | 1,0000 | 3 | 0,9964 | nie |
| HEB-S | U1 | 4 | 0,5023 | 1,0000 | 4 | 0,3772 | nie |
| HEB-S | U2 | 4 | 0,5816 | 1,0000 | 4 | 0,5885 | nie |
| HEB-M | U1 | 4 | 0,9704 | 1,0000 | 4 | 0,9911 | nie |
| HEB-M | U2 | 3 | 1,0000 | 1,0000 | 4 | 0,9587 | nie |
| ARA-S | U1 | 4 | 0,3118 | 1,0000 | 4 | 0,4578 | nie |
| ARA-S | U2 | 4 | 0,9115 | 1,0000 | 4 | 0,9226 | nie |

### H-K3 — criby w odszyfrowaniu VD

Nieliczony: żaden język nie spełnił V1–V5 (R12 §4.4).

## Mapa warunków „Astra”

| warunek | Enigma MVUEH | ADFGVX 1918 | VMS po serii 8 |
|---|---|---|---|
| mechanizm znany (skończona przestrzeń kluczy, symulator) | tak (Enigma) | tak (ADFGVX) | nie: rodzina Naibbe badana jako hipoteza; VD skalibrowany dla LAT, ITA, ARA; V1 na VMS: LAT=nie, ITA=nie, ARA=nie |
| crib w znanym miejscu | ROSENOW ROSENOW | klucz z akt | nie: H-K1 ODRZUCONA, H-K2 dodatnie: żadne |
| weryfikator niezależny | jednoznaczny tekst niemiecki | dziennik HMS Canterbury | nie: brak zapisu zewnętrznego; H-K3 nieliczony (żadne ℓ nie spełniło V1–V5) |
| język tekstu jawnego znany | niemiecki | niemiecki | nie: 5 kandydatów (LAT, ITA, DEU, HEB, ARA), żaden nie potwierdzony |
| metadane (data, nadawca, sieć) | tak | tak | częściowo: datowanie pergaminu i proweniencja, bez treści |

