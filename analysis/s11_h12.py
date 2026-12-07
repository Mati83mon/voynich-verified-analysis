"""Series 11 (R15 part C): H12 / P5 with the weight b' of M_both chosen by a folio-blocked nested leave-one-out.

In analysis.h12_affix_models.run the transformation model M_tr is fitted on all TRAIN edge tokens and the same tokens
are then used for the leave-one-out choice of b' (each held-out token is predicted by a back-off that has seen it).
Here M_tr^(-k) is refitted without block k of TRAIN groups (K = 10 blocks: sorted group labels, block = rank mod K) and
gives the back-off probabilities of the tokens of block k. Only the choice of b' changes: P_I, theta_I, theta_E (for the
TEST predictions), M_voc and the bootstrap (same seed, same resampled groups) are exactly those of the original run, so
`run` returns the original result (checked against stored values) and the nested one side by side, plus per-token
differences for the paired contrast of series 6 (R15 D3).
"""
from __future__ import annotations

import math

import numpy as np

from analysis import h12_affix_models as h12
from analysis.corpus import Corpus
from analysis.s2_units import RARE_MIN, _params
from analysis.stats import N_BOOT, ci, rng_for

K_FOLDS = 10


def collect_ids(corpus: Corpus, edge: str, alphabet: str, group_by: str) -> dict[str, list]:
    """h12.collect plus the line id of every edge token (same selection, same order)."""
    out = {"edge": [], "group": [], "line_id": []}
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        if edge == "F" and ln.para_start:
            continue
        w = t[0] if edge == "F" else t[-1]
        if h12._valid(w, alphabet):
            out["edge"].append(w)
            out["group"].append(h12._group(ln, group_by))
            out["line_id"].append(ln.line_id)
    return out


def _em(p0, add, sub, g, k: int, iters: int = h12.EM_ITERS, tol: float = 1e-10):
    """The EM loop of TransformModel.fit on precomputed features (identical arithmetic and start values)."""
    lam = np.array([0.8, 0.1, 0.1])
    pi = np.full(k, 1 / k)
    rho = np.full(k, 1 / k)
    prev = -math.inf
    for _ in range(iters):
        v = np.stack([lam[0] * p0, lam[1] * pi[g] * add, lam[2] * rho[g] * sub], 1)
        tot = v.sum(1)
        r = v / tot[:, None]
        lam = r.mean(0)
        pa = np.bincount(g, weights=r[:, 1], minlength=k) + h12.PSEUDO
        pr = np.bincount(g, weights=r[:, 2], minlength=k) + h12.PSEUDO
        pi, rho = pa / pa.sum(), pr / pr.sum()
        ll = float(np.mean(np.log(tot)))
        if ll - prev < tol:
            break
        prev = ll
    return lam, pi, rho


def _probs(lam, pi, rho, p0, add, sub, g) -> np.ndarray:
    return lam[0] * p0 + lam[1] * pi[g] * add + lam[2] * rho[g] * sub


def fold_of(groups: list[str], k_folds: int = K_FOLDS) -> tuple[np.ndarray, int]:
    labels = sorted(set(groups))
    k = min(k_folds, len(labels))
    if k < 2:
        raise ValueError("nested LOO needs at least 2 groups")
    rank = {g: i for i, g in enumerate(labels)}
    return np.array([rank[g] % k for g in groups], dtype=int), k


def batch_base_prob(base: h12.InteriorModel, words: list[str]) -> np.ndarray:
    """P_I(w) for many words with exactly the floating-point operations of InteriorModel.prob / CharBigram.prob
    (same factors, same left-to-right order, elementwise), so every value is bit-identical (I3)."""
    q = base.q
    end = q.idx[h12.END]
    out = np.empty(len(words))
    by_len: dict[int, list[int]] = {}
    for i, w in enumerate(words):
        if not w:
            raise ValueError("empty word")
        by_len.setdefault(len(w), []).append(i)
    for L, ids in by_len.items():
        m = np.array([[q.idx[ch] for ch in words[i]] for i in ids], dtype=np.int64)
        p = q.start[m[:, 0]].copy()
        for j in range(1, L):
            p = p * q.trans[m[:, j - 1], m[:, j]]
        p = p * q.trans[m[:, L - 1], end]
        cnt = np.array([base.c.get(words[i], 0) for i in ids], dtype=np.float64)
        out[ids] = (cnt + base.a * p) / (base.N + base.a)
    return out


