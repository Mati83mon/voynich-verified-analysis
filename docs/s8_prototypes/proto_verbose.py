"""S8-B prototype (feasibility only, not registered data): can a homophonic SA solver break Naibbe at VMS length
when the token segmentation is known (oracle)?  Plaintext = LAT diplomatic manuscripts of parity 0, LM = parity 1."""
from __future__ import annotations

import csv
import random
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "/home/claude/work/voynich-verified-analysis")
from analysis.paths import CONTROLS
from controls import languages as L
from methods import substitution_solver as S
from methods.charlm import g_score, stream_from_words, train_kn
from tools.build_controls import load_naibbe_module

N_TR, N_TE = 19_136, 15_690
CHUNK = 60          # tokens per solver "word" (boundaries are rare -> ~unspaced stream)


def lat_dipl(parity: int) -> list[str]:
    path = CONTROLS / "diplomatic" / "lines.tsv"
    rows = [r for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t") if r and not r[0].startswith("#")]
    hdr = {k: i for i, k in enumerate(rows[0])}
    by = {}
    for r in rows[1:]:
        if r[hdr["lang"]] == "lat":
            by.setdefault(r[hdr["ms"]], []).append(r)
    out = []
    for i, ms in enumerate(sorted(by)):
        if i % 2 != parity:
            continue
        for r in sorted(by[ms], key=lambda r: (int(r[hdr["page_idx"]]), int(r[hdr["line_idx"]]))):
            out.extend(L.words_of(r[hdr["tokens"]], "LAT"))
    return out


def naibbe_truth(mod, words: list[str], seed: int):
    """Greshko's encryption, plus the true (role, morph, letter) decomposition of every token."""
    random.seed(seed)
    cleaned = mod.clean_line(" ".join(words))

    class Cap:
        def __init__(self):
            self.s = ""

        def write(self, x):
            self.s += x
    cap = Cap()
    toks = mod.encrypt_naibbe(cleaned, mod.naibbe_tables, mod.placeholder_to_glyph, use_78=False, pre_plaintext_file=cap)
    chunks = cap.s.split()
    assert len(chunks) == len(toks)
    g = mod.placeholder_to_glyph
    pre = {}
    suf = {}
    for code, gl in g.items():
        st, _, let = code.split("_")
        if st == "prefix":
            pre.setdefault(let, set()).add(gl)
        elif st == "suffix":
            suf.setdefault(let, set()).add(gl)
    truth = []
    for t, c in zip(toks, chunks):
        if len(c) == 1:
            truth.append([("U", t, c)])
        else:
            splits = [k for k in range(1, len(t)) if t[:k] in pre[c[0]] and t[k:] in suf[c[1]]]
            k = splits[0]
            truth.append([("P", t[:k], c[0]), ("S", t[k:], c[1])])
    return toks, truth, cleaned


def unspaced_lm(words: list[str], lang: str, chunk_letters: int = 90):
    s = "".join(words)
    alpha = {c: i + 1 for i, c in enumerate(L.alphabet(lang))}
    ids = [alpha[c] for c in s if c in alpha]
    parts = [ids[i:i + chunk_letters] for i in range(0, len(ids), chunk_letters)]
    return train_kn(stream_from_words([p for p in parts if p]), L.vocab_size(lang)), alpha


def main():
    mod = load_naibbe_module()
    pt = lat_dipl(0)
    lmw = lat_dipl(1)
    nlm = int(sys.argv[1]) if len(sys.argv) > 1 else len(lmw)
    lm, alpha = unspaced_lm(lmw[:nlm], "LAT")
    print("LM letters", sum(map(len, lmw[:nlm])))
    toks, truth, _ = naibbe_truth(mod, pt, 777)
    print("tokens", len(toks), "types", len(set(toks)))
    tr, te = truth[:N_TR], truth[N_TR:N_TR + N_TE]
    # the Naibbe alphabet is a-z with j->i, k->c, w->uu; LAT alphabet lacks j, v (v->u): map v->u for truth
    def lid(c):
        return alpha["u" if c == "v" else c]

    def units(part):
        flat = [f"{r}:{m}" for tok in part for (r, m, _) in tok]
        return [flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)]

    def letters(part):
        flat = [lid(c) for tok in part for (_, _, c) in tok]
        return [flat[i:i + CHUNK] for i in range(0, len(flat), CHUNK)]

    utr, ute = units(tr), units(te)
    print("units in TRAIN", len({u for w in utr for u in w}), "letters TRAIN", sum(map(len, utr)))
    for n_iter in (int(x) for x in (sys.argv[2:] or ["400000"])):
        t = time.time()
        res = S.solve(utr, lm, "V2", [11, 12], n_iter=n_iter)
        dec = S.decrypt(ute, res.key, "V2", S.most_frequent_letter(lm))
        acc = S.accuracy(dec, letters(te))
        print(f"n_iter={n_iter} acc_TEST={acc:.3f} G_TEST={g_score(lm, S.to_stream(dec)):.3f} "
              f"G_truth={g_score(lm, S.to_stream(letters(te))):.3f} time={time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
