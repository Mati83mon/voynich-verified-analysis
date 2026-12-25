"""Series 26 (registration R29, R29_SERIES26.md): glyph instances on six scanned pages and the annotation task list.

An *instance* is one glyph unit of one transliterated word, identified by line, word index and unit index. Only words
whose position in the line is certain are eligible (R29 §2):
  - paragraph text (IVTFF unit type P) on the six pages of series 25;
  - the word is neither the first nor the last item of the line, and both separators next to it are certain word
    breaks ('.'): uncertain spaces (','), tags and line edges make the word position unsure;
  - the word is plain EVA lower-case letters only (no '?', '*', rare glyph codes, alternatives, ligature braces);
  - the word has at least two glyph units.
Glyph units: 'cth', 'ckh', 'cph', 'cfh', 'ch', 'sh' are one unit each, every other letter is one unit.
Position: I = first unit, F = last unit, M = any other unit.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from analysis.corpus import _LOC_RE
from analysis.paths import ROOT
from analysis.stats import rng_for

PAGES = ("f58r", "f58v", "f103r", "f105r", "f107r", "f111r")
TRANSLIT = ROOT / "data" / "raw" / "ZL3b-n.txt"
MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
POSITIONS = ("I", "M", "F")

# R29 §3: six test contrasts (glyph, position A, position B) and three controls
CONTRASTS = {
    "C1_o_IM": (("o", "I"), ("o", "M")),
    "C2_y_IF": (("y", "I"), ("y", "F")),
    "C3_d_IM": (("d", "I"), ("d", "M")),
    "C4_l_IF": (("l", "I"), ("l", "F")),
    "C5_a_IM": (("a", "I"), ("a", "M")),
    "C6_ch_IM": (("ch", "I"), ("ch", "M")),
}
POSITIVE = {"KP_aM_oM": (("a", "M"), ("o", "M"))}
NEGATIVE = {"KN1_oM_split": "C1_o_IM", "KN2_yF_split": "C2_y_IF"}   # split the second class of that contrast
N_PER_CLASS = 60
N_DUPLICATES = 40
SEED_PREFIX = "R29"
REGISTERED_DESIGN_SHA256 = "00b16664b11b890232bfd9fa7e3591b7940077617848ea48ea5b0b07d89ce19c"   # R29 §2

# Scans: Beinecke MS 408, IIIF full size (manifest https://collections.library.yale.edu/manifests/2002046)
SCANS = {
    "f58r": ("https://collections.library.yale.edu/iiif/2/1006188", (2793, 3749),
             "2897cf3214d13176c9d708a9f4f9030752a50922271ade7286c0c2cd73b811fd"),
    "f58v": ("https://collections.library.yale.edu/iiif/2/1006189", (2986, 3769),
             "7319cd29982e6ac56192d02b8546a4b65aace9f2e65f3c782a1c019a94d3b3fc"),
    "f103r": ("https://collections.library.yale.edu/iiif/2/1006254", (2688, 3805),
              "28a65644ebf9a16dc41c073e6535117d924765fae6af474dbd1e3fe2b167beda"),
    "f105r": ("https://collections.library.yale.edu/iiif/2/1006258", (2662, 3771),
              "0401750e6d83ed74cd4fea79f99c2aba5e2c8dcd90ed0f2641be81c7b722e82f"),
    "f107r": ("https://collections.library.yale.edu/iiif/2/1006262", (2641, 3787),
              "eb97d7b784be55eaa92781031d3ccefc3e37f9eda41314a9ed996e711a041a58"),
    "f111r": ("https://collections.library.yale.edu/iiif/2/1006266", (2622, 3783),
              "12ea5325dcdc68d0ea9480bb369d1d95b4dc3accd1ff0d9b84beea8827cfdf31"),
}


def scan_url(page: str) -> str:
    return SCANS[page][0] + "/full/full/0/default.jpg"


def units(word: str) -> list[str]:
    out, i = [], 0
    while i < len(word):
        for u in MULTI:
            if word.startswith(u, i):
                out.append(u)
                i += len(u)
                break
        else:
            out.append(word[i])
            i += 1
    return out


@dataclass(frozen=True)
class Line:
    page: str
    line_id: str
    items: tuple[str, ...]          # words in reading order (raw spelling)
    seps: tuple[str, ...]           # separator after each item: '.', ',' or '|' (tag / line end)


@dataclass(frozen=True)
class Instance:
    page: str
    line_id: str
    word_index: int
    unit_index: int
    word: str
    glyph: str
    position: str

    @property
    def iid(self) -> str:
        return f"{self.line_id}#w{self.word_index}#u{self.unit_index}"


def split_line(txt: str) -> tuple[list[str], list[str]]:
    t = re.sub(r"<![^>]*>", "", txt)
    t = re.sub(r"<[^>]*>", "|", t)
    items: list[str] = []
    seps: list[str] = []
    for p in re.split(r"([.,|])", t):
        if p == "":
            continue
        if p in ".,|":
            if items and seps[-1] == "":
                seps[-1] = p
            continue
        if items and seps[-1] == "":           # two text chunks without a separator cannot happen in IVTFF
            raise ValueError(f"unseparated chunks in {txt!r}")
        items.append(p)
        seps.append("")
    seps = [s or "|" for s in seps]
    return items, seps


def load_lines() -> list[Line]:
    if not TRANSLIT.exists():
        raise FileNotFoundError(TRANSLIT)
    out = []
    with open(TRANSLIT, encoding="latin-1") as fh:
        for raw in fh:
            m = _LOC_RE.match(raw.rstrip("\n"))
            if not m:
                continue
            page, locus, unit, txt = m.groups()
            if page not in PAGES or len(unit) < 2 or unit[1] != "P":
                continue
            items, seps = split_line(txt)
            if items:
                out.append(Line(page, f"{page}.{locus}", tuple(items), tuple(seps)))
    if [p for p in PAGES if not any(ln.page == p for ln in out)]:
        raise RuntimeError("a page has no paragraph lines")
    return out


def instances(lines: list[Line]) -> list[Instance]:
    out = []
    for ln in lines:
        n = len(ln.items)
        for k, w in enumerate(ln.items):
            if k == 0 or k == n - 1:
                continue
            if ln.seps[k - 1] != "." or ln.seps[k] != ".":
                continue
            if not re.fullmatch(r"[a-z]+", w):
                continue
            u = units(w)
            if len(u) < 2:
                continue
            for j, g in enumerate(u):
                pos = "I" if j == 0 else ("F" if j == len(u) - 1 else "M")
                out.append(Instance(ln.page, ln.line_id, k, j, w, g, pos))
    return out


def by_cell(inst: list[Instance]) -> dict[tuple[str, str], dict[str, list[Instance]]]:
    cells: dict = defaultdict(lambda: defaultdict(list))
    for x in inst:
        cells[(x.glyph, x.position)][x.page].append(x)
    return cells


def quotas(avail_a: dict[str, int], avail_b: dict[str, int], n: int) -> dict[str, int]:
    """R29 §2: equal page quotas for both classes; round-robin over pages in PAGES order, one instance at a time,
    capped by the smaller availability on the page."""
    cap = {p: min(avail_a.get(p, 0), avail_b.get(p, 0)) for p in PAGES}
    q = {p: 0 for p in PAGES}
    total = 0
    while total < n:
        moved = False
        for p in PAGES:
            if total < n and q[p] < cap[p]:
                q[p] += 1
                total += 1
                moved = True
        if not moved:
            break
    return q


def _draw(pool: list[Instance], k: int, label: str) -> list[Instance]:
    if k > len(pool):
        raise ValueError(f"{label}: need {k}, have {len(pool)}")
    pool = sorted(pool, key=lambda x: x.iid)
    idx = rng_for(label).choice(len(pool), size=k, replace=False)
    return [pool[int(i)] for i in sorted(idx)]


def sample_pair(cells, name: str, a: tuple[str, str], b: tuple[str, str], n: int = N_PER_CLASS):
    q = quotas({p: len(v) for p, v in cells[a].items()}, {p: len(v) for p, v in cells[b].items()}, n)
    sa, sb = [], []
    for p in PAGES:
        if q[p]:
            sa += _draw(cells[a][p], q[p], f"{SEED_PREFIX}|{name}|A|{p}")
            sb += _draw(cells[b][p], q[p], f"{SEED_PREFIX}|{name}|B|{p}")
    return sa, sb, q


def split_halves(xs: list[Instance], name: str) -> tuple[list[Instance], list[Instance]]:
    """R29 §3: page-stratified random halves (per page: seeded shuffle, alternate assignment)."""
    a, b = [], []
    for p in PAGES:
        grp = sorted((x for x in xs if x.page == p), key=lambda x: x.iid)
        order = rng_for(f"{SEED_PREFIX}|{name}|{p}").permutation(len(grp))
        for r, i in enumerate(order):
            (a if r % 2 == 0 else b).append(grp[int(i)])
    return a, b


def design() -> dict:
    """Every comparison of R29 §3 with its two instance lists, plus the annotation queue (R29 §4)."""
    lines = load_lines()
    cells = by_cell(instances(lines))
    comps: dict[str, dict] = {}
    for name, (a, b) in {**CONTRASTS, **POSITIVE}.items():
        sa, sb, q = sample_pair(cells, name, a, b)
        comps[name] = {"kind": "test" if name in CONTRASTS else "positive", "A": a, "B": b,
                       "a": [x.iid for x in sa], "b": [x.iid for x in sb], "quotas": q}
    for name, src in NEGATIVE.items():
        pool = {x.iid: x for x in instances(lines)}
        xs = [pool[i] for i in comps[src]["b"]]
        ha, hb = split_halves(xs, name)
        comps[name] = {"kind": "negative", "A": CONTRASTS[src][1], "B": CONTRASTS[src][1], "source": src,
                       "a": [x.iid for x in ha], "b": [x.iid for x in hb]}
    every = {x.iid: x for x in instances(lines)}
    needed = sorted({i for c in comps.values() for i in c["a"] + c["b"]})
    order = rng_for(f"{SEED_PREFIX}|QUEUE").permutation(len(needed))
    queue = [needed[int(i)] for i in order]
    half = len(queue) // 2
    first, second = queue[:half], queue[half:]
    dup_src = sorted(rng_for(f"{SEED_PREFIX}|DUP").choice(len(first), size=N_DUPLICATES, replace=False).tolist())
    dups = [first[i] for i in dup_src]
    tail = second + [("DUP", d) for d in dups]
    perm = rng_for(f"{SEED_PREFIX}|DUPPOS").permutation(len(tail))
    mixed: list = [None] * len(tail)
    for slot, src in zip(perm, tail):
        mixed[int(slot)] = src
    tasks = []
    for k, item in enumerate(first + mixed):
        iid, dup_of = (item[1], item[1]) if isinstance(item, tuple) else (item, None)
        x = every[iid]
        tasks.append({"task": f"T{k + 1:04d}", "iid": iid, "dup_of_iid": dup_of, "page": x.page,
                      "line_id": x.line_id, "word_index": x.word_index, "unit_index": x.unit_index,
                      "word": x.word, "units": units(x.word), "glyph": x.glyph})
    for c in comps.values():
        c["A"], c["B"] = list(c["A"]), list(c["B"])
    return {"lines": [{"page": ln.page, "line_id": ln.line_id, "items": list(ln.items), "seps": list(ln.seps)}
                      for ln in lines],
            "comparisons": comps, "tasks": tasks,
            "scans": {p: {"url": scan_url(p), "width": w, "height": h, "sha256": s}
                      for p, (_, (w, h), s) in SCANS.items()}}


def design_json() -> str:
    return json.dumps(design(), ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def design_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def availability() -> dict:
    cells = by_cell(instances(load_lines()))
    out = {}
    for name, (a, b) in {**CONTRASTS, **POSITIVE}.items():
        q = quotas({p: len(v) for p, v in cells[a].items()}, {p: len(v) for p, v in cells[b].items()}, N_PER_CLASS)
        out[name] = {"A_per_page": {p: len(cells[a].get(p, [])) for p in PAGES},
                     "B_per_page": {p: len(cells[b].get(p, [])) for p in PAGES},
                     "quotas": q, "n_per_class": sum(q.values())}
    return out


def cell_counts() -> dict:
    c = Counter((x.glyph, x.position) for x in instances(load_lines()))
    return {f"{g}_{p}": n for (g, p), n in sorted(c.items())}
