"""Negative-control transformations and loaders for the pre-registered control corpora.

NULL-SHUF  tokens permuted inside every line (destroys position, keeps everything else)
BANANA     every token replaced by a random string of the same length drawn from the glyph
           unigram distribution of the input (destroys all structure except line/word lengths)
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus, load_line_file, load_ivtff
from analysis.split import split_corpus

CONTROL_FILES = {
    "LAT-R": "lat_r.tsv",
    "LAT-P": "lat_p.tsv",
    "ITA-V": "ita_v.tsv",
    "NAI-P": "nai_p.tsv",
    "NAI-V": "nai_v.tsv",
    "NAI-R": "nai_r.tsv",
}
NAIBBE_CONTROLS = ("NAI-P", "NAI-V", "NAI-R")


def shuffle_within_lines(corpus: Corpus, rng: np.random.Generator, name: str | None = None) -> Corpus:
    new = []
    for ln in corpus.lines:
        toks = list(ln.tokens)
        rng.shuffle(toks)
        new.append(tuple(toks))
    return corpus.with_tokens(new, name or f"{corpus.name}+NULL-SHUF")


def glyph_distribution(corpus: Corpus) -> tuple[list[str], np.ndarray]:
    c = Counter(ch for t in corpus.tokens() for ch in t)
    if not c:
        raise ValueError("corpus has no glyphs")
    glyphs = sorted(c)
    p = np.array([c[g] for g in glyphs], dtype=float)
    return glyphs, p / p.sum()


def banana(corpus: Corpus, rng: np.random.Generator, name: str | None = None) -> Corpus:
    glyphs, p = glyph_distribution(corpus)
    garr = np.array(glyphs)
    new = []
    for ln in corpus.lines:
        toks = []
        for t in ln.tokens:
            if t == UNK:
                toks.append(UNK)
            else:
                toks.append("".join(garr[rng.choice(len(glyphs), size=len(t), p=p)]))
        new.append(tuple(toks))
    return corpus.with_tokens(new, name or f"{corpus.name}+BANANA")


def reline(tokens: list[str], line_lengths: list[int], para_sizes: list[int], rng: np.random.Generator,
           name: str, doc_prefix: str = "r") -> Corpus:
    """Cut a token stream into paragraphs/lines whose sizes are sampled from empirical distributions."""
    from analysis.corpus import lines_from_token_lists
    if not line_lengths or not para_sizes:
        raise ValueError("empty length distributions")
    lens = np.array(line_lengths)
    paras = np.array(para_sizes)
    out: list[list[list[str]]] = []
    i = 0
    n = len(tokens)
    while i < n:
        k = int(paras[rng.integers(len(paras))])
        para = []
        for _ in range(k):
            m = int(lens[rng.integers(len(lens))])
            if i >= n:
                break
            para.append(tokens[i:i + m])
            i += m
        if para:
            out.append(para)
    return lines_from_token_lists(name, out, doc=doc_prefix)


def vms_length_distributions(train: Corpus) -> tuple[list[int], list[int]]:
    line_lengths = [len(ln) for ln in train.lines]
    para_sizes = list(Counter((ln.doc, ln.para_id) for ln in train.lines).values())
    return line_lengths, para_sizes


def load_control(code: str) -> Corpus:
    if code not in CONTROL_FILES:
        raise KeyError(f"unknown control {code!r}; known: {sorted(CONTROL_FILES)}")
    c = load_line_file(CONTROL_FILES[code])
    c.name = code
    return c


def control_split(corpus: Corpus, part: str) -> Corpus:
    """Pre-registered split for controls: even paragraph index -> TRAIN, odd -> TEST."""
    if part not in ("train", "test"):
        raise ValueError(part)
    want = 0 if part == "train" else 1
    return corpus.filter(lambda ln: ln.para_id % 2 == want, name=f"{corpus.name}:{part}")


def vms(part: str, translit: str = "ZL3b-n.txt", uncertain_space: str = "space") -> Corpus:
    full = load_ivtff(translit, units="P", uncertain_space=uncertain_space,
                      corpus_name="VMS" if translit.startswith("ZL") else "VMS-IT2a")
    return split_corpus(full, part)
