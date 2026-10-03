"""Series 3 exploratory analysis E8 - NOT pre-registered. Written after the series-3 TEST stage (6151738) and committed
before it was run. It explains the failed P4b validity condition V3 on LAT-DIPL and checks how robust the three
manuscript resets are; it changes no decision in results/series3/test/decisions.json.

Observation that motivated E8 (made after TEST, while reading the validity runs): with the >= 2-glyph filter the number
of usable across-line pairs is larger in the observed order than in the within-line shuffles whenever tokens at the
line edges are longer than tokens inside the line (LAT-DIPL +6.4 %, deu-ref-F002 +8.3 %, F007 +7.8 %, F281 +5.4 %;
VMS +0.1 %). The plug-in MI bias falls like 1/n, so the shuffled baseline of the across pairs carries more bias than the
observed value: adj_a is pushed down and Delta up. The R7.2 premise "same number of pairs, the bias cancels" does not
hold under the filter. BANANA keeps token lengths in place, which is why V3 (BANANA) failed on LAT-DIPL while V2
(shuffled copies, where the observed order is itself a shuffle) passed.

E8a  Pair-count imbalance: usable within / across pairs, observed vs. mean of 200 plain within-line shuffles, for every
     P4b unit (TEST, >= 2 glyphs).
E8b  P4b-S: P4b with a stratified baseline - inside every line usable tokens are permuted only among usable slots - so
     every shuffle has exactly the observed pair masks and the plug-in bias cancels exactly. Same units, B, intervals and
     reset criterion as R7.2. Validity: V1 (LAT-R, NAI-R), V2 (50 shuffled copies of VMS and LAT-DIPL TEST), V3 (BANANA-50)
     on VMS, LAT-DIPL and on the three manuscripts that reset under P4b; for those three manuscripts V3 is also run with
     the registered baseline (it was not part of R7.2). Data seeds of V2/V3 are those of the registered runs
     ("P4b-cal|..." / "P4b-banana|..."), so the two baselines are compared on the same synthetic texts. B = 100.
E8c  High-resolution permutation p (B = 20 000, both baselines) for the VMS and every manuscript that resets under either
     baseline. With B = 400 the smallest attainable p is 1/401 = 0.0025 > 0.01/96, so "0 resets after Holm" in the
     registered output is forced by the resolution and says nothing. Holm across the 96 manuscripts is recomputed with
     the high-resolution p where available and the B = 400 p otherwise.
E8d  Description of the resetting manuscripts: registry entry, most frequent line-initial / line-final tokens, three
     TEST lines (decoded).

E8e  (added after E8a/E8b had been read, run separately: `--part e8e`) Bias check of adj_a in small manuscripts. In the
     resetting manuscripts the plug-in MI of ~440 across-line pairs over 59-99 glyph types is ~0.8-1.5 bit for both the
     observed order and the baseline, so adj_a is a small difference of two large biased numbers, and the bias depends
     on the marginals (formulaic line starts make the observed Y marginal narrower than the shuffled one), which neither
     baseline equalises. E8e measures each dependence against independence with the observed marginals: Y is permuted
     among the pairs of the same set (2000 permutations), adj'_w = MI_w - mean MI_w^perm, adj'_a likewise,
     p'_a = P(MI_a^perm >= MI_a). adj'_* includes dependence through shared line context (not only adjacency), so it is
     used only as a bias check of the across side: rho* = adj'_a / adj_w(P4b) puts any across-line dependence over the
     adjacency-only within dependence of P4b (within pair counts are balanced, E8a) and can only over-state a reset's
     rho. Also reported: MI_a(plug-in, no correction) / adj_w, which over-states rho further. Units: VMS, the 96
     manuscripts, ITA-V, LAT-DIPL, DEU-DIPL, LAT-R. Descriptive; counts of manuscripts with P4b criterion (1) and
     rho* < 0.5, and with no detectable across-line dependence (p'_a > 0.05).

Interpretation rule fixed before running: the registered answer (R7.2) stands as registered. E8 can only say (i) whether
the V3 failure is explained by the pair-count imbalance (P4b-S passes V3 where P4b fails), (ii) whether each reset
survives the exact-bias baseline and the Holm correction, (iii) what kind of text resets.

    python -m analysis.exploratory_s3 [--workers 2]
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
from collections import Counter
from functools import lru_cache

import numpy as np

from analysis import diplomatic as D
from analysis import p4b_reset as p4b
from analysis.banana_multi import MAX_FAILS
from analysis.controls import banana, shuffle_within_lines
from analysis.corpus import UNK
from analysis.paths import RESULTS, write_json
from analysis.run_all import log
from analysis.run_series3 import _corpus, p4b_specs
from analysis.stats import holm, rng_for

OUT = RESULTS / "series3" / "exploratory"
REG = RESULTS / "series3" / "test"
B_VALID = 100
N_SEEDS = 50
B_HIGH = 20_000


@lru_cache(maxsize=1)
def _kinds() -> dict[str, str]:
    return {n: k for k, n in p4b_specs()}


def _kind_of(name: str) -> str:
    return _kinds()[name]


def _imbalance_job(spec: tuple[str, str]) -> tuple[str, dict]:
    kind, name = spec
    c, grp = _corpus(kind, name, "test")
    pf = p4b.PairFrame(c, grp, 2)
    return name, {"kind": kind, **p4b.pair_count_imbalance(pf, rng_for(f"E8a|{name}"))}


def _strat_job(spec: tuple[str, str]) -> tuple[str, dict]:
    kind, name = spec
    c, grp = _corpus(kind, name, "test")
    t0 = time.time()
    r = p4b.run(c, grp, min_glyphs=2, unit=f"{name}:test", shuffle="strat")
    r["runtime_s"] = round(time.time() - t0, 1)
    r["kind"] = kind
    return name, r


def _validity_job(spec: tuple[str, str, str, int]) -> tuple[str, dict]:
    which, name, shuffle, i = spec
    c, grp = _corpus(_kind_of(name), name, "test")
    rng = rng_for(f"P4b-{which}|{name}|{i}")
    data = shuffle_within_lines(c, rng, f"{name}+cal{i}") if which == "cal" else banana(c, rng, f"{name}+ban{i}")
    r = p4b.run(data, grp, B=B_VALID, unit=f"{name}|{which}|{i}", shuffle=shuffle)
    return f"{which}|{name}|{shuffle}", {"p_delta": r.get("p_delta"), "reset": r["reset"], "evaluated": r["evaluated"]}


def _high_job(spec: tuple[str, str]) -> tuple[str, dict]:
    name, shuffle = spec
    c, grp = _corpus(_kind_of(name), name, "test")
    return f"{name}|{shuffle}", p4b.perm_p(c, grp, B_HIGH, rng_for(f"E8c|{name}|{shuffle}"), shuffle)


def _summ(runs: list[dict]) -> dict:
    n5 = sum(1 for r in runs if r["p_delta"] is not None and r["p_delta"] < 0.05)
    nres = sum(1 for r in runs if r["reset"])
    return {"n_seeds": len(runs), "n_evaluated": sum(1 for r in runs if r["evaluated"]),
            "n_p_delta_below_0.05": n5, "n_p_delta_below_0.01": sum(1 for r in runs if r["p_delta"] is not None
                                                                     and r["p_delta"] < 0.01),
            "n_reset": nres, "passes_V2_rule": bool(n5 <= MAX_FAILS and nres == 0), "passes_V3_rule": bool(n5 <= MAX_FAILS)}


def _holm(p4: dict, high: dict, shuffle: str, ms: list[str]) -> dict:
    pmax, src = {}, {}
    for m in ms:
        r = p4[m]
        if not r["evaluated"]:
            continue
        h = high.get(f"{m}|{shuffle}")
        if h is not None:
            pmax[m], src[m] = max(h["p_w"], h["p_delta"]), f"B={B_HIGH}"
        else:
            pmax[m], src[m] = max(r["p_w"], r["p_delta"]), "B=400"
    adj = holm(pmax)
    resets = [m for m in ms if p4[m].get("reset")]
    return {"n_tested": len(pmax), "resets": resets,
            "resets_after_holm": [m for m in resets if adj[m] < p4b.ALPHA],
            "per_reset_unit": {m: {"p_max": pmax[m], "p_holm": adj[m], "p_source": src[m]} for m in resets}}


def _describe(ms: str) -> dict:
    reg = D.registry()[ms]
    c = D.ms_corpus(ms, "test")
    lines = [ln for ln in c.lines if ln.tokens]
    first = Counter(D.decode(ln.tokens[0]) for ln in lines if ln.tokens[0] != UNK)
    last = Counter(D.decode(ln.tokens[-1]) for ln in lines if ln.tokens[-1] != UNK)
    n = len(lines)
    samples = [" ".join(D.decode(t) if t != UNK else "?" for t in ln.tokens) for ln in lines if len(ln.tokens) >= 3][:3]
    return {"shelfmark": reg.shelfmark, "lang": reg.lang, "century": reg.century, "genre": reg.genre,
            "content": reg.content, "n_lines_test": n,
            "mean_tokens_per_line": sum(len(ln.tokens) for ln in lines) / n,
            "top_line_initial": [(t, k, k / n) for t, k in first.most_common(5)],
            "top_line_final": [(t, k, k / n) for t, k in last.most_common(5)],
            "sample_lines": samples}


N_MARG = 2000


def marginal_adjusted(pf: p4b.PairFrame, rng: np.random.Generator, n_perm: int) -> dict:
    """E8e: dependence of the observed pairs against independence with the observed marginals (Y permuted inside the
    within set and inside the across set separately)."""
    xw, yw, mw, xa, ya, ma = pf.pairs()
    xw, yw, xa, ya = xw[mw], yw[mw], xa[ma], ya[ma]
    if xa.size == 0 or xw.size == 0:
        raise ValueError(f"{pf.name}: no usable pairs")
    mi_w, mi_a = p4b._mi_codes(xw, yw, pf.k), p4b._mi_codes(xa, ya, pf.k)
    nw, na = np.empty(n_perm), np.empty(n_perm)
    for b in range(n_perm):
        nw[b] = p4b._mi_codes(xw, rng.permutation(yw), pf.k)
        na[b] = p4b._mi_codes(xa, rng.permutation(ya), pf.k)
    aw, aa = mi_w - nw.mean(), mi_a - na.mean()
    top_y = Counter(ya.tolist()).most_common(1)[0][1] / ya.size
    return {"n_within": int(xw.size), "n_across": int(xa.size), "MI_w": mi_w, "MI_a": mi_a,
            "perm_mean_w": float(nw.mean()), "perm_mean_a": float(na.mean()), "adj_w_marg": float(aw),
            "adj_a_marg": float(aa), "rho_marg": float(aa / aw) if aw > 0 else float("inf"),
            "p_w_marg": (1 + int(np.sum(nw >= mi_w - 1e-12))) / (1 + n_perm),
            "p_a_marg": (1 + int(np.sum(na >= mi_a - 1e-12))) / (1 + n_perm),
            "share_top_line_initial_glyph_across": float(top_y)}


def _marg_job(spec: tuple[str, str]) -> tuple[str, dict]:
    kind, name = spec
    c, grp = _corpus(kind, name, "test")
    return name, {"kind": kind, **marginal_adjusted(p4b.PairFrame(c, grp, 2), rng_for(f"E8e|{name}"), N_MARG)}


def main_e8e(workers: int) -> None:
    specs = p4b_specs()
    strat = json.loads((OUT / "E8b_P4bS.json").read_text(encoding="utf-8"))
    reg_p4 = json.loads((REG / "P4b.json").read_text(encoding="utf-8"))
    ms = [n for k, n in specs if k == "ms"]
    jobs = [(k, n) for k, n in specs if k in ("vms", "ms") or n in ("ITA-V", "LAT-DIPL", "DEU-DIPL", "LAT-R")]
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        res = dict(pool.imap_unordered(_marg_job, jobs))
    for n, r in res.items():
        src = reg_p4.get(f"{n}|2", {})
        r["adj_w_P4b"] = src.get("adj_w")
        r["conservative_rho_plugin"] = (r["MI_a"] / src["adj_w"]) if src.get("adj_w") and src["adj_w"] > 0 else None
        # any across-line dependence (adjacency + shared context) over the adjacency-only within dependence of P4b:
        # the numerator can only over-state the adjacency part, so this ratio is conservative for a reset
        r["rho_conservative_marg"] = (r["adj_a_marg"] / src["adj_w"]) if src.get("adj_w") and src["adj_w"] > 0 else None
        r["reset_P4b"] = src.get("reset")
        r["reset_P4bS"] = strat.get(n, {}).get("reset")
    ms_ok = [m for m in ms if reg_p4[f"{m}|2"].get("crit_within_dependence")]
    summary = {"N_perm": N_MARG,
               "ms_with_within_dependence_P4b": len(ms_ok),
               "ms_rho_conservative_marg_below_0.5": sorted(m for m in ms_ok if res[m]["rho_conservative_marg"] < 0.5),
               "ms_no_across_dependence_p_a_marg_above_0.05": sorted(m for m in ms_ok if res[m]["p_a_marg"] > 0.05),
               "units": res}
    write_json(summary, OUT / "E8e_marginal_permutation.json")
    log("E8e done")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--part", choices=["main", "e8e"], default="main")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.part == "e8e":
        D.registry()
        main_e8e(args.workers)
        return
    t0 = time.time()
    D.registry()
    reg_p4 = json.loads((REG / "P4b.json").read_text(encoding="utf-8"))
    reg_dec = json.loads((REG / "decisions.json").read_text(encoding="utf-8"))
    specs = p4b_specs()
    ms_eval = [n for k, n in specs if k == "ms"]
    reg_resets = reg_dec["P4b_answer"]["reset_units"]
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        imb = dict(pool.imap_unordered(_imbalance_job, specs))
        write_json(imb, OUT / "E8a_pair_count_imbalance.json")
        log("E8a done")
        strat = dict(pool.imap_unordered(_strat_job, specs))
        write_json(strat, OUT / "E8b_P4bS.json")
        log("E8b P4b-S done")
        strat_resets = [m for m in ms_eval if strat[m].get("reset")]
        v_units = ["VMS", "LAT-DIPL"]
        ms_check = sorted(set(reg_resets) | set(strat_resets))
        vjobs = ([("cal", n, "strat", i) for n in v_units for i in range(N_SEEDS)]
                 + [("banana", n, "strat", i) for n in v_units + ms_check for i in range(N_SEEDS)]
                 + [("banana", n, "line", i) for n in ms_check for i in range(N_SEEDS)])
        runs: dict[str, list] = {}
        for key, r in pool.imap(_validity_job, vjobs, chunksize=4):
            runs.setdefault(key, []).append(r)
        write_json(runs, OUT / "E8b_validity_runs.json")
        log("E8b validity done")
        hjobs = [(n, s) for n in ["VMS"] + ms_check for s in ("line", "strat")]
        high = dict(pool.imap_unordered(_high_job, hjobs))
        write_json(high, OUT / "E8c_high_resolution_p.json")
        log("E8c done")
    reg_runs = json.loads((REG / "P4b_validity_runs.json").read_text(encoding="utf-8"))
    validity = {"V1_strat": {c: strat[c]["reset"] for c in ("LAT-R", "NAI-R")}}
    for n in v_units:
        validity[f"V2|{n}|line (registered)"] = _summ(reg_runs[f"cal|{n}"])
        validity[f"V3|{n}|line (registered)"] = _summ(reg_runs[f"banana|{n}"])
    for key, rs in sorted(runs.items()):
        which, n, s = key.split("|")
        validity[f"{'V2' if which == 'cal' else 'V3'}|{n}|{s}"] = _summ(rs)
    summary = {
        "imbalance": {n: {"across_excess": imb[n]["across_excess"], "within_excess": imb[n]["within_excess"]}
                      for n in ["VMS", "LAT-DIPL", "ITA-V"] + ms_check},
        "imbalance_ms_quantiles_across_excess": sorted(imb[m]["across_excess"] for m in ms_eval),
        "validity": validity,
        "P4bS_main": {n: {k: strat[n].get(k) for k in ("adj_w", "adj_a", "delta", "rho", "p_w", "p_delta",
                                                        "rho_ci", "delta_ci", "reset", "n_across")}
                      for n in [n for k, n in specs if k != "ms"]},
        "P4bS_ms_resets": strat_resets,
        "P4b_registered_ms_resets": reg_resets,
        "P4bS_ms_meeting_within": sum(1 for m in ms_eval if strat[m].get("crit_within_dependence")),
        "P4bS_ms_meeting_delta": sum(1 for m in ms_eval if strat[m].get("crit_delta")),
        "holm_line": _holm({m: reg_p4[f"{m}|2"] for m in ms_eval}, high, "line", ms_eval),
        "holm_strat": _holm({m: strat[m] for m in ms_eval}, high, "strat", ms_eval),
        "high_resolution": high,
        "describe": {m: _describe(m) for m in ms_check},
        "runtime_s": round(time.time() - t0, 1),
    }
    write_json(summary, OUT / "E8_summary.json")
    log(f"E8 finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
