"""Statistics of part E (R11 §E.3–E.4) on L2-normalised feature matrices. Pure functions (no I/O)."""
from __future__ import annotations

import numpy as np
from scipy.stats import wilcoxon

N_PERM = 1000
TOPK_LEVEL1 = 10
RECALL_K = 10
MIN_QUERIES_CAL2 = 30
P_MAX = 0.01
RECALL_FACTOR = 2.0
POS_CTRL_MIN = 0.80
N_DRAWS = 20
TOP_CANDIDATES = 5
NEAR_DUP = 0.95


# ------------------------------------------------------------------------------------------------------------------
def _first_positive_ranks(S: np.ndarray, labels: np.ndarray, works: np.ndarray, order: list[np.ndarray]) -> np.ndarray:
    """1-based rank of the first same-label candidate for every query; 0 when the query has no positive."""
    out = np.zeros(len(labels), dtype=np.int64)
    for i, cand in enumerate(order):
        pos = labels[cand] == labels[i]
        if pos.any():
            out[i] = int(np.argmax(pos)) + 1
    return out


def retrieval_calibration(X: np.ndarray, labels: list[str | None], works: list[str], label: str,
                          rng: np.random.Generator, min_queries: int = 0) -> dict:
    keep = [i for i, l in enumerate(labels) if l is not None]
    if len(keep) < 2:
        return {"n_labelled": len(keep), "n_queries": 0, "feasible": False, "passes": False}
    Xk = X[keep]
    lab = np.array([labels[i] for i in keep], dtype=object)
    wk = np.array([works[i] for i in keep], dtype=object)
    S = Xk @ Xk.T
    order = []
    for i in range(len(keep)):
        cand = np.flatnonzero(wk != wk[i])
        order.append(cand[np.argsort(-S[i, cand], kind="stable")])
    ranks = _first_positive_ranks(S, lab, wk, order)
    q = ranks > 0
    nq = int(q.sum())
    res = {"n_labelled": len(keep), "n_queries": nq, "n_labels": int(len(set(lab)))}
    if nq == 0:
        res.update({"feasible": False, "passes": False})
        return res
    recall = float(np.mean(ranks[q] <= RECALL_K))
    mrr = float(np.mean(1.0 / ranks[q]))
    null = []
    for _ in range(N_PERM):
        lp = lab[rng.permutation(len(lab))]
        rp = _first_positive_ranks(S, lp, wk, order)
        qq = rp > 0
        null.append(float(np.mean(rp[qq] <= RECALL_K)) if qq.any() else 0.0)
    null = np.array(null)
    p = (1 + int(np.sum(null >= recall))) / (1 + N_PERM)
    feasible = nq >= min_queries
    passes = bool(feasible and p < P_MAX and recall >= RECALL_FACTOR * float(null.mean()))
    iu = np.triu_indices(len(keep), 1)
    cross = wk[iu[0]] != wk[iu[1]]
    sims = S[iu][cross]
    posp = (lab[iu[0]] == lab[iu[1]])[cross]
    order_p = np.argsort(-sims, kind="stable")
    cum = np.cumsum(posp[order_p]) / np.arange(1, len(order_p) + 1)
    ok = np.flatnonzero(cum >= 0.5)
    t05 = float(sims[order_p][ok.max()]) if ok.size else float("inf")
    res.update({"recall_at_10": recall, "MRR": mrr, "null_recall_mean": float(null.mean()),
                "null_recall_q95": float(np.quantile(null, 0.95)), "p": p, "feasible": bool(feasible),
                "passes": passes, "t_precision_0.5": t05,
                "n_positive_pairs": int(posp.sum()), "n_near_duplicate_positive_pairs": int(np.sum(sims[posp] > NEAR_DUP)),
                "label": label})
    return res


# ------------------------------------------------------------------------------------------------------------------
def pool_scores(Xq: np.ndarray, X_ref: np.ndarray, pool_of: np.ndarray, pools: list[str], k: int = TOPK_LEVEL1):
    S = Xq @ X_ref.T
    sc = np.zeros((len(Xq), len(pools)))
    for j, p in enumerate(pools):
        cols = np.flatnonzero(pool_of == p)
        s = np.sort(S[:, cols], axis=1)[:, ::-1][:, :k]
        sc[:, j] = s.mean(axis=1)
    return sc


