"""Part B pipeline (R11 §3): K selection, the six variants, TEST metrics with page bootstrap, class stability, controls.

Bootstrap / cross-validation unit: page; for corpora whose TEST part has fewer than 20 documents (single-document
controls) the unit is the paragraph (deviation D1 of R10_AI_DECIPHERMENT.md).
"""
from __future__ import annotations

import itertools
from collections import Counter

import numpy as np
from sklearn.metrics import adjusted_rand_score

from analysis.corpus import UNK, Corpus
from analysis.stats import holm, rng_for
from controls import corpora_s7 as CS
from methods import hmm_structure as H

K_GRID = (2, 4, 8, 12, 16)
K_TIE = 0.005
N_RESTARTS = 5
N_RESTARTS_KSEL = 2
N_RESTARTS_HALF = 3
N_BOOT = 1000
N_CONTROL_SEEDS = 10
MAX_CONTROL_HITS = 1
DELTAS = {"class": ("M0", "B1"), "pos": ("B0", "B1"), "dep": ("B1ind", "B1"), "sec": ("B1", "B2s"),
          "hand": ("B1", "B2h")}
MIN_UNITS_FOR_PAGES = 20


def bootstrap_unit(test: Corpus) -> str:
    return "page" if len(test.docs()) >= MIN_UNITS_FOR_PAGES else "paragraph"


def seqs(corpus: Corpus, unit: str) -> dict[str, H.SeqData]:
    return {"plain": H.corpus_to_seqs(corpus, unit=unit),
            "sec": H.corpus_to_seqs(corpus, CS.section_group, CS.SECTION_GROUPS, unit=unit),
            "hand": H.corpus_to_seqs(corpus, CS.hand_group, CS.HAND_GROUPS, unit=unit)}


def seq_for(variant: str, s: dict[str, H.SeqData]) -> H.SeqData:
    return s["sec"] if variant == "B2s" else s["hand"] if variant == "B2h" else s["plain"]


def rngs(label: str, n: int) -> list[np.random.Generator]:
    return [rng_for(f"{label}|{i + 1}") for i in range(n)]


# ------------------------------------------------------------------------------------------------------------------
def split_halves(corpus: Corpus, unit: str) -> tuple[Corpus, Corpus]:
    keys = []
    for ln in corpus.lines:
        k = ln.doc if unit == "page" else (ln.doc, ln.para_id)
        if not keys or keys[-1] != k:
            if k not in keys:
                keys.append(k)
    idx = {k: i for i, k in enumerate(keys)}

    def part(par):
        return Corpus(f"{corpus.name}:half{par}", [ln for ln in corpus.lines
                                                   if idx[ln.doc if unit == "page" else (ln.doc, ln.para_id)] % 2 == par])
    return part(0), part(1)


def select_k(train: Corpus, unit: str, seed_key: str) -> dict:
    a, b = split_halves(train, unit)
    rows = {}
    for K in K_GRID:
        vals = []
        for f, (tr, ho) in enumerate(((a, b), (b, a))):
            st = H.corpus_to_seqs(tr, unit=unit)
            sh = H.corpus_to_seqs(ho, unit=unit)
            vocab = H.Vocab(st.words)
            m, _ = H.fit_best("B1", K, st, vocab, rngs(f"R11|B|{seed_key}|Ksel|{K}|{f}", N_RESTARTS_KSEL))
            vals.append(H.bits_per_token(float(m.seq_loglik(sh).sum()), sh.n_obs()))
        rows[K] = float(np.mean(vals))
    best = min(rows, key=lambda k: rows[k])
    chosen = min(k for k in K_GRID if rows[k] <= rows[best] + K_TIE)
    return {"cv_bits": {str(k): v for k, v in rows.items()}, "K": chosen}


