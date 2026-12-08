"""Series 13 (R17 §1, A1, A4, A5): codicological units of the VMS from the ZL3b page variables, and the splits built on them.

Units: page stem (f67v1, f67v2 -> f67v, as `Line.folio`), leaf (f67), bifolium ($Q, $B). The hand of a bifolium is the most
frequent $H over its pages; the stratum of a bifolium (or leaf) is ($I section, $L language) of its first page with text,
exactly as the 1912 split uses the first page of a folio side.
"""
from __future__ import annotations

import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from analysis.corpus import Corpus, folio_metadata

_STEM = re.compile(r"^(f\d+[rv])\d*$")
SEED_BIFOLIUM = 2027
SEED_LEAF = 2028
SEED_FOLDS = 2029
K_FOLDS = 5


def page_key(stem: str) -> tuple[int, int]:
    return int(stem[1:-1]), 0 if stem[-1] == "r" else 1


@dataclass(frozen=True)
class Bifolium:
    quire: str
    number: str
    leaves: tuple[int, ...]        # leaf numbers, ascending (outer folio first)
    pages: tuple[str, ...]         # page stems with text, in singulion reading order (Xr, Xv, Yr, Yv)
    hand: str
    stratum: str

    @property
    def id(self) -> str:
        return f"{self.quire}{self.number}"

    @property
    def label(self) -> str:
        return "|".join(str(x) for x in self.leaves)


