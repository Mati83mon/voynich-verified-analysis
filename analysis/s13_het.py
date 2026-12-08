"""Series 13 (R17 C1): decomposition of the heterogeneous generator of series 12 into its three components.

HET-F: folio effect only (pooled model, interior distribution at every position, m_f = exp(N(0, 0.35^2)));
HET-L: Currier A/B models only (interior distribution at every position, m_f = 1);
HET-P: positional distributions pi_F / pi_P / pi_L only (pooled model, m_f = 1).
With all three switched on the generator is token-for-token identical to analysis.s12_generators.HetGenerator.
"""
from __future__ import annotations

import math

import numpy as np

from analysis import s11_coverage as COV
from analysis import s12_core as C12
from analysis import s12_generators as G
from analysis import s12_validate as V
from analysis.corpus import UNK, Corpus
from analysis.stats import rng_for

VARIANTS = {"HETF": (True, False, False), "HETL": (False, True, False), "HETP": (False, False, True)}
SCENARIOS = ("RESET", "PARTIAL", "NONE")
SIZES = ("LARGE", "SMALL")
R_VAL = 1000
TRUTH_N = 20
TRUTH_B = 200


class VariantGenerator(G.HetGenerator):
    def __init__(self, train: Corpus, folio: bool, lang: bool, pos: bool):
        super().__init__(train)
        self.folio, self.lang, self.pos = folio, lang, pos

    def generate(self, template: Corpus, lam_w: float, lam_a: float, rng: np.random.Generator, name: str) -> Corpus:
        folio_m: dict[str, float] = {}
        cache: dict = {}
        lines = template.lines
        new = []
        prev_tok = -1
        for j, ln in enumerate(lines):
            if ln.folio not in folio_m:
                z = rng.normal(0.0, G.SIGMA_FOLIO)          # drawn in every variant: identical random stream
                folio_m[ln.folio] = float(np.exp(z)) if self.folio else 1.0
            m = folio_m[ln.folio]
            model = self.models.get(ln.language, self.models["ALL"]) if self.lang else self.models["ALL"]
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
                    which = ("pi_P" if ln.para_start else "pi_F") if self.pos else "pi"
                    g, lam = (int(self.last[prev_tok]), lam_a * m) if (across and prev_tok >= 0) else (-1, 0.0)
                else:
                    which = ("pi_L" if (i == n - 1 and n >= 2) else "pi") if self.pos else "pi"
                    g, lam = (int(self.last[left]), lam_w * m) if left >= 0 else (-1, 0.0)
                cdf = self._cdf(cache, model, which, g, lam)
                idx = min(int(np.searchsorted(cdf, u, side="right")), len(self.types) - 1)
                out.append(self.types[idx])
                left = idx
            prev_tok = left
            new.append(tuple(out))
        return template.with_tokens(new, name)


class Generators13:
    def __init__(self, train: Corpus):
        self.g = {k: VariantGenerator(train, *v) for k, v in VARIANTS.items()}
        self.g["HET"] = G.HetGenerator(train)

    def get(self, gen: str):
        return self.g[gen]


def cells() -> list[tuple[str, str, str, str]]:
    return [(g, "line", sc, sz) for g in VARIANTS for sc in SCENARIOS for sz in SIZES]


def truth(gens: Generators13, gen: str, sc: str, sz: str, template: Corpus, factor: int) -> dict:
    """Truth from TRUTH_N large samples with copies = factor x the series-11/12 standard (LARGE 20, SMALL 100)."""
    lw, la = V.BASE_SCEN[sc]
    copies = COV.TRUTH_COPIES[sz] * factor
    big = COV.replicate_template(template, copies)
    tag = f"S13-TRUTH|{gen}|line|{sc}|{sz}|x{factor}"
    est = []
    for i in range(TRUTH_N):
        name = f"{tag}|{i}"
        c = gens.get(gen).generate(big, lw, la, rng_for(name), name)
        r = V.estimate(gen, c, COV.group_for(sz), "line", name, True, TRUTH_B)
        if not r["evaluated"]:
            raise RuntimeError(f"truth sample not evaluated: {name}")
        est.append((r["adj_w"], r["adj_a"]))
    a = np.array(est)
    tw, ta = float(a[:, 0].mean()), float(a[:, 1].mean())
    n = TRUTH_N
    return {"adj_w": tw, "adj_a": ta, "delta": tw - ta, "rho": ta / tw if tw > 0 else None, "C": ta - 0.5 * tw,
            "se_adj_w": float(a[:, 0].std(ddof=1)) / math.sqrt(n), "se_adj_a": float(a[:, 1].std(ddof=1)) / math.sqrt(n),
            "se_C": float(np.std(a[:, 1] - 0.5 * a[:, 0], ddof=1)) / math.sqrt(n), "n_samples": n, "B": TRUTH_B,
            "copies": copies, "lambda_w": lw, "lambda_a": la}


def one_rep(gens: Generators13, gen: str, sc: str, sz: str, template: Corpus, r: int) -> dict:
    lw, la = V.BASE_SCEN[sc]
    name = f"S13-VAL|{gen}|line|{sc}|{sz}|{r}"
    c = gens.get(gen).generate(template, lw, la, rng_for(name), name)
    rec = V.estimate(gen, c, COV.group_for(sz), "line", name, False, 400)
    out = {"r": r, "evaluated": bool(rec.get("evaluated"))}
    if not out["evaluated"]:
        out["reason"] = rec.get("reason")
        return out
    out.update({k: rec[k] for k in ("adj_w", "adj_a", "delta", "rho", "p_w", "p_delta", "n_within", "n_across")})
    out["C"] = C12.c_point(rec)
    out["methods"] = {}
    for m in V.METHODS:
        d = C12.decide(rec, m)
        out["methods"][m] = {"bounds": d["bounds"], "reset_R72": d["reset_R72"], "reset_ratio_free": d["reset_ratio_free"],
                             "reset_C": d["reset_C"]}
    return out


def diagnostics(reps: list[dict], tr20: dict, tr40: dict) -> dict:
    """Bias (mean estimate - truth 20x), SD of estimates, mean interval SE (half width / 1.96), truth 40x - 20x."""
    ev = [x for x in reps if x["evaluated"]]
    out = {}
    for q in ("adj_w", "adj_a", "C"):
        est = np.array([x[q] for x in ev])
        b = np.array([x["methods"]["N"]["bounds"][q] for x in ev])
        out[q] = {"truth20": tr20[q], "truth40": tr40[q], "truth40_minus_20": tr40[q] - tr20[q],
                  "se_truth_diff": math.sqrt(tr20[f"se_{q}"] ** 2 + tr40[f"se_{q}"] ** 2),
                  "mean_estimate": float(est.mean()), "bias": float(est.mean() - tr20[q]),
                  "bias_mc_se": float(est.std(ddof=1) / math.sqrt(est.size)), "sd_estimate": float(est.std(ddof=1)),
                  "mean_interval_se": float(((b[:, 1] - b[:, 0]) / 2 / 1.96).mean())}
    return out
