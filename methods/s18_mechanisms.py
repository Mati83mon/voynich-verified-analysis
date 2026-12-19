"""Series 18 (R22): the series-16/17 tournament extended with two-stage and local-similarity families.

New families (all write with the VMS glyph-unit strings of `Ctx16`, take plaintext from the series-17 pools and are cut
into lines / paragraphs exactly like the series-16 stream families):

  X1  ABBR+HOMO   Latin abbreviated as in M2; the remaining letters enciphered homophonically, signs as code words.
  X2  NOMEN       nomenclator: the K most frequent words of the pool get code words, all other words are enciphered
                  letter by letter with a monoalphabetic (MONO) or homophonic (HOMO) key.
  S1  VARSIM      the M3 code with h variants per item; with probability lam the variant closest (normalised
                  Levenshtein) to the previous written token is chosen, otherwise a random one.
  S2  HOMOSIM     homophonic substitution; with probability lam the homophone of a letter is the one closest to the
                  string written at the same position of the previous word (random if that word is shorter).
  S3  NULLCIT     the M3 code (h = 1, SLOT) with null tokens: before each code word, with probability q, a modified copy
                  of one of the last five written tokens (series-7 self-citation operations) is inserted.

Two new C2 mechanisms outside the tournament: AUTO (letter autokey, Latin) and TRANSH (columnar transposition of width
11 followed by a homophonic key, Latin). The old families and C2 types are delegated to `methods.s16_mechanisms`
unchanged.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
from rapidfuzz.distance import Levenshtein

from controls import languages as L
from methods import generators as G
from methods import s16_mechanisms as M

OLD_FAMILIES = M.FAMILIES
NEW_FAMILIES = ("X1", "X2", "S1", "S2", "S3")
FAMILIES = OLD_FAMILIES + NEW_FAMILIES
FAMILY_NAMES = {**M.FAMILY_NAMES,
                "X1": "ABBR+HOMO — skróty łacińskie + homofonia",
                "X2": "NOMEN — nomenklator (kody słów częstych + szyfr liter)",
                "S1": "VARSIM — kod z wariantami wybieranymi przez podobieństwo do poprzedniego słowa",
                "S2": "HOMOSIM — homofonia z wyborem homofonu podobnego do poprzedniego słowa",
                "S3": "NULLCIT — kod z pustymi słowami będącymi przeróbkami słów sąsiednich"}
BASE_COMPLEXITY = {**M.BASE_COMPLEXITY, "X1": 4, "X2": 4, "S1": 4, "S2": 3, "S3": 5}
NULL_WINDOW = 5
C2_TYPES = M.C2_TYPES + ("AUTO", "TRANSH")
AUTO_PRIMER = 5
TRANSH_WIDTH = 11


@dataclass(frozen=True)
class Config18(M.Config):
    @property
    def complexity(self) -> int:
        return BASE_COMPLEXITY[self.family] + (1 if self.cw == "SLOT" else 0) + (3 if self.L else 0)


def _as18(c: M.Config) -> Config18:
    return Config18(c.family, c.lang, c.params, c.cw, c.L)


def new_grid() -> list[Config18]:
    out: list[Config18] = []
    LL = (0, 1)
    for k in (2, 3):
        for pa in (0.5, 1.0):
            for cw in ("RAND", "SLOT"):
                for l in LL:
                    out.append(Config18("X1", "LAT", (("k", k), ("pa", pa)), cw, l))
    for lang in ("LAT", "ITA"):
        for K in (50, 300):
            for key in ("MONO", "HOMO"):
                for cw in ("RAND", "SLOT"):
                    for l in LL:
                        out.append(Config18("X2", lang, (("K", K), ("C", key)), cw, l))
    for lang in M.LATIN3:
        for a in (0, 1):
            for h in (3, 6):
                for lam in (0.5, 1.0):
                    for l in LL:
                        out.append(Config18("S1", lang, (("a", a), ("h", h), ("lam", lam)), "SLOT", l))
    for lang in M.ALL5:
        for m in (1.5, 3.0):
            for lam in (0.5, 1.0):
                for l in LL:
                    out.append(Config18("S2", lang, (("m", m), ("lam", lam)), None, l))
    for lang in M.LATIN3:
        for a in (0, 1):
            for q in (0.3, 0.6):
                for l in LL:
                    out.append(Config18("S3", lang, (("a", a), ("q", q)), "SLOT", l))
    return out


def grid() -> list[Config18]:
    out = [_as18(c) for c in M.grid()] + new_grid()
    labels = [c.label for c in out]
    if len(set(labels)) != len(labels):
        raise RuntimeError("duplicate configuration labels")
    return out


def by_label() -> dict[str, Config18]:
    return {c.label: c for c in grid()}


# ======================================================================================================================
# keys
# ======================================================================================================================
def homophone_key(ctx: M.Ctx16, lang: str, source: str, mult: float, rng) -> dict[str, list[str]]:
    alpha = L.alphabet(lang)
    S = max(40, int(math.ceil(mult * len(alpha))))
    if S > len(ctx.sigma):
        raise ValueError(f"string inventory too small for {S} homophones")
    counts = M.homophone_alloc(alpha, Counter(dict(M.letter_freq(lang, source))), S)
    perm = rng.permutation(S)
    key, k = {}, 0
    for a in alpha:
        key[a] = [ctx.sigma[int(i)] for i in perm[k:k + counts[a]]]
        k += counts[a]
    return key


def _closest(cands: list[str], ref: str, rng) -> str:
    """Candidate with the smallest normalised Levenshtein distance to `ref`; ties broken at random."""
    d = np.array([Levenshtein.normalized_distance(c, ref) for c in cands])
    best = np.flatnonzero(d == d.min())
    return cands[int(best[int(rng.integers(len(best)))])]


# ======================================================================================================================
# the three local-similarity rules (pure functions, unit-tested)
# ======================================================================================================================
def varsim(words: list[str], cands, lam: float, n: int, rng, name: str) -> list[str]:
    """S1: `cands(w)` lists the variants of word w; with probability lam the variant closest to the previous token."""
    out: list[str] = []
    for w in words:
        cs = cands(w)
        if out and rng.random() < lam:
            out.append(_closest(cs, out[-1], rng))
        else:
            out.append(cs[int(rng.integers(len(cs)))])
        if len(out) >= n:
            return out
    raise ValueError(f"{name}: plaintext exhausted after {len(out)} of {n} tokens")


def homosim(words: list[str], key: dict[str, list[str]], lam: float, n: int, rng, name: str) -> list[str]:
    """S2: homophone of letter i = the one closest to string i of the previous word (probability lam)."""
    out: list[str] = []
    prev = None
    for w in words:
        pieces = []
        for i, c in enumerate(w):
            cs = key[c]
            if prev is not None and i < len(prev) and rng.random() < lam:
                pieces.append(_closest(cs, prev[i], rng))
            else:
                pieces.append(cs[int(rng.integers(len(cs)))])
        prev = pieces
        out.append("".join(pieces))
        if len(out) >= n:
            return out
    raise ValueError(f"{name}: plaintext exhausted after {len(out)} of {n} tokens")


def nullcit(words: list[str], code, q: float, n: int, max_units: int, rng, name: str) -> list[str]:
    """S3: before each code word (not the first), with probability q, a null = modified copy of a recent token."""
    out: list[str] = []
    for w in words:
        if out and rng.random() < q:
            recent = out[-NULL_WINDOW:]
            tok = recent[int(rng.integers(len(recent)))]
            pieces = [tok]
            for _ in range(int(rng.geometric(G.P_GEOM))):
                src2 = recent[int(rng.integers(len(recent)))]
                new = []
                for piece in pieces:
                    new.extend(G._modify(piece, src2, rng))
                pieces = [p for p in new if p] or pieces
            if any(len(M.units(p)) > max_units for p in pieces):              # the R20 D2 cap, as in M7
                pieces = [G._substitute(tok, rng)]
            out.extend(pieces)
        out.append(code(w))
        if len(out) >= n:
            return out
    raise ValueError(f"{name}: plaintext exhausted after {len(out)} of {n} tokens")


def autokey(words: list[str], alpha: list[str], key: dict[str, str], primer: list[int]) -> list[str]:
    """AUTO: letter i shifted by the primer for i < len(primer), afterwards by plaintext letter i - len(primer)."""
    ks = list(primer)
    out = []
    for w in words:
        s = []
        for c in w:
            p = alpha.index(c)
            s.append(key[alpha[(p + ks.pop(0)) % len(alpha)]])
            ks.append(p)
        out.append("".join(s))
    return out


def columnar(letters: str, width: int, order) -> str:
    cols = ["".join(letters[i] for i in range(c, len(letters), width)) for c in range(width)]
    return "".join(cols[int(c)] for c in order)


# ======================================================================================================================
# streams of the new families
# ======================================================================================================================
def stream(cfg: Config18, ctx: M.Ctx16, n: int, source: str, rng) -> list[str]:
    f, lang, name = cfg.family, cfg.lang, cfg.label
    if f in OLD_FAMILIES:
        return M.stream(cfg, ctx, n, source, rng)
    words = M.block(lang, source, n, rng)
    alpha = L.alphabet(lang)
    if f == "X1":
        k, pa = cfg.p("k"), cfg.p("pa")
        key = homophone_key(ctx, lang, source, 1.5, rng)
        used = {s for v in key.values() for s in v}
        pool = ctx.code_pool(len(M.SIGNS), cfg.cw, rng, used)
        signs = dict(zip(M.sign_rank(k, source), pool))

        def enc(w):
            pieces = M.abbreviate(w, k) if (len(w) >= 4 and rng.random() < pa) else [("L", w)]
            out = []
            for kind, v in pieces:
                if kind == "L":
                    out.extend(key[c][int(rng.integers(len(key[c])))] for c in v)
                else:
                    out.append(signs[v])
            return ["".join(out)]
        return M.emit(words, enc, n, name)
    if f == "X2":
        K, ck = cfg.p("K"), cfg.p("C")
        if ck == "MONO":
            mono = ctx.letter_key(alpha, rng)
            key = {a: [s] for a, s in mono.items()}
        elif ck == "HOMO":
            key = homophone_key(ctx, lang, source, 1.5, rng)
        else:
            raise ValueError(ck)
        used = {s for v in key.values() for s in v}
        top = M.code_items(lang, source, 0)[0][:K]
        if len(top) != K:
            raise ValueError(f"{name}: only {len(top)} word types")
        book = dict(zip(top, ctx.code_pool(K, cfg.cw, rng, used)))

        def enc(w):
            if w in book:
                return [book[w]]
            return ["".join(key[c][int(rng.integers(len(key[c])))] for c in w)]
        return M.emit(words, enc, n, name)
    if f == "S1":
        a, h, lam = cfg.p("a"), cfg.p("h"), cfg.p("lam")
        main, ends = M.code_items(lang, source, a)
        pool = ctx.code_pool(len(main) * h, cfg.cw, rng, set())
        book = {m: pool[i * h:(i + 1) * h] for i, m in enumerate(main)}
        ebook = dict(zip(ends, ctx.code_pool(len(ends), cfg.cw, rng, set(pool)))) if ends else {}
        def cands(w):
            if a == 0:
                return list(book[w])
            stem, e = M.split_ending(w, lang)
            suffix = ebook[e] if e else ""
            return [c + suffix for c in book[stem]]
        return varsim(words, cands, lam, n, rng, name)
    if f == "S2":
        m, lam = cfg.p("m"), cfg.p("lam")
        key = homophone_key(ctx, lang, source, m, rng)
        return homosim(words, key, lam, n, rng, name)
    if f == "S3":
        a, q = cfg.p("a"), cfg.p("q")
        main, ends = M.code_items(lang, source, a)
        pool = ctx.code_pool(len(main), cfg.cw, rng, set())
        book = dict(zip(main, pool))
        ebook = dict(zip(ends, ctx.code_pool(len(ends), cfg.cw, rng, set(pool)))) if ends else {}
        def code(w):
            if a == 0:
                return book[w]
            stem, e = M.split_ending(w, lang)
            return book[stem] + (ebook[e] if e else "")
        return nullcit(words, code, q, n, ctx.max_units, rng, name)
    raise ValueError(f)


# ======================================================================================================================
# samples (same cutting as series 16)
# ======================================================================================================================
def sample(cfg: Config18, ctx: M.Ctx16, part: str, source: str, rng, name: str):
    if cfg.family in OLD_FAMILIES:
        return M.sample(cfg, ctx, part, source, rng, name)
    c = ctx.finish(stream(cfg, ctx, ctx.n[part], source, rng), rng, name, part)
    return ctx.line_layer(c, rng) if cfg.L else c


def pseudo_pair(cfg: Config18, ctx: M.Ctx16, rng, name: str, source: str):
    if cfg.family in OLD_FAMILIES:
        return M.pseudo_pair(cfg, ctx, rng, name, source)
    n1, n2 = ctx.n["train"], ctx.n["test"]
    toks = stream(cfg, ctx, n1 + n2, source, rng)
    c1 = ctx.finish(toks[:n1], rng, name + ":train", "train")
    c2 = ctx.finish(toks[n1:n1 + n2], rng, name + ":test", "test")
    if cfg.L:
        c1, c2 = ctx.line_layer(c1, rng), ctx.line_layer(c2, rng)
    return c1, c2


# ======================================================================================================================
# C2
# ======================================================================================================================
def c2_stream(kind: str, ctx: M.Ctx16, n: int, rng, source: str) -> list[str]:
    if kind in M.C2_TYPES:
        return M.c2_stream(kind, ctx, n, rng, source)
    alpha = L.alphabet("LAT")
    words = M.block("LAT", source, n, rng)[:n]
    if len(words) < n:
        raise ValueError(f"C2 {kind}: only {len(words)} plaintext words")
    if kind == "AUTO":
        key = ctx.letter_key(alpha, rng)
        primer = [int(x) for x in rng.integers(0, len(alpha), size=AUTO_PRIMER)]
        return autokey(words, alpha, key, primer)
    if kind == "TRANSH":
        key = homophone_key(ctx, "LAT", source, 1.5, rng)
        mixed = columnar("".join(words), TRANSH_WIDTH, rng.permutation(TRANSH_WIDTH))
        out, pos = [], 0
        for w in words:
            out.append("".join(key[c][int(rng.integers(len(key[c])))] for c in mixed[pos:pos + len(w)]))
            pos += len(w)
        return out
    raise ValueError(kind)


def c2_pair(kind: str, ctx: M.Ctx16, rng, name: str, source: str):
    if kind in M.C2_TYPES:
        return M.c2_pair(kind, ctx, rng, name, source)
    n1, n2 = ctx.n["train"], ctx.n["test"]
    toks = c2_stream(kind, ctx, n1 + n2, rng, source)
    return (ctx.finish(toks[:n1], rng, name + ":train", "train"),
            ctx.finish(toks[n1:n1 + n2], rng, name + ":test", "test"))


# re-exports used by the series-18 runner
Ctx16 = M.Ctx16
SPLIT = M.SPLIT
letter_value = M.letter_value
