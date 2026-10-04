"""S8-B prototype 5: null inputs through the same pipeline (synthetic random tokens, natural-language words as tokens,
wrong-language LM, letter-scrambled LM) — G_TEST distribution vs the true Naibbe decode."""
from __future__ import annotations

import random
import re
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto4 import chunked, decode, resegment, seg_new, stream, units_of
from proto_seg import MDLSeg
from proto_verbose2 import (N_TE, N_TR, NAI_ALPHA, S, dante_part, g_score, lm_from_text, load_naibbe_module,
                            naibbe_truth, solve_kl, stream_from_words, train_kn)
from controls import languages as L


def pipeline(trt, tet, lm, n_iter=1_000_000, rounds=1):
    m = MDLSeg(Counter(trt), 20, lex_weight=1.0)
    import contextlib, io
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
    for r in range(rounds + 1):
        utr = units_of(trt, lambda t: seg[t])
        key = solve_kl(chunked(utr), lm, [11, 12, 13], n_iter, 1.0)
        if r < rounds:
            resegment(trt, seg, key, lm, fb)
            cache.clear()
    dec_te = decode(units_of(tet, te_seg), key, fb)
    return g_score(lm, stream(dec_te)), dec_te


def scrambled_lm(text_words, seed=5):
    rng = random.Random(seed)
    out = []
    for w in text_words:
        ch = list(w)
        rng.shuffle(ch)
        out.append("".join(ch))
    return "".join(out)


def main():
    mod = load_naibbe_module()
    inf_words = re.findall(r"[a-z]+", mod.clean_line(dante_part("inf").replace("\n", " ")).lower()) or []
    # clean_line removes spaces; rebuild words for scrambling from the raw text
    raw_inf = dante_part("inf")
    words_inf = [mod.clean_line(w) for w in raw_inf.split()]
    words_inf = [w for w in words_inf if w]
    lm_ita, alpha = lm_from_text("".join(words_inf))
    lm_scr, _ = lm_from_text(scrambled_lm(words_inf))
    deu_words = [mod.clean_line(w) for w in L.lm_corpus("DEU")[:60000]]
    lm_deu, _ = lm_from_text("".join(w for w in deu_words if w))
    pt = mod.clean_line(dante_part("purg"))
    toks, _ = naibbe_truth(mod, pt, 777)
    trt, tet = toks[:N_TR], toks[N_TR:N_TR + N_TE]
    # synthetic random tokens with the Naibbe token-length distribution and EVA-letter frequencies of the cipher
    rng = np.random.default_rng(3)
    lens = [len(t) for t in toks[:N_TR + N_TE]]
    letters = Counter("".join(toks[:N_TR + N_TE]))
    sy, p = zip(*letters.items())
    p = np.array(p, float) / sum(p)
    rand = ["".join(rng.choice(sy, size=n, p=p)) for n in lens]
    # natural-language words as tokens: Pliny (Latin), VMS-size
    pl = list(L.lm_corpus("LAT"))
    nat = (pl * 5)[:N_TR + N_TE]
    runs = [("TRUE naibbe-ITA / LM ITA", trt, tet, lm_ita),
            ("NULL random tokens / LM ITA", rand[:N_TR], rand[N_TR:], lm_ita),
            ("NULL natural Latin words / LM ITA", nat[:N_TR], nat[N_TR:], lm_ita),
            ("NULL naibbe-ITA / LM DEU (wrong language)", trt, tet, lm_deu),
            ("NULL naibbe-ITA / scrambled LM ITA", trt, tet, lm_scr)]
    for name, a, b, lm in runs:
        t0 = time.time()
        g, _ = pipeline(a, b, lm)
        print(f"{name}: G_TEST={g:.3f} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
