"""Series 7 control corpora (R11 §1, §3.3): BANANA-V, MONO-LAT, NAI-L, truncation of controls to VMS sizes, and
pseudo-sections / pseudo-hands for corpora without them."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from functools import lru_cache

import numpy as np

from analysis import naibbe_l
from analysis.controls import banana, control_split, load_control, vms
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

SECTION_GROUPS = ["H", "S", "B", "P", "O"]
HAND_GROUPS = ["1", "2", "3", "4", "5", "X"]
N_TRAIN = 19_136
N_TEST = 15_690
TEXT_CONTROLS = ("LAT-R", "LAT-P", "ITA-V", "NAI-R", "NAI-L", "BANANA-V", "MONO-LAT")


def section_group(ln) -> str:
    return ln.section if ln.section in ("H", "S", "B", "P") else "O"


def hand_group(ln) -> str:
    return ln.hand if ln.hand in ("1", "2", "3", "4", "5") else "X"


@lru_cache(maxsize=None)
def vms_part(part: str, translit: str = "ZL3b") -> Corpus:
    name = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}[translit]
    return vms(part, name)


def banana_v(part: str, seed: int) -> Corpus:
    src = vms_part(part)
    return banana(src, rng_for(f"R11|BANANA-V|{part}|{seed}"), name=f"BANANA-V:{part}:{seed}")


def mono_permutation(alpha: list[str], label: str) -> dict[str, str]:
    rng = rng_for(label)
    perm = rng.permutation(len(alpha))
    return {a: alpha[int(perm[i])] for i, a in enumerate(alpha)}


def apply_mono(corpus: Corpus, mapping: dict[str, str], name: str) -> Corpus:
    new = []
    for ln in corpus.lines:
        new.append(tuple(t if t == UNK else "".join(mapping[c] for c in t) for t in ln.tokens))
    return corpus.with_tokens(new, name)


def truncate(corpus: Corpus, n_tokens: int, name: str) -> Corpus:
    """Whole paragraphs in reading order until the token count first reaches n_tokens."""
    keep = []
    cnt = 0
    cur = None
    for ln in corpus.lines:
        key = (ln.doc, ln.para_id)
        if key != cur:
            if cnt >= n_tokens:
                break
            cur = key
        keep.append(ln)
        cnt += sum(1 for t in ln.tokens if t != UNK)
    if cnt < n_tokens:
        pass                            # smaller corpus (e.g. LAT-P): kept whole, size reported by the caller
    return Corpus(name, keep)


def assign_pseudo_groups(corpus: Corpus, proportions: dict[str, float], field: str) -> Corpus:
    """Contiguous blocks of paragraphs with token shares close to `proportions` (order of the dict)."""
    paras: list[list] = []
    cur = None
    for ln in corpus.lines:
        key = (ln.doc, ln.para_id)
        if key != cur:
            paras.append([])
            cur = key
        paras[-1].append(ln)
    tot = sum(sum(1 for t in ln.tokens if t != UNK) for ln in corpus.lines)
    names = list(proportions)
    bounds = np.cumsum([proportions[g] for g in names]) * tot
    out = []
    acc = 0
    gi = 0
    for p in paras:
        while gi < len(names) - 1 and acc >= bounds[gi]:
            gi += 1
        for ln in p:
            out.append(replace(ln, **{field: names[gi]}))
        acc += sum(1 for ln in p for t in ln.tokens if t != UNK)
    return Corpus(corpus.name, out)


def group_shares(corpus: Corpus, group_fn, names: list[str]) -> dict[str, float]:
    c = Counter()
    for ln in corpus.lines:
        c[group_fn(ln)] += sum(1 for t in ln.tokens if t != UNK)
    tot = sum(c.values())
    return {g: c.get(g, 0) / tot for g in names if c.get(g, 0) > 0}


@lru_cache(maxsize=None)
def nai_l_full() -> Corpus:
    rules = naibbe_l.fit_edge_rules(vms_part("train"))
    return naibbe_l.build(load_control("NAI-R"), rules, name="NAI-L")


def control_part(code: str, part: str, seed: int = 1) -> Corpus:
    """TRAIN/TEST of a text control, truncated to VMS sizes, with pseudo-sections and pseudo-hands (R11 §3.3)."""
    n = N_TRAIN if part == "train" else N_TEST
    if code == "BANANA-V":
        c = banana_v(part, seed)
        return c                                                    # keeps the real VMS sections/hands of its pages
    if code == "NAI-L":
        base = control_split(nai_l_full(), part)
    elif code == "MONO-LAT":
        lat = load_control("LAT-R")
        alpha = sorted({ch for t in lat.tokens() for ch in t})
        base = control_split(apply_mono(lat, mono_permutation(alpha, "R11|MONO-LAT"), "MONO-LAT"), part)
    else:
        base = control_split(load_control(code), part)
    c = truncate(base, n, f"{code}:{part}")
    vref = vms_part(part)
    c = assign_pseudo_groups(c, group_shares(vref, section_group, SECTION_GROUPS), "section")
    c = assign_pseudo_groups(c, group_shares(vref, hand_group, HAND_GROUPS), "hand")
    return c


def shuffle_lines(corpus: Corpus, label: str) -> Corpus:
    rng = rng_for(label)
    new = []
    for ln in corpus.lines:
        t = list(ln.tokens)
        rng.shuffle(t)
        new.append(tuple(t))
    return corpus.with_tokens(new, f"{corpus.name}+SHUF")


def permute_page_labels(corpus: Corpus, field: str, label: str) -> Corpus:
    """Permute a page-level label (section or hand) among pages, keeping the per-page assignment counts."""
    rng = rng_for(label)
    pages = corpus.docs()
    lab = {}
    for ln in corpus.lines:
        lab.setdefault(ln.doc, getattr(ln, field))
    vals = [lab[p] for p in pages]
    perm = [vals[int(i)] for i in rng.permutation(len(vals))]
    newlab = dict(zip(pages, perm))
    return Corpus(corpus.name + f"+PERM-{field}", [replace(ln, **{field: newlab[ln.doc]}) for ln in corpus.lines])