def units(corpus: Corpus) -> dict:
    """Page stem -> (quire, bifolium number, leaf) and the bifolia of the corpus (pages with text only)."""
    meta = folio_metadata()
    stem_meta: dict[str, tuple[str, str]] = {}
    hands: dict[str, Counter] = defaultdict(Counter)
    for page, v in meta.items():
        m = _STEM.match(page)
        if m is None:
            continue
        stem = m.group(1)
        qb = (v.get("Q"), v.get("B"))
        if None in qb:
            raise ValueError(f"page {page} has no $Q/$B")
        if stem in stem_meta and stem_meta[stem] != qb:
            raise ValueError(f"inconsistent $Q/$B for {stem}")
        stem_meta[stem] = qb
        if v.get("H"):
            hands[f"{qb[0]}{qb[1]}"][v["H"]] += 1
    first_meta: dict[str, tuple[str, str]] = {}
    for ln in corpus.lines:
        first_meta.setdefault(ln.folio, (ln.section, ln.language))
    missing = sorted(set(first_meta) - set(stem_meta))
    if missing:
        raise ValueError(f"pages without codicological metadata: {missing}")
    by_bif: dict[tuple[str, str], list[str]] = defaultdict(list)
    for stem in first_meta:
        by_bif[stem_meta[stem]].append(stem)
    bifolia = {}
    for (q, b), pages in by_bif.items():
        pages = sorted(pages, key=page_key)
        leaves = tuple(sorted({page_key(p)[0] for p in pages}))
        all_leaves = tuple(sorted({page_key(s)[0] for s, qb in stem_meta.items() if qb == (q, b)}))
        sec, lang = first_meta[pages[0]]
        hc = hands[f"{q}{b}"]
        hand = sorted(hc.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if hc else "?"
        bifolia[f"{q}{b}"] = Bifolium(q, b, all_leaves if len(all_leaves) >= len(leaves) else leaves, tuple(pages),
                                      hand, f"{sec}/{lang}")
    page_bif = {p: bid for bid, bf in bifolia.items() for p in bf.pages}
    leaf_of = {p: page_key(p)[0] for p in first_meta}
    return {"bifolia": bifolia, "page_bifolium": page_bif, "page_leaf": leaf_of, "first_meta": first_meta}


def _stratified(groups: dict[str, list[str]], strata: dict[str, str], rng: random.Random, sort_key) -> tuple[list, list]:
    by: dict[str, list[str]] = defaultdict(list)
    for g in groups:
        by[strata[g]].append(g)
    train, test = [], []
    for key in sorted(by):
        gs = sorted(by[key], key=sort_key)
        rng.shuffle(gs)
        k = len(gs) // 2
        test.extend(gs[:k])
        train.extend(gs[k:])
    return train, test


def split(u: dict, unit: str, seed) -> dict:
    """Stratified 50/50 split of bifolia or leaves (the 1912 procedure applied to the unit). Returns page stems."""
    rng = random.Random(seed)
    if unit == "bifolium":
        groups = {bid: list(bf.pages) for bid, bf in u["bifolia"].items()}
        strata = {bid: bf.stratum for bid, bf in u["bifolia"].items()}
        key = lambda g: (u["bifolia"][g].quire, int(u["bifolia"][g].number))  # noqa: E731
    elif unit == "leaf":
        groups = defaultdict(list)
        for p, leaf in u["page_leaf"].items():
            groups[str(leaf)].append(p)
        groups = {g: sorted(ps, key=page_key) for g, ps in groups.items()}
        strata = {g: "/".join(u["first_meta"][ps[0]]) for g, ps in groups.items()}
        key = lambda g: int(g)  # noqa: E731
    elif unit == "page":
        groups = {p: [p] for p in u["first_meta"]}
        strata = {p: "/".join(u["first_meta"][p]) for p in u["first_meta"]}
        key = page_key
    else:
        raise ValueError(unit)
    tr_g, te_g = _stratified(groups, strata, rng, key)
    tr = sorted((p for g in tr_g for p in groups[g]), key=page_key)
    te = sorted((p for g in te_g for p in groups[g]), key=page_key)
    if set(tr) & set(te):
        raise RuntimeError("split overlaps")
    return {"unit": unit, "seed": seed if isinstance(seed, int) else str(seed), "train": tr, "test": te,
            "n_groups_train": len(tr_g), "n_groups_test": len(te_g)}


def folds(u: dict, k: int = K_FOLDS, seed: int = SEED_FOLDS) -> list[dict]:
    """Stratified K-fold over bifolia: inside each stratum the shuffled bifolia are dealt round-robin to the folds."""
    rng = random.Random(seed)
    by: dict[str, list[str]] = defaultdict(list)
    for bid, bf in u["bifolia"].items():
        by[bf.stratum].append(bid)
    assign: dict[str, int] = {}
    offset = 0
    for key in sorted(by):
        gs = sorted(by[key], key=lambda g: (u["bifolia"][g].quire, int(u["bifolia"][g].number)))
        rng.shuffle(gs)
        for i, g in enumerate(gs):
            assign[g] = (offset + i) % k
        offset += len(gs)
    out = []
    for f in range(k):
        te = sorted((p for g, a in assign.items() if a == f for p in u["bifolia"][g].pages), key=page_key)
        tr = sorted((p for g, a in assign.items() if a != f for p in u["bifolia"][g].pages), key=page_key)
        out.append({"unit": "bifolium-fold", "fold": f, "train": tr, "test": te})
    return out


def hand_folds(u: dict) -> list[dict]:
    out = []
    for h in sorted({bf.hand for bf in u["bifolia"].values()}):
        te = sorted((p for bf in u["bifolia"].values() if bf.hand == h for p in bf.pages), key=page_key)
        tr = sorted((p for bf in u["bifolia"].values() if bf.hand != h for p in bf.pages), key=page_key)
        out.append({"unit": "hand-out", "hand": h, "train": tr, "test": te})
    return out


def subcorpus(full: Corpus, pages: list[str], name: str) -> Corpus:
    keep = set(pages)
    out = full.filter(lambda ln: ln.folio in keep, name=name)
    if not out.lines:
        raise RuntimeError(f"no lines for {name}")
    return out


def leaves_split_across(train: list[str], test: list[str], u: dict, level: str) -> int:
    """Number of leaves (level='leaf') or bifolia (level='bifolium') with pages on both sides of a split."""
    key = (lambda p: u["page_leaf"][p]) if level == "leaf" else (lambda p: u["page_bifolium"][p])
    a, b = {key(p) for p in train}, {key(p) for p in test}
    return len(a & b)
