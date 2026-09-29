# SUMMARY_S2 — seria 2 (wygenerowane przez `tools/make_report_s2.py`, nie edytować ręcznie)

Etap TEST: 2026-09-29T00:46:45+00:00, commit przy uruchomieniu `530fef9`, SHA-256 rejestracji `ad8f185a34c3…`, czas 2777.5 s. Etap TRAIN: 2026-09-28T23:57:12+00:00 (`07c29b5`).

## 1. P1–P5 w korpusach (TEST rozstrzyga; TRAIN = ocena w próbie)

E — iloraz częstości znacznika na krawędzi do częstości we wnętrzu tych samych wierszy (znacznik wybrany na TRAIN); U — MI pozycja–glif po odjęciu biasu / H(glif); R — MI przez granicę wiersza / MI wewnątrz wiersza; ΔLL — zysk log2-wiarygodności modelu z przekształceniem krawędzi. Pozytywny = próg efektu + p Holma < 0,01 + NULL-SHUF p > 0,05 (+ BANANA-50 dla VMS i LAT-DIPL).

### VMS

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 30,30 (`g`, 44/2144) | **E = 22,30 (`g`, 45/1852)** | [12,739; 49,726] | 1,0·10⁻⁴ | 0,0007 | 1,565 (p = 0,170) | 1/50 p<0,05 (zal.) | **TAK** |
| P2-sel | E = 28,03 (`p`, 180/390) | **E = 22,44 (`p`, 151/316)** | [16,864; 32,003] | 1,0·10⁻⁴ | 0,0007 | 1,155 (p = 0,269) | 4/50 p<0,05 (zal.) | **TAK** |
| P3-first | U = 0,0525 | **U = 0,0603** | [0,052; 0,067] | 0,0005 | 0,0020 | 2,5·10⁻⁴ (p = 0,215) | 3/50 p<0,05 (zal.) | **TAK** |
| P3-last | U = 0,0423 | **U = 0,0331** | [0,027; 0,042] | 0,0005 | 0,0020 | −1,2·10⁻⁴ (p = 0,588) | 5/50 p<0,05 (zal.) | **TAK** |
| P4 | R = 0,029 (MI_w 0,193, MI_g 0,006, 1780 par) | **R = −0,052 (MI_w 0,182, MI_g −0,009, 1550 par)** | [−0,145; 0,074] | 1,0·10⁻⁴ | 0,0007 | 0,514 (p = 0,097) | 4/50 p<0,05 (zal.) | **TAK** |
| P5a | ΔLL = −0,042 (1751 tok.) | **ΔLL = 0,364 (1536 tok.)** | [0,300; 0,440] | 0,0010 | 0,0020 | 0,012 (p = 0,007) | 0/50 p<0,05 (zal.) | nie |
| P5b | ΔLL = −0,033 (2144 tok.) | **ΔLL = 0,256 (1852 tok.)** | [0,188; 0,334] | 0,0010 | 0,0020 | −0,006 (p = 0,847) | 0/50 p<0,05 (zal.) | **TAK** |

### LAT-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 2,71 (`u`, 99/4187) | **E = 2,72 (`u`, 110/3710)** | [1,905; 4,124] | 1,0·10⁻⁴ | 0,0007 | 0,829 (p = 0,577) | 4/50 p<0,05 (zal.) | nie |
| P2-sel | E = 31,79 (`E`, 5/39) | **E = 14,38 (`E`, 2/37)** | [0,000; ∞] | 0,0125 | 0,0375 | 0,000 (p = 1,000) | 1/44 p<0,05 (zal.) | nie |
| P3-first | U = 0,0059 | **U = 0,0044** | [0,003; 0,006] | 0,0005 | 0,0030 | −2,1·10⁻⁴ (p = 0,744) | 1/50 p<0,05 (zal.) | nie |
| P3-last | U = 0,0058 | **U = 0,0056** | [0,004; 0,007] | 0,0005 | 0,0030 | −5,0·10⁻⁴ (p = 0,933) | 1/50 p<0,05 (zal.) | nie |
| P4 | R = 2,800 (MI_w 0,042, MI_g 0,118, 4116 par) | **R = 2,562 (MI_w 0,047, MI_g 0,120, 3626 par)** | [1,639; 4,456] | 0,9938 | 0,9938 | 0,823 (p = 0,010) | 8/50 p<0,05 (NIEZAL.) | nie |
| P5a | ΔLL = −0,030 (4129 tok.) | **ΔLL = 0,015 (3661 tok.)** | [−0,001; 0,032] | 0,0290 | 0,0579 | −0,005 (p = 0,867) | 0/50 p<0,05 (zal.) | nie |
| P5b | ΔLL = −0,023 (4187 tok.) | **ΔLL = 0,032 (3710 tok.)** | [0,016; 0,049] | 0,0010 | 0,0040 | −0,009 (p = 0,983) | 0/50 p<0,05 (zal.) | **TAK** |

