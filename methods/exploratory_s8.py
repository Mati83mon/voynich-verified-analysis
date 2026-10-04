"""ES8-1 (post hoc, R12 appendix): diagnosis of the DEU / HEB calibration failures. Changes no decision.

(i)   G of the true calibration TEST plaintext under LM_lang (unspaced, R12 §3.4) for the five languages;
(ii)  K4 DEU seed 1 and K5 HEB seed 3: cel_{beta=1} of the oracle key (majority true letter per unit under VD's own
      final segmentation) vs the key VD found (the run is recomputed deterministically from its label);
(iii) Jensen-Shannon distance between the letter distributions of the LM corpus and of the calibration plaintext.

    python -m methods.exploratory_s8
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

import numpy as np

from analysis.paths import RESULTS
from calibration import protocol_s8 as P
from calibration import verbose_ciphers as VC
from controls import languages as L
from methods import substitution_solver as S
from methods import verbose_decoder as VD

OUT = RESULTS / "series8" / "exploratory_es8_1.json"
CASES = (("K4", "DEU", 1), ("K5", "HEB", 3))


def js_distance(p: Counter, q: Counter) -> float:
    keys = sorted(set(p) | set(q))
    a = np.array([p.get(k, 0) for k in keys], float)
    b = np.array([q.get(k, 0) for k in keys], float)
    a, b = a / a.sum(), b / b.sum()
    m = (a + b) / 2

    def kl(x, y):
        nz = x > 0
        return float(np.sum(x[nz] * np.log2(x[nz] / y[nz])))
    return float(np.sqrt((kl(a, m) + kl(b, m)) / 2))


def oracle_case(kind: str, lang: str, s: int) -> dict:
    label = P.job_label(("cal", kind, lang, s))
    inp = VC.calibration_input(kind, lang, s)
    lm = VD.lm_s8(lang)
    mdl = VD.MDLSeg(Counter(inp.train))
    seg = mdl.fit(VD.int_seed(f"{label}|mdl"))
    fb = S.most_frequent_letter(lm)
    key0, _ = VD.solve_round0(VD.units_of(inp.train, lambda t: seg[t]), lm, label)
    VD.resegment(inp.train, seg, key0, lm, fb)
    units = VD.units_of(inp.train, lambda t: seg[t])
    key1, _ = VD.solve_round1(units, lm, key0, label)
    prob = S.build_problem(VD.chunked(units), lm.order)
    votes = defaultdict(Counter)
    for us, tt in zip(units, inp.truth_train):
        if len(us) == len(tt):
            for u, c in zip(us, tt):
                votes[u][c] += 1
    found = np.zeros(prob.U + 1, dtype=np.int64)
    oracle = np.zeros(prob.U + 1, dtype=np.int64)
    for i, u in enumerate(prob.units):
        found[i + 1] = key1[u]
        oracle[i + 1] = votes[u].most_common(1)[0][0] if votes[u] else fb
    seg_ok = sum(len(us) == len(tt) for us, tt in zip(units, inp.truth_train)) / len(units)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    dec = VD.decode(VD.units_of(inp.test, VD.Segmenter(mdl, seg)), key1, fb)
    return {"label": label, "objective_found": VD.objective(prob, found, lm, 1.0),
            "objective_oracle": VD.objective(prob, oracle, lm, 1.0),
            "search_problem": bool(VD.objective(prob, oracle, lm, 1.0) > VD.objective(prob, found, lm, 1.0)),
            "token_share_with_true_morph_count": seg_ok,
            "unit_agreement_found_vs_oracle_token_weighted": float(np.sum(w * (found[1:] == oracle[1:]))),
            "CER_test_recomputed": VD.cer(dec, inp.truth_test)}


def main() -> None:
    out = {"G_truth_test": {}, "JS_letters_lm_vs_plaintext": {}, "oracle": {}}
    for lang in L.LANGS:
        pt = L.calibration_plaintext(lang)
        idx = {c: i + 1 for i, c in enumerate(VC.alphabet(lang))}
        test_ids = [[idx[c]] for c in VC.letters_of(lang, pt.test)]
        out["G_truth_test"][lang] = VD.g_tokens(VD.lm_s8(lang), test_ids)
        out["JS_letters_lm_vs_plaintext"][lang] = js_distance(Counter(VC.letters_of(lang, L.lm_corpus(lang))),
                                                              Counter(VC.letters_of(lang, pt.train + pt.test)))
        print(lang, out["G_truth_test"][lang], out["JS_letters_lm_vs_plaintext"][lang], flush=True)
    for kind, lang, s in CASES:
        out["oracle"][f"{kind}|{lang}|{s}"] = oracle_case(kind, lang, s)
        print(kind, lang, s, out["oracle"][f"{kind}|{lang}|{s}"], flush=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
