"""Series 11 (R15 part E): robustness of the token-level Fisher tests H5-H7 to clustering on folios and repeated types.

E1  folio-stratified permutation: A/B labels permuted inside every folio among the tokens that satisfy the predicate,
    10 000 permutations, statistic RR, one-sided p = (1 + #{RR* >= RR}) / (1 + n_perm).
E2  folio bootstrap: folios drawn with replacement (2 000), RR from the summed hits and counts, 2.5-97.5% quantiles.
E3  type level (descriptive): every type counted once in A and once in B; one-sided Fisher.
Populations, predicates and hit rules are those of analysis.h5_prefixation (series 1).
"""
from __future__ import annotations

import numpy as np

from analysis import h5_prefixation as h5
from analysis.corpus import UNK, Corpus
from analysis.stats import GALLOWS, fisher_greater, rate_ratio, rng_for

N_PERM = 10_000
N_BOOT = 2_000
TESTS = ("H5a", "H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7")
RR_THRESHOLD = 1.5


def _collect_f(corpus: Corpus, position: str, pop: str, pred) -> list[tuple[str, str]]:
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
        out.extend((w, ln.folio) for w in cand if w != UNK and pred(w))
    return out


def spec(test: str, vocab: frozenset[str]):
    """(A tokens spec, B tokens spec, hit rule) for one test, exactly as in h5_prefixation."""
    if test.startswith("H5"):
        g = "y" if test == "H5a" else test[-1]
        pred = lambda w: w[0] == g and len(w) >= 3  # noqa: E731
        return ("F", "non_para_start", pred), ("I", "all", pred), h5._hit_prefix(vocab)
    if test == "H6":
        pred = lambda w: w[0] in GALLOWS and len(w) >= 3  # noqa: E731
        return ("F", "para_start", pred), ("I", "all", pred), h5._hit_prefix(vocab)
    if test == "H7":
        pred = lambda w: w[-1] == "m" and len(w) >= 2  # noqa: E731
        return ("L", "all", pred), ("I", "all", pred), h5._hit_final_variant(vocab)
    raise ValueError(test)


def _ci_with_inf(v: np.ndarray) -> tuple[float, float]:
    """2.5-97.5% quantiles; +inf (no hit in B) sorts as the largest value, NaN (empty group) is dropped."""
    w = v[~np.isnan(v)]
    if w.size == 0:
        return (float("nan"), float("nan"))
    w = np.where(np.isinf(w), 1e300, w)
    lo, hi = (float(np.quantile(w, a)) for a in (0.025, 0.975))
    return (float("inf") if lo >= 1e299 else lo, float("inf") if hi >= 1e299 else hi)


def _rr(hits: np.ndarray, is_a: np.ndarray) -> float:
    na, nb = int(is_a.sum()), int((~is_a).sum())
    return rate_ratio(int(hits[is_a].sum()), na, int(hits[~is_a].sum()), nb)


def analyse(corpus: Corpus, vocab: frozenset[str], test: str, n_perm: int = N_PERM, n_boot: int = N_BOOT) -> dict:
    sa, sb, hit = spec(test, vocab)
    a = _collect_f(corpus, *sa)
    b = _collect_f(corpus, *sb)
    words = [w for w, _ in a] + [w for w, _ in b]
    fol = np.array([f for _, f in a] + [f for _, f in b], dtype=object)
    is_a = np.zeros(len(words), dtype=bool)
    is_a[:len(a)] = True
    hits = np.array([hit(w) for w in words], dtype=bool)
    orig = h5.compare([w for w, _ in a], [w for w, _ in b], hit)
    rr = _rr(hits, is_a)
    # E1 - folio-stratified permutation of the labels
    codes = {f: i for i, f in enumerate(sorted(set(fol)))}
    fc = np.array([codes[f] for f in fol])
    order0 = np.lexsort((np.arange(len(words)), fc))          # slots grouped by folio
    lab_sorted = is_a[order0]
    rng = rng_for(f"S11-H5|{test}")
    ge = 0
    null = np.empty(n_perm)
    for k in range(n_perm):
        perm = np.lexsort((rng.random(len(words)), fc[order0]))
        lab = np.empty_like(is_a)
        lab[order0] = lab_sorted[perm]
        null[k] = _rr(hits, lab)
        if null[k] >= rr - 1e-12:
            ge += 1
    p_strat = None if np.isnan(rr) else (1 + ge) / (1 + n_perm)      # RR undefined (no hit in A nor B)
    # E2 - folio bootstrap of RR
    rngb = rng_for(f"S11-H5B|{test}")
    uniq = np.array(sorted(codes.values()))
    ha = np.bincount(fc, weights=(hits & is_a).astype(float), minlength=len(uniq))
    na = np.bincount(fc, weights=is_a.astype(float), minlength=len(uniq))
    hb = np.bincount(fc, weights=(hits & ~is_a).astype(float), minlength=len(uniq))
    nb = np.bincount(fc, weights=(~is_a).astype(float), minlength=len(uniq))
    boots = np.empty(n_boot)
    for k in range(n_boot):
        pick = rngb.choice(uniq, size=len(uniq), replace=True)
        boots[k] = rate_ratio(int(ha[pick].sum()), int(na[pick].sum()), int(hb[pick].sum()), int(nb[pick].sum()))
    lo, hi = _ci_with_inf(boots)
    # E3 - type level
    ta, tb = sorted(set(w for w, _ in a)), sorted(set(w for w, _ in b))
    tha, thb = sum(1 for w in ta if hit(w)), sum(1 for w in tb if hit(w))
    return {"test": test, "n_A": len(a), "n_B": len(b), "hits_A": int(hits[is_a].sum()), "hits_B": int(hits[~is_a].sum()),
            "RR": rr, "p_fisher": orig["p"], "RR_series1_function": orig["RR"], "n_folios": len(uniq),
            "E1_p_strat": p_strat, "E1_null_mean": float(np.nanmean(null)) if np.isfinite(null).any() else None, "n_perm": n_perm,
            "E2_RR_ci": [lo, hi], "n_boot": n_boot,
            "E3_types": {"n_A": len(ta), "hits_A": tha, "n_B": len(tb), "hits_B": thb,
                         "RR": rate_ratio(tha, len(ta), thb, len(tb)) if ta and tb else float("nan"),
                         "p_fisher": fisher_greater(tha, len(ta), thb, len(tb)) if ta and tb else 1.0}}
