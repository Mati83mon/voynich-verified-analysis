"""Series 10 (registration R14, R14_SERIES10.md): DIPL-15 — generator of a 15th-century diplomatic cipher after the key card
"Cum Nicodemo Tranchedino de Pontremulo" (ONB Cod. 2398, scan 17; structure in data/key_card/tranchedino_nicodemo.json).

Layers (R14 §2.2): A homophonic alphabet, B doubled letters, C nulls, D syllables qu+V / frequent words / `&` / `9`,
E vowel+consonant pairs, F nomenclator. One cipher token = one plaintext word. Cipher signs are written in units of the
VMS script (R14 §2.3): EVA units U2 with frequency >= 0.1% in VMS TRAIN.
"""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from analysis.corpus import Corpus
from analysis.paths import DATA, require
from analysis.stats import rng_for
from calibration import verbose_ciphers as VC
from controls import languages as L
from methods.generators import Context, eva_units

CARD_FILE = DATA / "key_card" / "tranchedino_nicodemo.json"
LANGS = ("LAT", "ITA")
HOMOPHONES = ((2, 1), (3, 2), (4, 2))
NULL_SHARE = (0.05, 0.20)
NOMENCLATOR = (64, 256)
P_CODE = (0.5, 1.0)
P_VC = 0.5
CATEGORY_SIZE = 5
UNIT_MIN_SHARE = 0.001
QU_SYLLABLES = ("qua", "que", "qui", "quo")
CON_PREFIXES = ("con", "com")
LAT_D_WORDS = 11


@dataclass(frozen=True)
class Variant:
    hv: int
    hc: int
    q: float
    n_nom: int
    p_code: float
    random_codes: bool = False          # DIPL-15-R (R14 §2.3)

    @property
    def vid(self) -> str:
        return (f"H{self.hv}{self.hc}-q{self.q:g}-N{self.n_nom}-p{self.p_code:g}" + ("-R" if self.random_codes else ""))


def grid() -> list[Variant]:
    return [Variant(hv, hc, q, n, p) for hv, hc in HOMOPHONES for q in NULL_SHARE for n in NOMENCLATOR for p in P_CODE]


def parse_vid(vid: str) -> Variant:
    parts = vid.split("-")
    rnd = parts[-1] == "R"
    h, q, n, p = parts[:4]
    return Variant(int(h[1]), int(h[2]), float(q[1:]), int(n[1:]), float(p[1:]), rnd)


@lru_cache(maxsize=None)
def card() -> dict:
    return json.loads(require(CARD_FILE).read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------------------
# plaintext (R14 §2.1)
# ------------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=None)
def plaintext(lang: str) -> tuple[str, ...]:
    if lang == "LAT":
        from methods import lm_audit as A
        words = A.model_words("LAT-D")
    elif lang == "ITA":
        words = L.lm_corpus("ITA")
    else:
        raise KeyError(lang)
    out = tuple(w.replace("v", "u") for w in VC.word_tokens(lang, words))
    alpha = set(card()["layer_A_alphabet"]["letters"])
    bad = {c for w in out for c in w if c not in alpha}
    if bad:
        raise ValueError(f"{lang}: letters outside the card alphabet {sorted(bad)}")
    return out


@lru_cache(maxsize=None)
def word_counts(lang: str) -> Counter:
    return Counter(plaintext(lang))


@lru_cache(maxsize=None)
def amp_words(lang: str) -> frozenset:
    return frozenset({"et"} if lang == "LAT" else {"e", "et"})


@lru_cache(maxsize=None)
def d_words(lang: str) -> tuple[str, ...]:
    """Layer D frequent words: ITA from the card; LAT the 11 most frequent words of length 2-6 (no `et`, no con-/com-)."""
    if lang == "ITA":
        return tuple(card()["layer_D_syllables_words"]["words"])
    cand = [w for w, _ in sorted(word_counts(lang).items(), key=lambda kv: (-kv[1], kv[0]))
            if 2 <= len(w) <= 6 and w not in amp_words(lang) and not w.startswith(CON_PREFIXES)]
    return tuple(cand[:LAT_D_WORDS])


@lru_cache(maxsize=None)
def nomenclator_words(lang: str, n_nom: int) -> tuple[str, ...]:
    """Layer F stand-in names: the n_nom most frequent word types of length >= 4 outside layer D and `&`."""
    excl = set(d_words(lang)) | set(amp_words(lang))
    cand = [w for w, _ in sorted(word_counts(lang).items(), key=lambda kv: (-kv[1], kv[0]))
            if len(w) >= 4 and w not in excl]
    if len(cand) < n_nom:
        raise ValueError(f"{lang}: only {len(cand)} nomenclator candidates")
    return tuple(cand[:n_nom])


# ------------------------------------------------------------------------------------------------------------------
# key (R14 §2.3)
# ------------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=None)
def units_vms() -> tuple[str, ...]:
    """A_U: EVA units U2 with frequency >= 0.1% in VMS TRAIN, by decreasing frequency."""
    from controls import corpora_s7 as CS
    c = Counter(u for t in CS.vms_part("train").tokens() for u in eva_units(t))
    tot = sum(c.values())
    return tuple(u for u, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])) if n / tot >= UNIT_MIN_SHARE)


