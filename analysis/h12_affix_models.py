"""H12: which generative mechanism explains the line-initial (H12a) and line-final (H12b) tokens better on
held-out folios - a separate positional vocabulary, or ordinary interior words with one glyph added/changed?

Base model of interior words (TRAIN, lines >= 3 tokens):
    P_I(w) = (c_I(w) + a * Q(w)) / (N_I + a),  a = number of interior types,
    Q = character bigram model over a-z with an end symbol, add-0.5, at least one character.
Models for the tokens at the edge position E (F of non-paragraph-initial lines, or L of all lines):
    M0     P_I(w)
    M_voc  (c_E(w) + b P_I(w)) / (N_E + b)           b by leave-one-out likelihood on TRAIN (R2)
    M_tr   l0 P_I(w) + l1 pi_g P_I(v) [w = g+v (F) or v+g (L)] + l2 rho_g sum_h P_I(h+rest) [edge glyph replaced]
           (l, pi, rho by EM on TRAIN)
    M_both (c_E(w) + b' P_tr(w)) / (N_E + b')        b' by leave-one-out likelihood on TRAIN
Held-out score: mean log2 probability of TEST edge tokens. Bootstrap over TEST folios (or paragraphs).
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import N_BOOT, ci, rng_for

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
END = "$"
B_GRID = [2.0 ** k for k in range(0, 21)]
EM_ITERS = 300


class CharBigram:
    def __init__(self, words: list[str], alpha: float = 0.5):
        syms = list(ALPHABET) + [END]
        self.idx = {s: i for i, s in enumerate(syms)}
        self.start = np.full(len(ALPHABET), alpha)
        self.trans = np.full((len(ALPHABET), len(syms)), alpha)
        for w in words:
            self.start[self.idx[w[0]]] += 1
            for a, b in zip(w, w[1:]):
                self.trans[self.idx[a], self.idx[b]] += 1
            self.trans[self.idx[w[-1]], self.idx[END]] += 1
        self.start /= self.start.sum()
        self.trans /= self.trans.sum(1, keepdims=True)
        self._cache: dict[str, float] = {}

    def prob(self, w: str) -> float:
        if not w:
            return 0.0
        v = self._cache.get(w)
        if v is not None:
            return v
        p = self.start[self.idx[w[0]]]
        for a, b in zip(w, w[1:]):
            p *= self.trans[self.idx[a], self.idx[b]]
        p *= self.trans[self.idx[w[-1]], self.idx[END]]
        self._cache[w] = p
        return p


class InteriorModel:
    def __init__(self, interior_tokens: list[str]):
        if not interior_tokens:
            raise ValueError("no interior tokens")
        self.c = Counter(interior_tokens)
        self.N = len(interior_tokens)
        self.a = float(len(self.c))
        self.q = CharBigram(list(self.c.elements()))
        self._cache: dict[str, float] = {}

    def prob(self, w: str) -> float:
        if not w:
            return 0.0
        v = self._cache.get(w)
        if v is None:
            v = (self.c.get(w, 0) + self.a * self.q.prob(w)) / (self.N + self.a)
            self._cache[w] = v
        return v


def _valid(w: str) -> bool:
    return w != UNK and all(ch in ALPHABET for ch in w)


def edge_tokens(corpus: Corpus, edge: str) -> tuple[list[str], list[str], list[str]]:
    """(edge tokens, interior tokens, group label per edge token)."""
    e, i, g = [], [], []
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        i.extend(w for w in t[1:-1] if _valid(w))
        if edge == "F" and ln.para_start:
            continue
        w = t[0] if edge == "F" else t[-1]
        if _valid(w):
            e.append(w)
            g.append(ln.folio if ln.folio.startswith("f") else f"{ln.doc}|{ln.para_id}")
    return e, i, g


class TransformModel:
    """l0 P_I(w) + l1 pi[edge glyph] P_I(rest) + l2 rho[edge glyph] sum_h P_I(h + rest)."""

    def __init__(self, base: InteriorModel, edge: str):
        if edge not in ("F", "L"):
            raise ValueError(edge)
        self.base, self.edge = base, edge
        self.lam = np.array([0.8, 0.1, 0.1])
        self.pi = {g: 1 / 26 for g in ALPHABET}
        self.rho = {g: 1 / 26 for g in ALPHABET}

    def _parts(self, w: str) -> tuple[str, str]:
        return (w[0], w[1:]) if self.edge == "F" else (w[-1], w[:-1])

    def components(self, w: str) -> tuple[float, float, str]:
        g, rest = self._parts(w)
        add = self.base.prob(rest) if rest else 0.0
        if self.edge == "F":
            sub = sum(self.base.prob(h + rest) for h in ALPHABET)
        else:
            sub = sum(self.base.prob(rest + h) for h in ALPHABET)
        return add, sub, g

    def fit(self, words: list[str], iters: int = EM_ITERS, tol: float = 1e-9) -> "TransformModel":
        comps = [(self.base.prob(w),) + self.components(w) for w in words]
        prev = -math.inf
        for _ in range(iters):
            r = np.zeros((len(words), 3))
            gl = []
            for k, (p0, add, sub, g) in enumerate(comps):
                v = np.array([self.lam[0] * p0, self.lam[1] * self.pi[g] * add, self.lam[2] * self.rho[g] * sub])
                s = v.sum()
                r[k] = v / s
                gl.append(g)
            self.lam = r.mean(0)
            pa, pr = Counter(), Counter()
            for k, g in enumerate(gl):
                pa[g] += r[k, 1]
                pr[g] += r[k, 2]
            za, zr = sum(pa.values()) + 0.1 * 26, sum(pr.values()) + 0.1 * 26
            self.pi = {g: (pa[g] + 0.1) / za for g in ALPHABET}
            self.rho = {g: (pr[g] + 0.1) / zr for g in ALPHABET}
            ll = float(np.mean([math.log(self.prob(w)) for w in words]))
            if ll - prev < tol:
                break
            prev = ll
        return self

    def prob(self, w: str) -> float:
        p0 = self.base.prob(w)
        add, sub, g = self.components(w)
        return self.lam[0] * p0 + self.lam[1] * self.pi[g] * add + self.lam[2] * self.rho[g] * sub


class MemoryModel:
    """(c_E(w) + b * P_backoff(w)) / (N_E + b) with b chosen by leave-one-out likelihood on TRAIN."""

    def __init__(self, words: list[str], backoff):
        self.c = Counter(words)
        self.N = len(words)
        self.backoff = backoff
        bp = np.array([backoff(w) for w in words])
        cnt = np.array([self.c[w] for w in words], dtype=float)
        best, best_ll = None, -math.inf
        for b in B_GRID:
            ll = float(np.sum(np.log((cnt - 1 + b * bp) / (self.N - 1 + b))))
            if ll > best_ll:
                best, best_ll = b, ll
        self.b = best

    def prob(self, w: str) -> float:
        return (self.c.get(w, 0) + self.b * self.backoff(w)) / (self.N + self.b)


def run(train: Corpus, test: Corpus, edge: str, n_boot: int = N_BOOT) -> dict:
    e_tr, i_tr, _ = edge_tokens(train, edge)
    e_te, _, g_te = edge_tokens(test, edge)
    base = InteriorModel(i_tr)
    tr = TransformModel(base, edge).fit(e_tr)
    voc = MemoryModel(e_tr, base.prob)
    both = MemoryModel(e_tr, tr.prob)
    lp = {
        "M0": np.array([math.log2(base.prob(w)) for w in e_te]),
        "M_voc": np.array([math.log2(voc.prob(w)) for w in e_te]),
        "M_tr": np.array([math.log2(tr.prob(w)) for w in e_te]),
        "M_both": np.array([math.log2(both.prob(w)) for w in e_te]),
    }
    lp_train = {
        "M0": float(np.mean([math.log2(base.prob(w)) for w in e_tr])),
        "M_voc": float(np.mean([math.log2(voc.prob(w)) for w in e_tr])),
        "M_tr": float(np.mean([math.log2(tr.prob(w)) for w in e_tr])),
        "M_both": float(np.mean([math.log2(both.prob(w)) for w in e_tr])),
    }
    d_tr_voc = lp["M_tr"] - lp["M_voc"]
    d_both_tr = lp["M_both"] - lp["M_tr"]
    groups = np.array(g_te, dtype=object)
    uniq = np.unique(groups)
    mem = {g: np.flatnonzero(groups == g) for g in uniq}
    rng = rng_for(f"H12|{edge}|{train.name}|{test.name}")
    boots, boots2 = [], []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([mem[g] for g in pick])
        boots.append(d_tr_voc[idx].mean())
        boots2.append(d_both_tr[idx].mean())
    boots = np.array(boots)
    top = lambda d: sorted(((g, round(v, 4)) for g, v in d.items()), key=lambda kv: -kv[1])[:6]  # noqa: E731
    return {"edge": edge, "train": train.name, "test": test.name, "n_train_edge": len(e_tr), "n_test_edge": len(e_te),
            "n_train_interior": len(i_tr),
            "LL_test": {k: float(v.mean()) for k, v in lp.items()}, "LL_train": lp_train,
            "dLL_tr_minus_voc": float(d_tr_voc.mean()), "dLL_ci": ci(boots),
            "p": (1 + int(np.sum(boots <= 0))) / (1 + len(boots)),
            "dLL_both_minus_tr": float(d_both_tr.mean()), "dLL_both_minus_tr_ci": ci(np.array(boots2)),
            "lambda": [float(x) for x in tr.lam], "b_voc": voc.b, "b_both": both.b,
            "top_pi_added_glyph": top(tr.pi), "top_rho_replacing_glyph": top(tr.rho)}
