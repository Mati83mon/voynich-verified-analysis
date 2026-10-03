"""Series 5 (registration R9): do repeated phrases inside the line produce the line-break reset?

R9.1  phrase_sets / removal_masks   repeated within-line phrases: C1 = trigram types with count >= max(3, ceil(3 N3/120))
                                    (the R3 rate applied to the whole half), both joints of every occurrence removed;
                                    C2 = bigram types with count >= max(3, ceil(3 N2/120)), the joint of every occurrence.
                                    Only within-line pairs are removed; the symmetric variant S also removes across-line
                                    pairs whose bigram is a phrase bigram.
R9.2  run_masked                    P4b-S (stratified baseline) on the pair positions that remain: observed MI and the
                                    baseline MI on the same positions (equal counts), half-sample intervals, R7.2 reset.
      control_masks                 NC-R (same number of random usable within-line pairs) and NC-F (non-phrase pairs
                                    drawn in the same 5 x 5 token-frequency cells as the removed phrase pairs).
      specific / decide / answer    R9.4.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis import p4b_reset as p4b
from analysis.corpus import UNK, Corpus

MIN_INFORMATIVE = 0.01
NCF_MAX_SHORTFALL = 0.10
N_FREQ_BINS = 5

NOT_APPLICABLE = "NIE DOTYCZY"
UNINFORMATIVE = "NIEINFORMATYWNY"
LIQ_SPECIFIC = "LIKWIDUJE SWOIŚCIE"
LIQ_UNSPECIFIC = "LIKWIDUJE NIESWOIŚCIE"
WEAKENS = "OSŁABIA"
NO_EFFECT = "NIE LIKWIDUJE"


# ------------------------------------------------------------------------------------------------------------
# R9.1 phrase sets
# ------------------------------------------------------------------------------------------------------------
def _line_offsets(corpus: Corpus) -> list[int]:
    off, out = 0, []
    for ln in corpus.lines:
        out.append(off)
        off += len(ln.tokens)
    return out


def phrase_sets(corpus: Corpus) -> dict:
    lines = corpus.lines
    n3 = sum(1 for ln in lines if len(ln.tokens) >= 3)
    n2 = sum(1 for ln in lines if len(ln.tokens) >= 2)
    th3 = max(3, math.ceil(3 * n3 / 120))
    th2 = max(3, math.ceil(3 * n2 / 120))
    tri: Counter = Counter()
    bi: Counter = Counter()
    for ln in lines:
        t = ln.tokens
        for k in range(len(t) - 1):
            if UNK not in t[k:k + 2]:
                bi[t[k:k + 2]] += 1
        for k in range(len(t) - 2):
            if UNK not in t[k:k + 3]:
                tri[t[k:k + 3]] += 1
    T = {g for g, c in tri.items() if c >= th3}
    B = {g for g, c in bi.items() if c >= th2}
    return {"N3": n3, "N2": n2, "theta3": th3, "theta2": th2, "T": T, "B": B,
            "T_counts": {g: tri[g] for g in T}, "B_counts": {g: bi[g] for g in B}}


def removal_masks(corpus: Corpus, pf: p4b.PairFrame, ps: dict, variant: str) -> dict:
    """keep_w over within positions (pf.w_left index space), keep_a over across positions; variant in
    {"C1", "C2", "C1-S", "C2-S", "full"}."""
    keep_w = np.ones(pf.w_left.size, dtype=bool)
    keep_a = np.ones(pf.a_left.size, dtype=bool)
    if variant == "full":
        return {"keep_w": keep_w, "keep_a": keep_a, "removed_left": np.zeros(0, dtype=int)}
    base = variant.split("-")[0]
    offs = _line_offsets(corpus)
    removed_left: list[int] = []
    for j, ln in enumerate(corpus.lines):
        t, o = ln.tokens, offs[j]
        if base == "C1":
            for k in range(len(t) - 2):
                if t[k:k + 3] in ps["T"]:
                    removed_left += [o + k, o + k + 1]
        elif base == "C2":
            for k in range(len(t) - 1):
                if t[k:k + 2] in ps["B"]:
                    removed_left.append(o + k)
        else:
            raise ValueError(variant)
    rl = np.unique(np.array(removed_left, dtype=int))
    keep_w = ~np.isin(pf.w_left, rl)
    if variant.endswith("-S"):
        flat = [x for ln in corpus.lines for x in ln.tokens]
        if base == "C1":
            sym = {g[:2] for g in ps["T"]} | {g[1:] for g in ps["T"]}
        else:
            sym = set(ps["B"])
        keep_a = np.array([(flat[l], flat[r]) not in sym for l, r in zip(pf.a_left, pf.a_right)], dtype=bool)
    return {"keep_w": keep_w, "keep_a": keep_a, "removed_left": rl}


def usable_masks(pf: p4b.PairFrame) -> tuple[np.ndarray, np.ndarray]:
    _, _, mw, _, _, ma = pf.pairs()
    return mw, ma


# ------------------------------------------------------------------------------------------------------------
# R9.2 P4b-S on the remaining positions
# ------------------------------------------------------------------------------------------------------------
def run_masked(pf: p4b.PairFrame, keep_w: np.ndarray, keep_a: np.ndarray, rng: np.random.Generator, B: int = 400,
               n_half: int = 200, b_inner: int = 20) -> dict:
    """Same random stream and arithmetic as p4b.run(..., shuffle="strat"); with all-True masks it reproduces it."""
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
    m_w, m_a = float(null_w.mean()), float(null_a.mean())
    adj_w, adj_a = mi_w - m_w, mi_a - m_a
    delta = adj_w - adj_a
    delta_null = (null_w - m_w) - (null_a - m_a)
    p_w = (1 + int(np.sum(null_w >= mi_w - 1e-12))) / (1 + B)
    p_d = (1 + int(np.sum(delta_null >= delta - 1e-12))) / (1 + B)
    rho = adj_a / adj_w if adj_w > 0 else math.inf
    used = np.unique(np.concatenate([pf.w_gid, pf.a_gid]))
    kgrp = max(2, int(np.ceil(0.5 * len(used))))
    reps = {"adj_w": [], "adj_a": [], "delta": [], "rho": []}
    for _ in range(n_half):
        pickmask = np.zeros(pf.n_groups, dtype=bool)
        pickmask[rng.choice(used, size=kgrp, replace=False)] = True
        sw, sa = pickmask[pf.w_gid] & keep_w, pickmask[pf.a_gid] & keep_a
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
                "adj_w_ci": ci_w, "adj_a_ci": ci_a, "delta_ci": ci_d, "rho_ci": ci_r, "n_half_used": len(reps["delta"]),
                "crit_within_dependence": bool(c1), "crit_delta": bool(c2), "crit_rho": c3,
                "reset": bool(c1 and c2 and c3)})
    return out


def point_masked(pf: p4b.PairFrame, keep_w: np.ndarray, keep_a: np.ndarray, rng: np.random.Generator,
                 B: int = 200) -> dict:
    """Point estimates only (R9.5 population)."""
    mi_w, mi_a, n_w, n_a = p4b._mis(pf, pf.pairs(), keep_w, keep_a)
    nw, na = np.empty(B), np.empty(B)
    for b in range(B):
        nw[b], na[b], _, _ = p4b._mis(pf, pf.pairs(pf.shuffle_order_strat(rng)), keep_w, keep_a)
    aw, aa = mi_w - nw.mean(), mi_a - na.mean()
    return {"n_within": n_w, "n_across": n_a, "adj_w": float(aw), "adj_a": float(aa), "delta": float(aw - aa)}


# ------------------------------------------------------------------------------------------------------------
# controls
# ------------------------------------------------------------------------------------------------------------
def freq_cells(corpus: Corpus, pf: p4b.PairFrame) -> np.ndarray:
    """5 x 5 cell index per within position from the half's token counts of the left and right token."""
    flat = [x for ln in corpus.lines for x in ln.tokens]
    cnt = Counter(t for t in flat if t != UNK)
    fl = np.array([cnt.get(flat[i], 0) for i in pf.w_left], dtype=float)
    fr = np.array([cnt.get(flat[i], 0) for i in pf.w_right], dtype=float)
    mw, _ = usable_masks(pf)
    pooled = np.concatenate([fl[mw], fr[mw]])
    edges = np.quantile(pooled, [0.2, 0.4, 0.6, 0.8])
    return np.searchsorted(edges, fl, side="right") * N_FREQ_BINS + np.searchsorted(edges, fr, side="right")


