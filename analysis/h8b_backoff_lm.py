"""H8b (registration R5.5): information carried by line position, with back-off smoothing to the general
distribution (repairs the add-k artefact of H8 found in exploratory analysis E3).

P0(w)     = (c(w) + a Q(w)) / (N + a)          unigram of all TRAIN tokens (lines >= 3 tokens), a = number of types,
                                               Q = character bigram model (add-0.5) over the corpus alphabet
M1(w|pos) = (c_pos(w) + b_pos P0(w)) / (N_pos + b_pos),  pos in {P (first token of a paragraph-initial line),
                                               F, L, I}; b_pos chosen by leave-one-out likelihood on TRAIN.
No UNK class: an unseen word gets b/(N_pos+b) * P0(w) <= P0(w) under M1, so no position can gain on unseen words.
G = mean over TEST tokens of log2 M1 - log2 P0 [bits/token]; p: TEST tokens permuted within lines (models fixed);
interval: bootstrap over groups (folio for VMS, paragraph for series-1 controls, page for diplomatic corpora).
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.h12_affix_models import B_GRID, CharBigram
from analysis.stats import N_BOOT, ci, perm_p, position_arrays, rng_for

POSITIONS = ("P", "F", "L", "I")


def _positions(corpus: Corpus):
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        for i, w in enumerate(t):
            if w == UNK:
                continue
            yield w, (("P" if ln.para_start else "F") if i == 0 else "L" if i == len(t) - 1 else "I")


class BackoffPositionLM:
    def __init__(self, train: Corpus, alphabet: str):
        self.alphabet = alphabet
        self.all: Counter = Counter()
        self.pos = {p: Counter() for p in POSITIONS}
        for w, p in _positions(train):
            self.all[w] += 1
            self.pos[p][w] += 1
        if not self.all:
            raise ValueError("empty training corpus")
        self.N = sum(self.all.values())
        self.a = float(len(self.all))
        self.q = CharBigram(list(self.all.elements()), alphabet=alphabet)
        self._p0: dict[str, float] = {}
        self.Np = {p: sum(c.values()) for p, c in self.pos.items()}
        self.b = {p: self._loo_b(p) for p in POSITIONS}

    def p0(self, w: str) -> float:
        v = self._p0.get(w)
        if v is None:
            v = (self.all.get(w, 0) + self.a * self.q.prob(w)) / (self.N + self.a)
            self._p0[w] = v
        return v

    def _loo_b(self, pos: str) -> float:
        c = self.pos[pos]
        n = self.Np[pos]
        if n < 2:
            return B_GRID[-1]
        words = list(c.keys())
        cnt = np.array([c[w] for w in words], dtype=float)
        # leave-one-out uses P0 estimated with the held-out token removed from the general counts as well
        p0_loo = np.array([(self.all[w] - 1 + self.a * self.q.prob(w)) / (self.N - 1 + self.a) for w in words])
        best, best_ll = None, -math.inf
        for b in B_GRID:
            ll = float(np.sum(cnt * np.log((cnt - 1 + b * p0_loo) / (n - 1 + b))))
            if ll > best_ll:
                best, best_ll = b, ll
        return best

    def p1(self, w: str, pos: str) -> float:
        b = self.b[pos]
        return (self.pos[pos].get(w, 0) + b * self.p0(w)) / (self.Np[pos] + b)

    def token_table(self, pa) -> dict[str, np.ndarray]:
        lp0 = np.array([math.log2(self.p0(w)) if w != UNK else 0.0 for w in pa.tokens])
        out = {"M0": lp0}
        for p in POSITIONS:
            out[p] = np.array([math.log2(self.p1(w, p)) if w != UNK else 0.0 for w in pa.tokens])
        return out


def corpus_alphabet(*corpora: Corpus) -> str:
    return "".join(sorted({ch for c in corpora for ln in c.lines for t in ln.tokens if t != UNK for ch in t}))


def _gain(tab, valid, f_idx, l_idx, para_start) -> np.ndarray:
    base_I = (tab["I"] - tab["M0"]) * valid
    total_I = base_I.sum()
    fP = np.where(para_start[None, :], tab["P"][f_idx], tab["F"][f_idx])
    gain_f = (fP - tab["M0"][f_idx]) * valid[f_idx] - base_I[f_idx]
    gain_l = (tab["L"][l_idx] - tab["M0"][l_idx]) * valid[l_idx] - base_I[l_idx]
    return total_I + gain_f.sum(1) + gain_l.sum(1)


def run(train: Corpus, test: Corpus, n_perm: int, group_by: str, n_boot: int = N_BOOT,
        alphabet: str | None = None) -> dict:
    if group_by not in ("folio", "para", "page"):
        raise ValueError(group_by)
    alphabet = alphabet or corpus_alphabet(train, test)
    lm = BackoffPositionLM(train, alphabet)
    pa = position_arrays(test, 3)
    tab = lm.token_table(pa)
    valid = pa.valid
    n_tok = valid.sum()
    starts, ends = pa.starts, pa.starts + pa.lengths - 1
    G = float(_gain(tab, valid, starts[None, :], ends[None, :], pa.para_start)[0]) / n_tok
    rng = rng_for(f"H8b|{train.name}|{test.name}")
    null = []
    done = 0
    while done < n_perm:
        b = min(1000, n_perm - done)
        f = rng.integers(0, pa.lengths, size=(b, pa.n_lines))
        l_ = rng.integers(0, pa.lengths - 1, size=(b, pa.n_lines))
        l_ = l_ + (l_ >= f)
        null.append(_gain(tab, valid, starts + f, starts + l_, pa.para_start) / n_tok)
        done += b
    null = np.concatenate(null)
    base_I = (tab["I"] - tab["M0"]) * valid
    per_line = np.zeros(pa.n_lines)
    per_line_n = np.zeros(pa.n_lines)
    for j, (s, n) in enumerate(zip(pa.starts, pa.lengths)):
        g = base_I[s:s + n].sum() - base_I[s] - base_I[s + n - 1]
        g += (tab["P" if pa.para_start[j] else "F"][s] - tab["M0"][s]) * valid[s]
        g += (tab["L"][s + n - 1] - tab["M0"][s + n - 1]) * valid[s + n - 1]
        per_line[j] = g
        per_line_n[j] = valid[s:s + n].sum()
    lines3 = [ln for ln in test.lines if len(ln.tokens) >= 3]
    if group_by == "folio":
        groups = pa.line_folio
    elif group_by == "page":
        groups = np.array([ln.doc for ln in lines3], dtype=object)
    else:
        groups = np.array([f"{ln.doc}|{ln.para_id}" for ln in lines3], dtype=object)
    uniq, inv = np.unique(groups, return_inverse=True)
    gsum = np.bincount(inv, weights=per_line, minlength=len(uniq))
    gn = np.bincount(inv, weights=per_line_n, minlength=len(uniq))
    boots = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        boots.append(gsum[pick].sum() / gn[pick].sum())
    seen = np.array([w in lm.all for w in pa.tokens if w != UNK])
    return {"train": train.name, "test": test.name, "tokens_test": int(n_tok), "vocab_train": len(lm.all),
            "oov_rate_test": float(1 - seen.mean()), "b_pos": lm.b, "G": G, "G_ci": ci(np.array(boots)),
            "p": perm_p(G, null, "greater"), "n_perm": n_perm, "null_mean": float(null.mean()),
            "null_q99": float(np.quantile(null, 0.99)), "bootstrap_unit": group_by,
            "LL_P0": float((tab["M0"] * valid).sum() / n_tok)}
