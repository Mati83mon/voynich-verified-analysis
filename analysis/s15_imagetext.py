"""Series 15 (R19): text-free plant images vs page text, with a structure-preserving null.

Reuses the text representations and statistics of series 14 (analysis.s14_imagetext) and adds: page blocks
(quire x language x hand, folio order), the cyclic-shift null N-CS and the auxiliary nulls N-Q / N-S14, the first-token
representation T2p, the block-wise token shuffle K1, the shared-structure image model K-SS and the K3 variants.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import rankdata

from analysis import s14_imagetext as X
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

NULLS = ("CS", "Q", "S14")
KSS_DIM = 20
K3_K = 20
K3_VARIANTS = ("EXACT1", "EXACT2", "NOISY2", "PARTIAL2", "MISMATCH2")
P_NOISE, P_PARTIAL, P_MISMATCH = 0.5, 0.5, 0.3


# ------------------------------------------------------------------------------------------------------------------
# pages and blocks
# ------------------------------------------------------------------------------------------------------------------
def subset(h: dict, keep_docs: list[str], vectors: dict[str, np.ndarray]) -> dict:
    """h restricted to keep_docs (order of h['docs']); vectors maps a name to an array aligned with h['docs']."""
    keep = set(keep_docs)
    idx = np.array([i for i, d in enumerate(h["docs"]) if d in keep])
    if len(idx) != len(keep):
        raise ValueError("some kept documents are not herbal pages")
    out = {k: (v[idx] if isinstance(v, np.ndarray) else [v[i] for i in idx]) for k, v in h.items()
           if k not in ("crop", "full")}
    out["docs"] = [h["docs"][i] for i in idx]
    for name, arr in vectors.items():
        if arr.shape[0] != len(h["docs"]):
            raise ValueError(f"vector array {name} not aligned with the herbal pages")
        out[name] = X._l2(arr[idx].astype(float))
    out["block"] = np.array([f"{q}/{a}/{b}" for q, a, b in zip(out["quire"], out["lang"], out["hand"])], dtype=object)
    return out


def blocks(h: dict) -> list[np.ndarray]:
    by: dict[str, list[int]] = defaultdict(list)
    for k, b in enumerate(h["block"]):
        by[b].append(k)
    return [np.array(sorted(g, key=lambda k: h["folio_idx"][k])) for _, g in sorted(by.items())]


def block_report(h: dict) -> dict:
    bl = blocks(h)
    sizes = [len(g) for g in bl]
    arrangements = 1
    for n in sizes:
        arrangements *= 2 * n if n >= 3 else (2 if n == 2 else 1)
    return {"n_blocks": len(bl), "sizes": {h["block"][g[0]]: len(g) for g in bl},
            "n_fixed_pages": sum(1 for n in sizes if n == 1), "n_cs_arrangements": arrangements,
            "log10_cs_arrangements": math.log10(arrangements)}


# ------------------------------------------------------------------------------------------------------------------
# tester with the three nulls
# ------------------------------------------------------------------------------------------------------------------
class Tester(X.Tester):
    def __init__(self, h: dict, image: np.ndarray, null: str):
        if null not in NULLS:
            raise ValueError(null)
        super().__init__(h, image)
        self.null = null
        if null == "S14":
            return
        self.bl = blocks(h)
        if null == "Q":
            self.groups = [g for g in self.bl if len(g) > 1]

    def perm(self, rng) -> np.ndarray:
        if self.null in ("S14", "Q"):
            return super().perm(rng)
        p = np.arange(len(self.strata))
        for g in self.bl:
            n = len(g)
            if n >= 3:
                seq = np.roll(g, int(rng.integers(0, n)))
                if rng.random() < 0.5:
                    seq = seq[::-1]
                p[g] = seq
            elif n == 2 and rng.random() < 0.5:
                p[g] = g[::-1]
        return p


# ------------------------------------------------------------------------------------------------------------------
# text representations added in series 15
# ------------------------------------------------------------------------------------------------------------------
def first_token(corpus: Corpus) -> dict[str, str]:
    out: dict[str, str] = {}
    for ln in corpus.lines:
        if ln.folio in out:
            continue
        for t in ln.tokens:
            if t != UNK:
                out[ln.folio] = t
                break
    return out


def t2p_matrix(corpus: Corpus, docs: list[str]) -> np.ndarray:
    ft = first_token(corpus)
    missing = [d for d in docs if d not in ft]
    if missing:
        raise ValueError(f"pages without a first token: {missing}")
    prof = []
    for d in docs:
        w = f"<{ft[d]}>"
        c = Counter(w[i:i + 2] for i in range(len(w) - 1))
        norm = math.sqrt(sum(v * v for v in c.values()))
        prof.append({k: v / norm for k, v in c.items()})
    return X.cos_matrix(prof)


def zero_share(T: np.ndarray, h: dict) -> float:
    m = X.allowed_mask(h)
    iu = np.triu_indices(len(h["docs"]), 1)
    return float(np.mean(T[iu][m[iu]] == 0.0))


def partial_sa(h: dict, image: np.ndarray, control: np.ndarray, T: np.ndarray) -> dict:
    """Spearman over allowed pairs of image and text similarity, partialling out the control-image similarity."""
    m = X.allowed_mask(h)
    iu = np.triu_indices(len(h["docs"]), 1)
    sel = m[iu]
    x = rankdata((image @ image.T)[iu][sel])
    y = rankdata(T[iu][sel])
    z = rankdata((control @ control.T)[iu][sel])
    Z = np.column_stack([np.ones_like(z), z])
    rx = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
    ry = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    return {"partial_rho": float(np.corrcoef(rx, ry)[0, 1]), "raw_rho": float(np.corrcoef(x, y)[0, 1]),
            "rho_image_control": float(np.corrcoef(x, z)[0, 1]), "rho_text_control": float(np.corrcoef(y, z)[0, 1]),
            "n_pairs": int(sel.sum())}


# ------------------------------------------------------------------------------------------------------------------
# K1: token shuffle inside blocks
# ------------------------------------------------------------------------------------------------------------------
def k1_pages(pages: dict[str, list[str]], h: dict, rng) -> dict[str, list[str]]:
    out = dict(pages)
    for g in blocks(h):
        ds = [h["docs"][k] for k in g]
        pool = [w for d in ds for w in pages[d]]
        pool = [pool[k] for k in rng.permutation(len(pool))]
        pos = 0
        for d in ds:
            n = len(pages[d])
            out[d] = pool[pos:pos + n]
            pos += n
    return out


# ------------------------------------------------------------------------------------------------------------------
# K-SS: shared quire/order structure without page-level association
# ------------------------------------------------------------------------------------------------------------------
def kss_model(h: dict, P: np.ndarray) -> dict:
    mean = P.mean(axis=0)
    U, S, Vt = np.linalg.svd(P - mean, full_matrices=False)
    comp = Vt[:KSS_DIM]
    Z = (P - mean) @ comp.T
    quires = sorted(set(h["quire"]))
    mu = {q: Z[h["quire"] == q].mean(axis=0) for q in quires}
    R = Z - np.array([mu[q] for q in h["quire"]])
    num, den = 0.0, 0.0
    for g in blocks(h):
        if len(g) < 2:
            continue
        r = R[g]
        num += float(np.sum(r[:-1] * r[1:]))
        den += float(np.sum(r[:-1] * r[:-1]))
    if den <= 0:
        raise ValueError("K-SS: no consecutive pages in blocks")
    phi = num / den
    if not -1.0 < phi < 1.0:
        raise ValueError(f"K-SS: lag-1 coefficient outside (-1, 1): {phi}")
    sigma = np.cov(R, rowvar=False)
    explained = float((S[:KSS_DIM] ** 2).sum() / (S ** 2).sum())
    return {"mean": mean, "comp": comp, "mu": mu, "phi": phi, "sigma": sigma, "explained": explained}


def kss_vectors(h: dict, model: dict, rng) -> np.ndarray:
    n = len(h["docs"])
    L = np.linalg.cholesky(model["sigma"] + 1e-12 * np.eye(KSS_DIM))
    phi = model["phi"]
    Z = np.zeros((n, KSS_DIM))
    for g in blocks(h):
        e = L @ rng.standard_normal(KSS_DIM)
        for t, k in enumerate(g):
            if t > 0:
                e = phi * e + math.sqrt(1.0 - phi * phi) * (L @ rng.standard_normal(KSS_DIM))
            Z[k] = model["mu"][h["quire"][k]] + e
    V = model["mean"] + Z @ model["comp"]
    return X._l2(V)


# ------------------------------------------------------------------------------------------------------------------
# K3 variants
# ------------------------------------------------------------------------------------------------------------------
def k3_groups(P: np.ndarray, rng) -> np.ndarray:
    from sklearn.cluster import KMeans
    return KMeans(n_clusters=K3_K, n_init=10, random_state=int(rng.integers(0, 2**31 - 1))).fit_predict(P)


def cross_quire_groups(h: dict, lab: np.ndarray) -> int:
    n = 0
    for c in set(lab.tolist()):
        idx = np.where(lab == c)[0]
        by_lang: dict[str, set] = defaultdict(set)
        for k in idx:
            by_lang[h["lang"][k]].add(h["quire"][k])
        if any(len(qs) >= 2 for lg, qs in by_lang.items() if lg in ("A", "B")):
            n += 1
    return n


def k3_pages(pages: dict[str, list[str]], h: dict, P: np.ndarray, variant: str, table, rng) -> tuple[dict, int]:
    if variant not in K3_VARIANTS:
        raise ValueError(variant)
    lab = k3_groups(P, rng)
    m = 1 if variant == "EXACT1" else 2
    assign = lab.copy()
    if variant == "MISMATCH2":
        for k in range(len(assign)):
            if rng.random() < P_MISMATCH:
                others = [c for c in range(K3_K) if c != lab[k]]
                assign[k] = others[int(rng.integers(0, len(others)))]
    gets = np.ones(len(assign), bool)
    if variant == "PARTIAL2":
        gets = rng.random(len(assign)) < P_PARTIAL
    out = dict(pages)
    for k, d in enumerate(h["docs"]):
        if not gets[k]:
            continue
        ws = list(pages[d])
        for _ in range(m):
            tok = f"zzname{assign[k]}"
            if variant == "NOISY2" and rng.random() < P_NOISE:
                tok = X.apply_edit(tok, table, rng)
            ws.insert(int(rng.integers(0, len(ws) + 1)), tok)
        out[d] = ws
    return out, cross_quire_groups(h, lab)


def tag(*parts) -> str:
    return "|".join(str(p) for p in parts)


def rng(*parts):
    return rng_for(tag(*parts))
