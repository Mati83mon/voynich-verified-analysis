"""P4b (registration R7.2): does the line break reset the dependence between adjacent words?

Replaces the ratio R = MI_across / MI_within of H4/P4, which explodes when MI inside the line is ~0.

Pairs   adjacent tokens inside a line, and across a line break (last token of line j, first token of line j+1, same
        page and paragraph, line j+1 not paragraph-initial - the H4 rule); both tokens readable and >= 2 glyphs.
        X = last glyph of the left token, Y = first glyph of the right token.
Baseline B within-line shuffles (tokens permuted inside every line, same pair rules). Plug-in MI of the observed
        pairs minus the mean plug-in MI of the shuffled pairs:
            adj_w = MI_w - mean_b MI_w^b        adj_a = MI_a - mean_b MI_a^b
        The shuffle keeps everything the line shares (script, language, abbreviation habits, line length) and destroys
        adjacency, so adj_* is the dependence due to adjacency; equal pair counts cancel the plug-in bias.
Effect  Delta = adj_w - adj_a [bits]; p_w and p_Delta one-sided from the B shuffles.
        rho = adj_a / adj_w only when adj_w > 0 (replicates with adj_w <= 0 give rho = +inf).
Reset   (1) adj_w > 0, p_w < 0.01, lower bound of adj_w > 0; (2) Delta > 0, p_Delta < 0.01;
        (3) rho < 0.5 and upper bound of rho < 0.8.
Intervals 200 half-samples (50% of the groups without replacement), baseline from the first 20 shuffles restricted to
        the same groups.
"""
from __future__ import annotations

import math

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

ALPHA = 0.01
MIN_ACROSS = 50
RHO_MAX, RHO_HI_MAX = 0.5, 0.8


def _mi_codes(x: np.ndarray, y: np.ndarray, k: int) -> float:
    if x.size == 0:
        return float("nan")
    joint = np.bincount(x * k + y, minlength=k * k).astype(float).reshape(k, k)
    n = joint.sum()
    pxy = joint / n
    px = pxy.sum(1)
    py = pxy.sum(0)
    nz = pxy > 0
    return float((pxy[nz] * np.log2(pxy[nz] / np.outer(px, py)[nz])).sum())


class PairFrame:
    """Flattened tokens of a corpus with the structural pair positions (independent of token order inside lines)."""

    def __init__(self, corpus: Corpus, group_by: str, min_glyphs: int = 2):
        if group_by not in ("folio", "page", "line", "para"):
            raise ValueError(group_by)
        glyphs: dict[str, int] = {}
        first, last, ok, line_of = [], [], [], []
        starts, ends = [], []
        lines = corpus.lines
        for j, ln in enumerate(lines):
            starts.append(len(first))
            for t in ln.tokens:
                good = t != UNK and len(t) >= min_glyphs
                if t != UNK:
                    first.append(glyphs.setdefault(t[0], len(glyphs)))
                    last.append(glyphs.setdefault(t[-1], len(glyphs)))
                else:
                    first.append(0)
                    last.append(0)
                ok.append(good)
                line_of.append(j)
            ends.append(len(first) - 1)
        if not first:
            raise ValueError(f"{corpus.name} has no tokens")
        self.k = max(1, len(glyphs))
        self.first = np.array(first)
        self.last = np.array(last)
        self.ok = np.array(ok, dtype=bool)
        self.line_of = np.array(line_of)
        grp_line = [ln.folio if group_by == "folio" else ln.doc if group_by == "page"
                    else f"{ln.doc}|{ln.para_id}" if group_by == "para" else ln.line_id for ln in lines]
        n = len(first)
        idx = np.arange(n - 1)
        same = self.line_of[:-1] == self.line_of[1:]
        self.w_left, self.w_right = idx[same], idx[same] + 1
        aL, aR, ag = [], [], []
        for j in range(len(lines) - 1):
            ln, nx = lines[j], lines[j + 1]
            if not ln.tokens or not nx.tokens:
                continue
            last_para = ln.para_last if ln.para_last >= 0 else ln.para_id
            if nx.doc == ln.doc and nx.para_id == last_para and not nx.para_start:
                aL.append(ends[j])
                aR.append(starts[j + 1])
                ag.append(grp_line[j])
        self.a_left, self.a_right = np.array(aL, dtype=int), np.array(aR, dtype=int)
        gid: dict = {}
        line_gid = np.array([gid.setdefault(g, len(gid)) for g in grp_line], dtype=int)
        self.n_groups = len(gid)
        self.w_gid = line_gid[self.line_of[self.w_left]] if self.w_left.size else np.zeros(0, dtype=int)
        self.a_gid = np.array([gid[g] for g in ag], dtype=int)
        self.name = corpus.name

    def pairs(self, order: np.ndarray | None = None):
        """(xw, yw, mask_w, xa, ya, mask_a) for a token order (None = observed order)."""
        f = self.first if order is None else self.first[order]
        la = self.last if order is None else self.last[order]
        okk = self.ok if order is None else self.ok[order]
        mw = okk[self.w_left] & okk[self.w_right]
        ma = okk[self.a_left] & okk[self.a_right] if self.a_left.size else np.zeros(0, dtype=bool)
        return la[self.w_left], f[self.w_right], mw, la[self.a_left], f[self.a_right], ma

    def shuffle_order(self, rng: np.random.Generator) -> np.ndarray:
        return np.argsort(self.line_of + rng.random(self.line_of.size), kind="stable")

    def shuffle_order_strat(self, rng: np.random.Generator) -> np.ndarray:
        """Exploratory E8 (not R7.2): within every line, usable tokens (>= min_glyphs, readable) are permuted only among
        usable slots and the rest among the rest, so ok[order] == ok and every shuffle has the observed pair masks."""
        n = self.line_of.size
        okc = self.ok.astype(np.int8)
        slots = np.lexsort((np.arange(n), okc, self.line_of))
        toks = np.lexsort((rng.random(n), okc, self.line_of))
        order = np.empty(n, dtype=np.int64)
        order[slots] = toks
        return order

    def shuffler(self, kind: str):
        if kind == "line":
            return self.shuffle_order
        if kind == "strat":
            return self.shuffle_order_strat
        raise ValueError(kind)


