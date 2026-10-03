"""Plaintexts and language-model corpora for parts C and D (R11 §1, table "Teksty jawne kalibracji i korpusy LM").

Normalisation: lower case; NFKD; combining marks removed; ſ→s, ß→ss, æ→ae, œ→oe; Latin additionally j→i, v→u.
Alphabets: LAT/ITA/DEU a–z after normalisation (LAT without j, v); HEB the 22 base letters (final forms → base, variant
HEB-L of R10.1); ARA base letters U+0621–U+064A without tatweel (variant ARA-0 of R10.1). A word is a maximal run of
alphabet letters; anything else is a word boundary.
"""
from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

from analysis.paths import CONTROL_SOURCES, CONTROLS, require

LANGS = ("LAT", "ITA", "DEU", "HEB", "ARA")
N_TRAIN = 19_136          # VMS ZL3b TRAIN tokens
N_TEST = 15_690           # VMS ZL3b TEST tokens
NAV = ("The Latin Library", "The Classics Page", "Medieval Latin", "Christian Latin", "Neo-Latin")

HEB_FINAL = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}
HEB_LETTERS = [chr(c) for c in range(0x05D0, 0x05EB) if chr(c) not in HEB_FINAL]
ARA_LETTERS = [chr(c) for c in range(0x0621, 0x064B) if c != 0x0640]
LATIN_ALPHA = {"LAT": [c for c in "abcdefghijklmnopqrstuvwxyz" if c not in "jv"],
               "ITA": list("abcdefghijklmnopqrstuvwxyz"),
               "DEU": list("abcdefghijklmnopqrstuvwxyz")}


def alphabet(lang: str) -> list[str]:
    if lang in LATIN_ALPHA:
        return LATIN_ALPHA[lang]
    if lang == "HEB":
        return HEB_LETTERS
    if lang == "ARA":
        return ARA_LETTERS
    raise KeyError(lang)


def _latin_script_words(text: str, lang: str) -> list[str]:
    text = text.lower().replace("ſ", "s").replace("ß", "ss").replace("æ", "ae").replace("œ", "oe")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    if lang == "LAT":
        text = text.replace("j", "i").replace("v", "u")
    allowed = "".join(alphabet(lang))
    return re.findall(f"[{allowed}]+", text)


def _hebrew_words(text: str) -> list[str]:
    text = re.sub(r"\[[^\]]*\]", " ", text)                   # fillers removed with their content (HEB-L)
    text = text.replace("(", "").replace(")", "")
    text = "".join(HEB_FINAL.get(c, c) for c in text)
    allowed = "".join(HEB_LETTERS)
    return re.findall(f"[{allowed}]+", text)


def _arabic_words(text: str) -> list[str]:
    out = []
    for tok in text.split():
        if "#" in tok or any(ch.isdigit() for ch in tok):
            continue                                            # illegible / numbers: dropped (ARA-0 rule)
        tok = "".join(c for c in tok if not (0x064B <= ord(c) <= 0x065F or ord(c) in (0x0670, 0x0640)))
        out.extend(re.findall(f"[{''.join(ARA_LETTERS)}]+", tok))
    return out


def words_of(text: str, lang: str) -> list[str]:
    if lang in LATIN_ALPHA:
        return _latin_script_words(text, lang)
    if lang == "HEB":
        return _hebrew_words(text)
    if lang == "ARA":
        return _arabic_words(text)
    raise KeyError(lang)


# ------------------------------------------------------------------------------------------------------------------
def _gesta_apicius() -> list[str]:
    out = []
    for name in ("latin_gesta_romanorum.txt", "latin_apicius.txt"):
        for raw in require(CONTROL_SOURCES / name).read_text(encoding="utf-8", errors="replace").splitlines():
            if any(n in raw for n in NAV):
                continue
            out.extend(words_of(raw, "LAT"))
    return out


def _pliny() -> list[str]:
    return words_of(require(CONTROL_SOURCES / "latin_pliny_nh16_printed_lines.txt").read_text(encoding="utf-8"), "LAT")


DANTE_BOUNDS = (0, 177_922, 356_384, 531_763)       # first copy: Inferno, Purgatorio, Paradiso (character offsets)