@dataclass
class Key:
    alpha: dict[str, list[str]]          # letter -> homophone codes (unit strings)
    amp: list[str]                       # `&` homophones
    con: list[str]                       # `9` homophones
    doubles: dict[str, str]              # "bb" -> code
    nulls: list[str]
    qu: dict[str, str]                   # "qua" -> code
    words: dict[str, str]                # layer D word -> code
    vc: dict[str, str]                   # "ab" -> code
    nom: dict[str, str]                  # nomenclator word -> code
    vc_base: dict[str, str]              # consonant -> base unit (empty for DIPL-15-R)
    vc_mark: dict[str, str]              # vowel -> mark unit
    nom_shared: dict[int, tuple[str, str]]   # category -> (shared element, "prefix"|"suffix")


def _letter_counts(lang: str) -> Counter:
    c = Counter()
    for w, n in word_counts(lang).items():
        for ch in w:
            c[ch] += n
    return c


def _sign_table(lang: str, v: Variant) -> list[tuple[str, tuple, float]]:
    """Non-systematic signs (A, B, C, D, &, 9) with their approximate expected frequency (R14 §2.3)."""
    st = card()
    letters = st["layer_A_alphabet"]["letters"]
    vowels = set(st["layer_A_alphabet"]["vowels"])
    lc = _letter_counts(lang)
    wc = word_counts(lang)
    rows = []
    for a in letters:
        h = v.hv if a in vowels else v.hc
        for k in range(h):
            rows.append(("A", (a, k), lc[a] / h))
    amp_n = sum(wc[w] for w in amp_words(lang))
    con_n = sum(n for w, n in wc.items() if w.startswith(CON_PREFIXES))
    for k in range(v.hc):
        rows.append(("&", (k,), amp_n / v.hc))
        rows.append(("9", (k,), con_n / v.hc))
    for pair in st["layer_B_doubles"]["pairs"]:
        rows.append(("B", (pair,), float(sum(n * w.count(pair) for w, n in wc.items()))))
    n_letters = sum(lc.values())
    for k in range(st["layer_C_nulls"]["count"]):
        rows.append(("C", (k,), v.q * n_letters / st["layer_C_nulls"]["count"]))
    for syl in QU_SYLLABLES:
        rows.append(("Dq", (syl,), float(sum(n * w.count(syl) for w, n in wc.items()))))
    for w in d_words(lang):
        rows.append(("Dw", (w,), float(wc[w])))
    return rows


def _distinct_strings(rng, units: tuple[str, ...], length: int, n: int, taken: set) -> list[str]:
    out = []
    while len(out) < n:
        s = "".join(units[int(i)] for i in rng.integers(0, len(units), size=length))
        if s not in taken:
            taken.add(s)
            out.append(s)
    return out


