"""H11: blind test of a word -> section "dictionary" against frequency-matched random dictionaries.

This is the only test in the repository that touches word "meaning", and only in the weak distributional
sense: does knowing a word predict which manuscript section (herbal / balneological / recipes) it comes from,
on folios never used to build the dictionary? It says nothing about what any word means.

Population: Currier language B folios, sections H, B, S (IVTFF $I).
TRAIN: share_s(w) = (c_s(w)/N_s) / sum_s' (c_s'(w)/N_s'); types with >= 5 tokens and max share >= 0.8 form
the dictionary w -> argmax_s.
TEST: accuracy = fraction of TEST tokens covered by the dictionary whose folio section equals the entry's label.
Controls (rule 3 of the brief): 1000 random dictionaries - each entry replaced by a random TRAIN type from the
same log2 frequency bin, same label; and 1000 permutations of section labels across TEST folios.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict

import numpy as np

from analysis.corpus import UNK, Corpus
from analysis.paths import CONTROLS, write_json
from analysis.stats import perm_p, rng_for

SECTIONS = ("H", "B", "S")
MIN_COUNT = 5
MIN_SHARE = 0.8
N_RANDOM = 1000


def restrict(corpus: Corpus, hand: str | None = None) -> Corpus:
    return corpus.filter(lambda ln: ln.language == "B" and ln.section in SECTIONS and (hand is None or ln.hand == hand),
                         name=corpus.name + ("" if hand is None else f"|hand{hand}"))


def section_counts(corpus: Corpus) -> tuple[dict[str, Counter], Counter]:
    per = {s: Counter() for s in SECTIONS}
    for ln in corpus.lines:
        per[ln.section].update(w for w in ln.tokens if w != UNK)
    total = Counter()
    for c in per.values():
        total.update(c)
    return per, total


def build_lexicon(train: Corpus, sections=SECTIONS) -> dict[str, str]:
    per, total = section_counts(train)
    N = {s: sum(per[s].values()) for s in sections}
    if any(v == 0 for v in N.values()):
        raise ValueError(f"empty section in TRAIN: {N}")
    lex = {}
    for w, n in total.items():
        if n < MIN_COUNT:
            continue
        rates = {s: per[s][w] / N[s] for s in sections}
        z = sum(rates.values())
        s_best = max(rates, key=rates.get)
        if rates[s_best] / z >= MIN_SHARE:
            lex[w] = s_best
    return lex


def accuracy(lex: dict[str, str], tokens: list[tuple[str, str]]) -> tuple[float, int]:
    cov = [(w, s) for w, s in tokens if w in lex]
    if not cov:
        return float("nan"), 0
    return sum(1 for w, s in cov if lex[w] == s) / len(cov), len(cov)


def _tokens(corpus: Corpus) -> list[tuple[str, str]]:
    return [(w, ln.section) for ln in corpus.lines for w in ln.tokens if w != UNK]


def random_lexicons(lex: dict[str, str], train: Corpus, rng: np.random.Generator,
                    n: int) -> tuple[list[dict[str, str]], float]:
    """Frequency-matched random dictionaries. Each entry is replaced by an unused TRAIN type from the same
    floor(log2 count) bin; when that bin is exhausted, from the nearest bin with unused types
    (b+1, b-1, b+2, ...; amendment R4 removed the original limit of 4 bins). Returns the dictionaries and the fraction of entries that needed a neighbouring bin."""
    _, total = section_counts(train)
    bins: dict[int, list[str]] = defaultdict(list)
    for w, c in total.items():
        if w not in lex:
            bins[int(math.floor(math.log2(c)))].append(w)
    for b in bins:
        bins[b].sort()
    entries = sorted(lex.items())
    out = []
    widened = 0
    for _ in range(n):
        used: set[str] = set()
        rl = {}
        for w, s in entries:
            b0 = int(math.floor(math.log2(total[w])))
            cand = None
            for d in sorted({b - b0 for b in bins}, key=lambda x: (abs(x), -x)):
                pool = bins.get(b0 + d, [])
                if not pool:
                    continue
                for _ in range(20):  # rejection sampling; the exact fallback below keeps the draw uniform
                    c = pool[rng.integers(len(pool))]
                    if c not in used:
                        cand = c
                        break
                if cand is None:
                    free = [c for c in pool if c not in used]
                    if free:
                        cand = free[rng.integers(len(free))]
                if cand is not None:
                    widened += d != 0
                    break
            if cand is None:
                raise ValueError(f"no unused candidate left for {w} in any frequency bin")
            used.add(cand)
            rl[cand] = s
        out.append(rl)
    return out, widened / max(1, n * len(entries))


def label_permutation(lex: dict[str, str], test: Corpus, rng: np.random.Generator, n: int) -> np.ndarray:
    folios = sorted({ln.folio for ln in test.lines})
    sec = {ln.folio: ln.section for ln in test.lines}
    labels = np.array([sec[f] for f in folios])
    by_folio = defaultdict(list)
    for ln in test.lines:
        by_folio[ln.folio].extend(w for w in ln.tokens if w != UNK)
    accs = np.empty(n)
    for i in range(n):
        perm = dict(zip(folios, rng.permutation(labels)))
        toks = [(w, perm[f]) for f in folios for w in by_folio[f]]
        accs[i] = accuracy(lex, toks)[0]
    return accs


def run(train_full: Corpus, test_full: Corpus, n_random: int = N_RANDOM, hand: str | None = None,
        save_examples: bool = False) -> dict:
    train, test = restrict(train_full, hand), restrict(test_full, hand)
    secs = tuple(s for s in SECTIONS if any(ln.section == s for ln in train.lines)
                 and any(ln.section == s for ln in test.lines))
    if len(secs) < 2:
        raise ValueError(f"fewer than two sections available for hand={hand}")
    train = train.filter(lambda ln: ln.section in secs)
    test = test.filter(lambda ln: ln.section in secs)
    lex = build_lexicon(train, secs)
    rng = rng_for(f"H11|{train.name}|{test.name}|{hand}")
    acc_test, cov_test = accuracy(lex, _tokens(test))
    acc_train, cov_train = accuracy(lex, _tokens(train))
    rls, widened = random_lexicons(lex, train, rng, n_random)
    rand_test = np.array([accuracy(r, _tokens(test))[0] for r in rls])
    rand_train = np.array([accuracy(r, _tokens(train))[0] for r in rls])
    perm = label_permutation(lex, test, rng, n_random)
    n_folios = {s: len({ln.folio for ln in test.lines if ln.section == s}) for s in secs}
    tok_share = Counter(s for _, s in _tokens(test))
    majority = max(tok_share.values()) / sum(tok_share.values())
    if save_examples:
        write_json({"note": "first 20 of the frequency-matched random dictionaries used in H11; the full set is "
                            "regenerated deterministically by analysis/h11_section_lexicon.py",
                    "real_dictionary_size": len(lex), "random_dictionaries": rls[:20]},
                   CONTROLS / "random_dictionaries" / f"h11_{test_full.name.replace(':', '_')}.json")
    hands = defaultdict(Counter)
    for ln in train.lines + test.lines:
        hands[ln.section][ln.hand] += 1
    return {"train": train.name, "test": test.name, "hand": hand, "sections": secs,
            "dictionary_size": len(lex), "dictionary_by_section": dict(Counter(lex.values())),
            "train_accuracy": acc_train, "train_tokens_covered": cov_train,
            "train_random_mean": float(np.nanmean(rand_train)),
            "test_accuracy": acc_test, "test_tokens_covered": cov_test,
            "test_random_mean": float(np.nanmean(rand_test)), "test_random_q99": float(np.nanquantile(rand_test, 0.99)),
            "p_vs_random": perm_p(acc_test, rand_test, "greater"), "random_entries_from_neighbour_bin": widened,
            "label_perm_mean": float(np.nanmean(perm)), "p_vs_label_perm": perm_p(acc_test, perm, "greater"),
            "test_folios_per_section": n_folios, "majority_token_share": majority,
            "lines_per_section_by_hand": {s: dict(c) for s, c in hands.items()},
            "example_entries": sorted(lex.items(), key=lambda kv: kv[0])[:25]}
