"""Shared utilities for the independent audit of `voynich-morphemic-decryption`.

Everything here is deterministic. No fallback defaults: missing inputs raise.
"""
from __future__ import annotations

import csv
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
TRANSLIT = DATA / "transliterations"
CORPORA = DATA / "corpora"
NAIBBE = DATA / "naibbe"


def repo_root() -> Path:
    """Location of the audited repository (git clone of Mati83mon/voynich-morphemic-decryption)."""
    import os
    p = os.environ.get("VOYNICH_REPO")
    if not p:
        raise RuntimeError("Set VOYNICH_REPO to the path of the cloned voynich-morphemic-decryption repository")
    path = Path(p)
    if not (path / "README.md").exists():
        raise FileNotFoundError(f"{path} does not look like the audited repository")
    return path


# ----------------------------------------------------------------------------
# IVTFF transliteration parsing (ZL3b = Zandbergen-Landini, IT2a = Takahashi)
# ----------------------------------------------------------------------------
LOC_RE = re.compile(r"^<(f\d+[rv]\d*)\.([^,>]+),([^>]*)>\s*(.*)$")
PAGE_RE = re.compile(r"^<(f\d+[rv]\d*)>\s*(.*)$")
VAR_RE = re.compile(r"\$(\w)=(\w+)")
EVA_LETTERS = set("abcdefghijklmnopqrstuvwxyz")


@dataclass
class Line:
    folio: str
    locus: str
    unit: str          # e.g. '@P', '+P', '@L', '@C', '@R'
    tokens: list[str]

    @property
    def is_paragraph(self) -> bool:
        return self.unit.endswith("P")

    @property
    def is_label(self) -> bool:
        return self.unit.endswith("L")


@dataclass
class Transliteration:
    name: str
    lines: list[Line]
    meta: dict[str, dict[str, str]]
    folios: dict[str, list[str]] = field(default_factory=dict)

    def __post_init__(self):
        fol: dict[str, list[str]] = defaultdict(list)
        for ln in self.lines:
            fol[ln.folio].extend(ln.tokens)
        self.folios = dict(fol)

    def tokens(self, folios: list[str] | None = None) -> list[str]:
        keys = self.folios.keys() if folios is None else folios
        return [t for f in keys for t in self.folios.get(f, [])]

    def section(self, folio: str) -> str:
        return self.meta.get(folio, {}).get("I", "?")

    def language(self, folio: str) -> str:
        return self.meta.get(folio, {}).get("L", "?")

    def folios_matching(self, stem: str) -> list[str]:
        """Map a plain folio name ('67v', 'f67v', '067v') to all IVTFF sub-pages (f67v1, f67v2)."""
        m = re.match(r"^f?0*(\d+)([rv])$", stem.strip().lower())
        if not m:
            raise ValueError(f"not a folio id: {stem!r}")
        base = f"f{int(m.group(1))}{m.group(2)}"
        return [f for f in self.folios if f == base or re.fullmatch(re.escape(base) + r"\d+", f)]


def _clean_ivtff_text(txt: str) -> list[str]:
    txt = re.sub(r"<![^>]*>", "", txt)             # inline comments
    txt = re.sub(r"<[^>]*>", ".", txt)             # <%> <$> <-> etc. -> word separator
    txt = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", txt)  # [a:b] alternative readings -> first
    txt = re.sub(r"\{([a-z']+)\}", lambda m: m.group(1).replace("'", ""), txt)  # ligatures {ikh}
    txt = txt.replace(",", ".")                     # uncertain space -> space
    out = []
    for tok in re.split(r"[.\s]+", txt):
        if not tok:
            continue
        if any(c in tok for c in "?*!%@{}&"):
            continue                               # illegible / rare-glyph tokens are excluded
        tok = tok.replace("'", "")
        if tok and set(tok) <= EVA_LETTERS:
            out.append(tok)
    return out