def fit_all(train: Corpus, unit: str, K: int, seed_key: str, n_restarts: int = N_RESTARTS) -> dict:
    s = seqs(train, unit)
    vocab = H.Vocab(s["plain"].words)
    models, runs = {}, {}
    m0, r0 = H.fit_best("M0", 1, s["plain"], vocab, rngs(f"R11|B|{seed_key}|M0", 1))
    models["M0"], runs["M0"] = m0, r0
    b1_all, r1 = [], []
    for i, g in enumerate(rngs(f"R11|B|{seed_key}|B1", n_restarts)):
        m = H.ClassHMM("B1", K, vocab)
        obj = m.fit(s["plain"], m.init_random(s["plain"], g))
        b1_all.append(m)
        r1.append({"init": f"random{i}", "objective": obj, "n_iter": m.n_iter})
    b1 = max(b1_all, key=lambda m: m.trace[-1])
    models["B1"], runs["B1"] = b1, r1
    for v in ("B0", "B1ind", "B2s", "B2h"):
        sq = seq_for(v, s)
        m, r = H.fit_best(v, K, sq, vocab, rngs(f"R11|B|{seed_key}|{v}", n_restarts), [H.init_from_b1(v, b1, sq)])
        models[v], runs[v] = m, r
    return {"models": models, "runs": runs, "vocab": vocab, "seqs": s, "b1_all": b1_all}


def test_loglik(models: dict, test: Corpus, unit: str) -> dict:
    s = seqs(test, unit)
    out = {}
    for v, m in models.items():
        sq = seq_for(v, s)
        out[v] = m.seq_loglik(sq)
    base = s["plain"]
    nobs = np.array([sum(1 for w in base.words[a:b] if w != UNK) for a, b in zip(base.seq_start, base.seq_end)])
    return {"ll": out, "n_obs": nobs, "units": base.seq_unit}


def bits_from(ll: np.ndarray, n: np.ndarray) -> float:
    return H.bits_per_token(float(ll.sum()), int(n.sum()))


def deltas_with_bootstrap(tl: dict, label: str, which=tuple(DELTAS)) -> dict:
    units = tl["units"]
    uniq = np.unique(units)
    members = {u: np.flatnonzero(units == u) for u in uniq}
    rng = rng_for(label)
    picks = [np.concatenate([members[u] for u in rng.choice(uniq, size=len(uniq), replace=True)])
             for _ in range(N_BOOT)]
    bits = {v: bits_from(ll, tl["n_obs"]) for v, ll in tl["ll"].items()}
    out = {}
    for name in which:
        a, b = DELTAS[name]
        if a not in tl["ll"] or b not in tl["ll"]:
            continue
        d = bits[a] - bits[b]
        boot = np.array([bits_from(tl["ll"][a][ix], tl["n_obs"][ix]) - bits_from(tl["ll"][b][ix], tl["n_obs"][ix])
                         for ix in picks])
        lo, hi = np.quantile(boot, [0.025, 0.975])
        p = (1 + int(np.sum(boot <= 0))) / (1 + N_BOOT)
        out[name] = {"delta": float(d), "ci": [float(lo), float(hi)], "p": float(p), "lower_gt0": bool(lo > 0)}
    return {"bits": bits, "deltas": out}


# ------------------------------------------------------------------------------------------------------------------
def ari(c1: dict[str, int], c2: dict[str, int]) -> tuple[float, int]:
    common = sorted(set(c1) & set(c2))
    if len(common) < 10:
        raise ValueError(f"only {len(common)} common types for ARI")
    return float(adjusted_rand_score([c1[w] for w in common], [c2[w] for w in common])), len(common)


def stability(train: Corpus, unit: str, K: int, seed_key: str, best_b1: H.ClassHMM,
              b1_all: list[H.ClassHMM]) -> dict:
    s = H.corpus_to_seqs(train, unit=unit)
    cls = [m.type_classes(s) for m in b1_all]
    pair = [ari(a, b)[0] for a, b in itertools.combinations(cls, 2)]
    halves = split_halves(train, unit)
    hc = []
    for i, h in enumerate(halves):
        sh = H.corpus_to_seqs(h, unit=unit)
        m, _ = H.fit_best("B1", K, sh, H.Vocab(sh.words), rngs(f"R11|B|{seed_key}|half{i}", N_RESTARTS_HALF))
        hc.append(m.type_classes(sh))
    a_half, n_half = ari(hc[0], hc[1])
    return {"ARI_seed_median": float(np.median(pair)), "ARI_seed_pairs": pair, "ARI_half": a_half,
            "n_types_half": n_half, "classes_best": best_b1.type_classes(s)}