### ITA-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 4,14 (`r`, 41/1124) | **E = 3,90 (`r`, 21/811)** | [1,595; 9,355] | 1,0·10⁻⁴ | 0,0007 | 1,522 (p = 0,134) | — | **TAK** |
| P2-sel | E = 9,14 (`E`, 5/27) | **E = 2,56 (`E`, 2/21)** | [0,000; 11,046] | 0,1244 | 0,2488 | 0,000 (p = 1,000) | — | nie |
| P3-first | U = 0,0081 | **U = 0,0100** | [0,003; 0,016] | 0,0005 | 0,0030 | 5,7·10⁻⁴ (p = 0,272) | — | nie |
| P3-last | U = 0,0122 | **U = 0,0119** | [0,006; 0,019] | 0,0005 | 0,0030 | 7,0·10⁻⁴ (p = 0,281) | — | **TAK** |
| P4 | R = 2,902 (MI_w 0,046, MI_g 0,134, 1085 par) | **R = 2,282 (MI_w 0,046, MI_g 0,106, 785 par)** | [0,550; 6,016] | 1,0000 | 1,0000 | 1,917 (p = 0,768) | — | nie |
| P5a | ΔLL = −0,021 (1090 tok.) | **ΔLL = 0,033 (783 tok.)** | [−0,006; 0,080] | 0,0519 | 0,1558 | −0,027 (p = 0,947) | — | nie |
| P5b | ΔLL = −0,038 (1124 tok.) | **ΔLL = 0,111 (811 tok.)** | [0,044; 0,170] | 0,0020 | 0,0080 | −0,013 (p = 0,973) | — | **TAK** |

### IBR-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 2,73 (`u`, 49/1994) | **E = 2,04 (`u`, 44/1975)** | [1,365; 3,203] | 0,0004 | 0,0028 | 1,046 (p = 0,518) | — | nie |
| P2-sel | E = 127,14 (`E`, 15/21) | **E = 43,67 (`E`, 5/15)** | [11,278; ∞] | 0,0005 | 0,0030 | 2,000 (p = 0,273) | — | **TAK** |
| P3-first | U = 0,0056 | **U = 0,0049** | [0,002; 0,007] | 0,0005 | 0,0030 | −2,0·10⁻⁴ (p = 0,668) | — | nie |
| P3-last | U = 0,0071 | **U = 0,0056** | [0,003; 0,008] | 0,0005 | 0,0030 | 1,8·10⁻⁵ (p = 0,466) | — | nie |
| P4 | R = 1,347 (MI_w 0,068, MI_g 0,091, 1935 par) | **R = 1,135 (MI_w 0,075, MI_g 0,085, 1924 par)** | [0,484; 1,843] | 0,9998 | 0,9998 | 2,160 (p = 0,954) | — | nie |
| P5a | ΔLL = −0,026 (1950 tok.) | **ΔLL = 0,047 (1945 tok.)** | [0,007; 0,079] | 0,0120 | 0,0360 | −0,007 (p = 0,880) | — | nie |
| P5b | ΔLL = −0,027 (1994 tok.) | **ΔLL = 0,035 (1975 tok.)** | [0,004; 0,066] | 0,0130 | 0,0360 | −0,013 (p = 0,990) | — | nie |

