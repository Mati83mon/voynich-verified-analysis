"""H-K3 (R12 §4.4): sign/month names in the VD decoding of the zodiac pages (computed only when some language passes
V1–V5), with its synthetic calibration."""
from __future__ import annotations

import numpy as np

from analysis.stats import rng_for
from cribs.isomorph import derangement
from cribs.lists import CRIB_LISTS, HK3_LISTS, SIGNS

N_NULL = 9_999
N_CAL = 20
POWER_MIN = 16
P_MAX = 0.05
M3_MIN = 3


def semiglobal_distance(pattern: str, text: str) -> int:
    """Minimum edit distance between `pattern` and any substring of `text` (free leading/trailing text)."""
    if not pattern:
        return 0
    prev = [0] * (len(text) + 1)                     # free start anywhere in text
    for i, pc in enumerate(pattern, start=1):
        cur = [i] + [0] * len(text)
        for j, tc in enumerate(text, start=1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (pc != tc))
        prev = cur
    return min(prev)                                 # free end


def allowed(variant: str) -> int:
    return len(variant) // 5


def names_for(lang: str) -> list[tuple[str, ...]]:
    """Per sign: all variants from the H-K3 lists of `lang`."""
    out = []
    for i in range(len(SIGNS)):
        vs = []
        for lst in HK3_LISTS[lang]:
            vs.extend(CRIB_LISTS[lst][i])
        out.append(tuple(dict.fromkeys(vs)))
    return out


def hit_matrix(names: list[tuple[str, ...]], page_texts: list[str]) -> np.ndarray:
    n = len(names)
    H = np.zeros((n, n), dtype=bool)
    for j, vs in enumerate(names):
        for i, txt in enumerate(page_texts):
            H[j, i] = any(semiglobal_distance(v, txt) <= allowed(v) for v in vs)
    return H


def test(names, page_texts, label: str, n_null: int = N_NULL) -> dict:
    H = hit_matrix(names, page_texts)
    n = len(names)
    m3 = int(sum(H[i, i] for i in range(n)))
    rng = rng_for(label)
    null = np.array([sum(H[int(d[i]), i] for i in range(n)) for d in (derangement(rng, n) for _ in range(n_null))])
    p = float((1 + np.sum(null >= m3)) / (1 + n_null))
    return {"M3": m3, "p": p, "positive": bool(p < P_MAX and m3 >= M3_MIN), "null_mean": float(null.mean())}
