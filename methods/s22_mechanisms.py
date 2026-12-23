"""Series 22 (R26): P1 POSFORM — plaintext written in a script with positional letter forms and edge ligatures.

Motivation (series 20): the edge specialisation of VMS glyphs (F19 0.516) exceeds even R3 (independent keys for
initial / medial / final / single-letter positions, 0.27-0.46). A script with positional letter forms can concentrate
the word edges further when frequent endings (and optionally frequent word beginnings) are written as single
ligature signs, as in medieval abbreviation practice and in scripts with final forms.

P1 parameters (Latin, Italian, German plaintext; the series-17 pools). Every eligible ending (one of the NE most
frequent endings of the pool) is written as its single-unit final sign.
  PFX  in {0, 1}       1: the NP most frequent word-initial letter pairs of words with >= 4 letters are written as one
                       single-unit initial sign
  V    in {ALL, ABJ}   ABJ: vowels are dropped except the first letter of the word (consonantal writing)
  R    in {0, 1, 2}    degree of positional specialisation of the glyph inventory:
                       0  four independent keys (I, M, F, S) over the whole series-16 string inventory (as R3);
                       1  as 0, but the medial key never uses the units reserved for the edge signs;
                       2  the units are split at random into an edge set (EDGE_UNITS units) and a body set; edge signs
                          and the I, F, S keys use only edge units, the M key only body units
  L    in {0, 1}       the series-16 line layer
Positions are counted on the letters that remain after the transformations; a word that ends in a final sign has no F
letter, a word that starts with an initial sign has no I letter. Any key that cannot be filled from its allowed
strings is an error (fail fast).
The old families and the C2 types are delegated to `methods.s18_mechanisms` unchanged.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from controls import languages as L
from methods import s16_mechanisms as M16
from methods import s18_mechanisms as S18

OLD_FAMILIES = S18.OLD_FAMILIES
NEW_FAMILIES = ("P1",)
FAMILIES = OLD_FAMILIES + NEW_FAMILIES
FAMILY_NAMES = {**M16.FAMILY_NAMES,
                "P1": "POSFORM — pismo z formami pozycyjnymi liter i ligaturami brzegowymi"}
BASE_COMPLEXITY = {**S18.BASE_COMPLEXITY, "P1": 4}
C2_TYPES = S18.C2_TYPES
NE = 6
NP = 4
EDGE_UNITS = 10


@dataclass(frozen=True)
class Config22(M16.Config):
    @property
    def complexity(self) -> int:
        return BASE_COMPLEXITY[self.family] + (1 if self.cw == "SLOT" else 0) + (3 if self.L else 0)


def new_grid() -> list[Config22]:
    out = []
    for lang in M16.LATIN3:
        for pfx in (0, 1):
            for v in ("ALL", "ABJ"):
                for r in (0, 1, 2):
                    for l in (0, 1):
                        out.append(Config22("P1", lang, (("PFX", pfx), ("V", v), ("R", r)), None, l))
    return out


def grid() -> list:
    out = [c for c in S18.grid() if c.family in OLD_FAMILIES] + new_grid()
    labels = [c.label for c in out]
    if len(set(labels)) != len(labels):
        raise RuntimeError("duplicate configuration labels")
    return out


def by_label() -> dict:
    return {c.label: c for c in grid()}


@lru_cache(maxsize=None)
def frequent_endings(lang: str, source: str) -> tuple:
    return M16.code_items(lang, source, 1)[1][:NE]


@lru_cache(maxsize=None)
def frequent_prefixes(lang: str, source: str) -> tuple:
    c = Counter(w[:2] for w in M16.source_words(lang, source) if len(w) >= 4)
    return tuple(sorted(c, key=lambda k: (-c[k], k))[:NP])


def posform_word(w: str, lang: str, keys: dict, esigns: dict, psigns: dict, v: str) -> str:
    """One word in the P1 script (pure function of its inputs; unit-tested)."""
    head, body, tail = "", w, ""
    if esigns:
        stem, end = M16.split_ending(w, lang)
        if end in esigns:
            body, tail = stem, esigns[end]
    if psigns and len(body) >= 4 and body[:2] in psigns:
        head, body = psigns[body[:2]], body[2:]
    if v == "ABJ":
        vow = M16.VOWELS[lang]
        body = body[:1] + "".join(ch for ch in body[1:] if ch not in vow) if not head else \
            "".join(ch for ch in body if ch not in vow)
    elif v != "ALL":
        raise ValueError(v)
    n = len(body)
    out = []
    for i, ch in enumerate(body):
        if i == 0 and not head:
            pos = "S" if (n == 1 and not tail) else "I"
        elif i == n - 1 and not tail:
            pos = "F"
        else:
            pos = "M"
        out.append(keys[pos][ch])
    word = head + "".join(out) + tail
    if not word:
        raise ValueError(f"empty P1 word for {w!r}")
    return word


def stream(cfg, ctx, n: int, source: str, rng) -> list[str]:
    if cfg.family in OLD_FAMILIES:
        return S18.stream(cfg, ctx, n, source, rng)
    if cfg.family != "P1":
        raise ValueError(cfg.family)
    lang = cfg.lang
    pfx, v, r = cfg.p("PFX"), cfg.p("V"), cfg.p("R")
    words = M16.block(lang, source, n, rng)
    alpha = L.alphabet(lang)
    ends = frequent_endings(lang, source)
    pref = frequent_prefixes(lang, source) if pfx else ()
    keys, esigns, psigns = posform_keys(ctx, alpha, ends, pref, r, rng)
    return M16.emit(words, lambda w: [posform_word(w, lang, keys, esigns, psigns, v)], n, cfg.label)


def _key_from(strings: list[str], alpha: list[str], rng, what: str) -> dict[str, str]:
    if len(strings) < len(alpha):
        raise ValueError(f"P1 {what} key: only {len(strings)} allowed strings for {len(alpha)} letters")
    perm = rng.permutation(len(strings))
    return {a: strings[int(perm[i])] for i, a in enumerate(alpha)}


def posform_keys(ctx, alpha: list[str], ends: tuple, pref: tuple, r: int, rng):
    """Keys I, M, F, S and the edge signs for specialisation degree r (see the module docstring)."""
    U = list(ctx.units)
    perm = [U[int(i)] for i in rng.permutation(len(U))]
    if r in (0, 1):
        signs = perm[:len(ends) + len(pref)]
        if len(signs) < len(ends) + len(pref):
            raise ValueError("not enough glyph units for the edge signs")
        esigns = dict(zip(ends, signs[:len(ends)]))
        psigns = dict(zip(pref, signs[len(ends):]))
        keys = {pos: ctx.letter_key(alpha, rng) for pos in ("I", "F", "S")}
        if r == 0:
            keys["M"] = ctx.letter_key(alpha, rng)
        else:
            res = set(signs)
            keys["M"] = _key_from([x for x in ctx.sigma if not set(M16.units(x)) & res], alpha, rng, "M")
        return keys, esigns, psigns
    if r == 2:
        edge, body = set(perm[:EDGE_UNITS]), set(perm[EDGE_UNITS:])
        if len(ends) + len(pref) > EDGE_UNITS:
            raise ValueError("more edge signs than edge units")
        esigns = dict(zip(ends, perm[:len(ends)]))
        psigns = dict(zip(pref, perm[len(ends):len(ends) + len(pref)]))
        es = [x for x in ctx.sigma if set(M16.units(x)) <= edge]
        bs = [x for x in ctx.sigma if set(M16.units(x)) <= body]
        keys = {pos: _key_from(es, alpha, rng, pos) for pos in ("I", "F", "S")}
        keys["M"] = _key_from(bs, alpha, rng, "M")
        return keys, esigns, psigns
    raise ValueError(r)


def sample(cfg, ctx, part: str, source: str, rng, name: str):
    if cfg.family in OLD_FAMILIES:
        return S18.sample(cfg, ctx, part, source, rng, name)
    c = ctx.finish(stream(cfg, ctx, ctx.n[part], source, rng), rng, name, part)
    return ctx.line_layer(c, rng) if cfg.L else c


def pseudo_pair(cfg, ctx, rng, name: str, source: str):
    if cfg.family in OLD_FAMILIES:
        return S18.pseudo_pair(cfg, ctx, rng, name, source)
    n1, n2 = ctx.n["train"], ctx.n["test"]
    toks = stream(cfg, ctx, n1 + n2, source, rng)
    c1 = ctx.finish(toks[:n1], rng, name + ":train", "train")
    c2 = ctx.finish(toks[n1:n1 + n2], rng, name + ":test", "test")
    if cfg.L:
        c1, c2 = ctx.line_layer(c1, rng), ctx.line_layer(c2, rng)
    return c1, c2


c2_pair = S18.c2_pair
Ctx16 = M16.Ctx16
SPLIT = M16.SPLIT
letter_value = M16.letter_value
