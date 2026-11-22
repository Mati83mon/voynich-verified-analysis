"""A5. Character/word entropy and n-gram profile of the Voynich text vs. competing generators.

All metrics are computed on equal-size windows (N_WIN word tokens, non-overlapping, up to MAX_WIN
windows per text) so that size-dependent statistics (TTR, conditional entropies) are comparable.

Texts
  VMS: ZL3b all, Currier A, Currier B; IT2a all (second transcriber)
  Latin: medieval prose (Albertanus 13th c. + Gesta Romanorum 14th c.), Apicius (recipes), Pliny NH 16 (botany)
  Latin-stem5: medieval Latin with every word truncated to 5 letters (proxy for a telegraphic,
               lemma-like 'nomenklator' stream, the form the project claims the MS encodes)
  Italian: Dante, Commedia (14th c.)
  Naibbe: Greshko's own Pliny-16 ciphertext + audit runs on medieval Latin, Apicius, Dante
  Null generators: i.i.d. characters with VMS letter + word-length distributions ("random");
                   VMS words in random order ("word-shuffle", i.e. a bag-of-words / table hoax)
Metrics
  h1, h2        character unigram entropy and conditional entropy H(c_n | c_n-1) incl. word space
  wlen, wlen_sd mean / sd word length
  ttr, hapax    type-token ratio and share of hapax types at N_WIN
  Hw, Hw_cond   word unigram entropy, conditional word entropy H(w_n | w_n-1)
  MI_excess     [Hw - Hw_cond] minus the same quantity after shuffling words within the window
                (bias-corrected word-to-word dependence)
  zipf_s, zipf_r2  least-squares slope and R^2 of log f vs log rank (all ranks)
  top1, rep     share of most frequent word, share of adjacent identical-word repeats
"""
from __future__ import annotations

import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import (conditional_entropy, entropy, load_corpus, load_ivtff, load_naibbe, md_table,  # noqa: E402
                          write_json, RESULTS)

N_WIN = 7000
MAX_WIN = 5
SEED = 2026
METRICS = ["h1", "h2", "h2_over_h1", "wlen", "wlen_sd", "ttr", "hapax", "Hw", "Hw_cond", "MI_excess",
           "zipf_s", "zipf_r2", "top1", "rep"]
NAV = {"the", "latin", "library", "classics", "page", "christian", "medieval", "neo", "misc"}


def metrics(words: list[str], rng: random.Random) -> dict:
    chars = " ".join(words)
    c1 = Counter(chars)
    pairs = Counter(zip(chars, chars[1:]))
    firsts = Counter(chars[:-1])
    h1 = entropy(c1)
    h2 = conditional_entropy(pairs, firsts)
    lens = np.array([len(w) for w in words])
    wc = Counter(words)
    Hw = entropy(wc)
    wp = Counter(zip(words, words[1:]))
    Hc = conditional_entropy(wp, Counter(words[:-1]))
    sh = words[:]
    rng.shuffle(sh)
    Hc_sh = conditional_entropy(Counter(zip(sh, sh[1:])), Counter(sh[:-1]))
    freqs = np.array(sorted(wc.values(), reverse=True), dtype=float)
    r = np.arange(1, len(freqs) + 1, dtype=float)
    lx, ly = np.log10(r), np.log10(freqs)
    slope, icpt = np.polyfit(lx, ly, 1)
    pred = slope * lx + icpt
    r2 = 1 - ((ly - pred) ** 2).sum() / ((ly - ly.mean()) ** 2).sum()
    return {
        "h1": h1, "h2": h2, "h2_over_h1": h2 / h1, "wlen": float(lens.mean()), "wlen_sd": float(lens.std()),
        "ttr": len(wc) / len(words), "hapax": sum(1 for v in wc.values() if v == 1) / len(wc),
        "Hw": Hw, "Hw_cond": Hc, "MI_excess": (Hw - Hc) - (Hw - Hc_sh),
        "zipf_s": float(-slope), "zipf_r2": float(r2),
        "top1": wc.most_common(1)[0][1] / len(words),
        "rep": sum(1 for a, b in zip(words, words[1:]) if a == b) / (len(words) - 1),
    }


