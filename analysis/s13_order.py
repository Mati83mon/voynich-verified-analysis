"""Series 13 (R17 B): order of the bifolia of quires M and T under the singulion hypothesis.

Every replicate of every null repeats the whole optimisation over the K! orders, so the statistic Z_gap is computed the
same way on the VMS, on the nulls without continuity (N1-N3) and on the synthetic collation with continuity (P1).
"""
from __future__ import annotations

import itertools
import math
import re
from collections import Counter, defaultdict

import numpy as np

from analysis import diplomatic as D
from analysis.corpus import UNK, Corpus
from analysis.paths import ROOT
from analysis.stats import rng_for

N_TOP = 50
N_REP = 1000
QUIRES = ("M", "T")
TEXTS = {"DANTE": "italian_dante_commedia.txt", "GESTA": "latin_gesta_romanorum.txt", "APICIUS": "latin_apicius.txt",
         "PLINY16": "latin_pliny_nh16_printed_lines.txt", "NAIBBE": "naibbe_greshko_nathist16_ciphertext.txt"}
N_DEU_TEXTS = 10
_WORD = re.compile(r"[^\W\d_]+")


# ------------------------------------------------------------------------------------------------------------------
# similarity
# ------------------------------------------------------------------------------------------------------------------
class Space:
    """TF-IDF space of one corpus of pages: the N_TOP most frequent types are removed; IDF = log(N pages / df)."""

    def __init__(self, pages: list[list[str]]):
        if len(pages) < 2:
            raise ValueError("a similarity space needs at least two pages")
        freq = Counter(w for p in pages for w in p)
        self.stop = {w for w, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:N_TOP]}
        df = Counter(w for p in pages for w in set(p) if w not in self.stop)
        n = len(pages)
        self.idf = {w: math.log(n / c) for w, c in df.items()}

    def vec(self, page: list[str]) -> dict:
        c = Counter(w for w in page if w not in self.stop)
        v = {w: k * self.idf.get(w, 0.0) for w, k in c.items()}
        norm = math.sqrt(sum(x * x for x in v.values()))
        return {w: x / norm for w, x in v.items()} if norm > 0 else {}

    def types(self, page: list[str]) -> set:
        return {w for w in page if w not in self.stop}


def cosine(a: dict, b: dict) -> float:
    if len(a) > len(b):
        a, b = b, a
    return float(sum(x * b.get(w, 0.0) for w, x in a.items()))


def jaccard(a: set, b: set) -> float:
    u = a | b
    return len(a & b) / len(u) if u else 0.0


def transition_matrix(space: Space, blocks: list[list[list[str]]], measure: str) -> np.ndarray:
    """T[i, j] = similarity(last page of block i, first page of block j)."""
    k = len(blocks)
    T = np.zeros((k, k))
    for i in range(k):
        for j in range(k):
            if i == j:
                continue
            a, b = blocks[i][-1], blocks[j][0]
            T[i, j] = cosine(space.vec(a), space.vec(b)) if measure == "S1" else jaccard(space.types(a), space.types(b))
    return T


_PERMS: dict[int, np.ndarray] = {}


def perms(k: int) -> np.ndarray:
    if k not in _PERMS:
        _PERMS[k] = np.array(list(itertools.permutations(range(k))), dtype=np.int16)
    return _PERMS[k]


def order_scores(T: np.ndarray) -> np.ndarray:
    P = perms(T.shape[0])
    return T[P[:, :-1], P[:, 1:]].mean(1)


def z_gap(T: np.ndarray) -> float:
    s = order_scores(T)
    sd = float(s.std())
    return float((s.max() - s.mean()) / sd) if sd > 0 else 0.0


def kendall_distance(a, b) -> int:
    pos = {x: i for i, x in enumerate(b)}
    seq = [pos[x] for x in a]
    return sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])


def describe(T: np.ndarray, current: tuple, other: dict) -> dict:
    s = order_scores(T)
    P = perms(T.shape[0])
    best = tuple(int(x) for x in P[int(np.argmax(s))])
    idx = {tuple(int(x) for x in p): i for i, p in enumerate(P)}

    def rank(o):
        return int(1 + np.sum(s > s[idx[tuple(o)]]))
    out = {"z_gap": z_gap(T), "best": list(best), "score_best": float(s.max()), "score_mean": float(s.mean()),
           "score_sd": float(s.std()), "current_rank": rank(current), "current_score": float(s[idx[tuple(current)]]),
           "n_orders": int(s.size)}
    for name, o in other.items():
        out[f"{name}_rank"] = rank(o)
        out[f"{name}_score"] = float(s[idx[tuple(o)]])
        out[f"{name}_kendall_to_best"] = kendall_distance(best, o)
    return out


# ------------------------------------------------------------------------------------------------------------------
# VMS
# ------------------------------------------------------------------------------------------------------------------
def vms_pages(corpus: Corpus) -> dict[str, list[str]]:
    pages: dict[str, list[str]] = defaultdict(list)
    for ln in corpus.lines:
        pages[ln.folio].extend(t for t in ln.tokens if t != UNK)
    return dict(pages)


