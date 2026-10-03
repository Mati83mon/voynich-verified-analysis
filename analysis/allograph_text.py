"""Series 6 (registration R10): Hebrew and Arabic manuscript lines as glyph tokens, with and without positional
allography.

Variants (R10.1)
  HEB-AL  as written: letters (final forms distinct) and the signs ' ˙ / : ; line fillers in [...] and insertions in
          (...) kept without the brackets
  HEB-L   letters only (final forms distinct), [...] segments removed with their content, (...) unwrapped
  HEB-0   HEB-L with the final forms replaced by the ordinary letters
  ARA-AL  every letter as (letter, positional form) from the Unicode joining types inside the token
  ARA-0   base letters
Arabic: diacritics, tatweel and punctuation removed; a token with '#' (illegible) or a digit becomes UNK.
Every glyph is one character: Hebrew letters and signs are themselves; Arabic (letter, form) pairs are mapped to
private-use code points (ARA_CODEC), labels 'ب.i' / 'ب.m' / 'ب.f' / 'ب.s'.
Split: TRAIN = even page index inside the manuscript, TEST = odd (R10.1).
"""
from __future__ import annotations

import csv
import re
from functools import lru_cache

from analysis.corpus import UNK, Corpus, Line
from analysis.paths import CONTROLS, require, verify_hashes

DIR = CONTROLS / "allograph"
VARIANTS = ("HEB-AL", "HEB-L", "HEB-0", "ARA-AL", "ARA-0")
MIN_LINES_ELIGIBLE = 80

HEB_LETTERS = {chr(c) for c in range(0x05D0, 0x05EB)} | {"ﭏ"}
HEB_FINAL = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}
HEB_SIGNS = {"'": "'", "˙": "˙", "/": "/", ":": ":", "׃": ":"}
_BRACKETED = re.compile(r"\[[^\]]*\]")

ARA_LETTERS = [chr(c) for c in range(0x0621, 0x064B) if c != 0x0640]
ARA_DROP = {chr(c) for c in range(0x064B, 0x0660)} | {"ٰ", "ـ"}
_DIGITS = re.compile(r"[0-9٠-٩۰-۹]")
FORMS = ("i", "m", "f", "s")          # initial, medial, final, isolated
PUA0 = 0xF0000


@lru_cache(maxsize=1)
def joining_types() -> dict[str, str]:
    out = {}
    for raw in require(DIR / "ArabicShaping.txt").read_text(encoding="utf-8").splitlines():
        if not raw or raw.startswith("#"):
            continue
        f = [x.strip() for x in raw.split(";")]
        out[chr(int(f[0], 16))] = f[2]
    missing = [c for c in ARA_LETTERS if c not in out]
    if missing:
        raise RuntimeError(f"joining type missing for {missing}")
    return out


class _AraCodec:
    def __init__(self):
        self.code = {}
        self.label = {}
        for i, ch in enumerate(ARA_LETTERS):
            for j, fm in enumerate(FORMS):
                c = chr(PUA0 + 4 * i + j)
                self.code[(ch, fm)] = c
                self.label[c] = f"{ch}.{fm}"

    def encode(self, letter: str, form: str) -> str:
        return self.code[(letter, form)]


ARA_CODEC = _AraCodec()


def label(c: str) -> str:
    return ARA_CODEC.label.get(c, c)


# ------------------------------------------------------------------------------------------------------------
# Hebrew
# ------------------------------------------------------------------------------------------------------------
def heb_tokens(text: str, variant: str) -> tuple[str, ...]:
    if variant == "HEB-AL":
        t = re.sub(r"[\[\]()]", "", text)                     # brackets removed, what the scribe wrote kept
        keep = HEB_LETTERS | set(HEB_SIGNS)
    elif variant in ("HEB-L", "HEB-0"):
        t = re.sub(r"[()]", "", _BRACKETED.sub("", text))     # fillers removed with their content
        keep = HEB_LETTERS
    else:
        raise ValueError(variant)
    out = []
    for raw in t.split():
        w = "".join(HEB_SIGNS.get(ch, ch) for ch in raw if ch in keep)
        if variant == "HEB-0":
            w = "".join(HEB_FINAL.get(ch, ch) for ch in w)
        if w:
            out.append(w)
    return tuple(out)


