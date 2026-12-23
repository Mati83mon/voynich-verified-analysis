"""Series 21 (R25): two local-similarity families of intermediate strength, added to the 11 families of series 16-17.

In series 18 the local similarity of VMS (F16) lay between S1/S2 (variant or homophone chosen by similarity to the
previous token: too weak) and S3 (code with self-citation nulls, q >= 0.3: too strong). Series 21 brackets that gap:
  S4  NULLCIT-L  the S3 rule with fewer nulls, q in {0.05, 0.10, 0.20}
  S5  VARSIM-H   the S1 rule with many variants per stem, h in {12, 24}, lam = 1.0 (always the closest variant)
Both reuse the series-18 rules (`methods.s18_mechanisms.nullcit` / `varsim`) unchanged. The old families and the C2
types are delegated to `methods.s18_mechanisms` unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass

from methods import s16_mechanisms as M16
from methods import s18_mechanisms as S18

OLD_FAMILIES = S18.OLD_FAMILIES
NEW_FAMILIES = ("S4", "S5")
FAMILIES = OLD_FAMILIES + NEW_FAMILIES
FAMILY_NAMES = {**M16.FAMILY_NAMES,
                "S4": "NULLCIT-L — kod z rzadkimi pustymi słowami z przeróbek sąsiednich słów",
                "S5": "VARSIM-H — kod z wieloma wariantami, zawsze wariant najbliższy poprzedniemu słowu"}
BASE_COMPLEXITY = {**S18.BASE_COMPLEXITY, "S4": 5, "S5": 4}
C2_TYPES = S18.C2_TYPES


@dataclass(frozen=True)
class Config21(M16.Config):
    @property
    def complexity(self) -> int:
        return BASE_COMPLEXITY[self.family] + (1 if self.cw == "SLOT" else 0) + (3 if self.L else 0)


def new_grid() -> list[Config21]:
    out: list[Config21] = []
    for lang in M16.LATIN3:
        for a in (0, 1):
            for q in (0.05, 0.1, 0.2):
                for l in (0, 1):
                    out.append(Config21("S4", lang, (("a", a), ("q", q)), "SLOT", l))
    for lang in ("LAT", "ITA"):
        for h in (12, 24):
            for l in (0, 1):
                out.append(Config21("S5", lang, (("a", 1), ("h", h), ("lam", 1.0)), "SLOT", l))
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
    f, lang, name = cfg.family, cfg.lang, cfg.label
    if f in OLD_FAMILIES:
        return S18.stream(cfg, ctx, n, source, rng)
    words = M16.block(lang, source, n, rng)
    a = cfg.p("a")
    main, ends = M16.code_items(lang, source, a)
    if f == "S4":
        q = cfg.p("q")
        pool = ctx.code_pool(len(main), cfg.cw, rng, set())
        book = dict(zip(main, pool))
        ebook = dict(zip(ends, ctx.code_pool(len(ends), cfg.cw, rng, set(pool)))) if ends else {}

        def code(w):
            if a == 0:
                return book[w]
            stem, e = M16.split_ending(w, lang)
            return book[stem] + (ebook[e] if e else "")
        return S18.nullcit(words, code, q, n, ctx.max_units, rng, name)
    if f == "S5":
        h, lam = cfg.p("h"), cfg.p("lam")
        pool = ctx.code_pool(len(main) * h, cfg.cw, rng, set())
        book = {m: pool[i * h:(i + 1) * h] for i, m in enumerate(main)}
        ebook = dict(zip(ends, ctx.code_pool(len(ends), cfg.cw, rng, set(pool)))) if ends else {}

        def cands(w):
            stem, e = M16.split_ending(w, lang)
            suffix = ebook[e] if e else ""
            return [c + suffix for c in book[stem]]
        return S18.varsim(words, cands, lam, n, rng, name)
    raise ValueError(f)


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
