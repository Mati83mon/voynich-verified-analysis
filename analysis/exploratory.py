"""Exploratory analyses run AFTER the TEST stage (not pre-registered; they cannot change any decision).

E1  How often does the BANANA negative control of H1a fire by chance? The pre-registered BANANA control
    uses one seed; here the same control is regenerated with 50 seeds and the distribution of p-values
    is reported (under a valid null it is uniform, so ~5% of seeds give p < 0.05).
E2  H5b-s decomposition: line-initial s-words vs interior s-words, restricted to words whose second glyph
    is not 'h' (sh- words are depleted at line start, which alone can raise the H5b-s rate ratio).
E3  H8 smoothing artefact: the position-specific add-k models give unseen words a larger probability at
    the sparsely populated positions (F, L, P) than the pooled model does, so corpora with many unseen
    words gain "information" from position even without any positional structure. G is recomputed on
    TEST tokens that occur in the TRAIN vocabulary only.
"""
from __future__ import annotations

import numpy as np

from analysis import h1_position_enrichment as h1
from analysis import h5_prefixation as h5
from analysis.controls import banana
from analysis.corpus import UNK, Corpus
from analysis.h8_position_lm import PositionLM
from analysis.stats import N_PERM_SECONDARY, position_arrays, rng_for


def banana_seed_sweep(corpus: Corpus, hyp: str, n_seeds: int = 50, n_perm: int = N_PERM_SECONDARY) -> dict:
    ps, es = [], []
    for s in range(n_seeds):
        b = banana(corpus, np.random.default_rng([7919, s]), name=f"BANANA-{s}")
        r = h1.run_spec(b, hyp, n_perm, f"E1-{s}")
        ps.append(r["p"])
        es.append(r["E"])
    ps = np.array(ps)
    return {"hypothesis": hyp, "n_seeds": n_seeds, "frac_p_below_0.05": float(np.mean(ps < 0.05)),
            "frac_p_below_0.01": float(np.mean(ps < 0.01)), "p_min": float(ps.min()), "p_median": float(np.median(ps)),
            "E_median": float(np.median(es)), "E_max": float(np.max(es))}


def s_prefix_without_sh(corpus: Corpus, vocab: frozenset[str]) -> dict:
    pred = lambda w: w[0] == "s" and len(w) >= 3 and w[1] != "h"  # noqa: E731
    a = h5._collect(corpus, "F", "non_para_start", pred)
    b = h5._collect(corpus, "I", "all", pred)
    r = h5.compare(a, b, h5._hit_prefix(vocab))
    share_sh_F = _share(corpus, "F", lambda w: w.startswith("sh"), lambda w: w[0] == "s")
    share_sh_I = _share(corpus, "I", lambda w: w.startswith("sh"), lambda w: w[0] == "s")
    r.update({"corpus": corpus.name, "share_sh_among_s_words_F": share_sh_F, "share_sh_among_s_words_I": share_sh_I})
    return r


def _share(corpus: Corpus, pos: str, num, den) -> float:
    toks = h5._collect(corpus, pos, "non_para_start" if pos == "F" else "all", lambda w: True)
    d = [w for w in toks if den(w)]
    return sum(1 for w in d if num(w)) / len(d) if d else float("nan")


def h8_in_vocabulary(train: Corpus, test: Corpus, n_perm: int = N_PERM_SECONDARY) -> dict:
    """G restricted to TEST tokens seen in TRAIN, with the same within-line permutation p-value."""
    lm = PositionLM(train)
    pa = position_arrays(test, 3)
    tab = lm.token_table(pa)
    known = np.array([1.0 if (w != UNK and w in lm.all) else 0.0 for w in pa.tokens])
    unknown = np.array([1.0 if (w != UNK and w not in lm.all) else 0.0 for w in pa.tokens])

    def gain(mask, f_idx, l_idx):
        base_I = (tab["I"] - tab["M0"]) * mask
        tot = base_I.sum()
        fP = np.where(pa.para_start[None, :], tab["P"][f_idx], tab["F"][f_idx])
        gf = (fP - tab["M0"][f_idx]) * mask[f_idx] - base_I[f_idx]
        gl = (tab["L"][l_idx] - tab["M0"][l_idx]) * mask[l_idx] - base_I[l_idx]
        return (tot + gf.sum(1) + gl.sum(1)) / mask.sum()

    s0, e0 = pa.starts[None, :], (pa.starts + pa.lengths - 1)[None, :]
    g_known = float(gain(known, s0, e0)[0])
    g_unknown = float(gain(unknown, s0, e0)[0]) if unknown.sum() else float("nan")
    rng = rng_for(f"E3|{train.name}|{test.name}")
    f = rng.integers(0, pa.lengths, size=(n_perm, pa.n_lines))
    l_ = rng.integers(0, pa.lengths - 1, size=(n_perm, pa.n_lines))
    l_ = l_ + (l_ >= f)
    null = gain(known, pa.starts + f, pa.starts + l_)
    return {"train": train.name, "test": test.name, "G_known_tokens": g_known, "G_unknown_tokens": g_unknown,
            "share_unknown": float(unknown.sum() / (known.sum() + unknown.sum())),
            "p_known": float((1 + np.sum(null >= g_known)) / (1 + n_perm)), "null_mean_known": float(null.mean())}


def main() -> None:
    """python -m analysis.exploratory  (after the TEST stage; writes results/exploratory/exploratory.json)"""
    from analysis.controls import CONTROL_FILES, control_split, load_control, vms
    from analysis.paths import RESULTS, verify_hashes, write_json
    verify_hashes()
    if not (RESULTS / "test" / "decisions.json").exists():
        raise RuntimeError("exploratory analyses are defined as post-TEST; run the TEST stage first")
    train, test = vms("train"), vms("test")
    out = {"note": "exploratory, run after the pre-registered TEST stage; cannot change any decision",
           "E1_banana_seed_sweep": {h: banana_seed_sweep(test, h) for h in ("H1a", "H1b", "H1c")},
           "E2_s_prefix_without_sh": {"TRAIN": s_prefix_without_sh(train, h5.interior_vocabulary(train)),
                                      "TEST": s_prefix_without_sh(test, h5.interior_vocabulary(train))},
           "E3_h8_known_vs_unknown": {"VMS": h8_in_vocabulary(train, test)}}
    for code in CONTROL_FILES:
        full = load_control(code)
        out["E3_h8_known_vs_unknown"][code] = h8_in_vocabulary(control_split(full, "train"), control_split(full, "test"))
    write_json(out, RESULTS / "exploratory" / "exploratory.json")
    print("written results/exploratory/exploratory.json")


if __name__ == "__main__":
    main()