### FRA-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 1,26 (`i`, 92/1886) | **E = 1,27 (`i`, 102/1998)** | [0,978; 1,589] | 0,0288 | 0,0864 | 0,917 (p = 0,830) | — | nie |
| P2-sel | nieokreślone | **nieokreślone** | no glyph with >= 5.0 edge tokens | — | — | — | — | nie |
| P3-first | U = 0,0047 | **U = 0,0051** | [0,003; 0,008] | 0,0005 | 0,0030 | −4,6·10⁻⁵ (p = 0,531) | — | nie |
| P3-last | U = 0,0073 | **U = 0,0091** | [0,005; 0,013] | 0,0005 | 0,0030 | 2,3·10⁻⁶ (p = 0,475) | — | nie |
| P4 | R = 1,764 (MI_w 0,050, MI_g 0,089, 1863 par) | **R = 1,612 (MI_w 0,045, MI_g 0,073, 1956 par)** | [0,604; 2,717] | 1,0000 | 1,0000 | −1,468 (p = 0,219) | — | nie |
| P5a | ΔLL = −0,031 (1859 tok.) | **ΔLL = 0,027 (1972 tok.)** | [0,005; 0,050] | 0,0110 | 0,0440 | −0,010 (p = 0,973) | — | nie |
| P5b | ΔLL = −0,030 (1886 tok.) | **ΔLL = 0,010 (1998 tok.)** | [−0,016; 0,042] | 0,2478 | 0,4955 | −0,022 (p = 1,000) | — | nie |

### DEU-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 2,25 (`ē`, 893/25320) | **E = 2,20 (`ē`, 823/24722)** | [1,952; 2,489] | 1,0·10⁻⁴ | 0,0007 | 1,009 (p = 0,907) | — | nie |
| P2-sel | E = 96,55 (`I`, 60/387) | **E = 47,01 (`I`, 49/358)** | [24,202; 142,269] | 1,0·10⁻⁴ | 0,0007 | 1,119 (p = 0,416) | — | **TAK** |
| P3-first | U = 0,0037 | **U = 0,0038** | [0,003; 0,004] | 0,0005 | 0,0025 | 7,9·10⁻⁵ (p = 0,057) | — | nie |
| P3-last | U = 0,0059 | **U = 0,0061** | [0,005; 0,007] | 0,0005 | 0,0025 | 3,8·10⁻⁵ (p = 0,245) | — | nie |
| P4 | R = 1,182 (MI_w 0,078, MI_g 0,093, 24525 par) | **R = 1,335 (MI_w 0,079, MI_g 0,106, 23945 par)** | [1,166; 1,586] | 1,0000 | 1,0000 | 0,738 (p = 0,073) | — | nie |
| P5a | ΔLL = −0,027 (24933 tok.) | **ΔLL = 0,014 (24364 tok.)** | [0,010; 0,019] | 0,0010 | 0,0030 | 5,7·10⁻⁴ (p = 0,249) | — | **TAK** |
| P5b | ΔLL = −0,034 (25320 tok.) | **ΔLL = 0,040 (24722 tok.)** | [0,033; 0,046] | 0,0010 | 0,0030 | −0,001 (p = 0,934) | — | **TAK** |

### ALL-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 2,27 (`ē`, 893/34511) | **E = 2,23 (`ē`, 823/33216)** | [1,998; 2,544] | 1,0·10⁻⁴ | 0,0007 | 1,063 (p = 0,694) | — | nie |
| P2-sel | E = 60,42 (`W`, 37/489) | **E = 26,80 (`W`, 38/443)** | [11,567; 175,335] | 1,0·10⁻⁴ | 0,0007 | 0,149 (p = 0,999) | — | **TAK** |
| P3-first | U = 0,0032 | **U = 0,0032** | [0,003; 0,004] | 0,0005 | 0,0025 | 7,1·10⁻⁶ (p = 0,434) | — | nie |
| P3-last | U = 0,0047 | **U = 0,0048** | [0,004; 0,006] | 0,0005 | 0,0025 | 8,2·10⁻⁶ (p = 0,422) | — | nie |
| P4 | R = 1,098 (MI_w 0,145, MI_g 0,159, 33524 par) | **R = 1,122 (MI_w 0,145, MI_g 0,163, 32236 par)** | [1,036; 1,241] | 1,0000 | 1,0000 | 0,938 (p = 0,001) | — | nie |
| P5a | ΔLL = −0,025 (33961 tok.) | **ΔLL = 0,020 (32725 tok.)** | [0,014; 0,026] | 0,0010 | 0,0030 | −0,004 (p = 1,000) | — | **TAK** |
| P5b | ΔLL = −0,033 (34511 tok.) | **ΔLL = 0,030 (33216 tok.)** | [0,025; 0,035] | 0,0010 | 0,0030 | −0,001 (p = 0,963) | — | **TAK** |