class FastTransformModel(h12.TransformModel):
    """TransformModel whose substitution sums sum_h P_I(h + rest) are filled in batches before the per-word loop of
    _features; the sums are accumulated over the alphabet in the original order, so the cache values (and every result)
    are bit-identical to the original implementation; only the speed changes (I3)."""

    def _features(self, words):
        rests = []
        seen = set()
        for w in words:
            rest = w[1:] if self.edge == "F" else w[:-1]
            if rest not in self._sub_cache and rest not in seen:
                seen.add(rest)
                rests.append(rest)
        if rests:
            acc = subst_sums(self.base, self.edge, self.alphabet, rests)
            for r, x in zip(rests, acc):
                self._sub_cache[r] = x
        return super()._features(words)


def subst_sums(base: h12.InteriorModel, edge: str, alphabet: str, rests: list[str]) -> np.ndarray:
    """sum_h P_I(h + rest) (edge F) or sum_h P_I(rest + h) (edge L) for many rests: per word the bigram factors are
    multiplied left to right as in CharBigram.prob, the count term is added as in InteriorModel.prob, and the sum runs
    over the alphabet in its order starting from the first term (0 + x = x), so every value is bit-identical (I3)."""
    q = base.q
    end = q.idx[h12.END]
    n = len(rests)
    pos = {r: i for i, r in enumerate(rests)}
    hidx = {h: j for j, h in enumerate(alphabet)}
    cnt = np.zeros((len(alphabet), n))
    for w, c in base.c.items():
        h, r = (w[0], w[1:]) if edge == "F" else (w[-1], w[:-1])
        i, j = pos.get(r), hidx.get(h)
        if i is not None and j is not None:
            cnt[j, i] = c
    groups: dict[int, list[int]] = {}
    for i, r in enumerate(rests):
        groups.setdefault(len(r), []).append(i)
    mats = {L: (np.array(ids), np.array([[q.idx[ch] for ch in rests[i]] for i in ids], dtype=np.int64).reshape(len(ids), L))
            for L, ids in groups.items()}
    acc = None
    for j, h in enumerate(alphabet):
        hi = q.idx[h]
        v = np.empty(n)
        for L, (ids, R) in mats.items():
            if edge == "F":
                p = np.full(len(ids), q.start[hi])
                prev = np.full(len(ids), hi, dtype=np.int64)
                for col in range(L):
                    p = p * q.trans[prev, R[:, col]]
                    prev = R[:, col]
                p = p * q.trans[prev, end]
            else:
                if L == 0:
                    p = np.full(len(ids), q.start[hi])
                else:
                    p = q.start[R[:, 0]].copy()
                    for col in range(1, L):
                        p = p * q.trans[R[:, col - 1], R[:, col]]
                    p = p * q.trans[R[:, L - 1], hi]
                p = p * q.trans[hi, end]
            v[ids] = (cnt[j, ids] + base.a * p) / (base.N + base.a)
        acc = v if acc is None else acc + v
    return acc


def _shared(base: h12.InteriorModel, edge: str, cache: dict | None) -> h12.TransformModel:
    """A TransformModel whose substitution-sum cache is shared with other models on the same base and edge. The cached
    value sum_h P_I(h + rest) is a deterministic function of (base, edge, rest) computed in the same order, so sharing
    only avoids recomputation (performance, I3); every number is bit-identical."""
    tm = FastTransformModel(base, edge)
    if cache is not None:
        tm._sub_cache = cache
    return tm


def oof_backoff(base: h12.InteriorModel, edge: str, words: list[str], groups: list[str],
                k_folds: int = K_FOLDS, cache: dict | None = None) -> tuple[np.ndarray, dict]:
    tm = _shared(base, edge, cache)
    p0, add, sub, g = tm._features(words)
    kk = len(tm.alphabet)
    fold, k = fold_of(groups, k_folds)
    out = np.empty(len(words))
    for f in range(k):
        inn, held = fold != f, fold == f
        lam, pi, rho = _em(p0[inn], add[inn], sub[inn], g[inn], kk)
        out[held] = _probs(lam, pi, rho, p0[held], add[held], sub[held], g[held])
    return out, {"k_folds": k, "fold_sizes": [int((fold == f).sum()) for f in range(k)]}


