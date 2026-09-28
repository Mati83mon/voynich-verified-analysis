"""Loader for the series-2 diplomatic control corpora (data/controls/diplomatic/, built by tools/build_diplomatic.py).

Tokens are stored as Unicode (NFC). On loading, every grapheme (base character + combining marks) is mapped to one
private-use code point (analysis.diplomatic_text.GraphemeCodec, built once from the whole file), so that all code
written for one-character EVA glyphs works unchanged: t[0] is the first grapheme, t[-1] the last one.

Corpora (registration R5):
  LAT-DIPL, ITA-DIPL, IBR-DIPL, FRA-DIPL, DEU-DIPL  14th-15th century prose, one language (group)
  ALL-DIPL                                          union of the five
  MED-DIPL                                          medical / astrological / astronomical / natural-science prose,
                                                    12th-15th century, all languages
Split: inside each manuscript pages in reading order, even page index -> TRAIN, odd -> TEST.
Line.doc = '<ms>|<page>' (the page is the resampling group); Line.hand = manuscript id; Line.section = language.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from functools import lru_cache

from analysis.corpus import UNK, Corpus, Line
from analysis.diplomatic_text import GraphemeCodec, graphemes, is_abbreviated_grapheme
from analysis.paths import CONTROLS, require, verify_hashes

DIPL = CONTROLS / "diplomatic"
LANG_SETS = {"LAT-DIPL": {"lat"}, "ITA-DIPL": {"ita"}, "IBR-DIPL": {"ibr"}, "FRA-DIPL": {"fra"}, "DEU-DIPL": {"deu"}}
CORPORA = tuple(LANG_SETS) + ("ALL-DIPL", "MED-DIPL")
MIN_LINES_ELIGIBLE = 80        # lines with >= 3 tokens in TRAIN and in TEST
MIN_PARA_ELIGIBLE = 10         # paragraph-initial lines with >= 3 tokens in TRAIN and in TEST (P2)


@dataclass(frozen=True)
class Manuscript:
    ms: str
    lang: str
    shelfmark: str
    century: int
    genre: str
    content: str
    primary: bool
    med: bool
    license: str
    link: str


@lru_cache(maxsize=1)
def _raw() -> tuple[list[dict], dict[str, Manuscript], GraphemeCodec]:
    verify_hashes()
    reg: dict[str, Manuscript] = {}
    with open(require(DIPL / "manuscripts.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["included"] != "1":
                continue
            reg[r["ms"]] = Manuscript(r["ms"], r["lang"], r["shelfmark"], int(r["century"]), r["genre"],
                                      r["content"], r["primary_1415"] == "1", r["med"] == "1", r["license"],
                                      r["link"])
    rows: list[dict] = []
    header = None
    with open(require(DIPL / "lines.tsv"), encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if raw.startswith("#") or not raw:
                continue
            f = raw.split("\t")
            if header is None:
                header = f
                continue
            rows.append(dict(zip(header, f)))
    if not rows:
        raise RuntimeError("lines.tsv is empty")
    unknown = {r["ms"] for r in rows} - set(reg)
    if unknown:
        raise RuntimeError(f"lines of manuscripts missing from the registry: {sorted(unknown)[:5]}")
    codec = GraphemeCodec.from_tokens(t for r in rows for t in r["tokens"].split())
    return rows, reg, codec


def registry() -> dict[str, Manuscript]:
    return _raw()[1]


def codec() -> GraphemeCodec:
    return _raw()[2]


def members(name: str) -> list[str]:
    reg = registry()
    if name in LANG_SETS:
        return sorted(m for m, v in reg.items() if v.primary and v.lang in LANG_SETS[name])
    if name == "ALL-DIPL":
        return sorted(m for m, v in reg.items() if v.primary)
    if name == "MED-DIPL":
        return sorted(m for m, v in reg.items() if v.med)
    raise KeyError(f"unknown diplomatic corpus {name!r}; known: {CORPORA}")


@lru_cache(maxsize=None)
def _ms_lines(ms: str) -> tuple[Line, ...]:
    rows, reg, cdc = _raw()
    out = []
    for r in rows:
        if r["ms"] != ms:
            continue
        toks = tuple(cdc.encode(t) if t != UNK else UNK for t in r["tokens"].split())
        out.append(Line(corpus=ms, doc=f"{ms}|{r['page']}", line_id=f"{ms}|{r['line_idx']}", tokens=toks,
                        para_id=int(r["para_id_first"]), para_start=r["para_start"] == "1", para_end=False,
                        section=reg[ms].lang, language=reg[ms].lang, hand=ms, has_gap=False,
                        para_last=int(r["para_id"]), hyphen_end=r["hyphen_end"] == "1",
                        page_idx=int(r["page_idx"])))
    if not out:
        raise KeyError(f"no lines for manuscript {ms!r}")
    return tuple(out)


def page_index(line: Line) -> int:
    if line.page_idx < 0:
        raise ValueError(f"line {line.line_id} has no page index")
    return line.page_idx


def ms_corpus(ms: str, part: str) -> Corpus:
    """One manuscript, part in {'train', 'test', 'all'}."""
    if part not in ("train", "test", "all"):
        raise ValueError(part)
    lines = _ms_lines(ms)
    if part != "all":
        want = 0 if part == "train" else 1
        lines = tuple(ln for ln in lines if page_index(ln) % 2 == want)
    return Corpus(f"{ms}:{part}", list(lines))


def corpus(name: str, part: str) -> Corpus:
    lines: list[Line] = []
    for ms in members(name):
        lines.extend(ms_corpus(ms, part).lines)
    if not lines:
        raise RuntimeError(f"{name}:{part} is empty")
    return Corpus(f"{name}:{part}", lines)


def n_lines3(c: Corpus, para_start_only: bool = False) -> int:
    return sum(1 for ln in c.lines if len(ln.tokens) >= 3 and (ln.para_start or not para_start_only))


def eligible(ms: str, for_p2: bool = False) -> bool:
    tr, te = ms_corpus(ms, "train"), ms_corpus(ms, "test")
    if min(n_lines3(tr), n_lines3(te)) < MIN_LINES_ELIGIBLE:
        return False
    if for_p2 and min(n_lines3(tr, True), n_lines3(te, True)) < MIN_PARA_ELIGIBLE:
        return False
    return True


# ------------------------------------------------------------------------------------------------------------
# Features on encoded tokens
# ------------------------------------------------------------------------------------------------------------
def decode(token: str) -> str:
    return codec().decode(token)


@lru_cache(maxsize=None)
def _abbr_code(ch: str) -> bool:
    return is_abbreviated_grapheme(codec().from_code[ch])


@lru_cache(maxsize=None)
def _upper_code(ch: str) -> bool:
    g = codec().from_code[ch]
    import unicodedata
    return unicodedata.category(unicodedata.normalize("NFD", g)[0]) in ("Lu", "Lt")


def last_is_abbreviated(token: str) -> bool:
    return _abbr_code(token[-1])


def first_is_upper(token: str) -> bool:
    return _upper_code(token[0])


def grapheme_label(ch: str) -> str:
    """Human-readable label of one encoded glyph (EVA letters pass through)."""
    cdc = codec()
    return cdc.from_code.get(ch, ch)


__all__ = ["CORPORA", "LANG_SETS", "Manuscript", "registry", "codec", "members", "ms_corpus", "corpus", "eligible",
           "n_lines3", "decode", "last_is_abbreviated", "first_is_upper", "grapheme_label", "graphemes"]
