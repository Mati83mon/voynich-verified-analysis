"""Series 14 (R18): association between the plant drawing and the text of the same page in the VMS herbal section.

Image vectors: DINOv2-small from series 7 (results/series7/illustrations). Text: ZL3b tokens of the page. The statistics
S-A (Spearman over allowed pairs) and S-B (mean rank of the text similarity of the visually nearest allowed partner) are
tested by permuting the image vectors among pages inside (language x hand) strata.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import rankdata

from analysis.corpus import UNK, Corpus
from analysis.paths import ROOT
from analysis.stats import rng_for

FEATURES = ROOT / "results" / "series7" / "illustrations" / "features.npz"
FEATURES_META = ROOT / "results" / "series7" / "illustrations" / "features_meta.json"
SHA_FEATURES = "d8504e3573b455c446d67e6e5be1e42fbb9c6da8ac95b37141a831becd8f6e77"
SHA_META = "99c6cea2b399bb029d2b16b147c48b44b8a85fe86e44698ab36276711e923fa2"
MODEL_REVISION = "ed25f3a31f01632728cabb09d1542f84ab7b0056"
N_TOP = 50
MIN_PARTNERS = 5
P_COPY, WINDOW, P_MODIFY, N_EDIT_TYPES, N_WARMUP = 0.9, 10, 0.5, 2000, 3


# ------------------------------------------------------------------------------------------------------------------
# pages
# ------------------------------------------------------------------------------------------------------------------
def herbal_pages(corpus: Corpus, units: dict) -> dict:
    meta = json.loads(FEATURES_META.read_text(encoding="utf-8"))
    if meta["revision"] != MODEL_REVISION:
        raise RuntimeError("unexpected DINOv2 revision in features_meta.json")
    idx = [i for i, r in enumerate(meta["records"]) if r["pool"] == "VMS-H"]
    docs = [meta["records"][i]["doc"] for i in idx]
    f = np.load(FEATURES)
    crop, full = f["dino_crop"][idx].astype(float), f["dino_full"][idx].astype(float)
    attrs: dict[str, tuple] = {}
    for ln in corpus.lines:
        attrs.setdefault(ln.folio, (ln.language, ln.hand))
    order = {p: k for k, p in enumerate(dict.fromkeys(ln.folio for ln in corpus.lines))}
    missing = [d for d in docs if d not in attrs]
    if missing:
        raise RuntimeError(f"herbal pages without text: {missing}")
    lang = np.array([attrs[d][0] for d in docs], dtype=object)
    hand = np.array([attrs[d][1] for d in docs], dtype=object)
    quire = np.array([units["bifolia"][units["page_bifolium"][d]].quire for d in docs], dtype=object)
    folio_idx = np.array([order[d] for d in docs])
    return {"docs": docs, "crop": _l2(crop), "full": _l2(full), "lang": lang, "hand": hand, "quire": quire,
            "folio_idx": folio_idx, "strata": np.array([f"{a}/{b}" for a, b in zip(lang, hand)], dtype=object)}


def _l2(x: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(x, axis=1, keepdims=True)
    if np.any(n == 0):
        raise ValueError("zero image vector")
    return x / n


def allowed_mask(h: dict) -> np.ndarray:
    lang, quire = h["lang"], h["quire"]
    ok_lang = np.array([x in ("A", "B") for x in lang])
    m = (lang[:, None] == lang[None, :]) & (quire[:, None] != quire[None, :]) & ok_lang[:, None] & ok_lang[None, :]
    np.fill_diagonal(m, False)
    return m


# ------------------------------------------------------------------------------------------------------------------
# text representations
# ------------------------------------------------------------------------------------------------------------------
def page_tokens(corpus: Corpus) -> dict[str, list[str]]:
    out: dict[str, list[str]] = defaultdict(list)
    for ln in corpus.lines:
        out[ln.folio].extend(t for t in ln.tokens if t != UNK)
    return dict(out)


def para_first(corpus: Corpus) -> dict[str, set]:
    out: dict[str, set] = defaultdict(set)
    for ln in corpus.lines:
        if ln.para_start and ln.tokens and ln.tokens[0] != UNK:
            out[ln.folio].add(ln.tokens[0])
    return dict(out)


def tfidf(pages: dict[str, list[str]], docs: list[str], n_top: int) -> list[dict]:
    """TF-IDF vectors of `docs`; stop list (n_top most frequent types) and IDF from all pages of the corpus."""
    freq = Counter(w for p in pages.values() for w in p)
    stop = {w for w, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:n_top]} if n_top else set()
    df = Counter(w for p in pages.values() for w in set(p) if w not in stop)
    n = len(pages)
    out = []
    for d in docs:
        c = Counter(w for w in pages.get(d, []) if w not in stop)
        v = {w: k * math.log(n / df[w]) for w, k in c.items() if df[w] > 0}
        norm = math.sqrt(sum(x * x for x in v.values()))
        out.append({w: x / norm for w, x in v.items()} if norm > 0 else {})
    return out


def bigrams(pages: dict[str, list[str]]) -> dict[str, list[str]]:
    return {p: [w2[i:i + 2] for w in ws for w2 in (f"<{w}>",) for i in range(len(w2) - 1)] for p, ws in pages.items()}


def cos_matrix(vecs: list[dict]) -> np.ndarray:
    n = len(vecs)
    S = np.zeros((n, n))
    for i in range(n):
        a = vecs[i]
        for j in range(i + 1, n):
            b = vecs[j]
            x, y = (a, b) if len(a) < len(b) else (b, a)
            S[i, j] = S[j, i] = sum(v * y.get(w, 0.0) for w, v in x.items())
    return S


def jaccard_matrix(sets: list[set]) -> np.ndarray:
    n = len(sets)
    S = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            u = sets[i] | sets[j]
            S[i, j] = S[j, i] = len(sets[i] & sets[j]) / len(u) if u else 0.0
    return S


def text_sim(pages: dict[str, list[str]], docs: list[str]) -> np.ndarray:
    return cos_matrix(tfidf(pages, docs, N_TOP))


# ------------------------------------------------------------------------------------------------------------------
# statistics and permutation test
# ------------------------------------------------------------------------------------------------------------------
class Tester:
    def __init__(self, h: dict, image: np.ndarray):
        self.mask = allowed_mask(h)
        self.iu = np.triu_indices(len(h["docs"]), 1)
        self.pairs = self.mask[self.iu]
        self.I = image @ image.T
        self.strata = h["strata"]
        groups: dict[str, list[int]] = defaultdict(list)
        for k, s in enumerate(self.strata):
            groups[s].append(k)
        self.groups = [np.array(g) for g in groups.values() if len(g) > 1]
        self.rows = np.array([i for i in range(len(h["docs"])) if self.mask[i].sum() >= MIN_PARTNERS])

    def perm(self, rng) -> np.ndarray:
        p = np.arange(len(self.strata))
        for g in self.groups:
            p[g] = g[rng.permutation(len(g))]
        return p

    def stats(self, T: np.ndarray, Tr: np.ndarray, p: np.ndarray | None = None) -> tuple[float, float]:
        I = self.I if p is None else self.I[np.ix_(p, p)]
        x = rankdata(I[self.iu][self.pairs])
        sa = float(np.corrcoef(x, Tr)[0, 1])
        Im = np.where(self.mask, I, -np.inf)
        rs = []
        for i in self.rows:
            j = int(np.argmax(Im[i]))
            t = T[i][self.mask[i]]
            rs.append((np.sum(t < T[i, j]) + 0.5 * (np.sum(t == T[i, j]) - 1)) / (t.size - 1))
        return sa, float(np.mean(rs))

    def test(self, T: np.ndarray, n_perm: int, tag: str) -> dict:
        Tr = rankdata(T[self.iu][self.pairs])
        sa, sb = self.stats(T, Tr)
        rng = rng_for(tag)
        na, nb = np.empty(n_perm), np.empty(n_perm)
        for k in range(n_perm):
            na[k], nb[k] = self.stats(T, Tr, self.perm(rng))
        pa = (1 + int(np.sum(na >= sa - 1e-12))) / (1 + n_perm)
        pb = (1 + int(np.sum(nb >= sb - 1e-12))) / (1 + n_perm)
        ph = holm2(pa, pb)
        return {"S_A": sa, "S_B": sb, "p_A": pa, "p_B": pb, "p_holm_A": ph[0], "p_holm_B": ph[1],
                "null_A_q": np.quantile(na, [0.5, 0.95, 0.99]).tolist(), "null_B_q": np.quantile(nb, [0.5, 0.95, 0.99]).tolist(),
                "n_pairs": int(self.pairs.sum()), "n_rows_B": int(self.rows.size), "n_perm": n_perm}


def holm2(pa: float, pb: float) -> tuple[float, float]:
    lo, hi = sorted([pa, pb])
    a = min(1.0, 2 * lo)
    b = max(a, min(1.0, hi))
    return (a, b) if pa <= pb else (b, a)


def partial_spearman(h: dict, image: np.ndarray, T: np.ndarray) -> dict:
    lang = h["lang"]
    ok = np.array([x in ("A", "B") for x in lang])
    m = (lang[:, None] == lang[None, :]) & ok[:, None] & ok[None, :]
    iu = np.triu_indices(len(lang), 1)
    sel = m[iu]
    x = rankdata((image @ image.T)[iu][sel])
    y = rankdata(T[iu][sel])
    d = rankdata(np.abs(h["folio_idx"][:, None] - h["folio_idx"][None, :])[iu][sel])
    q = (h["quire"][:, None] == h["quire"][None, :])[iu][sel].astype(float)
    Z = np.column_stack([np.ones_like(d), d, q])
    rx = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
    ry = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    return {"partial_rho": float(np.corrcoef(rx, ry)[0, 1]), "raw_rho_same_language": float(np.corrcoef(x, y)[0, 1]),
            "n_pairs": int(sel.sum())}


# ------------------------------------------------------------------------------------------------------------------
# K1: shuffle tokens among herbal pages inside strata
# ------------------------------------------------------------------------------------------------------------------
def k1_pages(pages: dict[str, list[str]], h: dict, rng) -> dict[str, list[str]]:
    out = dict(pages)
    by: dict[str, list[str]] = defaultdict(list)
    for d, s in zip(h["docs"], h["strata"]):
        by[s].append(d)
    for s, ds in by.items():
        pool = [w for d in ds for w in pages[d]]
        pool = [pool[k] for k in rng.permutation(len(pool))]
        pos = 0
        for d in ds:
            n = len(pages[d])
            out[d] = pool[pos:pos + n]
            pos += n
    return out


# ------------------------------------------------------------------------------------------------------------------
# K2: self-citation generator (no access to images)
# ------------------------------------------------------------------------------------------------------------------
def edit_table(corpus: Corpus) -> list[tuple[str, str, str, int]]:
    """Operations (kind, a, b, weight) from pairs of the N_EDIT_TYPES most frequent types at edit distance 1."""
    freq = Counter(t for ln in corpus.lines for t in ln.tokens if t != UNK)
    types = [w for w, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:N_EDIT_TYPES]]
    by_len: dict[int, list[str]] = defaultdict(list)
    for w in types:
        by_len[len(w)].append(w)
    ops: Counter = Counter()
    for L, ws in by_len.items():
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                diff = [k for k in range(L) if a[k] != b[k]]
                if len(diff) == 1:
                    k = diff[0]
                    ops[("sub", a[k], b[k])] += 1
                    ops[("sub", b[k], a[k])] += 1
        for a in ws:
            for b in by_len.get(L + 1, []):
                for k in range(L + 1):
                    if b[:k] + b[k + 1:] == a:
                        ops[("ins", "", b[k])] += 1
                        ops[("del", b[k], "")] += 1
                        break
    if not ops:
        raise RuntimeError("empty edit table")
    return [(k, a, b, n) for (k, a, b), n in sorted(ops.items())]


def apply_edit(word: str, table, rng) -> str:
    cand = [(k, a, b, n) for k, a, b, n in table if k == "ins" or a in word]
    if not cand:
        return word
    w = np.array([n for *_, n in cand], dtype=float)
    k, a, b, _ = cand[int(rng.choice(len(cand), p=w / w.sum()))]
    if k == "ins":
        pos = int(rng.integers(0, len(word) + 1))
        return word[:pos] + b + word[pos:]
    pos = [i for i in range(len(word)) if word[i] == a]
    i = pos[int(rng.integers(0, len(pos)))]
    out = word[:i] + b + word[i + 1:] if k == "sub" else word[:i] + word[i + 1:]
    return out if out else word


def k2_corpus(corpus: Corpus, table, rng, name: str) -> Corpus:
    by_lang: dict[str, Counter] = defaultdict(Counter)
    for ln in corpus.lines:
        by_lang[ln.language].update(t for t in ln.tokens if t != UNK)
    pooled = Counter(t for c in by_lang.values() for t in c.elements())
    dists = {}
    for key, c in list(by_lang.items()) + [("*", pooled)]:
        ws = sorted(c)
        p = np.array([c[w] for w in ws], dtype=float)
        dists[key] = (ws, p / p.sum())

    def draw(lang):
        ws, p = dists[lang] if lang in ("A", "B") else dists["*"]
        return ws[int(rng.choice(len(ws), p=p))]
    new, hist = [], []
    sec, since = None, 0
    for ln in corpus.lines:
        if ln.section != sec:
            sec, since = ln.section, 0
        out = []
        recent = [t for line in hist[-WINDOW:] for t in line if t != UNK]
        for t in ln.tokens:
            if t == UNK:
                out.append(UNK)
                continue
            if since < N_WARMUP or not recent or rng.random() >= P_COPY:
                out.append(draw(ln.language))
            else:
                w = recent[int(rng.integers(0, len(recent)))]
                out.append(apply_edit(w, table, rng) if rng.random() < P_MODIFY else w)
        new.append(tuple(out))
        hist.append(out)
        since += 1
    return corpus.with_tokens(new, name)


# ------------------------------------------------------------------------------------------------------------------
# K3: injected cluster "name"
# ------------------------------------------------------------------------------------------------------------------
def k3_pages(pages: dict[str, list[str]], h: dict, k: int, m: int, rng) -> dict[str, list[str]]:
    from sklearn.cluster import KMeans
    lab = KMeans(n_clusters=k, n_init=10, random_state=int(rng.integers(0, 2**31 - 1))).fit_predict(h["crop"])
    out = dict(pages)
    for d, c in zip(h["docs"], lab):
        ws = list(pages[d])
        for _ in range(m):
            ws.insert(int(rng.integers(0, len(ws) + 1)), f"zzname{c}")
        out[d] = ws
    return out