### MED-DIPL

| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |
|---|---|---|---|---|---|---|---|---|
| P1-sel | E = 2,18 (`n̄`, 87/4254) | **E = 1,55 (`n̄`, 64/3766)** | [1,065; 2,342] | 0,2434 | 0,2434 | 1,597 (p = 0,179) | — | nie |
| P2-sel | E = ∞ (`I`, 8/90) | **E = 13,12 (`I`, 6/80)** | [2,265; ∞] | 0,0014 | 0,0042 | 8,262 (p = 0,008) | — | nie |
| P3-first | U = 0,0034 | **U = 0,0040** | [0,002; 0,005] | 0,0005 | 0,0030 | −3,4·10⁻⁴ (p = 0,873) | — | nie |
| P3-last | U = 0,0055 | **U = 0,0054** | [0,003; 0,007] | 0,0005 | 0,0030 | 1,3·10⁻⁴ (p = 0,358) | — | nie |
| P4 | R = 0,882 (MI_w 0,202, MI_g 0,178, 4153 par) | **R = 0,894 (MI_w 0,212, MI_g 0,189, 3638 par)** | [0,674; 1,117] | 1,0·10⁻⁴ | 0,0007 | 0,829 (p = 5,0·10⁻⁴) | — | nie |
| P5a | ΔLL = −0,019 (4157 tok.) | **ΔLL = 0,018 (3682 tok.)** | [0,004; 0,032] | 0,0070 | 0,0140 | −6,5·10⁻⁴ (p = 0,468) | — | nie |
| P5b | ΔLL = −0,027 (4254 tok.) | **ΔLL = 0,045 (3766 tok.)** | [0,021; 0,076] | 0,0010 | 0,0040 | −0,005 (p = 0,641) | — | **TAK** |

## 2. Cechy opisowe (TEST)

| korpus | cecha | E / R | przedział | p | NULL / uwagi |
|---|---|---|---|---|---|
| VMS | H1b m-final (L) | E = 12,36 (257/1852) | [8,668; 17,549] | 0,0005 | — |
| VMS | H1c gallows-initial (paragraph F) | E = 10,31 (283/316) | [9,041; 12,345] | 0,0005 | — |
| LAT-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 0,92 (860/3710) | [0,846; 0,994] | 0,7621 | — |
| LAT-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 15,58 (26/37) | [8,583; 31,608] | 0,0005 | — |
| LAT-DIPL | P4 bez par po łączniku | R = 2,572 | [1,533; 4,524] | 0,9940 | 3546 par |
| LAT-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,022 | — | — | — |
| ITA-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 1,44 (63/811) | [0,941; 2,072] | 0,0190 | — |
| ITA-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 6,94 (19/21) | [3,889; 13,501] | 0,0005 | — |
| ITA-DIPL | P4 bez par po łączniku | R = 1,948 | [0,817; 4,338] | 1,0000 | 763 par |
| ITA-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,026 | — | — | — |
| IBR-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 1,06 (245/1975) | [0,899; 1,245] | 0,2754 | — |
| IBR-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 8,73 (7/15) | [2,363; 31,675] | 0,0010 | — |
| IBR-DIPL | P4 bez par po łączniku | R = 1,075 | [0,334; 1,695] | 1,0000 | 1866 par |
| IBR-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,031 | — | — | — |
| FRA-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 2,73 (164/1998) | [2,058; 3,683] | 0,0005 | — |
| FRA-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 12,27 (10/12) | [7,438; 69,034] | 0,0005 | — |
| FRA-DIPL | P4 bez par po łączniku | R = 0,896 | [−0,012; 1,874] | 1,0000 | 1796 par |
| FRA-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,080 | — | — | — |
| DEU-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 1,66 (3096/24722) | [1,561; 1,756] | 0,0005 | — |
| DEU-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 13,74 (311/358) | [11,326; 16,800] | 0,0005 | — |
| DEU-DIPL | P4 bez par po łączniku | R = 0,973 | [0,855; 1,188] | 0,9240 | 21766 par |
| DEU-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,088 | — | — | — |
| ALL-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 1,40 (4428/33216) | [1,305; 1,500] | 0,0005 | — |
| ALL-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 12,96 (373/443) | [10,919; 15,754] | 0,0005 | — |
| ALL-DIPL | P4 bez par po łączniku | R = 1,046 | [0,959; 1,173] | 1,0000 | 29737 par |
| ALL-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,075 | — | — | — |
| MED-DIPL | P1-abbr: last grapheme abbreviated (L) | E = 0,84 (696/3766) | [0,747; 1,056] | 0,0110 | — |
| MED-DIPL | P2-class: first grapheme uppercase (paragraph F) | E = 10,21 (70/80) | [6,816; 17,770] | 0,0005 | — |
| MED-DIPL | P4 bez par po łączniku | R = 0,917 | [0,686; 1,180] | 0,0010 | 3306 par |
| MED-DIPL | udział wierszy z jawnym łącznikiem na końcu | 0,088 | — | — | — |

