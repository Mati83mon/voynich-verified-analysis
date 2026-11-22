"""A4. Does the dictionary carry *meaning* when applied to the real text?  Three falsification tests,
each against a permutation null in which the same Latin glosses are randomly re-assigned to the
same attested Voynich keys (coverage, key frequencies and positions are therefore held fixed).

S1  Latin coherence of decoded adjacent word pairs: mean interpolated bigram association of 5-letter
    stems in a Latin reference corpus. A correct word-for-word code must beat random re-assignment
    (sensitivity verified with a positive control on held-out Latin).
S2  Illustration consistency: glosses tagged ASTRO / BOTANIC / RECIPE / THEOLOGY must be enriched
    in the manuscript sections whose drawings match (A,Z,C / H,P / S,P,B / none).
S3  Nomenklator frequency prediction: under 1 Voynich word = 1 Latin word, frequent Voynich words must
    map to frequent Latin words (Spearman rho of log-frequencies).

S1 is also run separately on folios the project transcribed with LLMs (in-sample) and on all
other folios (out-of-sample).
"""
from __future__ import annotations

import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import (latin_corpus, load_dictionary, load_ivtff, md_table, repo_root,  # noqa: E402
                          write_json, RESULTS, is_placeholder)

N_PERM = 2000
STEM = 5

IN_SAMPLE_STEMS = ["1r", "1v", "2r", "3r", "4r", "16r", "26r", "33v", "41r", "46r", "51r", "57v", "58r", "58v",
                   "65r", "65v", "66r", "66v", "67r", "67v", "68r", "68v", "69r", "69v", "70r", "70v", "71r", "71v",
                   "72r", "72v", "73r", "73v", "75r", "75v", "76r", "76v", "77r", "77v", "78r", "78v", "79r", "79v",
                   "82r", "103r", "108r", "108v", "111r", "111v", "112r", "112v", "113r", "113v", "114r", "114v",
                   "115r", "115v", "116r", "116v"]

LEXICON = {
    "ASTRO": "aer aeris stell sol solis sole luna lunae cael cael signu signa plane astr mens hora tempu dies nox noct "
             "uent zodia orien occid firma sidus sider",
    "BOTANIC": "herba radix radic foliu folia flos flore semen semin arbor plant corte fruct ramus rami succu lign "
               "gramen germe",
    "RECIPE": "coque coqui decoq dare datis da dat oleum olei aqua aquae misce mixtu pului ungue extra recip speci "
              "sal mel uinum calef tere trit distil decoc infun sirup",
    "THEOLOGY": "deus dei deos deoru homo homin anima anim rex reges regum regis ciuit lex legis domin sanct eccle "
                "uerbu uerbum pecca gratia",
}
EXPECTED_SECTIONS = {"ASTRO": {"A", "Z", "C"}, "BOTANIC": {"H", "P"}, "RECIPE": {"S", "P", "B"}, "THEOLOGY": set()}


def norm(w: str) -> str:
    return w.lower().replace("j", "i").replace("v", "u")


def gloss_words(value: str) -> list[str]:
    return [norm(w) for w in re.findall(r"[A-Za-z]+", value)]


def stem(w: str) -> str:
    return w[:STEM]


def tag_of(value: str) -> str | None:
    ws = gloss_words(value)
    for tag, keys in LEXICON.items():
        for k in keys.split():
            if any(w.startswith(k) for w in ws):
                return tag
    return None


class LatinCooc:
    """Directional adjacent-bigram model of the Latin reference corpus on 5-letter stems.

    Association score = log2 P_int(b|a) - log2 P(b) with Jelinek-Mercer interpolation
    P_int(b|a) = LAMBDA * c(a b)/c(a) + (1-LAMBDA) * P(b); an unseen pair scores log2(1-LAMBDA).
    Chosen after a sensitivity check (see positive_control): a known-correct 61-key word code on
    held-out Latin is detected at z ~ 5 against the same permutation null, whereas add-k PMI in a
    +-4 window was insensitive (it rewards pairs of rare words)."""
    LAMBDA = 0.5

    def __init__(self, toks: list[str]):
        st = [stem(norm(t)) for t in toks]
        self.uni = Counter(st)
        self.N = len(st)
        self.V = len(self.uni)
        self.big = Counter(zip(st, st[1:]))

    def p(self, b: str) -> float:
        return (self.uni.get(b, 0) + 0.5) / (self.N + 0.5 * self.V)

    def pmi(self, a: str, b: str) -> float:
        a, b = stem(a), stem(b)
        pb = self.p(b)
        ca = self.uni.get(a, 0)
        cond = (self.big.get((a, b), 0) / ca) if ca else 0.0
        return math.log2(self.LAMBDA * cond + (1 - self.LAMBDA) * pb) - math.log2(pb)


