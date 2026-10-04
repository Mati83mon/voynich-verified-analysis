"""S8-B prototype 8: consolidated verbose-decoder pipeline (MDL segmentation -> greedy frequency-matched start ->
KL-penalised homophonic SA (beta) -> LM re-segmentation -> warm-started SA) on prototype data only
(LM-corpus halves; Dante Inferno/Purgatorio), true ciphers and nulls."""
from __future__ import annotations

import contextlib
import io
import json
import random
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto4 import cer, chunked, decode, resegment, seg_new, stream, units_of
from proto6 import k5_encrypt, k5_tables
from proto7 import greedy_freq_key
from proto_seg import MDLSeg
from proto_verbose2 import (N_TE, N_TR, NAI_ALPHA, S, anneal_kl, dante_part, g_score, load_naibbe_module,
                            naibbe_truth, stream_from_words, train_kn)
from controls import languages as L

MOD = load_naibbe_module()
BETA = 3.0
N_ITER = 1_000_000
RESTARTS = (11, 12, 13, 14)


def alpha_of(lang):
    return NAI_ALPHA if lang in ("LAT", "LATP", "ITA", "DEU") else L.alphabet(lang)


def norm_words(lang, words):
    if lang in ("LAT", "LATP", "ITA", "DEU"):
        return [x for x in (MOD.clean_line(w) for w in words) if x]
    return list(words)


def lm_of(lang, words, order=4):
    a = {c: i + 1 for i, c in enumerate(alpha_of(lang))}
    ids = [a[c] for c in "".join(norm_words(lang, words))]
    return train_kn(stream_from_words([ids[i:i + 90] for i in range(0, len(ids), 90)]), len(a) + 1, order=order)


def halves(lang):
    if lang == "LATP":
        w = list(L.lm_corpus("LAT"))
        return w[:len(w) // 2], w[len(w) // 2:]
    if lang == "ITA":
        return dante_part("inf").split(), dante_part("purg").split()
    w = list(L.lm_corpus(lang))
    return w[:len(w) // 2], w[len(w) // 2:]


PT_RUNS = (11, 12)
GRID = [("rank", 2.0, 0.3)] * 10 + [("greedy", 3.0, 1.0)] * 3 + [("rank", 1.0, 1.0)] * 3
PT = dict(n_rep=8, n_epochs=1000, moves=1000, t_hi_x=0.5, t_ratio=0.02, beta=1.0)
WARM = [("warm", 1.0, 0.1)] * 2
BETA_SEL = 1.0


def solve(units_tr, lm, init):
    from proto7 import objective
    from proto13 import ptemper
    prob = S.build_problem(chunked(units_tr), lm.order)
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    best = None
    if init is None:
        key0 = S.initial_key(prob, lm)
        for r, (how, beta, t0x) in enumerate(GRID):
            k0 = S.initial_key(prob, lm) if how == "rank" else greedy_freq_key(prob, lm)
            k, _, _ = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                                k0, lm.flat(), lm.V, lm.order, N_ITER, 500, 31 + r, prob.unit_freq,
                                lm.log_uni.astype(np.float64), beta, t0x)
            sc = sum(objective(prob, k, lm, BETA_SEL))
            if best is None or sc > best[1]:
                best = (k, sc)
        for s in PT_RUNS:
            k, _, _, _ = ptemper(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                                 key0, lm.flat(), lm.V, lm.order, PT["n_rep"], PT["n_epochs"], PT["moves"],
                                 PT["t_hi_x"], PT["t_ratio"], s, prob.unit_freq, lm.log_uni.astype(np.float64),
                                 PT["beta"])
            sc = sum(objective(prob, k, lm, BETA_SEL))
            if best is None or sc > best[1]:
                best = (k, sc)
    else:
        for r, (how, beta, t0x) in enumerate(WARM):
            key0 = S.initial_key(prob, lm)
            for i, u in enumerate(prob.units):
                if u in init:
                    key0[i + 1] = init[u]
            k, _, _ = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                                key0, lm.flat(), lm.V, lm.order, N_ITER, 500, 21 + r, prob.unit_freq,
                                lm.log_uni.astype(np.float64), beta, t0x)
            sc = sum(objective(prob, k, lm, BETA_SEL))
            if best is None or sc > best[1]:
                best = (k, sc)
    return {u: int(best[0][i + 1]) for i, u in enumerate(prob.units)}


def pipeline(trt, tet, lm):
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
    key = solve(units_of(trt, lambda t: seg[t]), lm, None)
    resegment(trt, seg, key, lm, fb)
    cache.clear()
    key = solve(units_of(trt, lambda t: seg[t]), lm, key)
    return decode(units_of(tet, te_seg), key, fb)


def cipher(kind, lang, seed):
    _, pt_words = halves(lang)
    a = {c: i + 1 for i, c in enumerate(alpha_of(lang))}
    letters = "".join(norm_words(lang, pt_words))
    if kind == "K4":
        toks, truth = naibbe_truth(MOD, letters, seed)
        truth = [[c for (_, _, c) in tt] for tt in truth]
    else:
        rng = np.random.default_rng(seed)
        toks, truth = k5_encrypt(letters, k5_tables(alpha_of(lang), rng, MOD), rng)
    truth = [[a[c] for c in tt] for tt in truth]
    ntr, nte = (10_000, 7_000) if lang == "LATP" else (N_TR, N_TE)
    if len(toks) < ntr + nte:
        raise ValueError(f"{kind} {lang}: {len(toks)} tokens")
    return toks[:ntr], toks[ntr:ntr + nte], truth[ntr:ntr + nte]


def run(spec):
    kind, lang, seed, lm_lang, lm_mode = spec
    lm_words = halves(lm_lang)[0]
    if lm_mode == "scr":
        rng = random.Random(5)
        lm_words = ["".join(rng.sample(w, len(w))) for w in norm_words(lm_lang, lm_words)]
    lm = lm_of(lm_lang, lm_words, order=3 if lm_lang == "HEB" else 4)
    t0 = time.time()
    out = {"spec": spec}
    if kind in ("K4", "K5"):
        trt, tet, true_te = cipher(kind, lang, seed)
        dec = pipeline(trt, tet, lm)
        if lm_lang == lang and lm_mode == "ok":
            out["CER_TEST"] = cer(dec, true_te)
            out["G_truth"] = g_score(lm, stream(true_te))
    elif kind == "RAND":
        rng = np.random.default_rng(seed)
        ref, _, _ = cipher("K4", "ITA", 777)
        lens = [len(t) for t in ref] * 2
        let = Counter("".join(ref))
        sy, p = zip(*let.items())
        p = np.array(p, float) / sum(p)
        toks = ["".join(rng.choice(sy, size=n, p=p)) for n in lens[:N_TR + N_TE]]
        dec = pipeline(toks[:N_TR], toks[N_TR:], lm)
    elif kind == "NAT":
        w = norm_words(lang, halves(lang)[1])
        dec = pipeline(w[:N_TR], w[N_TR:N_TR + N_TE], lm)
    out["G_TEST"] = g_score(lm, stream(dec))
    out["sec"] = round(time.time() - t0)
    print(json.dumps(out), flush=True)


SPECS = [
    ("K5", "DEU", 1, "DEU", "ok"), ("K5", "DEU", 3, "DEU", "ok"), ("K4", "DEU", 11, "DEU", "ok"),
    ("K5", "LATP", 2, "LATP", "ok"),
]

if __name__ == "__main__":
    part, nparts = int(sys.argv[1]), int(sys.argv[2])
    for i, sp in enumerate(SPECS):
        if i % nparts == part:
            run(sp)
