"""Part D (R11 §5.1–5.2): minimal generators of the candidate mechanism families.

Every generated sample has the VMS TEST size in tokens, lines and paragraphs cut with the VMS TRAIN line-length and
paragraph-size distributions, and pseudo-sections / pseudo-hands as contiguous paragraph blocks in VMS TEST proportions.
Cipher symbols of D3/D4/D7 follow the calibration ciphers (deviation D2 of R10_AI_DECIPHERMENT.md): D3 as K2 with
S2 = max(40, ceil(1.5 V)) symbols, D4/D7 as K3 on V symbols. The registered S (EVA glyph types with frequency >= 0.1% in
VMS TRAIN) is computed and reported, but it is smaller than every plaintext alphabet, so an unmerged homophonic or
positional cipher with S symbols does not exist.
"""
from __future__ import annotations

import math
import re
from collections import Counter

import numpy as np

from analysis import naibbe_l
from analysis.controls import banana, reline, vms_length_distributions
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for
from calibration import ciphers as K
from controls import corpora_s7 as CS
from controls import languages as L
from methods.substitution_solver import pos_class

FAMILIES = ("D0", "D1/2", "D3", "D4", "D5", "D5L", "D6", "D7")
COMPLEXITY = {"D0": 0, "D1/2": 1, "D3": 2, "D4": 2, "D5": 1, "D5L": 4, "D6": 4, "D7": 5}
NAIBBE_LANGS = ("LAT", "ITA")
UNITS_U2 = ("cth", "ckh", "cph", "cfh", "ch", "sh")
_U2_RE = re.compile("|".join(UNITS_U2) + "|.")


def eva_units(token: str) -> list[str]:
    return _U2_RE.findall(token)


class Context:
    """Quantities taken from VMS TRAIN (and the TEST group shares) once."""

    def __init__(self):
        train = CS.vms_part("train")
        test = CS.vms_part("test")
        self.train = train
        self.line_lengths, self.para_sizes = vms_length_distributions(train)
        g = Counter(ch for t in train.tokens() for ch in t)
        tot = sum(g.values())
        self.symbols = [ch for ch, c in g.most_common() if c / tot >= 0.001]
        self.S = len(self.symbols)
        self.n_test = test.n_tokens()
        self.sec_shares = CS.group_shares(test, CS.section_group, CS.SECTION_GROUPS)
        self.hand_shares = CS.group_shares(test, CS.hand_group, CS.HAND_GROUPS)
        self.edge_rules = naibbe_l.fit_edge_rules(train)
        self._naibbe = None

    def naibbe(self):
        if self._naibbe is None:
            from tools.build_controls import load_naibbe_module
            self._naibbe = load_naibbe_module()
        return self._naibbe

    def finish(self, tokens: list[str], rng: np.random.Generator, name: str, n: int | None = None) -> Corpus:
        n = self.n_test if n is None else n
        if len(tokens) < n:
            raise ValueError(f"{name}: only {len(tokens)} tokens generated")
        c = reline(tokens[:n], self.line_lengths, self.para_sizes, rng, name=name, doc_prefix="gen")
        c = CS.assign_pseudo_groups(c, self.sec_shares, "section")
        return CS.assign_pseudo_groups(c, self.hand_shares, "hand")


# ------------------------------------------------------------------------------------------------------------------
def _block(lang: str, n: int, rng: np.random.Generator) -> list[str]:
    w = L.plaintext_stream(lang)
    if len(w) < n:
        raise ValueError(f"plaintext {lang} has {len(w)} < {n} words")
    s = int(rng.integers(0, len(w) - n + 1))
    return list(w[s:s + n])


def _homophonic(words: list[str], lang: str, rng) -> list[str]:
    alpha = L.alphabet(lang)
    freq = K.letter_freq(words)
    symbols = K.symbols(max(40, int(math.ceil(1.5 * len(alpha)))))
    counts = K.homophone_counts(alpha, freq, len(symbols))
    perm = [symbols[int(i)] for i in rng.permutation(len(symbols))]
    key, k = {}, 0
    for a in alpha:
        key[a] = perm[k:k + counts[a]]
        k += counts[a]
    return ["".join(key[c][int(rng.integers(len(key[c])))] for c in w) for w in words]