def run(train: Corpus, test: Corpus, edge: str, n_boot: int = N_BOOT, alphabet: str = h12.ALPHABET,
        group_by: str = "auto", label=lambda c: c, k_folds: int = K_FOLDS) -> dict:
    tr = h12.collect(train, edge, alphabet, group_by)
    te = h12.collect(test, edge, alphabet, group_by)
    if not tr["edge"] or not te["edge"]:
        raise ValueError(f"no edge tokens for H12 ({train.name} / {test.name})")
    te_ids = collect_ids(test, edge, alphabet, group_by)
    if te_ids["edge"] != te["edge"] or te_ids["group"] != te["group"]:
        raise RuntimeError("collect_ids does not reproduce h12.collect")
    base = h12.InteriorModel(tr["int_even"], alphabet)
    shared: dict = {}
    m0 = _shared(base, edge, shared).fit(tr["int_odd"])
    mtr = _shared(base, edge, shared).fit(tr["edge"])
    voc = h12.MemoryModel(tr["edge"], m0.probs(tr["edge"]))
    both = h12.MemoryModel(tr["edge"], mtr.probs(tr["edge"]))
    oof, finfo = oof_backoff(base, edge, tr["edge"], tr["group"], k_folds, shared)
    both_n = h12.MemoryModel(tr["edge"], oof)
    words = te["edge"]
    p_m0, p_tr = m0.probs(words), mtr.probs(words)
    lv = np.log2(voc.probs(words, p_m0))
    d_orig = np.log2(both.probs(words, p_tr)) - lv
    d_nest = np.log2(both_n.probs(words, p_tr)) - lv
    groups = np.array(te["group"], dtype=object)
    uniq = np.unique(groups)
    mem = {gg: np.flatnonzero(groups == gg) for gg in uniq}
    rng = rng_for(f"H12|{edge}|{train.name}|{test.name}")
    bo, bn = [], []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([mem[gg] for gg in pick])
        bo.append(d_orig[idx].mean())
        bn.append(d_nest[idx].mean())
    bo, bn = np.array(bo), np.array(bn)
    res = lambda d, b: {"dLL": float(d.mean()), "dLL_ci": ci(b),  # noqa: E731
                        "p": (1 + int(np.sum(b <= 0))) / (1 + len(b))}
    return {"edge": edge, "train": train.name, "test": test.name, "n_train_edge": len(tr["edge"]),
            "n_test_edge": len(words), "b_voc": voc.b, "b_both": both.b, "b_both_nested": both_n.b,
            "original": res(d_orig, bo), "nested": res(d_nest, bn), "folds": finfo, "alphabet_size": len(alphabet),
            "bootstrap_unit": group_by,
            "tokens": {"line_id": te_ids["line_id"], "group": te["group"], "d_orig": d_orig.tolist(),
                       "d_nested": d_nest.tolist()}}


def run_unit(train: Corpus, test: Corpus, edge: str, kind: str, n_boot: int, label=lambda c: c) -> dict:
    """Mirror of analysis.s2_units.run_h12 (rare-glyph mapping for non-VMS units)."""
    prm = _params(kind)
    if kind == "vms":
        return run(train, test, edge, n_boot=n_boot, group_by=prm["h12_group"])
    alphabet, keep = h12.rare_mapping(train, RARE_MIN)
    tr = h12.apply_mapping(train, keep)
    te = h12.apply_mapping(test, keep)
    lab = lambda c: "RARE" if c == h12.RARE else label(c)  # noqa: E731
    return run(tr, te, edge, n_boot=n_boot, alphabet=alphabet, group_by=prm["h12_group"], label=lab)


def paired_contrast(ra: dict, rz: dict, groups_from: str, n_boot: int, rng: np.random.Generator,
                    which: str = "d_nested") -> dict:
    """D = dLL_A - dLL_Z on edge tokens of the same lines (pair by line id), bootstrap over pages (R15 D3)."""
    za = {lid: (g, d) for lid, g, d in zip(ra["tokens"]["line_id"], ra["tokens"]["group"], ra["tokens"][which])}
    zz = {lid: d for lid, d in zip(rz["tokens"]["line_id"], rz["tokens"][which])}
    common = [lid for lid in ra["tokens"]["line_id"] if lid in zz]
    if not common:
        raise ValueError("no paired edge tokens")
    diff = np.array([za[l][1] - zz[l] for l in common])
    grp = np.array([za[l][0] for l in common], dtype=object)
    uniq = np.unique(grp)
    mem = {g: np.flatnonzero(grp == g) for g in uniq}
    boots = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        boots.append(diff[np.concatenate([mem[g] for g in pick])].mean())
    boots = np.array(boots)
    return {"D": float(diff.mean()), "D_ci": ci(boots), "p": (1 + int(np.sum(boots <= 0))) / (1 + n_boot),
            "n_paired": len(common), "n_groups": len(uniq), "n_A": len(ra["tokens"]["line_id"]),
            "n_Z": len(rz["tokens"]["line_id"]), "which": which, "bootstrap_unit": groups_from}
