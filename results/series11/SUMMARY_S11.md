# SUMMARY_S11 — seria 11: korekta metodologiczna po przeglądzie zewnętrznym (generowane przez `tools/make_report_s11.py`)

Rejestracja `R15_SERIES11.md` (commit 1fa7740) → kod (commit 5818d09). Etapy: regress 2026-12-07T13:20:12+00:00, coverage 2026-12-07T13:20:14+00:00, calibrate 2026-12-07T13:20:14+00:00, apply 2026-12-07T13:20:19+00:00, report 2026-12-07T13:02:49+00:00.

**Wniosek końcowy projektu po serii 11 (R15 §10): 2** — „metoda wykrywa strukturę/statystykę, ale nie daje odczytu”. Seria 11 nie zawiera próby odczytu.

## 1. Regresja (R15 A1)

Odtworzono 598 zapisanych wyników P4b/P4b-S (566 wpisów), 220 przebiegów H12 i 7 testów H5–H7 z tolerancją 1e-12: niezgodności P4b 0, H12 0, H5 0. Pierwszy przebieg zatrzymał błąd porównania (I1, `negative_results/IMPLEMENTATION_ERRORS_S11.md`).

## 2. Pokrycie przedziałów P4b (R15 A3–A5)

Generator: 4663 typów tokenów VMS TRAIN, 23 glifów krawędzi, S w [−2,428; 3,000]; szablony: {'LARGE': 1901, 'SMALL': 368} wierszy. Powtórzenia: {'line': 1000, 'strat': 500}.

