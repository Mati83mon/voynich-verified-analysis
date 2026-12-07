"""Series 11 (R15 A3-A5): coverage of the P4b interval methods on semi-synthetic text with known dependence.

Generator: token types and frequencies pi from VMS TRAIN; glyph association S[g, h] = log P(h | g) - log P(h) from adjacent
readable token pairs inside VMS TRAIN lines (g = last glyph of the left token, h = first glyph of the right token),
add-0.5 smoothing, clipped to [-3, 3]. Structure: the lines of a template corpus (VMS TEST or its every-5th-folio subset),
unreadable positions kept. Within a line, after a readable token: P(t) ~ pi(t) exp(lam_w S[last(prev), first(t)]).
First token of a line that has an across-line pair under the H4/P4b rule and whose previous line ends in a readable token:
P(t) ~ pi(t) exp(lam_a S[last(prev line), first(t)]). Every other token: P(t) = pi(t).
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import replace

import numpy as np

from analysis import s11_p4b as S
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

SCENARIOS = {"RESET": (1.0, 0.0), "PARTIAL": (1.0, 0.5), "NONE": (1.0, 1.0), "ZERO": (0.0, 0.0)}
SIZES = ("LARGE", "SMALL")
SHUFFLES = {"line": 1000, "strat": 500}
TRUTH_SAMPLES = 10
TRUTH_COPIES = {"LARGE": 20, "SMALL": 100}
TRUTH_B = 100
S_CLIP = 3.0
ONE_SIDED_MIN = 0.95


class Generator:
    def __init__(self, train: Corpus):
        types = Counter(t for ln in train.lines for t in ln.tokens if t != UNK)
        if not types:
            raise ValueError("empty training corpus")
        self.types = sorted(types)
        cnt = np.array([types[t] for t in self.types], dtype=float)
        self.pi = cnt / cnt.sum()
        glyphs = sorted({t[0] for t in self.types} | {t[-1] for t in self.types})
        self.gidx = {g: i for i, g in enumerate(glyphs)}
        k = len(glyphs)
        self.first = np.array([self.gidx[t[0]] for t in self.types])
        self.last = np.array([self.gidx[t[-1]] for t in self.types])
        joint = np.zeros((k, k))
        for ln in train.lines:
            tk = ln.tokens
            for a, b in zip(tk[:-1], tk[1:]):
                if a != UNK and b != UNK:
                    joint[self.gidx[a[-1]], self.gidx[b[0]]] += 1
        cond = (joint + 0.5) / (joint.sum(1, keepdims=True) + 0.5 * k)
        marg = (joint.sum(0) + 0.5) / (joint.sum() + 0.5 * k)
        self.S = np.clip(np.log(cond) - np.log(marg)[None, :], -S_CLIP, S_CLIP)
        self._cdf_cache: dict = {}
        self._pi_cdf = np.cumsum(self.pi)

    def _cdf(self, g: int, lam: float) -> np.ndarray:
        key = (g, lam)
        c = self._cdf_cache.get(key)
        if c is None:
            w = self.pi * np.exp(lam * self.S[g, self.first])
            c = np.cumsum(w / w.sum())
            self._cdf_cache[key] = c
        return c

    def _draw(self, cdf: np.ndarray, u: float) -> int:
        return min(int(np.searchsorted(cdf, u, side="right")), len(self.types) - 1)

    def generate(self, template: Corpus, lam_w: float, lam_a: float, rng: np.random.Generator, name: str) -> Corpus:
        lines = template.lines
        new = []
        prev_tok = -1          # index of the last generated readable token of the previous line (-1 = none)
        for j, ln in enumerate(lines):
            across = False
            if j > 0:
                pl = lines[j - 1]
                last_para = pl.para_last if pl.para_last >= 0 else pl.para_id
                across = bool(pl.tokens and ln.tokens and ln.doc == pl.doc and ln.para_id == last_para
                              and not ln.para_start)
            out = []
            left = -1
            for i, t in enumerate(ln.tokens):
                if t == UNK:
                    out.append(UNK)
                    left = -1
                    continue
                u = rng.random()
                if i == 0:
                    if across and prev_tok >= 0:
                        idx = self._draw(self._cdf(int(self.last[prev_tok]), lam_a), u)
                    else:
                        idx = self._draw(self._pi_cdf, u)
                elif left >= 0:
                    idx = self._draw(self._cdf(int(self.last[left]), lam_w), u)
                else:
                    idx = self._draw(self._pi_cdf, u)
                out.append(self.types[idx])
                left = idx
            prev_tok = left
            new.append(tuple(out))
        return template.with_tokens(new, name)


def small_template(test: Corpus) -> Corpus:
    order = []
    for ln in test.lines:
        if ln.folio not in order:
            order.append(ln.folio)
    keep = {f for i, f in enumerate(order) if i % 5 == 0}
    return test.filter(lambda ln: ln.folio in keep, name=f"{test.name}|every5th")


def replicate_template(template: Corpus, copies: int) -> Corpus:
    lines = []
    for c in range(copies):
        for ln in template.lines:
            lines.append(replace(ln, doc=f"{ln.doc}#c{c}", line_id=f"{ln.line_id}#c{c}"))
    return Corpus(name=f"{template.name}x{copies}", lines=lines)


def group_for(size: str) -> str:
    return "folio" if size == "LARGE" else "line"


def cell_name(shuffle: str, scen: str, size: str) -> str:
    return f"{shuffle}|{scen}|{size}"


def truth(gen: Generator, template: Corpus, shuffle: str, scen: str, size: str) -> dict:
    lam_w, lam_a = SCENARIOS[scen]
    big = replicate_template(template, TRUTH_COPIES[size])
    est = []
    for i in range(TRUTH_SAMPLES):
        tag = f"S11-TRUTH|{cell_name(shuffle, scen, size)}|{i}"
        c = gen.generate(big, lam_w, lam_a, rng_for(tag), tag)
        r = S.run(c, group_for(size), B=TRUTH_B, unit=tag, shuffle=shuffle, rng_name=tag + "|est", point_only=True)
        if not r["evaluated"]:
            raise RuntimeError(f"truth sample not evaluated: {tag}")
        est.append((r["adj_w"], r["adj_a"]))
    a = np.array(est)
    tw, ta = float(a[:, 0].mean()), float(a[:, 1].mean())
    return {"adj_w": tw, "adj_a": ta, "delta": tw - ta, "rho": (ta / tw) if tw > 0 else None,
            "sd_adj_w": float(a[:, 0].std(ddof=1)), "sd_adj_a": float(a[:, 1].std(ddof=1)), "n_samples": TRUTH_SAMPLES,
            "copies": TRUTH_COPIES[size]}


def one_rep(gen: Generator, template: Corpus, shuffle: str, scen: str, size: str, r: int) -> dict:
    lam_w, lam_a = SCENARIOS[scen]
    cell = cell_name(shuffle, scen, size)
    c = gen.generate(template, lam_w, lam_a, rng_for(f"S11-COV|{cell}|{r}"), f"S11COV|{cell}|{r}")
    rec = S.run(c, group_for(size), unit=f"S11COV|{cell}|{r}", shuffle=shuffle)
    out = {"r": r, "evaluated": rec["evaluated"]}
    if not rec["evaluated"]:
        out["reason"] = rec.get("reason")
        return out
    out.update({k: rec[k] for k in ("adj_w", "adj_a", "delta", "rho", "p_w", "p_delta", "n_within", "n_across")})
    out["methods"] = {}
    for m in S.METHODS:
        d = S.decide(rec, m)
        out["methods"][m] = {"bounds": d["bounds"], "reset": d["reset"], "reset_ratio_free": d["reset_ratio_free"]}
    return out


def summarise_cell(reps: list[dict], tr: dict, scen: str) -> dict:
    ev = [x for x in reps if x["evaluated"]]
    out = {"n": len(reps), "n_evaluated": len(ev), "truth": tr, "methods": {}}
    lam_w = SCENARIOS[scen][0]
    for m in S.METHODS:
        res: dict = {}
        for q in S.QUANTITIES:
            t = tr[q]
            if t is None:
                continue
            inside = [x["methods"][m]["bounds"][q][0] <= t <= x["methods"][m]["bounds"][q][1] for x in ev]
            widths = [x["methods"][m]["bounds"][q][1] - x["methods"][m]["bounds"][q][0] for x in ev]
            fin = [w for w in widths if math.isfinite(w)]
            res[q] = {"two_sided": float(np.mean(inside)) if ev else None,
                      "mean_width": float(np.mean(fin)) if fin else None, "n_infinite_width": len(widths) - len(fin)}
        res["one_sided_adj_w_lower"] = float(np.mean([x["methods"][m]["bounds"]["adj_w"][0] <= tr["adj_w"] for x in ev]))
        if lam_w > 0 and tr["rho"] is not None:
            res["one_sided_rho_upper"] = float(np.mean([x["methods"][m]["bounds"]["rho"][1] >= tr["rho"] for x in ev]))
            margins = [x["methods"][m]["bounds"]["rho"][1] - x["rho"] for x in ev
                       if math.isfinite(x["rho"]) and math.isfinite(x["methods"][m]["bounds"]["rho"][1])]
            res["mean_rho_upper_margin"] = float(np.mean(margins)) if margins else None
        res["reset_rate"] = float(np.mean([x["methods"][m]["reset"] for x in ev])) if ev else None
        res["reset_rate_ratio_free"] = float(np.mean([x["methods"][m]["reset_ratio_free"] for x in ev])) if ev else None
        out["methods"][m] = res
    return out


def select_method(cells: dict) -> dict:
    """R15 A5: admissible = one-sided coverage >= 0.95 in every cell (adj_w lower: all scenarios; rho upper: lam_w = 1)."""
    report = {}
    for m in S.METHODS:
        covs = []
        margins = []
        for name, c in cells.items():
            r = c["methods"][m]
            covs.append(("adj_w_lower|" + name, r["one_sided_adj_w_lower"]))
            if "one_sided_rho_upper" in r:
                covs.append(("rho_upper|" + name, r["one_sided_rho_upper"]))
                if r.get("mean_rho_upper_margin") is not None:
                    margins.append(r["mean_rho_upper_margin"])
        worst = min(covs, key=lambda kv: kv[1])
        report[m] = {"min_one_sided": worst[1], "worst_cell": worst[0],
                     "admissible": all(v >= ONE_SIDED_MIN for _, v in covs),
                     "mean_rho_upper_margin": float(np.mean(margins)) if margins else None,
                     "cells_below": sorted(k for k, v in covs if v < ONE_SIDED_MIN)}
    adm = [m for m in S.METHODS if report[m]["admissible"]]
    if adm:
        best = min(report[m]["mean_rho_upper_margin"] for m in adm)
        chosen = next(m for m in S.METHODS if m in adm and report[m]["mean_rho_upper_margin"] - best < 0.001)
        status = "SKALIBROWANY"
    else:
        chosen = max(S.METHODS, key=lambda m: (report[m]["min_one_sided"], -S.METHODS.index(m)))
        status = "NIESKALIBROWANY"
    return {"per_method": report, "admissible": adm, "M_star": chosen, "interval_status": status}
