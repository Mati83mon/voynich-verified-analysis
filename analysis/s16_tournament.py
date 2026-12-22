"""Series 16 (R20 §5): selection, density ranking, adequacy and the winner rule of the mechanism tournament.

`Reps` holds the features of the replicates of every configuration (10 TRAIN-size, 40 TEST-size). `run` plays the
tournament for one target (TRAIN and TEST feature dicts) on one profile and returns every family's selected
configuration, its distance D, log density l, adequacy A and the winner (or None).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import multivariate_normal
from sklearn.covariance import LedoitWolf

from methods import ppc as P

PROFILES = {"H": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16)),
            "W": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16))}
MIN_ADEQ = {"H": 12, "W": 9}
MARGIN = math.log(100.0)
CAP = 5.0
N_TRAIN_REPS = 10
N_TEST_REPS = 40


def _mat(rows: list[dict], keys) -> np.ndarray:
    return np.array([[r[k] for k in keys] for r in rows], dtype=float)


class Reps:
    PROFILE_KEYS = PROFILES          # series 17 overrides these two class attributes
    MIN_ADEQ_MAP = MIN_ADEQ
    N_TRAIN = N_TRAIN_REPS           # series 20 overrides the number of TRAIN replicates
    N_TEST = N_TEST_REPS

    def __init__(self, reps: dict[str, dict], configs: dict, profile: str):
        """reps[label] = {'train': [feature dicts], 'test': [feature dicts]}; configs[label] = methods.s16 Config."""
        if profile not in self.PROFILE_KEYS:
            raise ValueError(profile)
        self.profile = profile
        self.keys = self.PROFILE_KEYS[profile]
        self.configs = configs
        self.labels = sorted(reps)
        missing = [lb for lb in configs if lb not in reps]
        if missing:
            raise RuntimeError(f"replicates missing for {len(missing)} configurations, e.g. {missing[:3]}")
        self.train_med, self.train_s, self.test = {}, {}, {}
        for lb in self.labels:
            tr, te = reps[lb]["train"], reps[lb]["test"]
            if len(tr) != self.N_TRAIN or len(te) != self.N_TEST:
                raise RuntimeError(f"{lb}: {len(tr)} TRAIN / {len(te)} TEST replicates")
            m = _mat(tr, self.keys)
            med = np.median(m, axis=0)
            mad = np.median(np.abs(m - med), axis=0)
            self.train_med[lb] = med
            self.train_s[lb] = np.maximum(1.4826 * mad, 1e-3 * np.maximum(1.0, np.abs(med)))
            self.test[lb] = _mat(te, self.keys)
        allt = np.vstack([self.test[lb] for lb in self.labels])
        self.scale = allt.std(axis=0)
        if np.any(self.scale <= 0):
            raise RuntimeError(f"zero pooled scale for {[k for k, s in zip(self.keys, self.scale) if s <= 0]}")
        self.families = sorted({configs[lb].family for lb in self.labels})
        self.by_family = {f: [lb for lb in self.labels if configs[lb].family == f] for f in self.families}
        self._gauss: dict[str, tuple] = {}

    def gauss(self, lb: str):
        if lb not in self._gauss:
            z = self.test[lb] / self.scale
            lw = LedoitWolf().fit(z)
            self._gauss[lb] = (lw.location_, lw.covariance_)
        return self._gauss[lb]

    def select(self, x_train: dict, family: str) -> tuple[str, float]:
        x = np.array([x_train[k] for k in self.keys], dtype=float)
        best = None
        for lb in self.by_family[family]:
            d = float(np.mean(np.minimum(np.abs(x - self.train_med[lb]) / self.train_s[lb], CAP)))
            key = (d, self.configs[lb].complexity, lb)
            if best is None or key < best[0]:
                best = (key, lb, d)
        return best[1], best[2]

    def loglik(self, x_test: dict, lb: str) -> float:
        z = np.array([x_test[k] for k in self.keys], dtype=float) / self.scale
        mu, cov = self.gauss(lb)
        return float(multivariate_normal(mean=mu, cov=cov, allow_singular=False).logpdf(z))

    def adequacy(self, x_test: dict, lb: str) -> int:
        x = np.array([x_test[k] for k in self.keys], dtype=float)
        m = self.test[lb]
        return int(np.sum((x >= m.min(axis=0)) & (x <= m.max(axis=0))))

    def run(self, x_train: dict, x_test: dict) -> dict:
        fam = {}
        for f in self.families:
            lb, d = self.select(x_train, f)
            fam[f] = {"config": lb, "D": d, "loglik": self.loglik(x_test, lb), "adequacy": self.adequacy(x_test, lb),
                      "complexity": self.configs[lb].complexity, "L": self.configs[lb].L}
        order = sorted(self.families, key=lambda f: (-fam[f]["loglik"], f))
        best, second = order[0], order[1]
        margin = fam[best]["loglik"] - fam[second]["loglik"]
        adequate = fam[best]["adequacy"] >= self.MIN_ADEQ_MAP[self.profile]
        winner = best if (margin >= MARGIN and adequate) else None
        return {"profile": self.profile, "families": fam, "ranking": order, "best": best, "margin": margin,
                "best_adequate": adequate, "winner": winner,
                "reason": None if winner else ("przewaga < ln 100" if margin < MARGIN else "brak adekwatności")}


def count95(x_test: dict, rows: list[dict]) -> int:
    """Series-7 style descriptive score: features F1-F16 inside [q2.5; q97.5] of the TEST replicates."""
    n = 0
    for k in P.FEATURES:
        v = [r[k] for r in rows]
        lo, hi = np.quantile(v, [0.025, 0.975])
        n += int(lo <= x_test[k] <= hi)
    return n