| komórka (tasowanie|scenariusz|rozmiar) | ocenione | prawda adj_w / adj_a / ρ | metoda | pokr. 1-str. adj_w (dolna) | pokr. 1-str. ρ (górna) | pokr. Δ | pokr. adj_w | pokr. adj_a | pokr. ρ | odsetek reset | reset bez ilorazu |
|---|---|---|---|---|---|---|---|---|---|---|---|
| line/RESET/LARGE | 1000/1000 | 0,1870 / 0,0003 / 0,001 | Q | 0,961 | 0,993 | 0,977 | 0,943 | 0,992 | 0,992 | 1,000 | 1,000 |
| line/RESET/LARGE | 1000/1000 | 0,1870 / 0,0003 / 0,001 | P | 0,960 | 1,000 | 0,985 | 0,938 | 1,000 | 1,000 | 1,000 | 1,000 |
| line/RESET/LARGE | 1000/1000 | 0,1870 / 0,0003 / 0,001 | B | 0,959 | 0,996 | 0,984 | 0,937 | 0,995 | 0,994 | 1,000 | 1,000 |
| line/RESET/LARGE | 1000/1000 | 0,1870 / 0,0003 / 0,001 | N | 0,967 | 0,999 | 0,985 | 0,948 | 0,999 | 0,999 | 1,000 | 1,000 |
| line/RESET/LARGE | 1000/1000 | 0,1870 / 0,0003 / 0,001 | BC | 0,961 | 0,996 | 0,983 | 0,938 | 0,992 | 0,991 | 1,000 | 1,000 |
| line/RESET/SMALL | 1000/1000 | 0,1875 / −0,0002 / −0,001 | Q | 0,981 | 0,991 | 0,980 | 0,947 | 0,987 | 0,987 | 0,865 | 0,365 |
| line/RESET/SMALL | 1000/1000 | 0,1875 / −0,0002 / −0,001 | P | 0,974 | 0,993 | 0,985 | 0,945 | 0,990 | 0,992 | 0,868 | 0,348 |
| line/RESET/SMALL | 1000/1000 | 0,1875 / −0,0002 / −0,001 | B | 0,977 | 0,994 | 0,986 | 0,941 | 0,989 | 0,992 | 0,907 | 0,419 |
| line/RESET/SMALL | 1000/1000 | 0,1875 / −0,0002 / −0,001 | N | 0,981 | 0,994 | 0,990 | 0,955 | 0,992 | 0,993 | 0,879 | 0,355 |
| line/RESET/SMALL | 1000/1000 | 0,1875 / −0,0002 / −0,001 | BC | 0,957 | 0,993 | 0,980 | 0,930 | 0,982 | 0,983 | 0,857 | 0,358 |
| line/PARTIAL/LARGE | 1000/1000 | 0,1867 / 0,0533 / 0,286 | Q | 0,948 | 0,983 | 0,968 | 0,932 | 0,970 | 0,974 | 0,998 | 0,574 |
| line/PARTIAL/LARGE | 1000/1000 | 0,1867 / 0,0533 / 0,286 | P | 0,953 | 0,990 | 0,979 | 0,933 | 0,981 | 0,982 | 0,998 | 0,543 |
| line/PARTIAL/LARGE | 1000/1000 | 0,1867 / 0,0533 / 0,286 | B | 0,952 | 0,985 | 0,978 | 0,930 | 0,978 | 0,982 | 0,998 | 0,599 |
| line/PARTIAL/LARGE | 1000/1000 | 0,1867 / 0,0533 / 0,286 | N | 0,961 | 0,989 | 0,984 | 0,941 | 0,982 | 0,986 | 0,998 | 0,548 |
| line/PARTIAL/LARGE | 1000/1000 | 0,1867 / 0,0533 / 0,286 | BC | 0,951 | 0,989 | 0,975 | 0,927 | 0,972 | 0,973 | 0,998 | 0,516 |
| line/PARTIAL/SMALL | 1000/1000 | 0,1870 / 0,0535 / 0,286 | Q | 0,986 | 0,973 | 0,973 | 0,954 | 0,969 | 0,967 | 0,490 | 0,075 |
| line/PARTIAL/SMALL | 1000/1000 | 0,1870 / 0,0535 / 0,286 | P | 0,980 | 0,992 | 0,983 | 0,956 | 0,985 | 0,988 | 0,428 | 0,051 |
| line/PARTIAL/SMALL | 1000/1000 | 0,1870 / 0,0535 / 0,286 | B | 0,985 | 0,980 | 0,976 | 0,954 | 0,980 | 0,979 | 0,512 | 0,074 |
| line/PARTIAL/SMALL | 1000/1000 | 0,1870 / 0,0535 / 0,286 | N | 0,984 | 0,989 | 0,986 | 0,959 | 0,989 | 0,987 | 0,458 | 0,054 |
| line/PARTIAL/SMALL | 1000/1000 | 0,1870 / 0,0535 / 0,286 | BC | 0,972 | 0,989 | 0,974 | 0,949 | 0,979 | 0,980 | 0,393 | 0,055 |
| line/NONE/LARGE | 1000/1000 | 0,1869 / 0,1903 / 1,018 | Q | 0,952 | 0,963 | 0,947 | 0,938 | 0,949 | 0,947 | 0,000 | 0,000 |
| line/NONE/LARGE | 1000/1000 | 0,1869 / 0,1903 / 1,018 | P | 0,952 | 0,975 | 0,955 | 0,937 | 0,956 | 0,955 | 0,000 | 0,000 |
| line/NONE/LARGE | 1000/1000 | 0,1869 / 0,1903 / 1,018 | B | 0,953 | 0,969 | 0,957 | 0,938 | 0,955 | 0,952 | 0,000 | 0,000 |
| line/NONE/LARGE | 1000/1000 | 0,1869 / 0,1903 / 1,018 | N | 0,959 | 0,978 | 0,968 | 0,944 | 0,964 | 0,964 | 0,000 | 0,000 |
| line/NONE/LARGE | 1000/1000 | 0,1869 / 0,1903 / 1,018 | BC | 0,956 | 0,982 | 0,949 | 0,941 | 0,953 | 0,950 | 0,000 | 0,000 |
| line/NONE/SMALL | 1000/1000 | 0,1883 / 0,1913 / 1,016 | Q | 0,985 | 0,949 | 0,944 | 0,955 | 0,941 | 0,944 | 0,005 | 0,000 |
| line/NONE/SMALL | 1000/1000 | 0,1883 / 0,1913 / 1,016 | P | 0,979 | 0,981 | 0,973 | 0,956 | 0,966 | 0,973 | 0,001 | 0,000 |
| line/NONE/SMALL | 1000/1000 | 0,1883 / 0,1913 / 1,016 | B | 0,983 | 0,966 | 0,966 | 0,952 | 0,962 | 0,963 | 0,004 | 0,000 |
| line/NONE/SMALL | 1000/1000 | 0,1883 / 0,1913 / 1,016 | N | 0,984 | 0,979 | 0,976 | 0,963 | 0,968 | 0,975 | 0,002 | 0,000 |
| line/NONE/SMALL | 1000/1000 | 0,1883 / 0,1913 / 1,016 | BC | 0,971 | 0,991 | 0,967 | 0,951 | 0,958 | 0,969 | 0,001 | 0,000 |
| line/ZERO/LARGE | 1000/1000 | −8,9·10⁻6 / −6,6·10⁻5 / nd. (λ_w = 0) | Q | 1,000 | — | 0,987 | 0,998 | 0,989 | — | 0,000 | 0,000 |
| line/ZERO/LARGE | 1000/1000 | −8,9·10⁻6 / −6,6·10⁻5 / nd. (λ_w = 0) | P | 0,998 | — | 0,995 | 0,997 | 0,995 | — | 0,000 | 0,000 |
| line/ZERO/LARGE | 1000/1000 | −8,9·10⁻6 / −6,6·10⁻5 / nd. (λ_w = 0) | B | 0,999 | — | 0,989 | 0,998 | 0,992 | — | 0,000 | 0,000 |
| line/ZERO/LARGE | 1000/1000 | −8,9·10⁻6 / −6,6·10⁻5 / nd. (λ_w = 0) | N | 0,999 | — | 0,995 | 0,999 | 0,994 | — | 0,000 | 0,000 |
| line/ZERO/LARGE | 1000/1000 | −8,9·10⁻6 / −6,6·10⁻5 / nd. (λ_w = 0) | BC | 0,992 | — | 0,992 | 0,987 | 0,992 | — | 0,000 | 0,000 |
| line/ZERO/SMALL | 1000/1000 | 7,7·10⁻6 / 0,0002 / nd. (λ_w = 0) | Q | 0,996 | — | 0,988 | 0,992 | 0,991 | 0,988 | 0,000 | 0,000 |
| line/ZERO/SMALL | 1000/1000 | 7,7·10⁻6 / 0,0002 / nd. (λ_w = 0) | P | 0,998 | — | 0,992 | 0,995 | 0,993 | 0,992 | 0,000 | 0,000 |
| line/ZERO/SMALL | 1000/1000 | 7,7·10⁻6 / 0,0002 / nd. (λ_w = 0) | B | 0,998 | — | 0,990 | 0,990 | 0,990 | 0,944 | 0,000 | 0,000 |
| line/ZERO/SMALL | 1000/1000 | 7,7·10⁻6 / 0,0002 / nd. (λ_w = 0) | N | 0,999 | — | 0,993 | 0,995 | 0,993 | 1,000 | 0,000 | 0,000 |
| line/ZERO/SMALL | 1000/1000 | 7,7·10⁻6 / 0,0002 / nd. (λ_w = 0) | BC | 0,994 | — | 0,981 | 0,986 | 0,981 | 0,992 | 0,000 | 0,000 |
| strat/RESET/LARGE | 500/500 | 0,1875 / −9,7·10⁻5 / −5,2·10⁻4 | Q | 0,958 | 0,980 | 0,974 | 0,936 | 0,978 | 0,978 | 1,000 | 1,000 |
| strat/RESET/LARGE | 500/500 | 0,1875 / −9,7·10⁻5 / −5,2·10⁻4 | P | 0,964 | 0,992 | 0,992 | 0,940 | 0,990 | 0,990 | 1,000 | 1,000 |
| strat/RESET/LARGE | 500/500 | 0,1875 / −9,7·10⁻5 / −5,2·10⁻4 | B | 0,958 | 0,996 | 0,982 | 0,938 | 0,994 | 0,994 | 1,000 | 1,000 |
| strat/RESET/LARGE | 500/500 | 0,1875 / −9,7·10⁻5 / −5,2·10⁻4 | N | 0,964 | 0,996 | 0,992 | 0,944 | 0,994 | 0,994 | 1,000 | 1,000 |
| strat/RESET/LARGE | 500/500 | 0,1875 / −9,7·10⁻5 / −5,2·10⁻4 | BC | 0,968 | 0,994 | 0,984 | 0,940 | 0,988 | 0,990 | 1,000 | 1,000 |
| strat/RESET/SMALL | 500/500 | 0,1866 / 0,0002 / 0,001 | Q | 0,976 | 0,986 | 0,980 | 0,948 | 0,982 | 0,982 | 0,874 | 0,372 |
| strat/RESET/SMALL | 500/500 | 0,1866 / 0,0002 / 0,001 | P | 0,972 | 0,988 | 0,984 | 0,946 | 0,986 | 0,986 | 0,872 | 0,342 |
| strat/RESET/SMALL | 500/500 | 0,1866 / 0,0002 / 0,001 | B | 0,974 | 0,986 | 0,986 | 0,938 | 0,990 | 0,986 | 0,922 | 0,364 |
| strat/RESET/SMALL | 500/500 | 0,1866 / 0,0002 / 0,001 | N | 0,976 | 0,990 | 0,990 | 0,952 | 0,990 | 0,990 | 0,884 | 0,310 |
| strat/RESET/SMALL | 500/500 | 0,1866 / 0,0002 / 0,001 | BC | 0,954 | 0,992 | 0,976 | 0,934 | 0,986 | 0,984 | 0,846 | 0,360 |
| strat/PARTIAL/LARGE | 500/500 | 0,1877 / 0,0534 / 0,285 | Q | 0,970 | 0,984 | 0,980 | 0,950 | 0,980 | 0,980 | 0,998 | 0,604 |
| strat/PARTIAL/LARGE | 500/500 | 0,1877 / 0,0534 / 0,285 | P | 0,974 | 0,984 | 0,982 | 0,954 | 0,978 | 0,978 | 0,998 | 0,566 |
| strat/PARTIAL/LARGE | 500/500 | 0,1877 / 0,0534 / 0,285 | B | 0,972 | 0,980 | 0,982 | 0,942 | 0,972 | 0,976 | 0,998 | 0,614 |
| strat/PARTIAL/LARGE | 500/500 | 0,1877 / 0,0534 / 0,285 | N | 0,980 | 0,984 | 0,984 | 0,952 | 0,982 | 0,982 | 0,998 | 0,574 |
| strat/PARTIAL/LARGE | 500/500 | 0,1877 / 0,0534 / 0,285 | BC | 0,976 | 0,982 | 0,980 | 0,946 | 0,974 | 0,976 | 0,998 | 0,532 |
| strat/PARTIAL/SMALL | 500/500 | 0,1878 / 0,0532 / 0,283 | Q | 0,980 | 0,980 | 0,978 | 0,948 | 0,980 | 0,980 | 0,524 | 0,086 |
| strat/PARTIAL/SMALL | 500/500 | 0,1878 / 0,0532 / 0,283 | P | 0,970 | 0,990 | 0,982 | 0,952 | 0,986 | 0,986 | 0,466 | 0,050 |
| strat/PARTIAL/SMALL | 500/500 | 0,1878 / 0,0532 / 0,283 | B | 0,970 | 0,982 | 0,982 | 0,942 | 0,978 | 0,978 | 0,524 | 0,068 |
| strat/PARTIAL/SMALL | 500/500 | 0,1878 / 0,0532 / 0,283 | N | 0,976 | 0,990 | 0,984 | 0,956 | 0,988 | 0,986 | 0,484 | 0,044 |
| strat/PARTIAL/SMALL | 500/500 | 0,1878 / 0,0532 / 0,283 | BC | 0,956 | 0,992 | 0,970 | 0,934 | 0,984 | 0,978 | 0,410 | 0,054 |
| strat/NONE/LARGE | 500/500 | 0,1879 / 0,1912 / 1,018 | Q | 0,980 | 0,954 | 0,936 | 0,954 | 0,952 | 0,936 | 0,000 | 0,000 |
| strat/NONE/LARGE | 500/500 | 0,1879 / 0,1912 / 1,018 | P | 0,976 | 0,968 | 0,944 | 0,946 | 0,950 | 0,944 | 0,000 | 0,000 |
| strat/NONE/LARGE | 500/500 | 0,1879 / 0,1912 / 1,018 | B | 0,982 | 0,960 | 0,948 | 0,948 | 0,950 | 0,946 | 0,000 | 0,000 |
| strat/NONE/LARGE | 500/500 | 0,1879 / 0,1912 / 1,018 | N | 0,984 | 0,972 | 0,958 | 0,954 | 0,960 | 0,958 | 0,000 | 0,000 |
| strat/NONE/LARGE | 500/500 | 0,1879 / 0,1912 / 1,018 | BC | 0,978 | 0,974 | 0,946 | 0,936 | 0,944 | 0,946 | 0,000 | 0,000 |
| strat/NONE/SMALL | 500/500 | 0,1871 / 0,1890 / 1,010 | Q | 0,978 | 0,926 | 0,926 | 0,942 | 0,914 | 0,926 | 0,014 | 0,002 |
| strat/NONE/SMALL | 500/500 | 0,1871 / 0,1890 / 1,010 | P | 0,974 | 0,958 | 0,956 | 0,948 | 0,950 | 0,954 | 0,012 | 0,000 |
| strat/NONE/SMALL | 500/500 | 0,1871 / 0,1890 / 1,010 | B | 0,980 | 0,934 | 0,946 | 0,952 | 0,938 | 0,934 | 0,016 | 0,000 |
| strat/NONE/SMALL | 500/500 | 0,1871 / 0,1890 / 1,010 | N | 0,980 | 0,954 | 0,954 | 0,956 | 0,950 | 0,954 | 0,012 | 0,000 |
| strat/NONE/SMALL | 500/500 | 0,1871 / 0,1890 / 1,010 | BC | 0,958 | 0,968 | 0,946 | 0,940 | 0,950 | 0,944 | 0,004 | 0,000 |
| strat/ZERO/LARGE | 500/500 | 1,7·10⁻5 / 9,0·10⁻5 / nd. (λ_w = 0) | Q | 0,998 | — | 0,994 | 0,998 | 0,992 | 0,996 | 0,000 | 0,000 |
| strat/ZERO/LARGE | 500/500 | 1,7·10⁻5 / 9,0·10⁻5 / nd. (λ_w = 0) | P | 0,996 | — | 0,998 | 0,996 | 0,994 | 0,992 | 0,000 | 0,000 |
| strat/ZERO/LARGE | 500/500 | 1,7·10⁻5 / 9,0·10⁻5 / nd. (λ_w = 0) | B | 1,000 | — | 0,994 | 0,998 | 0,994 | 0,990 | 0,000 | 0,000 |
| strat/ZERO/LARGE | 500/500 | 1,7·10⁻5 / 9,0·10⁻5 / nd. (λ_w = 0) | N | 0,996 | — | 0,998 | 0,996 | 0,996 | 1,000 | 0,000 | 0,000 |
| strat/ZERO/LARGE | 500/500 | 1,7·10⁻5 / 9,0·10⁻5 / nd. (λ_w = 0) | BC | 0,992 | — | 0,998 | 0,988 | 0,992 | 0,984 | 0,000 | 0,000 |
| strat/ZERO/SMALL | 500/500 | 3,5·10⁻6 / −0,0002 / nd. (λ_w = 0) | Q | 1,000 | — | 0,982 | 0,998 | 0,986 | 0,326 | 0,000 | 0,000 |
| strat/ZERO/SMALL | 500/500 | 3,5·10⁻6 / −0,0002 / nd. (λ_w = 0) | P | 1,000 | — | 0,988 | 1,000 | 0,986 | 0,782 | 0,000 | 0,000 |
| strat/ZERO/SMALL | 500/500 | 3,5·10⁻6 / −0,0002 / nd. (λ_w = 0) | B | 1,000 | — | 0,988 | 1,000 | 0,984 | 0,996 | 0,000 | 0,000 |
| strat/ZERO/SMALL | 500/500 | 3,5·10⁻6 / −0,0002 / nd. (λ_w = 0) | N | 1,000 | — | 0,990 | 1,000 | 0,992 | 1,000 | 0,000 | 0,000 |
| strat/ZERO/SMALL | 500/500 | 3,5·10⁻6 / −0,0002 / nd. (λ_w = 0) | BC | 1,000 | — | 0,984 | 1,000 | 0,982 | 0,804 | 0,000 | 0,000 |


