"""Series 6 runner (registration R10): positional-allography scripts (Hebrew, Arabic) as a control of P5.

    python -m analysis.run_series6 [--workers 2]

One stage. The gate refuses to run unless the commit that introduced registration R10 is a strict ancestor of the
commit that added analysis/allograph_text.py, the registration text of that commit is still a byte prefix of
PRE_REGISTRATIONS.md, the data hashes match and the analysis code has no uncommitted changes.
Writes results/series6/.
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

from analysis import allograph_text as A
from analysis import nullshuf50 as ns
from analysis import s2_markers as mk
from analysis import s2_position_mi as pmi
from analysis.banana_multi import MAX_FAILS, banana_pair
from analysis.corpus import UNK, Corpus
from analysis.paths import RESULTS, ROOT, registration_intact, sha256, verify_hashes, write_json
from analysis.run_all import git, log
from analysis.s2_units import run_h12
from analysis.stats import N_PERM_PRIMARY, holm, rng_for

PREREG = ROOT / "PRE_REGISTRATIONS.md"
OUT = RESULTS / "series6"
N_BOOT = 1000
N_BOOT_CONTROL = 300
N_SEEDS = 50
PC = {"HEB-L": {"end": "ם", "start": "ו"},
      "ARA-AL": {"end": A.ARA_CODEC.encode("ه", "f"), "start": A.ARA_CODEC.encode("و", "s")}}
PC_P_END, PC_P_START = 0.21, 0.34
VMS_LOWER = {"P5a": 0.300, "P5b": 0.188}       # R10.4: VMS TEST lower bootstrap bounds as registered
PAIRS = {"HEB": ("HEB-L", "HEB-0"), "ARA": ("ARA-AL", "ARA-0")}


def check_gate() -> dict:
    if "## Rejestracja R10" not in PREREG.read_text(encoding="utf-8"):
        raise RuntimeError("registration R10 missing from PRE_REGISTRATIONS.md")
    reg_commits = git("log", "--reverse", "--format=%H", "-S", "## Rejestracja R10", "--", "PRE_REGISTRATIONS.md")
    code_commits = git("log", "--reverse", "--diff-filter=A", "--format=%H", "--", "analysis/allograph_text.py")
    if not reg_commits or not code_commits:
        raise RuntimeError("registration R10 or the series-6 code is not committed")
    reg, code = reg_commits.splitlines()[0], code_commits.splitlines()[0]
    if reg == code:
        raise RuntimeError("registration R10 and the series-6 code were committed together; R10 must come first")
    if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", reg, code]).returncode != 0:
        raise RuntimeError(f"registration commit {reg[:7]} is not an ancestor of the code commit {code[:7]}")
    reg_text = subprocess.run(["git", "-C", str(ROOT), "show", f"{reg}:PRE_REGISTRATIONS.md"], capture_output=True,
                              check=True).stdout
    if not registration_intact(PREREG, hashlib.sha256(reg_text).hexdigest()):
        raise RuntimeError("the R10 registration text was changed after it was committed")
    dirty = git("status", "--porcelain", "--", "analysis", "tools", "tests")
    if dirty:
        raise RuntimeError(f"uncommitted changes in analysis code:\n{dirty}")
    return {"registration_commit": reg, "code_commit": code}


# ------------------------------------------------------------------------------------------------------------
def plant(c: Corpus, variant: str, part: str) -> Corpus:
    """R10.3: line-edge allography of VMS strength made of existing glyphs."""
    rng = rng_for(f"R10-PC|{variant}|{part}")
    g = PC[variant]
    new = []
    for ln in c.lines:
        t = list(ln.tokens)
        if len(t) >= 3:
            if t[-1] != UNK and rng.random() < PC_P_END:
                t[-1] = t[-1][:-1] + g["end"]
            if not ln.para_start and t[0] != UNK and rng.random() < PC_P_START:
                t[0] = g["start"] + t[0]
        new.append(tuple(t))
    return c.with_tokens(new, f"{c.name}+PC")


def _p5(train: Corpus, test: Corpus, kind: str, n_boot: int) -> dict:
    out = {}
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        r = run_h12(train, test, edge, kind, n_boot, A.label)
        out[key] = {k: r[k] for k in ("dLL", "dLL_ci", "p", "n_test_edge", "n_train_edge", "LL_test", "secondary",
                                      "theta_interior", "theta_edge", "alphabet_size")}
    return out


def _main_job(variant: str) -> tuple[str, dict]:
    tr, te = A.corpus(variant, "train"), A.corpus(variant, "test")
    res = {"n_lines_train": len(tr.lines), "n_lines_test": len(te.lines),
           "n_tokens_test": te.n_tokens(), "n_glyph_types": len({ch for t in tr.tokens() + te.tokens() for ch in t}),
           "P5": _p5(tr, te, "pooled", N_BOOT)}
    desc = {}
    for key, tname in (("P1-sel", "P1"),):
        try:
            desc[key] = mk.run(tr, te, tname, N_PERM_PRIMARY, rng_for(f"R10|{key}|{variant}"), "page", N_BOOT, A.label)
        except ValueError as e:
            desc[key] = {"undefined": str(e)}
    for which in ("first", "last"):
        desc[f"P3-{which}"] = pmi.run(te, which, "page", rng_for(f"R10|P3-{which}|{variant}"), 1000)
    res["descriptive"] = desc
    return variant, res


def _pc_job(variant: str) -> tuple[str, dict]:
    tr, te = plant(A.corpus(variant, "train"), variant, "train"), plant(A.corpus(variant, "test"), variant, "test")
    return variant, _p5(tr, te, "pooled", N_BOOT)


def _ns_job(spec: tuple[str, int]) -> tuple[str, int, dict]:
    variant, i = spec
    tr, te = A.corpus(variant, "train"), A.corpus(variant, "test")
    return variant, i, ns.one_seed(tr, te, "pooled", f"R10|{variant}", ("P5a", "P5b"), {}, i)


def _banana_job(spec: tuple[str, int]) -> tuple[str, int, dict]:
    variant, i = spec
    tr, te = A.corpus(variant, "train"), A.corpus(variant, "test")
    btr, bte = banana_pair(tr, te, rng_for(f"R10-BANANA|{variant}|{i}"))
    btr.name, bte.name = f"{tr.name}|B{i}", f"{te.name}|B{i}"
    return variant, i, {key: run_h12(btr, bte, edge, "pooled", N_BOOT_CONTROL, A.label)["p"]
                        for edge, key in (("F", "P5a"), ("L", "P5b"))}


def _ms_job(spec: tuple[str, str]) -> tuple[str, dict]:
    variant, m = spec
    tr, te = A.corpus(variant, "train", m), A.corpus(variant, "test", m)
    return f"{variant}|{m}", {"n_lines_test": len(te.lines), "P5": _p5(tr, te, "ms", N_BOOT)}


# ------------------------------------------------------------------------------------------------------------
def _ctrl_summary(per: dict[str, list[dict]]) -> dict:
    out = {}
    for v, seeds in per.items():
        out[v] = {}
        for key in ("P5a", "P5b"):
            ps = [s[key] for s in seeds if s.get(key) is not None]
            n5 = sum(1 for p in ps if p < 0.05)
            out[v][key] = {"n_seeds": len(ps), "n_requested": len(seeds), "n_p_below_0.05": n5,
                           "passes": bool(len(ps) == len(seeds) and n5 <= MAX_FAILS)}
    return out


def positive(res: dict, ns50: dict, ban50: dict, variant: str) -> dict:
    p5 = res["P5"]
    adj = holm({k: p5[k]["p"] for k in ("P5a", "P5b")})
    out = {}
    for k in ("P5a", "P5b"):
        d = p5[k]
        eff = bool(d["dLL"] > 0 and d["dLL_ci"][0] > 0)
        out[k] = {"dLL": d["dLL"], "dLL_ci": d["dLL_ci"], "p": d["p"], "p_holm": adj[k], "effect": eff,
                  "NULL-SHUF-50": ns50[variant][k], "BANANA-50": ban50[variant][k],
                  "positive": bool(eff and adj[k] < 0.01 and ns50[variant][k]["passes"] and ban50[variant][k]["passes"])}
    return out


def classify(pos: dict, script: str, edge: str) -> str:
    a, z = PAIRS[script]
    pa, pz = pos[a][edge]["positive"], pos[z][edge]["positive"]
    if pa and not pz:
        return "EFEKT ALOGRAFICZNY"
    if pa and pz:
        return "EFEKT NIEALOGRAFICZNY"
    if pz:
        return "INNY"
    return "BRAK EFEKTU"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    verify_hashes()
    gate = check_gate()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    A.rows()
    ms_specs = [(v, m) for s, (a, z) in PAIRS.items() for m in A.manuscripts(s) if A.eligible(a, m) for v in (a, z)]
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        main_res = dict(pool.imap_unordered(_main_job, A.VARIANTS))
        write_json(main_res, OUT / "p5_main.json")
        log("P5 main done")
        pc = dict(pool.imap_unordered(_pc_job, list(PC)))
        write_json(pc, OUT / "positive_control.json")
        log("positive control done")
        ns_per: dict[str, list] = {v: [None] * N_SEEDS for v in A.VARIANTS}
        for v, i, r in pool.imap_unordered(_ns_job, [(v, i) for v in A.VARIANTS for i in range(N_SEEDS)]):
            ns_per[v][i] = r
        ban_per: dict[str, list] = {v: [None] * N_SEEDS for v in A.VARIANTS}
        for v, i, r in pool.imap_unordered(_banana_job, [(v, i) for v in A.VARIANTS for i in range(N_SEEDS)]):
            ban_per[v][i] = r
        write_json({"NULL-SHUF-50": ns_per, "BANANA-50": ban_per}, OUT / "controls_runs.json")
        log("controls done")
        ms_res = dict(pool.imap_unordered(_ms_job, ms_specs))
        write_json(ms_res, OUT / "p5_manuscripts.json")
        log("manuscripts done")
    ns50, ban50 = _ctrl_summary(ns_per), _ctrl_summary(ban_per)
    pos = {v: positive(main_res[v], ns50, ban50, v) for v in A.VARIANTS}
    pc_pass = {v: all(pc[v][k]["dLL"] > 0 and pc[v][k]["dLL_ci"][0] > 0 and pc[v][k]["p"] < 0.01
                      for k in ("P5a", "P5b")) for v in PC}
    script_pc = {"HEB": pc_pass["HEB-L"], "ARA": pc_pass["ARA-AL"]}
    classes = {s: {k: (classify(pos, s, k) if script_pc[s] else "NIEROZSTRZYGNIĘTY (R10.3 niezaliczona)")
                   for k in ("P5a", "P5b")} for s in PAIRS}
    allog = [(s, k) for s in PAIRS for k in ("P5a", "P5b") if classes[s][k] == "EFEKT ALOGRAFICZNY"]
    if not any(script_pc.values()):
        q1 = "NIEROZSTRZYGNIĘTY"
    elif not allog:
        q1 = "NIE"
    elif any(pos[PAIRS[s][0]][k]["dLL"] >= VMS_LOWER[k] for s, k in allog):
        q1 = "TAK, W SKALI VMS"
    else:
        q1 = "CZĘŚCIOWO"
    q2 = {k: {"HEB-AL_positive": pos["HEB-AL"][k]["positive"], "HEB-L_positive": pos["HEB-L"][k]["positive"],
              "fillers_produce_edge_effect": bool(pos["HEB-AL"][k]["positive"] and not pos["HEB-L"][k]["positive"]),
              "dLL_HEB-AL": pos["HEB-AL"][k]["dLL"], "VMS_lower_bound": VMS_LOWER[k],
              "reaches_VMS_scale": bool(pos["HEB-AL"][k]["dLL"] >= VMS_LOWER[k])} for k in ("P5a", "P5b")}
    decisions = {"positive": pos, "NULL-SHUF-50": ns50, "BANANA-50": ban50, "positive_control_passes": pc_pass,
                 "classes": classes, "Q1": q1, "Q2": q2, "n_manuscript_units": len(ms_specs) // 2}
    write_json(decisions, OUT / "decisions.json")
    manifest = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prereg_sha256": sha256(PREREG), "git_head_at_run": git("rev-parse", "HEAD"), **gate,
                "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                "runtime_s": round(time.time() - t0, 1)}
    write_json(manifest, OUT / "manifest.json")
    log(f"series 6 finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