## 3. Czy efekty VMS są wyjątkowe? (R5.4)

### REF-LAT (17 jednostek: rękopisy kwalifikujące się + korpusy zbiorcze)

| test | S_VMS | klasa | jednostek | najsilniejsza jednostka odniesienia (estymata; granica; pozytywna) | min / mediana / max estymat | jednostki ≥ VMS i pozytywne |
|---|---|---|---|---|---|---|
| P1-sel | 22,304 | **NIEROZSTRZYGNIĘTY** | 17 | lat-bnf-lat-7720 (9,691; ∞; tak) | 0,750 / 1,301 / 9,691 | — |
| P2-sel | 22,440 | **NIEROZSTRZYGNIĘTY** | 1 | LAT-DIPL (14,378; ∞; nie) | 14,378 / 14,378 / 14,378 | — |
| P3-first | 0,060 | **WYJĄTKOWY** | 17 | lat-an-ll-108a (0,016; 0,033; tak) | −0,003 / 0,008 / 0,016 | — |
| P3-last | 0,033 | **NIEROZSTRZYGNIĘTY** | 17 | lat-leipzig-ubl-758 (0,027; 0,042; tak) | −0,002 / 0,010 / 0,027 | — |
| P4 | 0,052 | **NIEROZSTRZYGNIĘTY** | 17 | lat-an-ll-125 (0,951; 19,267; nie) | −40,653 / −1,891 / 0,951 | — |
| P5a | 0,364 | **WYJĄTKOWY** | 17 | lat-an-ll-125 (0,099; 0,259; nie) | −0,100 / 0,015 / 0,099 | — |
| P5b | 0,256 | **NIEROZSTRZYGNIĘTY** | 17 | lat-berlin-hdschr-25 (0,111; 0,319; nie) | −0,061 / 0,043 / 0,111 | — |

Wyjątkowy: 2, niewyjątkowy: 0, nierozstrzygnięty: 5 → werdykt reguły R5.4: **mieszane**.

Dla P4 S = −R (większe = silniejsze zerowanie).

### REF-ALL (98 jednostek: rękopisy kwalifikujące się + korpusy zbiorcze)

