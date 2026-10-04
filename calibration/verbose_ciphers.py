"""Series 8 (R12 §3.2): verbose (Naibbe-family) calibration ciphers with token-level truth.

K4  Greshko's Naibbe, unchanged (third_party/naibbe); the truth of every token is the letter chunk of Naibbe's own
    respacing (its `pre_plaintext_file` output), so token i <-> chunk i.
K5  Naibbe family with random tables for any alphabet: 6 tables x n letters per role (U unigram, P prefix, S suffix),
    morphs drawn from the Naibbe glyph inventory and filled with random glyph strings; unigram with p = 17/36 (the last
    letter is always a unigram), table i.i.d. with weights 20/8/8/8/4/4, a bigram that equals a unigram morph is redrawn.

Alphabets (R12 §1): LAT, ITA, DEU -> Naibbe's `clean_line` (23 letters: a-z without j, k, w); HEB, ARA -> R11 alphabets.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from analysis.stats import rng_for
from controls import languages as L

NAI_ALPHA = list("abcdefghilmnopqrstuvxyz")
LATIN_SCRIPT = ("LAT", "ITA", "DEU")
TABLE_W = np.array([20, 8, 8, 8, 4, 4], dtype=float) / 52
P_UNIGRAM = 17 / 36
N_TABLES = 6
N_TRAIN = 19_136
N_TEST = 15_690
K4_LANGS = ("LAT", "ITA", "DEU")


def int_seed(label: str) -> int:
    return int(rng_for(label).integers(0, 2 ** 31 - 1))


@lru_cache(maxsize=None)
def naibbe_module():
    from tools.build_controls import load_naibbe_module
    return load_naibbe_module()


def alphabet(lang: str) -> list[str]:
    return NAI_ALPHA if lang in LATIN_SCRIPT else L.alphabet(lang)


def letters_of(lang: str, words) -> str:
    """Plaintext letters without spaces in the R12 alphabet of `lang`."""
    if lang in LATIN_SCRIPT:
        s = naibbe_module().clean_line(" ".join(words))
    else:
        s = "".join(words)
    alpha = set(alphabet(lang))
    bad = {c for c in s if c not in alpha}
    if bad:
        raise ValueError(f"letters outside the {lang} alphabet: {sorted(bad)[:10]}")
    return s


def word_tokens(lang: str, words) -> list[str]:
    """Plaintext words as tokens in the R12 alphabet (natural-text null N2)."""
    if lang in LATIN_SCRIPT:
        mod = naibbe_module()
        return [x for x in (mod.clean_line(w) for w in words) if x]
    return [w for w in words if w]


# ------------------------------------------------------------------------------------------------------------------
def k4_encrypt(letters: str, seed: int) -> tuple[list[str], list[str]]:
    """Naibbe (Greshko) on a letter string; returns (tokens, truth chunks)."""
    mod = naibbe_module()

    class _Capture:
        def __init__(self):
            self.parts = []

        def write(self, x):
            self.parts.append(x)

    cap = _Capture()
    random.seed(seed)
    toks = mod.encrypt_naibbe(letters, mod.naibbe_tables, mod.placeholder_to_glyph, use_78=False,
                              pre_plaintext_file=cap)
    chunks = "".join(cap.parts).split()
    if len(chunks) != len(toks) or "".join(chunks) != letters:
        raise RuntimeError("Naibbe respacing does not align with the ciphertext")
    return toks, chunks


def k4_split(token: str, chunk: str) -> list[tuple[str, str, str]]:
    """True (role, morph, letter) decomposition of a K4 token (used in tests and diagnostics)."""
    mod = naibbe_module()
    if len(chunk) == 1:
        return [("U", token, chunk)]
    pre = {gl for code, gl in mod.placeholder_to_glyph.items() if code.startswith("prefix_") and code.endswith("_" + chunk[0])}
    suf = {gl for code, gl in mod.placeholder_to_glyph.items() if code.startswith("suffix_") and code.endswith("_" + chunk[1])}
    for k in range(1, len(token)):
        if token[:k] in pre and token[k:] in suf:
            return [("P", token[:k], chunk[0]), ("S", token[k:], chunk[1])]
    raise RuntimeError(f"cannot split {token} as {chunk}")


def k5_tables(alpha: list[str], rng: np.random.Generator) -> dict[tuple[str, int, str], str]:
    g = naibbe_module().placeholder_to_glyph
    U0 = sorted({v for k, v in g.items() if k.startswith("unigram")})
    P0 = sorted({v for k, v in g.items() if k.startswith("prefix")})
    S0 = sorted({v for k, v in g.items() if k.startswith("suffix")})
    glyphs = sorted(set("".join(U0 + P0 + S0)))
    n = N_TABLES * len(alpha)

    def fill(pool, lo, hi):
        out = list(pool)
        rng.shuffle(out)
        out = out[:n]
        seen = set(out)
        while len(out) < n:
            x = "".join(rng.choice(glyphs, size=int(rng.integers(lo, hi + 1))))
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    P = fill(P0, 1, 3)
    S = fill(S0, 1, 4)
    combos = [p + s for p in P0 for s in S0]
    extra = list(rng.choice(combos, size=min(len(combos), 3 * n), replace=False))
    U = fill(list(dict.fromkeys(U0 + extra)), 2, 7)
    tab = {}
    for role, lst in (("U", U), ("P", P), ("S", S)):
        perm = list(lst)
        rng.shuffle(perm)
        for i, a in enumerate(alpha):
            for t in range(N_TABLES):
                tab[(role, t, a)] = perm[i * N_TABLES + t]
    return tab


def k5_encrypt(letters: str, tab: dict, rng: np.random.Generator) -> tuple[list[str], list[str]]:
    uni = {v for (r, _, _), v in tab.items() if r == "U"}
    toks, truth = [], []
    i = 0
    while i < len(letters):
        if i == len(letters) - 1 or rng.random() < P_UNIGRAM:
            t = int(rng.choice(N_TABLES, p=TABLE_W))
            toks.append(tab[("U", t, letters[i])])
            truth.append(letters[i])
            i += 1
        else:
            while True:
                t1, t2 = (int(x) for x in rng.choice(N_TABLES, size=2, p=TABLE_W))
                w = tab[("P", t1, letters[i])] + tab[("S", t2, letters[i + 1])]
                if w not in uni:
                    break
            toks.append(w)
            truth.append(letters[i:i + 2])
            i += 2
    return toks, truth


# ------------------------------------------------------------------------------------------------------------------
@dataclass
class VerboseInput:
    train: list[str]                       # cipher tokens
    test: list[str]
    truth_test: list[list[int]] | None     # letter ids (1..n) per TEST token
    truth_train: list[list[int]] | None = None


def letter_ids(lang: str, chunks: list[str]) -> list[list[int]]:
    idx = {c: i + 1 for i, c in enumerate(alphabet(lang))}
    return [[idx[c] for c in ch] for ch in chunks]


def calibration_input(kind: str, lang: str, s: int) -> VerboseInput:
    pt = L.calibration_plaintext(lang)
    parts = {}
    if kind == "K4":
        if lang not in K4_LANGS:
            raise ValueError(f"K4 (Naibbe) is not defined for {lang}")
        for part, words in (("train", pt.train), ("test", pt.test)):
            parts[part] = k4_encrypt(letters_of(lang, words), int_seed(f"R12|A|K4|{lang}|{s}|{part}"))
    elif kind == "K5":
        tab = k5_tables(alphabet(lang), rng_for(f"R12|A|K5|key|{lang}|{s}"))
        for part, words in (("train", pt.train), ("test", pt.test)):
            parts[part] = k5_encrypt(letters_of(lang, words), tab, rng_for(f"R12|A|K5|enc|{lang}|{s}|{part}"))
    else:
        raise ValueError(kind)
    (tr, ctr), (te, cte) = parts["train"], parts["test"]
    if len(tr) < N_TRAIN or len(te) < N_TEST:
        raise ValueError(f"{kind} {lang}: only {len(tr)} / {len(te)} cipher tokens")
    return VerboseInput(tr[:N_TRAIN], te[:N_TEST], letter_ids(lang, cte[:N_TEST]), letter_ids(lang, ctr[:N_TRAIN]))