def pair_count_imbalance(pf: PairFrame, rng: np.random.Generator, n_shuffles: int = 200) -> dict:
    """Exploratory E8a: usable within / across pairs in the observed order vs. the mean over plain within-line shuffles."""
    _, _, mw, _, _, ma = pf.pairs()
    nw, na = np.empty(n_shuffles), np.empty(n_shuffles)
    for b in range(n_shuffles):
        _, _, mw2, _, _, ma2 = pf.pairs(pf.shuffle_order(rng))
        nw[b], na[b] = mw2.sum(), ma2.sum()
    return {"n_within_obs": int(mw.sum()), "n_within_shuf_mean": float(nw.mean()),
            "n_across_obs": int(ma.sum()), "n_across_shuf_mean": float(na.mean()),
            "across_excess": float(ma.sum() / na.mean() - 1) if na.mean() > 0 else math.nan,
            "within_excess": float(mw.sum() / nw.mean() - 1) if nw.mean() > 0 else math.nan}


def perm_p(corpus: Corpus, group_by: str, B: int, rng: np.random.Generator, shuffle: str = "line",
           min_glyphs: int = 2) -> dict:
    """Exploratory E8c: permutation p_w and p_Delta only (no intervals), for a large B."""
    pf = PairFrame(corpus, group_by, min_glyphs)
    mi_w, mi_a, n_w, n_a = _mis(pf, pf.pairs())
    shuf = pf.shuffler(shuffle)
    null_w, null_a = np.empty(B), np.empty(B)
    for b in range(B):
        null_w[b], null_a[b], _, _ = _mis(pf, pf.pairs(shuf(rng)))
    m_w, m_a = float(null_w.mean()), float(null_a.mean())
    delta = (mi_w - m_w) - (mi_a - m_a)
    delta_null = (null_w - m_w) - (null_a - m_a)
    return {"B": B, "shuffle": shuffle, "n_within": n_w, "n_across": n_a, "delta": delta,
            "p_w": (1 + int(np.sum(null_w >= mi_w - 1e-12))) / (1 + B),
            "p_delta": (1 + int(np.sum(delta_null >= delta - 1e-12))) / (1 + B)}


def _mis(pf: PairFrame, pr, sel_w=None, sel_a=None) -> tuple[float, float, int, int]:
    xw, yw, mw, xa, ya, ma = pr
    if sel_w is not None:
        mw = mw & sel_w
        ma = ma & sel_a
    return _mi_codes(xw[mw], yw[mw], pf.k), _mi_codes(xa[ma], ya[ma], pf.k), int(mw.sum()), int(ma.sum())