def load_ivtff(name: str) -> Transliteration:
    path = TRANSLIT / name
    lines: list[Line] = []
    meta: dict[str, dict[str, str]] = {}
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = PAGE_RE.match(raw)
            if m and "." not in raw.split(">")[0]:
                meta[m.group(1)] = dict(VAR_RE.findall(m.group(2)))
                continue
            m = LOC_RE.match(raw)
            if not m:
                continue
            folio, locus, unit, txt = m.groups()
            lines.append(Line(folio, locus, unit[:2], _clean_ivtff_text(txt)))
    if not lines:
        raise RuntimeError(f"no transliteration lines parsed from {path}")
    return Transliteration(name, lines, meta)


SECTION_NAMES = {
    "H": "herbal", "A": "astronomical", "C": "cosmological", "Z": "zodiac",
    "B": "biological/balneo", "P": "pharmaceutical", "S": "recipes/stars", "T": "text-only",
}


# ----------------------------------------------------------------------------
# Natural-language reference corpora
# ----------------------------------------------------------------------------
def normalize_latin_letters(text: str) -> str:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.lower().replace("æ", "ae").replace("œ", "oe").replace("j", "i").replace("v", "u")
    return text


def words_from_text(text: str, latin_uv: bool = False) -> list[str]:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
    text = text.replace("æ", "ae").replace("œ", "oe")
    if latin_uv:
        text = text.replace("j", "i").replace("v", "u")
    return re.findall(r"[a-z]+", text)


def load_corpus(filename: str, latin_uv: bool) -> list[str]:
    path = CORPORA / filename
    toks = words_from_text(path.read_text(encoding="utf-8", errors="replace"), latin_uv=latin_uv)
    # strip roman numerals / section headers of length 1 that are pure numerals noise
    toks = [t for t in toks if not re.fullmatch(r"[ivxlcdm]{1,6}", t) or t in {"in", "id", "di", "mi", "vi", "ci", "dic", "mil"}]
    if len(toks) < 1000:
        raise RuntimeError(f"corpus {filename} too small ({len(toks)} tokens)")
    return toks


def latin_corpus() -> list[str]:
    toks: list[str] = []
    for f in ["latin_albertanus.txt", "latin_gesta_romanorum.txt", "latin_apicius.txt", "latin_pliny_nh16.txt"]:
        toks.extend(load_corpus(f, latin_uv=True))
    return toks


def italian_corpus() -> list[str]:
    return load_corpus("italian_dante_commedia.txt", latin_uv=False)


def load_naibbe(filename: str) -> list[str]:
    path = NAIBBE / filename
    toks = re.findall(r"[a-z]+", path.read_text(encoding="utf-8"))
    if len(toks) < 1000:
        raise RuntimeError(f"naibbe file {filename} too small")
    return toks


# ----------------------------------------------------------------------------
# Repository artefacts
# ----------------------------------------------------------------------------
ENGLISH_NOISE = set("""
the and of to in is a with text left right page top bottom side line lines column columns near around
label labels ring rings outer inner center centre circle circular diagram star stars figure figures note
notes section folio image id date raw extracted by claude vision api gemini perplexity from this that
these those plant plants flower flowers leaf leaves root roots blue green red brown with without some
appears possibly unclear illegible partial continue continues continued etc type transcription approximately
visible small large text- word words symbol symbols between clockwise reading outward segments sun moon
face human features various repeats similar patterns following individually too numerous shows show
""".split())

_RAW_HEADER_RE = re.compile(r"^(voynich|raw|date|section|image|pdf|folio|type|page|filename|description|"
                            r"ekstraktor|data|typ|source|note|notes|total|quality|text density|illustrations|"
                            r"star symbols|page type|metadata)\b", re.I)


POLISH_NOISE = set("""
i w z na to jest nie sie się do ze że jak lub oraz lewy prawy linia linie sekcja strona tekst tekstu
gwiazdka gwiazdki uwaga moja wymaga weryfikacji oficjalna transkrypcja transkrypcją pełna kluczowa zawiera
""".split())
POLISH_DIACRITICS = set("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")