Wybór (R15 A5): Q: min pokrycie 1-str. 0,926 (rho_upper|strat|NONE|SMALL), dopuszczalna nie, średni zapas górnej granicy ρ 0,366; P: min pokrycie 1-str. 0,952 (adj_w_lower|line|NONE|LARGE), dopuszczalna tak, średni zapas górnej granicy ρ 0,392; B: min pokrycie 1-str. 0,934 (rho_upper|strat|NONE|SMALL), dopuszczalna nie, średni zapas górnej granicy ρ 0,356; N: min pokrycie 1-str. 0,954 (rho_upper|strat|NONE|SMALL), dopuszczalna tak, średni zapas górnej granicy ρ 0,381; BC: min pokrycie 1-str. 0,951 (adj_w_lower|line|PARTIAL|LARGE), dopuszczalna tak, średni zapas górnej granicy ρ 0,418. **M* = N**, status przedziału: **SKALIBROWANY**.

## 3. Kalibracja kontroli na 1000 ziarnach (R15 B)

| test | NULL-SHUF α=0,05 | NULL-SHUF α=0,01 | BANANA α=0,05 | BANANA α=0,01 | status α=0,05 | status α=0,01 |
|---|---|---|---|---|---|---|
| H1a | 55/1000 [0,042; 0,071] | 8/1000 [0,003; 0,016] | 60/1000 [0,046; 0,077] | 11/1000 [0,006; 0,020] | POTWIERDZONA | POTWIERDZONA |
| H1b | 43/1000 [0,031; 0,057] | 10/1000 [0,005; 0,018] | 44/1000 [0,032; 0,059] | 6/1000 [0,002; 0,013] | POTWIERDZONA | POTWIERDZONA |
| H1c | 61/1000 [0,047; 0,078] | 15/1000 [0,008; 0,025] | 48/1000 [0,036; 0,063] | 7/1000 [0,003; 0,014] | POTWIERDZONA | NIEROZSTRZYGNIĘTA |
| H3-first | 52/1000 [0,039; 0,068] | 12/1000 [0,006; 0,021] | 60/1000 [0,046; 0,077] | 7/1000 [0,003; 0,014] | POTWIERDZONA | NIEROZSTRZYGNIĘTA |
| H3-last | 53/1000 [0,040; 0,069] | 12/1000 [0,006; 0,021] | 50/1000 [0,037; 0,065] | 11/1000 [0,006; 0,020] | POTWIERDZONA | NIEROZSTRZYGNIĘTA |
| H4 | 171/1000 [0,148; 0,196] * | 44/1000 [0,032; 0,059] * | 51/1000 [0,038; 0,067] | 8/1000 [0,003; 0,016] | LIBERALNA | LIBERALNA |
| H12a | 80/1000 [0,064; 0,099] * | 25/1000 [0,016; 0,037] * | 1/1000 [2,5·10⁻5; 0,006] | 0/1000 [0,000; 0,004] | POTWIERDZONA | LIBERALNA |
| H12b | 3/1000 [6,2·10⁻4; 0,009] | 0/1000 [0,000; 0,004] | 2/1000 [2,4·10⁻4; 0,007] | 0/1000 [0,000; 0,004] | POTWIERDZONA | POTWIERDZONA |
| P1-sel | 45/1000 [0,033; 0,060] | 11/1000 [0,006; 0,020] | 50/1000 [0,037; 0,065] | 10/1000 [0,005; 0,018] | POTWIERDZONA | POTWIERDZONA |
| P2-sel | 58/1000 [0,044; 0,074] | 15/1000 [0,008; 0,025] | 67/1000 [0,052; 0,084] * | 8/1000 [0,003; 0,016] | POTWIERDZONA | NIEROZSTRZYGNIĘTA |
| P3-first | 52/1000 [0,039; 0,068] | 12/1000 [0,006; 0,021] | 60/1000 [0,046; 0,077] | 7/1000 [0,003; 0,014] | POTWIERDZONA | NIEROZSTRZYGNIĘTA |
| P3-last | 53/1000 [0,040; 0,069] | 12/1000 [0,006; 0,021] | 50/1000 [0,037; 0,065] | 11/1000 [0,006; 0,020] | POTWIERDZONA | NIEROZSTRZYGNIĘTA |
| P4 | 171/1000 [0,148; 0,196] * | 44/1000 [0,032; 0,059] * | 51/1000 [0,038; 0,067] | 8/1000 [0,003; 0,016] | LIBERALNA | LIBERALNA |
| P5a | 80/1000 [0,064; 0,099] * | 25/1000 [0,016; 0,037] * | 1/1000 [2,5·10⁻5; 0,006] | 0/1000 [0,000; 0,004] | POTWIERDZONA | LIBERALNA |
| P5b | 3/1000 [6,2·10⁻4; 0,009] | 0/1000 [0,000; 0,004] | 2/1000 [2,4·10⁻4; 0,007] | 0/1000 [0,000; 0,004] | POTWIERDZONA | POTWIERDZONA |
| H8b | 58/1000 [0,044; 0,074] | 8/1000 [0,003; 0,016] | 2/1000 [2,4·10⁻4; 0,007] | 0/1000 [0,000; 0,004] | POTWIERDZONA | POTWIERDZONA |
| P5a-N | 81/1000 [0,065; 0,100] * | 26/1000 [0,017; 0,038] * | 1/1000 [2,5·10⁻5; 0,006] | 0/1000 [0,000; 0,004] | POTWIERDZONA | LIBERALNA |
| P5b-N | 4/1000 [0,001; 0,010] | 0/1000 [0,000; 0,004] | 2/1000 [2,4·10⁻4; 0,007] | 0/1000 [0,000; 0,004] | POTWIERDZONA | POTWIERDZONA |


