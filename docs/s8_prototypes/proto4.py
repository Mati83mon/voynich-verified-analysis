"""S8-B prototype 4: MDL segmentation -> KL-penalised homophonic SA -> LM re-segmentation rounds; TEST types segmented
with the learned lexicons; token-aligned character error rate (CER) against Naibbe truth."""
from __future__ import annotations

import math
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto_seg import MDLSeg
from proto_verbose2 import (N_TE, N_TR, S, dante_part, g_score, lm_from_text, load_naibbe_module, naibbe_truth,
                            solve_kl)

CHUNK = 60


def lev(a, b):
    if a == b:
        return 0
    m, n = len(a), len(b)
    d = list(range(n + 1))
    for i in range(1, m + 1):
        prev, d[0] = d[0], i
        for j in range(1, n + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev, d[j] = d[j], cur
    return d[n]


def morphs(t, s):
    return [("U", t)] if s == "U" else [("P", t[:s]), ("S", t[s:])]


def seg_new(m: MDLSeg, t):
    return m.best(t)          # cost-minimising option under the learned lexicons (new morphs pay lexicon cost)


def units_of(tokens, segf):
    return [[f"{r}:{x}" for r, x in morphs(t, segf(t))] for t in tokens]


def chunked(per_tok):
    flat = [u for us in per_tok for u in us]
    return [flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)]


def decode(per_tok, key, fb):
    return [[key.get(u, fb) for u in us] for us in per_tok]


def cer(dec_tok, true_tok):
    e = sum(lev(a, b) for a, b in zip(dec_tok, true_tok))
    return e / sum(len(b) for b in true_tok)


def stream(dec_tok):
    flat = [x for d in dec_tok for x in d]
    return S.to_stream([flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)])


def resegment(tokens, seg, key, lm, fb):
    """One coordinate-ascent pass: for every TRAIN type choose, among options whose morphs all have key entries,
    the one maximising the LM log-probability of its letters and the following 3 letters, summed over occurrences."""
    V, order = lm.V, lm.order
    lp = lm.logp.reshape(-1)
    occ = {}
    for i, t in enumerate(tokens):
        occ.setdefault(t, []).append(i)
    dec = decode(units_of(tokens, lambda t: seg[t]), key, fb)
    changed = 0
    for t, idxs in occ.items():
        opts = []
        if f"U:{t}" in key:
            opts.append("U")
        for k in range(1, len(t)):
            if f"P:{t[:k]}" in key and f"S:{t[k:]}" in key:
                opts.append(k)
        if seg[t] not in opts:
            opts.append(seg[t])
        if len(opts) == 1:
            continue
        best, bs = None, -math.inf
        for o in opts:
            lt = [key.get(f"{r}:{x}", fb) for r, x in morphs(t, o)]
            sc = 0.0
            for i in idxs:
                left = []
                j = i - 1
                while len(left) < order - 1 and j >= 0:
                    left = dec[j] + left
                    j -= 1
                left = ([0] * (order - 1) + left)[-(order - 1):]
                right = []
                j = i + 1
                while len(right) < order - 1 and j < len(dec):
                    right = right + dec[j]
                    j += 1
                right = right[:order - 1]
                seq = left + lt + right
                for p in range(order - 1, len(seq)):
                    idx = 0
                    for q in range(p - order + 1, p + 1):
                        idx = idx * V + seq[q]
                    sc += lp[idx]
            if sc > bs:
                best, bs = o, sc
        if best != seg[t]:
            changed += 1
            seg[t] = best
            for i in idxs:
                dec[i] = [key.get(f"{r}:{x}", fb) for r, x in morphs(t, best)]
    return changed


def main():
    n_iter = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
    rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    lm_letters = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 777
    mod = load_naibbe_module()
    inf = mod.clean_line(dante_part("inf"))[:lm_letters]
    lm, alpha = lm_from_text(inf)
    print("LM letters", len(inf))
    pt = mod.clean_line(dante_part("purg"))
    toks, truth = naibbe_truth(mod, pt, seed)
    trt, tet = toks[:N_TR], toks[N_TR:N_TR + N_TE]
    true_te = [[alpha[c] for (_, _, c) in tt] for tt in truth[N_TR:N_TR + N_TE]]
    true_tr = [[alpha[c] for (_, _, c) in tt] for tt in truth[:N_TR]]
    m = MDLSeg(Counter(trt), 20, lex_weight=1.0)
    seg = dict(m.fit(15, 1, init="rand"))
    fb = S.most_frequent_letter(lm)
    te_seg_cache = {}

    def te_seg(t):
        if t in seg:
            return seg[t]
        if t not in te_seg_cache:
            te_seg_cache[t] = seg_new(m, t)
        return te_seg_cache[t]
    print(f"TRAIN types {len(seg)}, TEST tokens with unseen type {sum(1 for t in tet if t not in seg) / len(tet):.3f}")
    print(f"G_truth_TEST={g_score(lm, stream(true_te)):.3f}")
    key = None
    for r in range(rounds + 1):
        t0 = time.time()
        utr = units_of(trt, lambda t: seg[t])
        key = solve_kl(chunked(utr), lm, [11, 12, 13], n_iter, 1.0)
        dec_tr = decode(utr, key, fb)
        dec_te = decode(units_of(tet, te_seg), key, fb)
        print(f"round {r}: CER_TRAIN={cer(dec_tr, true_tr):.3f} CER_TEST={cer(dec_te, true_te):.3f} "
              f"G_TEST={g_score(lm, stream(dec_te)):.3f} ({time.time() - t0:.0f}s)")
        if r < rounds:
            ch = resegment(trt, seg, key, lm, fb)
            te_seg_cache.clear()
            print(f"   resegmented {ch} TRAIN types")
    inv = {v: k for k, v in alpha.items()}
    print("   ", "".join(inv[x] for d in dec_te[:60] for x in d))
    print("   ", "".join(inv[x] for d in true_te[:60] for x in d))


if __name__ == "__main__":
    main()