def extract_llm_tokens(path: Path) -> list[str]:
    """Extract Voynichese-looking tokens from an LLM 'raw transcription' file of the audited repo.

    Heuristic, documented in the report: if the file quotes its transcription in `backticks`,
    only backticked spans are used. Otherwise: drop header/metadata lines, bracketed commentary,
    lines with prose (English/Polish noise words or Polish diacritics), then keep lowercase tokens.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    ticks = re.findall(r"`([^`\n]+)`", text)
    if len(ticks) >= 5:
        out = []
        for span in ticks:
            out.extend(w.lower() for w in re.findall(r"[a-z]+", span))
        return out
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if any(c in POLISH_DIACRITICS for c in line):
            continue
        if sum(1 for w in re.findall(r"[a-ząćęłńóśźż]+", line.lower()) if w in POLISH_NOISE) >= 2:
            continue
        if not line or line.startswith(("#", "=", "---", "***")):
            continue
        if _RAW_HEADER_RE.match(line) or ":" in line.split(" ")[0]:
            continue
        line = re.sub(r"\[[^\]]*\]", " ", line)       # bracketed commentary
        line = re.sub(r"\([^)]*\)", " ", line)
        line = line.replace("★", " ").replace("[*]", " ")
        words = re.findall(r"[A-Za-z']+", line)
        if not words:
            continue
        low = [w.lower().replace("'", "") for w in words]
        noise = sum(1 for w in low if w in ENGLISH_NOISE)
        if noise >= 2 or any(w[0].isupper() and len(w) > 1 and not w.isupper() for w in words[:1]) and noise >= 1:
            continue
        if any(w.isupper() and len(w) > 2 for w in words):
            continue                                    # headings like 'LEFT PAGE'
        out.extend(w for w in low if w and w not in ENGLISH_NOISE)
    return out


def load_dictionary(path: Path) -> dict[str, str]:
    """Load any of the repository's dictionary formats into {voynich: latin}."""
    if path.suffix == ".csv":
        with open(path, encoding="utf-8") as fh:
            return {r["Voynichese"].strip().lower(): r["Latin"].strip() for r in csv.DictReader(fh)}
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("words"), list):
        return {w["voynich"].lower(): str(w["latin"]) for w in data["words"]}
    out: dict[str, str] = {}
    for k, v in data.items():
        if isinstance(v, str):
            out[k.lower()] = v
        elif isinstance(v, dict):
            val = v.get("latin") or v.get("translation") or v.get("english")
            if val is None:
                raise ValueError(f"unrecognised entry format in {path}: {k}: {v}")
            out[k.lower()] = str(val)
    return out


PLACEHOLDER_RE = re.compile(r"\?|uncertain|unknown|_variant|verb_form|noun_form|declined_form|^\[|\]$", re.I)


def is_placeholder(value: str) -> bool:
    return bool(PLACEHOLDER_RE.search(value))


# ----------------------------------------------------------------------------
# Small numeric helpers
# ----------------------------------------------------------------------------
def entropy(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum((c / n) * math.log2(c / n) for c in counter.values() if c)


def conditional_entropy(pairs: Counter, firsts: Counter) -> float:
    """H(Y|X) from pair counts (x,y) and marginal counts of x."""
    n = sum(pairs.values())
    h = 0.0
    for (x, y), c in pairs.items():
        h -= (c / n) * math.log2(c / firsts[x])
    return h


def write_json(obj, name: str) -> Path:
    RESULTS.mkdir(parents=True, exist_ok=True)
    p = RESULTS / name
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    return p


def md_table(rows: list[dict], cols: list[str], fmt: dict[str, str] | None = None) -> str:
    fmt = fmt or {}
    head = "| " + " | ".join(cols) + " |\n|" + "|".join("---" for _ in cols) + "|\n"
    body = ""
    for r in rows:
        cells = []
        for c in cols:
            v = r.get(c, "")
            if c in fmt and isinstance(v, (int, float)):
                v = format(v, fmt[c])
            cells.append(str(v))
        body += "| " + " | ".join(cells) + " |\n"
    return head + body
