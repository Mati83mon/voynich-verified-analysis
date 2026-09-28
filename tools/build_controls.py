"""Build the pre-registered control corpora in data/controls/ (deterministic).

LAT-R  Gesta Romanorum + Apicius, relined with VMS TRAIN line/paragraph size distributions (seed 101)
LAT-P  Pliny NH XVI with the printed edition's line breaks; paragraphs = chapters
ITA-V  Dante, Commedia: line = verse, paragraph = tercet
NAI-P  Greshko's published Naibbe ciphertext of NH XVI (line = printed line)
NAI-V  Naibbe (Greshko's paper-version code, seed 2025) applied verse by verse to the Commedia
NAI-R  Naibbe (seed 2026) applied to the LAT-R stream, ciphertext relined like VMS TRAIN (seed 102)

Also writes the two VMS-derived negative controls for inspection (NULL-SHUF, BANANA of VMS TEST)
and data/controls/CONTROLS_SHA256SUMS.

Run:  python -m tools.build_controls
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.controls import banana, reline, shuffle_within_lines, vms, vms_length_distributions  # noqa: E402
from analysis.corpus import lines_from_token_lists, write_line_file, describe  # noqa: E402
from analysis.paths import CONTROL_SOURCES, CONTROLS, THIRD_PARTY, require, sha256, verify_hashes  # noqa: E402

NAV = ("The Latin Library", "The Classics Page", "Medieval Latin", "Christian Latin", "Neo-Latin")
N_DANTE_VERSES_FOR_NAIBBE = 2400   # ~ 45-50k ciphertext tokens, comparable to the VMS paragraph text
N_DANTE_VERSES_PLAIN = 6000


def latin_words(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
    text = text.replace("æ", "ae").replace("œ", "oe").replace("j", "i").replace("v", "u")
    return re.findall(r"[a-z]+", text)


def italian_words(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
    text = text.replace("’", " ").replace("'", " ").replace("j", "i")
    return re.findall(r"[a-z]+", text)


def load_naibbe_module():
    """Import Greshko's naibbe.py unchanged. It reads its tables relative to the cwd at import time."""
    base = THIRD_PARTY / "naibbe"
    require(base / "references" / "naibbe_tables.csv")
    spec = importlib.util.spec_from_file_location("naibbe_greshko", require(base / "naibbe_greshko.py"))
    mod = importlib.util.module_from_spec(spec)
    cwd = os.getcwd()
    try:
        os.chdir(base)
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(mod)
    finally:
        os.chdir(cwd)
    return mod


def naibbe_encrypt_line(mod, text: str) -> list[str]:
    cleaned = mod.clean_line(text)
    if not cleaned:
        return []
    return mod.encrypt_naibbe(cleaned, mod.naibbe_tables, mod.placeholder_to_glyph, use_78=False)


# ----------------------------------------------------------------------------------------------
def build_lat_r(line_lengths, para_sizes):
    words = []
    for name in ("latin_gesta_romanorum.txt", "latin_apicius.txt"):
        for raw in require(CONTROL_SOURCES / name).read_text(encoding="utf-8", errors="replace").splitlines():
            if any(n in raw for n in NAV):
                continue
            words.extend(latin_words(raw))
    rng = np.random.default_rng(101)
    return reline(words, line_lengths, para_sizes, rng, name="LAT-R", doc_prefix="latr"), words


def build_lat_p():
    paras, cur = [], []
    for raw in require(CONTROL_SOURCES / "latin_pliny_nh16_printed_lines.txt").read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or re.fullmatch(r"[0-9IVXLC]+\.?", s):
            if cur:
                paras.append(cur)
                cur = []
            continue
        toks = latin_words(s)
        if toks:
            cur.append(toks)
    if cur:
        paras.append(cur)
    return lines_from_token_lists("LAT-P", paras, doc="nh16")


