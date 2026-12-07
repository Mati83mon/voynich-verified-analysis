"""Series 11 (R15 part A): P4b / P4b-S with the half-sample replicates kept, and five interval methods.

`run` reproduces analysis.p4b_reset.run and `run_masked` reproduces analysis.collocations.run_masked: same random
stream, same arithmetic, same output fields (checked against every stored result in the regression stage, R15 A1).
Both additionally return the replicate lists `reps` so that intervals can be recomputed with any method.

Interval methods (R15 A2), theta_hat = full-data estimate, reps = half-sample replicates, m = median(reps),
q_l / q_h = 2.5% / 97.5% quantiles (+inf replicates of rho sort as the largest values):
    Q   [q_l, q_h]                                   (the registered R7.2 method)
    P   [theta + q_l - m, theta + q_h - m]           (percentile shifted onto the estimate)
    B   [theta - (q_h - m), theta - (q_l - m)]       (basic / reflected)
    N   theta +- 1.96 sd(reps)                       (normal)
    BC  c = 2 theta - m; [c + q_l - m, c + q_h - m]  (first-order bias correction)
"""
from __future__ import annotations

import math

import numpy as np

from analysis import p4b_reset as p4b
from analysis.corpus import Corpus
from analysis.stats import rng_for

METHODS = ("Q", "P", "B", "N", "BC")
QUANTITIES = ("adj_w", "adj_a", "delta", "rho")
BIG = 1e300
Z975 = 1.959963984540054


def _finite(v) -> np.ndarray:
    a = np.asarray(v, dtype=float)
    return np.where(np.isinf(a), BIG, a)


def _back(x: float) -> float:
    return math.inf if x >= 1e299 else x


def interval(theta: float, reps, method: str) -> tuple[float, float]:
    """Interval for one quantity with one method; reps may contain +inf (rho only)."""
    if method not in METHODS:
        raise ValueError(method)
    raw = np.asarray(reps, dtype=float)
    if raw.size == 0:
        raise ValueError("no replicates")
    if method == "Q":
        return p4b._q(raw)
    w = _finite(raw)
    q_l, q_h = (float(np.quantile(w, a)) for a in (0.025, 0.975))
    m = float(np.median(w))
    q_l, q_h, m = _back(q_l), _back(q_h), _back(m)
    if math.isinf(theta):
        return (-math.inf, math.inf)
    if method == "N":
        if np.isinf(raw).any():
            return (-math.inf, math.inf)
        sd = float(np.std(raw, ddof=1)) if raw.size > 1 else 0.0
        return (theta - Z975 * sd, theta + Z975 * sd)
    if math.isinf(m):
        return (-math.inf, math.inf)
    if method == "P":
        return (theta + q_l - m, math.inf if math.isinf(q_h) else theta + q_h - m)
    if method == "B":
        return (-math.inf if math.isinf(q_h) else theta - (q_h - m), theta - (q_l - m))
    c = 2.0 * theta - m                                       # BC
    return (c + q_l - m, math.inf if math.isinf(q_h) else c + q_h - m)


def bounds(rec: dict, method: str) -> dict:
    """{quantity: (lo, hi)} for an evaluated record that carries `reps`."""
    if not rec.get("evaluated"):
        raise ValueError("record not evaluated")
    return {k: interval(rec[k], rec["reps"][k], method) for k in QUANTITIES}


def decide(rec: dict, method: str) -> dict:
    """R7.2 reset criterion with the bounds of `method`, plus the ratio-free criterion (3') of R15 A7."""
    if not rec.get("evaluated"):
        return {"evaluated": False, "reset": False}
    b = bounds(rec, method)
    c1 = rec["adj_w"] > 0 and rec["p_w"] < p4b.ALPHA and b["adj_w"][0] > 0
    c2 = rec["delta"] > 0 and rec["p_delta"] < p4b.ALPHA
    c3 = bool(c1 and rec["rho"] < p4b.RHO_MAX and b["rho"][1] < p4b.RHO_HI_MAX)
    c3p = bool(c1 and b["adj_a"][1] < 0.5 * b["adj_w"][0])
    return {"evaluated": True, "bounds": {k: list(v) for k, v in b.items()}, "crit_within_dependence": bool(c1),
            "crit_delta": bool(c2), "crit_rho": c3, "crit_ratio_free": c3p, "reset": bool(c1 and c2 and c3),
            "reset_ratio_free": bool(c1 and c2 and c3p)}


