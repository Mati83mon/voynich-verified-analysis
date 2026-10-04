"""S8-B prototype 13: parallel tempering (replica exchange) over unit->letter keys with the KL-penalised 4-gram objective;
compared with independent SA restarts on the hard prototype cases (K5 DEU 2, K4 LATP 777)."""
from __future__ import annotations

import math
import sys
import time

import numpy as np
from numba import njit

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto7 import greedy_freq_key, objective
from proto9 import setup
from proto_verbose2 import S, _h


@njit(cache=True)
def _pt(n, lp):
    return _h(n) - n * lp


@njit(cache=True)
def _pen_delta(nl, a, b, fa_out, fb_in, logpu, beta):
    """penalty change when letter a loses fa_out tokens and letter b gains fb_in (a != b)."""
    return -beta * ((_pt(nl[a] - fa_out, logpu[a]) - _pt(nl[a], logpu[a])) +
                    (_pt(nl[b] + fb_in, logpu[b]) - _pt(nl[b], logpu[b])))


@njit(cache=True)
def ptemper(grams, counts, ptr, ug, uc, uw, powv, key0, logp, V, order, n_rep, n_epochs, moves, t_hi_x, t_ratio,
            seed, freq, logpu, beta):
    np.random.seed(seed)
    U = key0.shape[0] - 1
    keys = np.empty((n_rep, U + 1), dtype=np.int64)
    nls = np.zeros((n_rep, V))
    cur = np.zeros(n_rep)
    for r in range(n_rep):
        keys[r] = key0
        for u in range(1, U + 1):
            nls[r, key0[u]] += freq[u]
    pen0 = 0.0
    for l in range(1, V):
        pen0 += _pt(nls[0, l], logpu[l])
    base = S._total(grams, counts, key0, logp, V, order) - beta * pen0
    for r in range(n_rep):
        cur[r] = base
    ds = np.empty(500)
    for i in range(500):
        u = 1 + np.random.randint(U)
        l = 1 + np.random.randint(V - 1)
        ds[i] = abs(S._delta(ptr, ug, uc, uw, powv, key0, u, l, 0, logp, V, order))
    t_hi = np.median(ds) * t_hi_x
    temps = np.empty(n_rep)
    for r in range(n_rep):
        temps[r] = t_hi * (t_ratio ** (r / max(1, n_rep - 1)))       # r = 0 hottest ... n_rep-1 coldest
    best = cur[0]
    best_key = key0.copy()
    acc_sw = 0
    for ep in range(n_epochs):
        for r in range(n_rep):
            T = temps[r]
            key = keys[r]
            for it in range(moves):
                u1, l1, u2 = S._propose(U, V, False)
                if l1 < 0:
                    a = key[u1]
                    b = key[u2]
                    if a == b:
                        continue
                    d = S._delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
                    # u1: a->b, u2: b->a  => letter a loses f1 gains f2; b loses f2 gains f1
                    f1 = freq[u1]
                    f2 = freq[u2]
                    na = nls[r, a] - f1 + f2
                    nb = nls[r, b] - f2 + f1
                    dp = -beta * ((_pt(na, logpu[a]) - _pt(nls[r, a], logpu[a])) +
                                  (_pt(nb, logpu[b]) - _pt(nls[r, b], logpu[b])))
                else:
                    a = key[u1]
                    b = l1
                    if a == b:
                        continue
                    d = S._delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
                    f1 = freq[u1]
                    na = nls[r, a] - f1
                    nb = nls[r, b] + f1
                    dp = -beta * ((_pt(na, logpu[a]) - _pt(nls[r, a], logpu[a])) +
                                  (_pt(nb, logpu[b]) - _pt(nls[r, b], logpu[b])))
                d += dp
                if d >= 0 or np.random.random() < math.exp(d / T):
                    if l1 < 0:
                        key[u1] = b
                        key[u2] = a
                    else:
                        key[u1] = b
                    nls[r, a] = na
                    nls[r, b] = nb
                    cur[r] += d
                    if cur[r] > best:
                        best = cur[r]
                        best_key[:] = key
        # replica exchange between neighbours
        for r in range(n_rep - 1):
            i = r + 1            # colder
            j = r                # hotter
            x = (cur[j] - cur[i]) * (1.0 / temps[i] - 1.0 / temps[j])
            if x >= 0 or np.random.random() < math.exp(x):
                tmp = keys[i].copy()
                keys[i] = keys[j]
                keys[j] = tmp
                tn = nls[i].copy()
                nls[i] = nls[j]
                nls[j] = tn
                tc = cur[i]
                cur[i] = cur[j]
                cur[j] = tc
                acc_sw += 1
    return best_key, best, t_hi, acc_sw


def main():
    kind, lang, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    lm, prob, okey = setup(kind, lang, seed)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    for spec in sys.argv[4:]:
        beta, init, n_rep, n_epochs, moves, thx, tr, nruns = spec.split(",")
        beta, n_rep, n_epochs, moves, thx, tr, nruns = (float(beta), int(n_rep), int(n_epochs), int(moves),
                                                        float(thx), float(tr), int(nruns))
        key0 = greedy_freq_key(prob, lm) if init == "greedy" else S.initial_key(prob, lm)
        print(f"{kind} {lang} {seed} PT beta={beta} init={init} reps={n_rep} epochs={n_epochs} moves={moves} "
              f"thx={thx} ratio={tr}: oracle {sum(objective(prob, okey, lm, beta)):.0f}", flush=True)
        for s in range(11, 11 + nruns):
            t0 = time.time()
            k, sc, th, nsw = ptemper(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw,
                                     powv, key0, lm.flat(), lm.V, lm.order, n_rep, n_epochs, moves, thx, tr, s,
                                     prob.unit_freq, lm.log_uni.astype(np.float64), beta)
            print(f"   run {s}: obj {sum(objective(prob, k, lm, beta)):.0f} agree "
                  f"{float(np.sum(w * (k[1:] == okey[1:]))):.3f} T_hi={th:.1f} swaps={nsw} ({time.time() - t0:.0f}s)",
                  flush=True)


if __name__ == "__main__":
    main()