def dante_tercets(max_verses: int) -> list[list[str]]:
    """Verse lines grouped into tercets (blank-line separated), headings removed."""
    groups, cur, n = [], [], 0
    for raw in require(CONTROL_SOURCES / "italian_dante_commedia.txt").read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or re.fullmatch(r"(INFERNO|PURGATORIO|PARADISO|Inferno|Purgatorio|Paradiso|Canto [IVXLC]+)", s):
            if cur:
                groups.append(cur)
                cur = []
            continue
        cur.append(s)
        n += 1
        if n >= max_verses:
            break
    if cur:
        groups.append(cur)
    return groups


def build_ita_v():
    paras = [[italian_words(v) for v in g] for g in dante_tercets(N_DANTE_VERSES_PLAIN)]
    paras = [[l for l in p if l] for p in paras]
    return lines_from_token_lists("ITA-V", [p for p in paras if p], doc="commedia")


def build_nai_p():
    paras, cur = [], []
    for raw in require(CONTROL_SOURCES / "naibbe_greshko_nathist16_ciphertext.txt").read_text(encoding="utf-8").splitlines():
        toks = raw.split()
        if not toks:
            if cur:
                paras.append(cur)
                cur = []
            continue
        cur.append(toks)
    if cur:
        paras.append(cur)
    return lines_from_token_lists("NAI-P", paras, doc="nh16cipher")


def build_nai_v(mod):
    random.seed(2025)
    paras = []
    for g in dante_tercets(N_DANTE_VERSES_FOR_NAIBBE):
        p = [naibbe_encrypt_line(mod, v) for v in g]
        p = [l for l in p if l]
        if p:
            paras.append(p)
    return lines_from_token_lists("NAI-V", paras, doc="commedia_cipher")


def build_nai_r(mod, lat_words, line_lengths, para_sizes):
    random.seed(2026)
    cipher = naibbe_encrypt_line(mod, " ".join(lat_words))
    rng = np.random.default_rng(102)
    return reline(cipher, line_lengths, para_sizes, rng, name="NAI-R", doc_prefix="nair")


def main() -> None:
    verify_hashes()
    train = vms("train")
    line_lengths, para_sizes = vms_length_distributions(train)
    mod = load_naibbe_module()

    lat_r, lat_words = build_lat_r(line_lengths, para_sizes)
    corpora = {
        "lat_r.tsv": (lat_r, "LAT-R: Gesta Romanorum + Apicius relined with VMS TRAIN line/paragraph sizes, seed 101"),
        "lat_p.tsv": (build_lat_p(), "LAT-P: Pliny NH XVI, printed line breaks, paragraphs = chapters"),
        "ita_v.tsv": (build_ita_v(), f"ITA-V: Dante Commedia, first {N_DANTE_VERSES_PLAIN} verses, line = verse, paragraph = tercet"),
        "nai_p.tsv": (build_nai_p(), "NAI-P: Greshko's published Naibbe ciphertext of NH XVI (commit f2675ec)"),
        "nai_v.tsv": (build_nai_v(mod), f"NAI-V: Naibbe (Greshko naibbe.py, seed 2025) verse by verse, first {N_DANTE_VERSES_FOR_NAIBBE} verses of the Commedia"),
        "nai_r.tsv": (build_nai_r(mod, lat_words, line_lengths, para_sizes), "NAI-R: Naibbe (seed 2026) of the LAT-R stream, relined with VMS TRAIN sizes, seed 102"),
    }
    test = vms("test")
    corpora["vms_test_null_shuf.tsv"] = (shuffle_within_lines(test, np.random.default_rng(103), "NULL-SHUF"),
                                         "NULL-SHUF: VMS TEST (ZL3b) with tokens shuffled within each line, seed 103 (inspection copy)")
    corpora["vms_test_banana.tsv"] = (banana(test, np.random.default_rng(104), "BANANA"),
                                      "BANANA: VMS TEST (ZL3b) with every token replaced by a random glyph string of equal length, seed 104 (inspection copy)")
    lines = []
    for fname, (corp, header) in corpora.items():
        write_line_file(corp, CONTROLS / fname, header)
        d = describe(corp)
        print(f"{fname:26s} {d}")
        lines.append(f"{sha256(CONTROLS / fname)}  data/controls/{fname}")
    (CONTROLS / "CONTROLS_SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
