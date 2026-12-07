"""Series 12 (R16 D, H): calibration with the production budgets, and the direct calibration of the paired contrast D."""
from __future__ import annotations

import numpy as np

from analysis import allograph_text as A
from analysis import h1_position_enrichment as h1
from analysis import h3_position_glyph_mi as h3
from analysis import h8b_backoff_lm as h8b
from analysis import s11_h12 as H
from analysis import s11_p4b as S
from analysis import s12_core as C12
from analysis import s12_cv_h12 as CV
from analysis import s2_markers as mk
from analysis.banana_multi import banana_pair
from analysis.controls import banana, shuffle_within_lines
from analysis.corpus import Corpus
from analysis.stats import N_BOOT, N_PERM_PRIMARY, N_PERM_SECONDARY, ci, rng_for

N_SEEDS = 1000
N_SIGNFLIP = 10_000
N_SIGNFLIP_CAL = 1_000
PROD_TESTS = ("H1a", "H1b", "H1c", "P1-sel", "P2-sel", "P3-first", "P3-last", "P5a-N", "P5b-N", "P5a-CV", "P5b-CV",
              "H8b")


# ------------------------------------------------------------------------------------------------------------------
# D - production budgets
# ------------------------------------------------------------------------------------------------------------------
def _prod_tests(tr: Corpus, te: Corpus, tag: str, marks: dict | None, select_on_train: bool) -> dict:
    res: dict = {}
    for hyp in ("H1a", "H1b", "H1c"):
        res[hyp] = h1.run_spec(te, hyp, N_PERM_PRIMARY, tag)["p"]
    for key in ("P1-sel", "P2-sel"):
        g = mk.select(tr, key[:2])["choice"] if select_on_train else marks.get(key)
        if g is None:
            res[key] = None
            continue
        try:
            res[key] = mk.evaluate(te, key[:2], mk.feature_for(key[:2], g), N_PERM_PRIMARY,
                                   rng_for(f"{tag}|{key}|{te.name}"))["p"]
        except ValueError:
            res[key] = None
    for which in ("first", "last"):
        res[f"P3-{which}"] = h3.full_test(te, which, N_PERM_SECONDARY)["p"]
    for edge, key in (("F", "P5a"), ("L", "P5b")):
        res[f"{key}-N"] = H.run_unit(tr, te, edge, "vms", N_BOOT)["nested"]["p"]
        res[f"{key}-CV"] = CV.run_unit(tr, te, edge, "vms", N_BOOT)["cv_result"]["p"]
    res["H8b"] = h8b.run(tr, te, N_PERM_PRIMARY, "folio")["p"]
    rec = S.run(te, "folio", B=400, unit=f"{tag}|P4b")
    if rec["evaluated"]:
        res["P4b_p_delta"] = rec["p_delta"]
        for m in ("Q", "N"):
            d = C12.decide(rec, m)
            res[f"P4b_reset_R72_{m}"] = d["reset_R72"]
            res[f"P4b_reset_C_{m}"] = d["reset_C"]
    else:
        res["P4b_p_delta"] = None
        for m in ("Q", "N"):
            res[f"P4b_reset_R72_{m}"] = res[f"P4b_reset_C_{m}"] = False
    return res


def prod_ns_seed(train: Corpus, test: Corpus, marks: dict, i: int) -> dict:
    rng = rng_for(f"S12-PNS|VMS|{i}")
    tr_s = shuffle_within_lines(train, rng, f"{train.name}+S12PNS-{i}")
    te_s = shuffle_within_lines(test, rng, f"{test.name}+S12PNS-{i}")
    return _prod_tests(tr_s, te_s, f"S12PNS-{i}", marks, False)


def prod_banana_seed(train: Corpus, test: Corpus, i: int) -> dict:
    btr, bte = banana_pair(train, test, rng_for(f"S12-PBAN|VMS|{i}"))
    btr.name, bte.name = f"{train.name}|S12PB{i}", f"{test.name}|S12PB{i}"
    return _prod_tests(btr, bte, f"S12PB-{i}", None, True)


def prod_p4b_lat_seed(corpus: Corpus, which: str, i: int) -> dict:
    tag = f"S12-PP4b-{which}|LAT-DIPL|{i}"
    rng = rng_for(tag)
    data = shuffle_within_lines(corpus, rng, f"LAT+{tag}") if which == "cal" else banana(corpus, rng, f"LAT+{tag}")
    rec = S.run(data, "folio", B=400, unit=tag)
    out = {"i": i, "evaluated": rec["evaluated"], "p_delta": rec.get("p_delta")}
    for m in ("Q", "N"):
        d = C12.decide(rec, m) if rec["evaluated"] else {"reset_R72": False, "reset_C": False}
        out[f"reset_R72_{m}"], out[f"reset_C_{m}"] = d["reset_R72"], d["reset_C"]
    return out


