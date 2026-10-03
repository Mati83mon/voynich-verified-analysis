"""Series 5 runner (registration R9): repeated within-line phrases and the line-break reset.

    python -m analysis.run_series5 [--workers 2]

One stage. The gate (R9.7) refuses to run unless the commit that introduced registration R9 is a strict ancestor of the
commit that added the series-5 code, the registration text of that commit is still a byte prefix of
PRE_REGISTRATIONS.md, and the analysis code has no uncommitted changes. Writes results/series5/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import multiprocessing as mp
import platform
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.stats import spearmanr

from analysis import collocations as co
from analysis import diplomatic as D
from analysis import formula_lines as fl
from analysis import p4b_reset as p4b
from analysis.controls import control_split, load_control, vms
from analysis.paths import RESULTS, ROOT, registration_intact, sha256, verify_hashes, write_json
from analysis.run_all import git, log
from analysis.stats import rng_for

PREREG = ROOT / "PRE_REGISTRATIONS.md"
OUT = RESULTS / "series5"
DECISION_UNITS = ("deu-ref-F002", "deu-ref-F281", "VMS")
DESCRIPTIVE_UNITS = ("deu-ref-F007", "ITA-V")
VARIANTS = ("C1", "C2")
SYMMETRIC = ("C1-S", "C2-S")
N_CONTROL = 100
CONTROL_RUN = {"B": 100, "n_half": 50, "b_inner": 10}
N_MARG = 2000
N_SPEARMAN = 10_000
POP_B = 200


# ------------------------------------------------------------------------------------------------------------
# gate (R9.7)
# ------------------------------------------------------------------------------------------------------------
def check_gate() -> dict:
    if "## Rejestracja R9" not in PREREG.read_text(encoding="utf-8"):
        raise RuntimeError("registration R9 missing from PRE_REGISTRATIONS.md")
    reg_commits = git("log", "--reverse", "--format=%H", "-S", "## Rejestracja R9", "--", "PRE_REGISTRATIONS.md")
    code_commits = git("log", "--reverse", "--diff-filter=A", "--format=%H", "--", "analysis/collocations.py")
    if not reg_commits or not code_commits:
        raise RuntimeError("registration R9 or the series-5 code is not committed")
    reg, code = reg_commits.splitlines()[0], code_commits.splitlines()[0]
    if reg == code:
        raise RuntimeError("registration R9 and the series-5 code were committed together; R9 must come first")
    r = subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", reg, code])
    if r.returncode != 0:
        raise RuntimeError(f"registration commit {reg[:7]} is not an ancestor of the code commit {code[:7]}")
    reg_text = subprocess.run(["git", "-C", str(ROOT), "show", f"{reg}:PRE_REGISTRATIONS.md"], capture_output=True,
                              check=True).stdout
    if not registration_intact(PREREG, hashlib.sha256(reg_text).hexdigest()):
        raise RuntimeError("the R9 registration text was changed after it was committed")
    dirty = git("status", "--porcelain", "--", "analysis", "tools", "tests")
    if dirty:
        raise RuntimeError(f"uncommitted changes in analysis code:\n{dirty}")
    return {"registration_commit": reg, "code_commit": code}


# ------------------------------------------------------------------------------------------------------------
def unit_corpus(name: str, part: str):
    if name == "VMS":
        return vms(part), "folio", (lambda t: t)
    if name == "ITA-V":
        return control_split(load_control(name), part), "para", (lambda t: t)
    return D.ms_corpus(name, part), "line", D.decode


def _frame(name: str, part: str):
    c, grp, dec = unit_corpus(name, part)
    pf = p4b.PairFrame(c, grp, 2)
    return c, pf, dec


def _marg_within(pf, keep_w, label: str) -> dict:
    xw, yw, mw, _, _, _ = pf.pairs()
    m = mw & keep_w
    mi, pm, p = fl._marg(xw[m], yw[m], pf.k, rng_for(label), N_MARG)
    return {"MI": mi, "perm_mean": pm, "adj_marg": mi - pm, "p": p, "n": int(m.sum())}


def _marg_across(pf, keep_a, label: str) -> dict:
    _, _, _, xa, ya, ma = pf.pairs()
    m = ma & keep_a
    mi, pm, p = fl._marg(xa[m], ya[m], pf.k, rng_for(label), N_MARG)
    return {"MI": mi, "perm_mean": pm, "adj_marg": mi - pm, "p": p, "n": int(m.sum())}


def _top(counts: dict, dec, n: int = 10) -> list:
    return [{"phrase": " ".join(dec(t) for t in g), "count": c}
            for g, c in sorted(counts.items(), key=lambda kv: -kv[1])[:n]]


def _main_job(spec: tuple[str, str]) -> tuple[str, dict]:
    name, part = spec
    t0 = time.time()
    c, pf, dec = _frame(name, part)
    ps = co.phrase_sets(c)
    mw, ma = co.usable_masks(pf)
    allw, alla = np.ones(pf.w_left.size, dtype=bool), np.ones(pf.a_left.size, dtype=bool)
    full = co.run_masked(pf, allw, alla, rng_for(f"P4bS|{name}:{part}|2"))
    out = {"unit": f"{name}:{part}", "n_usable_within": int(mw.sum()), "n_usable_across": int(ma.sum()),
           "phrases": {"N3": ps["N3"], "N2": ps["N2"], "theta3": ps["theta3"], "theta2": ps["theta2"],
                       "n_trigram_types": len(ps["T"]), "n_bigram_types": len(ps["B"]),
                       "top_trigrams": _top(ps["T_counts"], dec), "top_bigrams": _top(ps["B_counts"], dec)},
           "full": full,
           "marg_across_full": _marg_across(pf, alla, f"R9-M|{name}:{part}|a"),
           "marg_within_full": _marg_within(pf, allw, f"R9-M|{name}:{part}|w-full"),
           "variants": {}}
    for v in VARIANTS + SYMMETRIC:
        m = co.removal_masks(c, pf, ps, v)
        kw, ka = m["keep_w"], m["keep_a"]
        after = co.run_masked(pf, kw, ka, rng_for(f"R9|{name}:{part}|{v}"))
        rec = {"removed_within": int((mw & ~kw).sum()), "removed_within_share": float((mw & ~kw).sum() / mw.sum()),
               "removed_across": int((ma & ~ka).sum()), "removed_across_share": float((ma & ~ka).sum() / ma.sum()),
               "after": after, "marg_within_after": _marg_within(pf, kw, f"R9-M|{name}:{part}|w-{v}")}
        ma_after = out["marg_across_full"] if v in VARIANTS else _marg_across(pf, ka, f"R9-M|{name}:{part}|a-{v}")
        rec["marg_across_after"] = ma_after
        rec["rho_star_after"] = (ma_after["adj_marg"] / after["adj_w"]) if after.get("evaluated") and \
            after["adj_w"] > 0 else float("inf")
        out["variants"][v] = rec
    full_w = full.get("adj_w")
    out["rho_star_full"] = (out["marg_across_full"]["adj_marg"] / full_w) if full_w and full_w > 0 else float("inf")
    out["runtime_s"] = round(time.time() - t0, 1)
    return f"{name}|{part}", out


def _control_job(spec: tuple[str, str, str, str]) -> tuple[str, dict]:
    name, part, variant, kind = spec
    c, pf, _ = _frame(name, part)
    ps = co.phrase_sets(c)
    mw, _ = co.usable_masks(pf)
    m = co.removal_masks(c, pf, ps, variant)
    cells = co.freq_cells(c, pf)
    n_removed = int((mw & ~m["keep_w"]).sum())
    draws, shortfalls = [], []
    alla = np.ones(pf.a_left.size, dtype=bool)
    for i in range(N_CONTROL):
        sel_rng = rng_for(f"R9-{kind}|{name}:{part}|{variant}|{i}")
        kw, short = co.control_keep_w(kind, mw, m["keep_w"], cells, sel_rng)
        r = co.run_masked(pf, kw, alla, rng_for(f"R9-{kind}-run|{name}:{part}|{variant}|{i}"), **CONTROL_RUN)
        draws.append({k: r.get(k) for k in ("evaluated", "adj_w", "adj_a", "delta", "rho", "p_w", "p_delta", "reset")})
        shortfalls.append(short)
    mean_short = float(np.mean(shortfalls)) / n_removed if n_removed else 0.0
    return f"{name}|{part}|{variant}|{kind}", {"draws": draws, "n_removed": n_removed,
                                                "mean_shortfall_share": mean_short}


def _pop_job(m: str) -> tuple[str, dict]:
    c, pf, _ = _frame(m, "test")
    ps = co.phrase_sets(c)
    mw, _ = co.usable_masks(pf)
    allw, alla = np.ones(pf.w_left.size, dtype=bool), np.ones(pf.a_left.size, dtype=bool)
    mk = co.removal_masks(c, pf, ps, "C1")
    full = co.point_masked(pf, allw, alla, rng_for(f"R9-POP|{m}|full"), POP_B)
    after = co.point_masked(pf, mk["keep_w"], alla, rng_for(f"R9-POP|{m}|C1"), POP_B)
    return m, {"full": full, "after_C1": after, "removed_share": float((mw & ~mk["keep_w"]).sum() / mw.sum()),
               "delta_drop": full["delta"] - after["delta"]}


# ------------------------------------------------------------------------------------------------------------
def _spearman(x: list[float], y: list[float], label: str) -> dict:
    a, b = np.array(x, dtype=float), np.array(y, dtype=float)
    rho = float(spearmanr(a, b).statistic)
    rng = rng_for(label)
    null = np.array([spearmanr(a, rng.permutation(b)).statistic for _ in range(N_SPEARMAN)])
    return {"n": int(a.size), "spearman": rho,
            "p_two_sided": (1 + int(np.sum(np.abs(null) >= abs(rho) - 1e-12))) / (1 + N_SPEARMAN)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    verify_hashes()
    gate = check_gate()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    D.registry()
    e8b = json.loads((RESULTS / "series3" / "exploratory" / "E8b_P4bS.json").read_text(encoding="utf-8"))
    reg_p4 = json.loads((RESULTS / "series3" / "test" / "P4b.json").read_text(encoding="utf-8"))
    prof4 = json.loads((RESULTS / "series4" / "profiles.json").read_text(encoding="utf-8"))
    ms_all = sorted(set(D.members("ALL-DIPL")) | set(D.members("MED-DIPL")))
    pop_units = [m for m in ms_all if D.eligible(m) and reg_p4[f"{m}|2"].get("crit_within_dependence")]
    main_specs = [(u, p) for u in DECISION_UNITS for p in ("test", "train")] + [(u, "test") for u in DESCRIPTIVE_UNITS]
    ctrl_specs = [(u, p, v, k) for u in DECISION_UNITS for p in ("test", "train") for v in VARIANTS
                  for k in ("NCR", "NCF")]
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        main_res = dict(pool.imap_unordered(_main_job, main_specs))
        write_json(main_res, OUT / "removal.json")
        log("R9 removal runs done")
        ctrl = dict(pool.imap_unordered(_control_job, ctrl_specs))
        write_json(ctrl, OUT / "controls.json")
        log("R9 controls done")
        pop = dict(pool.imap_unordered(_pop_job, pop_units))
        write_json(pop, OUT / "population.json")
        log("R9.5 population done")
    # consistency with E8b: the 'full' variant must reproduce P4b-S of series 3 on TEST
    for u in DECISION_UNITS + ("deu-ref-F007", "ITA-V"):
        a, b = main_res[f"{u}|test"]["full"], e8b[u]
        if abs(a["delta"] - b["delta"]) > 1e-12 or a["reset"] != b["reset"]:
            raise RuntimeError(f"full P4b-S of {u} does not reproduce E8b: {a['delta']} vs {b['delta']}")
    decisions: dict = {"per_unit": {}, "TEST": {}}
    for u in DECISION_UNITS:
        for part in ("test", "train"):
            mr = main_res[f"{u}|{part}"]
            row = {}
            for v in VARIANTS:
                rec = mr["variants"][v]
                ncr = co.specific(rec["after"], ctrl[f"{u}|{part}|{v}|NCR"]["draws"]) if rec["after"].get("evaluated") \
                    else {"evaluated": False}
                ncf_raw = ctrl[f"{u}|{part}|{v}|NCF"]
                ncf = co.specific(rec["after"], ncf_raw["draws"]) if rec["after"].get("evaluated") else {"evaluated": False}
                ncf["mean_shortfall_share"] = ncf_raw["mean_shortfall_share"]
                ncf["assessed"] = bool(ncf_raw["mean_shortfall_share"] <= co.NCF_MAX_SHORTFALL)
                cls = co.decide(mr["full"], rec["after"], rec["removed_within_share"], ncr, ncf)
                row[v] = {"class": cls, "removed_within_share": rec["removed_within_share"],
                          "reset_full": mr["full"].get("reset"), "reset_after": rec["after"].get("reset"),
                          "NC_R": ncr, "NC_F": ncf}
            decisions["per_unit"][f"{u}|{part}"] = row
        decisions["TEST"][u] = {v: decisions["per_unit"][f"{u}|test"][v]["class"] for v in VARIANTS}
    decisions["TRAIN"] = {u: {v: decisions["per_unit"][f"{u}|train"][v]["class"] for v in VARIANTS}
                          for u in DECISION_UNITS}
    decisions["answer_TEST"] = co.answer(decisions["TEST"])
    decisions["answer_TRAIN"] = co.answer(decisions["TRAIN"])
    r3_pts = [(prof4[f"{m}|test"]["R3"]["R3"], pop[m]["delta_drop"]) for m in pop_units
              if prof4[f"{m}|test"]["R3"]["evaluated"]]
    decisions["population"] = {
        "n_units": len(pop_units),
        "drop_vs_R3": _spearman([a for a, _ in r3_pts], [b for _, b in r3_pts], "R9-SP|R3"),
        "drop_vs_removed_share": _spearman([pop[m]["removed_share"] for m in pop_units],
                                           [pop[m]["delta_drop"] for m in pop_units], "R9-SP|share"),
        "median_removed_share": float(np.median([pop[m]["removed_share"] for m in pop_units])),
        "median_delta_drop": float(np.median([pop[m]["delta_drop"] for m in pop_units]))}
    write_json(decisions, OUT / "decisions.json")
    manifest = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prereg_sha256": sha256(PREREG), "git_head_at_run": git("rev-parse", "HEAD"), **gate,
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "runtime_s": round(time.time() - t0, 1)}
    write_json(manifest, OUT / "manifest.json")
    log(f"series 5 finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
