"""Series 4 (registration R8): line formulas and the mechanism of the line-break reset.

R8.1  formula_profile    positional formula sets F_init / F_fin (token types enriched >= 3x at the line edge, >= 5 lines,
                         >= 2 % of lines), Phi_init / Phi_fin = share of lines opened / closed by a formula, Top1.
      repetition_density R3 = share of readable token positions covered by a within-line token trigram that occurs
                         >= 3 times in a sample of 120 lines (20 random samples).
R8.2  split_test         across-line pairs of P4b (both tokens >= 2 glyphs) split by whether line j+1 opens with a
                         formula (A_F) or not (A_C); adj'_a per subset = MI - mean MI with Y permuted inside the subset
                         (exactly 0 for a constant Y); D = adj'_a(A_C) - adj'_a(A_F) tested by relabelling the pairs.
                         The same machinery with a parity split of line j+1 is the negative control NC-S.
      decide             the R8.2 decision rule.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis import p4b_reset as p4b
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

MIN_COUNT, MIN_SHARE, MIN_ENRICH = 5, 0.02, 3.0
R3_LINES, R3_DRAWS, R3_MIN_OCC = 120, 20, 3
N_MARG, N_RELABEL, N_INNER = 2000, 1000, 100
MIN_SUBSET = 30
PHI_FORMULA, RHO_STAR, ALPHA = 0.2, 0.5, 0.01

FORMULA_EXPLAINS = "FORMUŁA WYJAŚNIA RESET"
FORMULA_PART = "FORMUŁA WYJAŚNIA CZĘŚĆ"
NO_FORMULA = "BRAK MECHANIZMU FORMUŁOWEGO"
NOT_EVALUATED = "NIEOCENIANY"
NC_FAILED = "NIEROZSTRZYGNIĘTY (NC-S p_D < 0,01)"
OUTSIDE_RULE = "POZA REGUŁĄ R8.2 (ρ*_A_F ≥ 0,5 i ρ*_A_C ≥ 0,5: brak resetu w mierze ρ*)"


# ------------------------------------------------------------------------------------------------------------
# R8.1 formula profile and repetition density
# ------------------------------------------------------------------------------------------------------------
def qualified_lines(corpus: Corpus) -> list:
    return [ln for ln in corpus.lines if len(ln.tokens) >= 2 and ln.tokens[0] != UNK and ln.tokens[-1] != UNK]


def _interior_counts(corpus: Corpus) -> Counter:
    return Counter(t for ln in corpus.lines if len(ln.tokens) >= 3 for t in ln.tokens[1:-1] if t != UNK)


def _formula_set(edge: Counter, interior: Counter, n_lines: int, n_int: int, decode) -> dict[str, dict]:
    out = {}
    for t, k in edge.items():
        r = k / n_lines
        ri = interior.get(t, 0) / n_int if n_int else 0.0
        if k >= MIN_COUNT and r >= MIN_SHARE and (ri == 0.0 or r >= MIN_ENRICH * ri):
            out[t] = {"token": decode(t), "n_lines": k, "share_lines": r, "share_interior": ri,
                      "enrichment": (r / ri) if ri > 0 else math.inf}
    return out


def formula_profile(corpus: Corpus, decode=lambda t: t) -> dict:
    lines = qualified_lines(corpus)
    n = len(lines)
    if n == 0:
        raise ValueError(f"{corpus.name}: no qualified lines")
    interior = _interior_counts(corpus)
    n_int = sum(interior.values())
    first = Counter(ln.tokens[0] for ln in lines)
    last = Counter(ln.tokens[-1] for ln in lines)
    f_init = _formula_set(first, interior, n, n_int, decode)
    f_fin = _formula_set(last, interior, n, n_int, decode)
    t1i, k1i = first.most_common(1)[0]
    t1f, k1f = last.most_common(1)[0]
    order = lambda d: sorted(d.values(), key=lambda v: -v["n_lines"])  # noqa: E731
    return {"n_lines": n, "n_interior_tokens": n_int,
            "phi_init": sum(first[t] for t in f_init) / n, "phi_fin": sum(last[t] for t in f_fin) / n,
            "n_formula_types_init": len(f_init), "n_formula_types_fin": len(f_fin),
            "F_init": order(f_init), "F_fin": order(f_fin),
            "top1_init": {"token": decode(t1i), "share": k1i / n}, "top1_fin": {"token": decode(t1f), "share": k1f / n},
            "_F_init_raw": sorted(f_init)}


def repetition_density(corpus: Corpus, unit: str, n_lines: int = R3_LINES, n_draws: int = R3_DRAWS) -> dict:
    lines3 = [ln.tokens for ln in corpus.lines if len(ln.tokens) >= 3]
    if len(lines3) < n_lines:
        return {"evaluated": False, "reason": f"only {len(lines3)} lines with >= 3 tokens (< {n_lines})"}
    vals = []
    for i in range(n_draws):
        rng = rng_for(f"R8-R3|{unit}|{i}")
        sample = [lines3[j] for j in rng.choice(len(lines3), size=n_lines, replace=False)]
        tri: Counter = Counter()
        for toks in sample:
            for k in range(len(toks) - 2):
                g = toks[k:k + 3]
                if UNK not in g:
                    tri[g] += 1
        covered = total = 0
        for toks in sample:
            cov = np.zeros(len(toks), dtype=bool)
            for k in range(len(toks) - 2):
                g = toks[k:k + 3]
                if UNK not in g and tri[g] >= R3_MIN_OCC:
                    cov[k:k + 3] = True
            for j, t in enumerate(toks):
                if t != UNK:
                    total += 1
                    covered += int(cov[j])
        vals.append(covered / total)
    v = np.array(vals)
    return {"evaluated": True, "R3": float(v.mean()), "R3_range": [float(np.quantile(v, 0.025)),
                                                                   float(np.quantile(v, 0.975))],
            "n_lines_available": len(lines3)}


# ------------------------------------------------------------------------------------------------------------
# R8.2 split test
# ------------------------------------------------------------------------------------------------------------
def _marg(x: np.ndarray, y: np.ndarray, k: int, rng: np.random.Generator, n_perm: int) -> tuple[float, float, float]:
    mi = p4b._mi_codes(x, y, k)
    null = np.array([p4b._mi_codes(x, rng.permutation(y), k) for _ in range(n_perm)])
    return mi, float(null.mean()), (1 + int(np.sum(null >= mi - 1e-12))) / (1 + n_perm)


def across_frame(corpus: Corpus, group_by: str) -> dict:
    """Usable across-line pairs of P4b with the opening token of line j+1 and the index of that line."""
    pf = p4b.PairFrame(corpus, group_by, 2)
    flat = [t for ln in corpus.lines for t in ln.tokens]
    _, _, _, xa, ya, ma = pf.pairs()
    right_tok = np.array([flat[i] for i in pf.a_right], dtype=object)
    right_line = pf.line_of[pf.a_right]
    return {"pf": pf, "x": xa[ma], "y": ya[ma], "right_token": right_tok[ma], "right_line": right_line[ma]}


def split_test(fr: dict, labels: np.ndarray, adj_w: float, unit: str, n_marg: int = N_MARG,
               n_relabel: int = N_RELABEL, n_inner: int = N_INNER) -> dict:
    """labels True = subset A_F (formula-opened line j+1, or odd line for NC-S); False = A_C."""
    x, y, k = fr["x"], fr["y"], fr["pf"].k
    lab = np.asarray(labels, dtype=bool)
    n_f, n_c = int(lab.sum()), int((~lab).sum())
    out = {"n_A_F": n_f, "n_A_C": n_c, "n_all": int(lab.size), "adj_w": adj_w}
    mi_all, pm_all, p_all = _marg(x, y, k, rng_for(f"R8-M|{unit}|all"), n_marg)
    out["all"] = {"MI": mi_all, "perm_mean": pm_all, "adj_marg": mi_all - pm_all, "p": p_all,
                  "rho_star": _rho(mi_all - pm_all, adj_w)}
    if min(n_f, n_c) < MIN_SUBSET:
        out.update({"evaluated": False, "reason": f"subset below {MIN_SUBSET} pairs (A_F {n_f}, A_C {n_c})"})
        return out
    res = {}
    for s, m in (("A_F", lab), ("A_C", ~lab)):
        mi, pm, p = _marg(x[m], y[m], k, rng_for(f"R8-M|{unit}|{s}"), n_marg)
        res[s] = {"MI": mi, "perm_mean": pm, "adj_marg": mi - pm, "p": p, "rho_star": _rho(mi - pm, adj_w),
                  "share_top_first_glyph": Counter(y[m].tolist()).most_common(1)[0][1] / int(m.sum())}
    d = res["A_C"]["adj_marg"] - res["A_F"]["adj_marg"]
    rng = rng_for(f"R8-D|{unit}")
    hits = 0
    for _ in range(n_relabel):
        l2 = lab[rng.permutation(lab.size)]
        mf, pf_, _ = _marg(x[l2], y[l2], k, rng, n_inner)
        mc, pc, _ = _marg(x[~l2], y[~l2], k, rng, n_inner)
        if (mc - pc) - (mf - pf_) >= d - 1e-12:
            hits += 1
    out.update({"evaluated": True, **res, "D": d, "p_D": (1 + hits) / (1 + n_relabel)})
    return out


def _rho(adj_a: float, adj_w: float) -> float:
    return adj_a / adj_w if adj_w > 0 else math.inf


def subset_p4bs(fr: dict, labels: np.ndarray, unit: str, B: int = 400) -> dict:
    """Descriptive: adj_a per subset with the P4b-S (stratified) baseline at the same pair positions."""
    pf = fr["pf"]
    _, _, _, _, _, ma = pf.pairs()
    lab = np.asarray(labels, dtype=bool)
    rng = rng_for(f"R8-P4bS|{unit}")
    obs = {s: p4b._mi_codes(fr["x"][m], fr["y"][m], pf.k) for s, m in (("A_F", lab), ("A_C", ~lab))}
    null = {"A_F": [], "A_C": []}
    for _ in range(B):
        _, _, _, xa, ya, ma_b = pf.pairs(pf.shuffle_order_strat(rng))
        if not np.array_equal(ma_b, ma):
            raise RuntimeError("stratified shuffle changed the across-pair mask")
        xb, yb = xa[ma], ya[ma]
        for s, m in (("A_F", lab), ("A_C", ~lab)):
            null[s].append(p4b._mi_codes(xb[m], yb[m], pf.k))
    return {s: {"MI": obs[s], "null_mean": float(np.mean(null[s])), "adj_a": obs[s] - float(np.mean(null[s]))}
            for s in obs}


def decide(profile: dict, split: dict, nc: dict) -> str:
    """R8.2. Precedence (the registration lists the classes without an order): Phi_init < 0.2 needs no split, so it
    gives BRAK even when a subset is too small; then NIEOCENIANY, then the NC-S veto, then the D test and rho*."""
    if profile["phi_init"] < PHI_FORMULA:
        return NO_FORMULA
    if not split.get("evaluated"):
        return NOT_EVALUATED
    if nc.get("evaluated") and nc["p_D"] < ALPHA:
        return NC_FAILED
    if not (split["D"] > 0 and split["p_D"] < ALPHA):
        return NO_FORMULA
    rc, rf = split["A_C"]["rho_star"], split["A_F"]["rho_star"]
    if rc >= RHO_STAR and rf < RHO_STAR:
        return FORMULA_EXPLAINS
    if rc < RHO_STAR:
        return FORMULA_PART
    return OUTSIDE_RULE
