"""S8-B prototype 3: unsupervised <=2-morph segmentation of token types (MDL, role lexicons U / P / S), scored against
Naibbe truth; then the KL-penalised homophonic solver on the learned segmentation."""
from __future__ import annotations

import math
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto_verbose2 import (CHUNK, N_TE, N_TR, S, dante_part, g_score, lm_from_text, load_naibbe_module,
                            naibbe_truth, solve_kl)


def hlog(n):
    return n * math.log(n) if n > 0 else 0.0


class MDLSeg:
    """Token types -> 'U' or split index k (P = t[:k], S = t[k:]). Cost (nats) =
       role cost + sum over lexicons of (N log N - sum n log n) + lexicon cost per distinct morph."""

    def __init__(self, type_counts: Counter, alpha_size: int, min_len: int = 1, lex_weight: float = 1.0):
        self.c = dict(type_counts)
        self.cost_char = math.log(alpha_size + 1)
        self.min_len = min_len
        self.lw = lex_weight
        self.n = {"U": Counter(), "P": Counter(), "S": Counter()}
        self.N = {"U": 0, "P": 0, "S": 0}
        self.seg = {}

    def morphs(self, t, s):
        return [("U", t)] if s == "U" else [("P", t[:s]), ("S", t[s:])]

    def _add(self, t, s, sign):
        c = self.c[t] * sign
        for r, m in self.morphs(t, s):
            self.n[r][m] += c
            if self.n[r][m] == 0:
                del self.n[r][m]
            self.N[r] += c

    def _morph_cost_delta(self, r, m, c):
        """Change of (lexicon r corpus cost + lexicon cost) when morph m's count increases by c (> 0)."""
        n0 = self.n[r].get(m, 0)
        N0 = self.N[r]
        d = (hlog(N0 + c) - hlog(N0)) - (hlog(n0 + c) - hlog(n0))
        if n0 == 0:
            d += self.lw * (len(m) + 1) * self.cost_char
        return d

    def _role_cost_delta(self, nU, nB):
        U0, B0 = self.N["U"], self.N["P"]
        T0 = U0 + B0
        before = hlog(T0) - hlog(U0) - hlog(B0)
        after = hlog(T0 + nU + nB) - hlog(U0 + nU) - hlog(B0 + nB)
        return after - before

    def options(self, t):
        opts = ["U"]
        if len(t) >= 2 * self.min_len:
            opts += list(range(self.min_len, len(t) - self.min_len + 1))
        return opts

    def best(self, t):
        c = self.c.get(t, 1)
        best, bc = None, math.inf
        for s in self.options(t):
            if s == "U":
                d = self._role_cost_delta(c, 0) + self._morph_cost_delta("U", t, c)
            else:
                # P and S are in different lexicons, so their deltas are independent
                d = self._role_cost_delta(0, c) + self._morph_cost_delta("P", t[:s], c) + \
                    self._morph_cost_delta("S", t[s:], c)
            if d < bc:
                best, bc = s, d
        return best

    def fit(self, n_epochs: int, seed: int, init: str = "U"):
        rng = np.random.default_rng(seed)
        types = sorted(self.c)
        for t in types:
            if init == "U" or len(t) < 2:
                s = "U"
            else:
                s = int(rng.integers(1, len(t)))
            self.seg[t] = s
            self._add(t, s, +1)
        for ep in range(n_epochs):
            changed = 0
            for i in rng.permutation(len(types)):
                t = types[i]
                self._add(t, self.seg[t], -1)
                s = self.best(t)
                if s != self.seg[t]:
                    changed += 1
                self.seg[t] = s
                self._add(t, s, +1)
            print(f"  epoch {ep} changed {changed} |U|={len(self.n['U'])} |P|={len(self.n['P'])} "
                  f"|S|={len(self.n['S'])}")
            if changed == 0:
                break
        return self.seg


def main():
    mod = load_naibbe_module()
    lm, alpha = lm_from_text(mod.clean_line(dante_part("inf")))
    pt = mod.clean_line(dante_part("purg"))
    toks, truth = naibbe_truth(mod, pt, 777)
    trt, tet = toks[:N_TR], toks[N_TR:N_TR + N_TE]
    tr, te = truth[:N_TR], truth[N_TR:N_TR + N_TE]
    true_seg = {}
    for t, tt in zip(toks, truth):
        true_seg[t] = "U" if len(tt) == 1 else len(tt[0][1])
    lw = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    m = MDLSeg(Counter(trt), 20, lex_weight=lw)
    seg = m.fit(15, 1, init=sys.argv[3] if len(sys.argv) > 3 else "rand")
    ok_tok = sum(1 for t in trt if seg[t] == true_seg[t]) / len(trt)
    ok_type = sum(1 for t in seg if seg[t] == true_seg[t]) / len(seg)
    confU = Counter((true_seg[t] == "U", seg[t] == "U") for t in trt)
    print(f"lex_weight={lw}: token seg accuracy {ok_tok:.3f}, type {ok_type:.3f}; (trueU, predU) token counts {dict(confU)}")
    if len(sys.argv) > 2:
        def units(part):
            flat = []
            for t in part:
                s = seg.get(t)
                if s is None:          # unseen in TRAIN: treat as unigram-unit unseen -> fallback letter
                    flat.append(f"U:{t}")
                else:
                    flat.extend(f"{r}:{mm}" for r, mm in m.morphs(t, s))
            return [flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)]
        utr, ute = units(trt), units(tet)
        t0 = time.time()
        key = solve_kl(utr, lm, [11, 12, 13], int(sys.argv[2]), 1.0)
        dec = S.decrypt(ute, key, "V2", S.most_frequent_letter(lm))
        inv = {v: k for k, v in alpha.items()}
        dec_s = "".join(inv[x] for w in dec for x in w)
        true_s = "".join(c for tok in te for (_, _, c) in tok)
        # alignment-free scores: G on TEST, and letter-level edit-based accuracy via difflib ratio on a prefix
        import difflib
        sm = difflib.SequenceMatcher(None, dec_s[:5000], true_s[:5000], autojunk=False)
        print(f"G_TEST={g_score(lm, S.to_stream(dec)):.3f} match_ratio(5000)={sm.ratio():.3f} "
              f"time={time.time() - t0:.0f}s")
        print("   ", dec_s[:120])
        print("   ", true_s[:120])


if __name__ == "__main__":
    main()
