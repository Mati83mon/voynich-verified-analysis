"""Line-level corpus model and loaders.

A corpus is a list of `Line` objects. Positions inside a line are preserved exactly:
a token that cannot be read reliably (illegible glyph '?', unreadable '*', rare-glyph code
'@nnn;', characters outside the EVA/latin alphabet) is kept in place as the placeholder
`UNK`, so that the token after it is never mistaken for a line-initial token.

Loaders:
  * `load_ivtff(name, ...)`   ZL3b / IT2a transliterations (IVTFF 2.0) from data/raw/
  * `load_line_file(path)`    control corpora written by tools/build_controls.py

Line positions used throughout the repository:
  F = first token of the line, L = last token, I = every token strictly between them.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field, replace
from pathlib import Path

from analysis.paths import CONTROLS, RAW, require

UNK = "?"
EVA = frozenset("abcdefghijklmnopqrstuvwxyz")

_LOC_RE = re.compile(r"^<(f\d+[rv]\d*)\.([^,>]+),([^>]*)>\s*(.*)$")
_PAGE_RE = re.compile(r"^<(f\d+[rv]\d*)>\s*(.*)$")
_VAR_RE = re.compile(r"\$(\w)=(\w+)")
_FOLIO_BASE_RE = re.compile(r"^(f\d+[rv])\d*$")


@dataclass(frozen=True)
class Line:
    corpus: str
    doc: str                 # folio page (VMS) or document id (controls)
    line_id: str             # locus, e.g. 'f1r.3'
    tokens: tuple[str, ...]  # UNK marks an unreadable token, position preserved
    para_id: int             # running paragraph index inside the corpus
    para_start: bool         # first line of a paragraph
    para_end: bool           # last line of a paragraph
    section: str = "-"       # IVTFF $I
    language: str = "-"      # IVTFF $L (Currier A/B)
    hand: str = "-"          # IVTFF $H
    has_gap: bool = False    # line contains a drawing interruption <-> or <~>
    para_last: int = -1      # paragraph of the LAST token when a paragraph starts mid-line (series 2); -1 = para_id
    hyphen_end: bool = False # explicit line-end word division (series 2 diplomatic corpora)
    page_idx: int = -1       # page index inside the manuscript, reading order (series 2 diplomatic corpora)

    @property
    def folio(self) -> str:
        m = _FOLIO_BASE_RE.match(self.doc)
        return m.group(1) if m else self.doc

    def __len__(self) -> int:
        return len(self.tokens)


@dataclass
class Corpus:
    name: str
    lines: list[Line] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.lines)

    def filter(self, pred, name: str | None = None) -> "Corpus":
        return Corpus(name or self.name, [ln for ln in self.lines if pred(ln)])

    def tokens(self) -> list[str]:
        return [t for ln in self.lines for t in ln.tokens if t != UNK]

    def n_tokens(self) -> int:
        return sum(1 for ln in self.lines for t in ln.tokens if t != UNK)

    def docs(self) -> list[str]:
        return list(dict.fromkeys(ln.doc for ln in self.lines))

    def folios(self) -> list[str]:
        return list(dict.fromkeys(ln.folio for ln in self.lines))

    def with_tokens(self, new_tokens: list[tuple[str, ...]], name: str) -> "Corpus":
        if len(new_tokens) != len(self.lines):
            raise ValueError("token list length differs from number of lines")
        return Corpus(name, [replace(ln, tokens=tuple(t)) for ln, t in zip(self.lines, new_tokens)])


# ---------------------------------------------------------------------------------------------
# IVTFF
# ---------------------------------------------------------------------------------------------
def _resolve_alternatives(txt: str) -> str:
    """[a:b] or [a:b:c] -> the first alternative (the transcriber's preferred reading)."""
    return re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", txt)


def _clean_token(tok: str) -> str:
    tok = tok.replace("'", "")
    tok = re.sub(r"[{}]", "", tok)
    if not tok or any(ch not in EVA for ch in tok):
        return UNK
    return tok


def parse_ivtff_text(txt: str, uncertain_space: str = "space") -> tuple[list[str], dict]:
    """Tokenise the text part of one IVTFF locus line.

    uncertain_space: 'space' treats ',' (uncertain word break) as a word break, 'join' removes it.
    Returns (tokens, flags) with flags = {'para_start', 'para_end', 'has_gap'}.
    """
    if uncertain_space not in ("space", "join"):
        raise ValueError(f"uncertain_space must be 'space' or 'join', got {uncertain_space!r}")
    txt = re.sub(r"<![^>]*>", "", txt)                       # inline comments, incl. <!@254;>
    flags = {"para_start": "<%>" in txt, "para_end": "<$>" in txt,
             "has_gap": ("<->" in txt) or ("<~>" in txt)}
    txt = re.sub(r"<[^>]*>", ".", txt)                        # every remaining tag is a word break
    txt = _resolve_alternatives(txt)
    txt = re.sub(r"@\d+;", "*", txt)                          # rare glyph codes -> unreadable
    txt = txt.replace(",", "." if uncertain_space == "space" else "")
    tokens = [_clean_token(t) for t in re.split(r"[.\s]+", txt) if t]
    return tokens, flags


def load_ivtff(name: str, units: str = "P", uncertain_space: str = "space",
               corpus_name: str | None = None) -> Corpus:
    """Load an IVTFF file from data/raw/.

    units: second character of the locus type to keep ('P' = paragraph text, 'L' = labels,
           'C' = circular, 'R' = radial). Pass 'PLCR' for everything.
    """
    path = require(RAW / name)
    meta: dict[str, dict[str, str]] = {}
    raw_lines: list[tuple[str, str, list[str], dict]] = []
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = _PAGE_RE.match(raw)
            if m and "." not in raw.split(">")[0]:
                meta[m.group(1)] = dict(_VAR_RE.findall(m.group(2)))
                continue
            m = _LOC_RE.match(raw)
            if not m:
                continue
            page, locus, unit, txt = m.groups()
            if len(unit) < 2 or unit[1] not in units:
                continue
            tokens, flags = parse_ivtff_text(txt, uncertain_space)
            if not tokens:
                continue
            raw_lines.append((page, f"{page}.{locus}", tokens, flags))
    if not raw_lines:
        raise RuntimeError(f"no lines parsed from {path}")

    lines: list[Line] = []
    para = -1
    prev_page = None
    open_para = False
    for i, (page, lid, tokens, flags) in enumerate(raw_lines):
        start = flags["para_start"] or page != prev_page or not open_para
        if start:
            para += 1
        nxt = raw_lines[i + 1] if i + 1 < len(raw_lines) else None
        end = flags["para_end"] or nxt is None or nxt[0] != page or nxt[3]["para_start"]
        md = meta.get(page, {})
        lines.append(Line(corpus=corpus_name or name, doc=page, line_id=lid, tokens=tuple(tokens),
                          para_id=para, para_start=start, para_end=end,
                          section=md.get("I", "?"), language=md.get("L", "?"), hand=md.get("H", "?"),
                          has_gap=flags["has_gap"]))
        open_para = not end
        prev_page = page
    return Corpus(corpus_name or name, lines)


def folio_metadata(name: str = "ZL3b-n.txt") -> dict[str, dict[str, str]]:
    """Page variables ($I section, $L language, $H hand, $Q quire ...) per IVTFF page."""
    meta: dict[str, dict[str, str]] = {}
    with open(require(RAW / name), encoding="latin-1") as fh:
        for raw in fh:
            m = _PAGE_RE.match(raw.rstrip("\n"))
            if m and "." not in raw.split(">")[0]:
                meta[m.group(1)] = dict(_VAR_RE.findall(m.group(2)))
    if not meta:
        raise RuntimeError(f"no page headers in {name}")
    return meta


# ---------------------------------------------------------------------------------------------
# Control line files (tools/build_controls.py)
# Format, one line per text line:  doc <TAB> para_id <TAB> space-separated tokens
# ---------------------------------------------------------------------------------------------
def write_line_file(corpus: Corpus, path: Path, header: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for h in header.strip().splitlines():
            fh.write(f"# {h}\n")
        for ln in corpus.lines:
            fh.write(f"{ln.doc}\t{ln.para_id}\t{' '.join(ln.tokens)}\n")


def load_line_file(name: str) -> Corpus:
    path = require(CONTROLS / name)
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw or raw.startswith("#"):
            continue
        doc, para, toks = raw.split("\t")
        rows.append((doc, int(para), tuple(toks.split())))
    if not rows:
        raise RuntimeError(f"no lines in {path}")
    lines = []
    for i, (doc, para, toks) in enumerate(rows):
        start = i == 0 or rows[i - 1][1] != para or rows[i - 1][0] != doc
        end = i == len(rows) - 1 or rows[i + 1][1] != para or rows[i + 1][0] != doc
        lines.append(Line(corpus=path.stem, doc=doc, line_id=f"{doc}.{i}", tokens=toks, para_id=para,
                          para_start=start, para_end=end))
    return Corpus(path.stem, lines)


def lines_from_token_lists(name: str, paragraphs: list[list[list[str]]], doc: str = "d0") -> Corpus:
    """Build a corpus from paragraphs -> lines -> tokens (used by tests and control builders)."""
    lines = []
    for p, para in enumerate(paragraphs):
        for j, toks in enumerate(para):
            lines.append(Line(corpus=name, doc=doc, line_id=f"{doc}.{p}.{j}", tokens=tuple(toks), para_id=p,
                              para_start=j == 0, para_end=j == len(para) - 1))
    return Corpus(name, lines)


def describe(corpus: Corpus) -> dict:
    lens = [len(ln) for ln in corpus.lines]
    return {"corpus": corpus.name, "lines": len(corpus.lines), "tokens": corpus.n_tokens(),
            "unk_tokens": sum(1 for ln in corpus.lines for t in ln.tokens if t == UNK),
            "paragraphs": len({(ln.doc, ln.para_id) for ln in corpus.lines}),
            "docs": len(corpus.docs()),
            "mean_line_len": round(sum(lens) / len(lens), 3) if lens else 0.0,
            "types": len(Counter(corpus.tokens()))}
