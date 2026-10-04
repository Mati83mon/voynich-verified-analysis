"""H-K1 (R12 §4.2): zodiac labels as a fixed day code — S1, background null, synthetic mechanism map, S2, decision."""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from analysis.stats import rng_for
from calibration import ciphers as K
from calibration import verbose_ciphers as VC
from cribs.lists import LATIN_ORDINALS, SIGNS

N_NULL = 10_000
N_SYNTH = 20
REJECT_BELOW = 0.5
CONSISTENT_FROM = 0.8


def s1(labels_by_sign: dict[str, list[str]]) -> float:
    """Share of labels whose string occurs among the labels of at least one other sign."""
    signs_of = defaultdict(set)
    for s, labs in labels_by_sign.items():
        for lab in labs:
            signs_of[lab].add(s)
    tot = sum(len(v) for v in labels_by_sign.values())
    if tot == 0:
        raise ValueError("no labels")
    hit = sum(1 for s, labs in labels_by_sign.items() for lab in labs if len(signs_of[lab] - {s}) > 0)
    return hit / tot


def group_labels(rows) -> dict[str, list[str]]:
    out = {s: [] for s in SIGNS}
    for sign, _page, _locus, lab in rows:
        if lab is not None:
            out[sign].append(lab)
    return out


class Pool:
    """Background tokens grouped by glyph length, frequency-weighted sampling with replacement."""

    def __init__(self, tokens):
        by = defaultdict(Counter)
        for t in tokens:
            by[len(t)][t] += 1
        self.types, self.p = {}, {}
        for n, c in by.items():
            items = sorted(c.items())
            self.types[n] = [t for t, _ in items]
            w = np.array([k for _, k in items], dtype=float)
            self.p[n] = w / w.sum()

    def draw(self, n: int, rng: np.random.Generator) -> str:
        if n not in self.types:
            raise KeyError(f"no background token of length {n}")
        return self.types[n][int(rng.choice(len(self.types[n]), p=self.p[n]))]


def null_s1(labels_by_sign: dict[str, list[str]], pool: Pool, label: str, n_rep: int = N_NULL) -> np.ndarray:
    rng = rng_for(label)
    shapes = {s: [[len(t) for t in lab.split(".")] for lab in labs] for s, labs in labels_by_sign.items()}
    out = np.empty(n_rep)
    for i in range(n_rep):
        fake = {s: [".".join(pool.draw(n, rng) for n in shp) for shp in shps] for s, shps in shapes.items()}
        out[i] = s1(fake)
    return out


def s2(labels_by_sign_ordered: dict[str, list[str]], size: int = 30) -> dict:
    """Max over cyclic rotations of positional matches for every pair of signs with exactly `size` labels."""
    full = [s for s, labs in labels_by_sign_ordered.items() if len(labs) == size]
    pairs = {}
    for i in range(len(full)):
        for j in range(i + 1, len(full)):
            a, b = labels_by_sign_ordered[full[i]], labels_by_sign_ordered[full[j]]
            pairs[f"{full[i]}|{full[j]}"] = max(sum(a[k] == b[(k + r) % size] for k in range(size)) for r in range(size))
    return {"signs": full, "pairs": pairs, "total": int(sum(pairs.values()))}


def ordinal_labels(n: int) -> list[list[str]]:
    return [LATIN_ORDINALS[i % 30].split() for i in range(n)]


def mechanism_map(counts_by_sign: dict[str, int], n_rep: int = N_SYNTH) -> dict:
    """S1 when the day labels 1..n_sign are Latin ordinals under K1 (deterministic), K2 (homophones), K4 (Naibbe)."""
    alpha = sorted({c for w in LATIN_ORDINALS for c in w if c != " "})
    freq = Counter(c for w in LATIN_ORDINALS for c in w if c != " ")
    res = {"K1": [], "K2": [], "K4": []}
    for r in range(1, n_rep + 1):
        k1 = K.k1_key(alpha, rng_for(f"R12|B|K1map|K1|{r}"))
        k2 = K.k2_key(alpha, freq, rng_for(f"R12|B|K1map|K2key|{r}"))
        rng2 = rng_for(f"R12|B|K1map|K2enc|{r}")
        for mech in ("K1", "K2", "K4"):
            labs = {}
            for si, (s, n) in enumerate(counts_by_sign.items()):
                out = []
                for li, words in enumerate(ordinal_labels(n)):
                    if mech == "K1":
                        out.append(".".join(K.encipher_k1(words, k1)))
                    elif mech == "K2":
                        out.append(".".join(K.encipher_k2(words, k2, rng2)))
                    else:
                        toks, _ = VC.k4_encrypt(VC.letters_of("LAT", words),
                                                VC.int_seed(f"R12|B|K1map|K4|{r}|{si}|{li}"))
                        out.append(".".join(toks))
                labs[s] = out
            res[mech].append(s1(labs))
    return {m: {"S1": v, "mean": float(np.mean(v)), "min": float(np.min(v)), "max": float(np.max(v))}
            for m, v in res.items()}


def decide(s1_zl: float, s1_it: float) -> str:
    if s1_zl < REJECT_BELOW and s1_it < REJECT_BELOW:
        return "ODRZUCONA"
    if s1_zl >= CONSISTENT_FROM and s1_it >= CONSISTENT_FROM:
        return "ZGODNA"
    return "NIEROZSTRZYGNIĘTA"
