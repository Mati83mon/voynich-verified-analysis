"""Character n-gram language model with interpolated Kneser-Ney smoothing (R11 §C.1).

Symbols are integers 0..V-1 with 0 = word boundary (the space). A text is modelled as the stream
"_ w1 _ w2 _ ... _" (every word followed by a boundary, one leading boundary); contexts before the first symbol are padded
with boundaries. The model is stored as a dense table of log-probabilities log P(s_n | s_1..s_{n-1}) of shape V**order.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

SPACE = 0
DISCOUNT = 0.75
ORDER = 4


def stream_from_words(words: list[list[int]]) -> np.ndarray:
    """[0] + w1 + [0] + w2 + [0] ...  (words are lists of symbol ids >= 1)."""
    out = [SPACE]
    for w in words:
        if not w:
            raise ValueError("empty word")
        if min(w) < 1:
            raise ValueError("word symbols must be >= 1 (0 is the boundary)")
        out.extend(w)
        out.append(SPACE)
    return np.asarray(out, dtype=np.int64)


def ngram_counts(stream: np.ndarray, V: int, n: int) -> np.ndarray:
    """Dense counts of n-grams of the stream padded on the left with n-1 boundaries."""
    s = np.concatenate([np.zeros(n - 1, dtype=np.int64), stream])
    idx = np.zeros(len(s) - n + 1, dtype=np.int64)
    for j in range(n):
        idx = idx * V + s[j:len(s) - n + 1 + j]
    return np.bincount(idx, minlength=V ** n).astype(np.float64).reshape((V,) * n)


@dataclass
class CharLM:
    V: int
    order: int
    logp: np.ndarray        # shape (V,)*order, natural log
    log_uni: np.ndarray     # unigram log-probabilities (for G), add-0.5 smoothing

    def flat(self) -> np.ndarray:
        return np.ascontiguousarray(self.logp.reshape(-1), dtype=np.float32)

    def stream_logprob(self, stream: np.ndarray) -> tuple[float, int]:
        """Natural-log probability of stream[1:] given the model (stream[0] is the leading boundary); returns (lp, N)."""
        n = self.order
        s = np.concatenate([np.zeros(n - 1, dtype=np.int64), np.asarray(stream, dtype=np.int64)])
        idx = np.zeros(len(s) - n + 1, dtype=np.int64)
        for j in range(n):
            idx = idx * self.V + s[j:len(s) - n + 1 + j]
        lp = self.logp.reshape(-1)[idx[1:]]
        return float(lp.sum()), int(len(idx) - 1)

    def unigram_logprob(self, stream: np.ndarray) -> float:
        return float(self.log_uni[np.asarray(stream[1:], dtype=np.int64)].sum())


def train_kn(stream: np.ndarray, V: int, order: int = ORDER, D: float = DISCOUNT) -> CharLM:
    """Interpolated Kneser-Ney (Chen & Goodman 1999, fixed discount D)."""
    if order < 2:
        raise ValueError("order >= 2")
    if stream.max() >= V:
        raise ValueError("symbol id out of range")
    top = ngram_counts(stream, V, order)
    # lower-order tables: continuation counts N1+(. h w) from the next-higher raw count table
    raw = {order: top}
    for n in range(order - 1, 0, -1):
        raw[n] = ngram_counts(stream, V, n)
    cont = {}
    for n in range(1, order):
        higher = ngram_counts(stream, V, n + 1)
        cont[n] = (higher > 0).sum(axis=0).astype(np.float64)
    # unigram level: continuation counts interpolated with uniform
    c1 = cont[1]
    tot1 = c1.sum()
    if tot1 <= 0:
        raise ValueError("empty training stream")
    nplus1 = float((c1 > 0).sum())
    p = (np.maximum(c1 - D, 0.0) + D * nplus1 / V) / tot1
    for n in range(2, order + 1):
        T = top if n == order else cont[n]
        T2 = T.reshape(-1, V)
        denom = T2.sum(axis=1)
        nplus = (T2 > 0).sum(axis=1).astype(np.float64)
        lower = np.broadcast_to(p.reshape((1,) + p.shape), (V,) + p.shape).reshape(-1, V)
        with np.errstate(divide="ignore", invalid="ignore"):
            pn = (np.maximum(T2 - D, 0.0) + (D * nplus)[:, None] * lower) / denom[:, None]
        pn = np.where(denom[:, None] > 0, pn, lower)
        p = pn.reshape((V,) * n)
    uni = raw[1]
    log_uni = np.log((uni + 0.5) / (uni.sum() + 0.5 * V))
    with np.errstate(divide="ignore"):
        logp = np.log(p)
    if not np.all(np.isfinite(logp)):
        raise RuntimeError("non-finite log-probability in the language model")
    return CharLM(V, order, logp, log_uni)


def g_score(lm: CharLM, stream: np.ndarray) -> float:
    """G [bit/symbol] = (log2 P_LM - log2 P_uni) / N  (R11 §C.4)."""
    lp, n = lm.stream_logprob(stream)
    if n <= 0:
        raise ValueError("empty stream")
    return (lp - lm.unigram_logprob(stream)) / math.log(2.0) / n
