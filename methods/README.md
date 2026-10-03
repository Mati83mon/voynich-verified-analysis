# methods/ — seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`)

| plik | zadanie | co robi |
|---|---|---|
| `REVIEW.md` | A | źródłowy przegląd metod (odczyt nienadzorowany, CipherGAN, MCMC, wyżarzanie, seq2seq, HMM, PCFG, VAE/MLM, modele procesu generatywnego) i wybór dwóch metod do implementacji |
| `hmm_structure.py` | B | HMM klas słów: emisje = bigramy znaków w klasie, przejścia zależne od pozycji w wierszu (P/F/M/L) i sekcji/ręki; EM z MAP; jądro forward–backward w numbie |
| `structure_eval.py` | B | wybór K (CV na TRAIN), sześć wariantów (M0, B0, B1, B1ind, B2s, B2h), bity/token na TEST z bootstrapem, stabilność klas (ARI), kontrole NULL-SHUF-10, LABEL-PERM-10, BANANA-10 |
| `charlm.py` | C | znakowy model 4-gramowy z interpolowanym wygładzaniem Kneser–Neya; miara G |
| `substitution_solver.py` | C | wyżarzanie symulowane (Metropolis) z LM: V1 monoalfabetyczny, V2 homofoniczny, V3 pozycyjny |
| `generators.py` | D | minimalne generatory rodzin D0–D7 (w tym self-citation wg reguł Timma 2014) |
| `ppc.py` | D | cechy F1–F16 i reguła rozstrzygnięcia (≥ 13/16 cech, przewaga ≥ 2, kara złożoności) |
| `ppc_run.py` | D | dopasowanie D6 na TRAIN, replikacje, ocena |

Każdy moduł ma testy jednostkowe i syntetyczne testy kontrolne w `tests/test_series7_*.py`.
Uruchomienie całości: `python -m analysis.run_series7 --all`.
