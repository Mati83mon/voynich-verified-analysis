"""Series 20 (R24): candidate features separating one substitution key for every letter position (R1) from separate keys
for word-initial / medial / final / single-letter positions (R3), and the profile function (F1-F18 + F19).

All candidates use the glyph units of tokens with at least 2 units (UNK dropped); a sample with fewer than
MIN_TOKENS such tokens is an error.
  posjsd  = JSD(distribution of the first unit, distribution of the last unit)                       [bits]
  edgemid = (JSD(first unit, non-first units) + JSD(last unit, non-last units)) / 2                    [bits]
  reuse   = share of token-final unit bigrams (token weighted) whose bigram also occurs at least twice as a
            token-initial unit bigram
With positional keys the strings written at the start and at the end of words come from different keys, so the edge
distributions separate more and the edge bigrams are shared less than with one key.
The pilot (docs/s20_proposal/pilot.py) chooses one candidate as F19 before registration; `F19_CANDIDATE` names it.
"""
from __future__ import annotations

import math
from collections import Counter

from analysis.corpus import UNK, Corpus
from methods import s18_features as F18
from methods.s16_mechanisms import units

CANDIDATES = ("posjsd", "edgemid", "reuse")
MIN_TOKENS = 500
F19_CANDIDATE = "edgemid"     # chosen by the pilot (docs/s20_proposal/pilot.json) before registration


def _jsd(a: Counter, b: Counter) -> float:
    na, nb = sum(a.values()), sum(b.values())
    out = 0.0
    for k in set(a) | set(b):
        p, q = a.get(k, 0) / na, b.get(k, 0) / nb
        m = (p + q) / 2
        if p:
            out += 0.5 * p * math.log2(p / m)
        if q:
            out += 0.5 * q * math.log2(q / m)
    return out


def candidate(c: Corpus, which: str) -> float:
    tu = [units(t) for ln in c.lines for t in ln.tokens if t != UNK]
    tu = [u for u in tu if len(u) >= 2]
    if len(tu) < MIN_TOKENS:
        raise ValueError(f"only {len(tu)} tokens with >= 2 glyph units")
    first, last = Counter(u[0] for u in tu), Counter(u[-1] for u in tu)
    if which == "posjsd":
        return _jsd(first, last)
    if which == "edgemid":
        nonfirst = Counter(x for u in tu for x in u[1:])
        nonlast = Counter(x for u in tu for x in u[:-1])
        return (_jsd(first, nonfirst) + _jsd(last, nonlast)) / 2
    if which == "reuse":
        ini = Counter(u[0] + "\x00" + u[1] for u in tu)
        fin = Counter(u[-2] + "\x00" + u[-1] for u in tu)
        shared = sum(v for b, v in fin.items() if ini.get(b, 0) >= 2)
        return shared / sum(fin.values())
    raise ValueError(which)


def features(c: Corpus, label: str) -> dict[str, float]:
    """F1-F18 as in series 18 plus F19 (the registered candidate)."""
    if F19_CANDIDATE is None:
        raise RuntimeError("F19 candidate not registered")
    f = F18.features(c, label)
    f["F19"] = candidate(c, F19_CANDIDATE)
    return f
