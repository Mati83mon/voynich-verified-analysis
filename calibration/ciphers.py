"""Calibration ciphers with known keys (R11 §C.2). Word boundaries are kept (like the VMS spaces).

K1  monoalphabetic: bijection letter -> symbol (|symbols| = |alphabet|)
K2  homophonic: S2 = max(40, ceil(1.5 V)) symbols; h_l >= 1 homophones per letter proportional to frequency (largest
    remainders); a homophone drawn uniformly at every occurrence
K3  positional: an independent bijection for every position class in the word (I, M, F, S) onto a COMMON set of V
    symbols (the same symbol means different letters in different positions)
K4  Naibbe (Greshko's code, Latin and Italian only)

Symbols are single characters from the Unicode private-use area (U+E000...), so that a cipher word is a plain string and
the solver's units are its characters.
"""
from __future__ import annotations

import math
import random
from collections import Counter

import numpy as np

from methods.substitution_solver import pos_class

PUA = 0xE000


def symbols(n: int) -> list[str]:
    return [chr(PUA + i) for i in range(n)]


def letter_freq(words) -> Counter:
    return Counter(c for w in words for c in w)


def k1_key(alpha: list[str], rng: np.random.Generator) -> dict[str, str]:
    sym = symbols(len(alpha))
    perm = rng.permutation(len(alpha))
    return {a: sym[int(perm[i])] for i, a in enumerate(alpha)}


def homophone_counts(alpha: list[str], freq: Counter, total_symbols: int) -> dict[str, int]:
    """Largest-remainder allocation with a minimum of one homophone per letter."""
    if total_symbols < len(alpha):
        raise ValueError("fewer symbols than letters")
    tot = sum(freq.get(a, 0) for a in alpha)
    if tot <= 0:
        raise ValueError("no letter frequencies")
    extra = total_symbols - len(alpha)
    quota = {a: extra * freq.get(a, 0) / tot for a in alpha}
    base = {a: 1 + int(math.floor(quota[a])) for a in alpha}
    left = total_symbols - sum(base.values())
    for a in sorted(alpha, key=lambda a: (-(quota[a] - math.floor(quota[a])), a))[:left]:
        base[a] += 1
    if sum(base.values()) != total_symbols:
        raise RuntimeError("homophone allocation failed")
    return base


def k2_key(alpha: list[str], freq: Counter, rng: np.random.Generator) -> dict[str, list[str]]:
    s2 = max(40, int(math.ceil(1.5 * len(alpha))))
    counts = homophone_counts(alpha, freq, s2)
    sym = symbols(s2)
    perm = [sym[int(i)] for i in rng.permutation(s2)]
    key, k = {}, 0
    for a in alpha:
        key[a] = perm[k:k + counts[a]]
        k += counts[a]
    return key


def k3_key(alpha: list[str], rng: np.random.Generator) -> dict[str, dict[str, str]]:
    sym = symbols(len(alpha))
    out = {}
    for c in ("I", "M", "F", "S"):
        perm = rng.permutation(len(alpha))
        out[c] = {a: sym[int(perm[i])] for i, a in enumerate(alpha)}
    return out


def encipher_k1(words, key: dict[str, str]) -> list[str]:
    return ["".join(key[c] for c in w) for w in words]


def encipher_k2(words, key: dict[str, list[str]], rng: np.random.Generator) -> list[str]:
    out = []
    for w in words:
        out.append("".join(key[c][int(rng.integers(len(key[c])))] for c in w))
    return out


def encipher_k3(words, key: dict[str, dict[str, str]]) -> list[str]:
    return ["".join(key[pos_class(i, len(w))][c] for i, c in enumerate(w)) for w in words]


def encipher_k4(words, naibbe_module, seed: int) -> list[str]:
    """Greshko's Naibbe on the plaintext word stream (Naibbe re-spaces the plaintext itself)."""
    random.seed(seed)
    text = " ".join(words)
    cleaned = naibbe_module.clean_line(text)
    if not cleaned:
        raise ValueError("empty plaintext for Naibbe")
    return naibbe_module.encrypt_naibbe(cleaned, naibbe_module.naibbe_tables, naibbe_module.placeholder_to_glyph,
                                        use_78=False)


def as_units(cipher_words: list[str]) -> list[list[str]]:
    return [list(w) for w in cipher_words]