def control_keep_w(kind: str, mw: np.ndarray, keep_w: np.ndarray, cells: np.ndarray,
                   rng: np.random.Generator) -> tuple[np.ndarray, int]:
    """(keep mask for one control draw, shortfall). Removes as many usable within pairs as the phrase removal did."""
    removed = mw & ~keep_w
    r = int(removed.sum())
    out = np.ones_like(keep_w)
    if kind == "NCR":
        idx = np.flatnonzero(mw)
        out[rng.choice(idx, size=r, replace=False)] = False
        return out, 0
    if kind != "NCF":
        raise ValueError(kind)
    shortfall = 0
    for c in np.unique(cells[removed]):
        need = int(np.sum(removed & (cells == c)))
        cand = np.flatnonzero(mw & keep_w & (cells == c))
        take = min(need, cand.size)
        if take:
            out[rng.choice(cand, size=take, replace=False)] = False
        shortfall += need - take
    return out, shortfall


def _finite(v: list[float]) -> np.ndarray:
    a = np.array(v, dtype=float)
    return np.where(np.isinf(a), 1e300, a)


def specific(after: dict, draws: list[dict]) -> dict:
    """R9.2 specificity: rho^R above the 95th percentile and Delta^R below the 5th percentile of the control."""
    rho = _finite([d["rho"] for d in draws if d.get("evaluated")])
    dl = np.array([d["delta"] for d in draws if d.get("evaluated")], dtype=float)
    if rho.size == 0:
        return {"evaluated": False}
    q95, q05 = float(np.quantile(rho, 0.95)), float(np.quantile(dl, 0.05))
    r_after = 1e300 if math.isinf(after["rho"]) else after["rho"]
    return {"evaluated": True, "n_draws": int(rho.size), "rho_q95": q95, "delta_q05": q05,
            "rho_after": after["rho"], "delta_after": after["delta"],
            "share_draws_reset": float(np.mean([bool(d["reset"]) for d in draws if d.get("evaluated")])),
            "specific": bool(r_after > q95 and after["delta"] < q05)}


