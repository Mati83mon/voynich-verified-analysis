"""S8-B prototype 2 (feasibility only): oracle-segmented Naibbe, homophonic SA with a unigram-KL penalty against
degenerate many-to-one keys. Data: ITA Inferno (LM) / Purgatorio (plaintext) — not the registered calibration texts."""
from __future__ import annotations

import math
import random
import re
import sys
import time

import numpy as np
from numba import njit

sys.path.insert(0, "/home/claude/work/voynich-verified-analysis")
from analysis.paths import CONTROL_SOURCES
from controls import languages as L
from methods import substitution_solver as S
from methods.charlm import g_score, stream_from_words, train_kn
from tools.build_controls import load_naibbe_module

N_TR, N_TE = 19_136, 15_690
CHUNK = 60
NAI_ALPHA = list("abcdefghilmnopqrstuvxyz")


def dante_part(which: str) -> str:
    s = (CONTROL_SOURCES / "italian_dante_commedia.txt").read_text(encoding="utf-8")
    a, b, c, d = L.DANTE_BOUNDS
    chunk = {"inf": s[a:b], "purg": s[b:c], "par": s[c:d]}[which]
    lines = [ln for ln in chunk.splitlines()
             if not re.fullmatch(r"\s*(INFERNO|PURGATORIO|PARADISO|Inferno|Purgatorio|Paradiso|Canto [IVXLC]+)\s*", ln)]
    return "\n".join(lines)


def naibbe_truth(mod, cleaned: str, seed: int):
    random.seed(seed)

    class Cap:
        s = ""

        def write(self, x):
            self.s += x
    cap = Cap()
    toks = mod.encrypt_naibbe(cleaned, mod.naibbe_tables, mod.placeholder_to_glyph, use_78=False, pre_plaintext_file=cap)
    chunks = cap.s.split()
    assert len(chunks) == len(toks)
    pre, suf = {}, {}
    for code, gl in mod.placeholder_to_glyph.items():
        st, _, let = code.split("_")
        (pre if st == "prefix" else suf if st == "suffix" else {}).setdefault(let, set()).add(gl)
    truth = []
    for t, c in zip(toks, chunks):
        if len(c) == 1:
            truth.append([("U", t, c)])
        else:
            k = next(k for k in range(1, len(t)) if t[:k] in pre[c[0]] and t[k:] in suf[c[1]])
            truth.append([("P", t[:k], c[0]), ("S", t[k:], c[1])])
    return toks, truth


def lm_from_text(cleaned: str, chunk_letters: int = 90):
    alpha = {c: i + 1 for i, c in enumerate(NAI_ALPHA)}
    ids = [alpha[c] for c in cleaned]
    parts = [ids[i:i + chunk_letters] for i in range(0, len(ids), chunk_letters)]
    return train_kn(stream_from_words(parts), len(NAI_ALPHA) + 1), alpha


@njit(cache=True)
def _h(n):
    return n * math.log(n) if n > 0 else 0.0


@njit(cache=True)
def anneal_kl(grams, counts, ptr, ug, uc, uw, powv, key0, logp, V, order, n_iter, n_t0, seed, freq, logpu, beta, t0_scale=1.0):
    np.random.seed(seed)
    key = key0.copy()
    U = key.shape[0] - 1
    nl = np.zeros(V)
    for u in range(1, U + 1):
        nl[key[u]] += freq[u]

    def pen(nl):
        s = 0.0
        for l in range(1, V):
            s += _h(nl[l]) - nl[l] * logpu[l]
        return -beta * s
    ds = np.empty(n_t0)
    for i in range(n_t0):
        u1, l1, u2 = S._propose(U, V, False)
        if l1 < 0:
            d = S._delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
        else:
            d = S._delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
        ds[i] = abs(d)
    t0 = np.median(ds) * t0_scale
    if t0 <= 0:
        t0 = 1.0
    cur = S._total(grams, counts, key, logp, V, order) + pen(nl)
    best = cur
    best_key = key.copy()
    for it in range(n_iter):
        T = t0 * (1.0 - it / n_iter)
        u1, l1, u2 = S._propose(U, V, False)
        if l1 < 0:
            a = key[u1]
            b = key[u2]
            if a == b:
                continue
            d = S._delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
            na_new = nl[a] - freq[u1] + freq[u2]
            nb_new = nl[b] - freq[u2] + freq[u1]
        else:
            a = key[u1]
            b = l1
            if a == b:
                continue
            d = S._delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
            na_new = nl[a] - freq[u1]
            nb_new = nl[b] + freq[u1]
        dp = -beta * ((_h(na_new) - na_new * logpu[a] + _h(nb_new) - nb_new * logpu[b])
                      - (_h(nl[a]) - nl[a] * logpu[a] + _h(nl[b]) - nl[b] * logpu[b]))
        d += dp
        if d >= 0 or (T > 0 and np.random.random() < math.exp(d / T)):
            if l1 < 0:
                key[u1] = b
                key[u2] = a
            else:
                key[u1] = b
            nl[a] = na_new
            nl[b] = nb_new
            cur += d
            if cur > best:
                best = cur
                best_key[:] = key
    return best_key, best, t0


def solve_kl(train_words, lm, seeds, n_iter, beta, init=None):
    prob = S.build_problem(train_words, lm.order)
    flat = lm.flat()
    key0 = S.initial_key(prob, lm)
    if init:
        for i, u in enumerate(prob.units):
            if u in init:
                key0[i + 1] = init[u]
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    best = None
    for s in seeds:
        k, sc, _ = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv, key0,
                             flat, lm.V, lm.order, n_iter, 500, int(s), prob.unit_freq, lm.log_uni.astype(np.float64),
                             beta)
        if best is None or sc > best[1]:
            best = (k, sc)
    return {u: int(best[0][i + 1]) for i, u in enumerate(prob.units)}


def main():
    mod = load_naibbe_module()
    lm, alpha = lm_from_text(mod.clean_line(dante_part("inf")))
    pt = mod.clean_line(dante_part("purg"))
    print("LM letters", len(mod.clean_line(dante_part('inf'))), "plaintext letters", len(pt))
    toks, truth = naibbe_truth(mod, pt, 777)
    print("tokens", len(toks), "types", len(set(toks)))
    tr, te = truth[:N_TR], truth[N_TR:N_TR + N_TE]

    def units(part):
        flat = [f"{r}:{m}" for tok in part for (r, m, _) in tok]
        return [flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)]

    def letters(part):
        flat = [alpha[c] for tok in part for (_, _, c) in tok]
        return [flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)]
    utr, ute = units(tr), units(te)
    print("units", len({u for w in utr for u in w}), "letters TRAIN", sum(map(len, utr)),
          "G_truth_TEST", round(g_score(lm, S.to_stream(letters(te))), 3))
    n_iter = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
    for beta in [float(x) for x in (sys.argv[2:] or ["0", "1"])]:
        t = time.time()
        key = solve_kl(utr, lm, [11, 12, 13], n_iter, beta)
        dec = S.decrypt(ute, key, "V2", S.most_frequent_letter(lm))
        print(f"beta={beta} n_iter={n_iter} acc_TEST={S.accuracy(dec, letters(te)):.3f} "
              f"G_TEST={g_score(lm, S.to_stream(dec)):.3f} time={time.time() - t:.0f}s")
        inv = {v: k for k, v in alpha.items()}
        print("   ", "".join(inv[x] for x in dec[0]), "|", "".join(inv[x] for x in letters(te)[0]))


if __name__ == "__main__":
    main()