def decoded_pairs(lines, keys: set[str]) -> list[tuple[str, str]]:
    """Adjacent (key_i, key_j) pairs within a line where both tokens are dictionary keys."""
    out = []
    for ln in lines:
        t = ln.tokens
        for a, b in zip(t, t[1:]):
            if a in keys and b in keys:
                out.append((a, b))
    return out


def s1_stat(pairs, mapping: dict[str, str], lc: LatinCooc) -> float:
    vals = []
    for a, b in pairs:
        ga, gb = gloss_words(mapping[a]), gloss_words(mapping[b])
        if ga and gb:
            vals.append(lc.pmi(ga[-1], gb[0]))
    return float(np.mean(vals)) if vals else float("nan")


def permuted(mapping: dict[str, str], rng: random.Random) -> dict[str, str]:
    keys = list(mapping)
    vals = list(mapping.values())
    rng.shuffle(vals)
    return dict(zip(keys, vals))


def run_dictionary(label: str, d: dict[str, str], zl, lc: LatinCooc, latin_freq: Counter, rng: random.Random) -> dict:
    zc = Counter(zl.tokens())
    att = {k: v for k, v in d.items() if zc[k] > 0 and not is_placeholder(v) and gloss_words(v)}
    keys = set(att)
    in_folios = {f for s in IN_SAMPLE_STEMS for f in zl.folios_matching(s)}
    lines_all = zl.lines
    lines_in = [ln for ln in zl.lines if ln.folio in in_folios]
    lines_out = [ln for ln in zl.lines if ln.folio not in in_folios]
    res = {"label": label, "attested_usable_keys": len(att)}

    # ---- S1
    for name, lines in [("all", lines_all), ("in_sample", lines_in), ("out_of_sample", lines_out)]:
        pairs = decoded_pairs(lines, keys)
        obs = s1_stat(pairs, att, lc)
        null = np.array([s1_stat(pairs, permuted(att, rng), lc) for _ in range(N_PERM)])
        res[f"S1_{name}"] = {"n_pairs": len(pairs), "obs_mean_pmi": obs, "null_mean": float(null.mean()),
                             "null_sd": float(null.std()), "z": float((obs - null.mean()) / null.std()) if null.std() else float("nan"),
                             "p_one_sided": float((null >= obs).mean())}

    # ---- S2
    sec_counts = defaultdict(Counter)
    for f, toks in zl.folios.items():
        s = zl.section(f)
        for t in toks:
            if t in keys:
                sec_counts[t][s] += 1

    def s2_stat(mapping):
        num = den = 0.0
        for k, v in mapping.items():
            tag = tag_of(v)
            if tag is None or tag == "THEOLOGY":
                continue
            tot = sum(sec_counts[k].values())
            inexp = sum(c for s, c in sec_counts[k].items() if s in EXPECTED_SECTIONS[tag])
            num += inexp
            den += tot
        return num / den if den else float("nan")

    tags = Counter(tag_of(v) for v in att.values())
    # baseline: share of all tokens in the expected sections, weighted by the same tag mix
    obs2 = s2_stat(att)
    null2 = np.array([s2_stat(permuted(att, rng)) for _ in range(N_PERM)])
    theology_tokens = sum(sum(sec_counts[k].values()) for k, v in att.items() if tag_of(v) == "THEOLOGY")
    res["S2"] = {"tag_counts": {str(k): v for k, v in tags.items()}, "obs_share_in_expected_sections": obs2,
                 "null_mean": float(np.nanmean(null2)), "null_sd": float(np.nanstd(null2)),
                 "p_one_sided": float((null2 >= obs2).mean()),
                 "theology_gloss_tokens_in_MS": theology_tokens}

    # ---- S3
    xs, ys, pairs3 = [], [], []
    for k, v in att.items():
        gw = gloss_words(v)
        lf = sum(latin_freq[w] for w in gw) / len(gw)
        xs.append(math.log(zc[k]))
        ys.append(math.log(lf + 1))
        pairs3.append((k, v, zc[k], lf))
    rho = spearmanr(xs, ys).statistic
    null3 = []
    for _ in range(N_PERM):
        yy = ys[:]
        rng.shuffle(yy)
        null3.append(spearmanr(xs, yy).statistic)
    null3 = np.array(null3)
    res["S3"] = {"spearman_rho": float(rho), "p_one_sided": float((null3 >= rho).mean()),
                 "top_keys": sorted(pairs3, key=lambda r: -r[2])[:15]}
    return res