def build_key(lang: str, v: Variant, rng: np.random.Generator) -> Key:
    st = card()
    units = units_vms()
    rows = _sign_table(lang, v)
    order = sorted(range(len(rows)), key=lambda i: (-rows[i][2], i))
    single = [units[int(i)] for i in rng.permutation(len(units))]
    taken: set = set(single)
    n_two = max(0, len(rows) - len(units))
    two = _distinct_strings(rng, units, 2, n_two, taken)
    codes = {}
    for rank, i in enumerate(order):
        codes[i] = single[rank] if rank < len(units) else two[rank - len(units)]
    alpha: dict[str, list[str]] = {a: [] for a in st["layer_A_alphabet"]["letters"]}
    amp, con, doubles, nulls, qu, words = [], [], {}, [], {}, {}
    for i, (kind, key, _f) in enumerate(rows):
        c = codes[i]
        if kind == "A":
            alpha[key[0]].append(c)
        elif kind == "&":
            amp.append(c)
        elif kind == "9":
            con.append(c)
        elif kind == "B":
            doubles[key[0]] = c
        elif kind == "C":
            nulls.append(c)
        elif kind == "Dq":
            qu[key[0]] = c
        else:
            words[key[0]] = c
    cons = st["layer_E_vowel_consonant_pairs"]["consonants"]
    vows = st["layer_E_vowel_consonant_pairs"]["vowels"]
    vc, base, mark = {}, {}, {}
    if v.random_codes:
        for s, (vw, cs) in zip(_distinct_strings(rng, units, 2, len(cons) * len(vows), set()),
                               [(a, b) for b in cons for a in vows]):
            vc[vw + cs] = s
    else:
        bperm = rng.permutation(len(units))[:len(cons)]
        mperm = rng.permutation(len(units))[:len(vows)]
        base = {cs: units[int(bperm[j])] for j, cs in enumerate(cons)}
        mark = {vw: units[int(mperm[j])] for j, vw in enumerate(vows)}
        for cs in cons:
            for vw in vows:
                vc[vw + cs] = base[cs] + mark[vw]
    nom, shared = {}, {}
    names = nomenclator_words(lang, v.n_nom)
    for cat in range(0, len(names), CATEGORY_SIZE):
        members = names[cat:cat + CATEGORY_SIZE]
        length = int(rng.integers(1, 3))
        elem = "".join(units[int(i)] for i in rng.integers(0, len(units), size=length))
        pos = "prefix" if rng.random() < 0.5 else "suffix"
        dist = [units[int(i)] for i in rng.permutation(len(units))[:len(members)]]
        if v.random_codes:
            cat_codes = _distinct_strings(rng, units, length + 1, len(members), set())
        else:
            cat_codes = [elem + d if pos == "prefix" else d + elem for d in dist]
            shared[cat // CATEGORY_SIZE] = (elem, pos)
        for w, c in zip(members, cat_codes):
            nom[w] = c
    return Key(alpha, amp, con, doubles, nulls, qu, words, vc, nom, base, mark, shared)


# ------------------------------------------------------------------------------------------------------------------
# encipherment (R14 §2.2)
# ------------------------------------------------------------------------------------------------------------------
def encipher_word(w: str, key: Key, v: Variant, lang: str, rng: np.random.Generator) -> tuple[list[str], list[str]]:
    """Returns (codes of the real signs and nulls in order, layer label of each)."""
    real: list[tuple[str, str]] = []
    if w in key.words and rng.random() < v.p_code:
        real.append((key.words[w], "D"))
    elif w in amp_words(lang) and rng.random() < v.p_code:
        real.append((key.amp[int(rng.integers(len(key.amp)))], "D&"))
    elif w in key.nom and rng.random() < v.p_code:
        real.append((key.nom[w], "F"))
    else:
        i = 0
        vowels = set(card()["layer_A_alphabet"]["vowels"])
        while i < len(w):
            tri = w[i:i + 3]
            if tri in key.qu and rng.random() < v.p_code:
                real.append((key.qu[tri], "Dq"))
                i += 3
                continue
            if i == 0 and w.startswith(CON_PREFIXES) and rng.random() < v.p_code:
                real.append((key.con[int(rng.integers(len(key.con)))], "D9"))
                i += 3
                continue
            pair = w[i:i + 2]
            if len(pair) == 2 and pair in key.doubles:
                real.append((key.doubles[pair], "B"))
                i += 2
                continue
            if len(pair) == 2 and pair[0] in vowels and pair in key.vc and rng.random() < P_VC:
                real.append((key.vc[pair], "E"))
                i += 2
                continue
            hs = key.alpha[w[i]]
            real.append((hs[int(rng.integers(len(hs)))], "A"))
            i += 1
    codes, layers = [], []
    for c, lay in real:
        codes.append(c)
        layers.append(lay)
        if rng.random() < v.q:
            codes.append(key.nulls[int(rng.integers(len(key.nulls)))])
            layers.append("C")
    return codes, layers


def encipher(words, key: Key, v: Variant, lang: str, rng: np.random.Generator) -> tuple[list[str], Counter]:
    toks, used = [], Counter()
    for w in words:
        codes, layers = encipher_word(w, key, v, lang, rng)
        toks.append("".join(codes))
        used.update(layers)
    return toks, used


def sample_label(lang: str, v: Variant, r: int) -> str:
    return f"R14|G|{lang}|{v.vid}|{r}"


def generate(lang: str, v: Variant, r: int, ctx: Context, n: int | None = None) -> tuple[Corpus, dict]:
    """One DIPL-15 sample of n tokens (default: VMS TEST size) cut into VMS-TRAIN-sized lines/paragraphs (R14 §2.4)."""
    label = sample_label(lang, v, r)
    rng = rng_for(label)
    n = ctx.n_test if n is None else n
    words = plaintext(lang)
    if len(words) < n:
        raise ValueError(f"{lang}: {len(words)} < {n} words")
    s = int(rng.integers(0, len(words) - n + 1))
    key = build_key(lang, v, rng)
    toks, used = encipher(words[s:s + n], key, v, lang, rng)
    if any(not t for t in toks):
        raise ValueError("empty cipher token")
    c = ctx.finish(toks, rng, f"DIPL15:{lang}:{v.vid}:{r}", n)
    tot = sum(used.values())
    return c, {"label": label, "start": s, "n": n, "layer_share": {k: used[k] / tot for k in sorted(used)}}