def _positional(words: list[str], lang: str, rng) -> list[str]:
    alpha = L.alphabet(lang)
    symbols = K.symbols(len(alpha))
    keys = {}
    for c in ("I", "M", "F", "S"):
        perm = rng.permutation(len(symbols))[:len(alpha)]
        keys[c] = {a: symbols[int(perm[i])] for i, a in enumerate(alpha)}
    return ["".join(keys[pos_class(i, len(w))][ch] for i, ch in enumerate(w)) for w in words]


def applicable(family: str, lang: str | None, ctx: Context) -> tuple[bool, str]:
    if family in ("D5", "D5L") and lang not in NAIBBE_LANGS:
        return False, "Naibbe zdefiniowany tylko dla łaciny i włoskiego"
    return True, ""


def generate(family: str, lang: str | None, r: int, ctx: Context, d6_params: dict | None = None,
             n: int | None = None, label: str | None = None) -> Corpus:
    rng = rng_for(label or f"R11|D|{family}|{lang}|{r}")
    name = f"{family}:{lang}:{r}"
    n = ctx.n_test if n is None else n
    if family == "D0":
        tr = ctx.train
        paras = []
        cur = None
        for ln in tr.lines:
            if (ln.doc, ln.para_id) != cur:
                paras.append([])
                cur = (ln.doc, ln.para_id)
            paras[-1].append(ln)
        start = int(rng.integers(len(paras)))
        out = []
        i = start
        got = 0
        while got < n:
            for ln in paras[i % len(paras)]:
                out.append(ln)
                got += sum(1 for t in ln.tokens if t != UNK)
            i += 1
        blk = banana(Corpus(name, out), rng, name=name)
        toks = [t for ln in blk.lines for t in ln.tokens if t != UNK]
        return ctx.finish(toks, rng, name, n)
    if family == "D1/2":
        return ctx.finish(_block(lang, n, rng), rng, name, n)
    if family == "D3":
        return ctx.finish(_homophonic(_block(lang, n, rng), lang, rng), rng, name, n)
    if family in ("D4", "D7"):
        c = ctx.finish(_positional(_block(lang, n, rng), lang, rng), rng, name, n)
        if family == "D7":
            c = naibbe_l.build(c, ctx.edge_rules, name=name)
        return c
    if family in ("D5", "D5L"):
        mod = ctx.naibbe()
        n_plain = int(math.ceil(n / 2.5))
        cipher = K.encipher_k4(_block(lang, n_plain, rng), mod, int(rng.integers(2 ** 31)))
        c = ctx.finish(cipher, rng, name, n)
        if family == "D5L":
            c = naibbe_l.build(c, ctx.edge_rules, name=name)
        return c
    if family == "D6":
        if d6_params is None:
            raise ValueError("D6 needs fitted parameters")
        toks = self_citation(n, ctx, d6_params["p0"], d6_params["g_line"], rng)
        return ctx.finish(toks, rng, name, n)
    raise ValueError(family)


# ------------------------------------------------------------------------------------------------------------------
# D6: self-citation (Timm 2014, rules I-IX), frozen in R11 §D.2
# ------------------------------------------------------------------------------------------------------------------
SIMILAR = [["in", "iin", "iiin"], ["e", "ee", "eee"], ["ee", "ch"], ["ch", "sh"], ["k", "t", "p", "f"], ["o", "a"],
           ["o", "y"], ["n", "r", "m"], ["l", "r", "m"], ["r", "s"], ["s", "d"]]
PREFIXES = ["q", "o", "y", "d", "s", "ch"]
SUFFIXES = ["y", "n", "r", "l", "s", "dy"]
OPS = (("I", 0.50), ("II", 0.20), ("III", 0.20), ("IV", 0.03), ("V", 0.03), ("VI", 0.04))
GALLOWS = (("p", 0.4), ("f", 0.2), ("k", 0.2), ("t", 0.2))
LINE_PREFIX = ["o", "y", "d", "s"]
P_SAME_POS = 0.5
WINDOW = 5
P_GEOM = 0.7
P_GALLOWS = 0.8


