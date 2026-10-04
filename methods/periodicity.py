"""Series 9, plan 1 (R13 §B): column index of coincidence for polyalphabetic periodicity.

Stream: tokens of the paragraph text without separators, UNK tokens removed. Variant C counts the position of every
symbol inside its paragraph, variant W inside its line. For a period p the symbols are split into columns
(position mod p); IC_col(p) = sum_c (n_c / N) IC(column c), IC(x) = sum_g f_g (f_g - 1) / (n (n - 1));
R(p) = IC_col(p) / IC_col(1); D = max_{p=2..30} R(p).
Null: words shuffled inside every line (variant W: first and last token of the line kept in place), 200 replicates,
p = (1 + #{D_null >= D}) / 201.
Calibration ciphers (R13 §B.2) act on letters and keep the word and line structure of the relined plaintext.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for
from methods.generators import eva_units

P_MAX = 30
N_NULL = 200
VARIANTS = ("C", "W")
UNITS = ("U1", "U2")
ALPHA_DETECT = 0.01


def units_of(token: str, units: str) -> list[str]:
    if units == "U1":
        return list(token)
    if units == "U2":
        return eva_units(token)
    raise ValueError(units)


@dataclass
class PStream:
    sym: np.ndarray          # unit id per symbol
    tok_of_sym: np.ndarray   # token index per symbol
    off: np.ndarray          # offset of the symbol inside its token
    tok_len: np.ndarray      # units per token
    tok_line: np.ndarray     # line index per token (non-decreasing)
    line_para: np.ndarray    # paragraph index per line (non-decreasing)
    line_first: np.ndarray   # first token index per line
    line_last: np.ndarray    # last token index per line
    A: int                   # number of distinct units
    n_tokens: int
    types: Counter           # word types (for the descriptive statistics)


def build_stream(paragraphs: list[list[list[str]]], units: str) -> PStream:
    """paragraphs -> lines -> tokens (UNK and empty lines dropped)."""
    vocab: dict[str, int] = {}
    sym, tok_of, off, tok_len, tok_line, line_para, first, last = [], [], [], [], [], [], [], []
    types = Counter()
    t_idx = l_idx = 0
    for p_idx, para in enumerate(paragraphs):
        for line in para:
            toks = [t for t in line if t != UNK and t]
            if not toks:
                continue
            first.append(t_idx)
            for t in toks:
                us = units_of(t, units)
                for k, u in enumerate(us):
                    sym.append(vocab.setdefault(u, len(vocab)))
                    tok_of.append(t_idx)
                    off.append(k)
                tok_len.append(len(us))
                tok_line.append(l_idx)
                types[t] += 1
                t_idx += 1
            last.append(t_idx - 1)
            line_para.append(p_idx)
            l_idx += 1
    if not sym:
        raise ValueError("empty stream")
    return PStream(np.array(sym, dtype=np.int64), np.array(tok_of, dtype=np.int64), np.array(off, dtype=np.int64),
                   np.array(tok_len, dtype=np.int64), np.array(tok_line, dtype=np.int64),
                   np.array(line_para, dtype=np.int64), np.array(first, dtype=np.int64),
                   np.array(last, dtype=np.int64), len(vocab), t_idx, types)


def corpus_paragraphs(corpus: Corpus) -> list[list[list[str]]]:
    """Lines of a corpus grouped by paragraph in reading order (a new paragraph at every para_id change)."""
    out: list[list[list[str]]] = []
    cur = None
    for ln in corpus.lines:
        key = (ln.doc, ln.para_id)
        if key != cur or ln.para_start:
            out.append([])
            cur = key
        out[-1].append(list(ln.tokens))
    return out


def _starts(tok_len: np.ndarray, order: np.ndarray) -> np.ndarray:
    st = np.empty(len(tok_len), dtype=np.int64)
    ln = tok_len[order]
    st[order] = np.concatenate([[0], np.cumsum(ln)[:-1]])
    return st


def positions(ps: PStream, variant: str, tok_start: np.ndarray) -> np.ndarray:
    gpos = tok_start[ps.tok_of_sym] + ps.off
    # line starts come from the line totals (invariant under within-line shuffles), not from the first token in the
    # original order, which a shuffle may move away from the line start
    line_len = np.bincount(ps.tok_line, weights=ps.tok_len, minlength=len(ps.line_first)).astype(np.int64)
    line_start = np.concatenate([[0], np.cumsum(line_len)[:-1]])
    sym_line = ps.tok_line[ps.tok_of_sym]
    if variant == "W":
        return gpos - line_start[sym_line]
    if variant == "C":
        para = ps.line_para
        first_line = np.flatnonzero(np.r_[True, para[1:] != para[:-1]])
        para_start = line_start[first_line]
        para_idx = np.searchsorted(first_line, np.arange(len(para)), side="right") - 1
        return gpos - para_start[para_idx[sym_line]]
    raise ValueError(variant)


def ic_profile(sym: np.ndarray, pos: np.ndarray, A: int, p_max: int = P_MAX) -> np.ndarray:
    """IC_col(p) for p = 1..p_max (index p-1)."""
    out = np.empty(p_max)
    N = len(sym)
    L = int(pos.max()) + 1
    by_pos = np.zeros((L + p_max, A))                       # counts per (position, unit), padded for the folds
    by_pos[:L] = np.bincount(pos * A + sym, minlength=L * A).reshape(L, A)
    for p in range(1, p_max + 1):
        rows = -(-L // p) * p
        cnt = by_pos[:rows].reshape(-1, p, A).sum(0)        # fold positions into columns pos mod p
        n_c = cnt.sum(1)
        num = (cnt * (cnt - 1)).sum(1)
        den = n_c * (n_c - 1)
        ic = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
        out[p - 1] = float((n_c / N * ic).sum())
    return out


def d_stat(profile: np.ndarray) -> tuple[float, int, np.ndarray]:
    r = profile / profile[0]
    k = int(np.argmax(r[1:])) + 1
    return float(r[k]), k + 1, r


def shuffled_starts(ps: PStream, variant: str, rng: np.random.Generator) -> np.ndarray:
    key = rng.random(len(ps.tok_len))
    if variant == "W":
        key[ps.line_first] = -1.0
        key[ps.line_last] = 2.0
        single = ps.line_first == ps.line_last
        key[ps.line_first[single]] = -1.0
    order = np.lexsort((key, ps.tok_line))
    return _starts(ps.tok_len, order)


def kasiski(sym: np.ndarray, A: int, p_max: int = P_MAX, n: int = 4) -> dict:
    """Descriptive: distances between successive repeats of every n-gram; excess K(p) = p * share divisible by p."""
    if len(sym) < n + 1:
        return {"n_repeats": 0}
    code = np.zeros(len(sym) - n + 1, dtype=np.int64)
    for j in range(n):
        code = code * A + sym[j:len(sym) - n + 1 + j]
    order = np.argsort(code, kind="stable")
    c = code[order]
    same = c[1:] == c[:-1]
    dist = (order[1:] - order[:-1])[same]
    if len(dist) == 0:
        return {"n_repeats": 0}
    k = {p: float(p * np.mean(dist % p == 0)) for p in range(2, p_max + 1)}
    best = max(k, key=k.get)
    return {"n_repeats": int(len(dist)), "K": k, "K_max": k[best], "K_argmax": best}


def test_stream(ps: PStream, variant: str, label: str, n_null: int = N_NULL, keep_profile: bool = True) -> dict:
    obs_start = _starts(ps.tok_len, np.arange(len(ps.tok_len)))
    prof = ic_profile(ps.sym, positions(ps, variant, obs_start), ps.A)
    D, p_best, r = d_stat(prof)
    null = []
    for rep in range(1, n_null + 1):
        rng = rng_for(f"{label}|{rep}")
        st = shuffled_starts(ps, variant, rng)
        null.append(d_stat(ic_profile(ps.sym, positions(ps, variant, st), ps.A))[0])
    null = np.array(null)
    pval = (1 + int((null >= D).sum())) / (n_null + 1)
    out = {"D": D, "p_at_max": p_best, "p_value": pval, "detected": bool(pval < ALPHA_DETECT),
           "D_null_mean": float(null.mean()), "D_null_max": float(null.max()), "F": float(prof[0] * ps.A),
           "IC1": float(prof[0]), "A": ps.A, "N": int(len(ps.sym))}
    if keep_profile:
        out["R"] = [float(x) for x in r]
    return out


def describe(ps: PStream) -> dict:
    tot = sum(ps.types.values())
    return {"type_token_ratio": len(ps.types) / tot,
            "top20_share": sum(c for _, c in ps.types.most_common(20)) / tot,
            "kasiski": kasiski(ps.sym, ps.A)}


# ------------------------------------------------------------------------------------------------------------------
# calibration ciphers (R13 §B.2); letters are ids 0..N-1 of the plaintext alphabet
# ------------------------------------------------------------------------------------------------------------------
CIPHERS = ("C-MONO", "C-VIG-3", "C-VIG-7", "C-VIG-13", "C-VIG-26", "C-ALB-5", "C-ALB-15", "C-ALB-W", "C-ALB-IRR")
CIPHERS_X = ("C-VIG-3-X", "C-VIG-7-X", "C-VIG-13-X", "C-VIG-26-X")     # descriptive: key not reset per paragraph
ALB_IRR_MEAN_GAP = 10


def encipher(paragraphs: list[list[list[str]]], alpha: list[str], cipher: str, rng: np.random.Generator
             ) -> list[list[list[str]]]:
    """Apply a calibration cipher letter by letter; word, line and paragraph structure is kept.

    Positions: i = letter index inside the paragraph (key restarts at every paragraph, as variant C assumes),
    j = letter index inside the line; '-X' ciphers and C-ALB-IRR run continuously through the whole text."""
    N = len(alpha)
    idx = {c: k for k, c in enumerate(alpha)}
    sigma = rng.permutation(N)
    if cipher == "C-MONO":
        rule = ("mono",)
    elif cipher.startswith("C-VIG-"):
        p = int(cipher.split("-")[2])
        rule = ("vig", rng.integers(0, N, size=p), cipher.endswith("-X"))
    elif cipher in ("C-ALB-5", "C-ALB-15"):
        rule = ("alb", int(cipher.split("-")[2]), int(rng.integers(1, N)))
    elif cipher == "C-ALB-W":
        rule = ("albw", int(rng.integers(1, N)))
    elif cipher == "C-ALB-IRR":
        rule = ("irr", int(rng.integers(0, N)))
    else:
        raise ValueError(cipher)
    out = []
    g = 0                                       # letter index through the whole text
    shift_irr = rule[1] if rule[0] == "irr" else 0
    for para in paragraphs:
        i = 0
        new_para = []
        for line in para:
            j = 0
            new_line = []
            for tok in line:
                if tok == UNK:
                    raise ValueError("calibration plaintext contains UNK")
                w = []
                for ch in tok:
                    x = idx[ch]
                    if rule[0] == "mono":
                        y = sigma[x]
                    elif rule[0] == "vig":
                        k = rule[1]
                        y = (x + k[(g if rule[2] else i) % len(k)]) % N
                    elif rule[0] == "alb":
                        y = sigma[(x + rule[2] * (i // rule[1])) % N]
                    elif rule[0] == "albw":
                        y = sigma[(x + rule[1] * j) % N]
                    else:
                        if rng.random() < 1.0 / ALB_IRR_MEAN_GAP:
                            shift_irr = (shift_irr + int(rng.integers(1, N))) % N
                        y = sigma[(x + shift_irr) % N]
                    w.append(alpha[int(y)])
                    i += 1
                    j += 1
                    g += 1
                new_line.append("".join(w))
            new_para.append(new_line)
        out.append(new_para)
    return out
