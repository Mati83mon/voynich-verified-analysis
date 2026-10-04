"""S8-B prototype 9: search diagnostics for any (kind, lang, seed): oracle objective vs restarts, for several
(beta, init, n_iter) settings. Uses the MDL segmentation (first round only)."""
from __future__ import annotations

import contextlib
import io
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto4 import chunked, units_of
from proto7 import greedy_freq_key, objective
from proto8 import alpha_of, cipher, halves, lm_of
from proto_seg import MDLSeg
from proto_verbose2 import N_TR, S, anneal_kl, naibbe_truth
from proto8 import MOD, norm_words
from proto6 import k5_encrypt, k5_tables


def setup(kind, lang, seed):
    lm = lm_of(lang, halves(lang)[0], order=3 if lang == "HEB" else 4)
    _, pt_words = halves(lang)
    a = {c: i + 1 for i, c in enumerate(alpha_of(lang))}
    letters = "".join(norm_words(lang, pt_words))
    if kind == "K4":
        toks, truth = naibbe_truth(MOD, letters, seed)
        truth = [[c for (_, _, c) in tt] for tt in truth]
    else:
        rng = np.random.default_rng(seed)
        toks, truth = k5_encrypt(letters, k5_tables(alpha_of(lang), rng, MOD), rng)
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
                votes[u][a[c]] += 1
    fb = S.most_frequent_letter(lm)
    okey = np.zeros(prob.U + 1, dtype=np.int64)
    for i, u in enumerate(prob.units):
        okey[i + 1] = votes[u].most_common(1)[0][0] if votes[u] else fb
    return lm, prob, okey


def main():
    kind, lang, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    settings = [s.split(",") for s in sys.argv[4:]]       # beta,init,n_iter,nres
    lm, prob, okey = setup(kind, lang, seed)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    for beta, init, n_iter, nres, t0x in settings:
        beta, n_iter, nres, t0x = float(beta), int(n_iter), int(nres), float(t0x)
        key0 = greedy_freq_key(prob, lm) if init == "greedy" else S.initial_key(prob, lm)
        print(f"{kind} {lang} {seed} beta={beta} init={init} n_iter={n_iter} t0x={t0x}: oracle "
              f"{sum(objective(prob, okey, lm, beta)):.0f}", flush=True)
        for s in range(11, 11 + nres):
            if init == "random":
                rr = np.random.default_rng(1000 + s)
                pu = np.exp(lm.log_uni[1:]); pu /= pu.sum()
                key0 = np.zeros(prob.U + 1, dtype=np.int64)
                key0[1:] = rr.choice(np.arange(1, lm.V), size=prob.U, p=pu)
            k, sc, t0 = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                                  key0, lm.flat(), lm.V, lm.order, n_iter, 500, s, prob.unit_freq,
                                  lm.log_uni.astype(np.float64), beta, t0x)
            print(f"   restart {s}: obj {sum(objective(prob, k, lm, beta)):.0f} "
                  f"agree {float(np.sum(w * (k[1:] == okey[1:]))):.3f}", flush=True)


if __name__ == "__main__":
    main()