| test | S_VMS | klasa | jednostek | najsilniejsza jednostka odniesienia (estymata; granica; pozytywna) | min / mediana / max estymat | jednostki ≥ VMS i pozytywne |
|---|---|---|---|---|---|---|
| P1-sel | 22,304 | **NIEWYJĄTKOWY** | 98 | deu-ref-F137 (∞; ∞; tak) | 0,621 / 2,056 / ∞ | deu-ref-F004, deu-ref-F067, deu-ref-F137, deu-ref-F304, deu-ref-F308, ita-bnf-it-481 |
| P2-sel | 22,440 | **NIEWYJĄTKOWY** | 14 | deu-ref-F001 (∞; ∞; tak) | 2,556 / 275,000 / ∞ | deu-ref-F001, deu-ref-F002, deu-ref-F070, deu-ref-F091, deu-ref-F113, deu-ref-F283 |
| P3-first | 0,060 | **NIEWYJĄTKOWY** | 98 | deu-ref-F002 (0,095; 0,106; tak) | −0,012 / 0,005 / 0,095 | deu-ref-F002 |
| P3-last | 0,033 | **NIEWYJĄTKOWY** | 98 | deu-ref-F002 (0,095; 0,108; tak) | −0,009 / 0,009 / 0,095 | deu-ref-F002, deu-ref-F092, deu-ref-F281 |
| P4 | 0,052 | **NIEROZSTRZYGNIĘTY** | 98 | ita-bnf-it-481 (8,801; 40,457; nie) | −40,653 / −1,385 / 8,801 | — |
| P5a | 0,364 | **WYJĄTKOWY** | 98 | spa-bnf-esp-65 (0,125; 0,207; tak) | −0,315 / 0,013 / 0,125 | — |
| P5b | 0,256 | **NIEWYJĄTKOWY** | 98 | ita-bnf-it-590 (0,283; 0,516; nie) | −0,194 / 0,043 / 0,283 | deu-ref-F304 |

Wyjątkowy: 1, niewyjątkowy: 5, nierozstrzygnięty: 1 → werdykt reguły R5.4: **niewyjątkowe**.

Dla P4 S = −R (większe = silniejsze zerowanie).

## 4. H8b — informacja pozycyjna z wygładzaniem przez wycofanie (R5.5)

| korpus | G TRAIN (w próbie) | **G TEST** [przedział] | p | średnia nulla | OOV TEST |
|---|---|---|---|---|---|
| VMS | 0,2888 | **0,0502** [0,041; 0,059] | 1,0·10⁻⁴ | −0,0502 | 0,167 |
| NULL-SHUF | 0,0019 | **−0,0014** [−0,002; −0,001] | 0,0400 | −0,0015 | 0,167 |
| LAT-R | 0,0487 | **0,0009** [−5,7·10⁻⁴; 0,002] | 0,1554 | 0,0006 | 0,200 |
| LAT-P | 0,0284 | **0,0012** [−2,6·10⁻⁴; 0,003] | 0,0005 | −0,0006 | 0,421 |
| ITA-V | 0,4317 | **0,1132** [0,105; 0,121] | 0,0005 | −0,0894 | 0,141 |
| NAI-P | 0,0820 | **0,0076** [0,005; 0,010] | 0,0005 | −0,0126 | 0,125 |
| NAI-V | 0,1764 | **0,0539** [0,048; 0,059] | 0,0005 | −0,0593 | 0,086 |
| NAI-R | 0,0229 | **0,0023** [0,002; 0,003] | 0,0470 | 0,0020 | 0,047 |
| LAT-DIPL | 0,0894 | **0,0005** [−0,002; 0,003] | 0,0005 | −0,0082 | 0,323 |

Kryterium VMS: G ≥ 0,05, dolna granica > 0, p < 0,01, G ≥ 2 × max(LAT-P, NAI-P, NAI-R) = 0,0151, NULL-SHUF p > 0,05 (0,040), BANANA-50 zaliczona → **NEGATYWNY**.

## 5. Naibbe-L (R5.7)

Reguły krawędzi z VMS TRAIN:

| krawędź | tokenów | λ (bez zmian, dopisanie, podmiana) | najczęstsze dopisywane | najczęstsze podmieniające |
|---|---|---|---|---|
| F | 1751 | [0.5615, 0.3364, 0.102] | [['y', 0.3043], ['d', 0.2932], ['s', 0.1404], ['t', 0.1118]] | [['s', 0.5502], ['y', 0.2633], ['o', 0.0858], ['t', 0.0491]] |
| P | 390 | [0.1358, 0.841, 0.0232] | [['p', 0.5384], ['t', 0.2622], ['k', 0.1054], ['f', 0.0339]] | [['t', 0.3646], ['f', 0.1628], ['r', 0.0893], ['q', 0.071]] |
| L | 2144 | [0.683, 0.11, 0.2069] | [['y', 0.6253], ['d', 0.1121], ['s', 0.0699], ['o', 0.0571]] | [['m', 0.7348], ['g', 0.0678], ['n', 0.0437], ['s', 0.0359]] |

