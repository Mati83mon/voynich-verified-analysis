"""H4: dependence between adjacent words inside a line vs across a line break.

Pairs: within-line (w_i, w_{i+1}); across-line (last token of line j, first token of line j+1, both lines in
the same paragraph and consecutive). X = last glyph of the left token, Y = first glyph of the right token.

Effect sizes: debiased MI (MI minus mean MI after shuffling Y), within-line pairs subsampled to the number of
across-line pairs. D = MI_within - MI_across, R = MI_across / MI_within.
p-value: label permutation between the two pair sets with the plug-in MI difference as statistic
(exchangeability null; the finite-sample bias is identical under relabelling, so the test is exact).
"""
from __future__ import annotations

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.stats import N_BOOT, N_DEBIAS, _mi_from_joint, ci, perm_p, rng_for


def pairs(corpus: Corpus, group_by: str = "folio", drop_hyphenated: bool = False) -> dict:
    """group_by: 'folio' (VMS; page for diplomatic corpora), 'para' (controls) or 'line' (single manuscripts) -
    the resampling unit of the interval. An across-line pair requires the last token of line j and the first token
    of line j+1 to be in the same paragraph (Line.para_last handles paragraphs that start mid-line).
    drop_hyphenated: skip across-line pairs whose left line ends with an explicit word-division mark."""
    if group_by not in ("folio", "para", "line"):
        raise ValueError(group_by)
    wx, wy, wg, ax, ay, ag = [], [], [], [], [], []
    lines = corpus.lines
    for j, ln in enumerate(lines):
        grp = (ln.folio if group_by == "folio" else f"{ln.doc}|{ln.para_id}" if group_by == "para"
               else f"{ln.doc}|{ln.line_id}")
        t = ln.tokens
        for a, b in zip(t, t[1:]):
            if a != UNK and b != UNK:
                wx.append(ord(a[-1]))
                wy.append(ord(b[0]))
                wg.append(grp)
        if j + 1 < len(lines):
            nx = lines[j + 1]
            last_para = ln.para_last if ln.para_last >= 0 else ln.para_id
            if (nx.doc == ln.doc and nx.para_id == last_para and not nx.para_start and t and nx.tokens
                    and not (drop_hyphenated and ln.hyphen_end)):
                a, b = t[-1], nx.tokens[0]
                if a != UNK and b != UNK:
                    ax.append(ord(a[-1]))
                    ay.append(ord(b[0]))
                    ag.append(grp)
    if not ax:
        raise ValueError(f"no across-line pairs in {corpus.name}")
    return {"wx": np.array(wx), "wy": np.array(wy), "wg": np.array(wg, dtype=object),
            "ax": np.array(ax), "ay": np.array(ay), "ag": np.array(ag, dtype=object)}


def _encode(x: np.ndarray, y: np.ndarray):
    _, xi = np.unique(x, return_inverse=True)
    _, yi = np.unique(y, return_inverse=True)
    return xi, yi, xi.max() + 1, yi.max() + 1


def _mi(xi, yi, kx, ky) -> float:
    joint = np.bincount(xi * ky + yi, minlength=kx * ky).reshape(kx, ky).astype(float)
    return _mi_from_joint(joint)


def debiased(x, y, rng, n_shuffle: int) -> float:
    xi, yi, kx, ky = _encode(x, y)
    raw = _mi(xi, yi, kx, ky)
    bias = np.mean([_mi(xi, rng.permutation(yi), kx, ky) for _ in range(n_shuffle)])
    return raw - float(bias)