def margins(sc: np.ndarray) -> np.ndarray:
    """Mean over queries of score(pool) − best score among the other pools, for every pool (deviation D8)."""
    out = np.zeros(sc.shape[1])
    for j in range(sc.shape[1]):
        other = np.delete(sc, j, axis=1).max(axis=1)
        out[j] = float(np.mean(sc[:, j] - other))
    return out


def level1(X_vms: np.ndarray, X_ref: np.ndarray, pool_of: list[str], pools: list[str], rng: np.random.Generator,
           X_posctrl: np.ndarray, X_layout: np.ndarray) -> dict:
    po = np.array(pool_of, dtype=object)
    sc = pool_scores(X_vms, X_ref, po, pools)
    assign = sc.argmax(axis=1)
    frac = np.bincount(assign, minlength=len(pools)) / len(assign)
    mg = margins(sc)
    top = int(np.argmax(mg))
    obs = float(mg[top])
    null = []
    null_share = []
    for _ in range(N_PERM):
        pp = po[rng.permutation(len(po))]
        s2 = pool_scores(X_vms, X_ref, pp, pools)
        null.append(float(np.max(margins(s2))))
        a = s2.argmax(axis=1)
        null_share.append(float(np.max(np.bincount(a, minlength=len(pools)) / len(a))))
    p = (1 + int(np.sum(np.array(null) >= obs))) / (1 + N_PERM)
    p_share = (1 + int(np.sum(np.array(null_share) >= float(frac.max())))) / (1 + N_PERM)
    pc = pool_scores(X_posctrl, X_ref, po, pools).argmax(axis=1)
    pc_share = float(np.mean(np.array(pools)[pc] == "MOD-BOT"))
    lay = pool_scores(X_layout, X_ref, po, pools).argmax(axis=1)
    return {"pools": pools, "assignment_share": {p_: float(f) for p_, f in zip(pools, frac)},
            "top_pool": pools[top], "top_margin": obs, "margins": {p_: float(m) for p_, m in zip(pools, mg)},
            "top_share": float(frac[top]), "p": p, "significant": bool(p < P_MAX),
            "p_registered_share_statistic": p_share,
            "positive_control_share_MOD_BOT": pc_share, "positive_control_passes": bool(pc_share >= POS_CTRL_MIN),
            "layout_control_assignment": {p_: float(f) for p_, f in
                                          zip(pools, np.bincount(lay, minlength=len(pools)) / len(lay))},
            "claim_allowed": bool(p < P_MAX and pc_share >= POS_CTRL_MIN),
            "mean_pool_scores": {p_: float(sc[:, j].mean()) for j, p_ in enumerate(pools)}}


# ------------------------------------------------------------------------------------------------------------------
def level2(Xc_vms: np.ndarray, Xc_ref: np.ndarray, Xc_mb: np.ndarray, t05: float, rng: np.random.Generator,
           ref_meta: list[dict], vms_meta: list[dict]) -> dict:
    k = min(len(Xc_ref), len(Xc_mb))
    S_ref = Xc_vms @ Xc_ref.T
    S_mb = Xc_vms @ Xc_mb.T
    diffs = []
    for i in range(len(Xc_vms)):
        a, b = [], []
        for _ in range(N_DRAWS):
            a.append(S_ref[i, rng.choice(len(Xc_ref), size=k, replace=False)].max())
            b.append(S_mb[i, rng.choice(len(Xc_mb), size=k, replace=False)].max())
        diffs.append(float(np.mean(a) - np.mean(b)))
    diffs = np.array(diffs)
    if np.all(diffs == 0):
        p = 1.0
    else:
        p = float(wilcoxon(diffs, alternative="greater").pvalue)
    reliable = bool(p < P_MAX and np.median(diffs) > 0)
    out = {"k": k, "median_diff_ref_minus_random_plants": float(np.median(diffs)), "wilcoxon_p": p,
           "method_reliable_for_vms": reliable, "candidates": []}
    if not reliable:
        return out
    for i in range(len(Xc_vms)):
        q95 = float(np.quantile(S_mb[i], 0.95))
        top = np.argsort(-S_ref[i])[:TOP_CANDIDATES]
        for j in top:
            s = float(S_ref[i, j])
            if s >= t05 and s > q95:
                out["candidates"].append({"vms": vms_meta[i]["id"], "candidate": ref_meta[j]["id"],
                                          "candidate_title": ref_meta[j]["title"], "pool": ref_meta[j]["pool"],
                                          "similarity": s, "random_plant_q95": q95,
                                          "status": "kandydat do porównania historycznego i botanicznego; "
                                                    "bez identyfikacji gatunku"})
    return out