def decide(full: dict, after: dict, removed_share: float, ncr: dict, ncf: dict) -> str:
    if not (full.get("evaluated") and full["reset"]):
        return NOT_APPLICABLE
    if removed_share < MIN_INFORMATIVE:
        return UNINFORMATIVE
    spec_r = bool(ncr.get("evaluated") and ncr["specific"])
    ncf_used = bool(ncf.get("evaluated") and ncf.get("assessed"))
    spec_f = bool(ncf["specific"]) if ncf_used else True
    if not after["reset"]:
        return LIQ_SPECIFIC if (spec_r and spec_f) else LIQ_UNSPECIFIC
    return WEAKENS if spec_r else NO_EFFECT


def answer(dec: dict) -> dict:
    """R9.4 answer from TEST decisions {unit: {variant: class}}."""
    regs = ("deu-ref-F002", "deu-ref-F281")
    vms_ok = (dec["VMS"]["C2"] in (NO_EFFECT, WEAKENS)
              and dec["VMS"]["C1"] in (NO_EFFECT, WEAKENS, UNINFORMATIVE))
    full = all(dec[r]["C1"] == LIQ_SPECIFIC for r in regs) and vms_ok
    any_spec = any(dec[r][v] == LIQ_SPECIFIC for r in regs for v in ("C1", "C2"))
    if full:
        verdict = "POTWIERDZONA"
    elif any_spec and vms_ok:
        verdict = "CZĘŚCIOWO POTWIERDZONA"
    elif not any_spec:
        verdict = "NIEPOTWIERDZONA"
    else:
        verdict = "POZA REGUŁĄ R9.4 (rejestr likwiduje swoiście, ale warunek dla VMS niespełniony)"
    return {"verdict": verdict, "vms_condition": vms_ok,
            "vms_reset_depends_on_frequent_bigrams": dec["VMS"]["C2"] in (LIQ_SPECIFIC, LIQ_UNSPECIFIC)}