def _dante(part: str) -> list[str]:
    s = require(CONTROL_SOURCES / "italian_dante_commedia.txt").read_text(encoding="utf-8")
    a, b, c, d = DANTE_BOUNDS
    if not (s[a:].startswith("INFERNO") and s[b:].startswith("PURGATORIO") and s[c:].startswith("PARADISO")
            and s[d:].startswith("INFERNO")):
        raise ValueError("Dante file layout differs from the registered offsets")
    chunk = s[a:c] if part == "lm" else s[c:d]
    lines = [ln for ln in chunk.splitlines()
             if not re.fullmatch(r"\s*(INFERNO|PURGATORIO|PARADISO|Inferno|Purgatorio|Paradiso|Canto [IVXLC]+)\s*", ln)]
    return words_of("\n".join(lines), "ITA")


def _diplomatic_deu(parity: int) -> list[str]:
    path = require(CONTROLS / "diplomatic" / "lines.tsv")
    rows = [r for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t") if r and not r[0].startswith("#")]
    hdr = {k: i for i, k in enumerate(rows[0])}
    by_ms: dict[str, list[list]] = {}
    for r in rows[1:]:
        if r[hdr["lang"]] != "deu":
            continue
        by_ms.setdefault(r[hdr["ms"]], []).append(r)
    mss = sorted(by_ms)
    out = []
    for i, ms in enumerate(mss):
        if i % 2 != parity:
            continue
        for r in sorted(by_ms[ms], key=lambda r: (int(r[hdr["page_idx"]]), int(r[hdr["line_idx"]]))):
            out.extend(words_of(r[hdr["tokens"]], "DEU"))
    return out


def _allograph(script: str, parity: int) -> list[str]:
    path = require(CONTROLS / "allograph" / "lines.tsv")
    rows = [r for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t") if r and not r[0].startswith("#")]
    hdr = {k: i for i, k in enumerate(rows[0])}
    by_ms: dict[str, list[list]] = {}
    for r in rows[1:]:
        if r[hdr["script"]] == script:
            by_ms.setdefault(r[hdr["ms"]], []).append(r)
    mss = sorted(by_ms)
    out = []
    lang = "HEB" if script == "HEB" else "ARA"
    for i, ms in enumerate(mss):
        if i % 2 != parity:
            continue
        for r in sorted(by_ms[ms], key=lambda r: (int(r[hdr["page_idx"]]), int(r[hdr["block_idx"]]),
                                                    int(r[hdr["line_idx"]]))):
            out.extend(words_of(r[hdr["text"]], lang))
    return out


@lru_cache(maxsize=None)
def lm_corpus(lang: str) -> tuple[str, ...]:
    if lang == "LAT":
        w = _pliny()
    elif lang == "ITA":
        w = _dante("lm")
    elif lang == "DEU":
        w = _diplomatic_deu(0)
    elif lang == "HEB":
        w = _allograph("HEB", 1)
    elif lang == "ARA":
        w = _allograph("ARA", 1)
    else:
        raise KeyError(lang)
    if len(w) < 5000:
        raise ValueError(f"LM corpus for {lang} too small: {len(w)} words")
    return tuple(w)


@lru_cache(maxsize=None)
def plaintext_stream(lang: str) -> tuple[str, ...]:
    if lang == "LAT":
        w = _gesta_apicius()
    elif lang == "ITA":
        w = _dante("plain")
    elif lang == "DEU":
        w = _diplomatic_deu(1)
    elif lang == "HEB":
        w = _allograph("HEB", 0)
    elif lang == "ARA":
        w = _allograph("ARA", 0)
    else:
        raise KeyError(lang)
    return tuple(w)


@dataclass(frozen=True)
class Plaintext:
    lang: str
    train: tuple[str, ...]
    test: tuple[str, ...]
    rule: str


def calibration_plaintext(lang: str) -> Plaintext:
    """TRAIN/TEST plaintext words (R11 §1): 19 136 / 15 690 words when available, otherwise 55% / 45%."""
    w = plaintext_stream(lang)
    if len(w) >= N_TRAIN + N_TEST:
        return Plaintext(lang, w[:N_TRAIN], w[N_TRAIN:N_TRAIN + N_TEST], "19136/15690")
    k = int(round(0.55 * len(w)))
    return Plaintext(lang, w[:k], w[k:], "55/45")


def encode(words, lang: str) -> list[list[int]]:
    """Letters -> LM symbol ids 1..V-1 (0 = word boundary)."""
    idx = {c: i + 1 for i, c in enumerate(alphabet(lang))}
    return [[idx[c] for c in w] for w in words]


def vocab_size(lang: str) -> int:
    return len(alphabet(lang)) + 1
