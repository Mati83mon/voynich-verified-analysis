"""Series 24 (R28): eight more natural languages for the families R1 (one key), R2 (homophonic), R3 (positional keys)
and M3 (one-part code, whole words, one code per word) — the "natural language in an unknown script" scenario.

Languages (Universal Dependencies plaintext, `data/controls/ud24/`, built by `tools/build_ud24.py`):
  CES Czech, TUR Turkish, FIN Finnish, EUS Basque, FRO Old French, ORV Old East Slavic, VIE Vietnamese (syllables),
  ZHO Mandarin in Hanyu Pinyin syllables with tone numbers.
Pools: pseudo-documents (200 sentences) split with the series-17 rule (seed R28|POOL|<lang>): the target pool TGT gets
documents in a random order until it has >= TARGET_MIN_WORDS, the rest is the replicate pool REP (>= REP_MIN_WORDS;
lower than in series 17 because every family here writes one token per word). Old families and languages are
delegated to `methods.s18_mechanisms` unchanged; the runner's source names s17rep / s17tgt select REP / TGT.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from analysis.paths import ROOT
from analysis.stats import rng_for
from methods import s16_mechanisms as M16
from methods import s18_mechanisms as S18
from methods.substitution_solver import pos_class

DATA = ROOT / "data" / "controls" / "ud24"
NEW_LANGS = ("CES", "TUR", "FIN", "EUS", "FRO", "ORV", "VIE", "ZHO")
TARGET_MIN_WORDS = 40_000
REP_MIN_WORDS = 20_000
POOL_SEED = "R28|POOL"
SRC = {"s17rep": "rep", "s17tgt": "tgt"}
OLD_FAMILIES = S18.OLD_FAMILIES
FAMILIES = OLD_FAMILIES
C2_TYPES = S18.C2_TYPES


@dataclass(frozen=True)
class Config24(M16.Config):
    pass


@lru_cache(maxsize=None)
def documents(lang: str) -> dict[str, tuple[str, ...]]:
    if lang not in NEW_LANGS:
        raise KeyError(lang)
    docs = {}
    for line in (DATA / f"{lang}.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        name, text = line.split("\t")
        docs[name] = tuple(text.split())
    if not docs:
        raise ValueError(f"no documents for {lang}")
    return docs


@lru_cache(maxsize=None)
def split(lang: str) -> dict[str, tuple[str, ...]]:
    docs = documents(lang)
    names = sorted(docs)
    order = [names[int(i)] for i in rng_for(f"{POOL_SEED}|{lang}").permutation(len(names))]
    tgt, n = [], 0
    for d in order:
        if n >= TARGET_MIN_WORDS:
            break
        tgt.append(d)
        n += len(docs[d])
    rep = [d for d in names if d not in set(tgt)]
    out = {"tgt": tuple(sorted(tgt)), "rep": tuple(rep)}
    for k, need in (("tgt", TARGET_MIN_WORDS), ("rep", REP_MIN_WORDS)):
        if sum(len(docs[d]) for d in out[k]) < need:
            raise ValueError(f"{lang} {k}: {sum(len(docs[d]) for d in out[k])} words < {need}")
    return out


@lru_cache(maxsize=None)
def alphabet(lang: str) -> tuple[str, ...]:
    return tuple(sorted({ch for ws in documents(lang).values() for w in ws for ch in w}))


@lru_cache(maxsize=None)
def pool_words(lang: str, pool: str) -> tuple[str, ...]:
    docs = documents(lang)
    return tuple(w for d in split(lang)[pool] for w in docs[d])


def block(lang: str, pool: str, n_words: int, rng) -> list[str]:
    docs = documents(lang)
    names = list(split(lang)[pool])
    order = [names[int(i)] for i in rng.permutation(len(names))]
    words = [w for d in order for w in docs[d]]
    if len(words) < n_words:
        raise ValueError(f"pool {lang}/{pool}: {len(words)} < {n_words} words")
    s = int(rng.integers(0, len(words)))
    return words[s:] + words[:s]


@lru_cache(maxsize=None)
def letter_freq(lang: str, pool: str) -> tuple:
    c = Counter(ch for w in pool_words(lang, pool) for ch in w)
    return tuple(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


@lru_cache(maxsize=None)
def word_rank(lang: str, pool: str) -> tuple:
    c = Counter(pool_words(lang, pool))
    return tuple(sorted(c, key=lambda x: (-c[x], x)))


def new_grid() -> list[Config24]:
    out = []
    for lang in NEW_LANGS:
        for fam in ("R1", "R2", "R3"):
            for l in (0, 1):
                out.append(Config24(fam, lang, (), None, l))
        for cw in ("RAND", "SLOT"):
            for l in (0, 1):
                out.append(Config24("M3", lang, (("a", 0), ("h", 1)), cw, l))
    return out


def grid() -> list:
    out = [c for c in S18.grid() if c.family in OLD_FAMILIES] + new_grid()
    labels = [c.label for c in out]
    if len(set(labels)) != len(labels):
        raise RuntimeError("duplicate configuration labels")
    return out


def by_label() -> dict:
    return {c.label: c for c in grid()}


def stream(cfg, ctx, n: int, source: str, rng) -> list[str]:
    if cfg.lang not in NEW_LANGS:
        return S18.stream(cfg, ctx, n, source, rng)
    pool = SRC[source]
    f, lang, name = cfg.family, cfg.lang, cfg.label
    words = block(lang, pool, n, rng)
    alpha = list(alphabet(lang))
    if f == "R1":
        key = ctx.letter_key(alpha, rng)
        return M16.emit(words, lambda w: ["".join(key[c] for c in w)], n, name)
    if f == "R2":
        S = max(40, int(math.ceil(1.5 * len(alpha))))
        if S > len(ctx.sigma):
            raise ValueError("string inventory too small for HOMO")
        counts = M16.homophone_alloc(alpha, Counter(dict(letter_freq(lang, pool))), S)
        perm = rng.permutation(S)
        key, k = {}, 0
        for a in alpha:
            key[a] = [ctx.sigma[int(i)] for i in perm[k:k + counts[a]]]
            k += counts[a]
        return M16.emit(words, lambda w: ["".join(key[c][int(rng.integers(len(key[c])))] for c in w)], n, name)
    if f == "R3":
        keys = {c: ctx.letter_key(alpha, rng) for c in ("I", "M", "F", "S")}
        return M16.emit(words, lambda w: ["".join(keys[pos_class(i, len(w))][ch] for i, ch in enumerate(w))], n, name)
    if f == "M3":
        if cfg.p("a") != 0 or cfg.p("h") != 1:
            raise ValueError(name)
        main = word_rank(lang, pool)
        book = dict(zip(main, ctx.code_pool(len(main), cfg.cw, rng, set())))
        return M16.emit(words, lambda w: [book[w]], n, name)
    raise ValueError(f)


def sample(cfg, ctx, part: str, source: str, rng, name: str):
    if cfg.lang not in NEW_LANGS:
        return S18.sample(cfg, ctx, part, source, rng, name)
    c = ctx.finish(stream(cfg, ctx, ctx.n[part], source, rng), rng, name, part)
    return ctx.line_layer(c, rng) if cfg.L else c


def pseudo_pair(cfg, ctx, rng, name: str, source: str):
    if cfg.lang not in NEW_LANGS:
        return S18.pseudo_pair(cfg, ctx, rng, name, source)
    n1, n2 = ctx.n["train"], ctx.n["test"]
    toks = stream(cfg, ctx, n1 + n2, source, rng)
    c1 = ctx.finish(toks[:n1], rng, name + ":train", "train")
    c2 = ctx.finish(toks[n1:n1 + n2], rng, name + ":test", "test")
    if cfg.L:
        c1, c2 = ctx.line_layer(c1, rng), ctx.line_layer(c2, rng)
    return c1, c2


def describe() -> dict:
    out = {}
    for lang in NEW_LANGS:
        docs = documents(lang)
        sp = split(lang)
        out[lang] = {k: {"n_documents": len(v), "n_words": sum(len(docs[d]) for d in v)} for k, v in sp.items()}
        out[lang]["alphabet_size"] = len(alphabet(lang))
        out[lang]["types_rep"] = len(set(pool_words(lang, "rep")))
    return out


c2_pair = S18.c2_pair
Ctx16 = M16.Ctx16
SPLIT = M16.SPLIT
letter_value = M16.letter_value