def ld_orders(u: dict) -> dict:
    data = __import__("json").loads((ROOT / "data/codicology/layfield_davis_2026.json").read_text(encoding="utf-8"))
    out = {}
    for q, v in data["quires"].items():
        lab = {bf.label: bid for bid, bf in u["bifolia"].items() if bf.quire == q}
        cur = [bid for bid, _ in sorted(((b, int(u["bifolia"][b].number)) for b in lab.values()), key=lambda x: x[1])]
        if [lab[x] for x in v["current"]] != cur:
            raise RuntimeError(f"current order of quire {q} in the paper does not match ZL3b $B numbering")
        out[q] = {"current": cur, **{k: [lab[x] for x in v[k]] for k in ("proposed_best", "proposed_second") if k in v}}
    return out


def vms_quire(u: dict, pages: dict, space: Space, q: str, measure: str) -> dict:
    o = ld_orders(u)[q]
    cur = o["current"]
    blocks = [[pages[p] for p in u["bifolia"][b].pages] for b in cur]
    T = transition_matrix(space, blocks, measure)
    other = {k: [cur.index(b) for b in o[k]] for k in ("proposed_best", "proposed_second") if k in o}
    d = describe(T, tuple(range(len(cur))), other)
    d["bifolia_current"] = cur
    d["best_bifolia"] = [cur[i] for i in d["best"]]
    d["best_labels"] = [u["bifolia"][cur[i]].label for i in d["best"]]
    d["hands"] = sorted({u["bifolia"][b].hand for b in cur})
    return d


def n1_pool(u: dict, q: str) -> list[str]:
    out = []
    for bid, bf in u["bifolia"].items():
        if bf.quire == q or len(bf.pages) < 2:
            continue
        if bf.stratum.split("/")[1] == "B":
            out.append(bid)
    return sorted(out)


def n1(u: dict, pages: dict, space: Space, q: str, k: int, measure: str, n: int = N_REP) -> list[float]:
    pool = n1_pool(u, q)
    if len(pool) < k:
        raise ValueError(f"N1 pool for {q} has {len(pool)} < {k} bifolia")
    out = []
    for i in range(n):
        rng = rng_for(f"S13-N1|{q}|{measure}|{i}")
        pick = [pool[j] for j in rng.choice(len(pool), size=k, replace=False)]
        out.append(z_gap(transition_matrix(space, [[pages[p] for p in u["bifolia"][b].pages] for b in pick], measure)))
    return out


# ------------------------------------------------------------------------------------------------------------------
# control texts: continuous streams (VMS page lengths) and German diplomatic manuscripts (real pages)
# ------------------------------------------------------------------------------------------------------------------
def text_words(code: str) -> list[str]:
    raw = (ROOT / "data/controls/sources" / TEXTS[code]).read_text(encoding="utf-8")
    return _WORD.findall(raw.lower())


def quire_page_lengths(u: dict, pages: dict, q: str) -> list[list[int]]:
    cur = ld_orders(u)[q]["current"]
    return [[len(pages[p]) for p in u["bifolia"][b].pages] for b in cur]


class Stream:
    """A continuous text cut into pages whose lengths cycle through the page lengths of the target quire."""

    def __init__(self, code: str, lengths: list[list[int]]):
        self.code = code
        self.words = text_words(code)
        self.lengths = lengths
        self.block_sizes = [sum(b) for b in lengths]
        flat = [x for b in lengths for x in b]
        grid, pos, i = [], 0, 0
        while pos + flat[i % len(flat)] <= len(self.words):
            grid.append(self.words[pos:pos + flat[i % len(flat)]])
            pos += flat[i % len(flat)]
            i += 1
        self.space = Space(grid)

    def eligible(self) -> bool:
        k = len(self.lengths)
        return len(self.words) >= (2 * k - 1) * max(self.block_sizes)

    def block(self, j: int, start: int) -> list[list[str]]:
        out, pos = [], start
        for ln in self.lengths[j]:
            out.append(self.words[pos:pos + ln])
            pos += ln
        return out

    def continuous(self, rng) -> list[list[list[str]]]:
        total = sum(self.block_sizes)
        start = int(rng.integers(0, len(self.words) - total + 1))
        out, pos = [], start
        for j in range(len(self.lengths)):
            out.append(self.block(j, pos))
            pos += self.block_sizes[j]
        return out

    def disjoint(self, rng) -> list[list[list[str]]]:
        starts = place(self.block_sizes, len(self.words), max(self.block_sizes), rng)
        return [self.block(j, st) for j, st in enumerate(starts)]