(* odsetek istotnie > α przy statusie POTWIERDZONA — odstępstwo D1.)

Ważność P4b (B2):

| kontrola|korpus | p_Δ<0,05 | p_Δ<0,01 | status p_Δ (0,01) | fałszywe reset wg metody | status reset (N) |
|---|---|---|---|---|---|
| cal/VMS | 49/1000 | 5/1000 | POTWIERDZONA | Q 0, P 0, B 0, N 0, BC 0 | POTWIERDZONA |
| cal/LAT-DIPL | 53/1000 | 14/1000 | NIEROZSTRZYGNIĘTA | Q 0, P 0, B 0, N 0, BC 0 | POTWIERDZONA |
| banana/VMS | 55/1000 | 11/1000 | POTWIERDZONA | Q 0, P 0, B 0, N 0, BC 0 | POTWIERDZONA |
| banana/LAT-DIPL | 231/1000 | 77/1000 | LIBERALNA | Q 2, P 2, B 0, N 0, BC 1 | POTWIERDZONA |


Seria 6, P5 z H12-N (D3c):

| wariant|kontrola | test | p<0,05 | p<0,01 | status (0,01) |
|---|---|---|---|---|
| HEB-L/NULL-SHUF | P5a-N | 451/1000 | 245/1000 | LIBERALNA |
| HEB-L/NULL-SHUF | P5b-N | 48/1000 | 9/1000 | POTWIERDZONA |
| HEB-L/BANANA | P5a-N | 379/1000 | 162/1000 | LIBERALNA |
| HEB-L/BANANA | P5b-N | 374/1000 | 179/1000 | LIBERALNA |
| HEB-0/NULL-SHUF | P5a-N | 427/1000 | 235/1000 | LIBERALNA |
| HEB-0/NULL-SHUF | P5b-N | 63/1000 | 22/1000 | LIBERALNA |
| HEB-0/BANANA | P5a-N | 450/1000 | 206/1000 | LIBERALNA |
| HEB-0/BANANA | P5b-N | 463/1000 | 263/1000 | LIBERALNA |
| ARA-AL/NULL-SHUF | P5a-N | 1/1000 | 0/1000 | POTWIERDZONA |
| ARA-AL/NULL-SHUF | P5b-N | 0/1000 | 0/1000 | POTWIERDZONA |
| ARA-AL/BANANA | P5a-N | 0/1000 | 0/1000 | POTWIERDZONA |
| ARA-AL/BANANA | P5b-N | 117/1000 | 40/1000 | LIBERALNA |
| ARA-0/NULL-SHUF | P5a-N | 19/1000 | 1/1000 | POTWIERDZONA |
| ARA-0/NULL-SHUF | P5b-N | 0/1000 | 0/1000 | POTWIERDZONA |
| ARA-0/BANANA | P5a-N | 0/1000 | 0/1000 | POTWIERDZONA |
| ARA-0/BANANA | P5b-N | 906/1000 | 762/1000 | LIBERALNA |


