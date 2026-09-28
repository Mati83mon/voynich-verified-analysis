"""H10: F. Stalnecker's positional "grammar laws" GL13, GL32, GL54, GL57, GL85
(github.com/Frederick-Stalnecker/voynich-evidence, scripts/6_grammar_laws.py, HEAD 60536d3).

(a) calibration: his loader and ratio definitions, ported line by line, must reproduce his published ratios
    on the full ZL3b file (6.479 / 4.965 / 1.757 / 5.604 / 0.330).
(b) the same ratio definitions on our VMS TRAIN/TEST lines (opener = first line of a paragraph,
    continuation = any other line) with a within-line permutation p-value, which the original lacks.
(c) the same on the Naibbe controls.

Ratio = rate of the token class at the slot / rate of the class over all tokens (slot tokens included),
exactly as in the original.
"""
from __future__ import annotations

import re

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.paths import RAW, require
from analysis.stats import N_PERM_SECONDARY, perm_p, rng_for

PUBLISHED = {"GL13": 6.479, "GL32": 4.965, "GL54": 1.757, "GL57": 5.604, "GL85": 0.330}
THRESHOLDS = {"GL13": (">=", 5.0), "GL32": (">=", 3.5), "GL54": (">=", 1.4), "GL57": (">=", 4.0),
              "GL85": ("<=", 0.5)}

CLASSES = {
    "p-init": lambda t: t.startswith("p") and len(t) > 1,
    "CH-init": lambda t: t.startswith("ch") and len(t) > 2,
    "SH-init": lambda t: t.startswith("sh") and len(t) > 2,
    "AM-sfx": lambda t: t.endswith("am") and len(t) > 2,
}
# law -> (class, slot); slots: ('opener', 0), ('any', -1), ('cont', 1), ('cont', -1), ('cont', 0)
LAWS = {
    "GL13": ("p-init", "opener", 0),
    "GL32": ("AM-sfx", "any", -1),
    "GL54": ("SH-init", "cont", 1),
    "GL57": ("AM-sfx", "cont", -1),
    "GL85": ("CH-init", "cont", 0),
}


# ---------------------------------------------------------------------------------------------
# (a) verbatim port of the original loader (scripts/6_grammar_laws.py, load_corpus/get_tokens)
# ---------------------------------------------------------------------------------------------
_HEADER_RE = re.compile(r"^<f\w+>\s+<!\s+\$Q=([A-Za-z])")
_LINE_RE = re.compile(r"^<f\w+\.\w+,([^>]+)>\s*(.*)")
_SECT_MAP = {}
for _chars, _sect in [("ABCDEFG", "§H"), ("IJK", "§A"), ("M", "§B"), ("N", "§C"), ("O", "§P"), ("Q", "§Q"),
                      ("S", "§S"), ("T", "§T")]:
    for _c in _chars:
        _SECT_MAP[_c] = _sect


def _orig_tokens(content: str) -> list[str]:
    cleaned = re.sub(r"<[^>]+>", " ", content)
    cleaned = re.sub(r"[{}\[\]]", "", cleaned)
    parts = re.split(r"[.\s]+", cleaned)
    return [p.strip() for p in parts if p.strip() and re.match(r"^[a-zA-Z]+$", p.strip())]


def load_original(name: str = "ZL3b-n.txt") -> list[dict]:
    lines, sect = [], None
    with open(require(RAW / name), encoding="utf-8", errors="strict") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            hm = _HEADER_RE.match(raw)
            if hm:
                sect = _SECT_MAP.get(hm.group(1).upper())
                continue
            lm = _LINE_RE.match(raw)
            if not lm or not sect:
                continue
            code, content = lm.group(1), lm.group(2)
            toks = _orig_tokens(content)
            if not toks:
                continue
            lt = "opener" if code[0] in "@*" else "cont" if code[0] in "+=" else None
            if lt is None:
                continue
            lines.append({"line_type": lt, "tokens": toks})
    return lines


def ratio_original(lines: list[dict], law: str) -> dict:
    cls, lt, slot = LAWS[law]
    f = CLASSES[cls]
    tot = sum(len(ln["tokens"]) for ln in lines)
    k_all = sum(1 for ln in lines for t in ln["tokens"] if f(t))
    n_slot = k_slot = 0
    for ln in lines:
        toks = ln["tokens"]
        if lt != "any" and ln["line_type"] != lt:
            continue
        if slot == 1 and len(toks) < 2:
            continue
        n_slot += 1
        k_slot += f(toks[slot])
    base = k_all / tot
    rate = k_slot / n_slot
    return {"law": law, "ratio": round(rate / base, 3), "n_slot": n_slot, "k_slot": k_slot, "base_rate": base}