def describe_classes(model: H.ClassHMM, train: Corpus, unit: str) -> list[dict]:
    s = H.corpus_to_seqs(train, unit=unit)
    gamma = model.posteriors(s)
    type_ids = model.vocab.type_ids(s.words)
    obs = type_ids >= 0
    out = []
    pos_mass = np.zeros((model.K, 4))
    for p in range(4):
        sel = obs & (s.pos == p)
        pos_mass[:, p] = gamma[sel].sum(axis=0)
    tot_pos = pos_mass.sum(axis=0)
    inv = {i: w for w, i in model.vocab.types.items()}
    tw = np.zeros((len(model.vocab.types), model.K))
    np.add.at(tw, type_ids[obs], gamma[obs])
    v = model.vocab
    chars_inv = {i: c for c, i in v.chars.items()}

    def cell_name(cell):
        a, b = divmod(int(cell), v.n_out)
        left = "^" if a == 0 else ("?" if a == v.n_in - 1 else chars_inv[a - 1])
        right = "$" if b == v.n_out - 1 else ("?" if b == v.oov else chars_inv[b])
        return left + right
    for z in range(model.K):
        share = pos_mass[z] / pos_mass[z].sum()
        enrich = (pos_mass[z] / pos_mass[z].sum()) / (tot_pos / tot_pos.sum())
        top = np.argsort(-tw[:, z])[:10]
        lb = model.params.logB[z]
        cells = np.argsort(-lb)[:8]
        out.append({"class": z, "mass": float(pos_mass[z].sum()),
                    "position_share": {n: float(share[i]) for i, n in enumerate(H.POS_NAMES)},
                    "position_enrichment": {n: float(enrich[i]) for i, n in enumerate(H.POS_NAMES)},
                    "top_types": [[inv[int(t)], float(tw[t, z])] for t in top],
                    "top_char_bigrams": [cell_name(c) for c in cells]})
    return out


# ------------------------------------------------------------------------------------------------------------------
def evaluate_corpus(name: str, train: Corpus, test: Corpus, seed_key: str, holm_family: bool) -> dict:
    unit = bootstrap_unit(test)
    ks = select_k(train, unit, seed_key)
    K = ks["K"]
    fit = fit_all(train, unit, K, seed_key)
    tl = test_loglik(fit["models"], test, unit)
    res = deltas_with_bootstrap(tl, f"R11|B|boot|{seed_key}")
    if holm_family:
        adj = holm({k: v["p"] for k, v in res["deltas"].items()})
        for k, v in res["deltas"].items():
            v["p_holm"] = adj[k]
    stab = stability(train, unit, K, seed_key, fit["models"]["B1"], fit["b1_all"])
    return {"corpus": name, "unit": unit, "n_train": train.n_tokens(), "n_test": test.n_tokens(),
            "K_selection": ks, "K": K, "bits": res["bits"], "deltas": res["deltas"],
            "fits": {v: r for v, r in fit["runs"].items()},
            "stability": {k: v for k, v in stab.items() if k != "classes_best"},
            "_classes_best": stab["classes_best"], "_models": fit["models"]}


def null_shuf(train: Corpus, test: Corpus, unit: str, K: int, s: int) -> dict:
    tr = CS.shuffle_lines(train, f"R11|B|NS|train|{s}")
    te = CS.shuffle_lines(test, f"R11|B|NS|test|{s}")
    st = H.corpus_to_seqs(tr, unit=unit)
    vocab = H.Vocab(st.words)
    b1, _ = H.fit_best("B1", K, st, vocab, [rng_for(f"R11|B|NS|B1|{s}")])
    models = {"B1": b1}
    for v in ("B0", "B1ind"):
        models[v], _ = H.fit_best(v, K, st, vocab, [rng_for(f"R11|B|NS|{v}|{s}")], [H.init_from_b1(v, b1, st)])
    tl = test_loglik(models, te, unit)
    return deltas_with_bootstrap(tl, f"R11|B|NS|boot|{s}", which=("pos", "dep"))


