"""Series 17 (R21): profile features F1-F16 (methods.ppc) plus F17, a periodicity index of the glyph-unit stream.

F17: the glyph units of all tokens in reading order (UNK dropped, word boundaries ignored) form one sequence u. For every
lag p in 3..20, kappa(p) = share of positions i with u[i] == u[i+p]. F17 = (max kappa - median kappa) / median kappa.
A periodic polyalphabetic cipher raises kappa at multiples of its period; a homophonic or monoalphabetic cipher does not.
"""
from __future__ import annotations

import numpy as np

from analysis.corpus import UNK, Corpus
from methods import ppc as P
from methods.s16_mechanisms import units

LAGS = tuple(range(3, 21))


def periodicity(c: Corpus) -> float:
    seq = [u for ln in c.lines for t in ln.tokens if t != UNK for u in units(t)]
    if len(seq) < 1000:
        raise ValueError(f"too short for F17: {len(seq)} units")
    idx = {u: i for i, u in enumerate(sorted(set(seq)))}
    a = np.array([idx[u] for u in seq])
    k = np.array([float(np.mean(a[:-p] == a[p:])) for p in LAGS])
    med = float(np.median(k))
    if med <= 0:
        raise ValueError("median kappa is zero")
    return float((k.max() - med) / med)


def features(c: Corpus, label: str) -> dict[str, float]:
    f = P.features(c, label)
    f["F17"] = periodicity(c)
    return f
