"""S8-B prototype (method B, synthetic only): isomorph crib test — max number of signs explained by one consistent
letter->glyph key (maximum clique over a sign-partite compatibility graph), derangement null. Synthetic zodiac pages
built from Pliny words (not VMS); positive control = mono-substituted pages with the crib inserted once per page."""
from __future__ import annotations

import itertools
import sys
import time

import numpy as np

sys.path.insert(0, "/home/claude/work/voynich-verified-analysis")
from controls import languages as L

SIGN_SIZES = [127, 175, 203, 112, 160, 115, 106, 100, 95, 98]
LAT_SIGNS = ["pisces", "aries", "taurus", "gemini", "cancer", "leo", "uirgo", "libra", "scorpio", "sagittarius"]


def pattern(s):
    m = {}
    return tuple(m.setdefault(c, len(m)) for c in s)


def candidates(crib, tokens):
    p = pattern(crib)
    out = []
    for t in set(tokens):
        if len(t) == len(crib) and pattern(t) == p:
            out.append(dict(zip(crib, t)))
    return out


def compatible(m1, m2):
    for a, x in m1.items():
        if a in m2 and m2[a] != x:
            return False
    inv = {}
    for a, x in list(m1.items()) + list(m2.items()):
        if inv.setdefault(x, a) != a:
            return False
    return True


def max_consistent(cands_per_sign, node_cap=2_000_000):
    """Exact maximum number of signs with pairwise-compatible candidate mappings (branch and bound over signs)."""
    signs = [i for i, c in enumerate(cands_per_sign) if c]
    best = [0]
    nodes = [0]

    def rec(k, merged, count):
        nodes[0] += 1
        if nodes[0] > node_cap:
            raise RuntimeError("node cap")
        if count + (len(signs) - k) <= best[0]:
            return
        if k == len(signs):
            best[0] = max(best[0], count)
            return
        for m in cands_per_sign[signs[k]]:
            if compatible(merged, m):
                rec(k + 1, {**merged, **m}, count + 1)
                if best[0] == len(signs):
                    return
        rec(k + 1, merged, count)
    rec(0, {}, 0)
    return best[0], nodes[0]


def synth_pages(rng, words, cribs=None, key=None):
    pages = []
    for i, n in enumerate(SIGN_SIZES):
        a = int(rng.integers(0, len(words) - n))
        pg = list(words[a:a + n])
        if cribs is not None:
            pg[int(rng.integers(0, n))] = cribs[i]
        if key is not None:
            pg = ["".join(key[c] for c in w) for w in pg]
        pages.append(pg)
    return pages


def stat(pages, cribs):
    return max_consistent([candidates(c, pg) for c, pg in zip(cribs, pages)])


def derangement(rng, n):
    while True:
        p = rng.permutation(n)
        if all(p[i] != i for i in range(n)):
            return p


def main():
    rng = np.random.default_rng(1)
    words = list(L.lm_corpus("LAT"))
    alpha = sorted(set("".join(words)) | set("".join(LAT_SIGNS)))
    glyphs = list("abcdefghijklmnopqrstuvwxyz")[:len(alpha)]
    n_null = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for label, with_crib in (("POS mono+crib", True), ("NEG mono, no crib", False)):
        perm = rng.permutation(len(glyphs))
        key = {a: glyphs[perm[i]] for i, a in enumerate(alpha)}
        pages = synth_pages(rng, words, LAT_SIGNS if with_crib else None, key)
        t0 = time.time()
        M, nodes = stat(pages, LAT_SIGNS)
        null = []
        for _ in range(n_null):
            d = derangement(rng, len(LAT_SIGNS))
            null.append(stat(pages, [LAT_SIGNS[j] for j in d])[0])
        null = np.array(null)
        p = (1 + np.sum(null >= M)) / (1 + n_null)
        print(f"{label}: M={M} (nodes {nodes}); null mean {null.mean():.2f} max {null.max()}; p={p:.4f} "
              f"({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
