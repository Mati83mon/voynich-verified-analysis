"""Series 12 (R16 B2): heterogeneous (HET) and phrase-planting (MASK) semi-synthetic generators.

HET: separate token distributions and glyph-association matrices for Currier A and B (TRAIN lines by `language`; other
lines use the pooled model); first token of a non-paragraph-initial line from pi_F, of a paragraph from pi_P, last token
of a line from pi_L (start/end tokens of TRAIN lines), each multiplied by exp(lam * m_f * S[last(prev), first(t)]) as in
the homogeneous generator; m_f = exp(z), z ~ N(0, 0.35^2) per folio and per generated sample.
MASK: HET plus, in every line with >= 4 tokens with probability 0.3, positions 2-3 replaced by one of the 12 most frequent
adjacent pairs of >= 2-glyph tokens inside TRAIN lines.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from analysis.corpus import UNK, Corpus

S_CLIP = 3.0
SIGMA_FOLIO = 0.35
P_PHRASE = 0.3
N_PHRASES = 12


class _LangModel:
    def __init__(self, lines, gidx: dict, types: list[str], tidx: dict):
        k = len(gidx)
        def dist(tokens):
            c = np.zeros(len(types))
            for t in tokens:
                c[tidx[t]] += 1
            c += 1e-9                       # every type keeps a positive (negligible) weight
            return c / c.sum()
        allt, first_f, first_p, last = [], [], [], []
        joint = np.zeros((k, k))
        for ln in lines:
            tk = [t for t in ln.tokens]
            allt.extend(t for t in tk if t != UNK)
            if tk and tk[0] != UNK:
                (first_p if ln.para_start else first_f).append(tk[0])
            if len(tk) >= 2 and tk[-1] != UNK:
                last.append(tk[-1])
            for a, b in zip(tk[:-1], tk[1:]):
                if a != UNK and b != UNK:
                    joint[gidx[a[-1]], gidx[b[0]]] += 1
        self.pi, self.pi_F, self.pi_P, self.pi_L = dist(allt), dist(first_f), dist(first_p), dist(last)
        cond = (joint + 0.5) / (joint.sum(1, keepdims=True) + 0.5 * k)
        marg = (joint.sum(0) + 0.5) / (joint.sum() + 0.5 * k)
        self.S = np.clip(np.log(cond) - np.log(marg)[None, :], -S_CLIP, S_CLIP)


class HetGenerator:
    def __init__(self, train: Corpus, phrases: bool = False):
        types = sorted({t for ln in train.lines for t in ln.tokens if t != UNK})
        if not types:
            raise ValueError("empty training corpus")
        self.types = types
        tidx = {t: i for i, t in enumerate(types)}
        glyphs = sorted({t[0] for t in types} | {t[-1] for t in types})
        gidx = {g: i for i, g in enumerate(glyphs)}
        self.first = np.array([gidx[t[0]] for t in types])
        self.last = np.array([gidx[t[-1]] for t in types])
        self.models = {"ALL": _LangModel(train.lines, gidx, types, tidx)}
        for lang in ("A", "B"):
            ls = [ln for ln in train.lines if ln.language == lang]
            if ls:
                self.models[lang] = _LangModel(ls, gidx, types, tidx)
        self.phrases: list[tuple[str, str]] = []
        if phrases:
            c = Counter()
            for ln in train.lines:
                tk = ln.tokens
                for a, b in zip(tk[:-1], tk[1:]):
                    if a != UNK and b != UNK and len(a) >= 2 and len(b) >= 2:
                        c[(a, b)] += 1
            self.phrases = [p for p, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:N_PHRASES]]

    def _cdf(self, cache: dict, model: _LangModel, which: str, g: int, lam: float) -> np.ndarray:
        key = (id(model), which, g, lam)
        c = cache.get(key)
        if c is None:
            base = getattr(model, which)
            w = base * np.exp(lam * model.S[g, self.first]) if g >= 0 else base
            c = np.cumsum(w / w.sum())
            cache[key] = c
        return c

    def generate(self, template: Corpus, lam_w: float, lam_a: float, rng: np.random.Generator, name: str) -> Corpus:
        folio_m: dict[str, float] = {}
        cache: dict = {}
        lines = template.lines
        new = []
        prev_tok = -1
        for j, ln in enumerate(lines):
            if ln.folio not in folio_m:
                folio_m[ln.folio] = float(np.exp(rng.normal(0.0, SIGMA_FOLIO)))
            m = folio_m[ln.folio]
            model = self.models.get(ln.language, self.models["ALL"])
            across = False
            if j > 0:
                pl = lines[j - 1]
                last_para = pl.para_last if pl.para_last >= 0 else pl.para_id
                across = bool(pl.tokens and ln.tokens and ln.doc == pl.doc and ln.para_id == last_para
                              and not ln.para_start)
            out, left = [], -1
            n = len(ln.tokens)
            for i, t in enumerate(ln.tokens):
                if t == UNK:
                    out.append(UNK)
                    left = -1
                    continue
                u = rng.random()
                if i == 0:
                    which = "pi_P" if ln.para_start else "pi_F"
                    g, lam = (int(self.last[prev_tok]), lam_a * m) if (across and prev_tok >= 0) else (-1, 0.0)
                else:
                    which = "pi_L" if (i == n - 1 and n >= 2) else "pi"
                    g, lam = (int(self.last[left]), lam_w * m) if left >= 0 else (-1, 0.0)
                cdf = self._cdf(cache, model, which, g, lam)
                idx = min(int(np.searchsorted(cdf, u, side="right")), len(self.types) - 1)
                out.append(self.types[idx])
                left = idx
            if self.phrases and n >= 4 and UNK not in out[1:3] and rng.random() < P_PHRASE:
                a, b = self.phrases[int(rng.integers(0, len(self.phrases)))]
                out[1], out[2] = a, b          # n >= 4: the last position is untouched, `left` stays valid
            prev_tok = left
            new.append(tuple(out))
        return template.with_tokens(new, name)