## 4. Zastosowanie M* do wszystkich wyników P4b (R15 A6–A7)

Rekordów z oceną: 598; reset wg Q: 73, wg N: 70; resetów zależnych od ilorazu (spełnia (3), nie spełnia (3′)): 4.

| źródło | jednostka | część | reset Q | reset N | ρ | górna ρ Q | górna ρ N | dolna adj_w Q | dolna adj_w N |
|---|---|---|---|---|---|---|---|---|---|
| s4-mech | VMS-HA/train | — | tak | nie | 0,237 | 0,602 | 0,901 | 0,0671 | 0,0667 |
| s4-sec | VMS-HA/train | — | tak | nie | 0,237 | 0,602 | 0,901 | 0,0671 | 0,0667 |
| s5 | deu-ref-F007/test | C1-S | tak | nie | −0,021 | 0,733 | 0,951 | 0,1201 | 0,1644 |


Odpowiedź „0 z N” (R7.2) wg N: VMS reset tak; resety w rękopisach: 3 z 96 (deu-ref-F002, deu-ref-F007, deu-ref-F281); po Holmie (B = 20 000): 3; werdykt: **nie utrzymuje się**. P4 w R5.4: REF-LAT: NIEROZSTRZYGNIĘTY, REF-ALL: NIEROZSTRZYGNIĘTY.


