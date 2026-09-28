"""Series 2: the seven P-tests of registration R5.2 on one analysis unit (VMS, a pooled corpus or one manuscript).

    unit_analysis(train, test, kind=...)  ->  dict with P1-sel, P2-sel, P3-first, P3-last, P4, P5a, P5b,
                                               their NULL-SHUF controls, intervals, Holm-adjusted p and the
                                               per-test 'positive' flag (BANANA-50 is added by the runner for
                                               VMS and LAT-DIPL, R5.6).
kind:
  'vms'     VMS: EVA letters, group = folio, P5 alphabet a-z (series 1)
  'pooled'  pooled diplomatic corpus: group = page, P5 alphabet = TRAIN glyphs with >= 20 occurrences + RARE
  'ms'      one manuscript: group = line (few pages per manuscript), same P5 alphabet rule
"""
from __future__ import annotations

import math

import numpy as np

from analysis import h3_position_glyph_mi as h3
from analysis import h4_boundary_dependency as h4
from analysis import h12_affix_models as h12
from analysis import s2_markers as mk
from analysis import s2_position_mi as pmi
from analysis.controls import shuffle_within_lines
from analysis.corpus import Corpus
from analysis.stats import GALLOWS, N_PERM_PRIMARY, N_PERM_SECONDARY, holm, rng_for

TESTS = ("P1-sel", "P2-sel", "P3-first", "P3-last", "P4", "P5a", "P5b")
ALPHA = 0.01
RARE_MIN = 20
THRESH = {"P1-sel": 3.0, "P2-sel": 3.0, "P3": 0.01, "P4_R": 0.5, "P4_R_hi": 0.8}


def _params(kind: str) -> dict:
    if kind == "vms":
        return {"unit": "page", "h4_group": "folio", "h12_group": "auto", "n_rep_half": 1000, "n_boot": 1000}
    if kind == "pooled":
        return {"unit": "page", "h4_group": "folio", "h12_group": "page", "n_rep_half": 1000, "n_boot": 1000}
    if kind == "ms":
        return {"unit": "line", "h4_group": "line", "h12_group": "line", "n_rep_half": 200, "n_boot": 1000}
    raise ValueError(kind)


def _p2_eligible(train: Corpus, test: Corpus, min_para: int) -> bool:
    n = lambda c: sum(1 for ln in c.lines if ln.para_start and len(ln.tokens) >= 3)  # noqa: E731
    return min(n(train), n(test)) >= min_para


def run_h12(train: Corpus, test: Corpus, edge: str, kind: str, n_boot: int, label) -> dict:
    prm = _params(kind)
    if kind == "vms":
        return h12.run(train, test, edge, n_boot=n_boot, group_by=prm["h12_group"])
    alphabet, keep = h12.rare_mapping(train, RARE_MIN)
    tr = h12.apply_mapping(train, keep)
    te = h12.apply_mapping(test, keep)
    lab = lambda c: "RARE" if c == h12.RARE else label(c)  # noqa: E731
    return h12.run(tr, te, edge, n_boot=n_boot, alphabet=alphabet, group_by=prm["h12_group"], label=lab)