| efekt | NAI-L TRAIN | **NAI-L TEST** | p | odtworzony (próg VMS) |
|---|---|---|---|---|
| H1a | E = 3,25 | **E = 3,01** | 1,0·10⁻⁴ | raport |
| H1b | E = 5,29 | **E = 5,64** | 1,0·10⁻⁴ | tak |
| H1c | E = 10,36 | **E = 11,05** | 1,0·10⁻⁴ | tak |
| H3-first | U = 0,0272 | **U = 0,0247** | 0,0005 | raport |
| H3-last | U = 0,0207 | **U = 0,0209** | 0,0005 | raport |
| H4 | R = −0,391 | **R = −0,243 [−26,105; 11,470], MI_w = 0,0017** | 0,9782 | nie |
| H12a | ΔLL = −0,450 | **ΔLL = 0,860 [0,797; 0,929]** | 0,0010 | tak |
| H12b | ΔLL = −0,400 | **ΔLL = 0,623 [0,570; 0,676]** | 0,0010 | tak |

| statystyka globalna | NAI-R | NAI-L | zmiana względna | ≤ 5% | VMS |
|---|---|---|---|---|---|
| h1 | 3,8643 | 3,8852 | 0,0054 | tak | 3,8654 |
| h2 | 1,9917 | 2,0813 | 0,0450 | tak | 2,0675 |
| mean_len | 5,2476 | 5,3099 | 0,0119 | tak | 4,9888 |
| ttr_10k | 0,2959 | 0,3506 | 0,1849 | nie | 0,2897 |
| hapax_type_share | 0,2647 | 0,4670 | 0,7638 | nie | 0,6804 |
| zipf_slope | −0,9145 | −0,8974 | 0,0186 | tak | −1,0413 |

Dopasowanie globalne zachowane: **nie**.

## 6. BANANA-50 (R5.6)

| korpus | test | ziaren | p < 0,05 | p < 0,01 | min p | mediana p | zaliczona (≤ 5) |
|---|---|---|---|---|---|---|---|
| VMS | H1a | 50 | 1 | 0 | 0,0205 | 0,585 | tak |
| VMS | H1b | 50 | 3 | 0 | 0,0420 | 0,351 | tak |
| VMS | H1c | 50 | 3 | 1 | 0,0100 | 0,519 | tak |
| VMS | P1-sel | 50 | 1 | 1 | 0,0030 | 0,431 | tak |
| VMS | P2-sel | 50 | 4 | 0 | 0,0125 | 0,417 | tak |
| VMS | P3-first | 50 | 3 | 0 | 0,0145 | 0,488 | tak |
| VMS | P3-last | 50 | 5 | 1 | 0,0075 | 0,544 | tak |
| VMS | P4 | 50 | 4 | 2 | 0,0030 | 0,601 | tak |
| VMS | P5a | 50 | 0 | 0 | 0,0930 | 0,963 | tak |
| VMS | P5b | 50 | 0 | 0 | 0,5349 | 0,982 | tak |
| VMS | H8b | 50 | 0 | 0 | 0,1694 | 0,834 | tak |
| LAT-DIPL | P1-sel | 50 | 4 | 1 | 0,0085 | 0,511 | tak |
| LAT-DIPL | P2-sel | 44 | 1 | 0 | 0,0410 | 0,611 | tak |
| LAT-DIPL | P3-first | 50 | 1 | 0 | 0,0175 | 0,509 | tak |
| LAT-DIPL | P3-last | 50 | 1 | 0 | 0,0320 | 0,496 | tak |
| LAT-DIPL | P4 | 50 | 8 | 3 | 0,0030 | 0,486 | nie |
| LAT-DIPL | P5a | 50 | 0 | 0 | 0,4784 | 0,855 | tak |
| LAT-DIPL | P5b | 50 | 0 | 0 | 0,2093 | 0,581 | tak |
| LAT-DIPL | H8b | 50 | 24 | 10 | 0,0005 | 0,064 | nie |

