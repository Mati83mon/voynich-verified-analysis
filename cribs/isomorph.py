"""H-K2 (R12 §4.3): sign/month names as cribs under word-for-word substitution — isomorph candidates, maximum number
of signs explained by one consistent letter -> unit key (exact branch and bound), derangement null, calibration on
synthetic zodiac pages, Holm decision."""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis.stats import holm, rng_for
from calibration import ciphers as K
from calibration import verbose_ciphers as VC
from controls import languages as L
from cribs.lists import CRIB_LISTS, LATIN_SCRIPT_LISTS, LIST_LANG, SIGNS, SYNTH_PAGE_SIZES
from methods.generators import eva_units

N_NULL = 9_999
N_NULL_CAL = 999
N_CAL = 20
NODE_CAP = 10_000_000
ALPHA_P = 0.01
M_MIN = 4
POWER_MIN = 18
FP_MAX = 1


def units_of(token: str, units: str) -> tuple[str, ...]:
    if units == "U1":
        return tuple(token)
    if units == "U2":
        return tuple(eva_units(token))
    raise ValueError(units)


def pattern(seq) -> tuple[int, ...]:
    m = {}
    return tuple(m.setdefault(c, len(m)) for c in seq)


def candidates(variants, unit_seqs) -> list[dict]:
    """Mappings letter -> unit for every (variant, distinct unit sequence) pair with identical equality patterns."""
    out, seen = [], set()
    by_pat = {}
    for u in set(unit_seqs):
        by_pat.setdefault(pattern(u), []).append(u)
    for v in variants:
        for u in sorted(by_pat.get(pattern(v), [])):
            m = tuple(sorted(zip(v, u)))
            if m not in seen:
                seen.add(m)
                out.append(dict(m))
    return out


def compatible(m1: dict, m2: dict) -> bool:
    for a, x in m1.items():
        y = m2.get(a)
        if y is not None and y != x:
            return False
    inv = {}
    for a, x in list(m1.items()) + list(m2.items()):
        if inv.setdefault(x, a) != a:
            return False
    return True


def max_consistent(cands_per_sign: list[list[dict]], node_cap: int = NODE_CAP) -> tuple[int | None, int]:
    """Exact maximum number of signs with pairwise-compatible candidates; (None, nodes) when the node cap is hit."""
    order = [i for i, c in enumerate(cands_per_sign) if c]
    best = [0]
    nodes = [0]

    class Cap(Exception):
        pass

    def rec(k, merged, count):
        nodes[0] += 1
        if nodes[0] > node_cap:
            raise Cap
        if count + (len(order) - k) <= best[0]:
            return
        if k == len(order):
            best[0] = max(best[0], count)
            return
        for m in cands_per_sign[order[k]]:
            if compatible(merged, m):
                rec(k + 1, {**merged, **m}, count + 1)
                if best[0] == len(order):
                    return
        rec(k + 1, merged, count)
    try:
        rec(0, {}, 0)
    except Cap:
        return None, nodes[0]
    return best[0], nodes[0]


def derangement(rng: np.random.Generator, n: int) -> np.ndarray:
    while True:
        p = rng.permutation(n)
        if np.all(p != np.arange(n)):
            return p


def candidate_matrix(crib_sets, page_units) -> list[list[list[dict]]]:
    """C[j][i] = candidates of crib set j on page i (computed once; derangements only re-index)."""
    return [[candidates(v, pu) for pu in page_units] for v in crib_sets]


def statistic(crib_sets, page_units) -> tuple[int | None, int]:
    return max_consistent([candidates(v, pu) for v, pu in zip(crib_sets, page_units)])


class _Cap(Exception):
    pass