def windows(words: list[str]) -> list[list[str]]:
    n = min(MAX_WIN, len(words) // N_WIN)
    if n == 0:
        raise RuntimeError(f"text shorter than one window ({len(words)} < {N_WIN})")
    step = len(words) // n
    return [words[i * step: i * step + N_WIN] for i in range(n)]


def random_like(ref: list[str], n: int, rng: random.Random) -> list[str]:
    letters = Counter("".join(ref))
    L, W = list(letters), np.array(list(letters.values()), dtype=float)
    W /= W.sum()
    lens = [len(w) for w in ref]
    nprng = np.random.default_rng(rng.randrange(1 << 30))
    out = []
    for _ in range(n):
        k = lens[rng.randrange(len(lens))]
        out.append("".join(nprng.choice(L, size=k, p=W)))
    return out


def monkey_like(ref: list[str], n: int, rng: random.Random) -> list[str]:
    """Li (1992) 'random typing': i.i.d. letters (VMS letter distribution) + a space symbol whose
    probability gives the VMS mean word length. Produces Zipf-like rank-frequency curves."""
    letters = Counter("".join(ref))
    L = list(letters) + [" "]
    W = np.array(list(letters.values()), dtype=float)
    mean_len = np.mean([len(w) for w in ref])
    p_space = 1.0 / (mean_len + 1.0)
    W = np.append(W / W.sum() * (1 - p_space), p_space)
    nprng = np.random.default_rng(rng.randrange(1 << 30))
    out: list[str] = []
    while len(out) < n:
        chunk = "".join(nprng.choice(L, size=200000, p=W))
        out.extend(w for w in chunk.split(" ") if w)
    return out[:n]


def texts() -> dict[str, list[str]]:
    rng = random.Random(SEED)
    zl, it = load_ivtff("ZL3b-n.txt"), load_ivtff("IT2a-n.txt")
    vms = zl.tokens()
    vA = [t for f in zl.folios if zl.language(f) == "A" for t in zl.folios[f]]
    vB = [t for f in zl.folios if zl.language(f) == "B" for t in zl.folios[f]]
    lat_med = [t for t in load_corpus("latin_albertanus.txt", True) + load_corpus("latin_gesta_romanorum.txt", True) if t not in NAV]
    shuffled = vms[:]
    rng.shuffle(shuffled)
    T = {
        "VMS ZL3b (all)": vms,
        "VMS Currier A": vA,
        "VMS Currier B": vB,
        "VMS IT2a (all)": it.tokens(),
        "Latin medieval prose": lat_med,
        "Latin Apicius (recipes)": [t for t in load_corpus("latin_apicius.txt", True) if t not in NAV],
        "Latin Pliny NH16 (botany)": load_corpus("latin_pliny_nh16.txt", True),
        "Latin medieval stem5 (telegraphic proxy)": [t[:5] for t in lat_med],
        "Italian Dante": load_corpus("italian_dante_commedia.txt", False),
        "Naibbe (Greshko) Pliny16": load_naibbe("naibbe_greshko_nathist16.txt"),
        "Naibbe (audit) Latin medieval": load_naibbe("naibbe_audit_latin_medieval.txt"),
        "Naibbe (audit) Apicius": load_naibbe("naibbe_audit_latin_apicius.txt"),
        "Naibbe (audit) Dante": load_naibbe("naibbe_audit_italian_dante.txt"),
        "Random chars (VMS letter+length dist.)": random_like(vms, N_WIN * MAX_WIN, rng),
        "Monkey typing, Li 1992 (VMS letters)": monkey_like(vms, N_WIN * MAX_WIN, rng),
        "VMS word-shuffle (bag-of-words)": shuffled,
    }
    return T


def main() -> dict:
    rng = random.Random(SEED)
    T = texts()
    table = {}
    for name, words in T.items():
        ws = windows(words)
        ms = [metrics(w, rng) for w in ws]
        table[name] = {"n_tokens": len(words), "n_windows": len(ws),
                       **{m: float(np.mean([x[m] for x in ms])) for m in METRICS},
                       **{m + "_sd": float(np.std([x[m] for x in ms])) for m in METRICS}}
    # standardized distance of each reference profile from VMS (ZL3b all), per metric group
    ref = table["VMS ZL3b (all)"]
    sds = {m: np.std([table[k][m] for k in table]) or 1.0 for m in METRICS}
    groups = {"character-level": ["h1", "h2", "h2_over_h1", "wlen", "wlen_sd"],
              "word-level": ["ttr", "hapax", "Hw", "Hw_cond", "MI_excess", "top1", "rep"],
              "all": METRICS}
    dist = {}
    for k, v in table.items():
        dist[k] = {g: float(math.sqrt(sum(((v[m] - ref[m]) / sds[m]) ** 2 for m in ms) / len(ms))) for g, ms in groups.items()}
    # alphabet-independent shape comparisons against VMS ZL3b
    def wl_dist(words):
        c = Counter(min(len(w), 15) for w in words)
        n = sum(c.values())
        return np.array([c[i] / n for i in range(1, 16)])

    def bigram_curve(words, k=150):
        chars = " ".join(words)
        c = Counter(zip(chars, chars[1:]))
        n = sum(c.values())
        v = np.array(sorted((x / n for x in c.values()), reverse=True)[:k])
        return np.pad(v, (0, k - len(v)))

    def jsd(p, q):
        m = 0.5 * (p + q)
        def kl(a, b):
            mask = a > 0
            return float((a[mask] * np.log2(a[mask] / b[mask])).sum())
        return 0.5 * kl(p, m) + 0.5 * kl(q, m)

    vms_w = T["VMS ZL3b (all)"]
    ref_wl, ref_bg = wl_dist(vms_w), bigram_curve(vms_w[:N_WIN * MAX_WIN])
    shape = {}
    for k, words in T.items():
        shape[k] = {"wordlen_JSD_bits": jsd(ref_wl, wl_dist(words)),
                    "sorted_char_bigram_L1": float(np.abs(ref_bg - bigram_curve(words[:N_WIN * MAX_WIN])).sum())}
    out = {"N_WIN": N_WIN, "table": table, "distance_to_VMS": dist, "shape_vs_VMS": shape}
    write_json(out, "a5_entropy_ngrams.json")
    rows = [{"text": k, **{m: v[m] for m in METRICS}} for k, v in table.items()]
    md = f"# A5 — Entropy / n-gram profile (windows of {N_WIN} tokens, mean over up to {MAX_WIN} windows)\n\n"
    md += md_table(rows, ["text"] + METRICS, {m: ".3f" for m in METRICS})
    md += "\n\n## Standardized RMS distance to VMS ZL3b (all)\n\n"
    md += md_table([{"text": k, **v} for k, v in sorted(dist.items(), key=lambda kv: kv[1]["all"])],
                   ["text", "character-level", "word-level", "all"], {"character-level": ".2f", "word-level": ".2f", "all": ".2f"})
    md += "\n\n## Alphabet-independent shape distances to VMS ZL3b (word-length JSD; L1 between sorted char-bigram probability curves)\n\n"
    md += md_table([{"text": k, **v} for k, v in sorted(shape.items(), key=lambda kv: kv[1]["wordlen_JSD_bits"])],
                   ["text", "wordlen_JSD_bits", "sorted_char_bigram_L1"], {"wordlen_JSD_bits": ".4f", "sorted_char_bigram_L1": ".3f"})
    (RESULTS / "a5_entropy_ngrams.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
    print((RESULTS / "a5_entropy_ngrams.md").read_text())
