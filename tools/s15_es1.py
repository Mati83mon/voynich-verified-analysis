"""ES15-1 (post hoc, exploratory, after the series-15 VMS stage): why does K2 fail under the N-CS null?

Hypothesis written before computing: the K2 self-citation text is generated in folio order, so its page similarity
decays with folio distance across quire boundaries; if the IMG-P similarity also decays with folio distance (drawing
style drifting through the codex), allowed cross-quire pairs that are close in the codex are similar on both sides.
N-CS only shifts pages inside quire x language x hand blocks and keeps the block positions, so that shared global
drift survives in the null only partly.

Descriptive only: Spearman correlations over the allowed pairs of (a) IMG-P similarity, (b) VMS T1 similarity and
(c) T1 similarity of the K2 texts of seeds 0-19, each with the absolute folio-index distance; and the same for the
K2 seeds that raised an S-A alarm versus those that did not (from the committed cache). Output:
results/series15/es15_1.json.
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.stats import spearmanr

from analysis import run_series15 as R
from analysis import s14_imagetext as X
from analysis.paths import ROOT
from analysis.stats import rng_for

N_SEEDS = 20


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    d = R._data()
    h = d["h"]
    m = X.allowed_mask(h)
    iu = np.triu_indices(len(h["docs"]), 1)
    sel = m[iu]
    dist = np.abs(h["folio_idx"][:, None] - h["folio_idx"][None, :])[iu][sel]

    def rho(S):
        r = spearmanr(S[iu][sel], dist)
        return float(r.statistic)

    out = {"what": "ES15-1, post hoc: Spearman of pair similarity with absolute folio-index distance over allowed pairs",
           "n_pairs": int(sel.sum()), "IMG_P": rho(h["P"] @ h["P"].T), "IMG_F": rho(h["F"] @ h["F"].T),
           "IMG_B": rho(h["B"] @ h["B"].T), "VMS_T1": rho(X.text_sim(d["pages"], h["docs"]))}
    k2 = []
    for i in range(N_SEEDS):
        g = X.k2_corpus(d["corpus"], R._table(), rng_for(f"S15-K2|{i}"), f"VMS-K2-{i}")
        k2.append(rho(X.text_sim(X.page_tokens(g), h["docs"])))
    out["K2_T1_seeds_0_19"] = {"median": float(np.median(k2)), "min": float(np.min(k2)), "max": float(np.max(k2))}
    rows = [r for f in sorted((R.CACHE / "k2").glob("*.json")) for r in json.loads(f.read_text())]
    alarms = sorted(r["i"] for r in rows if r["p_A"] < 0.01)
    out["K2_S_A_alarm_seeds"] = alarms
    out["note"] = ("negative rho = similarity falls with folio distance; computed after the VMS stage, does not change "
                   "any registered decision")
    (ROOT / "results" / "series15" / "es15_1.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
