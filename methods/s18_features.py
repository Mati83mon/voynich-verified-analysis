"""Series 18 (R22): candidate word-structure features for separating letter-scrambling ciphers (transposition, autokey,
Vigenere) from letter-preserving substitution (mono-/homophonic), and the profile function.

All candidates work on the glyph units of the tokens (UNK dropped):
  fin  = H(last unit of a token) - H(all units)            [bits; negative when word endings are concentrated]
  ini  = H(first unit of a token) - H(all units)
  lag2 = MI(u[i], u[i+2]) over the glyph-unit stream of each line (word boundaries ignored, UNK breaks the stream),
         minus the mean MI of the same pairs with the second element permuted (5 permutations seeded by the label)
         [bits]. With the series-16 string inventory (units and unit bigrams) two units two apart always come from two
         different plaintext letters, so a cipher that scrambles the letter order (transposition) gives ~0 whatever the
         key, while letter-preserving substitution keeps the dependence of neighbouring letters.
History (docs/s18_proposal/SELF_REVIEW.md, S5): a within-token lag-3 candidate was undefined for M4 with one numeral per
letter (tokens of at most 2 units) and was dropped; the first pilot run compared fin and ini only, and both failed (every
pilot TRANS target inside the range of an R2 configuration, because the key changes the unit entropies); lag2 was added
for the second pilot run, on new seeds.
The pilot (docs/s18_proposal/pilot.py) chooses one of them as F18 before registration; `F18_CANDIDATE` names it.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for
from methods import s17_features as F17
from methods.s16_mechanisms import units

CANDIDATES = ("fin", "ini", "lag2")
N_PERM = 5
F18_CANDIDATE = "lag2"


def _H(c: Counter) -> float:
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def _token_units(c: Corpus) -> list[list[str]]:
    out = [units(t) for ln in c.lines for t in ln.tokens if t != UNK]
    if sum(len(u) for u in out) < 1000:
        raise ValueError("too few glyph units")
    return out


def _mi(x: np.ndarray, y: np.ndarray, k: int) -> float:
    n = len(x)
    joint = np.bincount(x * k + y, minlength=k * k).astype(float)
    px = np.bincount(x, minlength=k).astype(float)
    py = np.bincount(y, minlength=k).astype(float)
    nz = joint > 0
    jj = joint[nz]
    a, b = np.nonzero(joint.reshape(k, k))
    return float(np.sum(jj / n * np.log2(jj * n / (px[a] * py[b]))))


def lag2(c: Corpus, label: str) -> float:
    xs, ys, idx = [], [], {}
    for ln in c.lines:
        seq: list = []
        for t in ln.tokens:
            if t == UNK:
                seq.append(None)
                continue
            seq.extend(idx.setdefault(u, len(idx)) for u in units(t))
        for a, b in zip(seq, seq[2:]):
            if a is not None and b is not None:
                xs.append(a)
                ys.append(b)
    if len(xs) < 1000:
        raise ValueError(f"too few lag-2 unit pairs: {len(xs)}")
    x, y, k = np.array(xs), np.array(ys), len(idx)
    rng = rng_for(f"R22|F18|lag2|{label}")
    base = float(np.mean([_mi(x, y[rng.permutation(len(y))], k) for _ in range(N_PERM)]))
    return _mi(x, y, k) - base


def candidate(c: Corpus, which: str, label: str) -> float:
    if which == "lag2":
        return lag2(c, label)
    tu = _token_units(c)
    allc = Counter(u for us in tu for u in us)
    if which == "fin":
        return _H(Counter(us[-1] for us in tu if us)) - _H(allc)
    if which == "ini":
        return _H(Counter(us[0] for us in tu if us)) - _H(allc)
    raise ValueError(which)


def features(c: Corpus, label: str) -> dict[str, float]:
    """F1-F17 as in series 17 plus F18 (the registered candidate)."""
    f = F17.features(c, label)
    f["F18"] = candidate(c, F18_CANDIDATE, label)
    return f
