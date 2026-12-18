"""Series 17 (R21): plaintext pools with many documents per language.

Every language has a set of documents (works or manuscripts). A registered, seeded rule splits them into a replicate
pool (REP) and a target pool (TGT) with no document in both. A sample's plaintext is the concatenation of its pool's
documents in a random order, read from a random offset, wrapping around once at most; the stream never repeats a word
position. Codebook statistics (syllable, stem, letter frequencies) of a pool use all its documents.
"""
from __future__ import annotations

import csv
import re
from functools import lru_cache

import numpy as np

from analysis.paths import CONTROL_SOURCES, CONTROLS, require
from analysis.stats import rng_for
from controls import languages as L

TARGET_MIN_WORDS = 40_000          # a C1/C2 pair needs 18 916 + 15 910 tokens; >= 1 token per word
REP_MIN_WORDS = 25_000             # a TRAIN-size replicate needs 18 916 words
POOL_SEED = "R21|POOL"
SOURCES = ("s17rep", "s17tgt")


def _file_words(name: str, lang: str) -> tuple[str, ...]:
    out = []
    for raw in require(CONTROL_SOURCES / name).read_text(encoding="utf-8", errors="replace").splitlines():
        if any(n in raw for n in L.NAV):
            continue
        out.extend(L.words_of(raw, lang))
    return tuple(out)


def _dante_parts() -> dict[str, tuple[str, ...]]:
    s = require(CONTROL_SOURCES / "italian_dante_commedia.txt").read_text(encoding="utf-8")
    a, b, c, d = L.DANTE_BOUNDS
    if not (s[a:].startswith("INFERNO") and s[b:].startswith("PURGATORIO") and s[c:].startswith("PARADISO")
            and s[d:].startswith("INFERNO")):
        raise ValueError("Dante file layout differs from the registered offsets")
    out = {}
    for name, (x, y) in (("dante-inferno", (a, b)), ("dante-purgatorio", (b, c)), ("dante-paradiso", (c, d))):
        lines = [ln for ln in s[x:y].splitlines()
                 if not re.fullmatch(r"\s*(INFERNO|PURGATORIO|PARADISO|Inferno|Purgatorio|Paradiso|Canto [IVXLC]+)\s*",
                                     ln)]
        out[name] = tuple(L.words_of("\n".join(lines), "ITA"))
    return out


