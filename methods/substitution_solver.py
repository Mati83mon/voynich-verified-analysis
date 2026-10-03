"""Part C (R11 §C.3): substitution solver — simulated annealing (Metropolis acceptance) scored by a character 4-gram LM.

Variants
    V1  monoalphabetic: start = frequency-rank alignment (unit of rank k -> letter of rank k mod (V-1)); moves = swaps
    V2  homophonic (many-to-one): moves = reassign one unit (p = 0.5) or swap two units (p = 0.5)
    V3  positional: unit = (cipher unit, position class in the word I/M/F/S); moves as V2

Cipher text is a list of words, each a list of unit strings. The word boundary maps to the LM boundary (id 0) and is fixed.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
from numba import njit

from methods.charlm import SPACE, CharLM

VARIANTS = ("V1", "V2", "V3")
N_ITER = {"V1": 50_000, "V2": 200_000, "V3": 200_000}
N_RESTARTS = 3
N_T0_SAMPLES = 500
POS_CLASSES = ("I", "M", "F", "S")


def pos_class(i: int, n: int) -> str:
    if n == 1:
        return "S"
    if i == 0:
        return "I"
    if i == n - 1:
        return "F"
    return "M"


def augment(words: list[list[str]], variant: str) -> list[list[str]]:
    if variant != "V3":
        return words
    return [[f"{u}␟{pos_class(i, len(w))}" for i, u in enumerate(w)] for w in words]


@dataclass
class Problem:
    units: list[str]                 # unit inventory (index 1..U); index 0 = boundary
    grams: np.ndarray                # (n_g, order) unique cipher n-grams over unit ids (0 = boundary), int16
    counts: np.ndarray               # (n_g,) multiplicities
    unit_ptr: np.ndarray             # CSR over units into the per-unit copies below
    unit_grams: np.ndarray           # (sum_u m_u, order) copies of the grams containing unit u (contiguous per unit)
    unit_counts: np.ndarray          # (sum_u m_u,) their multiplicities
    unit_freq: np.ndarray            # token frequency of each unit in TRAIN (index 0 unused)

    @property
    def U(self) -> int:
        return len(self.units)


def build_problem(train_words: list[list[str]], order: int) -> Problem:
    freq = Counter(u for w in train_words for u in w)
    if not freq:
        raise ValueError("empty cipher text")
    units = [u for u, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))]
    if len(units) >= 32_000:
        raise ValueError("too many units for int16 storage")
    uid = {u: i + 1 for i, u in enumerate(units)}
    stream = [0]
    for w in train_words:
        if not w:
            raise ValueError("empty cipher word")
        stream.extend(uid[u] for u in w)
        stream.append(0)
    s = np.concatenate([np.zeros(order - 1, dtype=np.int64), np.asarray(stream, dtype=np.int64)])
    win = np.lib.stride_tricks.sliding_window_view(s, order)[1:]      # windows predicting stream[1:]
    grams, counts = np.unique(win, axis=0, return_counts=True)
    lists: list[list[int]] = [[] for _ in range(len(units) + 1)]
    for gi, g in enumerate(grams):
        for u in set(int(x) for x in g if x != 0):
            lists[u].append(gi)
    ptr = np.zeros(len(units) + 2, dtype=np.int64)
    for u in range(1, len(units) + 1):
        ptr[u + 1] = ptr[u] + len(lists[u])
    flat = np.array([gi for u in range(1, len(units) + 1) for gi in lists[u]], dtype=np.int64)
    uf = np.zeros(len(units) + 1)
    for u, c in freq.items():
        uf[uid[u]] = c
    g16 = grams.astype(np.int16)
    return Problem(units, g16, counts.astype(np.float64), ptr, np.ascontiguousarray(g16[flat]),
                   counts.astype(np.float64)[flat], uf)


@njit(cache=True)
def _gram_score(g, key, logp, V, order):
    idx = 0
    for j in range(order):
        idx = idx * V + key[g[j]]
    return logp[idx]


@njit(cache=True)
def _total(grams, counts, key, logp, V, order):
    s = 0.0
    for i in range(grams.shape[0]):
        s += counts[i] * _gram_score(grams[i], key, logp, V, order)
    return s


@njit(cache=True)
def _list_delta_re(ug, uc, uw, a, b, key, dl, logp, V, order):
    """Reassignment of the list owner: its letter changes by dl. uw[p] = sum of V**(order-1-j) over owner slots j."""
    d = 0.0
    for p in range(a, b):
        io = 0
        for j in range(order):
            io = io * V + key[ug[p, j]]
        d += uc[p] * (logp[io + dl * uw[p]] - logp[io])
    return d


@njit(cache=True)
def _list_delta_sw(ug, uc, uw, a, b, key, dl_own, other, dl_other, skip_other, powv, logp, V, order):
    """Swap: the owner's letter changes by dl_own, unit `other` by dl_other; grams containing `other` are skipped when
    skip_other (they were already counted in the other unit's list)."""
    d = 0.0
    for p in range(a, b):
        io = 0
        wo = 0
        for j in range(order):
            x = ug[p, j]
            io = io * V + key[x]
            if x == other:
                wo += powv[j]
        if skip_other and wo > 0:
            continue
        d += uc[p] * (logp[io + dl_own * uw[p] + dl_other * wo] - logp[io])
    return d


@njit(cache=True)
def _delta(ptr, ug, uc, uw, powv, key, u1, l1, u2, logp, V, order):
    """Score change of: reassign key[u1] := l1 (u2 == 0) or swap the images of u1 and u2 (u2 > 0)."""
    if u2 == 0:
        return _list_delta_re(ug, uc, uw, ptr[u1], ptr[u1 + 1], key, l1 - key[u1], logp, V, order)
    d12 = key[u2] - key[u1]
    d = _list_delta_sw(ug, uc, uw, ptr[u1], ptr[u1 + 1], key, d12, u2, -d12, False, powv, logp, V, order)
    d += _list_delta_sw(ug, uc, uw, ptr[u2], ptr[u2 + 1], key, -d12, u1, d12, True, powv, logp, V, order)
    return d


@njit(cache=True)
def _propose(U, V, swap_only):
    """Returns (u1, l1_flag, u2): l1_flag < 0 means swap of u1 and u2, otherwise reassign u1 -> letter l1_flag."""
    if swap_only or np.random.random() < 0.5:
        u1 = 1 + np.random.randint(U)
        u2 = 1 + np.random.randint(U)
        while u2 == u1 and U > 1:
            u2 = 1 + np.random.randint(U)
        return u1, -1, u2
    u1 = 1 + np.random.randint(U)
    l1 = 1 + np.random.randint(V - 1)
    return u1, l1, 0


@njit(cache=True)
def _anneal(grams, counts, ptr, ug, uc, uw, powv, key0, logp, V, order, n_iter, swap_only, n_t0, seed):
    np.random.seed(seed)
    key = key0.copy()
    U = key.shape[0] - 1
    # T0 = median |delta| of n_t0 random proposals at the start key
    ds = np.empty(n_t0)
    for i in range(n_t0):
        u1, l1, u2 = _propose(U, V, swap_only)
        if l1 < 0:
            d = _delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
        else:
            d = _delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
        ds[i] = abs(d)
    t0 = np.median(ds)
    if t0 <= 0:
        t0 = 1.0
    cur = _total(grams, counts, key, logp, V, order)
    best = cur
    best_key = key.copy()
    for it in range(n_iter):
        T = t0 * (1.0 - it / n_iter)
        u1, l1, u2 = _propose(U, V, swap_only)
        if l1 < 0:
            if key[u1] == key[u2]:
                continue
            d = _delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
        else:
            if l1 == key[u1]:
                continue
            d = _delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
        if d >= 0 or (T > 0 and np.random.random() < math.exp(d / T)):
            if l1 < 0:
                tmp = key[u1]
                key[u1] = key[u2]
                key[u2] = tmp
            else:
                key[u1] = l1
            cur += d
            if cur > best:
                best = cur
                best_key[:] = key
    return best_key, _total(grams, counts, best_key, logp, V, order), t0


def owner_weights(problem: Problem, V: int, order: int) -> tuple[np.ndarray, np.ndarray]:
    """uw[p] = sum over slots j of list entry p holding the list owner of V**(order-1-j); powv[j] = V**(order-1-j)."""
    powv = np.array([V ** (order - 1 - j) for j in range(order)], dtype=np.int64)
    owner = np.repeat(np.arange(len(problem.unit_ptr) - 1, dtype=np.int64), np.diff(problem.unit_ptr))
    uw = ((problem.unit_grams.astype(np.int64) == owner[:, None]) * powv[None, :]).sum(axis=1)
    return uw.astype(np.int64), powv


def initial_key(problem: Problem, lm: CharLM) -> np.ndarray:
    """Frequency-rank alignment: unit of rank k -> LM letter of rank (k mod (V-1))."""
    letters = np.argsort(-lm.log_uni[1:], kind="stable") + 1
    key = np.zeros(problem.U + 1, dtype=np.int64)
    for k in range(problem.U):                        # units are already sorted by decreasing frequency
        key[k + 1] = letters[k % len(letters)]
    return key


@dataclass
class SolveResult:
    key: dict[str, int]          # unit -> LM symbol id
    train_score: float           # natural-log LM score of the decrypted TRAIN
    restarts: list[dict]


def solve(train_words: list[list[str]], lm: CharLM, variant: str, seeds: list[int],
          n_iter: int | None = None) -> SolveResult:
    if variant not in VARIANTS:
        raise ValueError(variant)
    words = augment(train_words, variant)
    prob = build_problem(words, lm.order)
    flat_lp = lm.flat()
    key0 = initial_key(prob, lm)
    uw, powv = owner_weights(prob, lm.V, lm.order)
    n_it = N_ITER[variant] if n_iter is None else n_iter
    best = None
    rest = []
    for s in seeds:
        k, sc, t0 = _anneal(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv, key0,
                            flat_lp, lm.V, lm.order, n_it, variant == "V1", N_T0_SAMPLES, int(s))
        rest.append({"seed": int(s), "train_score": float(sc), "T0": float(t0)})
        if best is None or sc > best[1]:
            best = (k, sc)
    key = {u: int(best[0][i + 1]) for i, u in enumerate(prob.units)}
    return SolveResult(key, float(best[1]), rest)


def most_frequent_letter(lm: CharLM) -> int:
    return int(np.argmax(lm.log_uni[1:]) + 1)


def decrypt(words: list[list[str]], key: dict[str, int], variant: str, fallback: int) -> list[list[int]]:
    return [[key.get(u, fallback) for u in w] for w in augment(words, variant)]


def to_stream(dec: list[list[int]]) -> np.ndarray:
    out = [SPACE]
    for w in dec:
        out.extend(w)
        out.append(SPACE)
    return np.asarray(out, dtype=np.int64)


def accuracy(dec: list[list[int]], truth: list[list[int]]) -> float:
    if len(dec) != len(truth):
        raise ValueError("word counts differ")
    hit = tot = 0
    for a, b in zip(dec, truth):
        if len(a) != len(b):
            raise ValueError("word lengths differ")
        hit += sum(1 for x, y in zip(a, b) if x == y)
        tot += len(b)
    return hit / tot


def key_agreement(k1: dict[str, int], k2: dict[str, int], train_words: list[list[str]], variant: str,
                  coverage: float = 0.9) -> float:
    """Share of units (those covering `coverage` of TRAIN unit tokens) with identical images in both keys."""
    freq = Counter(u for w in augment(train_words, variant) for u in w)
    tot = sum(freq.values())
    acc = 0
    chosen = []
    for u, c in freq.most_common():
        if acc >= coverage * tot:
            break
        chosen.append(u)
        acc += c
    shared = [u for u in chosen if u in k1 and u in k2]
    if not shared:
        raise ValueError("no shared units")
    return sum(1 for u in shared if k1[u] == k2[u]) / len(shared)