H1a serii 1 według tej reguły (post hoc, reguła przyjęta po obejrzeniu E1): 1/50 ziaren p < 0,05 → kontrola zaliczona.

## 7. Analizy eksploracyjne E4–E7 (NIE pre-rejestrowane, po etapie TEST; nie zmieniają żadnej decyzji)

**E4 — NULL-SHUF z 50 ziarnami** (VMS; testy, których kontrola z jednym ziarnem nie przeszła):

| test | ziaren p < 0,05 | p < 0,01 | mediana p | średnia statystyki | 95. percentyl statystyki |
|---|---|---|---|---|---|
| P5a | 3/50 | 0 | 0,422 | 0,0001 | 0,0091 |
| P5b | 0/50 | 0 | 0,895 | −0,0049 | 0,0026 |
| H8b | 2/50 | 0 | 0,490 | −0,0015 | −0,0014 |

**E5 — P4 tylko w jednostkach z MI wewnątrz wiersza ≥ 0,05 bita:** 54 z 103 jednostek; R < 0,5 w 9, górna granica przedziału R < 0,8 w **0**; kwantyle R (5/25/50/75/95%): 0,08 / 0,73 / 1,30 / 1,75 / 2,64. VMS: R = −0,052 [−0,145; 0,074].

**E6 — położenie VMS w rozkładzie 96 rękopisów (TEST):**

| test | S_VMS | mediana rękopisów | odsetek rękopisów słabszych niż VMS | rękopisów pozytywnych | najsilniejsze rękopisy |
|---|---|---|---|---|---|
| P1-sel | 22,304 | 2,026 | 0,938 (n = 96) | 29 | deu-ref-F137 (∞, n̄); deu-ref-F304 (∞, ē); deu-ref-F004 (30,225, i) |
| P2-sel | 22,440 | ∞ | 0,000 (n = 9) | 6 | deu-ref-F001 (∞, D); deu-ref-F002 (∞, I); deu-ref-F070 (∞, D) |
| P3-first | 0,060 | 0,006 | 0,979 (n = 96) | 10 | deu-ref-F002 (0,095); deu-ref-F281 (0,062); deu-ref-F092 (0,027) |
| P3-last | 0,033 | 0,009 | 0,969 (n = 96) | 32 | deu-ref-F002 (0,095); deu-ref-F281 (0,078); deu-ref-F092 (0,036) |
| P4 | 0,052 | −1,385 | 0,882 (n = 93) | 0 | ita-bnf-it-481 (8,801); spa-bnf-esp-44 (3,912); fra-bnf-fr-12554 (2,260) |
| P5a | 0,364 | 0,007 | 1,000 (n = 96) | 4 | spa-bnf-esp-65 (0,125); fra-bnf-fr-263 (0,119); deu-ref-F175 (0,114) |
| P5b | 0,256 | 0,043 | 0,979 (n = 96) | 13 | ita-bnf-it-590 (0,283); deu-ref-F304 (0,278); deu-ref-F202 (0,226) |

Profil łączny — w ilu z 7 testów rękopis osiąga wartość VMS: 0 testów: 70 rękopisów, 1 testów: 20 rękopisów, 2 testów: 5 rękopisów, 3 testów: 1 rękopisów. Najwięcej: deu-ref-F002 (Runtingerbuch) — 3 (P2-sel, P3-first, P3-last).

**E7 — długość tokenu i udział tokenów jednoglifowych wg pozycji (TEST):**

| korpus | pozycja | średnia długość | udział 1-glifowych | n |
|---|---|---|---|---|
| VMS | F | 5,416 | 0,027 | 1852 |
| VMS | I | 4,955 | 0,036 | 11933 |
| VMS | L | 4,780 | 0,027 | 1852 |
| LAT-DIPL | F | 4,475 | 0,085 | 3698 |
| LAT-DIPL | I | 4,214 | 0,136 | 23176 |
| LAT-DIPL | L | 4,445 | 0,071 | 3710 |