def _finish(out: dict, pf, obs, keep, rng, mi_w, mi_a, null_w, null_a, n_half, sel_w=None, sel_a=None) -> dict:
    m_w, m_a = float(null_w.mean()), float(null_a.mean())
    adj_w, adj_a = mi_w - m_w, mi_a - m_a
    delta = adj_w - adj_a
    delta_null = (null_w - m_w) - (null_a - m_a)
    B = null_w.size
    p_w = (1 + int(np.sum(null_w >= mi_w - 1e-12))) / (1 + B)
    p_d = (1 + int(np.sum(delta_null >= delta - 1e-12))) / (1 + B)
    rho = adj_a / adj_w if adj_w > 0 else math.inf
    used = np.unique(np.concatenate([pf.w_gid, pf.a_gid]))
    kgrp = max(2, int(np.ceil(0.5 * len(used))))
    reps = {"adj_w": [], "adj_a": [], "delta": [], "rho": []}
    for _ in range(n_half):
        pickmask = np.zeros(pf.n_groups, dtype=bool)
        pickmask[rng.choice(used, size=kgrp, replace=False)] = True
        if sel_w is None:
            sw, sa = pickmask[pf.w_gid], pickmask[pf.a_gid]
        else:
            sw, sa = pickmask[pf.w_gid] & sel_w, pickmask[pf.a_gid] & sel_a
        ow, oa, nw_, na_ = p4b._mis(pf, obs, sw, sa)
        if na_ < 10 or nw_ < 10:
            continue
        bw = np.mean([p4b._mis(pf, pr, sw, sa)[0] for pr in keep])
        ba = np.mean([p4b._mis(pf, pr, sw, sa)[1] for pr in keep])
        aw, aa = ow - bw, oa - ba
        reps["adj_w"].append(aw)
        reps["adj_a"].append(aa)
        reps["delta"].append(aw - aa)
        reps["rho"].append(aa / aw if aw > 0 else math.inf)
    if not reps["delta"]:
        out.update({"evaluated": False, "reason": "no usable half-samples", "reset": False})
        return out
    q = lambda v: p4b._q(np.array(v, dtype=float))  # noqa: E731
    ci_w, ci_a, ci_d, ci_r = q(reps["adj_w"]), q(reps["adj_a"]), q(reps["delta"]), q(reps["rho"])
    c1 = adj_w > 0 and p_w < p4b.ALPHA and ci_w[0] > 0
    c2 = delta > 0 and p_d < p4b.ALPHA
    c3 = bool(c1 and rho < p4b.RHO_MAX and ci_r[1] < p4b.RHO_HI_MAX)
    out.update({"evaluated": True, "MI_w": mi_w, "MI_a": mi_a, "null_mean_w": m_w, "null_mean_a": m_a,
                "adj_w": adj_w, "adj_a": adj_a, "delta": delta, "rho": rho, "p_w": p_w, "p_delta": p_d,
                "adj_w_ci": ci_w, "adj_a_ci": ci_a, "delta_ci": ci_d, "rho_ci": ci_r,
                "n_half_used": len(reps["delta"]), "crit_within_dependence": bool(c1), "crit_delta": bool(c2),
                "crit_rho": c3, "reset": bool(c1 and c2 and c3), "reps": reps})
    return out