def effect_sizes(pr: dict, rng, n_sub: int = N_DEBIAS, n_shuffle: int = N_DEBIAS) -> dict:
    na = len(pr["ax"])
    mi_a = debiased(pr["ax"], pr["ay"], rng, n_shuffle)
    subs = []
    nw = len(pr["wx"])
    if nw < na:
        raise ValueError("fewer within-line pairs than across-line pairs")
    for _ in range(n_sub):
        pick = rng.choice(nw, size=na, replace=False)
        subs.append(debiased(pr["wx"][pick], pr["wy"][pick], rng, max(10, n_shuffle // 10)))
    mi_w = float(np.median(subs))
    return {"n_within": nw, "n_across": na, "mi_within": mi_w, "mi_across": mi_a, "D": mi_w - mi_a,
            "R": mi_a / mi_w if mi_w > 0 else float("nan")}


def permutation_test(pr: dict, rng, n_perm: int) -> dict:
    x = np.concatenate([pr["wx"], pr["ax"]])
    y = np.concatenate([pr["wy"], pr["ay"]])
    xi, yi, kx, ky = _encode(x, y)
    code = xi * ky + yi
    nw, na = len(pr["wx"]), len(pr["ax"])
    lab = np.zeros(nw + na, dtype=bool)
    lab[nw:] = True

    def stat(across_mask):
        jw = np.bincount(code[~across_mask], minlength=kx * ky).reshape(kx, ky).astype(float)
        ja = np.bincount(code[across_mask], minlength=kx * ky).reshape(kx, ky).astype(float)
        return _mi_from_joint(jw) - _mi_from_joint(ja)

    obs = stat(lab)
    null = np.empty(n_perm)
    for i in range(n_perm):
        null[i] = stat(rng.permutation(lab))
    return {"T_plugin": obs, "p": perm_p(obs, null, "greater"), "n_perm": n_perm}


def half_sample_interval(pr: dict, rng, n_rep: int = N_BOOT, frac: float = 0.5, n_sub: int = 20,
                         n_shuffle: int = 20) -> dict:
    """Interval for D and R from subsamples of 50% of the groups (folios / paragraphs) drawn WITHOUT replacement
    (amendment R4). Resampling with replacement duplicates pairs and inflates the plug-in MI of the small
    across-line set; half-samples contain no duplicates. The half-sample spread is roughly sqrt(2) wider than
    the sampling spread of the full-data estimate, so the interval is conservative."""
    groups = np.unique(np.concatenate([pr["wg"], pr["ag"]]))
    wmem = {g: np.flatnonzero(pr["wg"] == g) for g in groups}
    amem = {g: np.flatnonzero(pr["ag"] == g) for g in groups}
    k = max(2, int(np.ceil(frac * len(groups))))
    Ds, Rs = [], []
    for _ in range(n_rep):
        pick = rng.choice(groups, size=k, replace=False)
        wi = np.concatenate([wmem[g] for g in pick])
        ai = np.concatenate([amem[g] for g in pick])
        if len(ai) < 20 or len(wi) < len(ai):
            continue
        sub = {"wx": pr["wx"][wi], "wy": pr["wy"][wi], "ax": pr["ax"][ai], "ay": pr["ay"][ai]}
        es = effect_sizes(sub, rng, n_sub=n_sub, n_shuffle=n_shuffle)
        Ds.append(es["D"])
        Rs.append(es["R"])
    if not Ds:
        raise ValueError("no usable half-samples (too few across-line pairs)")
    return {"interval_method": f"{int(frac * 100)}% group subsamples without replacement", "n_rep_used": len(Ds),
            "D_ci": ci(np.array(Ds)), "R_ci": ci(np.array(Rs))}


def run(corpus: Corpus, n_perm: int, n_rep: int = N_BOOT, group_by: str = "folio",
        drop_hyphenated: bool = False) -> dict:
    rng = rng_for(f"H4|{corpus.name}" + ("|nohyph" if drop_hyphenated else ""))
    pr = pairs(corpus, group_by, drop_hyphenated)
    out = {"corpus": corpus.name, "resampling_unit": group_by}
    out.update(effect_sizes(pr, rng))
    out.update(permutation_test(pr, rng, n_perm))
    out.update(half_sample_interval(pr, rng, n_rep))
    return out
