"""S8-B prototype 10: EM (forward-backward, letter-bigram HMM; Knight et al. 2006) for the homophonic unit->letter
key, random restarts; argmax key then refined by the 4-gram KL-penalised SA at low temperature."""
from __future__ import annotations

import math
import sys
import time

import numpy as np
from numba import njit

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto7 import objective
from proto9 import setup
from proto_verbose2 import S, anneal_kl
from methods.charlm import train_kn


@njit(cache=True)
def fb_em(seq, starts, A, pi, theta, n_iter, power_last):
    """seq: unit ids (1..U) concatenated; starts: chunk start offsets (len n_chunks+1).
    A[l, m] = P(m | l) over letters 1..V-1 (index 0 unused); pi[m] = P(m | boundary).
    theta[l, u] = P(u | l). Returns theta, final loglik, posterior counts C[l, u]."""
    L = A.shape[0]
    U = theta.shape[1]
    ll = 0.0
    C = np.zeros((L, U))
    for it in range(n_iter):
        C[:, :] = 0.0
        ll = 0.0
        for c in range(starts.shape[0] - 1):
            a, b = starts[c], starts[c + 1]
            n = b - a
            alpha = np.zeros((n, L))
            scale = np.zeros(n)
            u = seq[a]
            for m in range(1, L):
                alpha[0, m] = pi[m] * theta[m, u]
            s = alpha[0].sum()
            scale[0] = s
            alpha[0] /= s
            for i in range(1, n):
                u = seq[a + i]
                for m in range(1, L):
                    acc = 0.0
                    for l in range(1, L):
                        acc += alpha[i - 1, l] * A[l, m]
                    alpha[i, m] = acc * theta[m, u]
                s = alpha[i].sum()
                scale[i] = s
                alpha[i] /= s
            beta = np.ones((n, L))
            for i in range(n - 2, -1, -1):
                u = seq[a + i + 1]
                for l in range(1, L):
                    acc = 0.0
                    for m in range(1, L):
                        acc += A[l, m] * theta[m, u] * beta[i + 1, m]
                    beta[i, l] = acc / scale[i + 1]
            for i in range(n):
                u = seq[a + i]
                g = alpha[i] * beta[i]
                g /= g.sum()
                for l in range(1, L):
                    C[l, u] += g[l]
            for i in range(n):
                ll += math.log(scale[i])
        # M-step
        for l in range(1, L):
            row = C[l].sum()
            if row > 0:
                for uu in range(U):
                    theta[l, uu] = C[l, uu] / row + 1e-12
        if it >= n_iter - power_last:
            for l in range(1, L):
                for uu in range(U):
                    theta[l, uu] = theta[l, uu] ** 1.5
                row = theta[l].sum()
                theta[l] /= row
    return theta, ll, C


def em_key(prob_units_stream, starts, lm2, U, n_restarts, n_iter, seed):
    V = lm2.V
    P = np.exp(lm2.logp)                      # P[a, b] = P(b | a), 0 = boundary
    A = np.zeros((V, V))
    A[1:, 1:] = P[1:, 1:] / P[1:, 1:].sum(axis=1, keepdims=True)
    pi = np.zeros(V)
    pi[1:] = P[0, 1:] / P[0, 1:].sum()
    rng = np.random.default_rng(seed)
    best = None
    for r in range(n_restarts):
        theta = rng.dirichlet(np.ones(U + 1), size=V)
        theta[:, 0] = 1e-12
        theta /= theta.sum(axis=1, keepdims=True)
        theta, ll, C = fb_em(prob_units_stream, starts, A, pi, theta, n_iter, 0)
        if best is None or ll > best[1]:
            best = (C.copy(), ll)
    C = best[0]
    key = np.zeros(U + 1, dtype=np.int64)
    key[1:] = np.argmax(C[1:, 1:], axis=0) + 1
    return key, best[1]


def setup2(kind, lang, seed):
    import contextlib, io
    from collections import Counter, defaultdict
    from proto4 import chunked, units_of
    from proto6 import k5_encrypt, k5_tables
    from proto8 import MOD, alpha_of, halves, lm_of, norm_words
    from proto_seg import MDLSeg
    from proto_verbose2 import N_TR, naibbe_truth
    lm = lm_of(lang, halves(lang)[0], order=3 if lang == "HEB" else 4)
    lm2 = lm_of(lang, halves(lang)[0], order=2)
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
    ch = chunked(utr)
    prob = S.build_problem(ch, lm.order)
    uid = {u: i + 1 for i, u in enumerate(prob.units)}
    stream = np.array([uid[u] for w in ch for u in w], dtype=np.int64)
    starts = np.cumsum([0] + [len(w) for w in ch]).astype(np.int64)
    votes = defaultdict(Counter)
    for us, tt in zip(utr, truth[:N_TR]):
        if len(us) == len(tt):
            for u, c in zip(us, tt):
                votes[u][a[c]] += 1
    fb = S.most_frequent_letter(lm)
    okey = np.zeros(prob.U + 1, dtype=np.int64)
    for i, u in enumerate(prob.units):
        okey[i + 1] = votes[u].most_common(1)[0][0] if votes[u] else fb
    return lm, lm2, prob, okey, stream, starts


def main():
    kind, lang, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    n_restarts, n_iter = int(sys.argv[4]), int(sys.argv[5])
    beta, t0x = float(sys.argv[6]), float(sys.argv[7])
    lm, lm2, prob, okey, stream, starts = setup2(kind, lang, seed)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    t0 = time.time()
    key, ll = em_key(stream, starts, lm2, prob.U, n_restarts, n_iter, 7)
    print(f"{kind} {lang} {seed}: EM ({n_restarts}x{n_iter}) ll={ll:.0f} agree={float(np.sum(w * (key[1:] == okey[1:]))):.3f} "
          f"({time.time() - t0:.0f}s)", flush=True)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    print(f"   oracle obj {sum(objective(prob, okey, lm, beta)):.0f}; EM-key obj {sum(objective(prob, key, lm, beta)):.0f}")
    for s in (11, 12):
        k, sc, _ = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv, key,
                             lm.flat(), lm.V, lm.order, 1_000_000, 500, s, prob.unit_freq,
                             lm.log_uni.astype(np.float64), beta, t0x)
        print(f"   SA from EM (seed {s}): obj {sum(objective(prob, k, lm, beta)):.0f} "
              f"agree {float(np.sum(w * (k[1:] == okey[1:]))):.3f} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