Trzy wielkości zależności (A8) [bity]:

| jednostka | MI surowa w wierszu | MI surowa przez granicę | nadwyżka nad niezależnością (marginesy) w / przez | p (przez, marginesy) | nadwyżka nad tasowaniem w wierszu w / przez | par w / przez |
|---|---|---|---|---|---|---|
| VMS | 0,180 | 0,056 | 0,166 / −0,009 | 0,9200 | 0,157 / −0,023 | 12821 / 1456 |
| deu-ref-F002 | 0,652 | 0,804 | 0,492 / 0,172 | 0,0005 | 0,451 / −0,140 | 4009 / 446 |
| deu-ref-F007 | 0,768 | 1,530 | 0,286 / 0,030 | 0,2009 | 0,211 / −0,061 | 2962 / 423 |
| deu-ref-F281 | 0,834 | 0,950 | 0,591 / 0,318 | 0,0005 | 0,528 / −0,053 | 3276 / 453 |
| ITA-V | 0,138 | 0,044 | 0,123 / 0,016 | 0,0020 | 0,118 / −0,063 | 13957 / 1672 |


## 5. H12 z zagnieżdżonym LOO (R15 C)

| przebieg | ΔLL pierwotne | ΔLL zagnieżdżone | b′ pierwotne | b′ zagnieżdżone | bloki |
|---|---|---|---|---|---|
| s1/VMS/F | 0,364 [0,300; 0,440] | 0,364 [0,300; 0,440] | 2048 | 2048 | 10 |
| s1/VMS/L | 0,256 [0,188; 0,334] | 0,256 [0,188; 0,334] | 4096 | 4096 | 10 |