def _choice(rng, items_probs):
    items = [i for i, _ in items_probs]
    p = np.array([q for _, q in items_probs], dtype=float)
    return items[int(rng.choice(len(items), p=p / p.sum()))]


def _substitute(tok: str, rng) -> str:
    cands = []
    for gi, grp in enumerate(SIMILAR):
        for m in grp:
            for mt in re.finditer(f"(?={re.escape(m)})", tok):
                cands.append((mt.start(), m, gi))
    if not cands:
        return tok
    s, m, gi = cands[int(rng.integers(len(cands)))]
    others = [x for x in SIMILAR[gi] if x != m]
    rep = others[int(rng.integers(len(others)))]
    return tok[:s] + rep + tok[s + len(m):]


def _modify(tok: str, src2: str, rng) -> list[str]:
    op = _choice(rng, OPS)
    if op == "I":
        return [_substitute(tok, rng)]
    if op == "II":
        if rng.random() < 0.5:
            return [PREFIXES[int(rng.integers(len(PREFIXES)))] + tok]
        return [tok + SUFFIXES[int(rng.integers(len(SUFFIXES)))]]
    u = eva_units(tok)
    if op == "III":
        if len(u) < 2:
            return [tok]
        return ["".join(u[1:])] if rng.random() < 0.5 else ["".join(u[:-1])]
    if op == "IV":
        return [tok + src2]
    if op == "V":
        if len(u) < 2:
            return [tok]
        k = int(rng.integers(1, len(u)))
        return ["".join(u[:k]), "".join(u[k:])]
    if op == "VI":
        if not u:
            return [tok]
        a = int(rng.integers(len(u)))
        b = min(len(u), a + int(rng.integers(1, 3)))
        return ["".join(u[:b]) + "".join(u[a:b]) + "".join(u[b:])]
    raise ValueError(op)


def _source(history: list[list[str]], j: int, rng) -> str:
    prev = history[-WINDOW:]
    if rng.random() < P_SAME_POS:
        cands = [ln[j] for ln in prev if len(ln) > j]
        if cands:
            return cands[int(rng.integers(len(cands)))]
    pool = [t for ln in prev for t in ln]
    return pool[int(rng.integers(len(pool)))]


def seed_lines(train: Corpus) -> list[list[str]]:
    first = train.lines[0]
    lines = [ln for ln in train.lines if (ln.doc, ln.para_id) == (first.doc, first.para_id)][:3]
    out = [[t for t in ln.tokens if t != UNK] for ln in lines]
    if len(out) < 3 or not all(out):
        raise ValueError("the first TRAIN paragraph does not have 3 usable lines")
    return out


def self_citation(n_tokens: int, ctx: Context, p0: float, g_line: float, rng) -> list[str]:
    history = seed_lines(ctx.train)
    out: list[str] = []
    lens = np.array(ctx.line_lengths)
    paras = np.array(ctx.para_sizes)
    while len(out) < n_tokens:
        k = int(paras[rng.integers(len(paras))])
        for li in range(k):
            m = int(lens[rng.integers(len(lens))])
            line: list[str] = []
            while len(line) < m:
                j = len(line)
                tok = _source(history, j, rng)
                if rng.random() >= p0:
                    pieces = [tok]
                    for _ in range(int(rng.geometric(P_GEOM))):
                        src2 = _source(history, j, rng)
                        new = []
                        for piece in pieces:
                            new.extend(_modify(piece, src2, rng))
                        pieces = [p for p in new if p] or pieces
                else:
                    pieces = [tok]
                if j == 0:
                    if li == 0 and rng.random() < P_GALLOWS:
                        pieces[0] = _choice(rng, GALLOWS) + pieces[0]
                    elif li > 0 and rng.random() < g_line:
                        pieces[0] = LINE_PREFIX[int(rng.integers(len(LINE_PREFIX)))] + pieces[0]
                line.extend(pieces[: m - len(line)])
            history.append(line)
            out.extend(line)
    return out[:n_tokens]


D6_GRID = [(p0, g) for p0 in (0.05, 0.1, 0.2, 0.3) for g in (0.1, 0.2, 0.3)]
D6_FIT_FEATURES = ("F1", "F4", "F6", "F9")
D6_FIT_REPS = 3