def label_perm(train: Corpus, test: Corpus, unit: str, K: int, b1: H.ClassHMM, field: str, s: int) -> dict:
    tr = CS.permute_page_labels(train, field, f"R11|B|LP|{field}|train|{s}")
    te = CS.permute_page_labels(test, field, f"R11|B|LP|{field}|test|{s}")
    v = "B2s" if field == "section" else "B2h"
    s_tr = seqs(tr, unit)
    sq = seq_for(v, s_tr)
    m, _ = H.fit_best(v, K, sq, b1.vocab, [rng_for(f"R11|B|LP|{field}|{v}|{s}")], [H.init_from_b1(v, b1, sq)])
    tl = test_loglik({"B1": b1, v: m}, te, unit)
    return deltas_with_bootstrap(tl, f"R11|B|LP|{field}|boot|{s}", which=("sec",) if v == "B2s" else ("hand",))


def banana_class(K: int, unit: str, s: int) -> dict:
    tr = CS.banana_v("train", 100 + s)
    te = CS.banana_v("test", 100 + s)
    st = H.corpus_to_seqs(tr, unit=unit)
    vocab = H.Vocab(st.words)
    m0, _ = H.fit_best("M0", 1, st, vocab, [rng_for(f"R11|B|BAN|M0|{s}")])
    b1, _ = H.fit_best("B1", K, st, vocab, [rng_for(f"R11|B|BAN|B1|{s}")])
    tl = test_loglik({"M0": m0, "B1": b1}, te, unit)
    return deltas_with_bootstrap(tl, f"R11|B|BAN|boot|{s}", which=("class",))


def decide(vms_zl: dict, vms_it: dict, controls_vms: dict, ari_translit: float, banana_ref: dict) -> dict:
    out = {}
    for name in DELTAS:
        dz = vms_zl["deltas"][name]
        di = vms_it["deltas"][name]
        ctrl_key = {"pos": "NULL-SHUF-10", "dep": "NULL-SHUF-10", "sec": "LABEL-PERM-10-section",
                    "hand": "LABEL-PERM-10-hand", "class": "BANANA-10"}[name]
        hits = controls_vms[ctrl_key][name]
        ctrl_ok = hits <= MAX_CONTROL_HITS
        detected = bool(dz["p_holm"] < 0.05 and dz["lower_gt0"] and di["lower_gt0"] and ctrl_ok)
        out[name] = {"ZL3b_p_holm": dz["p_holm"], "ZL3b_lower_gt0": dz["lower_gt0"], "IT2a_lower_gt0": di["lower_gt0"],
                     "control": ctrl_key, "control_hits": hits, "control_passes": ctrl_ok, "detected": detected}
    st = vms_zl["stability"]
    stable = bool(st["ARI_seed_median"] >= 0.5 and st["ARI_half"] >= 0.4 and ari_translit >= 0.4
                  and st["ARI_seed_median"] - banana_ref["ARI_seed_median"] >= 0.2
                  and st["ARI_half"] - banana_ref["ARI_half"] >= 0.2
                  and ari_translit - banana_ref["ARI_translit"] >= 0.2)
    roles = bool(stable and out["class"]["detected"] and out["pos"]["detected"])
    return {"deltas": out, "classes_stable": stable, "positional_roles_reportable": roles,
            "ARI": {"seed": st["ARI_seed_median"], "half": st["ARI_half"], "translit": ari_translit},
            "ARI_banana": banana_ref}


def corpus_parts(name: str) -> tuple[Corpus, Corpus]:
    if name == "VMS-ZL3b":
        return CS.vms_part("train", "ZL3b"), CS.vms_part("test", "ZL3b")
    if name == "VMS-IT2a":
        return CS.vms_part("train", "IT2a"), CS.vms_part("test", "IT2a")
    if name == "BANANA-V2":
        return CS.banana_v("train", 2), CS.banana_v("test", 2)
    return CS.control_part(name, "train"), CS.control_part(name, "test")


def seed_key(name: str) -> str:
    """MONO-LAT reuses LAT-R's seeds (invariance test)."""
    return "LAT-R" if name == "MONO-LAT" else name


def type_freq(corpus: Corpus) -> Counter:
    return Counter(corpus.tokens())