Jednostki serii 2 (208 przebiegów): |ΔLL_N − ΔLL| mediana 0,0000, maksimum 0,0634; P5 w R5.4 wrażliwe na H12-N: tak.


Rodzina drugorzędowa serii 1 (Holm) z p wg R15: H3-first 0,0005→0,0005 (Holm 0,0050), H3-last 0,0005→0,0005 (Holm 0,0050), H11 0,0010→0,0010 (Holm 0,0080), H5b-d 0,0457→0,0287 (Holm 0,1435), H5b-s 5,3·10⁻62→1,0·10⁻4 (Holm 0,0011), H5b-o 0,7943→0,7420 (Holm 1,0000), H5b-q 0,9109→0,3715 (Holm 1,0000), H6 0,9985→0,9996 (Holm 1,0000), H7 0,9952→0,9877 (Holm 1,0000), H12a 0,0010→0,0010 (Holm 0,0080), H12b 0,0010→0,0010 (Holm 0,0080).


## 6. H5–H7: odporność testu Fishera (R15 E)

| test | n A/B | RR | p Fishera | p warstwowe (folio) | RR: bootstrap po foliach | typy A/B | RR typów | p typów |
|---|---|---|---|---|---|---|---|---|
| H5a | 228/313 | 1,050 | 0,2430 | 0,2052 | [0,928; 1,175] | 149/148 | 1,437 | 0,0030 |
| H5b-d | 280/847 | 1,053 | 0,0457 | 0,0287 | [1,005; 1,100] | 81/166 | 1,690 | 0,0003 |
| H5b-s | 251/1262 | 7,153 | 5,3·10⁻62 | 1,0·10⁻4 | [5,584; 9,146] | 107/313 | 3,343 | 4,8·10⁻7 |
| H5b-o | 200/2070 | 0,957 | 0,7943 | 0,7420 | [0,847; 1,072] | 138/559 | 2,532 | 2,8·10⁻11 |
| H5b-q | 241/1908 | 0,950 | 0,9109 | 0,3715 | [0,850; 1,047] | 101/411 | 2,035 | 5,0·10⁻6 |
| H6 | 282/723 | 0,829 | 0,9985 | 0,9996 | [0,700; 0,980] | 233/285 | 0,845 | 0,9650 |
| H7 | 256/133 | 0,836 | 0,9952 | 0,9877 | [0,714; 0,972] | 123/69 | 0,620 | 0,9985 |


