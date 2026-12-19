"""Series 16 (R20): generators of the historical writing mechanisms of the tournament.

Every generator maps a plaintext word stream (or nothing, for M6/M7) to VMS-like tokens written with the VMS glyph units
of the bifolium TRAIN split. Components estimated on VMS TRAIN (unit inventory, code shapes, line-edge rules, grille
cells, seed lines) live in `Ctx16`. A sample is cut into paragraphs and lines with the VMS TRAIN distributions and gets
pseudo-sections / pseudo-hands with the shares of the part it imitates. All randomness comes from the generator passed
in; there are no defaults that silently change a configuration.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from analysis import naibbe_l
from analysis import s13_codicology as K13
from analysis.controls import banana, reline, vms, vms_length_distributions
from analysis.corpus import UNK, Corpus, lines_from_token_lists
from analysis.paths import ROOT
from controls import corpora_s7 as CS
from controls import languages as L
from methods import generators as G
from methods.substitution_solver import pos_class

UNIT_RE = re.compile("cth|ckh|cph|cfh|ch|sh|.")
MIN_UNIT_SHARE = 0.001
MAX_SLOT_LEN = 15
POOL_TRIES = 50
SPLIT = ROOT / "data" / "split" / "bifolium_split.json"

FAMILIES = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "R1", "R2", "R3", "R4")
FAMILY_NAMES = {"M1": "SYL — kod sylabiczny", "M2": "ABBR — skróty pisarskie łaciny",
                "M3": "CODE — kod tachygraficzny / jednoczęściowy", "M4": "NUM — zapis liczbowy liter",
                "M5": "POLY — szyfr słowny z tablic", "M6": "GRILLE — tabela i kratka (bez treści)",
                "M7": "SELFCIT — samokopiowanie (bez treści)", "R1": "MONO — podstawienie jednoalfabetowe",
                "R2": "HOMO — podstawienie homofoniczne", "R3": "POS — klucze pozycyjne", "R4": "NAIBBE — szyfr rozwlekły"}
BASE_COMPLEXITY = {"M1": 3, "M2": 3, "M3": 3, "M4": 2, "M5": 3, "M6": 4, "M7": 4, "R1": 1, "R2": 2, "R3": 2, "R4": 1}
LATIN3 = ("LAT", "ITA", "DEU")
ALL5 = ("LAT", "ITA", "DEU", "HEB", "ARA")


def units(tok: str) -> list[str]:
    return UNIT_RE.findall(tok)


# ======================================================================================================================
# configurations
# ======================================================================================================================
@dataclass(frozen=True)
class Config:
    family: str
    lang: str | None
    params: tuple            # ((name, value), ...) in registered order
    cw: str | None           # "RAND" / "SLOT" / None
    L: int

    @property
    def label(self) -> str:
        p = ",".join(f"{k}={v}" for k, v in self.params) or "-"
        return f"{self.family}|{self.lang or '-'}|{p}|CW={self.cw or '-'}|L={self.L}"

    def p(self, name: str):
        for k, v in self.params:
            if k == name:
                return v
        raise KeyError(f"{self.label}: no parameter {name}")

    @property
    def complexity(self) -> int:
        return BASE_COMPLEXITY[self.family] + (1 if self.cw == "SLOT" else 0) + (3 if self.L else 0)


def grid() -> list[Config]:
    out: list[Config] = []
    LL = (0, 1)
    CWS = ("RAND", "SLOT")
    for lang in LATIN3:
        for b in ("WORD", "SYL"):
            for h in (1, 3):
                for cw in CWS:
                    for l in LL:
                        out.append(Config("M1", lang, (("B", b), ("h", h)), cw, l))
    for k in (2, 3):
        for pa in (0.5, 1.0):
            for cw in CWS:
                for l in LL:
                    out.append(Config("M2", "LAT", (("k", k), ("pa", pa)), cw, l))
    for lang in LATIN3:
        for a in (0, 1):
            for h in (1, 3):
                for cw in CWS:
                    for l in LL:
                        out.append(Config("M3", lang, (("a", a), ("h", h)), cw, l))
    for lang in ALL5:
        for n in ("ADD", "CIPH"):
            for w in ("LETTER", "WORD", "SUM"):
                for l in LL:
                    out.append(Config("M4", lang, (("N", n), ("W", w)), None, l))
    for lang in ALL5:
        for P in (1, 24):
            for h in (1, 4):
                for cw in CWS:
                    for l in LL:
                        out.append(Config("M5", lang, (("P", P), ("h", h)), cw, l))
    for R in (36, 120):
        for t in ("VMS", "RAND"):
            for ng in (1, 3):
                for l in LL:
                    out.append(Config("M6", None, (("R", R), ("T", t), ("ng", ng)), None, l))
    for p0, g in G.D6_GRID:
        for l in LL:
            out.append(Config("M7", None, (("p0", p0), ("g", g)), None, l))
    for fam in ("R1", "R2", "R3"):
        for lang in ALL5:
            for l in LL:
                out.append(Config(fam, lang, (), None, l))
    for lang in ("LAT", "ITA"):
        for l in LL:
            out.append(Config("R4", lang, (), None, l))
    labels = [c.label for c in out]
    if len(set(labels)) != len(labels):
        raise RuntimeError("duplicate configuration labels")
    return out


def by_label() -> dict[str, Config]:
    return {c.label: c for c in grid()}


# ======================================================================================================================
# context estimated on VMS TRAIN (bifolium split)
# ======================================================================================================================
class Ctx16:
    def __init__(self, translit: str = "ZL3b"):
        split = json.loads(SPLIT.read_text(encoding="utf-8"))
        full = vms("all", {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}[translit])
        self.train = K13.subcorpus(full, split["train"], f"VMS:{translit}:bifolium:train")
        self.test = K13.subcorpus(full, split["test"], f"VMS:{translit}:bifolium:test")
        self.n = {"train": self.train.n_tokens(), "test": self.test.n_tokens()}
        self.line_lengths, self.para_sizes = vms_length_distributions(self.train)
        self.shares = {part: {"section": CS.group_shares(c, CS.section_group, CS.SECTION_GROUPS),
                              "hand": CS.group_shares(c, CS.hand_group, CS.HAND_GROUPS)}
                       for part, c in (("train", self.train), ("test", self.test))}
        toks = [t for t in self.train.tokens() if t != UNK]
        uc = Counter(u for t in toks for u in units(t))
        tot = sum(uc.values())
        self.units = sorted((u for u, c in uc.items() if c / tot >= MIN_UNIT_SHARE), key=lambda u: (-uc[u], u))
        uset = set(self.units)
        self.unit_p = np.array([uc[u] for u in self.units], dtype=float)
        self.unit_p /= self.unit_p.sum()
        bc = Counter()
        for t in toks:
            us = units(t)
            for a, b in zip(us, us[1:]):
                if a in uset and b in uset:
                    bc[a + "\x00" + b] += 1
        self.sigma = list(self.units) + [k.replace("\x00", "") for k in sorted(bc, key=lambda k: (-bc[k], k))]
        if len(set(self.sigma)) != len(self.sigma):           # a bigram may spell a single unit (c+h = ch)
            seen, sig = set(), []
            for s in self.sigma:
                if s not in seen:
                    seen.add(s)
                    sig.append(s)
            self.sigma = sig
        self.clean_tokens = [t for t in toks if all(u in uset for u in units(t))]
        types = sorted(set(self.clean_tokens))
        self.type_lens = np.array([len(units(t)) for t in types])
        # SLOT chain: index 0..U-1 units, U = EOS; start row separate
        U = len(self.units)
        ui = {u: i for i, u in enumerate(self.units)}
        start = np.full(U, 0.5)
        trans = np.full((U, U + 1), 0.5)
        for t in types:
            us = [ui[u] for u in units(t)]
            start[us[0]] += 1
            for a, b in zip(us, us[1:]):
                trans[a, b] += 1
            trans[us[-1], U] += 1
        self.slot_start = start / start.sum()
        self.slot_trans = trans / trans.sum(axis=1, keepdims=True)
        self.edge_rules = naibbe_l.fit_edge_rules(self.train)
        # grille part distributions (token-weighted)
        parts = ([], [], [])
        for t in self.clean_tokens:
            us = units(t)
            a = len(us) // 3
            parts[0].append("".join(us[:a]))
            parts[1].append("".join(us[a:len(us) - a]))
            parts[2].append("".join(us[len(us) - a:]) if a else "")
        self.grille_parts = [list(p) for p in parts]
        self.grille_lens = [np.array([len(units(s)) for s in p]) for p in parts]
        # babble trigram model over units of TRAIN tokens (C2)
        tri: dict[tuple, Counter] = {}
        for t in self.clean_tokens:
            us = ["^", "^"] + units(t) + ["$"]
            for a, b, c in zip(us, us[1:], us[2:]):
                tri.setdefault((a, b), Counter())[c] += 1
        self.trigram = {k: (list(v), np.array(list(v.values()), dtype=float) / sum(v.values())) for k, v in tri.items()}
        self.seed_lines = G.seed_lines(self.train)
        self.max_units = max(len(units(t)) for t in self.clean_tokens)      # R20 D2: M7 length cap
        self._naibbe = None

    def naibbe(self):
        if self._naibbe is None:
            from tools.build_controls import load_naibbe_module
            self._naibbe = load_naibbe_module()
        return self._naibbe

    # ------------------------------------------------------------------------------------------------------------------
    def groups(self, c: Corpus, part: str) -> Corpus:
        c = CS.assign_pseudo_groups(c, self.shares[part]["section"], "section")
        return CS.assign_pseudo_groups(c, self.shares[part]["hand"], "hand")

    def finish(self, tokens: list[str], rng, name: str, part: str) -> Corpus:
        n = self.n[part]
        if len(tokens) < n:
            raise ValueError(f"{name}: only {len(tokens)} of {n} tokens generated")
        c = reline(tokens[:n], self.line_lengths, self.para_sizes, rng, name=name, doc_prefix="gen")
        return self.groups(c, part)

    def finish_lines(self, paragraphs: list[list[list[str]]], name: str, part: str) -> Corpus:
        n = self.n[part]
        out, got = [], 0
        for para in paragraphs:
            cur = []
            for line in para:
                if got >= n:
                    break
                take = line[: n - got]
                cur.append(take)
                got += len(take)
            if cur:
                out.append(cur)
            if got >= n:
                break
        if got < n:
            raise ValueError(f"{name}: only {got} of {n} tokens generated")
        return self.groups(lines_from_token_lists(name, out, doc="gen"), part)

    def line_layer(self, c: Corpus, rng) -> Corpus:
        new = []
        for ln in c.lines:
            t = list(ln.tokens)
            if t:
                t[0] = naibbe_l._transform(t[0], self.edge_rules["P" if ln.para_start else "F"], "F", rng)
            if len(t) >= 2:
                t[-1] = naibbe_l._transform(t[-1], self.edge_rules["L"], "L", rng)
            new.append(tuple(t))
        return c.with_tokens(new, c.name)

    # ------------------------------------------------------------------------------------------------------------------
    def code_pool(self, k: int, mode: str, rng, exclude: set) -> list[str]:
        """k distinct codes (not in `exclude`), sorted by length in units (ties in random order)."""
        if mode not in ("RAND", "SLOT"):
            raise ValueError(mode)
        got: dict[str, int] = {}
        U = len(self.units)
        tries = 0
        batch = max(256, k)
        while len(got) < k:
            if tries > POOL_TRIES * k:
                raise RuntimeError(f"code pool: only {len(got)} of {k} distinct codes")
            if mode == "RAND":
                lens = self.type_lens[rng.integers(0, len(self.type_lens), size=batch)]
                flat = rng.choice(U, size=int(lens.sum()), p=self.unit_p)
                pos = 0
                for ln in lens:
                    s = "".join(self.units[j] for j in flat[pos:pos + ln])
                    pos += ln
                    tries += 1
                    if s not in exclude and s not in got:
                        got[s] = int(ln)
                        if len(got) == k:
                            break
            else:
                cs = np.cumsum(self.slot_start)
                ct = np.cumsum(self.slot_trans, axis=1)
                state = np.minimum(np.searchsorted(cs, rng.random(batch), side="right"), U - 1)
                seqs = [[int(x)] for x in state]
                alive = np.ones(batch, bool)
                for _step in range(MAX_SLOT_LEN):
                    u = rng.random(batch)
                    nxt = (u[:, None] > ct[state]).sum(axis=1)
                    nxt = np.minimum(nxt, U)
                    for b in np.where(alive)[0]:
                        if nxt[b] == U:
                            alive[b] = False
                        else:
                            seqs[b].append(int(nxt[b]))
                    state = np.where(nxt == U, 0, nxt)
                    if not alive.any():
                        break
                for b in range(batch):
                    tries += 1
                    if alive[b] or len(seqs[b]) > MAX_SLOT_LEN:      # no end state within the length limit
                        continue
                    s = "".join(self.units[j] for j in seqs[b])
                    if s not in exclude and s not in got:
                        got[s] = len(seqs[b])
                        if len(got) == k:
                            break
        codes = list(got)
        tie = rng.permutation(len(codes))
        order = sorted(range(len(codes)), key=lambda i: (got[codes[i]], tie[i]))
        return [codes[i] for i in order]

    def letter_key(self, alpha: list[str], rng) -> dict[str, str]:
        if len(alpha) > len(self.sigma):
            raise ValueError("alphabet larger than the string inventory")
        perm = rng.permutation(len(alpha))
        return {a: self.sigma[int(perm[i])] for i, a in enumerate(alpha)}


# ======================================================================================================================
# plaintext and its statistics
# ======================================================================================================================
@lru_cache(maxsize=None)
def source_words(lang: str, source: str) -> tuple[str, ...]:
    if source == "rep":
        return tuple(L.plaintext_stream(lang))
    if source == "held":
        if lang == "LAT":
            from methods import lm_audit as A
            return tuple(A.model_words("LAT-D"))
        return tuple(L.lm_corpus(lang))
    if source in ("s17rep", "s17tgt"):                     # series 17 (R21): multi-document pools
        from methods import s17_plaintext as P17
        return P17.pool_words(lang, source)
    raise ValueError(source)


def block(lang: str, source: str, n_words: int, rng) -> list[str]:
    if source in ("s17rep", "s17tgt"):
        from methods import s17_plaintext as P17
        return P17.block(lang, source, n_words, rng)
    w = source_words(lang, source)
    if len(w) < n_words:
        raise ValueError(f"plaintext {lang}/{source}: {len(w)} < {n_words} words")
    s = int(rng.integers(0, len(w) - n_words + 1))
    return list(w[s:])


def emit(words: list[str], fn, n: int, name: str) -> list[str]:
    out: list[str] = []
    for w in words:
        out.extend(fn(w))
        if len(out) >= n:
            return out
    raise ValueError(f"{name}: plaintext exhausted after {len(out)} of {n} tokens")


VOWELS = {"LAT": set("aeiouy"), "ITA": set("aeiou"), "DEU": set("aeiouy")}
STOPS = set("bcdfgkpt")


def syllables(word: str, lang: str) -> list[str]:
    v = VOWELS[lang]
    isv = [c in v and not (c == "u" and i > 0 and word[i - 1] == "q") for i, c in enumerate(word)]
    nuclei = []
    i = 0
    while i < len(word):
        if isv[i]:
            j = i
            while j + 1 < len(word) and isv[j + 1]:
                j += 1
            nuclei.append((i, j))
            i = j + 1
        else:
            i += 1
    if len(nuclei) <= 1:
        return [word]
    cuts = []
    for (a0, a1), (b0, b1) in zip(nuclei, nuclei[1:]):
        cons = word[a1 + 1:b0]
        cu = re.findall("qu|.", cons)                      # R20 D1: "qu" is one consonant
        if len(cu) <= 1:
            cuts.append(a1 + 1)
        elif cu[-2] in STOPS and cu[-1] in ("l", "r"):
            cuts.append(b0 - 2)
        else:
            cuts.append(b0 - len(cu[-1]))
    out, prev = [], 0
    for c in cuts:
        out.append(word[prev:c])
        prev = c
    out.append(word[prev:])
    return out


@lru_cache(maxsize=None)
def syllable_freq(lang: str, source: str) -> tuple:
    c = Counter(s for w in source_words(lang, source) for s in syllables(w, lang))
    return tuple(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


PREFIX = (("prae", "PRAE"), ("pre", "PRAE"), ("pro", "PRO"), ("per", "PER"), ("con", "CON"), ("com", "CON"))
SUFFIX = (("orum", "o", "RUM"), ("arum", "a", "RUM"), ("ibus", "i", "BUS"), ("tur", "", "TUR"), ("que", "", "QUE"),
          ("bus", "", "BUS"), ("us", "", "US"), ("um", "", "UM"), ("ur", "", "UR"), ("er", "", "ER"), ("re", "", "RE"),
          ("is", "", "IS"), ("nt", "", "NT"))
SIGNS = ("PRAE", "PRO", "PER", "CON", "RUM", "BUS", "TUR", "QUE", "US", "UM", "UR", "ER", "RE", "IS", "NT", "NAS", "SUSP")


def abbreviate(word: str, k: int) -> list[tuple[str, str]]:
    """Pieces ('L', letters) / ('S', sign) of a fully abbreviated word (length >= 4 only)."""
    if len(word) < 4:
        return [("L", word)]
    w, pre = word, None
    for p, s in sorted(PREFIX, key=lambda x: -len(x[0])):
        if w.startswith(p) and len(w) - len(p) >= 2:
            pre, w = s, w[len(p):]
            break
    suf, core = None, w
    for e, keep, s in sorted(SUFFIX, key=lambda x: -len(x[0])):
        if w.endswith(e) and len(w) - len(e) + len(keep) >= 1:
            suf, core = s, w[: len(w) - len(e)] + keep
            break
    if suf is None and w[-1] in "mn" and len(w) >= 2:
        suf, core = "NAS", w[:-1]
    susp = len(core) > k
    if susp:
        core = core[:k]
    out = ([("S", pre)] if pre else []) + [("L", core)] + ([("S", "SUSP")] if susp else []) + ([("S", suf)] if suf else [])
    return out


@lru_cache(maxsize=None)
def sign_rank(k: int, source: str) -> tuple:
    c = Counter(s for w in source_words("LAT", source) for kind, s in abbreviate(w, k) if kind == "S")
    for s in SIGNS:
        c.setdefault(s, 0)
    return tuple(sorted(SIGNS, key=lambda s: (-c[s], s)))


ENDINGS = {"LAT": ("ibus", "orum", "arum", "ntur", "tur", "mus", "que", "unt", "ant", "ent", "us", "um", "is", "es", "em",
                   "am", "ae", "as", "os", "at", "it", "et", "ur", "er", "re", "a", "e", "i", "o", "u"),
           "ITA": ("zione", "zioni", "mente", "ando", "endo", "are", "ere", "ire", "ato", "ata", "ati", "ate", "ito", "ita",
                   "ano", "ono", "o", "a", "i", "e"),
           "DEU": ("ungen", "schaft", "heit", "keit", "lich", "ung", "en", "er", "es", "em", "et", "st", "e", "n", "s", "t")}


def split_ending(word: str, lang: str) -> tuple[str, str]:
    for e in sorted(ENDINGS[lang], key=lambda x: (-len(x), x)):
        if word.endswith(e) and len(word) - len(e) >= 2:
            return word[: len(word) - len(e)], e
    return word, ""


@lru_cache(maxsize=None)
def code_items(lang: str, source: str, a: int) -> tuple:
    words = source_words(lang, source)
    if a == 0:
        c = Counter(words)
        return tuple(sorted(c, key=lambda x: (-c[x], x))), ()
    st, en = Counter(), Counter()
    for w in words:
        s, e = split_ending(w, lang)
        st[s] += 1
        if e:
            en[e] += 1
    return tuple(sorted(st, key=lambda x: (-st[x], x))), tuple(sorted(en, key=lambda x: (-en[x], x)))


HEB_VAL = dict(zip("אבגדהוזחטיכלמנסעפצקרשת", (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200,
                                                     300, 400)))
ARA_VAL = {"ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5, "و": 6, "ز": 7, "ح": 8, "ط": 9, "ي": 10, "ك": 20, "ل": 30, "م": 40,
           "ن": 50, "س": 60, "ع": 70, "ف": 80, "ص": 90, "ق": 100, "ر": 200, "ش": 300, "ت": 400, "ث": 500, "خ": 600,
           "ذ": 700, "ض": 800, "ظ": 900, "غ": 1000, "ء": 1, "أ": 1, "إ": 1, "آ": 1, "ؤ": 6, "ئ": 10, "ة": 5, "ى": 10}
N_RANKS = 5


def letter_value(ch: str, lang: str) -> int:
    if lang == "HEB":
        return HEB_VAL[ch]
    if lang == "ARA":
        if ch not in ARA_VAL:
            raise KeyError(f"no abjad value for {ch!r} (U+{ord(ch):04X})")
        return ARA_VAL[ch]
    return L.alphabet(lang).index(ch) + 1


def numeral(v: int, notation: str) -> list[str]:
    if not 0 < v < 10 ** N_RANKS:
        raise ValueError(f"value {v} outside the numeral range")
    out = []
    for r in range(N_RANKS - 1, -1, -1):
        d = (v // 10 ** r) % 10
        if d == 0:
            continue
        if notation == "ADD":
            q, s = divmod(d, 5)
            out += [f"FIVE{r}"] * q + [f"ONE{r}"] * s
        elif notation == "CIPH":
            out.append(f"D{r}_{d}")
        else:
            raise ValueError(notation)
    return out


NUM_SIGNS = {"ADD": [f"{k}{r}" for r in range(N_RANKS) for k in ("ONE", "FIVE")],
             "CIPH": [f"D{r}_{d}" for r in range(N_RANKS) for d in range(1, 10)]}


def homophone_alloc(alpha: list[str], freq: Counter, total: int) -> dict[str, int]:
    """Largest-remainder allocation, minimum one per letter (as calibration.ciphers.homophone_counts)."""
    if total < len(alpha):
        raise ValueError("fewer symbols than letters")
    tot = sum(freq.get(a, 0) for a in alpha)
    if tot <= 0:
        raise ValueError("no letter frequencies")
    extra = total - len(alpha)
    quota = {a: extra * freq.get(a, 0) / tot for a in alpha}
    base = {a: 1 + int(math.floor(quota[a])) for a in alpha}
    left = total - sum(base.values())
    for a in sorted(alpha, key=lambda a: (-(quota[a] - math.floor(quota[a])), a))[:left]:
        base[a] += 1
    if sum(base.values()) != total:
        raise RuntimeError("homophone allocation failed")
    return base


@lru_cache(maxsize=None)
def letter_freq(lang: str, source: str) -> tuple:
    c = Counter(ch for w in source_words(lang, source) for ch in w)
    return tuple(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


# ======================================================================================================================
# generators: token streams
# ======================================================================================================================
def stream(cfg: Config, ctx: Ctx16, n: int, source: str, rng) -> list[str]:
    f, lang = cfg.family, cfg.lang
    name = cfg.label
    if f in ("M6", "M7"):
        raise ValueError("M6/M7 produce lines, use lines()")
    if f == "R4":
        n_plain = int(math.ceil(n / 2.5))
        words_all = block(lang, source, n_plain, rng)
        from calibration import ciphers as KC
        seed = int(rng.integers(2 ** 31))
        while True:                                     # R21 D1: grow the word budget x1.25 when tokens run short
            toks = KC.encipher_k4(words_all[:n_plain], ctx.naibbe(), seed)
            if len(toks) >= n:
                return toks
            if n_plain >= len(words_all):
                raise ValueError(f"{name}: Naibbe gave {len(toks)} < {n} tokens from the whole plaintext")
            n_plain = min(len(words_all), int(math.ceil(n_plain * 1.25)))
    words = block(lang, source, n, rng)
    alpha = L.alphabet(lang)
    if f == "R1":
        key = ctx.letter_key(alpha, rng)
        return emit(words, lambda w: ["".join(key[c] for c in w)], n, name)
    if f == "R2":
        S = max(40, int(math.ceil(1.5 * len(alpha))))
        if S > len(ctx.sigma):
            raise ValueError("string inventory too small for HOMO")
        counts = homophone_alloc(alpha, Counter(dict(letter_freq(lang, source))), S)
        perm = rng.permutation(S)
        key, k = {}, 0
        for a in alpha:
            key[a] = [ctx.sigma[int(i)] for i in perm[k:k + counts[a]]]
            k += counts[a]
        return emit(words, lambda w: ["".join(key[c][int(rng.integers(len(key[c])))] for c in w)], n, name)
    if f == "R3":
        keys = {c: ctx.letter_key(alpha, rng) for c in ("I", "M", "F", "S")}
        return emit(words, lambda w: ["".join(keys[pos_class(i, len(w))][ch] for i, ch in enumerate(w))], n, name)
    if f == "M1":
        items = [s for s, _ in syllable_freq(lang, source)]
        h = cfg.p("h")
        pool = ctx.code_pool(len(items) * h, cfg.cw, rng, set())
        book = {s: pool[i * h:(i + 1) * h] for i, s in enumerate(items)}

        def enc(w):
            codes = [book[s][int(rng.integers(h))] for s in syllables(w, lang)]
            return ["".join(codes)] if cfg.p("B") == "WORD" else codes
        return emit(words, enc, n, name)
    if f == "M2":
        k, pa = cfg.p("k"), cfg.p("pa")
        key = ctx.letter_key(alpha, rng)
        pool = ctx.code_pool(len(SIGNS), cfg.cw, rng, set(key.values()))
        signs = dict(zip(sign_rank(k, source), pool))

        def enc(w):
            pieces = abbreviate(w, k) if (len(w) >= 4 and rng.random() < pa) else [("L", w)]
            return ["".join(("".join(key[c] for c in v)) if kind == "L" else signs[v] for kind, v in pieces)]
        return emit(words, enc, n, name)
    if f == "M3":
        a, h = cfg.p("a"), cfg.p("h")
        main, ends = code_items(lang, source, a)
        pool = ctx.code_pool(len(main) * h, cfg.cw, rng, set())
        book = {m: pool[i * h:(i + 1) * h] for i, m in enumerate(main)}
        ebook = dict(zip(ends, ctx.code_pool(len(ends), cfg.cw, rng, set(pool)))) if ends else {}

        def enc(w):
            if a == 0:
                return [book[w][int(rng.integers(h))]]
            s, e = split_ending(w, lang)
            return [book[s][int(rng.integers(h))] + (ebook[e] if e else "")]
        return emit(words, enc, n, name)
    if f == "M4":
        notation, mode = cfg.p("N"), cfg.p("W")
        signs = NUM_SIGNS[notation]
        if len(signs) > len(ctx.sigma):
            raise ValueError("string inventory too small for NUM")
        perm = rng.permutation(len(signs))
        smap = {s: ctx.sigma[int(perm[i])] for i, s in enumerate(signs)}

        def num(v):
            return "".join(smap[s] for s in numeral(v, notation))

        def enc(w):
            vals = [letter_value(c, lang) for c in w]
            if mode == "LETTER":
                return [num(v) for v in vals]
            if mode == "WORD":
                return ["".join(num(v) for v in vals)]
            return [num(sum(vals))]
        return emit(words, enc, n, name)
    if f == "M5":
        P, h = cfg.p("P"), cfg.p("h")
        lf = [a for a, _ in letter_freq(lang, source)] + [a for a in alpha if a not in dict(letter_freq(lang, source))]
        pool = ctx.code_pool(P * len(alpha) * h, cfg.cw, rng, set())
        idx = rng.permutation(len(pool))
        tables = []
        per = len(alpha) * h
        for t in range(P):
            chunk = sorted(idx[t * per:(t + 1) * per])          # pool is length-sorted, so sorted indices keep order
            codes = [pool[i] for i in chunk]
            tables.append({a: codes[j * h:(j + 1) * h] for j, a in enumerate(lf)})
        out: list[str] = []
        j = 0
        for w in words:
            for c in w:
                tab = tables[j % P]
                out.append(tab[c][int(rng.integers(h))])
                j += 1
            if len(out) >= n:
                return out
        raise ValueError(f"{name}: plaintext exhausted")
    raise ValueError(f)


def _paragraph_shapes(ctx: Ctx16, n: int, rng) -> list[list[int]]:
    lens, paras = np.array(ctx.line_lengths), np.array(ctx.para_sizes)
    out, got = [], 0
    while got < n:
        k = int(paras[rng.integers(len(paras))])
        p = []
        for _ in range(k):
            m = int(lens[rng.integers(len(lens))])
            p.append(m)
            got += m
        out.append(p)
    return out


def lines(cfg: Config, ctx: Ctx16, n: int, rng) -> list[list[list[str]]]:
    if cfg.family == "M6":
        R, T, ng = cfg.p("R"), cfg.p("T"), cfg.p("ng")
        cols = []
        for c in range(3):
            if T == "VMS":
                src = ctx.grille_parts[c]
                cols.append([src[int(i)] for i in rng.integers(0, len(src), size=R)])
            elif T == "RAND":
                ls = ctx.grille_lens[c][rng.integers(0, len(ctx.grille_lens[c]), size=R)]
                cols.append(["".join(ctx.units[j] for j in rng.choice(len(ctx.units), size=int(x), p=ctx.unit_p))
                             for x in ls])
            else:
                raise ValueError(T)
        grilles = [(0, int(rng.integers(R)), int(rng.integers(R))) for _ in range(ng)]
        out, li = [], 0
        for shape in _paragraph_shapes(ctx, n, rng):
            para = []
            for m in shape:
                o = grilles[li % ng]
                li += 1
                s = int(rng.integers(R))
                line, t = [], 0
                while len(line) < m:
                    tok = "".join(cols[c][(s + t + o[c]) % R] for c in range(3))
                    t += 1
                    if tok:
                        line.append(tok)
                para.append(line)
            out.append(para)
        return out
    if cfg.family == "M7":
        p0, g_line = cfg.p("p0"), cfg.p("g")
        history = [list(x) for x in ctx.seed_lines]
        out, got = [], 0
        for shape in _paragraph_shapes(ctx, n, rng):
            para = []
            for li, m in enumerate(shape):
                line: list[str] = []
                while len(line) < m:
                    j = len(line)
                    tok = G._source(history, j, rng)
                    if rng.random() >= p0:
                        pieces = [tok]
                        for _ in range(int(rng.geometric(G.P_GEOM))):
                            src2 = G._source(history, j, rng)
                            new = []
                            for piece in pieces:
                                new.extend(G._modify(piece, src2, rng))
                            pieces = [p for p in new if p] or pieces
                    else:
                        pieces = [tok]
                    if any(len(units(p)) > ctx.max_units for p in pieces):      # R20 D2
                        pieces = [tok]
                    if j == 0:
                        pre = None
                        if li == 0 and rng.random() < G.P_GALLOWS:
                            pre = G._choice(rng, G.GALLOWS)
                        elif li > 0 and rng.random() < g_line:
                            pre = G.LINE_PREFIX[int(rng.integers(len(G.LINE_PREFIX)))]
                        if pre is not None and len(units(pre + pieces[0])) <= ctx.max_units:
                            pieces[0] = pre + pieces[0]
                    line.extend(pieces[: m - len(line)])
                history.append(line)
                para.append(line)
                got += len(line)
            out.append(para)
        return out
    raise ValueError(cfg.family)


# ======================================================================================================================
# samples
# ======================================================================================================================
def sample(cfg: Config, ctx: Ctx16, part: str, source: str, rng, name: str) -> Corpus:
    """One sample of the size of VMS `part` ('train' / 'test')."""
    n = ctx.n[part]
    if cfg.family in ("M6", "M7"):
        c = ctx.finish_lines(lines(cfg, ctx, n, rng), name, part)
    else:
        c = ctx.finish(stream(cfg, ctx, n, source, rng), rng, name, part)
    return ctx.line_layer(c, rng) if cfg.L else c


def pseudo_pair(cfg: Config, ctx: Ctx16, rng, name: str, source: str) -> tuple[Corpus, Corpus]:
    """C1 target: one key, one held-out plaintext block, n_train + n_test tokens split into pseudo-TRAIN / pseudo-TEST."""
    n1, n2 = ctx.n["train"], ctx.n["test"]
    if cfg.family in ("M6", "M7"):
        ls = lines(cfg, ctx, n1 + n2, rng)
        first, second, got = [], [], 0
        for para in ls:
            a, b = [], []
            for line in para:
                if got >= n1:
                    b.append(line)
                elif got + len(line) <= n1:
                    a.append(line)
                else:
                    cut = n1 - got
                    a.append(line[:cut])
                    b.append(line[cut:])
                got += len(line)
            if a:
                first.append(a)
            if b:
                second.append([x for x in b if x])
        c1 = ctx.finish_lines(first, name + ":train", "train")
        c2 = ctx.finish_lines([p for p in second if p], name + ":test", "test")
    else:
        toks = stream(cfg, ctx, n1 + n2, source, rng)
        c1 = ctx.finish(toks[:n1], rng, name + ":train", "train")
        c2 = ctx.finish(toks[n1:n1 + n2], rng, name + ":test", "test")
    if cfg.L:
        c1, c2 = ctx.line_layer(c1, rng), ctx.line_layer(c2, rng)
    return c1, c2


# ======================================================================================================================
# C2: mechanisms outside the tournament
# ======================================================================================================================
C2_TYPES = ("BABBLE", "VIG", "TRANS", "BANANA")
VIG_PERIOD = 7
TRANS_WIDTH = 7


def c2_stream(kind: str, ctx: Ctx16, n: int, rng, source: str) -> list[str]:
    if kind == "BABBLE":
        out = []
        while len(out) < n:
            a, b, tok = "^", "^", []
            while True:
                opts, p = ctx.trigram[(a, b)]
                c = opts[int(rng.choice(len(opts), p=p))]
                if c == "$":
                    break
                tok.append(c)
                a, b = b, c
            out.append("".join(tok))
        return out
    if kind in ("VIG", "TRANS"):
        alpha = L.alphabet("LAT")
        words = block("LAT", source, n, rng)[:n]
        key = ctx.letter_key(alpha, rng)
        if kind == "VIG":
            shifts = rng.integers(0, len(alpha), size=VIG_PERIOD)
            out, j = [], 0
            for w in words:
                s = []
                for c in w:
                    s.append(key[alpha[(alpha.index(c) + int(shifts[j % VIG_PERIOD])) % len(alpha)]])
                    j += 1
                out.append("".join(s))
            return out
        letters = "".join(words)
        order = rng.permutation(TRANS_WIDTH)
        cols = ["".join(letters[i] for i in range(c, len(letters), TRANS_WIDTH)) for c in range(TRANS_WIDTH)]
        mixed = "".join(cols[int(c)] for c in order)
        out, pos = [], 0
        for w in words:
            out.append("".join(key[c] for c in mixed[pos:pos + len(w)]))
            pos += len(w)
        return out
    if kind == "BANANA":
        paras: list[list] = []
        cur = None
        for ln in ctx.train.lines:
            if (ln.doc, ln.para_id) != cur:
                paras.append([])
                cur = (ln.doc, ln.para_id)
            paras[-1].append(ln)
        i = int(rng.integers(len(paras)))
        out_lines, got = [], 0
        while got < n:
            for ln in paras[i % len(paras)]:
                out_lines.append(ln)
                got += sum(1 for t in ln.tokens if t != UNK)
            i += 1
        blk = banana(Corpus("C2-BANANA", out_lines), rng, name="C2-BANANA")
        return [t for ln in blk.lines for t in ln.tokens if t != UNK]
    raise ValueError(kind)


def c2_pair(kind: str, ctx: Ctx16, rng, name: str, source: str) -> tuple[Corpus, Corpus]:
    n1, n2 = ctx.n["train"], ctx.n["test"]
    toks = c2_stream(kind, ctx, n1 + n2, rng, source)
    return (ctx.finish(toks[:n1], rng, name + ":train", "train"),
            ctx.finish(toks[n1:n1 + n2], rng, name + ":test", "test"))


def normalise_check() -> None:
    """Fail fast if a plaintext letter is outside the registered alphabets (the generators index letters)."""
    for lang in ALL5:
        alpha = set(L.alphabet(lang))
        for src in ("rep", "held"):
            bad = {c for w in source_words(lang, src) for c in w if c not in alpha}
            if bad:
                raise ValueError(f"{lang}/{src}: letters outside the alphabet: {sorted(bad)[:10]}")
            if lang == "ARA":
                for c in {c for w in source_words(lang, src) for c in w}:
                    letter_value(c, lang)
    if unicodedata.normalize("NFC", "a") != "a":
        raise RuntimeError("unicode normalisation broken")
