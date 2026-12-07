"""Series 12 (R16 E): coverage of the intervals behind the "upper bound below threshold" labels.

E1 - RR from the folio bootstrap (H5-H7): real per-folio counts of A and B tokens (H5a, VMS TEST); hit ~ Bernoulli(p),
     logit p = mu_A or mu_B + u_f, u_f ~ N(0, sigma^2) shared by A and B in a folio; truth RR = E[p_A] / E[p_B].
E2 - dLL from the page bootstrap (H12/P5, series 6): real page structure and token counts; d = mu + v_p + eps,
     v_p ~ N(0, tau^2) (moment estimate from the real token differences), eps drawn from the real within-page residuals.
     The interval step is checked conditionally on the fitted models (no TRAIN-fitting variability).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit

from analysis import s11_h5 as E5
from analysis.s11_calibration import clopper_pearson
from analysis.stats import ci, rng_for

R_SIM = 1000
N_BOOT_RR = 2000
N_BOOT_LL = 1000
RR_SCEN = (1.0, 1.5, 2.0)
SIGMAS = (0.0, 0.5)
MU_SCEN = (0.0, 0.188, 0.300)
N_EXPECT = 1_000_000


def _expected_rate(mu: float, sigma: float, z: np.ndarray) -> float:
    return float(expit(mu + sigma * z).mean()) if sigma > 0 else float(expit(mu))


def rr_design(test, vocab) -> dict:
    sa, sb, hit = E5.spec("H5a", vocab)
    a = E5._collect_f(test, *sa)
    b = E5._collect_f(test, *sb)
    folios = sorted({f for _, f in a} | {f for _, f in b})
    fi = {f: i for i, f in enumerate(folios)}
    na = np.bincount([fi[f] for _, f in a], minlength=len(folios))
    nb = np.bincount([fi[f] for _, f in b], minlength=len(folios))
    rate_b = sum(1 for w, _ in b if hit(w)) / len(b)
    return {"n_A_f": na, "n_B_f": nb, "rate_B": rate_b, "n_folios": len(folios)}


def rr_params(rate_b: float, rr: float, sigma: float) -> tuple[float, float]:
    z = rng_for("S12-RR-expect").standard_normal(N_EXPECT)
    mu_b = brentq(lambda m: _expected_rate(m, sigma, z) - rate_b, -20, 20)
    target = rr * _expected_rate(mu_b, sigma, z)
    if target >= 1:
        raise ValueError("RR scenario needs a rate above 1")
    mu_a = brentq(lambda m: _expected_rate(m, sigma, z) - target, -20, 20)
    return mu_a, mu_b


def rr_sim(design: dict, rr: float, sigma: float) -> dict:
    mu_a, mu_b = rr_params(design["rate_B"], rr, sigma)
    na, nb = design["n_A_f"], design["n_B_f"]
    F = na.size
    rng = rng_for(f"S12-RR|{rr}|{sigma}")
    rows = []
    for _ in range(R_SIM):
        u = rng.normal(0, sigma, F) if sigma > 0 else np.zeros(F)
        ha = rng.binomial(na, expit(mu_a + u))
        hb = rng.binomial(nb, expit(mu_b + u))
        pick = rng.integers(0, F, size=(N_BOOT_RR, F))
        sa, sna, sb, snb = ha[pick].sum(1), na[pick].sum(1), hb[pick].sum(1), nb[pick].sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            boots = (sa / sna) / (sb / snb)
        boots = np.where((sb == 0) & (sa > 0), np.inf, boots)
        lo, hi = E5._ci_with_inf(boots)
        est = (ha.sum() / na.sum()) / (hb.sum() / nb.sum()) if hb.sum() > 0 else np.inf
        rows.append((est, lo, hi))
    a = np.array(rows)
    return _summ(a, rr, threshold=1.5, label=f"RR={rr}, sigma={sigma}", extra={"mu_A": mu_a, "mu_B": mu_b})


def _summ(a: np.ndarray, truth: float, threshold: float | None, label: str, extra: dict) -> dict:
    n = a.shape[0]

    def frac(mask):
        k = int(mask.sum())
        lo, hi = clopper_pearson(k, n)
        return {"k": k, "n": n, "rate": k / n, "cp_lo": lo, "cp_hi": hi}
    out = {"label": label, "truth": truth, "two_sided": frac((a[:, 1] <= truth) & (truth <= a[:, 2])),
           "upper": frac(a[:, 2] >= truth), **extra}
    if threshold is not None and abs(truth - threshold) < 1e-12:
        out["false_exclusion"] = frac(a[:, 2] < threshold)
    return out


def ll_design(tokens: dict) -> dict:
    d = np.asarray(tokens["d_nested"], dtype=float)
    g = np.asarray(tokens["group"], dtype=object)
    uniq, inv = np.unique(g, return_inverse=True)
    n_p = np.bincount(inv)
    means = np.bincount(inv, weights=d) / n_p
    resid = d - means[inv]
    within = float(np.sum(resid ** 2) / max(1, d.size - uniq.size))
    tau2 = max(0.0, float(np.var(means, ddof=1)) - within * float(np.mean(1.0 / n_p)))
    return {"inv": inv, "n_pages": int(uniq.size), "resid": resid, "tau2": tau2, "within_var": within,
            "n_tokens": int(d.size)}


def ll_sim(design: dict, mu: float, label: str, threshold: float | None) -> dict:
    inv, resid = design["inv"], design["resid"]
    P = design["n_pages"]
    rng = rng_for(f"S12-LL|{label}|{mu}")
    rows = []
    mem_sizes = np.bincount(inv)
    order = np.argsort(inv, kind="stable")
    starts = np.concatenate([[0], np.cumsum(mem_sizes)[:-1]])
    for _ in range(R_SIM):
        v = rng.normal(0, np.sqrt(design["tau2"]), P)
        d = mu + v[inv] + resid[rng.integers(0, resid.size, resid.size)]
        sums = np.add.reduceat(d[order], starts)
        pick = rng.integers(0, P, size=(N_BOOT_LL, P))
        boots = sums[pick].sum(1) / mem_sizes[pick].sum(1)
        lo, hi = ci(boots)
        rows.append((float(d.mean()), lo, hi))
    a = np.array(rows)
    return _summ(a, mu, threshold, f"{label}, mu={mu}", {"tau2": design["tau2"], "n_pages": P,
                                                         "n_tokens": design["n_tokens"]})


def status(res: dict) -> str:
    """R16 E3 for one scenario: upper one-sided coverage CP lo >= 0.95 and false exclusion CP hi <= 0.05."""
    ok_u = res["upper"]["cp_lo"] >= 0.95
    bad_u = res["upper"]["cp_hi"] < 0.95
    fe = res.get("false_exclusion")
    ok_f = fe is None or fe["cp_hi"] <= 0.05
    bad_f = fe is not None and fe["cp_lo"] > 0.05
    if bad_u or bad_f:
        return "NIEZWALIDOWANE"
    return "ZWALIDOWANE" if (ok_u and ok_f) else "CZĘŚCIOWO"