def positive_control(lat: list[str], rng: random.Random, n_keys: int = 61) -> dict:
    """Sensitivity check for S1: a *known-correct* partial word-for-word code must be detected.

    The Latin corpus is split 80/20; the co-occurrence model is fitted on the 80 % part, the 20 %
    part plays the role of the 'plaintext' written with a 1:1 word code. The dictionary lists the
    n_keys most frequent plaintext words (same number of usable keys as the project's best
    dictionary). We test (a) fully correct glosses, (b) 30 % correct glosses, rest shuffled.
    """
    cut = int(len(lat) * 0.8)
    lc = LatinCooc(lat[:cut])
    plain = [norm(t) for t in lat[cut:]]

    class _L:  # minimal line object
        def __init__(self, toks):
            self.tokens = toks
    lines = [_L(plain[i:i + 9]) for i in range(0, len(plain), 9)]
    top = [w for w, _ in Counter(plain).most_common(n_keys)]
    # choose content words too: take ranks spread over the top 400 so the control is not only function words
    spread = [w for w, _ in Counter(plain).most_common(400)][::max(1, 400 // n_keys)][:n_keys]
    out = {}
    for name, keys in [("top_frequency_keys", top), ("rank_spread_keys", spread)]:
        correct = {k: k for k in keys}
        pairs = decoded_pairs(lines, set(keys))
        for frac in (1.0, 0.3):
            m = dict(correct)
            ks = list(keys)
            rng.shuffle(ks)
            wrong = ks[int(len(ks) * frac):]
            vals = [m[k] for k in wrong]
            rng.shuffle(vals)
            m.update(dict(zip(wrong, vals)))
            obs = s1_stat(pairs, m, lc)
            null = np.array([s1_stat(pairs, permuted(correct, rng), lc) for _ in range(500)])
            out[f"{name}_correct{int(frac*100)}"] = {"n_pairs": len(pairs), "obs": obs, "null_mean": float(null.mean()),
                                                    "z": float((obs - null.mean()) / null.std()),
                                                    "p": float((null >= obs).mean())}
    return out


def main() -> dict:
    repo = repo_root()
    zl = load_ivtff("ZL3b-n.txt")
    lat = latin_corpus()
    lc = LatinCooc(lat)
    latin_freq = Counter(norm(t) for t in lat)
    rng = random.Random(1404)
    pos = positive_control(lat, rng)
    dicts = {
        "VOYNICH_UNIFIED_CLEAN_COMPLETE.csv": load_dictionary(repo / "VOYNICH_UNIFIED_CLEAN_COMPLETE.csv"),
        "moj_slownik_bazowy.json": load_dictionary(repo / "moj_slownik_bazowy.json"),
        "COMPLETE_VOYNICH_DICTIONARY_v4.json": load_dictionary(repo / "COMPLETE_VOYNICH_DICTIONARY_v4.json"),
    }
    out = {"latin_reference_tokens": len(lat), "latin_top20": latin_freq.most_common(20),
           "S1_positive_control": pos, "results": {}}
    for label, d in dicts.items():
        out["results"][label] = run_dictionary(label, d, zl, lc, latin_freq, rng)
    write_json(out, "a4_semantic_tests.json")

    rows = []
    for label, r in out["results"].items():
        for part in ("all", "in_sample", "out_of_sample"):
            s = r[f"S1_{part}"]
            rows.append({"dictionary": label, "test": f"S1 bigram-assoc {part}", "n": s["n_pairs"], "observed": s["obs_mean_pmi"],
                         "null_mean": s["null_mean"], "z": s["z"], "p": s["p_one_sided"]})
        rows.append({"dictionary": label, "test": "S2 section consistency", "n": sum(r["S2"]["tag_counts"].values()),
                     "observed": r["S2"]["obs_share_in_expected_sections"], "null_mean": r["S2"]["null_mean"],
                     "z": (r["S2"]["obs_share_in_expected_sections"] - r["S2"]["null_mean"]) / r["S2"]["null_sd"] if r["S2"]["null_sd"] else float("nan"),
                     "p": r["S2"]["p_one_sided"]})
        rows.append({"dictionary": label, "test": "S3 freq-rank rho", "n": r["attested_usable_keys"],
                     "observed": r["S3"]["spearman_rho"], "null_mean": 0.0, "z": float("nan"), "p": r["S3"]["p_one_sided"]})
    md = "# A4 — Does the dictionary carry meaning on the real text? (permutation tests)\n\n"
    md += md_table(rows, ["dictionary", "test", "n", "observed", "null_mean", "z", "p"],
                   {"observed": ".3f", "null_mean": ".3f", "z": ".2f", "p": ".3f"})
    md += "\n\n## S1 positive control (known-correct partial code on held-out Latin)\n\n"
    md += md_table([{"case": k, **v} for k, v in pos.items()], ["case", "n_pairs", "obs", "null_mean", "z", "p"],
                   {"obs": ".3f", "null_mean": ".3f", "z": ".2f", "p": ".3f"})
    md += "\n\nLatin reference top-20: " + str(out["latin_top20"]) + "\n"
    for label, r in out["results"].items():
        md += f"\n### {label}\nS2 tags: {r['S2']['tag_counts']}; theology-gloss tokens in MS: {r['S2']['theology_gloss_tokens_in_MS']}\n"
        md += "Top keys (voynich, gloss, ZL3b count, Latin corpus freq of gloss): " + str(r["S3"]["top_keys"]) + "\n"
    (RESULTS / "a4_semantic_tests.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print((RESULTS / "a4_semantic_tests.md").read_text()[:4000])
