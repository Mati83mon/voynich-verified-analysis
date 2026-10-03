"""Series 7 post-hoc exploratory analysis ES7-1 (NOT part of the registered decision): length-controlled self-citation.

Why: the registered D6 generator drifts — on VMS TRAIN its mean token length is about 20 glyphs against 4.99 (results/
series7/d6_fit.json), because additions (rules II, IV, VI) outweigh deletions (III) and tokens are re-copied generation
after generation. ES7-1 was written after seeing only that TRAIN fit and before any part-D result on TEST.

D6b = D6 + one rule: after the modifications, while the token is longer than L95 (the 95th percentile of VMS TRAIN token
length in glyphs), its first or last glyph group is deleted (rule III). Same grid (p0 × g_line), same TRAIN objective,
40 replicates, same features and the same reproduction rule as D. Result: results/series7/exploratory_d6b.json.

    python -m methods.exploratory_s7
"""
from __future__ import annotations

import numpy as np

from analysis.run_series7 import OUT, check_gate, dump, load
from analysis.run_all import log
from analysis.stats import rng_for
from methods import generators as G
from methods import ppc as P
from methods import ppc_run as PR


def l95(ctx: G.Context) -> int:
    return int(np.quantile([len(t) for t in ctx.train.tokens()], 0.95))


def self_citation_lc(n_tokens: int, ctx: G.Context, p0: float, g_line: float, lmax: int, rng) -> list[str]:
    history = G.seed_lines(ctx.train)
    out: list[str] = []
    lens = np.array(ctx.line_lengths)
    paras = np.array(ctx.para_sizes)
    while len(out) < n_tokens:
        k = int(paras[rng.integers(len(paras))])
        for li in range(k):
            m = int(lens[rng.integers(len(lens))])
            line: list[str] = []
            while len(line) < m:
                j = len(line)
                tok = G._source(history, j, rng)
                pieces = [tok]
                if rng.random() >= p0:
                    for _ in range(int(rng.geometric(G.P_GEOM))):
                        src2 = G._source(history, j, rng)
                        new = []
                        for piece in pieces:
                            new.extend(G._modify(piece, src2, rng))
                        pieces = [p for p in new if p] or pieces
                trimmed = []
                for p in pieces:
                    while len(p) > lmax:
                        u = G.eva_units(p)
                        if len(u) < 2:
                            break
                        p = "".join(u[1:]) if rng.random() < 0.5 else "".join(u[:-1])
                    trimmed.append(p)
                pieces = trimmed
                if j == 0:
                    if li == 0 and rng.random() < G.P_GALLOWS:
                        pieces[0] = G._choice(rng, G.GALLOWS) + pieces[0]
                    elif li > 0 and rng.random() < g_line:
                        pieces[0] = G.LINE_PREFIX[int(rng.integers(len(G.LINE_PREFIX)))] + pieces[0]
                line.extend(pieces[: m - len(line)])
            history.append(line)
            out.extend(line)
    return out[:n_tokens]


def generate_lc(ctx: G.Context, p0: float, g: float, lmax: int, n: int, label: str):
    rng = rng_for(label)
    toks = self_citation_lc(n, ctx, p0, g, lmax, rng)
    return ctx.finish(toks, rng, label, n)


def main() -> None:
    gate = check_gate(code_file="methods/exploratory_s7.py")
    ctx = G.Context()
    lmax = l95(ctx)
    vms_train = P.features(ctx.train, "VMS-TRAIN")
    n_train = ctx.train.n_tokens()
    rows = []
    for p0, g in G.D6_GRID:
        reps = [P.features(generate_lc(ctx, p0, g, lmax, n_train, f"ES7-1|fit|{p0}|{g}|{r}"), f"ES7-1|fit|{p0}|{g}|{r}")
                for r in range(1, G.D6_FIT_REPS + 1)]
        z2, det = 0.0, {}
        for f in G.D6_FIT_FEATURES:
            vals = np.array([x[f] for x in reps])
            sd = max(float(vals.std(ddof=1)), 1e-3 * abs(vms_train[f]), 1e-9)
            z = (float(vals.mean()) - vms_train[f]) / sd
            z2 += z * z
            det[f] = {"mean": float(vals.mean()), "vms_train": vms_train[f], "z": z}
        rows.append({"p0": p0, "g_line": g, "sum_z2": z2, "detail": det})
        log(f"ES7-1 fit p0={p0} g={g}: {z2:.1f}")
    best = min(rows, key=lambda r: r["sum_z2"])
    reps = []
    for r in range(1, PR.N_REPS + 1):
        c = generate_lc(ctx, best["p0"], best["g_line"], lmax, ctx.n_test, f"ES7-1|rep|{r}")
        reps.append(P.features(c, f"ES7-1|rep|{r}"))
    pp = load(OUT / "ppc.json")
    vms_f = pp["vms_features"]["ZL3b"]
    feats = {}
    for f in P.FEATURES:
        vals = [x[f] for x in reps]
        lo, hi = np.quantile(vals, [0.025, 0.975])
        feats[f] = {"vms": vms_f[f], "q025": float(lo), "q975": float(hi), "median": float(np.median(vals)),
                    "reproduced": bool(lo <= vms_f[f] <= hi)}
    n_rep = sum(1 for v in feats.values() if v["reproduced"])
    scores = dict(pp["scores"])
    scores["D6"] = n_rep
    comp = dict(pp["complexity"])
    out = {"status": "post hoc (ES7-1), poza rejestracją; nie zmienia rozstrzygnięcia D", "L95": lmax,
           "grid": rows, "chosen": {"p0": best["p0"], "g_line": best["g_line"]}, "features": feats,
           "n_reproduced": n_rep, "decision_if_D6_replaced_by_D6b": P.decide(scores, comp), **gate}
    dump(OUT / "exploratory_d6b.json", out)
    log(f"ES7-1: D6b reproduces {n_rep}/16")


if __name__ == "__main__":
    main()