# ------------------------------------------------------------------------------------------------------------
# Arabic
# ------------------------------------------------------------------------------------------------------------
def ara_forms(word: str) -> list[str]:
    """Positional form of every letter of a word from the joining types (U, R, D; no C after tatweel removal)."""
    jt = joining_types()
    types = [jt[c] for c in word]
    forms = []
    for i, ty in enumerate(types):
        prev_ok = i > 0 and types[i - 1] in ("D", "C") and ty in ("D", "R", "C")
        next_ok = i < len(word) - 1 and ty in ("D", "C") and types[i + 1] in ("D", "R", "C")
        forms.append("m" if prev_ok and next_ok else "f" if prev_ok else "i" if next_ok else "s")
    return forms


def ara_tokens(text: str, variant: str) -> tuple[str, ...]:
    if variant not in ("ARA-AL", "ARA-0"):
        raise ValueError(variant)
    letters = set(ARA_LETTERS)
    out = []
    for raw in text.split():
        if "#" in raw or _DIGITS.search(raw):
            out.append(UNK)
            continue
        w = "".join(ch for ch in raw if ch in letters)
        if not w:
            continue
        if variant == "ARA-0":
            out.append(w)
        else:
            out.append("".join(ARA_CODEC.encode(ch, fm) for ch, fm in zip(w, ara_forms(w))))
    return tuple(out)


def tokens(script: str, text: str, variant: str) -> tuple[str, ...]:
    return heb_tokens(text, variant) if script == "HEB" else ara_tokens(text, variant)


# ------------------------------------------------------------------------------------------------------------
# corpora
# ------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def rows() -> tuple[dict, ...]:
    verify_hashes()
    with open(require(DIR / "lines.tsv"), encoding="utf-8") as fh:
        data = [r for r in csv.DictReader((l for l in fh if not l.startswith("#")), delimiter="\t",
                                          quoting=csv.QUOTE_NONE)]
    if not data:
        raise RuntimeError("allograph lines.tsv is empty")
    return tuple(data)


@lru_cache(maxsize=None)
def corpus(variant: str, part: str, ms: str | None = None) -> Corpus:
    if variant not in VARIANTS:
        raise ValueError(variant)
    if part not in ("train", "test", "all"):
        raise ValueError(part)
    script = variant[:3]
    lines, para = [], -1
    for r in rows():
        if r["script"] != script or (ms is not None and r["ms"] != ms):
            continue
        pi = int(r["page_idx"])
        if part != "all" and pi % 2 != (0 if part == "train" else 1):
            continue
        ps = r["para_start"] == "1"
        if ps or para < 0:
            para += 1
        toks = tokens(script, r["text"], variant)
        lines.append(Line(corpus=variant, doc=f"{r['ms']}|{r['page']}", line_id=f"{r['page']}|{r['block_idx']}|"
                          f"{r['line_idx']}", tokens=toks, para_id=para, para_start=ps, para_end=False,
                          section=script, language=script, hand=r["ms"], page_idx=pi))
    if not lines:
        raise RuntimeError(f"no lines for {variant} {part} {ms}")
    name = f"{variant}:{part}" if ms is None else f"{variant}|{ms}:{part}"
    return Corpus(name, lines)


def manuscripts(script: str) -> list[str]:
    return sorted({r["ms"] for r in rows() if r["script"] == script})


def eligible(variant: str, ms: str) -> bool:
    n3 = lambda c: sum(1 for ln in c.lines if len(ln.tokens) >= 3)  # noqa: E731
    try:
        tr, te = corpus(variant, "train", ms), corpus(variant, "test", ms)
    except RuntimeError:
        return False
    return min(n3(tr), n3(te)) >= MIN_LINES_ELIGIBLE
