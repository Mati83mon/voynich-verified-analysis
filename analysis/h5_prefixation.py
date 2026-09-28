"""H5-H7: are position-marked tokens ordinary interior words with one glyph added or changed?

V_I = token types with count >= 5 among interior (I) tokens of TRAIN lines (>= 3 tokens). Frozen.
H5a/H5b  A = F tokens (lines that are not paragraph-initial) starting with glyph g, len >= 3
         B = I tokens starting with g, len >= 3;  hit(t) = t[1:] in V_I
H6       A = F tokens of paragraph-initial lines starting with a gallows, len >= 3
         B = I tokens (all lines) starting with a gallows, len >= 3; hit(t) = t[1:] in V_I
H7       A = L tokens ending in 'm', len >= 2;  B = I tokens ending in 'm', len >= 2
         hit(t) = t[:-1] + x in V_I for some x in {r, l, n, s, y, iin}
Statistic: rate ratio RR = hit-rate(A) / hit-rate(B), one-sided Fisher exact test.
"""
from __future__ import annotations

from collections import Counter

from analysis.corpus import UNK, Corpus
from analysis.stats import GALLOWS, fisher_greater, rate_ratio

MIN_VOCAB_COUNT = 5
H7_REPLACEMENTS = ("r", "l", "n", "s", "y", "iin")


def interior_vocabulary(train: Corpus, min_count: int = MIN_VOCAB_COUNT) -> frozenset[str]:
    c: Counter = Counter()
    for ln in train.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        c.update(w for w in t[1:-1] if w != UNK)
    vocab = frozenset(w for w, n in c.items() if n >= min_count)
    if not vocab:
        raise ValueError("empty interior vocabulary")
    return vocab


def _collect(corpus: Corpus, position: str, pop: str, pred) -> list[str]:
    out = []
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        if pop == "non_para_start" and ln.para_start:
            continue
        if pop == "para_start" and not ln.para_start:
            continue
        cand = [t[0]] if position == "F" else [t[-1]] if position == "L" else list(t[1:-1])
        out.extend(w for w in cand if w != UNK and pred(w))
    return out


def _hit_prefix(vocab):
    return lambda w: w[1:] in vocab


def _hit_final_variant(vocab):
    return lambda w: any(w[:-1] + x in vocab for x in H7_REPLACEMENTS)


def compare(a: list[str], b: list[str], hit) -> dict:
    ah = sum(1 for w in a if hit(w))
    bh = sum(1 for w in b if hit(w))
    if not a or not b:
        return {"n_A": len(a), "n_B": len(b), "hits_A": ah, "hits_B": bh, "RR": float("nan"), "p": 1.0}
    return {"n_A": len(a), "hits_A": ah, "rate_A": ah / len(a), "n_B": len(b), "hits_B": bh, "rate_B": bh / len(b),
            "RR": rate_ratio(ah, len(a), bh, len(b)), "p": fisher_greater(ah, len(a), bh, len(b)),
            "top_A_hits": Counter(w for w in a if hit(w)).most_common(10),
            "top_A_misses": Counter(w for w in a if not hit(w)).most_common(10)}


def h5(corpus: Corpus, vocab: frozenset[str], glyph: str) -> dict:
    pred = lambda w: w[0] == glyph and len(w) >= 3  # noqa: E731
    a = _collect(corpus, "F", "non_para_start", pred)
    b = _collect(corpus, "I", "all", pred)
    r = compare(a, b, _hit_prefix(vocab))
    r.update({"corpus": corpus.name, "glyph": glyph})
    return r


def h6(corpus: Corpus, vocab: frozenset[str]) -> dict:
    pred = lambda w: w[0] in GALLOWS and len(w) >= 3  # noqa: E731
    a = _collect(corpus, "F", "para_start", pred)
    b = _collect(corpus, "I", "all", pred)
    r = compare(a, b, _hit_prefix(vocab))
    r.update({"corpus": corpus.name})
    return r


def h7(corpus: Corpus, vocab: frozenset[str]) -> dict:
    pred = lambda w: w[-1] == "m" and len(w) >= 2  # noqa: E731
    a = _collect(corpus, "L", "all", pred)
    b = _collect(corpus, "I", "all", pred)
    r = compare(a, b, _hit_final_variant(vocab))
    r.update({"corpus": corpus.name})
    return r