def calibration() -> dict:
    lines = load_original()
    out = {}
    for law in LAWS:
        r = ratio_original(lines, law)
        r["published"] = PUBLISHED[law]
        r["matches_published"] = abs(r["ratio"] - PUBLISHED[law]) <= 0.001
        out[law] = r
    out["n_lines"] = len(lines)
    return out


# ---------------------------------------------------------------------------------------------
# (b)/(c) same ratios on our corpora with a within-line permutation null
# ---------------------------------------------------------------------------------------------
def _arrays(corpus: Corpus, f):
    toks, starts, lengths, opener = [], [], [], []
    for ln in corpus.lines:
        if not ln.tokens:
            continue
        starts.append(len(toks))
        lengths.append(len(ln.tokens))
        opener.append(ln.para_start)
        toks.extend(ln.tokens)
    x = np.array([1.0 if (t != UNK and f(t)) else 0.0 for t in toks])
    valid = np.array([0.0 if t == UNK else 1.0 for t in toks])
    return x, valid, np.array(starts), np.array(lengths), np.array(opener)


def _permuted_slots(lengths: np.ndarray, rng: np.random.Generator, size: int):
    """Positions that land in slot 0, slot 1 and slot -1 under a uniform within-line permutation.
    Returns three (size, n_lines) arrays of relative indices (slot 1 = -1 when the line has 1 token)."""
    n = lengths
    s0 = rng.integers(0, n, size=(size, len(n)))
    # last slot: distinct from s0 when n >= 2
    sl = rng.integers(0, np.maximum(n - 1, 1), size=(size, len(n)))
    sl = np.where(n >= 2, sl + (sl >= s0), s0)
    # slot 1: distinct from s0 and, when n >= 3, from the last slot; for n == 2 slot 1 is the last slot
    a, b = np.minimum(s0, sl), np.maximum(s0, sl)
    r = rng.integers(0, np.maximum(n - 2, 1), size=(size, len(n)))
    r = r + (r >= a)
    r = r + (r >= b)
    s1 = np.where(n >= 3, r, np.where(n == 2, sl, -1))
    return s0, s1, sl


def ratio_with_null(corpus: Corpus, law: str, n_perm: int = N_PERM_SECONDARY) -> dict:
    cls, lt, slot = LAWS[law]
    x, valid, starts, lengths, opener = _arrays(corpus, CLASSES[cls])
    if lt == "opener":
        mask = opener.copy()
    elif lt == "cont":
        mask = ~opener
    else:
        mask = np.ones(len(starts), dtype=bool)
    if slot == 1:
        mask &= lengths >= 2
    base = x.sum() / valid.sum()

    def ratio(rel):  # rel: (B, n_lines) relative index of the slot token
        idx = starts[None, :] + np.maximum(rel, 0)
        k = (x[idx] * mask[None, :]).sum(1)
        n = (valid[idx] * mask[None, :]).sum(1)
        return (k / n) / base

    obs_rel = {0: np.zeros(len(starts), int), 1: np.where(lengths >= 2, 1, -1), -1: lengths - 1}[slot][None, :]
    obs = float(ratio(obs_rel)[0])
    rng = rng_for(f"H10|{law}|{corpus.name}")
    null = []
    done = 0
    while done < n_perm:
        b = min(1000, n_perm - done)
        s0, s1, sl = _permuted_slots(lengths, rng, b)
        null.append(ratio({0: s0, 1: s1, -1: sl}[slot]))
        done += b
    null = np.concatenate(null)
    op, thr = THRESHOLDS[law]
    alt = "greater" if op == ">=" else "less"
    meets = obs >= thr if op == ">=" else obs <= thr
    return {"law": law, "corpus": corpus.name, "ratio": obs, "threshold": f"{op} {thr}", "meets_threshold": bool(meets),
            "p": perm_p(obs, null, alt), "null_mean": float(np.nanmean(null)), "n_perm": n_perm,
            "n_slot_lines": int(mask.sum())}
