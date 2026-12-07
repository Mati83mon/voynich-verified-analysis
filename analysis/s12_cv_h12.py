"""Series 12 (R16 G): H12 / P5 with b (M_voc) and b' (M_both) chosen by a full folio-blocked cross-validation.

In block k every learned component is rebuilt from TRAIN data outside the block: P_I (interior tokens of the even
lines), theta_I (interior tokens of the odd lines), theta_E (edge tokens), the edge counts c_E and N_E. The edge tokens of
block k are scored under M_voc(b) and M_both(b) for every b of B_GRID; b and b' maximise the summed held-out
log-likelihood. The final models are fitted on the whole TRAIN as in analysis.h12_affix_models.run; the TEST scoring and
the bootstrap (same seed) are unchanged, so the original result is returned next to the CV one.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis import h12_affix_models as h12
from analysis import s11_h12 as H
from analysis.corpus import Corpus
from analysis.s2_units import RARE_MIN, _params
from analysis.stats import N_BOOT, ci, rng_for


def _lines(corpus: Corpus, edge: str, alphabet: str, group_by: str) -> list[dict]:
    """Per line with >= 3 tokens (the population of h12.collect): parity, group, interior tokens, edge token."""
    out, k = [], 0
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        rec = {"parity": k % 2, "group": h12._group(ln, group_by),
               "interior": [w for w in t[1:-1] if h12._valid(w, alphabet)], "edge": None}
        k += 1
        if not (edge == "F" and ln.para_start):
            w = t[0] if edge == "F" else t[-1]
            if h12._valid(w, alphabet):
                rec["edge"] = w
        out.append(rec)
    return out


class _FixedMemory:
    def __init__(self, words: list[str], b: float):
        self.c = Counter(words)
        self.N = len(words)
        self.b = b

    def probs(self, words: list[str], backoff: np.ndarray) -> np.ndarray:
        cnt = np.array([self.c.get(w, 0) for w in words], dtype=float)
        return (cnt + self.b * backoff) / (self.N + self.b)


def cv_choose(lines: list[dict], edge: str, alphabet: str, k_folds: int = H.K_FOLDS) -> dict:
    groups = [r["group"] for r in lines]
    fold, k = H.fold_of(groups, k_folds)
    grid = np.array(h12.B_GRID)
    ll_voc = np.zeros(grid.size)
    ll_both = np.zeros(grid.size)
    n_scored = 0
    for f in range(k):
        out_l = [r for r, fi in zip(lines, fold) if fi != f]
        in_l = [r for r, fi in zip(lines, fold) if fi == f]
        held = [r["edge"] for r in in_l if r["edge"] is not None]
        if not held:
            continue
        even = [w for r in out_l if r["parity"] == 0 for w in r["interior"]]
        odd = [w for r in out_l if r["parity"] == 1 for w in r["interior"]]
        edge_out = [r["edge"] for r in out_l if r["edge"] is not None]
        base = h12.InteriorModel(even, alphabet)
        shared: dict = {}
        m0 = H._shared(base, edge, shared).fit(odd)
        mtr = H._shared(base, edge, shared).fit(edge_out)
        c = Counter(edge_out)
        N = len(edge_out)
        cnt = np.array([c.get(w, 0) for w in held], dtype=float)
        p0, pt = m0.probs(held), mtr.probs(held)
        ll_voc += np.log((cnt[None, :] + grid[:, None] * p0[None, :]) / (N + grid[:, None])).sum(1)
        ll_both += np.log((cnt[None, :] + grid[:, None] * pt[None, :]) / (N + grid[:, None])).sum(1)
        n_scored += len(held)
    return {"b_voc": float(grid[int(np.argmax(ll_voc))]), "b_both": float(grid[int(np.argmax(ll_both))]),
            "k_folds": k, "n_scored": n_scored}


def run(train: Corpus, test: Corpus, edge: str, n_boot: int = N_BOOT, alphabet: str = h12.ALPHABET,
        group_by: str = "auto", k_folds: int = H.K_FOLDS) -> dict:
    tr = h12.collect(train, edge, alphabet, group_by)
    te = h12.collect(test, edge, alphabet, group_by)
    if not tr["edge"] or not te["edge"]:
        raise ValueError(f"no edge tokens for H12 ({train.name} / {test.name})")
    lines = _lines(train, edge, alphabet, group_by)
    chk_even = [w for r in lines if r["parity"] == 0 for w in r["interior"]]
    chk_edge = [r["edge"] for r in lines if r["edge"] is not None]
    if chk_even != tr["int_even"] or chk_edge != tr["edge"]:
        raise RuntimeError("line collection does not reproduce h12.collect")
    cv = cv_choose(lines, edge, alphabet, k_folds)
    base = h12.InteriorModel(tr["int_even"], alphabet)
    shared: dict = {}
    m0 = H._shared(base, edge, shared).fit(tr["int_odd"])
    mtr = H._shared(base, edge, shared).fit(tr["edge"])
    voc = h12.MemoryModel(tr["edge"], m0.probs(tr["edge"]))
    both = h12.MemoryModel(tr["edge"], mtr.probs(tr["edge"]))
    voc_cv, both_cv = _FixedMemory(tr["edge"], cv["b_voc"]), _FixedMemory(tr["edge"], cv["b_both"])
    words = te["edge"]
    p_m0, p_tr = m0.probs(words), mtr.probs(words)
    d_orig = np.log2(both.probs(words, p_tr)) - np.log2(voc.probs(words, p_m0))
    d_cv = np.log2(both_cv.probs(words, p_tr)) - np.log2(voc_cv.probs(words, p_m0))
    groups = np.array(te["group"], dtype=object)
    uniq = np.unique(groups)
    mem = {g: np.flatnonzero(groups == g) for g in uniq}
    rng = rng_for(f"H12|{edge}|{train.name}|{test.name}")
    bo, bc = [], []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([mem[g] for g in pick])
        bo.append(d_orig[idx].mean())
        bc.append(d_cv[idx].mean())
    bo, bc = np.array(bo), np.array(bc)
    res = lambda d, b: {"dLL": float(d.mean()), "dLL_ci": ci(b),  # noqa: E731
                        "p": (1 + int(np.sum(b <= 0))) / (1 + len(b))}
    return {"edge": edge, "train": train.name, "test": test.name, "n_train_edge": len(tr["edge"]),
            "n_test_edge": len(words), "b_voc": voc.b, "b_both": both.b, "b_voc_cv": cv["b_voc"],
            "b_both_cv": cv["b_both"], "cv": cv, "original": res(d_orig, bo), "cv_result": res(d_cv, bc)}


def run_unit(train: Corpus, test: Corpus, edge: str, kind: str, n_boot: int) -> dict:
    prm = _params(kind)
    if kind == "vms":
        return run(train, test, edge, n_boot=n_boot, group_by=prm["h12_group"])
    alphabet, keep = h12.rare_mapping(train, RARE_MIN)
    return run(h12.apply_mapping(train, keep), h12.apply_mapping(test, keep), edge, n_boot=n_boot, alphabet=alphabet,
               group_by=prm["h12_group"])
