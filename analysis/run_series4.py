"""Series 4 runner (registration R8): line formulas and the mechanism of the line-break reset.

    python -m analysis.run_series4 [--workers 2]

One stage (the TEST and TRAIN halves involved were already seen in series 2-3, disclosed in R8.0). Refuses to run when
PRE_REGISTRATIONS.md lacks registration R8 or when analysis code has uncommitted changes. Writes results/series4/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import multiprocessing as mp
import platform
import sys
import time

import numpy as np
import scipy
from scipy.stats import spearmanr

from analysis import diplomatic as D
from analysis import formula_lines as fl
from analysis import p4b_reset as p4b
from analysis.controls import CONTROL_FILES, control_split, load_control, shuffle_within_lines, vms
from analysis.corpus import Corpus
from analysis.paths import RESULTS, ROOT, sha256, verify_hashes, write_json
from analysis.run_all import git, log
from analysis.stats import rng_for

PREREG = ROOT / "PRE_REGISTRATIONS.md"
OUT = RESULTS / "series4"
DECISION_MS = ("deu-ref-F002", "deu-ref-F007", "deu-ref-F281")
VMS_SECTIONS = ("H/A", "H/B", "S/B", "B/B", "P/A")
DECISION_SECTIONS = ("S/B", "H/A")
SPLIT_CONTROLS = ("ITA-V", "LAT-R", "NAI-R")
SECTION_MIN_ACROSS = 150
NCD_COPIES, NCD_MAX_PHI, NCD_MIN_PASS = 50, 0.05, 45
N_SPEARMAN = 10_000


def check_gate() -> None:
    if "## Rejestracja R8" not in PREREG.read_text(encoding="utf-8"):
        raise RuntimeError("registration R8 missing from PRE_REGISTRATIONS.md")
    dirty = git("status", "--porcelain", "--", "analysis", "tools", "tests")
    if dirty:
        raise RuntimeError(f"uncommitted changes in analysis code:\n{dirty}")


def eligible_ms() -> list[str]:
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    return [m for m in ms_all if D.eligible(m)]


def vms_section(part: str, sec: str) -> Corpus:
    s, lang = sec.split("/")
    lines = [ln for ln in vms(part).lines if ln.section == s and ln.language == lang]
    if not lines:
        raise RuntimeError(f"VMS {part} has no lines in section {sec}")
    return Corpus(f"VMS-{sec.replace('/', '')}:{part}", lines)


def unit_corpus(name: str, part: str) -> tuple[Corpus, str, callable]:
    """(corpus, P4b grouping, token decoder)."""
    if name == "VMS":
        return vms(part), "folio", (lambda t: t)
    if name.startswith("VMS-"):
        sec = name[4:5] + "/" + name[5:]
        return vms_section(part, sec), "folio", (lambda t: t)
    if name in CONTROL_FILES:
        return control_split(load_control(name), part), "para", (lambda t: t)
    return D.ms_corpus(name, part), "line", D.decode


def section_names() -> list[str]:
    return [f"VMS-{s.replace('/', '')}" for s in VMS_SECTIONS]


# ------------------------------------------------------------------------------------------------------------
# jobs
# ------------------------------------------------------------------------------------------------------------
def _profile_job(spec: tuple[str, str]) -> tuple[str, dict]:
    name, part = spec
    c, _, dec = unit_corpus(name, part)
    prof = fl.formula_profile(c, dec)
    prof.pop("_F_init_raw")
    prof["R3"] = fl.repetition_density(c, f"{name}:{part}")
    return f"{name}|{part}", prof


def _mechanism_job(spec: tuple[str, str]) -> tuple[str, dict]:
    name, part = spec
    c, grp, dec = unit_corpus(name, part)
    unit = f"{name}:{part}"
    t0 = time.time()
    prof = fl.formula_profile(c, dec)
    f_init = set(prof.pop("_F_init_raw"))
    p4bs = p4b.run(c, grp, min_glyphs=2, unit=unit, shuffle="strat")
    out = {"unit": unit, "phi_init": prof["phi_init"], "n_formula_types_init": prof["n_formula_types_init"],
           "F_init": prof["F_init"][:10], "P4bS": {k: p4bs.get(k) for k in ("evaluated", "adj_w", "adj_a", "delta", "rho",
                                                                          "p_w", "p_delta", "rho_ci", "reset",
                                                                          "n_across", "crit_within_dependence")}}
    if not p4bs["evaluated"]:
        out.update({"evaluated": False, "reason": p4bs["reason"], "decision": fl.NOT_EVALUATED})
        return f"{name}|{part}", out
    fr = fl.across_frame(c, grp)
    lab_f = np.array([t in f_init for t in fr["right_token"]], dtype=bool)
    lab_par = (fr["right_line"] % 2 == 1)
    split = fl.split_test(fr, lab_f, p4bs["adj_w"], unit)
    nc = fl.split_test(fr, lab_par, p4bs["adj_w"], f"{unit}|NC-S")
    out.update({"evaluated": True, "split": split, "NC_S": nc,
                "subset_P4bS": fl.subset_p4bs(fr, lab_f, unit) if split.get("evaluated") else None,
                "decision": fl.decide(prof, split, nc), "runtime_s": round(time.time() - t0, 1)})
    return f"{name}|{part}", out


def _ncd_job(spec: tuple[str, int]) -> tuple[str, float]:
    name, i = spec
    c, _, dec = unit_corpus(name, "test")
    cp = shuffle_within_lines(c, rng_for(f"R8-NCD|{name}|{i}"), f"{name}+ncd{i}")
    return name, fl.formula_profile(cp, dec)["phi_init"]


def _section_p4bs_job(spec: tuple[str, str]) -> tuple[str, dict]:
    name, part = spec
    c, grp, _ = unit_corpus(name, part)
    r = p4b.run(c, grp, min_glyphs=2, unit=f"{name}:{part}", shuffle="strat")
    r["section_evaluated"] = bool(r["evaluated"] and r["n_across"] >= SECTION_MIN_ACROSS)
    return f"{name}|{part}", r


# ------------------------------------------------------------------------------------------------------------
def association(profiles: dict, ms: list[str]) -> dict:
    reg = json.loads((RESULTS / "series3" / "test" / "P4b.json").read_text(encoding="utf-8"))
    strat = json.loads((RESULTS / "series3" / "exploratory" / "E8b_P4bS.json").read_text(encoding="utf-8"))
    sel = [m for m in ms if reg[f"{m}|2"].get("crit_within_dependence")]
    out = {"n_units": len(sel)}
    for key in ("phi_init", "R3"):
        pts = []
        for m in sel:
            p = profiles[f"{m}|test"]
            v = p["phi_init"] if key == "phi_init" else (p["R3"]["R3"] if p["R3"]["evaluated"] else None)
            if v is not None and strat[m].get("evaluated"):
                pts.append((v, strat[m]["delta"]))
        a = np.array(pts)
        rho = float(spearmanr(a[:, 0], a[:, 1]).statistic)
        rng = rng_for(f"R8-SP|{key}")
        null = np.array([spearmanr(a[:, 0], rng.permutation(a[:, 1])).statistic for _ in range(N_SPEARMAN)])
        out[key] = {"n": len(pts), "spearman": rho, "p_two_sided": (1 + int(np.sum(np.abs(null) >= abs(rho) - 1e-12)))
                    / (1 + N_SPEARMAN)}
    return out


def percentile(value: float, pop: list[float]) -> float:
    a = np.array(pop, dtype=float)
    return float(np.mean(a <= value))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    verify_hashes()
    check_gate()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    D.registry()
    ms = eligible_ms()
    secs = section_names()
    prof_units = ["VMS"] + secs + ms + list(CONTROL_FILES)
    mech_units = list(DECISION_MS) + ["VMS"] + [f"VMS-{s.replace('/', '')}" for s in DECISION_SECTIONS] \
        + [m for m in ms if m not in DECISION_MS] + list(SPLIT_CONTROLS)
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        profiles = dict(pool.imap_unordered(_profile_job, [(u, p) for p in ("test", "train") for u in prof_units]))
        write_json(profiles, OUT / "profiles.json")
        log("R8.1 profiles done")
        ncd: dict[str, list] = {}
        for name, phi in pool.imap_unordered(_ncd_job, [(u, i) for u in list(DECISION_MS) + ["VMS"]
                                                         for i in range(NCD_COPIES)]):
            ncd.setdefault(name, []).append(phi)
        log("NC-D done")
        sec_p4bs = dict(pool.imap_unordered(_section_p4bs_job, [(s, p) for p in ("test", "train") for s in secs]))
        write_json(sec_p4bs, OUT / "sections_P4bS.json")
        log("section P4b-S done")
        mjobs = [(u, "test") for u in mech_units] + [(u, "train") for u in list(DECISION_MS) + ["VMS"]
                                                       + [f"VMS-{s.replace('/', '')}" for s in DECISION_SECTIONS]]
        mech = dict(pool.imap_unordered(_mechanism_job, mjobs))
        write_json(mech, OUT / "mechanism.json")
        log("R8.2 mechanism done")
    ncd_summary = {u: {"n_copies": len(v), "n_phi_le_0.05": sum(1 for x in v if x <= NCD_MAX_PHI),
                       "max_phi": max(v), "passes": sum(1 for x in v if x <= NCD_MAX_PHI) >= NCD_MIN_PASS}
                   for u, v in ncd.items()}
    for c in ("LAT-R", "NAI-R"):
        ncd_summary[c] = {"phi_init_test": profiles[f"{c}|test"]["phi_init"],
                          "passes": profiles[f"{c}|test"]["phi_init"] <= NCD_MAX_PHI}
    write_json(ncd_summary, OUT / "nc_detector.json")
    phi_pop = [profiles[f"{m}|test"]["phi_init"] for m in ms]
    r3_pop = [profiles[f"{m}|test"]["R3"]["R3"] for m in ms if profiles[f"{m}|test"]["R3"]["evaluated"]]
    p90 = float(np.quantile(phi_pop, 0.9))
    rank = {}
    for u in list(DECISION_MS) + ["VMS"] + secs:
        p = profiles[f"{u}|test"]
        rank[u] = {"phi_init": p["phi_init"], "phi_percentile_96": percentile(p["phi_init"], phi_pop),
                   "high_formula_share": p["phi_init"] >= p90,
                   "R3": p["R3"].get("R3"), "R3_percentile": (percentile(p["R3"]["R3"], r3_pop)
                                                              if p["R3"]["evaluated"] else None)}
    sec_reset = {s: {"evaluated": sec_p4bs[f"{s}|test"]["section_evaluated"],
                     "reset": sec_p4bs[f"{s}|test"]["reset"], "n_across": sec_p4bs[f"{s}|test"]["n_across"]}
                 for s in secs}
    non_s = [s for s in secs if s in ("VMS-HA", "VMS-HB", "VMS-BB")]
    sb, ha = profiles["VMS-SB|test"], profiles["VMS-HA|test"]
    r3_disjoint = (sb["R3"]["evaluated"] and ha["R3"]["evaluated"] and sb["R3"]["R3_range"][0] > ha["R3"]["R3_range"][1])
    decisions = {
        "phi_init_p90_of_96": p90, "ranking": rank,
        "mechanism_TEST": {u: mech[f"{u}|test"]["decision"] for u in list(DECISION_MS) + ["VMS", "VMS-SB", "VMS-HA"]},
        "mechanism_TRAIN": {u: mech[f"{u}|train"]["decision"] for u in list(DECISION_MS) + ["VMS", "VMS-SB", "VMS-HA"]},
        "NC_S_TEST": {u: (mech[f"{u}|test"]["NC_S"]["p_D"] if mech[f"{u}|test"].get("evaluated")
                          and mech[f"{u}|test"]["NC_S"].get("evaluated") else None)
                      for u in list(DECISION_MS) + ["VMS", "VMS-SB", "VMS-HA"]},
        "NC_D": ncd_summary,
        "VMS_reset_explained_by_formulas": mech["VMS|test"]["decision"] == fl.FORMULA_EXPLAINS,
        "VMS_sections_reset_TEST": sec_reset,
        "recipe_listness_not_required": any(sec_reset[s]["evaluated"] and sec_reset[s]["reset"] for s in non_s),
        "recipes_more_formulaic_than_herbal_A": bool(sb["phi_init"] >= ha["phi_init"] + 0.1 or r3_disjoint),
        "association": association(profiles, ms),
        "descriptive_ms_split": _ms_split_summary(mech, ms),
    }
    write_json(decisions, OUT / "decisions.json")
    manifest = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prereg_sha256": sha256(PREREG), "git_head_at_run": git("rev-parse", "HEAD"),
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "runtime_s": round(time.time() - t0, 1)}
    write_json(manifest, OUT / "manifest.json")
    log(f"series 4 finished in {time.time() - t0:.1f}s")


def _ms_split_summary(mech: dict, ms: list[str]) -> dict:
    ev = [m for m in ms if mech[f"{m}|test"].get("evaluated") and mech[f"{m}|test"]["split"].get("evaluated")]
    sig = [m for m in ev if mech[f"{m}|test"]["split"]["D"] > 0 and mech[f"{m}|test"]["split"]["p_D"] < fl.ALPHA]
    with_formula = [m for m in ev if mech[f"{m}|test"]["phi_init"] >= fl.PHI_FORMULA]
    dec = {}
    for m in ms:
        d = mech[f"{m}|test"]["decision"]
        dec[d] = dec.get(d, 0) + 1
    nc_hits = [m for m in ev if mech[f"{m}|test"]["NC_S"].get("evaluated") and mech[f"{m}|test"]["NC_S"]["p_D"] < 0.05]
    return {"n_ms": len(ms), "n_split_evaluated": len(ev), "n_phi_ge_0.2": len(with_formula),
            "ms_phi_ge_0.2": with_formula, "n_D_positive_p_lt_0.01": len(sig), "ms_D_sig": sig,
            "decision_counts": dec, "n_NC_S_p_lt_0.05": len(nc_hits), "ms_NC_S_p_lt_0.05": nc_hits,
            "nan_guard": [m for m in ev if math.isnan(mech[f"{m}|test"]["split"]["D"])]}


if __name__ == "__main__":
    sys.exit(main())