def run(corpus: Corpus, group_by: str, B: int = 400, n_half: int = 200, b_inner: int = 20, min_glyphs: int = 2,
        unit: str | None = None, shuffle: str = "line", rng_name: str | None = None, point_only: bool = False) -> dict:
    """Replica of p4b_reset.run (same seeds and arithmetic) that keeps the replicates.
    point_only=True stops after the point estimate (used for the large 'truth' samples of R15 A3)."""
    unit = unit or corpus.name
    pf = p4b.PairFrame(corpus, group_by, min_glyphs)
    obs = pf.pairs()
    mi_w, mi_a, n_w, n_a = p4b._mis(pf, obs)
    out = {"unit": unit, "min_glyphs": min_glyphs, "n_within": n_w, "n_across": n_a, "B": B,
           "group_by": group_by, "n_groups": pf.n_groups}
    if shuffle != "line":
        out["shuffle"] = shuffle
    if n_a < p4b.MIN_ACROSS:
        out.update({"evaluated": False, "reason": f"only {n_a} across-line pairs (< {p4b.MIN_ACROSS})", "reset": False})
        return out
    if rng_name is None:
        rng_name = f"P4b|{unit}|{min_glyphs}" if shuffle == "line" else f"P4bS|{unit}|{min_glyphs}"
    rng = rng_for(rng_name)
    shuf = pf.shuffler(shuffle)
    null_w, null_a, keep = np.empty(B), np.empty(B), []
    for b in range(B):
        pr = pf.pairs(shuf(rng))
        null_w[b], null_a[b], _, _ = p4b._mis(pf, pr)
        if b < b_inner:
            keep.append(pr)
    if point_only:
        m_w, m_a = float(null_w.mean()), float(null_a.mean())
        out.update({"evaluated": True, "MI_w": mi_w, "MI_a": mi_a, "adj_w": mi_w - m_w, "adj_a": mi_a - m_a,
                    "delta": (mi_w - m_w) - (mi_a - m_a)})
        return out
    return _finish(out, pf, obs, keep, rng, mi_w, mi_a, null_w, null_a, n_half)


def run_masked(pf: p4b.PairFrame, keep_w: np.ndarray, keep_a: np.ndarray, rng: np.random.Generator, B: int = 400,
               n_half: int = 200, b_inner: int = 20) -> dict:
    """Replica of collocations.run_masked (P4b-S on the remaining positions) that keeps the replicates."""
    obs = pf.pairs()
    mi_w, mi_a, n_w, n_a = p4b._mis(pf, obs, keep_w, keep_a)
    out = {"n_within": n_w, "n_across": n_a, "B": B}
    if n_a < p4b.MIN_ACROSS:
        out.update({"evaluated": False, "reason": f"only {n_a} across-line pairs", "reset": False})
        return out
    null_w, null_a, keep = np.empty(B), np.empty(B), []
    for b in range(B):
        pr = pf.pairs(pf.shuffle_order_strat(rng))
        null_w[b], null_a[b], _, _ = p4b._mis(pf, pr, keep_w, keep_a)
        if b < b_inner:
            keep.append(pr)
    return _finish(out, pf, obs, keep, rng, mi_w, mi_a, null_w, null_a, n_half, keep_w, keep_a)


def strip_reps(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "reps"}


def compare_to_stored(new: dict, old: dict, tol: float = 1e-12) -> list[str]:
    """Field-by-field comparison used by the regression stage (R15 A1); returns the list of mismatching fields."""
    bad = []
    keys = ("evaluated", "n_within", "n_across", "MI_w", "MI_a", "null_mean_w", "null_mean_a", "adj_w", "adj_a",
            "delta", "rho", "p_w", "p_delta", "adj_w_ci", "adj_a_ci", "delta_ci", "rho_ci", "n_half_used",
            "crit_within_dependence", "crit_delta", "crit_rho", "reset")
    for k in keys:
        if k not in old:            # stored views may hold a subset of the fields (series 4 mechanism.json)
            continue
        a, b = new.get(k), old.get(k)
        if isinstance(b, (list, tuple)):
            if not isinstance(a, (list, tuple)) or len(a) != len(b) or any(not _close(x, y, tol) for x, y in zip(a, b)):
                bad.append(k)
        elif isinstance(b, float) or isinstance(a, float):
            if not _close(a, b, tol):
                bad.append(k)
        elif a != b:
            bad.append(k)
    return bad


def _close(a, b, tol: float) -> bool:
    if a is None or b is None:
        return a is b
    a, b = float(a), float(b)
    if math.isinf(a) or math.isinf(b) or math.isnan(a) or math.isnan(b):
        return (math.isinf(a) and math.isinf(b) and (a > 0) == (b > 0)) or (math.isnan(a) and math.isnan(b))
    return abs(a - b) <= tol
