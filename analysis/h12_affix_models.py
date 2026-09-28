"""H12: which generative mechanism explains the line-initial (H12a) and line-final (H12b) tokens better on
held-out folios - a separate positional vocabulary, or ordinary words whose edge glyph is added/changed at a
position-specific rate?  (Design as amended in PRE_REGISTRATIONS.md R3.)

P_I      interior word model: (c_I(w) + a Q(w)) / (N_I + a), a = number of types, Q = character bigram
         model over a-z with an end symbol (add-0.5, >= 1 character). Trained on interior tokens of the
         even-numbered TRAIN lines (lines with >= 3 tokens).
T(theta) transformation mixture on top of P_I:
             l0 P_I(w) + l1 pi_g P_I(rest) + l2 rho_g sum_h P_I(h + rest)          (edge F: w = g + rest)
             l0 P_I(w) + l1 pi_g P_I(rest) + l2 rho_g sum_h P_I(rest + h)          (edge L: w = rest + g)
theta_I  EM on interior tokens of the odd-numbered TRAIN lines (held out from P_I)  -> M0 = T(theta_I)
theta_E  EM on TRAIN edge tokens (also held out from P_I)                          -> M_tr = T(theta_E)
M_voc    (c_E(w) + b M0(w)) / (N_E + b),    b by leave-one-out likelihood on TRAIN edge tokens
M_both   (c_E(w) + b' M_tr(w)) / (N_E + b'), b' likewise
Primary statistic (R3): dLL = mean log2 M_both - mean log2 M_voc on TEST edge tokens, i.e. does giving the
edge its own addition/substitution rates improve held-out prediction beyond position-specific word memory?
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import N_BOOT, ci, rng_for

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
END = "\U0010FFFE"          # end-of-word symbol (outside every glyph alphabet used here)
RARE = "\U0010FFFD"         # series 2: all glyphs below the frequency threshold collapse to this symbol
B_GRID = [2.0 ** k for k in range(0, 21)]
EM_ITERS = 500
PSEUDO = 0.1


class CharBigram:
    def __init__(self, words: list[str], alpha: float = 0.5, alphabet: str = ALPHABET):
        syms = list(alphabet) + [END]
        self.idx = {s: i for i, s in enumerate(syms)}
        self.start = np.full(len(alphabet), alpha)
        self.trans = np.full((len(alphabet), len(syms)), alpha)
        for w in words:
            self.start[self.idx[w[0]]] += 1
            for a, b in zip(w, w[1:]):
                self.trans[self.idx[a], self.idx[b]] += 1
            self.trans[self.idx[w[-1]], self.idx[END]] += 1
        self.start /= self.start.sum()
        self.trans /= self.trans.sum(1, keepdims=True)
        self._cache: dict[str, float] = {}

    def prob(self, w: str) -> float:
        if not w:
            return 0.0
        v = self._cache.get(w)
        if v is not None:
            return v
        p = self.start[self.idx[w[0]]]
        for a, b in zip(w, w[1:]):
            p *= self.trans[self.idx[a], self.idx[b]]
        p *= self.trans[self.idx[w[-1]], self.idx[END]]
        self._cache[w] = p
        return p


class InteriorModel:
    def __init__(self, interior_tokens: list[str], alphabet: str = ALPHABET):
        if not interior_tokens:
            raise ValueError("no interior tokens")
        self.alphabet = alphabet
        self.c = Counter(interior_tokens)
        self.N = len(interior_tokens)
        self.a = float(len(self.c))
        self.q = CharBigram(list(self.c.elements()), alphabet=alphabet)
        self._cache: dict[str, float] = {}

    def prob(self, w: str) -> float:
        if not w:
            return 0.0
        v = self._cache.get(w)
        if v is None:
            v = (self.c.get(w, 0) + self.a * self.q.prob(w)) / (self.N + self.a)
            self._cache[w] = v
        return v


def _valid(w: str, alphabet: str = ALPHABET) -> bool:
    return w != UNK and all(ch in alphabet for ch in w)


def _group(ln, group_by: str) -> str:
    if group_by == "auto":          # series 1: folio for VMS, paragraph for the control corpora
        return ln.folio if ln.folio.startswith("f") else f"{ln.doc}|{ln.para_id}"
    if group_by == "page":
        return ln.doc
    if group_by == "line":
        return ln.line_id
    raise ValueError(group_by)


def collect(corpus: Corpus, edge: str, alphabet: str = ALPHABET, group_by: str = "auto",
            para_initial: bool = False) -> dict[str, list]:
    """Edge tokens (with group labels) and interior tokens split by line parity.
    para_initial=True collects the F tokens of paragraph-initial lines instead (used by Naibbe-L, R5.7)."""
    out = {"edge": [], "group": [], "int_even": [], "int_odd": []}
    k = 0
    for ln in corpus.lines:
        t = ln.tokens
        if len(t) < 3:
            continue
        (out["int_even"] if k % 2 == 0 else out["int_odd"]).extend(w for w in t[1:-1] if _valid(w, alphabet))
        k += 1
        if edge == "F" and ln.para_start != para_initial:
            continue
        w = t[0] if edge == "F" else t[-1]
        if _valid(w, alphabet):
            out["edge"].append(w)
            out["group"].append(_group(ln, group_by))
    return out


class TransformModel:
    def __init__(self, base: InteriorModel, edge: str):
        if edge not in ("F", "L"):
            raise ValueError(edge)
        self.base, self.edge = base, edge
        self.alphabet = base.alphabet
        self.gidx = {c: i for i, c in enumerate(self.alphabet)}
        k = len(self.alphabet)
        self.lam = np.array([0.8, 0.1, 0.1])
        self.pi = np.full(k, 1 / k)
        self.rho = np.full(k, 1 / k)
        self._sub_cache: dict[str, float] = {}

    def _subst_sum(self, rest: str) -> float:
        v = self._sub_cache.get(rest)
        if v is None:
            if self.edge == "F":
                v = sum(self.base.prob(h + rest) for h in self.alphabet)
            else:
                v = sum(self.base.prob(rest + h) for h in self.alphabet)
            self._sub_cache[rest] = v
        return v

    def _features(self, words: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        p0 = np.empty(len(words))
        add = np.empty(len(words))
        sub = np.empty(len(words))
        g = np.empty(len(words), dtype=int)
        for k, w in enumerate(words):
            if self.edge == "F":
                gl, rest = w[0], w[1:]
            else:
                gl, rest = w[-1], w[:-1]
            p0[k] = self.base.prob(w)
            add[k] = self.base.prob(rest) if rest else 0.0
            sub[k] = self._subst_sum(rest)
            g[k] = self.gidx[gl]
        return p0, add, sub, g

    def fit(self, words: list[str], iters: int = EM_ITERS, tol: float = 1e-10) -> "TransformModel":
        if not words:
            raise ValueError("no tokens to fit the transformation model")
        p0, add, sub, g = self._features(words)
        prev = -math.inf
        for _ in range(iters):
            v = np.stack([self.lam[0] * p0, self.lam[1] * self.pi[g] * add, self.lam[2] * self.rho[g] * sub], 1)
            tot = v.sum(1)
            r = v / tot[:, None]
            self.lam = r.mean(0)
            pa = np.bincount(g, weights=r[:, 1], minlength=len(self.alphabet)) + PSEUDO
            pr = np.bincount(g, weights=r[:, 2], minlength=len(self.alphabet)) + PSEUDO
            self.pi, self.rho = pa / pa.sum(), pr / pr.sum()
            ll = float(np.mean(np.log(tot)))
            if ll - prev < tol:
                break
            prev = ll
        return self

    def probs(self, words: list[str]) -> np.ndarray:
        p0, add, sub, g = self._features(words)
        return self.lam[0] * p0 + self.lam[1] * self.pi[g] * add + self.lam[2] * self.rho[g] * sub

    def prob(self, w: str) -> float:
        return float(self.probs([w])[0])

    def summary(self, label=lambda c: c) -> dict:
        top = lambda arr: [(label(self.alphabet[i]), round(float(arr[i]), 4)) for i in np.argsort(-arr)[:6]]  # noqa: E731
        return {"lambda": [round(float(x), 4) for x in self.lam], "top_pi": top(self.pi), "top_rho": top(self.rho)}


class MemoryModel:
    """(c_E(w) + b * P_backoff(w)) / (N_E + b), b chosen by leave-one-out likelihood on the training tokens."""

    def __init__(self, words: list[str], backoff_probs: np.ndarray):
        self.c = Counter(words)
        self.N = len(words)
        cnt = np.array([self.c[w] for w in words], dtype=float)
        best, best_ll = None, -math.inf
        for b in B_GRID:
            ll = float(np.sum(np.log((cnt - 1 + b * backoff_probs) / (self.N - 1 + b))))
            if ll > best_ll:
                best, best_ll = b, ll
        self.b = best

    def probs(self, words: list[str], backoff_probs: np.ndarray) -> np.ndarray:
        cnt = np.array([self.c.get(w, 0) for w in words], dtype=float)
        return (cnt + self.b * backoff_probs) / (self.N + self.b)


def rare_mapping(train: Corpus, min_count: int) -> tuple[str, dict[str, str]]:
    """Series 2 (R5.2): glyphs with >= min_count occurrences in the TRAIN tokens form the alphabet; every other glyph
    maps to RARE. Returns (alphabet, mapping) - the mapping is applied to TRAIN and TEST tokens alike."""
    c = Counter(ch for ln in train.lines for t in ln.tokens if t != UNK for ch in t)
    keep = sorted(g for g, n in c.items() if n >= min_count)
    if not keep:
        raise ValueError("no glyph reaches the frequency threshold")
    return "".join(keep) + RARE, {g: g for g in keep}


def apply_mapping(corpus: Corpus, keep: dict[str, str], name: str | None = None) -> Corpus:
    new = [tuple(t if t == UNK else "".join(ch if ch in keep else RARE for ch in t) for t in ln.tokens)
           for ln in corpus.lines]
    return corpus.with_tokens(new, name or corpus.name)


def run(train: Corpus, test: Corpus, edge: str, n_boot: int = N_BOOT, alphabet: str = ALPHABET,
        group_by: str = "auto", label=lambda c: c) -> dict:
    tr = collect(train, edge, alphabet, group_by)
    te = collect(test, edge, alphabet, group_by)
    if not tr["edge"] or not te["edge"]:
        raise ValueError(f"no edge tokens for H12 ({train.name} / {test.name})")
    base = InteriorModel(tr["int_even"], alphabet)
    m0 = TransformModel(base, edge).fit(tr["int_odd"])
    mtr = TransformModel(base, edge).fit(tr["edge"])
    voc = MemoryModel(tr["edge"], m0.probs(tr["edge"]))
    both = MemoryModel(tr["edge"], mtr.probs(tr["edge"]))

    def scores(words):
        p_m0 = m0.probs(words)
        p_tr = mtr.probs(words)
        return {"M0": np.log2(p_m0), "M_tr": np.log2(p_tr), "M_voc": np.log2(voc.probs(words, p_m0)),
                "M_both": np.log2(both.probs(words, p_tr))}

    lp = scores(te["edge"])
    lp_train = {k: float(v.mean()) for k, v in scores(tr["edge"]).items()}
    diffs = {"both_minus_voc": lp["M_both"] - lp["M_voc"], "tr_minus_voc": lp["M_tr"] - lp["M_voc"],
             "tr_minus_M0": lp["M_tr"] - lp["M0"], "both_minus_tr": lp["M_both"] - lp["M_tr"]}
    groups = np.array(te["group"], dtype=object)
    uniq = np.unique(groups)
    mem = {g: np.flatnonzero(groups == g) for g in uniq}
    rng = rng_for(f"H12|{edge}|{train.name}|{test.name}")
    boots = {k: [] for k in diffs}
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([mem[g] for g in pick])
        for k, d in diffs.items():
            boots[k].append(d[idx].mean())
    primary = np.array(boots["both_minus_voc"])
    return {"edge": edge, "train": train.name, "test": test.name,
            "n_train_edge": len(tr["edge"]), "n_test_edge": len(te["edge"]),
            "n_interior_base": len(tr["int_even"]), "n_interior_theta": len(tr["int_odd"]),
            "LL_test": {k: float(v.mean()) for k, v in lp.items()}, "LL_train": lp_train,
            "dLL": float(diffs["both_minus_voc"].mean()), "dLL_ci": ci(primary),
            "p": (1 + int(np.sum(primary <= 0))) / (1 + len(primary)),
            "secondary": {k: {"mean": float(d.mean()), "ci": ci(np.array(boots[k]))} for k, d in diffs.items()
                          if k != "both_minus_voc"},
            "theta_interior": m0.summary(label), "theta_edge": mtr.summary(label), "b_voc": voc.b, "b_both": both.b,
            "alphabet_size": len(alphabet), "bootstrap_unit": group_by}
