"""Series 2, P1-sel and P2-sel: edge markers selected on TRAIN, evaluated on TEST (registration R5.2).

P1-sel  population: all lines >= 3 tokens; statistic: E_L(g) = rate of 'last glyph = g' at L / rate in the interior.
        Candidates: glyphs that end >= max(2% of the L tokens, 10) TRAIN tokens at L.
P2-sel  population: paragraph-initial lines >= 3 tokens; statistic: E_F(g) for the first glyph.
        Candidates: glyphs that start >= max(2% of the F tokens, 5) TRAIN tokens at F.
g* = argmax E on TRAIN (ties: larger count, then code point). E = inf is allowed (glyph absent from the interior).
The TEST statistic uses the unchanged within-line permutation test of series 1 (analysis.stats.enrichment_test).
Intervals (R5.3): bootstrap over groups (folio/page for VMS and pooled corpora, line for single manuscripts).
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import N_BOOT, ci, enrichment_test, position_arrays

SPEC = {
    "P1": {"position": "L", "population": "all", "glyph": "last", "min_share": 0.02, "min_count": 10},
    "P2": {"position": "F", "population": "para_start", "glyph": "first", "min_share": 0.02, "min_count": 5},
}


def _pa(corpus: Corpus, population: str):
    if population == "all":
        return position_arrays(corpus, 3)
    if population == "para_start":
        return position_arrays(corpus, 3, line_filter=lambda ln: ln.para_start)
    raise ValueError(population)


def _edge_and_interior(pa, position: str, which: str):
    """Glyph lists at the edge position and in the interior of the same lines (readable tokens only)."""
    pick = (lambda t: t[-1]) if which == "last" else (lambda t: t[0])
    edge, inter = [], []
    for s, n in zip(pa.starts, pa.lengths):
        e = s if position == "F" else s + n - 1
        o = s + n - 1 if position == "F" else s
        for k in range(s, s + n):
            t = pa.tokens[k]
            if t == UNK:
                continue
            if k == e:
                edge.append(pick(t))
            elif k != o:
                inter.append(pick(t))
    return edge, inter


def select(train: Corpus, test_name: str) -> dict:
    """Choose g* on TRAIN. Returns the candidate table and the choice (None if no glyph qualifies)."""
    sp = SPEC[test_name]
    pa = _pa(train, sp["population"])
    edge, inter = _edge_and_interior(pa, sp["position"], sp["glyph"])
    ce, ci_ = Counter(edge), Counter(inter)
    n_e, n_i = len(edge), len(inter)
    if n_e == 0 or n_i == 0:
        return {"choice": None, "reason": "no edge or interior tokens", "candidates": []}
    thr = max(sp["min_share"] * n_e, sp["min_count"])
    cands = []
    for g, k in ce.items():
        if k < thr:
            continue
        ri = ci_.get(g, 0) / n_i
        e = math.inf if ri == 0 else (k / n_e) / ri
        cands.append({"glyph": g, "E_train": e, "k_edge": k, "n_edge": n_e, "k_interior": ci_.get(g, 0),
                      "n_interior": n_i})
    cands.sort(key=lambda c: (-c["E_train"], -c["k_edge"], c["glyph"]))
    if not cands:
        return {"choice": None, "reason": f"no glyph with >= {thr:.1f} edge tokens", "candidates": []}
    return {"choice": cands[0]["glyph"], "threshold": thr, "candidates": cands}


def feature_for(test_name: str, glyph: str):
    if SPEC[test_name]["glyph"] == "last":
        return lambda t, g=glyph: t[-1] == g
    return lambda t, g=glyph: t[0] == g


def evaluate(test: Corpus, test_name: str, feature, n_perm: int, rng) -> dict:
    sp = SPEC[test_name]
    pa = _pa(test, sp["population"])
    return enrichment_test(pa, feature, sp["position"], n_perm, rng)


def bootstrap_E(corpus: Corpus, test_name: str, feature, unit: str, rng, n_boot: int = N_BOOT) -> dict:
    """Interval for E by resampling groups (unit 'page' -> Line.doc/folio, 'line' -> single lines)."""
    sp = SPEC[test_name]
    rows = []   # per line: edge hit, edge valid, interior hits, interior valid, group
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        if sp["population"] == "para_start" and not ln.para_start:
            continue
        e = 0 if sp["position"] == "F" else len(t) - 1
        o = len(t) - 1 if sp["position"] == "F" else 0
        eh = ev = ih = iv = 0
        for k, w in enumerate(t):
            if w == UNK:
                continue
            x = 1 if feature(w) else 0
            if k == e:
                eh += x
                ev += 1
            elif k != o:
                ih += x
                iv += 1
        grp = ln.folio if unit == "page" else ln.line_id
        rows.append((eh, ev, ih, iv, grp))
    if not rows:
        raise ValueError("no lines for the bootstrap")
    arr = np.array([r[:4] for r in rows], dtype=float)
    groups = np.array([r[4] for r in rows], dtype=object)
    uniq, inv = np.unique(groups, return_inverse=True)
    sums = np.zeros((len(uniq), 4))
    np.add.at(sums, inv, arr)
    vals = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        s = sums[pick].sum(0)
        with np.errstate(divide="ignore", invalid="ignore"):
            vals.append((s[0] / s[1]) / (s[2] / s[3]) if s[1] > 0 and s[3] > 0 else np.nan)
    vals = np.array(vals, dtype=float)
    defined = vals[~np.isnan(vals)]
    lo, hi = _quantiles_with_inf(defined)
    return {"E_ci": (lo, hi), "unit": unit, "n_groups": int(len(uniq)), "n_boot": n_boot,
            "share_inf": float(np.mean(np.isinf(defined))) if defined.size else float("nan"),
            "share_undefined": float(np.mean(np.isnan(vals)))}


def _quantiles_with_inf(v: np.ndarray) -> tuple[float, float]:
    """2.5% / 97.5% quantiles of values that may contain +inf (a resample in which the glyph never occurs in the
    interior). np.quantile interpolates inf - inf = nan, so +inf is replaced by a sentinel and restored."""
    if v.size == 0:
        return float("nan"), float("nan")
    big = 1e300
    w = np.where(np.isinf(v), big, v)
    q = [float(np.quantile(w, a)) for a in (0.025, 0.975)]
    return tuple(math.inf if x >= 1e299 else x for x in q)


def run(train: Corpus, test: Corpus, test_name: str, n_perm: int, rng, unit: str, n_boot: int = N_BOOT,
        label=lambda c: c) -> dict:
    sel = select(train, test_name)
    out = {"test": test_name, "train": train.name, "corpus": test.name,
           "candidates_top": [{**c, "glyph": label(c["glyph"])} for c in sel["candidates"][:8]]}
    if sel["choice"] is None:
        out.update({"undefined": sel["reason"]})
        return out
    g = sel["choice"]
    feat = feature_for(test_name, g)
    try:
        res = evaluate(test, test_name, feat, n_perm, rng)
    except ValueError as e:
        out.update({"marker": label(g), "undefined": str(e)})
        return out
    out.update({"marker": label(g), "marker_code": g, "E_train": sel["candidates"][0]["E_train"], **res})
    out.update(bootstrap_E(test, test_name, feat, unit, rng, n_boot))
    return out


def run_fixed(test: Corpus, test_name: str, feature, n_perm: int, rng, unit: str, n_boot: int = N_BOOT,
              feature_name: str = "") -> dict:
    """A pre-defined feature (P1-abbr, P2-class, series-1 H1 features) on the same populations."""
    res = evaluate(test, test_name, feature, n_perm, rng)
    res.update({"feature": feature_name, "corpus": test.name})
    res.update(bootstrap_E(test, test_name, feature, unit, rng, n_boot))
    return res