class CliqueIndex:
    """All candidates of all cells (crib set j, page i) with precomputed pairwise compatibility as bitsets.
    Every conflict (one letter -> two units, or one unit <- two letters) involves exactly two mappings, so pairwise
    compatibility of all chosen candidates is equivalent to joint consistency: M is the size of a maximum clique with
    at most one node per page (deviation D9: same statistic as `max_consistent`, faster search)."""

    def __init__(self, C: list[list[list[dict]]]):
        n = len(C)
        maps, col = [], []
        self.cell = [[[] for _ in range(n)] for _ in range(n)]
        for j in range(n):
            for i in range(n):
                for m in C[j][i]:
                    self.cell[j][i].append(len(maps))
                    maps.append(m)
                    col.append(i)
        inv = [{x: a for a, x in m.items()} for m in maps]
        adj = [0] * len(maps)
        for u in range(len(maps)):
            mu, vu, iu = maps[u], inv[u], col[u]
            for v in range(u + 1, len(maps)):
                if col[v] == iu:
                    continue
                ok = True
                for a, x in maps[v].items():
                    y = mu.get(a)
                    if y is not None and y != x:
                        ok = False
                        break
                    b = vu.get(x)
                    if b is not None and b != a:
                        ok = False
                        break
                if ok:
                    adj[u] |= 1 << v
                    adj[v] |= 1 << u
        self.adj = adj
        self.n_nodes = len(maps)

    def max_signs(self, sets: list[list[int]], node_cap: int = NODE_CAP) -> tuple[int | None, int]:
        signs = sorted((s for s in range(len(sets)) if sets[s]), key=lambda s: len(sets[s]))
        masks = [sum(1 << u for u in sets[s]) for s in signs]
        K = len(signs)
        best = 0
        nodes = 0

        def rec(k, allowed, count):
            nonlocal best, nodes
            nodes += 1
            if nodes > node_cap:
                raise _Cap
            if k == K:
                best = max(best, count)
                return
            if count + sum(1 for t in range(k, K) if masks[t] & allowed) <= best:
                return
            cand = masks[k] & allowed
            while cand:
                low = cand & -cand
                cand ^= low
                rec(k + 1, allowed & self.adj[low.bit_length() - 1], count + 1)
                if best == K:
                    return
            rec(k + 1, allowed, count)
        try:
            rec(0, (1 << self.n_nodes) - 1, 0)
        except _Cap:
            return None, nodes
        return best, nodes


def test(crib_sets, page_units, label: str, n_null: int = N_NULL) -> dict:
    n = len(crib_sets)
    if len(page_units) != n:
        raise ValueError("one page group per crib set")
    C = candidate_matrix(crib_sets, page_units)
    idx = CliqueIndex(C)
    M, nodes = idx.max_signs([idx.cell[i][i] for i in range(n)])
    n_cand = [len(C[i][i]) for i in range(n)]
    if M is None:
        return {"M": None, "nodes": nodes, "p": None, "null_mean": None, "null_max": None, "n_null": 0,
                "n_candidates": n_cand}
    rng = rng_for(label)
    null = []
    capped = 0
    for _ in range(n_null):
        d = derangement(rng, n)
        m, _ = idx.max_signs([idx.cell[int(d[i])][i] for i in range(n)])
        if m is None:
            capped += 1
            m = n                                   # conservative: a capped null replicate counts as maximal
        null.append(m)
    null = np.array(null)
    return {"M": int(M), "nodes": int(nodes), "p": float((1 + np.sum(null >= M)) / (1 + n_null)),
            "null_mean": float(null.mean()), "null_max": int(null.max()), "n_null": n_null,
            "null_capped": capped, "n_candidates": n_cand,
            "null_hist": {int(k): int(v) for k, v in Counter(null.tolist()).items()}}


# ------------------------------------------------------------------------------------------------------------------
def vms_page_units(sign_tokens: dict[str, tuple[str, ...]], units: str) -> list[list[tuple[str, ...]]]:
    return [[units_of(t, units) for t in sign_tokens[s]] for s in SIGNS]


