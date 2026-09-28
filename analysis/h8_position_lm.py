"""H8: held-out information carried by line position (position-aware unigram language model).

M0: unigram over all TRAIN tokens of lines with >= 3 tokens, add-k (k = 0.5), one UNK class for unseen words.
M1: position-specific unigram (P = F of paragraph-initial line, F = other line-initial, L = line-final,
    I = interior), add-k, interpolated with M0 at lambda = 0.5.
G = mean over TEST tokens of log2 P_M1(w) - log2 P_M0(w)  [bits/token].
p: TEST tokens permuted within each line (models unchanged), one-sided.
CI: bootstrap over TEST folios (VMS) or paragraphs (controls).
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import N_BOOT, ci, perm_p, position_arrays, rng_for

K = 0.5
LAMBDA = 0.5
POSITIONS = ("P", "F", "L", "I")


def _positions(corpus: Corpus):
    """Yield (token, position, group) for every readable token of lines with >= 3 tokens."""
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        for i, w in enumerate(t):
            if w == UNK:
                continue
            pos = ("P" if ln.para_start else "F") if i == 0 else "L" if i == len(t) - 1 else "I"
            yield w, pos


class PositionLM:
    def __init__(self, train: Corpus):
        self.all = Counter()
        self.pos = {p: Counter() for p in POSITIONS}
        for w, p in _positions(train):
            self.all[w] += 1
            self.pos[p][w] += 1
        if not self.all:
            raise ValueError("empty training corpus")
        self.V = len(self.all) + 1  # + UNK class
        self.N = sum(self.all.values())
        self.Np = {p: sum(c.values()) for p, c in self.pos.items()}

    def p0(self, w: str) -> float:
        return (self.all.get(w, 0) + K) / (self.N + K * self.V)

    def p1(self, w: str, pos: str) -> float:
        known = w in self.all
        c = self.pos[pos].get(w, 0) if known else 0
        pp = (c + K) / (self.Np[pos] + K * self.V)
        return LAMBDA * pp + (1 - LAMBDA) * self.p0(w)

    def token_table(self, pa) -> dict[str, np.ndarray]:
        """log2 probabilities of every token of `pa` under M0 and under M1 for each position."""
        lp0 = np.array([np.log2(self.p0(w)) if w != UNK else 0.0 for w in pa.tokens])
        out = {"M0": lp0}
        for p in POSITIONS:
            out[p] = np.array([np.log2(self.p1(w, p)) if w != UNK else 0.0 for w in pa.tokens])
        return out


def _gain(tab, valid, starts, ends, f_idx, l_idx, para_start) -> np.ndarray:
    """Total log-gain for given F/L assignments. f_idx, l_idx: (B, n_lines). Returns (B,) sums and count."""
    base_I = (tab["I"] - tab["M0"]) * valid
    total_I = base_I.sum()
    fP = np.where(para_start[None, :], tab["P"][f_idx], tab["F"][f_idx])
    gain_f = (fP - tab["M0"][f_idx]) * valid[f_idx] - base_I[f_idx]
    gain_l = (tab["L"][l_idx] - tab["M0"][l_idx]) * valid[l_idx] - base_I[l_idx]
    return total_I + gain_f.sum(1) + gain_l.sum(1)


def run(train: Corpus, test: Corpus, n_perm: int, n_boot: int = N_BOOT, group_by: str = "folio") -> dict:
    lm = PositionLM(train)
    pa = position_arrays(test, 3)
    tab = lm.token_table(pa)
    valid = pa.valid
    n_tok = valid.sum()
    starts, ends = pa.starts, pa.starts + pa.lengths - 1
    obs_total = float(_gain(tab, valid, starts, ends, starts[None, :], ends[None, :], pa.para_start)[0])
    G = obs_total / n_tok
    rng = rng_for(f"H8|{train.name}|{test.name}")
    null = []
    done = 0
    while done < n_perm:
        b = min(1000, n_perm - done)
        f = rng.integers(0, pa.lengths, size=(b, pa.n_lines))
        l_ = rng.integers(0, pa.lengths - 1, size=(b, pa.n_lines))
        l_ = l_ + (l_ >= f)
        null.append(_gain(tab, valid, starts, ends, starts + f, starts + l_, pa.para_start) / n_tok)
        done += b
    null = np.concatenate(null)
    # bootstrap over groups: per-line gains, grouped
    per_line = np.zeros(pa.n_lines)
    per_line_n = np.zeros(pa.n_lines)
    base_I = (tab["I"] - tab["M0"]) * valid
    for j, (s, n) in enumerate(zip(pa.starts, pa.lengths)):
        g = base_I[s:s + n].sum() - base_I[s] - base_I[s + n - 1]
        fpos = "P" if pa.para_start[j] else "F"
        g += (tab[fpos][s] - tab["M0"][s]) * valid[s]
        g += (tab["L"][s + n - 1] - tab["M0"][s + n - 1]) * valid[s + n - 1]
        per_line[j] = g
        per_line_n[j] = valid[s:s + n].sum()
    if group_by == "folio":
        groups = pa.line_folio
    else:
        groups = np.array([f"{ln.doc}|{ln.para_id}" for ln in test.lines if len(ln.tokens) >= 3], dtype=object)
    uniq = np.unique(groups)
    mem = {g: np.flatnonzero(groups == g) for g in uniq}
    boots = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([mem[g] for g in pick])
        boots.append(per_line[idx].sum() / per_line_n[idx].sum())
    lo, hi = ci(np.array(boots))
    ll0 = float((tab["M0"] * valid).sum() / n_tok)
    return {"train": train.name, "test": test.name, "tokens_test": int(n_tok), "vocab_train": lm.V - 1,
            "oov_rate_test": float(np.mean([w not in lm.all for w in pa.tokens if w != UNK])),
            "LL_M0": ll0, "LL_M1": ll0 + G, "G": G, "G_ci": (lo, hi),
            "p": perm_p(G, null, "greater"), "n_perm": n_perm, "null_mean": float(null.mean()),
            "null_q99": float(np.quantile(null, 0.99))}
