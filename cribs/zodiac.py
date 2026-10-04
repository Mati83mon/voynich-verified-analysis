"""Zodiac pages of ZL3b / IT2a (R12 §1): tokens per sign (all loci), labels (`Lz` loci) and the background pool."""
from __future__ import annotations

import re
from functools import lru_cache

from analysis.corpus import UNK, load_ivtff
from analysis.paths import RAW, require
from cribs.lists import SIGN_PAGES, SIGNS, ZODIAC_PAGES

TRANSLIT_FILE = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
_LOC_RE = re.compile(r"^<(f\d+[rv]\d*)\.([^,>]+),.(\w\w)>")


@lru_cache(maxsize=None)
def page_of_sign() -> dict[str, str]:
    return {p: s for s in SIGNS for p in SIGN_PAGES[s]}


@lru_cache(maxsize=None)
def sign_tokens(translit: str) -> dict[str, tuple[str, ...]]:
    """All readable tokens (every locus type) of the pages of each sign, in reading order."""
    c = load_ivtff(TRANSLIT_FILE[translit], units="PLCR", corpus_name=f"VMS-{translit}")
    ps = page_of_sign()
    out = {s: [] for s in SIGNS}
    for ln in c.lines:
        if ln.doc in ps:
            out[ps[ln.doc]].extend(t for t in ln.tokens if t != UNK)
    if any(not v for v in out.values()):
        raise RuntimeError(f"zodiac sign without tokens in {translit}")
    return {s: tuple(v) for s, v in out.items()}


@lru_cache(maxsize=None)
def unit_codes(translit: str) -> dict[str, str]:
    """locus id ('f70v2.2') -> two-letter unit code ('Lz', 'Cc', ...) from the raw IVTFF file."""
    out = {}
    with open(require(RAW / TRANSLIT_FILE[translit]), encoding="latin-1") as fh:
        for raw in fh:
            m = _LOC_RE.match(raw)
            if m:
                out[f"{m.group(1)}.{m.group(2)}"] = m.group(3)
    return out


@lru_cache(maxsize=None)
def labels(translit: str) -> tuple[tuple[str, str, str, str | None], ...]:
    """(sign, page, locus, label string or None when the label contains an unreadable token) for every Lz locus."""
    c = load_ivtff(TRANSLIT_FILE[translit], units="L", corpus_name=f"VMS-{translit}-labels")
    codes = unit_codes(translit)
    ps = page_of_sign()
    out = []
    for ln in c.lines:
        if ln.doc not in ps:
            continue
        if codes.get(ln.line_id) != "Lz":
            raise RuntimeError(f"zodiac label locus {ln.line_id} is not of type Lz: {codes.get(ln.line_id)}")
        lab = None if UNK in ln.tokens else ".".join(ln.tokens)
        out.append((ps[ln.doc], ln.doc, ln.line_id, lab))
    n_lz = sum(1 for k, v in codes.items() if v == "Lz" and k.split(".")[0] in ZODIAC_PAGES)
    # load_ivtff drops loci without any token; every Lz locus of the zodiac pages must be present
    if len(out) != n_lz:
        raise RuntimeError(f"{translit}: {len(out)} labels parsed, {n_lz} Lz loci in the file")
    return tuple(out)


@lru_cache(maxsize=None)
def background_pool(translit: str = "ZL3b") -> tuple[str, ...]:
    """All readable paragraph-text tokens of the transliteration (TRAIN + TEST)."""
    c = load_ivtff(TRANSLIT_FILE[translit], units="P", corpus_name=f"VMS-{translit}-P")
    return tuple(c.tokens())