## 7. Seria 4 — etykiety (R15 D1)

NIE DOTYCZY: 104, NIE POTWIERDZONO: 4.


## 8. Seria 5 — M* i swoistość bez ilorazu (R15 D2)

| jednostka | wariant | klasa R9 | klasa R15 | reset po usunięciu (M*) | swoiste wg R9.2′ (NC-R) |
|---|---|---|---|---|---|
| ITA-V/test | C1 | None | NIEINFORMATYWNY | tak | nie |
| ITA-V/test | C2 | None | NIEINFORMATYWNY | tak | nie |
| VMS/test | C1 | NIEINFORMATYWNY | NIEINFORMATYWNY | tak | nie |
| VMS/test | C2 | NIEINFORMATYWNY | NIEINFORMATYWNY | tak | nie |
| VMS/train | C1 | NIEINFORMATYWNY | NIEINFORMATYWNY | tak | nie |
| VMS/train | C2 | NIEINFORMATYWNY | NIEINFORMATYWNY | tak | nie |
| deu-ref-F002/test | C1 | NIE LIKWIDUJE | OSŁABIA | tak | tak |
| deu-ref-F002/test | C2 | NIE LIKWIDUJE | OSŁABIA | tak | tak |
| deu-ref-F002/train | C1 | NIE LIKWIDUJE | OSŁABIA | tak | tak |
| deu-ref-F002/train | C2 | NIE LIKWIDUJE | OSŁABIA | tak | tak |
| deu-ref-F007/test | C1 | None | NIE DOTYCZY | nie | nie |
| deu-ref-F007/test | C2 | None | NIE DOTYCZY | nie | nie |
| deu-ref-F281/test | C1 | NIEINFORMATYWNY | NIEINFORMATYWNY | tak | nie |
| deu-ref-F281/test | C2 | NIE LIKWIDUJE | OSŁABIA | tak | tak |
| deu-ref-F281/train | C1 | NIE LIKWIDUJE | OSŁABIA | tak | tak |
| deu-ref-F281/train | C2 | NIE LIKWIDUJE | OSŁABIA | tak | tak |

Odpowiedź R9.4 wg R15 (TEST): **NIEPOTWIERDZONA**.


## 9. Seria 6 — kontrast parowany i etykiety (R15 D3)

| pismo|test | klasa R10 | etykieta R15 | skala VMS wykluczona | D (H12-N) | p_D | D (H12 pierw.) | najgorsza kontrola (0,01) |
|---|---|---|---|---|---|---|---|
| HEB/P5a | BRAK EFEKTU | NIESKALIBROWANY | tak | 4,3·10⁻4 [−4,7·10⁻4; 0,001] | 0,1648 | 4,3·10⁻4 [−3,8·10⁻4; 0,001] | LIBERALNA |
| HEB/P5b | BRAK EFEKTU | NIESKALIBROWANY | tak | −0,003 [−0,006; −7,6·10⁻4] | 0,9960 | −0,003 [−0,007; −6,6·10⁻4] | LIBERALNA |
| ARA/P5a | EFEKT NIEALOGRAFICZNY | NIEWYKRYTY | tak | −0,003 [−0,009; 0,003] | 0,8561 | −0,003 [−0,009; 0,003] | POTWIERDZONA |
| ARA/P5b | BRAK EFEKTU | NIESKALIBROWANY | tak | −0,011 [−0,020; −0,003] | 0,9990 | −0,011 [−0,020; −0,003] | LIBERALNA |


## 10. H0 — macierze pomyłek (R15 F)

| cecha | n | TP | FP | FN | TN | czułość | CP 95% | precyzja | κ |
|---|---|---|---|---|---|---|---|---|---|
| first_is_y | 122 | 19 | 0 | 0 | 103 | 1,000 | [0,824; 1,000] | 1,000 | 1,000 |
| first_is_gallows | 122 | 32 | 1 | 0 | 89 | 1,000 | [0,891; 1,000] | 0,970 | 0,979 |
| last_is_m | 116 | 20 | 2 | 3 | 91 | 0,870 | [0,664; 0,972] | 0,909 | 0,862 |


## 11. Tabela statusów

`STATUS_TABLE.md` (67 wierszy). Liczba wierszy według etykiety: NIE DOTYCZY: 4, NIESKALIBROWANY: 5, NIESKALIBROWANY + EFEKT ≥ PROGU WYKLUCZONY: 3, NIEWYKRYTY: 14, NIEWYKRYTY + EFEKT ≥ PROGU WYKLUCZONY: 7, POZA ZAKRESEM METODY: 5, WYKRYTY: 25, ZA MAŁO DANYCH: 3, opis: 1.

