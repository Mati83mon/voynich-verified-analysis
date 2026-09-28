"""Statistical primitives shared by the analyses.

All randomness goes through numpy Generators created by `rng_for(name)`, so every result is
reproducible from the global seed and the test name.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

import numpy as np
from scipy.stats import fisher_exact

from analysis.corpus import UNK, Corpus

GLOBAL_SEED = 20260928
N_PERM_PRIMARY = 10_000
N_PERM_SECONDARY = 2_000
N_BOOT = 1_000
N_DEBIAS = 200
GALLOWS = frozenset("ptkf")


def rng_for(name: str) -> np.random.Generator:
    """Deterministic generator: global seed + stable hash of the test name."""
    h = int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "little")
    return np.random.default_rng([GLOBAL_SEED, h])


# ------------------------------------------------------------------------------------------------
# p-values and multiple testing
# ------------------------------------------------------------------------------------------------
def perm_p(observed: float, null: np.ndarray, alternative: str = "greater") -> float:
    null = np.asarray(null, dtype=float)
    null = null[~np.isnan(null)]          # +inf is a legitimate value (feature absent from the interior)
    if null.size == 0 or np.isnan(observed):
        raise ValueError("statistic undefined: the feature does not occur in this population")
    if alternative == "greater":
        k = int(np.sum(null >= observed - 1e-12))
    elif alternative == "less":
        k = int(np.sum(null <= observed + 1e-12))
    else:
        raise ValueError(alternative)
    return (1 + k) / (1 + null.size)


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    """Holm step-down adjusted p-values (monotone, capped at 1)."""
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m = len(items)
    adj: dict[str, float] = {}
    running = 0.0
    for i, (k, p) in enumerate(items):
        val = min(1.0, (m - i) * p)
        running = max(running, val)
        adj[k] = running
    return adj


def fisher_greater(a_hit: int, a_n: int, b_hit: int, b_n: int) -> float:
    if min(a_n, b_n) <= 0:
        raise ValueError("empty group in Fisher test")
    return float(fisher_exact([[a_hit, a_n - a_hit], [b_hit, b_n - b_hit]], alternative="greater")[1])


def rate_ratio(a_hit: int, a_n: int, b_hit: int, b_n: int) -> float:
    ra, rb = a_hit / a_n, b_hit / b_n
    if rb == 0:
        return math.inf if ra > 0 else float("nan")
    return ra / rb


# ------------------------------------------------------------------------------------------------
# Information measures on integer-coded variables
# ------------------------------------------------------------------------------------------------
def entropy_bits(x: np.ndarray) -> float:
    _, c = np.unique(x, return_counts=True)
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum())


def mutual_information(x: np.ndarray, y: np.ndarray) -> float:
    """Plug-in MI in bits between two integer-coded arrays."""
    x = np.asarray(x)
    y = np.asarray(y)
    if x.shape != y.shape or x.size == 0:
        raise ValueError("MI needs two non-empty arrays of equal length")
    _, xi = np.unique(x, return_inverse=True)
    _, yi = np.unique(y, return_inverse=True)
    kx, ky = xi.max() + 1, yi.max() + 1
    joint = np.bincount(xi * ky + yi, minlength=kx * ky).reshape(kx, ky).astype(float)
    return _mi_from_joint(joint)


def _mi_from_joint(joint: np.ndarray) -> float:
    n = joint.sum()
    if n == 0:
        return 0.0
    pxy = joint / n
    px = pxy.sum(1, keepdims=True)
    py = pxy.sum(0, keepdims=True)
    nz = pxy > 0
    return float((pxy[nz] * np.log2(pxy[nz] / (px @ py)[nz])).sum())


def debiased_mi(x: np.ndarray, y: np.ndarray, rng: np.random.Generator, n_shuffle: int = N_DEBIAS) -> tuple[float, float, float]:
    """MI minus the mean MI after shuffling y (removes finite-sample bias). Returns (debiased, raw, bias)."""
    raw = mutual_information(x, y)
    y = np.asarray(y)
    null = np.empty(n_shuffle)
    for i in range(n_shuffle):
        null[i] = mutual_information(x, rng.permutation(y))
    bias = float(null.mean())
    return raw - bias, raw, bias


# ------------------------------------------------------------------------------------------------
# Position arrays: lines flattened into token arrays with start offsets
# ------------------------------------------------------------------------------------------------
@dataclass
class PositionArrays:
    tokens: list[str]            # flattened tokens (UNK kept)
    valid: np.ndarray            # 1.0 for readable tokens, 0.0 for UNK
    starts: np.ndarray           # start offset of each line
    lengths: np.ndarray          # tokens per line
    line_folio: np.ndarray       # folio/doc label per line (object array)
    para_start: np.ndarray       # bool per line

    @property
    def n_lines(self) -> int:
        return len(self.starts)


def position_arrays(corpus: Corpus, min_len: int = 3, line_filter=None) -> PositionArrays:
    toks: list[str] = []
    starts, lengths, folios, pstart = [], [], [], []
    for ln in corpus.lines:
        if len(ln.tokens) < min_len:
            continue
        if line_filter is not None and not line_filter(ln):
            continue
        starts.append(len(toks))
        lengths.append(len(ln.tokens))
        folios.append(ln.folio)
        pstart.append(ln.para_start)
        toks.extend(ln.tokens)
    if not starts:
        raise ValueError(f"no lines with >= {min_len} tokens in {corpus.name}")
    valid = np.array([0.0 if t == UNK else 1.0 for t in toks])
    return PositionArrays(toks, valid, np.array(starts), np.array(lengths), np.array(folios, dtype=object),
                          np.array(pstart, dtype=bool))


def feature_matrix(pa: PositionArrays, feature) -> np.ndarray:
    """Binary feature per token (0 for UNK). `feature(token) -> bool`. Returns shape (N,)."""
    return np.array([1.0 if (t != UNK and feature(t)) else 0.0 for t in pa.tokens])


def random_first_last(pa: PositionArrays, rng: np.random.Generator, size: int) -> tuple[np.ndarray, np.ndarray]:
    """Within-line permutation null: the token landing in F is uniform over the line, the token landing
    in L is uniform over the remaining positions. Returns absolute token indices, shape (size, n_lines)."""
    n = pa.lengths
    f = rng.integers(0, n, size=(size, len(n)))
    l_ = rng.integers(0, n - 1, size=(size, len(n)))
    l_ = l_ + (l_ >= f)
    return pa.starts + f, pa.starts + l_


def observed_first_last(pa: PositionArrays) -> tuple[np.ndarray, np.ndarray]:
    return pa.starts[None, :], (pa.starts + pa.lengths - 1)[None, :]


def enrichment(x: np.ndarray, valid: np.ndarray, f_idx: np.ndarray, l_idx: np.ndarray, which: str) -> np.ndarray:
    """Rate of feature x at F (or L) divided by its rate at interior positions of the same lines.

    x, valid: per-token arrays restricted to the lines of `pa` (flattened). f_idx/l_idx: (B, n_lines).
    Returns E per row of f_idx (shape (B,)). Interior = all tokens of these lines except F and L.
    """
    tot_x, tot_v = x.sum(), valid.sum()
    fx, fv = x[f_idx].sum(1), valid[f_idx].sum(1)
    lx, lv = x[l_idx].sum(1), valid[l_idx].sum(1)
    ix, iv = tot_x - fx - lx, tot_v - fv - lv
    with np.errstate(divide="ignore", invalid="ignore"):
        rate_i = ix / iv
        if which == "F":
            return (fx / fv) / rate_i
        if which == "L":
            return (lx / lv) / rate_i
    raise ValueError(which)


def enrichment_test(pa: PositionArrays, feature, which: str, n_perm: int, rng: np.random.Generator,
                    batch: int = 1000) -> dict:
    """Observed enrichment and one-sided within-line permutation p-value."""
    x = feature_matrix(pa, feature)
    f0, l0 = observed_first_last(pa)
    obs = float(enrichment(x, pa.valid, f0, l0, which)[0])
    null = []
    done = 0
    while done < n_perm:
        b = min(batch, n_perm - done)
        f, l_ = random_first_last(pa, rng, b)
        null.append(enrichment(x, pa.valid, f, l_, which))
        done += b
    null = np.concatenate(null)
    idx = pa.starts if which == "F" else pa.starts + pa.lengths - 1
    k_pos = int(x[idx].sum())
    n_pos = int(pa.valid[idx].sum())
    k_all, n_all = int(x.sum()), int(pa.valid.sum())
    return {"E": obs, "p": perm_p(obs, null, "greater"), "n_perm": n_perm,
            "null_mean": float(np.nanmean(null)), "null_q99": float(np.nanquantile(null, 0.99)),
            "k_pos": k_pos, "n_pos": n_pos, "k_interior": k_all - k_pos - _other_end(x, pa, which),
            "n_interior": n_all - n_pos - _other_end(pa.valid, pa, which), "lines": pa.n_lines}


def _other_end(arr: np.ndarray, pa: PositionArrays, which: str) -> int:
    idx = pa.starts + pa.lengths - 1 if which == "F" else pa.starts
    return int(arr[idx].sum())


def bootstrap_groups(groups: np.ndarray, rng: np.random.Generator, n_boot: int = N_BOOT) -> list[np.ndarray]:
    """Resample group labels with replacement; returns a list of index arrays into `groups`."""
    uniq = np.unique(groups)
    members = {g: np.flatnonzero(groups == g) for g in uniq}
    out = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        out.append(np.concatenate([members[g] for g in pick]))
    return out


def ci(values: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    a = (1 - level) / 2
    return float(np.quantile(v, a)), float(np.quantile(v, 1 - a))
