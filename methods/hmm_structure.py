"""Part B (R11 §3): class HMM over tokens, without any target language.

Hidden class z_t per token; emission P(w | z) = class-specific character-bigram model with BOS/EOS (additive smoothing
beta); transitions depend on the variant:

    M0     K = 1 (no classes)
    B0     pi at paragraph start, one matrix A for every transition (line breaks ignored)
    B1     pi_P, A_F, A_M, A_L  (transition INTO a token at line position F / M / L)
    B1ind  P(z | position) with no dependence on the previous class (rows of every matrix tied)
    B2s    B1 parameters per section group, shared emissions
    B2h    B1 parameters per hand group, shared emissions

Sequence = paragraph. UNK tokens are missing observations (emission 1 for every class, not counted in N).
EM with MAP pseudo-counts (0.5 per transition/initial cell, beta = 0.1 per emission cell). Types and characters are
indexed by first occurrence, so a monoalphabetic relabelling of the corpus gives bit-identical arithmetic.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
from numba import njit

from analysis.corpus import UNK, Corpus

POS_P, POS_F, POS_M, POS_L = 0, 1, 2, 3
POS_NAMES = ("P", "F", "M", "L")
VARIANTS = ("M0", "B0", "B1", "B1ind", "B2s", "B2h")
PSEUDO_TRANS = 0.5
BETA_EMIT = 0.1
MAX_ITER = 300
REL_TOL = 1e-6
LN2 = math.log(2.0)


# ------------------------------------------------------------------------------------------------------------------
# data
# ------------------------------------------------------------------------------------------------------------------
@dataclass
class SeqData:
    """Flat token stream of one corpus part, cut into sequences (paragraphs)."""
    words: list[str]                 # token strings (UNK kept)
    pos: np.ndarray                  # int8 position class per token
    group: np.ndarray                # int16 group index per token (section/hand); 0 when unused
    seq_start: np.ndarray            # int64 offsets
    seq_end: np.ndarray
    seq_unit: np.ndarray             # bootstrap unit label per sequence (page, or paragraph for single-document corpora)
    group_names: list[str] = field(default_factory=list)

    @property
    def n(self) -> int:
        return len(self.words)

    def n_obs(self) -> int:
        return sum(1 for w in self.words if w != UNK)


def corpus_to_seqs(corpus: Corpus, group_of=None, group_names: list[str] | None = None,
                   unit: str = "page") -> SeqData:
    """Paragraph sequences with line-position classes. group_of(line) -> group name (must be in group_names)."""
    if unit not in ("page", "paragraph"):
        raise ValueError(unit)
    gidx = {g: i for i, g in enumerate(group_names or ["-"])}
    words: list[str] = []
    pos: list[int] = []
    grp: list[int] = []
    starts: list[int] = []
    ends: list[int] = []
    units: list[str] = []
    cur_key = None
    first_line = True
    for ln in corpus.lines:
        if not ln.tokens:
            continue
        key = (ln.doc, ln.para_id)
        if key != cur_key:
            if cur_key is not None:
                ends.append(len(words))
            starts.append(len(words))
            units.append(ln.doc if unit == "page" else f"{ln.doc}|{ln.para_id}")
            cur_key = key
            first_line = True
        g = 0
        if group_of is not None:
            name = group_of(ln)
            if name not in gidx:
                raise KeyError(f"group {name!r} not in {list(gidx)}")
            g = gidx[name]
        n = len(ln.tokens)
        for j, t in enumerate(ln.tokens):
            if j == 0:
                p = POS_P if first_line else POS_F
            elif j == n - 1:
                p = POS_L
            else:
                p = POS_M
            words.append(t)
            pos.append(p)
            grp.append(g)
        first_line = False
    if cur_key is None:
        raise ValueError(f"corpus {corpus.name} has no tokens")
    ends.append(len(words))
    return SeqData(words, np.array(pos, dtype=np.int8), np.array(grp, dtype=np.int16),
                   np.array(starts, dtype=np.int64), np.array(ends, dtype=np.int64), np.array(units, dtype=object),
                   list(group_names or ["-"]))


class Vocab:
    """Characters (from TRAIN, first-occurrence order) + OOV; word types indexed on demand in first-occurrence order."""

    def __init__(self, train_words: list[str]):
        chars: dict[str, int] = {}
        for w in train_words:
            if w == UNK:
                continue
            for ch in w:
                if ch not in chars:
                    chars[ch] = len(chars)
        if not chars:
            raise ValueError("no characters in TRAIN")
        self.chars = chars
        self.oov = len(chars)          # OOV character index
        self.n_in = len(chars) + 2     # BOS row + chars + OOV  -> rows: 0 = BOS, 1..C = chars, C+1 = OOV
        self.n_out = len(chars) + 2    # chars + OOV + EOS     -> cols: 0..C-1 chars, C = OOV, C+1 = EOS
        self.types: dict[str, int] = {}
        self.rows: list[np.ndarray] = []

    def _cells(self, w: str) -> np.ndarray:
        c = len(self.chars)
        prev = 0
        cells = []
        for ch in w:
            j = self.chars.get(ch, c)
            cells.append(prev * self.n_out + j)
            prev = j + 1
        cells.append(prev * self.n_out + (c + 1))
        return np.array(cells, dtype=np.int64)

    def type_ids(self, words: list[str]) -> np.ndarray:
        out = np.empty(len(words), dtype=np.int64)
        for i, w in enumerate(words):
            if w == UNK:
                out[i] = -1
                continue
            t = self.types.get(w)
            if t is None:
                t = len(self.types)
                self.types[w] = t
                self.rows.append(self._cells(w))
            out[i] = t
        return out

    def bigram_matrix(self) -> sp.csr_matrix:
        n_cells = self.n_in * self.n_out
        indptr = [0]
        idx: list[int] = []
        for r in self.rows:
            idx.extend(r.tolist())
            indptr.append(len(idx))
        data = np.ones(len(idx), dtype=np.float64)
        m = sp.csr_matrix((data, np.array(idx, dtype=np.int64), np.array(indptr, dtype=np.int64)),
                          shape=(len(self.rows), n_cells))
        m.sum_duplicates()
        return m


# ------------------------------------------------------------------------------------------------------------------
# structure of a variant
# ------------------------------------------------------------------------------------------------------------------
def structure(variant: str, seq: SeqData) -> tuple[np.ndarray, np.ndarray, int, int, bool]:
    """Per-token init id (for sequence-initial tokens) and matrix id (for the rest); counts; tied-rows flag."""
    n = seq.n
    init_id = np.zeros(n, dtype=np.int64)
    mat_id = np.zeros(n, dtype=np.int64)
    pos = seq.pos.astype(np.int64)
    g = seq.group.astype(np.int64)
    if variant in ("M0", "B0"):
        return init_id, mat_id, 1, 1, False
    if variant in ("B1", "B1ind"):
        mat_id = np.maximum(pos - 1, 0)
        return init_id, mat_id, 1, 3, variant == "B1ind"
    if variant in ("B2s", "B2h"):
        n_groups = len(seq.group_names)
        init_id = g.copy()
        mat_id = g * 3 + np.maximum(pos - 1, 0)
        return init_id, mat_id, n_groups, 3 * n_groups, False
    raise ValueError(variant)


# ------------------------------------------------------------------------------------------------------------------
# numba kernels
# ------------------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _forward_backward(seq_start, seq_end, init_id, mat_id, pi, A, E, want_post):
    n, k = E.shape
    alpha = np.empty((n, k))
    scale = np.empty(n)
    ll_seq = np.zeros(seq_start.shape[0])
    gamma = np.zeros((n, k)) if want_post else np.zeros((1, k))
    xi = np.zeros((A.shape[0], k, k)) if want_post else np.zeros((1, k, k))
    init_cnt = np.zeros((pi.shape[0], k)) if want_post else np.zeros((1, k))
    beta = np.empty((n, k)) if want_post else np.empty((1, k))
    for s in range(seq_start.shape[0]):
        a0 = seq_start[s]
        a1 = seq_end[s]
        # forward
        tot = 0.0
        ii = init_id[a0]
        for z in range(k):
            alpha[a0, z] = pi[ii, z] * E[a0, z]
            tot += alpha[a0, z]
        scale[a0] = tot
        for z in range(k):
            alpha[a0, z] /= tot
        llv = math.log(tot)
        for t in range(a0 + 1, a1):
            m = mat_id[t]
            tot = 0.0
            for z in range(k):
                acc = 0.0
                for y in range(k):
                    acc += alpha[t - 1, y] * A[m, y, z]
                v = acc * E[t, z]
                alpha[t, z] = v
                tot += v
            scale[t] = tot
            for z in range(k):
                alpha[t, z] /= tot
            llv += math.log(tot)
        ll_seq[s] = llv
        if not want_post:
            continue
        # backward
        for z in range(k):
            beta[a1 - 1, z] = 1.0
        for t in range(a1 - 2, a0 - 1, -1):
            m = mat_id[t + 1]
            for y in range(k):
                acc = 0.0
                for z in range(k):
                    acc += A[m, y, z] * E[t + 1, z] * beta[t + 1, z]
                beta[t, y] = acc / scale[t + 1]
        for t in range(a0, a1):
            tot = 0.0
            for z in range(k):
                gamma[t, z] = alpha[t, z] * beta[t, z]
                tot += gamma[t, z]
            for z in range(k):
                gamma[t, z] /= tot
        for z in range(k):
            init_cnt[ii, z] += gamma[a0, z]
        for t in range(a0 + 1, a1):
            m = mat_id[t]
            c = scale[t]
            for y in range(k):
                ay = alpha[t - 1, y]
                for z in range(k):
                    xi[m, y, z] += ay * A[m, y, z] * E[t, z] * beta[t, z] / c
    return ll_seq, gamma, xi, init_cnt


# ------------------------------------------------------------------------------------------------------------------
# model
# ------------------------------------------------------------------------------------------------------------------
@dataclass
class Params:
    pi: np.ndarray        # (n_init, K)
    A: np.ndarray         # (n_mat, K, K)
    logB: np.ndarray      # (K, n_in * n_out) log P(next | prev, class)
    variant: str
    K: int


class ClassHMM:
    def __init__(self, variant: str, K: int, vocab: Vocab):
        if variant not in VARIANTS:
            raise ValueError(variant)
        if variant == "M0" and K != 1:
            raise ValueError("M0 has K = 1")
        if K < 1:
            raise ValueError(K)
        self.variant = variant
        self.K = K
        self.vocab = vocab
        self.params: Params | None = None
        self.n_iter = 0
        self.trace: list[float] = []

    # ---- emissions ----------------------------------------------------------------------------------------------
    def _type_loglik(self, logB: np.ndarray, bigram: sp.csr_matrix) -> np.ndarray:
        return np.asarray(bigram @ logB.T)            # (n_types, K)

    def _emissions(self, type_ids: np.ndarray, logB: np.ndarray, bigram: sp.csr_matrix) -> tuple[np.ndarray, float]:
        tl = self._type_loglik(logB, bigram)
        out = np.ones((len(type_ids), self.K))
        obs = type_ids >= 0
        rows = tl[type_ids[obs]]
        mx = rows.max(axis=1, keepdims=True)
        out[obs] = np.exp(rows - mx)
        return out, float(mx.sum())

    def _mstep_emis(self, gamma_type: np.ndarray, bigram: sp.csr_matrix) -> np.ndarray:
        cnt = np.asarray((bigram.T @ gamma_type).T)   # (K, cells)
        v = self.vocab
        cnt = cnt.reshape(self.K, v.n_in, v.n_out) + BETA_EMIT
        logB = np.log(cnt / cnt.sum(axis=2, keepdims=True))
        return logB.reshape(self.K, -1)

    # ---- transitions --------------------------------------------------------------------------------------------
    def _mstep_trans(self, xi: np.ndarray, init_cnt: np.ndarray, tied: bool) -> tuple[np.ndarray, np.ndarray]:
        pi = init_cnt + PSEUDO_TRANS
        pi = pi / pi.sum(axis=1, keepdims=True)
        if tied:
            col = xi.sum(axis=1) + PSEUDO_TRANS       # (n_mat, K): expected class counts at tokens using matrix m
            row = col / col.sum(axis=1, keepdims=True)
            A = np.repeat(row[:, None, :], self.K, axis=1)
        else:
            A = xi + PSEUDO_TRANS
            A = A / A.sum(axis=2, keepdims=True)
        return pi, A

    def _log_prior(self, p: Params, tied: bool) -> float:
        lp = PSEUDO_TRANS * float(np.log(p.pi).sum()) + BETA_EMIT * float(p.logB.sum())
        if tied:
            lp += PSEUDO_TRANS * float(np.log(p.A[:, 0, :]).sum())
        else:
            lp += PSEUDO_TRANS * float(np.log(p.A).sum())
        return lp

    # ---- fit ------------------------------------------------------------------------------------------------------
    def _prepare(self, seq: SeqData):
        type_ids = self.vocab.type_ids(seq.words)
        bigram = self.vocab.bigram_matrix()
        init_id, mat_id, n_init, n_mat, tied = structure(self.variant, seq)
        return type_ids, bigram, init_id, mat_id, n_init, n_mat, tied

    def _gamma_type(self, gamma: np.ndarray, type_ids: np.ndarray, n_types: int) -> np.ndarray:
        obs = type_ids >= 0
        gt = np.zeros((n_types, self.K))
        np.add.at(gt, type_ids[obs], gamma[obs])
        return gt

    def init_random(self, seq: SeqData, rng: np.random.Generator) -> Params:
        type_ids, bigram, init_id, mat_id, n_init, n_mat, tied = self._prepare(seq)
        gamma = rng.dirichlet(np.ones(self.K), size=seq.n)
        xi = np.zeros((n_mat, self.K, self.K))
        init_cnt = np.zeros((n_init, self.K))
        for s0, s1 in zip(seq.seq_start, seq.seq_end):
            init_cnt[init_id[s0]] += gamma[s0]
            for t in range(s0 + 1, s1):
                xi[mat_id[t]] += np.outer(gamma[t - 1], gamma[t])
        pi, A = self._mstep_trans(xi, init_cnt, tied)
        logB = self._mstep_emis(self._gamma_type(gamma, type_ids, bigram.shape[0]), bigram)
        return Params(pi, A, logB, self.variant, self.K)

    def fit(self, seq: SeqData, init: Params, max_iter: int = MAX_ITER, tol: float = REL_TOL) -> float:
        type_ids, bigram, init_id, mat_id, n_init, n_mat, tied = self._prepare(seq)
        if init.pi.shape != (n_init, self.K) or init.A.shape != (n_mat, self.K, self.K):
            raise ValueError("initial parameters do not match the variant structure")
        if init.logB.shape[1] != self.vocab.n_in * self.vocab.n_out:
            raise ValueError("initial emission table does not match the vocabulary")
        p = Params(init.pi.copy(), init.A.copy(), init.logB.copy(), self.variant, self.K)
        prev = -np.inf
        self.trace = []
        for it in range(max_iter):
            E, off = self._emissions(type_ids, p.logB, bigram)
            ll_seq, gamma, xi, init_cnt = _forward_backward(seq.seq_start, seq.seq_end, init_id, mat_id, p.pi, p.A,
                                                            E, True)
            obj = float(ll_seq.sum()) + off + self._log_prior(p, tied)
            self.trace.append(obj)
            if it > 0 and obj < prev - 1e-6 * abs(prev):
                raise RuntimeError(f"EM objective decreased: {prev} -> {obj} (variant {self.variant})")
            if it > 0 and (obj - prev) <= tol * abs(prev):
                break
            prev = obj
            pi, A = self._mstep_trans(xi, init_cnt, tied)
            logB = self._mstep_emis(self._gamma_type(gamma, type_ids, bigram.shape[0]), bigram)
            p = Params(pi, A, logB, self.variant, self.K)
        self.n_iter = len(self.trace)
        self.params = p
        return self.trace[-1]

    # ---- evaluation ---------------------------------------------------------------------------------------------
    def seq_loglik(self, seq: SeqData, params: Params | None = None) -> np.ndarray:
        """Natural-log likelihood of every sequence (emission offsets included)."""
        p = params or self.params
        if p is None:
            raise RuntimeError("model not fitted")
        type_ids, bigram, init_id, mat_id, _n_init, _n_mat, _tied = self._prepare(seq)
        tl = self._type_loglik(p.logB, bigram)
        E = np.ones((seq.n, self.K))
        offs = np.zeros(seq.n)
        obs = type_ids >= 0
        rows = tl[type_ids[obs]]
        mx = rows.max(axis=1)
        E[obs] = np.exp(rows - mx[:, None])
        offs[obs] = mx
        ll_seq, _g, _x, _i = _forward_backward(seq.seq_start, seq.seq_end, init_id, mat_id, p.pi, p.A, E, False)
        csum = np.concatenate([[0.0], np.cumsum(offs)])
        return ll_seq + (csum[seq.seq_end] - csum[seq.seq_start])

    def posteriors(self, seq: SeqData) -> np.ndarray:
        p = self.params
        if p is None:
            raise RuntimeError("model not fitted")
        type_ids, bigram, init_id, mat_id, _n_init, _n_mat, _tied = self._prepare(seq)
        E, _off = self._emissions(type_ids, p.logB, bigram)
        _ll, gamma, _x, _i = _forward_backward(seq.seq_start, seq.seq_end, init_id, mat_id, p.pi, p.A, E, True)
        return gamma

    def type_classes(self, seq: SeqData, min_count: int = 5) -> dict[str, int]:
        """argmax_z P(z) P(w|z) for types with frequency >= min_count in seq; P(z) = mean posterior occupancy."""
        gamma = self.posteriors(seq)
        type_ids = self.vocab.type_ids(seq.words)
        obs = type_ids >= 0
        prior = gamma[obs].mean(axis=0)
        bigram = self.vocab.bigram_matrix()
        tl = self._type_loglik(self.params.logB, bigram)
        counts = np.bincount(type_ids[obs], minlength=len(self.vocab.types))
        inv = {i: w for w, i in self.vocab.types.items()}
        out = {}
        score = tl + np.log(prior)[None, :]
        for t in np.flatnonzero(counts >= min_count):
            out[inv[int(t)]] = int(np.argmax(score[t]))
        return out


# ------------------------------------------------------------------------------------------------------------------
# derived initialisations (R11 §B.1: one initialisation from the best B1)
# ------------------------------------------------------------------------------------------------------------------
def init_from_b1(variant: str, b1: ClassHMM, seq: SeqData) -> Params:
    p = b1.params
    if p is None or b1.variant != "B1":
        raise ValueError("needs a fitted B1")
    K = b1.K
    if variant == "B1":
        return Params(p.pi.copy(), p.A.copy(), p.logB.copy(), "B1", K)
    if variant == "B0":
        _i, mat_id, _ni, _nm, _t = structure("B1", seq)
        first = np.zeros(seq.n, dtype=bool)
        first[seq.seq_start] = True
        w = np.array([np.sum((mat_id == m) & ~first) for m in range(3)], dtype=float)
        A = np.tensordot(w / w.sum(), p.A, axes=1)[None]
        return Params(p.pi.copy(), A, p.logB.copy(), "B0", K)
    if variant == "B1ind":
        gamma = b1.posteriors(seq)
        _i, mat_id, _ni, _nm, _t = structure("B1", seq)
        first = np.zeros(seq.n, dtype=bool)
        first[seq.seq_start] = True
        rows = []
        for m in range(3):
            sel = (mat_id == m) & ~first
            r = gamma[sel].sum(axis=0) + PSEUDO_TRANS
            rows.append(r / r.sum())
        A = np.repeat(np.array(rows)[:, None, :], K, axis=1)
        return Params(p.pi.copy(), A, p.logB.copy(), "B1ind", K)
    if variant in ("B2s", "B2h"):
        g = len(seq.group_names)
        pi = np.repeat(p.pi, g, axis=0)
        A = np.concatenate([p.A] * g, axis=0)
        return Params(pi, A, p.logB.copy(), variant, K)
    raise ValueError(variant)


def bits_per_token(ll_total: float, n_obs: int) -> float:
    if n_obs <= 0:
        raise ValueError("no observed tokens")
    return -ll_total / LN2 / n_obs


def fit_best(variant: str, K: int, train: SeqData, vocab: Vocab, rng_seeds: list[np.random.Generator],
             extra_inits: list[Params] = ()) -> tuple[ClassHMM, list[dict]]:
    """Fit from every random seed and every extra initialisation; return the best model by TRAIN objective."""
    runs = []
    best = None
    best_obj = -np.inf
    inits = [("random", i) for i in range(len(rng_seeds))] + [("derived", i) for i in range(len(extra_inits))]
    for kind, i in inits:
        m = ClassHMM(variant, K, vocab)
        init = m.init_random(train, rng_seeds[i]) if kind == "random" else extra_inits[i]
        obj = m.fit(train, init)
        runs.append({"init": f"{kind}{i}", "objective": obj, "n_iter": m.n_iter})
        if obj > best_obj:
            best_obj = obj
            best = m
    return best, runs
