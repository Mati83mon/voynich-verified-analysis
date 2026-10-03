"""Part D (R11 §5.3–5.4): features F1–F16 and the posterior-predictive decision rule.

A sample is an analysis.corpus.Corpus (lines with tokens, paragraph ids, section and hand labels). Glyph = character.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np
from rapidfuzz.distance import Levenshtein
from rapidfuzz.process import cdist

from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

FEATURES = tuple(f"F{i}" for i in range(1, 17))
FEATURE_NAMES = {
    "F1": "średnia długość tokenu", "F2": "odch. std. długości tokenu", "F3": "h1 (entropia unigramów glifów)",
    "F4": "h2 (entropia warunkowa glifu w słowie)", "F5": "nachylenie Zipfa", "F6": "TTR 10 000 tokenów",
    "F7": "udział hapaksów", "F8": "powtórzenia sąsiednie w wierszu", "F9": "efekt początku wiersza (JSD)",
    "F10": "efekt końca wiersza (JSD)", "F11": "nadwyżkowa MI przez granicę słów w wierszu",
    "F12": "F11 minus nadwyżkowa MI przez granicę wiersza (reset)", "F13": "V Craméra sekcja × typ",
    "F14": "V Craméra ręka × typ", "F15": "gęstość wariantów (sąsiad Levenshtein = 1)",
    "F16": "lokalne podobieństwo (kopiowanie)"}
N_SHUF = 20
N_LOCAL_RESAMPLE = 5
MIN_WIN = 13
MIN_MARGIN = 2


def _entropy(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum(v / n * math.log2(v / n) for v in counter.values() if v > 0)


def _jsd(a: Counter, b: Counter) -> float:
    keys = set(a) | set(b)
    na, nb = sum(a.values()), sum(b.values())
    if na == 0 or nb == 0:
        raise ValueError("empty distribution in JSD")
    pa = np.array([a.get(k, 0) / na for k in keys])
    pb = np.array([b.get(k, 0) / nb for k in keys])
    m = 0.5 * (pa + pb)

    def kl(p, q):
        s = p > 0
        return float(np.sum(p[s] * np.log2(p[s] / q[s])))
    return 0.5 * kl(pa, m) + 0.5 * kl(pb, m)


def _mi(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) == 0:
        raise ValueError("no pairs for MI")
    xs, xi = np.unique(x, return_inverse=True)
    ys, yi = np.unique(y, return_inverse=True)
    joint = np.zeros((len(xs), len(ys)))
    np.add.at(joint, (xi, yi), 1.0)
    joint /= joint.sum()
    px = joint.sum(axis=1, keepdims=True)
    py = joint.sum(axis=0, keepdims=True)
    nz = joint > 0
    return float(np.sum(joint[nz] * np.log2(joint[nz] / (px @ py)[nz])))


def _paragraphs(c: Corpus) -> list[list]:
    out: list[list] = []
    cur = None
    for ln in c.lines:
        key = (ln.doc, ln.para_id)
        if key != cur:
            out.append([])
            cur = key
        out[-1].append(ln)
    return out


def _cramers_v(labels: list[str], words: list[str], min_count: int = 5) -> float:
    cnt = Counter(words)
    keep = [i for i, w in enumerate(words) if cnt[w] >= min_count]
    if not keep:
        raise ValueError("no types with frequency >= min_count")
    labs = sorted({labels[i] for i in keep})
    types = sorted({words[i] for i in keep})
    if len(labs) < 2:
        return 0.0
    li = {l: i for i, l in enumerate(labs)}
    ti = {t: i for i, t in enumerate(types)}
    tab = np.zeros((len(labs), len(types)))
    for i in keep:
        tab[li[labels[i]], ti[words[i]]] += 1
    n = tab.sum()
    exp = tab.sum(axis=1, keepdims=True) @ tab.sum(axis=0, keepdims=True) / n
    chi2 = float(np.sum((tab - exp) ** 2 / exp))
    return math.sqrt(chi2 / (n * (min(tab.shape) - 1)))


def features(c: Corpus, label: str) -> dict[str, float]:
    """F1–F16 of a sample; `label` seeds the shuffles of F11/F12/F16."""
    rng = rng_for(f"R11|D|feat|{label}")
    toks = [t for ln in c.lines for t in ln.tokens if t != UNK]
    if len(toks) < 1000:
        raise ValueError(f"sample too small: {len(toks)} tokens")
    lens = np.array([len(t) for t in toks], dtype=float)
    f = {"F1": float(lens.mean()), "F2": float(lens.std())}
    g1 = Counter(ch for t in toks for ch in t)
    f["F3"] = _entropy(g1)
    bi = Counter((a, b) for t in toks for a, b in zip(t, t[1:]))
    first = Counter()
    for (a, _b), v in bi.items():
        first[a] += v
    nb = sum(bi.values())
    f["F4"] = -sum(v / nb * math.log2(v / first[a]) for (a, _b), v in bi.items()) if nb else 0.0
    freq = Counter(toks)
    fr = np.array(sorted(freq.values(), reverse=True), dtype=float)
    r = min(500, len(fr))
    f["F5"] = float(np.polyfit(np.log10(np.arange(1, r + 1)), np.log10(fr[:r]), 1)[0])
    first10 = toks[:10_000]
    f["F6"] = len(set(first10)) / len(first10)
    f["F7"] = sum(1 for v in freq.values() if v == 1) / len(freq)
    # within-line adjacent pairs
    pairs_rep = []
    xa, ya = [], []
    init_g, noninit_g, fin_g, nonfin_g = Counter(), Counter(), Counter(), Counter()
    lines_tok = []
    for ln in c.lines:
        t = list(ln.tokens)
        lines_tok.append(t)
        for a, b in zip(t, t[1:]):
            if a != UNK and b != UNK:
                pairs_rep.append(a == b)
                xa.append(a[-1])
                ya.append(b[0])
        if len(t) >= 2:
            for j, w in enumerate(t):
                if w == UNK:
                    continue
                if j == 0:
                    init_g[w[0]] += 1
                else:
                    noninit_g[w[0]] += 1
                if j == len(t) - 1:
                    fin_g[w[-1]] += 1
                else:
                    nonfin_g[w[-1]] += 1
    f["F8"] = float(np.mean(pairs_rep))
    f["F9"] = _jsd(init_g, noninit_g)
    f["F10"] = _jsd(fin_g, nonfin_g)
    mi_w = _mi(np.array(xa), np.array(ya))
    shuf = []
    for _ in range(N_SHUF):
        sx, sy = [], []
        for t in lines_tok:
            u = list(t)
            rng.shuffle(u)
            for a, b in zip(u, u[1:]):
                if a != UNK and b != UNK:
                    sx.append(a[-1])
                    sy.append(b[0])
        shuf.append(_mi(np.array(sx), np.array(sy)))
    f["F11"] = mi_w - float(np.mean(shuf))
    ax, ay = [], []
    for p in _paragraphs(c):
        for l1, l2 in zip(p, p[1:]):
            if l1.tokens and l2.tokens and l1.tokens[-1] != UNK and l2.tokens[0] != UNK:
                ax.append(l1.tokens[-1][-1])
                ay.append(l2.tokens[0][0])
    ax, ay = np.array(ax), np.array(ay)
    mi_a = _mi(ax, ay)
    rep = [_mi(ax, ay[rng.permutation(len(ay))]) for _ in range(N_SHUF)]
    f["F12"] = f["F11"] - (mi_a - float(np.mean(rep)))
    sec_l, sec_w, hand_l, hand_w = [], [], [], []
    for ln in c.lines:
        for t in ln.tokens:
            if t != UNK:
                sec_l.append(ln.section)
                sec_w.append(t)
                hand_l.append(ln.hand)
                hand_w.append(t)
    f["F13"] = _cramers_v(sec_l, sec_w)
    f["F14"] = _cramers_v(hand_l, hand_w)
    top = [w for w, _ in freq.most_common(2000)]
    d = cdist(top[:200], top, scorer=Levenshtein.distance, dtype=np.int32, workers=1)
    f["F15"] = float(np.mean([(d[i] == 1).any() for i in range(min(200, len(top)))]))
    paras = [[t for ln in p for t in ln.tokens if t != UNK] for p in _paragraphs(c)]
    paras = [p for p in paras if p]
    big = [i for i, p in enumerate(paras) if len(p) >= 5]
    loc, rnd = [], []
    nd = Levenshtein.normalized_distance
    for pi, p in enumerate(paras):
        for k in range(5, len(p)):
            w = p[k]
            loc.append(min(nd(w, v) for v in p[k - 5:k]))
            vals = []
            for _ in range(N_LOCAL_RESAMPLE):
                oj = pi
                while oj == pi:
                    oj = big[int(rng.integers(len(big)))]
                q = paras[oj]
                idx = rng.choice(len(q), size=5, replace=False)
                vals.append(min(nd(w, q[int(i)]) for i in idx))
            rnd.append(float(np.mean(vals)))
    if not loc:
        raise ValueError("no paragraph long enough for F16")
    f["F16"] = float(np.mean(loc) - np.mean(rnd))
    return f


def reproduced(vms_value: float, reps: list[float]) -> bool:
    lo, hi = np.quantile(reps, [0.025, 0.975])
    return bool(lo <= vms_value <= hi)


def decide(scores: dict[str, int], complexity: dict[str, int]) -> dict:
    """R11 §D.4. scores/complexity exclude D0."""
    fams = sorted(scores, key=lambda k: (-scores[k], complexity[k], k))
    best = fams[0]
    winner = None
    for F in fams:
        if scores[F] < MIN_WIN:
            continue
        ok = True
        for G in fams:
            if G == F:
                continue
            if scores[F] - scores[G] >= MIN_MARGIN:
                continue
            if abs(scores[F] - scores[G]) <= 1 and complexity[G] > complexity[F]:
                continue
            ok = False
            break
        if ok:
            winner = F
            break
    top = scores[best]
    tie = [F for F in fams if scores[F] >= top - 1]
    simplest = min(tie, key=lambda k: (complexity[k], -scores[k], k))
    return {"winner": winner, "verdict": "wyraźny zwycięzca" if winner else "nierozstrzygnięte",
            "best_score": top, "tie_set": tie, "simplest_in_tie": simplest,
            "reason": (None if winner else
                       ("żaden model nie odtwarza ≥ 13/16 cech" if top < MIN_WIN else
                        "brak przewagi ≥ 2 cech nad prostszym lub równie złożonym modelem"))}