def synthetic_pages(list_name: str, condition: str, rep: int) -> list[list[str]]:
    """R12 §4.3 calibration: 10 pages of calibration-plaintext words (VMS sign sizes), crib (first variant) inserted
    once on every page (P1, B1-K2, B1-K4), on 5 pages (P2) or not at all (N1); encrypted with K1 (word boundaries kept),
    K2 or K4. Returns cipher tokens per page."""
    lang = LIST_LANG[list_name]
    cribs = [v[0] for v in CRIB_LISTS[list_name]]
    words = list(L.calibration_plaintext(lang).train) + list(L.calibration_plaintext(lang).test)
    rng = rng_for(f"R12|B|K2cal|{list_name}|{condition}|{rep}")
    on = set(range(10)) if condition in ("P1", "B1-K2", "B1-K4") else (
        set(int(i) for i in rng.choice(10, size=5, replace=False)) if condition == "P2" else set())
    pages = []
    for i, n in enumerate(SYNTH_PAGE_SIZES):
        a = int(rng.integers(0, len(words) - n))
        pg = list(words[a:a + n])
        if i in on:
            pg[int(rng.integers(0, n))] = cribs[i]
        pages.append(pg)
    alpha = sorted({c for pg in pages for w in pg for c in w})
    if condition in ("P1", "P2", "N1"):
        key = K.k1_key(alpha, rng_for(f"R12|B|K2cal|key|{list_name}|{condition}|{rep}"))
        return [K.encipher_k1(pg, key) for pg in pages]
    if condition == "B1-K2":
        freq = Counter(c for pg in pages for w in pg for c in w)
        key = K.k2_key(alpha, freq, rng_for(f"R12|B|K2cal|key|{list_name}|{condition}|{rep}"))
        r2 = rng_for(f"R12|B|K2cal|enc|{list_name}|{condition}|{rep}")
        return [K.encipher_k2(pg, key, r2) for pg in pages]
    if condition == "B1-K4":
        if list_name not in LATIN_SCRIPT_LISTS:
            raise ValueError("K4 is defined for Latin-script lists only")
        out = []
        for i, pg in enumerate(pages):
            toks, _ = VC.k4_encrypt(VC.letters_of(lang, pg), VC.int_seed(f"R12|B|K2cal|K4|{list_name}|{rep}|{i}"))
            out.append(toks)
        return out
    raise ValueError(condition)


def calibrate_list(list_name: str, n_rep: int = N_CAL, n_null: int = N_NULL_CAL) -> dict:
    conds = ["P1", "P2", "N1", "B1-K2"] + (["B1-K4"] if list_name in LATIN_SCRIPT_LISTS else [])
    out = {}
    for cond in conds:
        rows = []
        for r in range(1, n_rep + 1):
            pages = synthetic_pages(list_name, cond, r)
            pu = [[tuple(t) for t in pg] for pg in pages]
            res = test(CRIB_LISTS[list_name], pu, f"R12|B|K2cal|null|{list_name}|{cond}|{r}", n_null)
            res["detected"] = bool(res["M"] is not None and res["p"] < ALPHA_P and res["M"] >= M_MIN)
            res.pop("null_hist", None)
            rows.append(res)
        out[cond] = {"detected": sum(r["detected"] for r in rows), "n": n_rep, "runs": rows}
    out["passes"] = bool(out["P1"]["detected"] >= POWER_MIN and out["N1"]["detected"] <= FP_MAX)
    return out


def decide_vms(results_zl: dict, results_it: dict) -> dict:
    """results_*: {(list, units): test dict}; Holm over the ZL3b family; replication in IT2a."""
    pz = {f"{k[0]}|{k[1]}": (v["p"] if v["p"] is not None else 1.0) for k, v in results_zl.items()}
    adj = holm(pz) if pz else {}
    out = {}
    for k, v in results_zl.items():
        key = f"{k[0]}|{k[1]}"
        vi = results_it[k]
        pos = bool(v["M"] is not None and adj[key] < ALPHA_P and v["M"] >= M_MIN and vi["M"] is not None
                   and vi["p"] < 0.05 and vi["M"] >= M_MIN)
        out[key] = {"M_ZL3b": v["M"], "p_ZL3b": v["p"], "p_holm": adj[key], "M_IT2a": vi["M"], "p_IT2a": vi["p"],
                    "positive": pos}
    return out
