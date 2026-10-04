"""S8-B prototype 7: diagnose ARA K5 failures — objective of the found key vs an oracle key (search vs model problem)."""
from __future__ import annotations

import contextlib
import io
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto4 import cer, chunked, decode, seg_new, stream, units_of, morphs
from proto6 import k5_encrypt, k5_tables
from proto_seg import MDLSeg
from proto_verbose2 import N_TE, N_TR, S, anneal_kl, g_score, load_naibbe_module, stream_from_words, train_kn
from controls import languages as L


def objective(prob, key, lm, beta):
    lp = S._total(prob.grams, prob.counts, key, lm.flat(), lm.V, lm.order)
    nl = np.zeros(lm.V)
    for u in range(1, prob.U + 1):
        nl[key[u]] += prob.unit_freq[u]
    pen = 0.0
    for l in range(1, lm.V):
        if nl[l] > 0:
            pen += nl[l] * np.log(nl[l]) - nl[l] * lm.log_uni[l]
    return lp, -beta * pen


def main():
    lang = sys.argv[1]
    seed = int(sys.argv[2])
    n_iter = int(sys.argv[3])
    beta = float(sys.argv[4])
    mod = load_naibbe_module()
    words = list(L.lm_corpus(lang))
    h = len(words) // 2
    alpha = L.alphabet(lang)
    aid = {c: i + 1 for i, c in enumerate(alpha)}
    lm_txt = [aid[c] for c in "".join(words[:h])]
    lm = train_kn(stream_from_words([lm_txt[i:i + 90] for i in range(0, len(lm_txt), 90)]), len(alpha) + 1)
    rng = np.random.default_rng(seed)
    tab = k5_tables(alpha, rng, mod)
    toks, truth = k5_encrypt("".join(words[h:]), tab, rng)
    trt = toks[:N_TR]
    m = MDLSeg(Counter(trt), 20, lex_weight=1.0)
    with contextlib.redirect_stdout(io.StringIO()):
        seg = dict(m.fit(15, 1, init="rand"))
    utr = units_of(trt, lambda t: seg[t])
    prob = S.build_problem(chunked(utr), lm.order)
    # oracle key: majority true letter for each unit, from tokens whose segmentation length matches the truth
    votes = defaultdict(Counter)
    for us, tt in zip(utr, truth[:N_TR]):
        if len(us) == len(tt):
            for u, c in zip(us, tt):
                votes[u][aid[c]] += 1
    fb = S.most_frequent_letter(lm)
    okey = np.zeros(prob.U + 1, dtype=np.int64)
    for i, u in enumerate(prob.units):
        okey[i + 1] = votes[u].most_common(1)[0][0] if votes[u] else fb
    print("oracle key objective (LM, pen):", [round(x) for x in objective(prob, okey, lm, beta)])
    key0 = S.initial_key(prob, lm)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    for s in (11, 12, 13, 14, 15):
        k, sc, t0 = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                              key0, lm.flat(), lm.V, lm.order, n_iter, 500, s, prob.unit_freq,
                              lm.log_uni.astype(np.float64), beta)
        agree = np.mean([k[i] == okey[i] for i in range(1, prob.U + 1)])
        w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
        wagree = float(np.sum(w * (k[1:] == okey[1:])))
        print(f"restart {s}: objective {[round(x) for x in objective(prob, k, lm, beta)]} T0={t0:.1f} "
              f"unit agreement {agree:.3f} token-weighted {wagree:.3f}", flush=True)
    # anneal starting from the oracle key at low temperature: does it stay?
    k, sc, t0 = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                          okey, lm.flat(), lm.V, lm.order, n_iter, 500, 99, prob.unit_freq,
                          lm.log_uni.astype(np.float64), beta)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    print(f"from oracle: objective {[round(x) for x in objective(prob, k, lm, beta)]} token-weighted agreement "
          f"{float(np.sum(w * (k[1:] == okey[1:]))):.3f}")


if __name__ == "__main__" and sys.argv[1] != "greedy":
    main()


def greedy_freq_key(prob, lm):
    """Units in decreasing frequency; each goes to the letter with the largest remaining deficit
    (expected count under the LM unigram minus count already assigned)."""
    p = np.exp(lm.log_uni[1:])
    p = p / p.sum()
    N = prob.unit_freq[1:].sum()
    deficit = p * N
    key = np.zeros(prob.U + 1, dtype=np.int64)
    for i in range(1, prob.U + 1):            # units are sorted by decreasing frequency
        l = int(np.argmax(deficit))
        key[i] = l + 1
        deficit[l] -= prob.unit_freq[i]
    return key


def main2():
    lang = sys.argv[2]
    seed = int(sys.argv[3])
    n_iter = int(sys.argv[4])
    beta = float(sys.argv[5])
    nres = int(sys.argv[6])
    mod = load_naibbe_module()
    words = list(L.lm_corpus(lang))
    h = len(words) // 2
    alpha = L.alphabet(lang)
    aid = {c: i + 1 for i, c in enumerate(alpha)}
    lm_txt = [aid[c] for c in "".join(words[:h])]
    lm = train_kn(stream_from_words([lm_txt[i:i + 90] for i in range(0, len(lm_txt), 90)]), len(alpha) + 1)
    rng = np.random.default_rng(seed)
    tab = k5_tables(alpha, rng, mod)
    toks, truth = k5_encrypt("".join(words[h:]), tab, rng)
    trt = toks[:N_TR]
    m = MDLSeg(Counter(trt), 20, lex_weight=1.0)
    with contextlib.redirect_stdout(io.StringIO()):
        seg = dict(m.fit(15, 1, init="rand"))
    utr = units_of(trt, lambda t: seg[t])
    prob = S.build_problem(chunked(utr), lm.order)
    votes = defaultdict(Counter)
    for us, tt in zip(utr, truth[:N_TR]):
        if len(us) == len(tt):
            for u, c in zip(us, tt):
                votes[u][aid[c]] += 1
    fb = S.most_frequent_letter(lm)
    okey = np.zeros(prob.U + 1, dtype=np.int64)
    for i, u in enumerate(prob.units):
        okey[i + 1] = votes[u].most_common(1)[0][0] if votes[u] else fb
    key0 = greedy_freq_key(prob, lm)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    print(f"{lang} seed {seed} beta {beta}: oracle objective {sum(objective(prob, okey, lm, beta)):.0f}; "
          f"greedy init agreement {float(np.sum(w * (key0[1:] == okey[1:]))):.3f}")
    for s in range(11, 11 + nres):
        k, sc, t0 = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                              key0, lm.flat(), lm.V, lm.order, n_iter, 500, s, prob.unit_freq,
                              lm.log_uni.astype(np.float64), beta)
        print(f"   restart {s}: objective {sum(objective(prob, k, lm, beta)):.0f} "
              f"token-weighted agreement {float(np.sum(w * (k[1:] == okey[1:]))):.3f}", flush=True)


if __name__ == "__main__" and sys.argv[1] == "greedy":
    main2()