def rate_status(rows: list[dict], key: str, alpha: float = 0.01) -> dict:
    return C12.axes(sum(1 for r in rows if r[key]), len(rows), alpha)


# ------------------------------------------------------------------------------------------------------------------
# H - paired contrast D
# ------------------------------------------------------------------------------------------------------------------
PAIRS = {"HEB": ("HEB-L", "HEB-0"), "ARA": ("ARA-AL", "ARA-0")}


def unique_ids(ids: list[str], what: str) -> None:
    if len(set(ids)) != len(ids):
        raise RuntimeError(f"duplicate line ids in {what}")


def paired(ra: dict, rz: dict, which: str = "d_nested") -> tuple[np.ndarray, np.ndarray]:
    ida, idz = ra["tokens"]["line_id"], rz["tokens"]["line_id"]
    unique_ids(ida, "variant A")
    unique_ids(idz, "variant Z")
    za = {lid: (g, d) for lid, g, d in zip(ida, ra["tokens"]["group"], ra["tokens"][which])}
    zz = {lid: d for lid, d in zip(idz, rz["tokens"][which])}
    common = [lid for lid in ida if lid in zz]
    if not common:
        raise ValueError("no paired edge tokens")
    diff = np.array([za[l][1] - zz[l] for l in common])
    grp = np.array([za[l][0] for l in common], dtype=object)
    return diff, grp


def d_stats(diff: np.ndarray, grp: np.ndarray, n_boot: int, n_flip: int, rng_boot, rng_flip) -> dict:
    uniq, inv = np.unique(grp, return_inverse=True)
    sums = np.bincount(inv, weights=diff)
    sizes = np.bincount(inv)
    D = float(diff.mean())
    pick = rng_boot.integers(0, uniq.size, size=(n_boot, uniq.size))
    boots = sums[pick].sum(1) / sizes[pick].sum(1)
    signs = rng_flip.choice(np.array([-1.0, 1.0]), size=(n_flip, uniq.size))
    null = (signs * sums[None, :]).sum(1) / diff.size
    return {"D": D, "D_ci": ci(boots), "p_boot": (1 + int(np.sum(boots <= 0))) / (1 + n_boot),
            "p_rand": (1 + int(np.sum(null >= D - 1e-15))) / (1 + n_flip), "n_paired": int(diff.size),
            "n_pages": int(uniq.size)}


def shuffle_pair(ca: Corpus, cz: Corpus, rng, tag: str) -> tuple[Corpus, Corpus]:
    if len(ca.lines) != len(cz.lines):
        raise RuntimeError("variants differ in the number of lines")
    na, nz = [], []
    for la, lz in zip(ca.lines, cz.lines):
        if len(la.tokens) != len(lz.tokens) or la.line_id != lz.line_id:
            raise RuntimeError(f"variants differ in line {la.line_id}")
        perm = rng.permutation(len(la.tokens))
        na.append(tuple(la.tokens[k] for k in perm))
        nz.append(tuple(lz.tokens[k] for k in perm))
    return ca.with_tokens(na, f"{ca.name}+{tag}"), cz.with_tokens(nz, f"{cz.name}+{tag}")


def d_cal_seed(script: str, edge: str, i: int) -> dict:
    a, z = PAIRS[script]
    rng = rng_for(f"S12-DNS|{script}|{edge}|{i}")
    tra, trz = shuffle_pair(A.corpus(a, "train"), A.corpus(z, "train"), rng, f"S12DNS{i}")
    tea, tez = shuffle_pair(A.corpus(a, "test"), A.corpus(z, "test"), rng, f"S12DNS{i}")
    ra = H.run_unit(tra, tea, edge, "pooled", N_BOOT, A.label)
    rz = H.run_unit(trz, tez, edge, "pooled", N_BOOT, A.label)
    diff, grp = paired(ra, rz)
    s = d_stats(diff, grp, N_BOOT, N_SIGNFLIP_CAL, rng_for(f"S12-DNS-B|{script}|{edge}|{i}"),
                rng_for(f"S12-DNS-F|{script}|{edge}|{i}"))
    return {"i": i, "p_boot": s["p_boot"], "p_rand": s["p_rand"], "D": s["D"]}
