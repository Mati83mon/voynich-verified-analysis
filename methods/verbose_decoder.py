"""Series 8 (R12 §3.3–3.4): verbose-cipher decoder VD.

1. MDL segmentation of TRAIN token types into <= 2 role-tagged morphs (U:t | P:t[:k] + S:t[k:]).
2. Units = role-tagged morphs; unit stream cut into solver "words" of 60 units.
3. Round 0: unit -> letter key maximising  log P_LM + KL penalty  (cel_beta, R12 §3.3 p. 4) by 16 Metropolis annealing
   restarts (grid of starts / beta / temperatures) and 2 parallel-tempering runs; best by cel_{beta=1}.
4. One LM re-segmentation pass of TRAIN types; round 1 = 2 warm-started annealing restarts.
5. TEST: seen types keep their TRAIN segmentation, unseen types take the cheapest MDL option; unknown morph -> the most
   frequent LM letter.
Metrics: token-aligned CER, G on 60-letter chunks (R11 definition), decoding agreement between runs.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from numba import njit

from analysis.stats import rng_for
from calibration import verbose_ciphers as VC
from controls import languages as L
from methods import substitution_solver as S
from methods.charlm import CharLM, g_score, stream_from_words, train_kn

CHUNK_UNITS = 60
CHUNK_G = 60
CHUNK_LM = 90
LEX_WEIGHT = 1.0
MDL_EPOCHS = 15
N_ITER = 1_000_000
N_T0 = 500
GRID = [("rank", 2.0, 0.3)] * 10 + [("greedy", 3.0, 1.0)] * 3 + [("rank", 1.0, 1.0)] * 3
PT_RUNS = 2
PT = {"n_rep": 8, "n_epochs": 1000, "moves": 1000, "t_hi_x": 0.5, "t_ratio": 0.02, "beta": 1.0}
WARM = [(1.0, 0.1)] * 2
BETA_SEL = 1.0
LM_ORDER = {"LAT": 4, "ITA": 4, "DEU": 4, "HEB": 3, "ARA": 4}


def int_seed(label: str) -> int:
    return int(rng_for(label).integers(0, 2 ** 31 - 1))


# ------------------------------------------------------------------------------------------------------------------
# Language models (unspaced)
# ------------------------------------------------------------------------------------------------------------------
def unspaced_lm(lang: str, words, order: int) -> CharLM:
    idx = {c: i + 1 for i, c in enumerate(VC.alphabet(lang))}
    ids = [idx[c] for c in VC.letters_of(lang, words)]
    parts = [ids[i:i + CHUNK_LM] for i in range(0, len(ids), CHUNK_LM)]
    return train_kn(stream_from_words([p for p in parts if p]), len(idx) + 1, order=order)


def scrambled_words(lang: str, words) -> list[str]:
    rng = rng_for(f"R12|SCR|{lang}")
    out = []
    for w in words:
        ch = list(w)
        rng.shuffle(ch)
        out.append("".join(ch))
    return out


@lru_cache(maxsize=None)
def lm_s8(lang: str, scrambled: bool = False) -> CharLM:
    words = list(L.lm_corpus(lang))
    if scrambled:
        words = scrambled_words(lang, words)
    return unspaced_lm(lang, words, LM_ORDER[lang])


# ------------------------------------------------------------------------------------------------------------------
# MDL segmentation
# ------------------------------------------------------------------------------------------------------------------
def _hlog(n: float) -> float:
    return n * math.log(n) if n > 0 else 0.0


def morphs(t: str, s) -> list[tuple[str, str]]:
    return [("U", t)] if s == "U" else [("P", t[:s]), ("S", t[s:])]


class MDLSeg:
    """Type -> 'U' or split index k. Cost (nats) = role cost + sum_r (N_r log N_r - sum_m n_m log n_m)
    + LEX_WEIGHT * (|m| + 1) * ln(A + 1) per distinct morph (A = number of distinct glyphs in TRAIN)."""

    def __init__(self, type_counts: Counter, lex_weight: float = LEX_WEIGHT):
        if not type_counts:
            raise ValueError("no tokens")
        self.c = dict(type_counts)
        self.A = len({ch for t in self.c for ch in t})
        self.cost_char = math.log(self.A + 1)
        self.lw = lex_weight
        self.n = {"U": Counter(), "P": Counter(), "S": Counter()}
        self.N = {"U": 0, "P": 0, "S": 0}
        self.seg: dict[str, object] = {}
        self.history: list[int] = []

    def _add(self, t, s, sign):
        c = self.c[t] * sign
        for r, m in morphs(t, s):
            self.n[r][m] += c
            if self.n[r][m] == 0:
                del self.n[r][m]
            self.N[r] += c

    def _morph_delta(self, r, m, c):
        n0 = self.n[r].get(m, 0)
        N0 = self.N[r]
        d = (_hlog(N0 + c) - _hlog(N0)) - (_hlog(n0 + c) - _hlog(n0))
        if n0 == 0:
            d += self.lw * (len(m) + 1) * self.cost_char
        return d

    def _role_delta(self, nU, nB):
        U0, B0 = self.N["U"], self.N["P"]
        T0 = U0 + B0
        before = _hlog(T0) - _hlog(U0) - _hlog(B0)
        after = _hlog(T0 + nU + nB) - _hlog(U0 + nU) - _hlog(B0 + nB)
        return after - before

    def best(self, t: str):
        """Cheapest option for type t given the other types (t itself must not be counted)."""
        c = self.c.get(t, 1)
        best, bc = "U", self._role_delta(c, 0) + self._morph_delta("U", t, c)
        for k in range(1, len(t)):
            d = self._role_delta(0, c) + self._morph_delta("P", t[:k], c) + self._morph_delta("S", t[k:], c)
            if d < bc - 1e-12:
                best, bc = k, d
        return best

    def total_cost(self) -> float:
        U0, B0 = self.N["U"], self.N["P"]
        cost = _hlog(U0 + B0) - _hlog(U0) - _hlog(B0)
        for r in "UPS":
            cost += _hlog(self.N[r]) - sum(_hlog(v) for v in self.n[r].values())
            cost += self.lw * sum((len(m) + 1) * self.cost_char for m in self.n[r])
        return cost

    def fit(self, seed: int, n_epochs: int = MDL_EPOCHS) -> dict:
        rng = np.random.default_rng(seed)
        types = sorted(self.c)
        for t in types:
            s = "U" if len(t) < 2 else int(rng.integers(1, len(t)))
            self.seg[t] = s
            self._add(t, s, +1)
        for _ in range(n_epochs):
            changed = 0
            for i in rng.permutation(len(types)):
                t = types[i]
                self._add(t, self.seg[t], -1)
                s = self.best(t)
                changed += int(s != self.seg[t])
                self.seg[t] = s
                self._add(t, s, +1)
            self.history.append(changed)
            if changed == 0:
                break
        return dict(self.seg)

    def segment_new(self, t: str):
        if t in self.seg:
            raise ValueError("segment_new is for types unseen in TRAIN")
        return self.best(t)


# ------------------------------------------------------------------------------------------------------------------
# Search kernels
# ------------------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _h(n):
    return n * math.log(n) if n > 0 else 0.0


@njit(cache=True)
def _pterm(n, lp):
    return _h(n) - n * lp


@njit(cache=True)
def anneal_kl(grams, counts, ptr, ug, uc, uw, powv, key0, logp, V, order, n_iter, n_t0, seed, freq, logpu, beta,
              t0_scale):
    """Metropolis annealing (linear cooling from T0 = t0_scale * median |delta| of n_t0 random reassignments)."""
    np.random.seed(seed)
    key = key0.copy()
    U = key.shape[0] - 1
    nl = np.zeros(V)
    for u in range(1, U + 1):
        nl[key[u]] += freq[u]
    ds = np.empty(n_t0)
    for i in range(n_t0):
        u = 1 + np.random.randint(U)
        l = 1 + np.random.randint(V - 1)
        ds[i] = abs(S._delta(ptr, ug, uc, uw, powv, key, u, l, 0, logp, V, order))
    t0 = np.median(ds) * t0_scale
    if t0 <= 0:
        t0 = 1.0
    pen = 0.0
    for l in range(1, V):
        pen += _pterm(nl[l], logpu[l])
    cur = S._total(grams, counts, key, logp, V, order) - beta * pen
    best = cur
    best_key = key.copy()
    for it in range(n_iter):
        T = t0 * (1.0 - it / n_iter)
        u1, l1, u2 = S._propose(U, V, False)
        if l1 < 0:
            a = key[u1]
            b = key[u2]
            if a == b:
                continue
            d = S._delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
            na = nl[a] - freq[u1] + freq[u2]
            nb = nl[b] - freq[u2] + freq[u1]
        else:
            a = key[u1]
            b = l1
            if a == b:
                continue
            d = S._delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
            na = nl[a] - freq[u1]
            nb = nl[b] + freq[u1]
        d += -beta * ((_pterm(na, logpu[a]) - _pterm(nl[a], logpu[a])) + (_pterm(nb, logpu[b]) - _pterm(nl[b], logpu[b])))
        if d >= 0 or (T > 0 and np.random.random() < math.exp(d / T)):
            if l1 < 0:
                key[u1] = b
                key[u2] = a
            else:
                key[u1] = b
            nl[a] = na
            nl[b] = nb
            cur += d
            if cur > best:
                best = cur
                best_key[:] = key
    return best_key, best, t0


@njit(cache=True)
def ptemper(grams, counts, ptr, ug, uc, uw, powv, key0, logp, V, order, n_rep, n_epochs, moves, t_hi_x, t_ratio,
            seed, freq, logpu, beta):
    """Parallel tempering: replica 0 hottest (T_hi = t_hi_x * median |delta|), geometric ladder to t_ratio * T_hi;
    `moves` Metropolis proposals per replica per epoch, then neighbour exchanges. Returns the best key seen."""
    np.random.seed(seed)
    U = key0.shape[0] - 1
    keys = np.empty((n_rep, U + 1), dtype=np.int64)
    nls = np.zeros((n_rep, V))
    cur = np.zeros(n_rep)
    for r in range(n_rep):
        keys[r] = key0
        for u in range(1, U + 1):
            nls[r, key0[u]] += freq[u]
    pen0 = 0.0
    for l in range(1, V):
        pen0 += _pterm(nls[0, l], logpu[l])
    base = S._total(grams, counts, key0, logp, V, order) - beta * pen0
    for r in range(n_rep):
        cur[r] = base
    ds = np.empty(500)
    for i in range(500):
        u = 1 + np.random.randint(U)
        l = 1 + np.random.randint(V - 1)
        ds[i] = abs(S._delta(ptr, ug, uc, uw, powv, key0, u, l, 0, logp, V, order))
    t_hi = np.median(ds) * t_hi_x
    if t_hi <= 0:
        t_hi = 1.0
    temps = np.empty(n_rep)
    for r in range(n_rep):
        temps[r] = t_hi * (t_ratio ** (r / max(1, n_rep - 1)))
    best = cur[0]
    best_key = key0.copy()
    n_swaps = 0
    for ep in range(n_epochs):
        for r in range(n_rep):
            T = temps[r]
            key = keys[r]
            for it in range(moves):
                u1, l1, u2 = S._propose(U, V, False)
                if l1 < 0:
                    a = key[u1]
                    b = key[u2]
                    if a == b:
                        continue
                    d = S._delta(ptr, ug, uc, uw, powv, key, u1, 0, u2, logp, V, order)
                    na = nls[r, a] - freq[u1] + freq[u2]
                    nb = nls[r, b] - freq[u2] + freq[u1]
                else:
                    a = key[u1]
                    b = l1
                    if a == b:
                        continue
                    d = S._delta(ptr, ug, uc, uw, powv, key, u1, l1, 0, logp, V, order)
                    na = nls[r, a] - freq[u1]
                    nb = nls[r, b] + freq[u1]
                d += -beta * ((_pterm(na, logpu[a]) - _pterm(nls[r, a], logpu[a])) +
                              (_pterm(nb, logpu[b]) - _pterm(nls[r, b], logpu[b])))
                if d >= 0 or np.random.random() < math.exp(d / T):
                    if l1 < 0:
                        key[u1] = b
                        key[u2] = a
                    else:
                        key[u1] = b
                    nls[r, a] = na
                    nls[r, b] = nb
                    cur[r] += d
                    if cur[r] > best:
                        best = cur[r]
                        best_key[:] = key
        for r in range(n_rep - 1):
            i = r + 1
            j = r
            x = (cur[j] - cur[i]) * (1.0 / temps[i] - 1.0 / temps[j])
            if x >= 0 or np.random.random() < math.exp(x):
                tmp = keys[i].copy()
                keys[i] = keys[j]
                keys[j] = tmp
                tn = nls[i].copy()
                nls[i] = nls[j]
                nls[j] = tn
                tc = cur[i]
                cur[i] = cur[j]
                cur[j] = tc
                n_swaps += 1
    return best_key, best, t_hi, n_swaps


# ------------------------------------------------------------------------------------------------------------------
def objective(prob: S.Problem, key: np.ndarray, lm: CharLM, beta: float) -> float:
    lp = S._total(prob.grams, prob.counts, key, lm.flat(), lm.V, lm.order)
    nl = np.zeros(lm.V)
    for u in range(1, prob.U + 1):
        nl[key[u]] += prob.unit_freq[u]
    pen = sum(_hlog(nl[l]) - nl[l] * lm.log_uni[l] for l in range(1, lm.V) if nl[l] > 0)
    return float(lp - beta * pen)


def greedy_freq_key(prob: S.Problem, lm: CharLM) -> np.ndarray:
    p = np.exp(lm.log_uni[1:])
    p = p / p.sum()
    deficit = p * prob.unit_freq[1:].sum()
    key = np.zeros(prob.U + 1, dtype=np.int64)
    for i in range(1, prob.U + 1):
        l = int(np.argmax(deficit))
        key[i] = l + 1
        deficit[l] -= prob.unit_freq[i]
    return key


def chunked(per_token_units: list[list[str]]) -> list[list[str]]:
    flat = [u for us in per_token_units for u in us]
    return [flat[i:i + CHUNK_UNITS] for i in range(0, len(flat), CHUNK_UNITS)]


def _solver_args(prob, lm):
    uw, powv = S.owner_weights(prob, lm.V, lm.order)
    return uw, powv, lm.flat(), lm.log_uni.astype(np.float64)


def solve_round0(per_token_units, lm: CharLM, label: str) -> tuple[dict, list[dict]]:
    prob = S.build_problem(chunked(per_token_units), lm.order)
    uw, powv, flat, logpu = _solver_args(prob, lm)
    best, log = None, []
    for r, (how, beta, c) in enumerate(GRID, start=1):
        key0 = S.initial_key(prob, lm) if how == "rank" else greedy_freq_key(prob, lm)
        k, _, t0 = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                             key0, flat, lm.V, lm.order, N_ITER, N_T0, int_seed(f"{label}|r0|{r}"), prob.unit_freq,
                             logpu, beta, c)
        sc = objective(prob, k, lm, BETA_SEL)
        log.append({"kind": "SA", "start": how, "beta": beta, "c": c, "T0": float(t0), "objective": sc})
        if best is None or sc > best[1]:
            best = (k, sc)
    for r in range(1, PT_RUNS + 1):
        k, _, th, nsw = ptemper(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                                S.initial_key(prob, lm), flat, lm.V, lm.order, PT["n_rep"], PT["n_epochs"],
                                PT["moves"], PT["t_hi_x"], PT["t_ratio"], int_seed(f"{label}|pt|{r}"),
                                prob.unit_freq, logpu, PT["beta"])
        sc = objective(prob, k, lm, BETA_SEL)
        log.append({"kind": "PT", "T_hi": float(th), "swaps": int(nsw), "objective": sc})
        if sc > best[1]:
            best = (k, sc)
    return {u: int(best[0][i + 1]) for i, u in enumerate(prob.units)}, log


def solve_round1(per_token_units, lm: CharLM, init: dict, label: str) -> tuple[dict, list[dict]]:
    prob = S.build_problem(chunked(per_token_units), lm.order)
    uw, powv, flat, logpu = _solver_args(prob, lm)
    key0 = S.initial_key(prob, lm)
    for i, u in enumerate(prob.units):
        if u in init:
            key0[i + 1] = init[u]
    best, log = None, []
    for r, (beta, c) in enumerate(WARM, start=1):
        k, _, t0 = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                             key0, flat, lm.V, lm.order, N_ITER, N_T0, int_seed(f"{label}|r1|{r}"), prob.unit_freq,
                             logpu, beta, c)
        sc = objective(prob, k, lm, BETA_SEL)
        log.append({"kind": "SA-warm", "beta": beta, "c": c, "T0": float(t0), "objective": sc})
        if best is None or sc > best[1]:
            best = (k, sc)
    return {u: int(best[0][i + 1]) for i, u in enumerate(prob.units)}, log


def resegment(tokens: list[str], seg: dict, key: dict, lm: CharLM, fallback: int) -> int:
    """R12 §3.3 p. 5: one coordinate-ascent pass over TRAIN types."""
    V, order = lm.V, lm.order
    lp = lm.logp.reshape(-1)
    occ: dict[str, list[int]] = {}
    for i, t in enumerate(tokens):
        occ.setdefault(t, []).append(i)
    dec = [[key.get(f"{r}:{x}", fallback) for r, x in morphs(t, seg[t])] for t in tokens]
    changed = 0
    for t in sorted(occ):
        idxs = occ[t]
        opts = []
        if f"U:{t}" in key:
            opts.append("U")
        for k in range(1, len(t)):
            if f"P:{t[:k]}" in key and f"S:{t[k:]}" in key:
                opts.append(k)
        if seg[t] not in opts:
            opts.append(seg[t])
        if len(opts) == 1:
            continue
        best, bs = None, -math.inf
        for o in opts:
            lt = [key.get(f"{r}:{x}", fallback) for r, x in morphs(t, o)]
            sc = 0.0
            for i in idxs:
                left = []
                j = i - 1
                while len(left) < order - 1 and j >= 0:
                    left = dec[j] + left
                    j -= 1
                left = ([0] * (order - 1) + left)[-(order - 1):]
                right = []
                j = i + 1
                while len(right) < order - 1 and j < len(dec):
                    right = right + dec[j]
                    j += 1
                seq = left + lt + right[:order - 1]
                for p in range(order - 1, len(seq)):
                    idx = 0
                    for q in range(p - order + 1, p + 1):
                        idx = idx * V + seq[q]
                    sc += lp[idx]
            if sc > bs:
                best, bs = o, sc
        if best != seg[t]:
            changed += 1
            seg[t] = best
            for i in idxs:
                dec[i] = [key.get(f"{r}:{x}", fallback) for r, x in morphs(t, best)]
    return changed


# ------------------------------------------------------------------------------------------------------------------
@dataclass
class VDResult:
    dec_train: list[list[int]]
    dec_test: list[list[int]]
    key: dict
    seg: dict
    G_test: float
    G_train: float
    log: dict = field(default_factory=dict)
    segf: object = None          # Segmenter (TRAIN segmentation + MDL lexicon state), not serialised


class Segmenter:
    def __init__(self, mdl: MDLSeg, seg: dict):
        self.mdl = mdl
        self.seg = seg
        self.cache: dict[str, object] = {}

    def __call__(self, t: str):
        if t in self.seg:
            return self.seg[t]
        if t not in self.cache:
            self.cache[t] = self.mdl.segment_new(t)
        return self.cache[t]


def units_of(tokens: list[str], segf) -> list[list[str]]:
    return [[f"{r}:{x}" for r, x in morphs(t, segf(t))] for t in tokens]


def decode(per_token_units, key: dict, fallback: int) -> list[list[int]]:
    return [[key.get(u, fallback) for u in us] for us in per_token_units]


def g_tokens(lm: CharLM, dec: list[list[int]]) -> float:
    flat = [x for d in dec for x in d]
    if not flat:
        raise ValueError("empty decoding")
    return g_score(lm, S.to_stream([flat[i:i + CHUNK_G] for i in range(0, len(flat), CHUNK_G)]))


def run_vd(train: list[str], test: list[str], lm: CharLM, label: str) -> VDResult:
    if not train or not test:
        raise ValueError("empty input")
    mdl = MDLSeg(Counter(train))
    seg = mdl.fit(int_seed(f"{label}|mdl"))
    mdl_info = {"A": mdl.A, "epochs": mdl.history, "lexicon": {r: len(mdl.n[r]) for r in "UPS"},
                "cost": mdl.total_cost(), "split_share_types": sum(1 for s in seg.values() if s != "U") / len(seg)}
    fb = S.most_frequent_letter(lm)
    key0, log0 = solve_round0(units_of(train, lambda t: seg[t]), lm, label)
    n_reseg = resegment(train, seg, key0, lm, fb)
    key1, log1 = solve_round1(units_of(train, lambda t: seg[t]), lm, key0, label)
    segf = Segmenter(mdl, seg)
    dec_tr = decode(units_of(train, segf), key1, fb)
    dec_te = decode(units_of(test, segf), key1, fb)
    unseen = sum(1 for t in test if t not in seg) / len(test)
    return VDResult(dec_tr, dec_te, key1, seg, g_tokens(lm, dec_te), g_tokens(lm, dec_tr),
                    {"mdl": mdl_info, "round0": log0, "resegmented_types": n_reseg, "round1": log1,
                     "test_unseen_token_share": unseen, "fallback_letter": fb}, segf)


# ------------------------------------------------------------------------------------------------------------------
def lev(a, b) -> int:
    if a == b:
        return 0
    m, n = len(a), len(b)
    d = list(range(n + 1))
    for i in range(1, m + 1):
        prev, d[0] = d[0], i
        for j in range(1, n + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev, d[j] = d[j], cur
    return d[n]


def cer(dec: list[list[int]], truth: list[list[int]]) -> float:
    if len(dec) != len(truth):
        raise ValueError("token counts differ")
    return sum(lev(a, b) for a, b in zip(dec, truth)) / sum(len(b) for b in truth)


def agreement(d1: list[list[int]], d2: list[list[int]]) -> float:
    if len(d1) != len(d2):
        raise ValueError("token counts differ")
    num = sum(lev(a, b) for a, b in zip(d1, d2))
    den = sum(max(len(a), len(b)) for a, b in zip(d1, d2))
    return 1.0 - num / den


def permuted_key(key: dict, rng: np.random.Generator) -> dict:
    """V5(ii): permutation of the letters assigned to units, separately within roles U, P, S."""
    out = {}
    for role in "UPS":
        units = sorted(u for u in key if u.startswith(role + ":"))
        imgs = [key[u] for u in units]
        perm = rng.permutation(len(imgs))
        for u, j in zip(units, perm):
            out[u] = imgs[int(j)]
    return out
