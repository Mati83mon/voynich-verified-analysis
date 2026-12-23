"""Series 23 (R27): surrogate models of VMS fitted on VMS TRAIN (part A) and the literature metrics (part B).

Part A — which VMS properties follow from which. Each surrogate keeps a chosen set of VMS TRAIN statistics and is
random otherwise; its TEST-size samples are cut into lines and paragraphs with the VMS TRAIN distributions (no line
layer), so line effects are absent unless the model itself makes them.
  A0 IID     word lengths (in glyph units) from TRAIN tokens; units i.i.d. from the TRAIN unit distribution
  A1 EDGE    as A0, but the first and last unit drawn from the TRAIN first / last unit distributions, the inner units
             from the inner distribution; one-unit tokens from the one-unit token distribution
  A2 BIGRAM  within-word unit Markov chain of order 1 with start and end states (TRAIN tokens, token-weighted)
  A3 TRIGRAM as A2 with order 2 (context = two previous units, the start padded)
  A4 WORDS   tokens drawn i.i.d. from the TRAIN token frequencies (every within-word property kept, word order random)
  A5 WBIGRAM word-level Markov chain of order 1 inside lines (TRAIN lines; a line starts from the line-initial token
             distribution; transitions only from tokens seen with a successor, otherwise a fresh line-initial draw)
Part B — two published claims, measured the same way on VMS and on the five plaintext pools (letters).
  E->S rate (Parisel 2026, arXiv:2604.19762): start-class symbols occur >= 2x as often word-initially as
             word-finally, end-class symbols the reverse; E->S = share of adjacent word pairs (same line) whose first
             word ends with an end-class symbol and whose second word starts with a start-class symbol
  Delta      (Parisel 2025, arXiv:2509.10573): cross-entropy of a within-word symbol trigram model read left-to-right
             minus read right-to-left (Laplace smoothing, train on even-indexed / test on odd-indexed words and back,
             averaged); Delta > 0 means the right-to-left reading is more predictable
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict

import numpy as np

from analysis.corpus import UNK, Corpus
from methods.s16_mechanisms import units

MODELS = ("A0", "A1", "A2", "A3", "A4", "A5")
EOS = "$"
BOS = "^"


def _draw(items: list, p: np.ndarray, rng) -> object:
    return items[int(np.searchsorted(np.cumsum(p), rng.random(), side="right").clip(0, len(items) - 1))]


def _dist(c: Counter) -> tuple[list, np.ndarray]:
    items = sorted(c)
    p = np.array([c[k] for k in items], dtype=float)
    return items, p / p.sum()


class Surrogates:
    def __init__(self, train: Corpus):
        toks = [t for t in train.tokens()]
        self.us = [units(t) for t in toks]
        if any(not u for u in self.us):
            raise ValueError("empty token in TRAIN")
        self.lens = _dist(Counter(len(u) for u in self.us))
        self.all_units = _dist(Counter(x for u in self.us for x in u))
        self.first = _dist(Counter(u[0] for u in self.us if len(u) >= 2))
        self.last = _dist(Counter(u[-1] for u in self.us if len(u) >= 2))
        self.inner = _dist(Counter(x for u in self.us if len(u) >= 3 for x in u[1:-1]))
        self.single = _dist(Counter(u[0] for u in self.us if len(u) == 1))
        self.lens_ge2 = _dist(Counter(len(u) for u in self.us if len(u) >= 2))
        bi: dict = defaultdict(Counter)
        tri: dict = defaultdict(Counter)
        for u in self.us:
            seq = [BOS] + u + [EOS]
            for a, b in zip(seq, seq[1:]):
                bi[a][b] += 1
            seq2 = [BOS, BOS] + u + [EOS]
            for a, b, c in zip(seq2, seq2[1:], seq2[2:]):
                tri[(a, b)][c] += 1
        self.bi = {k: _dist(v) for k, v in bi.items()}
        self.tri = {k: _dist(v) for k, v in tri.items()}
        self.words = _dist(Counter(toks))
        init, wb = Counter(), defaultdict(Counter)
        for ln in train.lines:
            t = [x for x in ln.tokens if x != UNK]
            if t:
                init[t[0]] += 1
            for a, b in zip(t, t[1:]):
                wb[a][b] += 1
        self.init = _dist(init)
        self.wb = {k: _dist(v) for k, v in wb.items()}

    def _a1(self, rng) -> str:
        n = int(_draw(*self.lens, rng))
        if n == 1:
            return _draw(*self.single, rng)
        mid = [_draw(*self.inner, rng) for _ in range(n - 2)]
        return _draw(*self.first, rng) + "".join(mid) + _draw(*self.last, rng)

    def _chain(self, rng, order: int) -> str:
        out: list[str] = []
        ctx = (BOS, BOS)
        while True:
            if order == 1:
                nxt = _draw(*self.bi[out[-1] if out else BOS], rng)
            else:
                nxt = _draw(*self.tri[ctx], rng)
            if nxt == EOS:
                if not out:
                    raise RuntimeError("empty word from the chain")
                return "".join(out)
            out.append(nxt)
            ctx = (ctx[1], nxt)
            if len(out) > 40:
                raise RuntimeError("runaway word from the chain")

    def stream(self, model: str, n: int, rng) -> list[str]:
        if model == "A0":
            return ["".join(_draw(*self.all_units, rng) for _ in range(int(_draw(*self.lens, rng)))) for _ in range(n)]
        if model == "A1":
            return [self._a1(rng) for _ in range(n)]
        if model in ("A2", "A3"):
            return [self._chain(rng, 1 if model == "A2" else 2) for _ in range(n)]
        if model == "A4":
            return [_draw(*self.words, rng) for _ in range(n)]
        if model == "A5":
            out, prev = [], None
            while len(out) < n:
                if prev is None or prev not in self.wb:
                    prev = _draw(*self.init, rng)
                else:
                    prev = _draw(*self.wb[prev], rng)
                out.append(prev)
            return out
        raise ValueError(model)


# ======================================================================================================================
# part B
# ======================================================================================================================
def e_to_s(words_by_line: list[list[list[str]]]) -> dict:
    """words_by_line: lines, each a list of words, each word a list of symbols."""
    ini, fin = Counter(), Counter()
    for line in words_by_line:
        for w in line:
            ini[w[0]] += 1
            fin[w[-1]] += 1
    start = {s for s in ini if ini[s] >= 2 * fin.get(s, 0) and ini[s] > 0}
    end = {s for s in fin if fin[s] >= 2 * ini.get(s, 0) and fin[s] > 0}
    pairs = hits = 0
    for line in words_by_line:
        for a, b in zip(line, line[1:]):
            pairs += 1
            hits += a[-1] in end and b[0] in start
    if pairs < 1000:
        raise ValueError(f"only {pairs} word pairs")
    return {"rate": hits / pairs, "n_pairs": pairs, "n_start": len(start), "n_end": len(end)}


def _xent(train: list[list[str]], test: list[list[str]]) -> float:
    tri, ctx = Counter(), Counter()
    V = len({s for w in train for s in w} | {s for w in test for s in w}) + 1
    for w in train:
        seq = [BOS, BOS] + w + [EOS]
        for a, b, c in zip(seq, seq[1:], seq[2:]):
            tri[(a, b, c)] += 1
            ctx[(a, b)] += 1
    tot, n = 0.0, 0
    for w in test:
        seq = [BOS, BOS] + w + [EOS]
        for a, b, c in zip(seq, seq[1:], seq[2:]):
            tot -= math.log2((tri[(a, b, c)] + 1) / (ctx[(a, b)] + V))
            n += 1
    return tot / n


def delta_direction(words: list[list[str]], n_boot: int, rng) -> dict:
    """Delta = X_LTR - X_RTL (bits per symbol); bootstrap over words for a 95% interval."""
    if len(words) < 2000:
        raise ValueError(f"only {len(words)} words")

    def one(ws):
        a, b = ws[0::2], ws[1::2]
        ltr = (_xent(a, b) + _xent(b, a)) / 2
        ra, rb = [w[::-1] for w in a], [w[::-1] for w in b]
        rtl = (_xent(ra, rb) + _xent(rb, ra)) / 2
        return ltr - rtl
    d = one(words)
    boots = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(words), size=len(words))
        boots.append(one([words[int(i)] for i in idx]))
    if not boots:
        return {"delta": d, "ci95": None, "n_words": len(words)}
    lo, hi = np.quantile(boots, [0.025, 0.975])
    return {"delta": d, "ci95": [float(lo), float(hi)], "n_words": len(words)}