def run(corpus: Corpus, group_by: str, B: int = 400, n_half: int = 200, b_inner: int = 20, min_glyphs: int = 2,
        unit: str | None = None, shuffle: str = "line") -> dict:
    """shuffle="line" is the registered R7.2 baseline; "strat" is the exploratory E8 variant P4b-S."""
    unit = unit or corpus.name
    pf = PairFrame(corpus, group_by, min_glyphs)
    obs = pf.pairs()
    mi_w, mi_a, n_w, n_a = _mis(pf, obs)
    out = {"unit": unit, "min_glyphs": min_glyphs, "n_within": n_w, "n_across": n_a, "B": B,
           "group_by": group_by, "n_groups": pf.n_groups}
    if shuffle != "line":                     # keep the registered output byte-identical
        out["shuffle"] = shuffle
    if n_a < MIN_ACROSS:
        out.update({"evaluated": False, "reason": f"only {n_a} across-line pairs (< {MIN_ACROSS})", "reset": False})
        return out
    rng = rng_for(f"P4b|{unit}|{min_glyphs}" if shuffle == "line" else f"P4bS|{unit}|{min_glyphs}")
    shuf = pf.shuffler(shuffle)
    null_w, null_a, keep = np.empty(B), np.empty(B), []
    for b in range(B):
        pr = pf.pairs(shuf(rng))
        null_w[b], null_a[b], _, _ = _mis(pf, pr)
        if b < b_inner:
            keep.append(pr)
    m_w, m_a = float(null_w.mean()), float(null_a.mean())
    adj_w, adj_a = mi_w - m_w, mi_a - m_a
    delta = adj_w - adj_a
    delta_null = (null_w - m_w) - (null_a - m_a)
    p_w = (1 + int(np.sum(null_w >= mi_w - 1e-12))) / (1 + B)
    p_d = (1 + int(np.sum(delta_null >= delta - 1e-12))) / (1 + B)
    rho = adj_a / adj_w if adj_w > 0 else math.inf
    # half-sample intervals
    used = np.unique(np.concatenate([pf.w_gid, pf.a_gid]))
    kgrp = max(2, int(np.ceil(0.5 * len(used))))
    reps = {"adj_w": [], "adj_a": [], "delta": [], "rho": []}
    for _ in range(n_half):
        pickmask = np.zeros(pf.n_groups, dtype=bool)
        pickmask[rng.choice(used, size=kgrp, replace=False)] = True
        sw, sa = pickmask[pf.w_gid], pickmask[pf.a_gid]
        ow, oa, nw_, na_ = _mis(pf, obs, sw, sa)
        if na_ < 10 or nw_ < 10:
            continue
        bw = np.mean([_mis(pf, pr, sw, sa)[0] for pr in keep])
        ba = np.mean([_mis(pf, pr, sw, sa)[1] for pr in keep])
        aw, aa = ow - bw, oa - ba
        reps["adj_w"].append(aw)
        reps["adj_a"].append(aa)
        reps["delta"].append(aw - aa)
        reps["rho"].append(aa / aw if aw > 0 else math.inf)
    if not reps["delta"]:
        out.update({"evaluated": False, "reason": "no usable half-samples", "reset": False})
        return out
    q = lambda v: _q(np.array(v, dtype=float))  # noqa: E731
    ci_w, ci_a, ci_d, ci_r = q(reps["adj_w"]), q(reps["adj_a"]), q(reps["delta"]), q(reps["rho"])
    c1 = adj_w > 0 and p_w < ALPHA and ci_w[0] > 0
    c2 = delta > 0 and p_d < ALPHA
    c3 = bool(c1 and rho < RHO_MAX and ci_r[1] < RHO_HI_MAX)
    out.update({"evaluated": True, "MI_w": mi_w, "MI_a": mi_a, "null_mean_w": m_w, "null_mean_a": m_a,
                "adj_w": adj_w, "adj_a": adj_a, "delta": delta, "rho": rho, "p_w": p_w, "p_delta": p_d,
                "adj_w_ci": ci_w, "adj_a_ci": ci_a, "delta_ci": ci_d, "rho_ci": ci_r,
                "n_half_used": len(reps["delta"]), "crit_within_dependence": bool(c1), "crit_delta": bool(c2),
                "crit_rho": c3, "reset": bool(c1 and c2 and c3)})
    return out


def _q(v: np.ndarray) -> tuple[float, float]:
    big = 1e300
    w = np.where(np.isinf(v), big, v)
    lo, hi = (float(np.quantile(w, a)) for a in (0.025, 0.975))
    return (math.inf if lo >= 1e299 else lo, math.inf if hi >= 1e299 else hi)
