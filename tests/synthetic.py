"""Synthetic corpora with known, planted effects - used by the unit tests to prove that every
statistic (a) detects the effect it is meant to detect and (b) stops detecting it when the input is random."""
from __future__ import annotations

import numpy as np

from analysis.corpus import Corpus, Line

BASE_ALPHABET = "acdehilnorsmptkf"  # no y: the only y-initial words are the explicit interior_y_words


def _word(rng, lo=3, hi=7, alphabet=BASE_ALPHABET) -> str:
    n = int(rng.integers(lo, hi + 1))
    return "".join(rng.choice(list(alphabet), size=n))


def vocabulary(rng, size: int, alphabet=BASE_ALPHABET) -> tuple[list[str], np.ndarray]:
    words = []
    seen = set()
    while len(words) < size:
        w = _word(rng, alphabet=alphabet)
        if w not in seen:
            seen.add(w)
            words.append(w)
    p = 1.0 / np.arange(1, size + 1) ** 1.05
    return words, p / p.sum()


def make_corpus(seed: int, n_paras: int = 240, paras_per_doc: int = 4, lines_per_para=(3, 8),
                line_len=(4, 12), vocab_size: int = 500, prefix_y: float = 0.0, final_m: float = 0.0,
                gallows_para: float = 0.0, positional_vocab: float = 0.0, interior_y_words: int = 30,
                juncture: bool = False, section_signal: float = 0.0, name: str = "SYN") -> Corpus:
    """Build a corpus of paragraphs/lines.

    prefix_y          probability that the first token of a non-paragraph-initial line gets a 'y' prepended
    final_m           probability that the last glyph of a line-final token is replaced by 'm'
    gallows_para      probability that the first token of a paragraph gets one of p,t,k,f prepended
    positional_vocab  probability that a line-initial token is drawn from a separate 60-word vocabulary
                      (same alphabet, no shared first glyph: a purely lexical positional effect)
    interior_y_words  number of vocabulary words that genuinely start with 'y' (appear anywhere)
    juncture          inside a line the next word's first glyph copies the previous word's last glyph (p=0.6);
                      across a line break it does not
    section_signal    probability that a token is drawn from its section's private 80-word vocabulary
                      (docs cycle through sections H, B, S; language B)
    """
    rng = np.random.default_rng(seed)
    words, p = vocabulary(rng, vocab_size)
    ywords = ["y" + _word(rng, 2, 5) for _ in range(interior_y_words)]
    words = words + ywords
    p = np.concatenate([p * 0.97, np.full(len(ywords), 0.03 / max(1, len(ywords)))])
    p = p / p.sum()
    pos_words, pos_p = vocabulary(np.random.default_rng(seed + 1000), 60)
    main = set(words)
    keep = [i for i, w in enumerate(pos_words) if w not in main]
    pos_words = [pos_words[i] for i in keep]
    pos_p = pos_p[keep] / pos_p[keep].sum()
    sec_vocab = {s: vocabulary(np.random.default_rng(seed + 2000 + i), 80)[0] for i, s in enumerate("HBS")}
    by_first: dict[str, list[int]] = {}
    for i, w in enumerate(words):
        by_first.setdefault(w[0], []).append(i)

    def draw(prev: str | None, section: str) -> str:
        if section_signal and rng.random() < section_signal:
            v = sec_vocab[section]
            return v[int(rng.integers(len(v)))]
        if juncture and prev is not None and rng.random() < 0.6:
            cand = by_first.get(prev[-1])
            if cand:
                q = p[cand] / p[cand].sum()
                return words[cand[int(rng.choice(len(cand), p=q))]]
        return words[int(rng.choice(len(words), p=p))]

    lines: list[Line] = []
    for k in range(n_paras):
        doc_idx = k // paras_per_doc
        doc = f"f{doc_idx + 1}r"
        section = "HBS"[doc_idx % 3]
        n_lines = int(rng.integers(lines_per_para[0], lines_per_para[1] + 1))
        for j in range(n_lines):
            n = int(rng.integers(line_len[0], line_len[1] + 1))
            toks: list[str] = []
            prev = None
            for i in range(n):
                w = draw(prev, section)
                if i == 0 and positional_vocab and rng.random() < positional_vocab:
                    w = pos_words[int(rng.choice(len(pos_words), p=pos_p))]
                toks.append(w)
                prev = w
            if j > 0 and prefix_y and rng.random() < prefix_y:
                toks[0] = "y" + toks[0]
            if j == 0 and gallows_para and rng.random() < gallows_para:
                toks[0] = "ptkf"[int(rng.integers(4))] + toks[0]
            if final_m and rng.random() < final_m:
                toks[-1] = toks[-1][:-1] + "m"
            lines.append(Line(corpus=name, doc=doc, line_id=f"{doc}.{k}.{j}", tokens=tuple(toks), para_id=k,
                              para_start=j == 0, para_end=j == n_lines - 1, section=section, language="B",
                              hand="2"))
    return Corpus(name, lines)


def split_docs(corpus: Corpus) -> tuple[Corpus, Corpus]:
    """Alternate documents into train/test (the synthetic analogue of the folio split)."""
    docs = corpus.docs()
    tr = set(docs[0::2])
    return (corpus.filter(lambda ln: ln.doc in tr, name=corpus.name + ":train"),
            corpus.filter(lambda ln: ln.doc not in tr, name=corpus.name + ":test"))


def banana_corpus(seed: int, like: Corpus) -> Corpus:
    """Every token replaced by 'banana'-style random strings of the same length (uniform letters a-z)."""
    rng = np.random.default_rng(seed)
    new = [tuple("".join(rng.choice(list("abcdefghijklmnopqrstuvwxyz"), size=len(t))) for t in ln.tokens)
           for ln in like.lines]
    return like.with_tokens(new, like.name + "+banana")
