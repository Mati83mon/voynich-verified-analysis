"""Naibbe-L (registration R5.7): the published Naibbe cipher plus a minimal line-edge rule.

Base text: NAI-R (Naibbe ciphertext of LAT-R, cut into lines with the VMS TRAIN line-length distribution).
Edge rule, parameters estimated ONLY on VMS TRAIN with the H12 transformation model (analysis.h12_affix_models):
  theta_F  edge tokens at F of lines that do not start a paragraph
  theta_P  F tokens of paragraph-initial lines
  theta_L  edge tokens at L
  with probability lambda1 a glyph g ~ pi is added at the edge, with lambda2 the edge glyph is replaced by g ~ rho,
  otherwise the token is unchanged. Interior tokens are never touched.
Global statistics used for the "does not break the previous fit" criterion (<= 5% relative change vs NAI-R):
  h1 glyph unigram entropy, h2 conditional glyph entropy inside words, mean token length, TTR of the first 10 000
  tokens, share of hapax types, Zipf slope (least squares of log frequency on log rank, ranks 1-1000).
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis import h12_affix_models as h12
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

TOL = 0.05


def fit_edge_rules(vms_train: Corpus) -> dict:
    out = {}
    for key, edge, para in (("F", "F", False), ("P", "F", True), ("L", "L", False)):
        tr = h12.collect(vms_train, edge, para_initial=para)
        base = h12.InteriorModel(tr["int_even"])
        m = h12.TransformModel(base, edge).fit(tr["edge"])
        out[key] = {"lambda": m.lam.tolist(), "pi": m.pi.tolist(), "rho": m.rho.tolist(), "n_edge": len(tr["edge"]),
                    "summary": m.summary()}
    return out


def _transform(tok: str, theta: dict, edge: str, rng) -> str:
    if tok == UNK:
        return tok
    lam = theta["lambda"]
    u = rng.random()
    alpha = h12.ALPHABET
    if u < lam[0]:
        return tok
    if u < lam[0] + lam[1]:
        g = alpha[rng.choice(len(alpha), p=np.asarray(theta["pi"]))]
        return g + tok if edge == "F" else tok + g
    g = alpha[rng.choice(len(alpha), p=np.asarray(theta["rho"]))]
    return g + tok[1:] if edge == "F" else tok[:-1] + g


def build(nai_r: Corpus, rules: dict, name: str = "NAI-L") -> Corpus:
    rng = rng_for("NAIBBE-L")
    new = []
    for ln in nai_r.lines:
        t = list(ln.tokens)
        if t:
            t[0] = _transform(t[0], rules["P" if ln.para_start else "F"], "F", rng)
        if len(t) >= 2:
            t[-1] = _transform(t[-1], rules["L"], "L", rng)
        new.append(tuple(t))
    return nai_r.with_tokens(new, name)


def global_stats(c: Corpus) -> dict:
    toks = [t for ln in c.lines for t in ln.tokens if t != UNK]
    if not toks:
        raise ValueError("empty corpus")
    g1 = Counter(ch for t in toks for ch in t)
    n1 = sum(g1.values())
    h1 = -sum(v / n1 * math.log2(v / n1) for v in g1.values())
    bi = Counter((a, b) for t in toks for a, b in zip(t, t[1:]))
    first: Counter = Counter()
    for (a, _b), v in bi.items():
        first[a] += v
    nb = sum(bi.values())
    h2 = -sum(v / nb * math.log2(v / first[a]) for (a, _b), v in bi.items())
    types = Counter(toks)
    ttr = len(set(toks[:10_000])) / min(10_000, len(toks))
    hapax = sum(1 for v in types.values() if v == 1) / len(types)
    freqs = np.array(sorted(types.values(), reverse=True)[:1000], dtype=float)
    ranks = np.arange(1, len(freqs) + 1, dtype=float)
    slope = float(np.polyfit(np.log(ranks), np.log(freqs), 1)[0])
    return {"h1": h1, "h2": h2, "mean_len": float(np.mean([len(t) for t in toks])), "ttr_10k": ttr,
            "hapax_type_share": hapax, "zipf_slope": slope, "tokens": len(toks)}


def fit_preserved(base: dict, mod: dict) -> dict:
    out = {}
    for k in ("h1", "h2", "mean_len", "ttr_10k", "hapax_type_share", "zipf_slope"):
        rel = abs(mod[k] - base[k]) / abs(base[k])
        out[k] = {"NAI-R": base[k], "NAI-L": mod[k], "rel_change": rel, "ok": bool(rel <= TOL)}
    out["all_ok"] = all(v["ok"] for v in out.values() if isinstance(v, dict))
    return out
