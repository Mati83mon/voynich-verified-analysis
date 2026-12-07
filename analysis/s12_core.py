"""Series 12 (R16 A1, C): two-axis calibration status and the ratio-free reset criterion C = adj_a - 0.5 adj_w."""
from __future__ import annotations

import math

import numpy as np

from analysis import p4b_reset as p4b
from analysis import s11_p4b as S
from analysis.s11_calibration import clopper_pearson

STRENGTH_ORDER = ("NIEWYSTARCZAJĄCA", "NIEROZSTRZYGNIĘTA", "OGRANICZONA", "ZWALIDOWANA")
QUANTITIES_C = ("adj_w", "adj_a", "delta", "rho", "C")


# ------------------------------------------------------------------------------------------------------------------
# A1 - calibration on two axes
# ------------------------------------------------------------------------------------------------------------------
def axes(k: int, n: int, alpha: float) -> dict:
    lo, hi = clopper_pearson(k, n)
    nominal = "NADWYŻKA NAD α WYKRYTA" if lo > alpha else "NADWYŻKA NIEWYKRYTA"
    tol = "SPEŁNIONA" if hi <= 2 * alpha else "PRZEKROCZONA" if lo > 2 * alpha else "NIEROZSTRZYGNIĘTA"
    excess = lo > alpha
    if excess and hi > 2 * alpha:
        strength = "NIEWYSTARCZAJĄCA"
    elif not excess and hi > 2 * alpha:
        strength = "NIEROZSTRZYGNIĘTA"
    elif excess:
        strength = "OGRANICZONA"
    else:
        strength = "ZWALIDOWANA"
    return {"k": k, "n": n, "rate": k / n, "cp_lo": lo, "cp_hi": hi, "alpha": alpha, "nominal_axis": nominal,
            "tolerance_axis": tol, "strength": strength}


def worst_strength(*s: str) -> str:
    return min(s, key=STRENGTH_ORDER.index)


def summarise_p(pvals: list, n_requested: int) -> dict:
    ps = [p for p in pvals if p is not None]
    out = {"n_requested": n_requested, "n_with_p": len(ps), "n_undefined": n_requested - len(ps)}
    if not ps:
        out["levels"] = None
        return out
    out["levels"] = {str(a): axes(sum(1 for p in ps if p < a), len(ps), a) for a in (0.05, 0.01)}
    return out


# ------------------------------------------------------------------------------------------------------------------
# C - ratio-free criterion
# ------------------------------------------------------------------------------------------------------------------
def c_point(rec: dict) -> float:
    return rec["adj_a"] - 0.5 * rec["adj_w"]


def c_reps(rec: dict) -> np.ndarray:
    a = np.asarray(rec["reps"]["adj_a"], dtype=float)
    w = np.asarray(rec["reps"]["adj_w"], dtype=float)
    if a.size != w.size:
        raise ValueError("replicate lists of adj_a and adj_w differ in length")
    return a - 0.5 * w


def bounds(rec: dict, method: str = "N") -> dict:
    b = {k: S.interval(rec[k], rec["reps"][k], method) for k in S.QUANTITIES}
    b["C"] = S.interval(c_point(rec), c_reps(rec), method)
    return b


def decide(rec: dict, method: str = "N") -> dict:
    """R7.2 criterion (3), ratio-free (3') and the R16 criterion (3C), all with the bounds of `method`."""
    if not rec.get("evaluated"):
        return {"evaluated": False, "reset_R72": False, "reset_ratio_free": False, "reset_C": False}
    b = bounds(rec, method)
    c1 = bool(rec["adj_w"] > 0 and rec["p_w"] < p4b.ALPHA and b["adj_w"][0] > 0)
    c2 = bool(rec["delta"] > 0 and rec["p_delta"] < p4b.ALPHA)
    c3 = bool(c1 and rec["rho"] < p4b.RHO_MAX and b["rho"][1] < p4b.RHO_HI_MAX)
    c3p = bool(c1 and b["adj_a"][1] < 0.5 * b["adj_w"][0])
    c3c = bool(c1 and b["C"][1] < 0)
    return {"evaluated": True, "bounds": {k: list(v) for k, v in b.items()}, "C": c_point(rec), "c1": c1, "c2": c2,
            "reset_R72": bool(c1 and c2 and c3), "reset_ratio_free": bool(c1 and c2 and c3p),
            "reset_C": bool(c1 and c2 and c3c)}


def mc_se(p: float, r: int) -> float:
    return math.sqrt(max(p * (1 - p), 0.0) / r) if r > 0 else float("nan")