def place(sizes: list[int], total: int, gap: int, rng) -> list[int]:
    """Uniform random placement of labelled blocks of the given sizes in [0, total) with at least `gap` units between
    consecutive blocks (stars and bars over the free space, random order of the blocks). Same distribution as drawing
    every start uniformly and rejecting overlapping or too-close placements."""
    k = len(sizes)
    slack = total - sum(sizes) - (k - 1) * gap
    if slack < 0:
        raise ValueError("blocks do not fit with the required gaps")
    bars = sorted(int(x) for x in rng.choice(slack + k, size=k, replace=False))
    parts = [bars[0]] + [bars[i] - bars[i - 1] - 1 for i in range(1, k)] + [slack + k - 1 - bars[-1]]
    order = [int(x) for x in rng.permutation(k)]
    starts = [0] * k
    pos = parts[0]
    for idx, j in enumerate(order):
        starts[j] = pos
        pos += sizes[j] + parts[idx + 1] + (gap if idx < k - 1 else 0)
    return starts


class Manuscript:
    """A German diplomatic manuscript with its real pages (page_index order)."""

    def __init__(self, ms: str):
        c = D.ms_corpus(ms, "all")
        by: dict[int, list[str]] = defaultdict(list)
        for ln in c.lines:
            by[D.page_index(ln)].extend(t for t in ln.tokens if t != UNK)
        self.ms = ms
        self.pages = [by[i] for i in sorted(by) if by[i]]

    def block(self, start: int) -> list[list[str]]:
        return self.pages[start:start + 4]


def deu_manuscripts() -> list[Manuscript]:
    return [Manuscript(m) for m in sorted(D.registry()) if m.startswith("deu")]


def deu_space(mss: list[Manuscript]) -> Space:
    return Space([p for m in mss for p in m.pages])


def deu_eligible(mss: list[Manuscript], k: int) -> list[Manuscript]:
    ok = [m for m in mss if len(m.pages) >= 4 * (2 * k - 1)]
    return sorted(ok, key=lambda m: (-len(m.pages), m.ms))[:N_DEU_TEXTS]


def deu_continuous(m: Manuscript, k: int, rng) -> list[list[list[str]]]:
    start = int(rng.integers(0, len(m.pages) - 4 * k + 1))
    return [m.block(start + 4 * j) for j in range(k)]


def deu_disjoint(m: Manuscript, k: int, rng) -> list[list[list[str]]]:
    starts = place([4] * k, len(m.pages), 4, rng)
    return [m.block(st) for st in starts]


def deu_different(mss: list[Manuscript], k: int, rng) -> list[list[list[str]]]:
    pool = [m for m in mss if len(m.pages) >= 4]
    pick = rng.choice(len(pool), size=k, replace=False)
    out = []
    for j in pick:
        m = pool[int(j)]
        s = int(rng.integers(0, len(m.pages) - 4 + 1))
        out.append(m.block(s))
    return out


def p_upper(null: list[float], obs: float) -> float:
    return (1 + sum(1 for x in null if x >= obs - 1e-12)) / (1 + len(null))


def power(cont: list[float], null: list[float], q: float = 0.975) -> float:
    thr = float(np.quantile(null, q))
    return float(np.mean([x > thr for x in cont]))


def conjoint_vs_facing(u: dict, pages: dict, space: Space, measure: str) -> dict:
    """B7: similarity of conjoint pages (Xv, Yr) vs facing pages across bifolia in the current (nested) binding."""
    by_q: dict[str, list] = defaultdict(list)
    for bid, bf in u["bifolia"].items():
        by_q[bf.quire].append(bf)
    sim = (lambda a, b: cosine(space.vec(pages[a]), space.vec(pages[b]))) if measure == "S1" else \
        (lambda a, b: jaccard(space.types(pages[a]), space.types(pages[b])))
    out = {}
    for q, bfs in sorted(by_q.items()):
        if len(bfs) < 3:
            continue
        conj = []
        for bf in bfs:
            if len(bf.leaves) == 2 and f"f{bf.leaves[0]}v" in pages and f"f{bf.leaves[1]}r" in pages:
                conj.append((sim(f"f{bf.leaves[0]}v", f"f{bf.leaves[1]}r"), bf.hand))
        leaf_bif = {leaf: bf.id for bf in bfs for leaf in bf.leaves}
        hand = {bf.id: bf.hand for bf in bfs}
        leaves = sorted(leaf_bif)
        facing = []
        for a, b in zip(leaves[:-1], leaves[1:]):
            pa, pb = f"f{a}v", f"f{b}r"
            if leaf_bif[a] != leaf_bif[b] and pa in pages and pb in pages and hand[leaf_bif[a]] == hand[leaf_bif[b]]:
                facing.append(sim(pa, pb))
        if conj and facing:
            out[q] = {"conjoint_mean": float(np.mean([c for c, _ in conj])), "n_conjoint": len(conj),
                      "facing_same_hand_mean": float(np.mean(facing)), "n_facing": len(facing),
                      "diff": float(np.mean([c for c, _ in conj]) - np.mean(facing))}
    return out