def unit_analysis(train: Corpus, test: Corpus, kind: str, label=lambda c: c, min_para: int = 10,
                  descriptive: bool = True) -> dict:
    prm = _params(kind)
    name = test.name
    shuf_rng = rng_for(f"S2-NULL-SHUF|{name}")
    test_shuf = shuffle_within_lines(test, shuf_rng, f"{name}+NULL-SHUF")
    train_shuf = shuffle_within_lines(train, shuf_rng, f"{train.name}+NULL-SHUF")
    R: dict = {"unit": name, "kind": kind, "tests": {}}
    T = R["tests"]

    # P1-sel / P2-sel
    for tname, key in (("P1", "P1-sel"), ("P2", "P2-sel")):
        if tname == "P2" and not _p2_eligible(train, test, min_para):
            T[key] = {"undefined": f"fewer than {min_para} paragraph-initial lines (>= 3 tokens) in TRAIN or TEST"}
            continue
        r = mk.run(train, test, tname, N_PERM_PRIMARY, rng_for(f"S2|{key}|{name}"), prm["unit"], prm["n_boot"], label)
        if "undefined" not in r:
            null = mk.evaluate(test_shuf, tname, mk.feature_for(tname, r["marker_code"]), N_PERM_SECONDARY,
                               rng_for(f"S2|{key}|NULL|{name}"))
            r["NULL-SHUF"] = {"E": null["E"], "p": null["p"]}
        T[key] = r

    # P3
    for which in ("first", "last"):
        key = f"P3-{which}"
        r = pmi.run(test, which, prm["unit"], rng_for(f"S2|{key}|{name}"), prm["n_rep_half"])
        null = h3.full_test(test_shuf, which)
        r["NULL-SHUF"] = {"U": null["U"], "p": null["p"]}
        T[key] = r

    # P4
    try:
        r = h4.run(test, N_PERM_PRIMARY, n_rep=prm["n_rep_half"], group_by=prm["h4_group"])
        null = h4.run(test_shuf, N_PERM_SECONDARY, n_rep=50, group_by=prm["h4_group"])
        r["NULL-SHUF"] = {"R": null["R"], "p": null["p"]}
        T["P4"] = r
    except ValueError as e:
        T["P4"] = {"undefined": str(e)}

    # P5
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        try:
            r = run_h12(train, test, edge, kind, prm["n_boot"], label)
            null = run_h12(train_shuf, test_shuf, edge, kind, 300, label)
            r["NULL-SHUF"] = {"dLL": null["dLL"], "p": null["p"]}
            T[key] = r
        except ValueError as e:
            T[key] = {"undefined": str(e)}

    # Holm within the unit and the positive flags (without BANANA-50, which the runner adds where registered)
    pv = {k: v["p"] for k, v in T.items() if "undefined" not in v}
    adj = holm(pv) if pv else {}
    for k, v in T.items():
        if "undefined" in v:
            v["positive_wo_banana"] = False
            continue
        v["p_holm"] = adj[k]
        v["effect_ok"] = effect_ok(k, v)
        v["null_shuf_ok"] = bool(v["NULL-SHUF"]["p"] > 0.05)
        v["positive_wo_banana"] = bool(v["effect_ok"] and v["null_shuf_ok"] and adj[k] < ALPHA)

    if descriptive:
        R["descriptive"] = descriptive_tests(test, kind, label, prm)
    return R


def effect_ok(key: str, v: dict) -> bool:
    if key in ("P1-sel", "P2-sel"):
        return bool(v["E"] >= THRESH[key])
    if key.startswith("P3"):
        return bool(v["U"] >= THRESH["P3"])
    if key == "P4":
        return bool(v["R"] < THRESH["P4_R"] and v["R_ci"][1] < THRESH["P4_R_hi"])
    if key in ("P5a", "P5b"):
        return bool(v["dLL"] > 0 and v["dLL_ci"][0] > 0)
    raise KeyError(key)


def strength(key: str, v: dict) -> float:
    """Point estimate oriented so that larger = stronger edge effect (R5.4)."""
    if "undefined" in v:
        return math.nan
    if key in ("P1-sel", "P2-sel"):
        return v["E"]
    if key.startswith("P3"):
        return v["U"]
    if key == "P4":
        return -v["R"]
    return v["dLL"]


def strength_bound(key: str, v: dict) -> float:
    """The interval bound on the 'strong' side (upper for E/U/dLL, lower for R), oriented like strength()."""
    if "undefined" in v:
        return math.nan
    if key in ("P1-sel", "P2-sel"):
        return v["E_ci"][1]
    if key.startswith("P3"):
        return v["U_ci"][1]
    if key == "P4":
        return -v["R_ci"][0]
    return v["dLL_ci"][1]


def descriptive_tests(test: Corpus, kind: str, label, prm: dict) -> dict:
    """P1-abbr / P2-class / P4-nohyph (diplomatic units) and the series-1 fixed features (VMS)."""
    from analysis import diplomatic as D
    out: dict = {}
    name = test.name
    if kind == "vms":
        feats = {"H1b m-final (L)": ("P1", lambda t: t[-1] == "m"),
                 "H1c gallows-initial (paragraph F)": ("P2", lambda t: t[0] in GALLOWS)}
    else:
        feats = {"P1-abbr: last grapheme abbreviated (L)": ("P1", D.last_is_abbreviated),
                 "P2-class: first grapheme uppercase (paragraph F)": ("P2", D.first_is_upper)}
    for fname, (tname, f) in feats.items():
        try:
            out[fname] = mk.run_fixed(test, tname, f, N_PERM_SECONDARY, rng_for(f"S2|desc|{fname}|{name}"),
                                      prm["unit"], prm["n_boot"], fname)
        except ValueError as e:
            out[fname] = {"undefined": str(e)}
    if kind != "vms":
        try:
            out["P4-nohyph"] = h4.run(test, N_PERM_SECONDARY, n_rep=min(200, prm["n_rep_half"]),
                                      group_by=prm["h4_group"], drop_hyphenated=True)
        except ValueError as e:
            out["P4-nohyph"] = {"undefined": str(e)}
        n_h = sum(1 for ln in test.lines if ln.hyphen_end)
        out["explicit_line_end_division_share"] = n_h / max(1, len(test.lines))
    return out
