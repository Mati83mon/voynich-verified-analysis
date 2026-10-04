"""S8-B prototype 11: heat-bath (Gibbs) annealing over unit->letter assignments: each sweep visits every unit in random
order and samples its letter from softmax(delta/T) over all letters (delta = LM 4-gram change + KL penalty change);
geometric cooling, then greedy sweeps to a local optimum. Compared with Metropolis SA on the hard prototype cases."""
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
def _pen_term(n, lp):
    return _h(n) - n * lp


@njit(cache=True)
def heatbath(ptr, ug, uc, uw, powv, key0, logp, V, order, n_sweeps, t0x, t_end_ratio, seed, freq, logpu, beta,
             n_greedy):
    np.random.seed(seed)
    key = key0.copy()
    U = key.shape[0] - 1
    nl = np.zeros(V)
    for u in range(1, U + 1):
        nl[key[u]] += freq[u]
    # T0 from random reassignment deltas at the start key
    ds = np.empty(500)
    for i in range(500):
        u = 1 + np.random.randint(U)
        l = 1 + np.random.randint(V - 1)
        ds[i] = abs(S._delta(ptr, ug, uc, uw, powv, key, u, l, 0, logp, V, order))
    T0 = np.median(ds) * t0x
    if T0 <= 0:
        T0 = 1.0
    d = np.empty(V)
    order_u = np.arange(1, U + 1)
    total_sweeps = n_sweeps + n_greedy
    for sw in range(total_sweeps):
        greedy = sw >= n_sweeps
        T = T0 * (t_end_ratio ** (sw / max(1, n_sweeps - 1))) if not greedy else 0.0
        np.random.shuffle(order_u)
        changed = 0
        for idx in range(U):
            u = order_u[idx]
            a = key[u]
            f = freq[u]
            base_a = _pen_term(nl[a], logpu[a]) - _pen_term(nl[a] - f, logpu[a])
            dmax = -1e300
            for l in range(1, V):
                if l == a:
                    d[l] = 0.0
                else:
                    dl = S._delta(ptr, ug, uc, uw, powv, key, u, l, 0, logp, V, order)
                    dp = -beta * ((_pen_term(nl[l] + f, logpu[l]) - _pen_term(nl[l], logpu[l])) - base_a)
                    d[l] = dl + dp
                if d[l] > dmax:
                    dmax = d[l]
            if greedy:
                best = a
                for l in range(1, V):
                    if d[l] > d[best] + 1e-9:
                        best = l
                newl = best
            else:
                s = 0.0
                for l in range(1, V):
                    d[l] = math.exp((d[l] - dmax) / T)
                    s += d[l]
                r = np.random.random() * s
                acc = 0.0
                newl = V - 1
                for l in range(1, V):
                    acc += d[l]
                    if acc >= r:
                        newl = l
                        break
            if newl != a:
                key[u] = newl
                nl[a] -= f
                nl[newl] += f
                changed += 1
        if greedy and changed == 0:
            break
    return key, T0


def main():
    kind, lang, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    lm, prob, okey = setup(kind, lang, seed)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    w = prob.unit_freq[1:] / prob.unit_freq[1:].sum()
    for spec in sys.argv[4:]:
        beta, init, sweeps, t0x, tend, nres = spec.split(",")
        beta, sweeps, t0x, tend, nres = float(beta), int(sweeps), float(t0x), float(tend), int(nres)
        key0 = greedy_freq_key(prob, lm) if init == "greedy" else S.initial_key(prob, lm)
        print(f"{kind} {lang} {seed} heatbath beta={beta} init={init} sweeps={sweeps} t0x={t0x} tend={tend}: "
              f"oracle {sum(objective(prob, okey, lm, beta)):.0f}", flush=True)
        for s in range(11, 11 + nres):
            t0 = time.time()
            k, T0 = heatbath(prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv, key0, lm.flat(), lm.V,
                             lm.order, sweeps, t0x, tend, s, prob.unit_freq, lm.log_uni.astype(np.float64), beta, 50)
            print(f"   restart {s}: obj {sum(objective(prob, k, lm, beta)):.0f} "
                  f"agree {float(np.sum(w * (k[1:] == okey[1:]))):.3f} T0={T0:.1f} ({time.time() - t0:.1f}s)",
                  flush=True)


if __name__ == "__main__":
    main()