def _diplomatic(lang_code: str, lang: str) -> dict[str, tuple[str, ...]]:
    path = require(CONTROLS / "diplomatic" / "lines.tsv")
    rows = [r for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t") if r and not r[0].startswith("#")]
    hdr = {k: i for i, k in enumerate(rows[0])}
    by: dict[str, list] = {}
    for r in rows[1:]:
        if r[hdr["lang"]] == lang_code:
            by.setdefault(r[hdr["ms"]], []).append(r)
    out = {}
    for ms, rr in by.items():
        words = []
        for r in sorted(rr, key=lambda r: (int(r[hdr["page_idx"]]), int(r[hdr["line_idx"]]))):
            words.extend(L.words_of(r[hdr["tokens"]], lang))
        out[f"dipl-{ms}"] = tuple(words)
    return out


def _allograph(script: str) -> dict[str, tuple[str, ...]]:
    path = require(CONTROLS / "allograph" / "lines.tsv")
    rows = [r for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t") if r and not r[0].startswith("#")]
    hdr = {k: i for i, k in enumerate(rows[0])}
    by: dict[str, list] = {}
    for r in rows[1:]:
        if r[hdr["script"]] == script:
            by.setdefault(r[hdr["ms"]], []).append(r)
    out = {}
    for ms, rr in by.items():
        words = []
        for r in sorted(rr, key=lambda r: (int(r[hdr["page_idx"]]), int(r[hdr["block_idx"]]), int(r[hdr["line_idx"]]))):
            words.extend(L.words_of(r[hdr["text"]], script))
        out[f"allo-{ms}"] = tuple(words)
    return out


@lru_cache(maxsize=None)
def documents(lang: str) -> dict[str, tuple[str, ...]]:
    if lang == "LAT":
        docs = {"gesta": _file_words("latin_gesta_romanorum.txt", "LAT"), "apicius": _file_words("latin_apicius.txt", "LAT"),
                "pliny-nh16": tuple(L.words_of(require(CONTROL_SOURCES / "latin_pliny_nh16_printed_lines.txt")
                                               .read_text(encoding="utf-8"), "LAT")),
                **_diplomatic("lat", "LAT")}
    elif lang == "ITA":
        docs = {**_dante_parts(), **_diplomatic("ita", "ITA")}
    elif lang == "DEU":
        docs = _diplomatic("deu", "DEU")
    elif lang in ("HEB", "ARA"):
        docs = _allograph(lang)
    else:
        raise KeyError(lang)
    docs = {k: v for k, v in docs.items() if v}
    if not docs:
        raise ValueError(f"no documents for {lang}")
    return docs


LINK_NGRAM = 8
LINK_MIN_SHARED = 20


@lru_cache(maxsize=None)
def groups(lang: str) -> tuple[tuple[str, ...], ...]:
    """Documents sharing >= LINK_MIN_SHARED word 8-grams (copies of the same text) are kept together."""
    docs = documents(lang)
    names = sorted(docs)
    grams = {d: {tuple(docs[d][i:i + LINK_NGRAM]) for i in range(len(docs[d]) - LINK_NGRAM + 1)} for d in names}
    parent = {d: d for d in names}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if len(grams[a] & grams[b]) >= LINK_MIN_SHARED:
                parent[find(a)] = find(b)
    comp: dict[str, list] = {}
    for d in names:
        comp.setdefault(find(d), []).append(d)
    return tuple(sorted(tuple(sorted(v)) for v in comp.values()))


@lru_cache(maxsize=None)
def split(lang: str) -> dict[str, tuple[str, ...]]:
    """Seeded split of the document groups: TGT gets groups in a random order until it has >= TARGET_MIN_WORDS."""
    docs = documents(lang)
    gs = list(groups(lang))
    order = [gs[int(i)] for i in rng_for(f"{POOL_SEED}|{lang}").permutation(len(gs))]
    tgt, n = [], 0
    for g in order:
        if n >= TARGET_MIN_WORDS:
            break
        tgt.extend(g)
        n += sum(len(docs[d]) for d in g)
    rep = [d for d in sorted(docs) if d not in set(tgt)]
    out = {"s17tgt": tuple(sorted(tgt)), "s17rep": tuple(rep)}
    for k, need in (("s17tgt", TARGET_MIN_WORDS), ("s17rep", REP_MIN_WORDS)):
        if sum(len(docs[d]) for d in out[k]) < need:
            raise ValueError(f"{lang} {k}: {sum(len(docs[d]) for d in out[k])} words < {need}")
    return out


@lru_cache(maxsize=None)
def pool_words(lang: str, source: str) -> tuple[str, ...]:
    """All words of a pool, documents in name order (for codebook statistics)."""
    if source not in SOURCES:
        raise ValueError(source)
    docs = documents(lang)
    return tuple(w for d in split(lang)[source] for w in docs[d])


def block(lang: str, source: str, n_words: int, rng) -> list[str]:
    """Random document order, random start, at most one wrap; error when the pool is smaller than n_words."""
    if source not in SOURCES:
        raise ValueError(source)
    docs = documents(lang)
    names = list(split(lang)[source])
    order = [names[int(i)] for i in rng.permutation(len(names))]
    words = [w for d in order for w in docs[d]]
    if len(words) < n_words:
        raise ValueError(f"pool {lang}/{source}: {len(words)} < {n_words} words")
    s = int(rng.integers(0, len(words)))
    return words[s:] + words[:s]


def describe() -> dict:
    out = {}
    for lang in L.LANGS:
        docs = documents(lang)
        sp = split(lang)
        out[lang] = {k: {"documents": list(v), "n_documents": len(v), "n_words": sum(len(docs[d]) for d in v)}
                     for k, v in sp.items()}
        out[lang]["n_groups"] = len(groups(lang))
        out[lang]["largest_group"] = max(len(g) for g in groups(lang))
    return out


def overlap_check(n: int = 8) -> dict:
    """Shared word n-grams between the REP and TGT pools of each language (copies of the same text in both)."""
    out = {}
    for lang in L.LANGS:
        grams = {}
        for src in SOURCES:
            w = pool_words(lang, src)
            grams[src] = {tuple(w[i:i + n]) for i in range(0, len(w) - n + 1)}
        out[lang] = len(grams["s17rep"] & grams["s17tgt"])
    return out


def as_array(words) -> np.ndarray:
    return np.array(words, dtype=object)
