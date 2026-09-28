"""Tokenisation of diplomatic medieval transcriptions and grapheme handling (series 2).

Rules (frozen in PRE_REGISTRATIONS.md, registration R5):

* A *grapheme* is one base character followed by all its combining marks (Unicode category M*), e.g. `q̃`, `ũ`,
  `ꝙͣ`. It is the unit that plays the role of an EVA glyph. Graphemes are compared in NFC form.
* Token characters: letters (L*, including modifier letters such as `ꝰ`, `ᵃ`), combining marks (M*, attached to
  the preceding base), digits (N*), and the abbreviation signs `⁊ & ÷ ℥`. A `;` or `:` written directly after
  `q` or `b` (the `-que`/`-bus` sign) is kept as the grapheme `;`.
* Every other character (spaces, punctuation, brackets, `¶`, `/`, symbols) separates tokens. Format characters
  (Cf, e.g. ZERO WIDTH JOINER used for ligatures) are deleted.
* `¶` (or `⁋`) at the start of a line marks a paragraph start; inside a line it marks a paragraph break before
  the next token.
* A trailing `-`, `⸗`, `=`, `¬` or `‐` marks an explicit line-end word division (`hyphen_end`).
* A combining mark with no base character (after a separator) is dropped.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass

KEEP_SYMBOLS = frozenset("⁊&÷℥")
PILCROWS = frozenset("¶⁋")
HYPHENS = ("-", "⸗", "=", "¬", "‐")
ABBR_AFTER = frozenset("qbQB")
UNK = "?"


@dataclass(frozen=True)
class TokenizedLine:
    tokens: tuple[str, ...]          # NFC strings
    starts_paragraph: bool           # line begins with a pilcrow
    breaks_before: tuple[int, ...]   # token indices (> 0) before which a mid-line pilcrow stands
    hyphen_end: bool                 # explicit line-end word division


def _is_token_char(ch: str) -> bool:
    cat = unicodedata.category(ch)
    return cat[0] in "LN" or ch in KEEP_SYMBOLS


def tokenize(text: str) -> TokenizedLine:
    s = unicodedata.normalize("NFD", text)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Cf")
    stripped = s.rstrip()
    hyphen_end = stripped.endswith(HYPHENS)
    tokens: list[str] = []
    breaks: list[int] = []
    cur: list[str] = []
    starts_par = False
    seen_token_char = False
    pending_break = False

    def flush():
        nonlocal cur
        if cur:
            tokens.append(unicodedata.normalize("NFC", "".join(cur)))
            cur = []

    for i, ch in enumerate(s):
        cat = unicodedata.category(ch)
        if cat[0] == "M":
            if cur:                      # attach to the current base
                cur.append(ch)
            continue                     # orphan mark: dropped
        if _is_token_char(ch):
            if not cur and pending_break and tokens:
                breaks.append(len(tokens))
            if not cur:
                pending_break = False
            cur.append(ch)
            seen_token_char = True
            continue
        if ch in ";:" and cur:
            base = next((c for c in reversed(cur) if unicodedata.category(c)[0] != "M"), "")
            nxt = s[i + 1] if i + 1 < len(s) else " "
            if base in ABBR_AFTER and not _is_token_char(nxt):
                cur.append(";")
                continue
        flush()
        if ch in PILCROWS:
            if not seen_token_char:
                starts_par = True
            else:
                pending_break = True
    flush()
    return TokenizedLine(tuple(tokens), starts_par, tuple(sorted(set(breaks))), hyphen_end)


def graphemes(token: str) -> list[str]:
    """Split a token into graphemes (base + combining marks), each returned in NFC."""
    out: list[list[str]] = []
    for ch in unicodedata.normalize("NFD", token):
        if unicodedata.category(ch)[0] == "M" and out:
            out[-1].append(ch)
        else:
            out.append([ch])
    return [unicodedata.normalize("NFC", "".join(g)) for g in out]


def first_grapheme(token: str) -> str:
    return graphemes(token)[0]


def last_grapheme(token: str) -> str:
    return graphemes(token)[-1]


def is_abbreviated_grapheme(g: str) -> bool:
    """True for a grapheme that carries an abbreviation: a combining mark, a modifier/superscript letter,
    a special medieval abbreviation letter (Latin Extended-D range A730-A7FF, e.g. ꝑ ꝓ ꝙ ꝯ ꝰ ꝫ), an enclosed number
    (ReF's rendering of its special abbreviation signs, e.g. ③), or one of the abbreviation signs ⁊ & ÷ ℥ ;."""
    d = unicodedata.normalize("NFD", g)
    if len(d) > 1 and any(unicodedata.category(c)[0] == "M" for c in d[1:]):
        return True
    base = d[0]
    if base in KEEP_SYMBOLS or base == ";":
        return True
    if unicodedata.category(base) == "Lm":
        return True
    if 0x2460 <= ord(base) <= 0x24FF:       # enclosed numbers: ReF renders its special abbreviation signs so
        return True
    return 0xA730 <= ord(base) <= 0xA7FF


class GraphemeCodec:
    """Bijective map grapheme <-> one private-use code point (U+F0000 upward), so that code written for
    one-character glyphs (t[0], t[-1], ord) works unchanged on medieval tokens."""

    BASE = 0xF0000

    def __init__(self, inventory: list[str]):
        inv = sorted(set(inventory))
        if len(inv) > 0xFFFD:
            raise ValueError("grapheme inventory too large")
        self.to_code = {g: chr(self.BASE + i) for i, g in enumerate(inv)}
        self.from_code = {c: g for g, c in self.to_code.items()}

    @classmethod
    def from_tokens(cls, tokens) -> "GraphemeCodec":
        inv: set[str] = set()
        for t in tokens:
            if t != UNK:
                inv.update(graphemes(t))
        return cls(sorted(inv))

    def encode(self, token: str) -> str:
        if token == UNK:
            return UNK
        return "".join(self.to_code[g] for g in graphemes(token))

    def decode(self, token: str) -> str:
        if token == UNK:
            return UNK
        return "".join(self.from_code[c] for c in token)
