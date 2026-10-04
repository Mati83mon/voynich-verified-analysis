"""S8-B prototype 6: generic Naibbe-family verbose cipher K5 (random tables built from the Naibbe glyph inventory) for
any alphabet; pipeline on HEB / ARA / DEU / ITA LM corpora split in halves (not the registered calibration texts)."""
from __future__ import annotations

import contextlib
import io
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto4 import cer, chunked, decode, lev, resegment, seg_new, stream, units_of
from proto_seg import MDLSeg
from proto_verbose2 import N_TE, N_TR, S, g_score, load_naibbe_module, solve_kl, stream_from_words, train_kn
from controls import languages as L

TABLE_W = np.array([20, 8, 8, 8, 4, 4], float) / 52
P_UNI = 17 / 36


def k5_tables(alpha, rng, mod):
    g = mod.placeholder_to_glyph
    U0 = sorted({v for k, v in g.items() if k.startswith("unigram")})
    P0 = sorted({v for k, v in g.items() if k.startswith("prefix")})
    S0 = sorted({v for k, v in g.items() if k.startswith("suffix")})
    glyphs = sorted(set("".join(U0 + P0 + S0)))
    n = 6 * len(alpha)

    def fill(pool, lo, hi, need, forbid=set()):
        out = list(pool)
        rng.shuffle(out)
        out = [x for x in out if x not in forbid][:need]
        seen = set(out) | set(forbid)
        while len(out) < need:
            x = "".join(rng.choice(glyphs, size=int(rng.integers(lo, hi + 1))))
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    P = fill(P0, 1, 3, n)
    Sx = fill(S0, 1, 4, n)
    combos = [p + s for p in P0 for s in S0]
    Uu = fill(U0 + list(rng.choice(combos, size=min(len(combos), 3 * n), replace=False)), 2, 7, n)
    tab = {}
    for r, lst in (("U", Uu), ("P", P), ("S", Sx)):
        perm = list(lst)
        rng.shuffle(perm)
        for i, a in enumerate(alpha):
            for t in range(6):
                tab[(r, t, a)] = perm[i * 6 + t]
    return tab


def k5_encrypt(letters: str, tab, rng):
    uni = {tab[("U", t, a)] for (r, t, a) in tab if r == "U"}
    toks, truth = [], []
    i = 0
    while i < len(letters):
        if i == len(letters) - 1 or rng.random() < P_UNI:
            t = int(rng.choice(6, p=TABLE_W))
            toks.append(tab[("U", t, letters[i])])
            truth.append([letters[i]])
            i += 1
        else:
            while True:
                t1, t2 = (int(x) for x in rng.choice(6, size=2, p=TABLE_W))
                w = tab[("P", t1, letters[i])] + tab[("S", t2, letters[i + 1])]
                if w not in uni:
                    break
            toks.append(w)
            truth.append([letters[i], letters[i + 1]])
            i += 2
    return toks, truth


def run(lang, mod, seed=1, n_iter=1_000_000, order=4, restarts=(11, 12, 13), warm=True):
    words = list(L.lm_corpus(lang))
    h = len(words) // 2
    alpha = L.alphabet(lang)
    aid = {c: i + 1 for i, c in enumerate(alpha)}
    lm_txt = [aid[c] for c in "".join(words[:h])]
    lm = train_kn(stream_from_words([lm_txt[i:i + 90] for i in range(0, len(lm_txt), 90)]), len(alpha) + 1, order=order)
    rng = np.random.default_rng(seed)
    tab = k5_tables(alpha, rng, mod)
    pt = "".join(words[h:])
    toks, truth = k5_encrypt(pt, tab, rng)
    if len(toks) < N_TR + N_TE:
        print(f"{lang}: only {len(toks)} tokens")
    trt, tet = toks[:N_TR], toks[N_TR:N_TR + N_TE]
    true_te = [[aid[c] for c in tt] for tt in truth[N_TR:N_TR + N_TE]]
    m = MDLSeg(Counter(trt), 20, lex_weight=1.0)
    with contextlib.redirect_stdout(io.StringIO()):
        seg = dict(m.fit(15, 1, init="rand"))
    fb = S.most_frequent_letter(lm)
    cache = {}

    def te_seg(t):
        if t in seg:
            return seg[t]
        if t not in cache:
            cache[t] = seg_new(m, t)
        return cache[t]
    t0 = time.time()
    key = None
    for r in range(2):
        utr = units_of(trt, lambda t: seg[t])
        key = solve_kl(chunked(utr), lm, list(restarts), n_iter, 1.0, init=key if warm else None)
        dec_te = decode(units_of(tet, te_seg), key, fb)
        print(f"{lang} seed {seed} round {r}: |alpha|={len(alpha)} units={len({u for w in utr for u in w})} "
              f"CER_TEST={cer(dec_te, true_te):.3f} G_TEST={g_score(lm, stream(dec_te)):.3f} "
              f"G_truth={g_score(lm, stream(true_te)):.3f} ({time.time() - t0:.0f}s)", flush=True)
        if r == 0:
            resegment(trt, seg, key, lm, fb)
            cache.clear()


if __name__ == "__main__":
    mod = load_naibbe_module()
    lang = sys.argv[1]
    order = int(sys.argv[2])
    nres = int(sys.argv[3])
    n_iter = int(sys.argv[4])
    for seed in [int(x) for x in sys.argv[5:]]:
        run(lang, mod, seed=seed, order=order, restarts=tuple(range(11, 11 + nres)), n_iter=n_iter)
