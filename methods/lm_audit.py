"""Series 9, phase 0.5 (R13 §A): language-model domain audit.

Models (unspaced Kneser-Ney, R12 §1 normalisation): LAT-P (series 8), LAT-D (medieval Latin diplomatic manuscripts minus the
held-out ones), LAT-DM (medical/scholastic subset of LAT-D), ITA-V (series 8), ITA-D (medieval Italian manuscripts minus the
held-out ones), DEU-0 (series 8), DEU-0-15 (even-index German manuscripts of the 15th century). Held-out texts are whole
manuscripts that no model sees. Measurements: cross-entropy H, G of the truth, decoder recovery on K4/K5 seed 1.
"""
from __future__ import annotations

import csv
import math
from functools import lru_cache

import numpy as np

from analysis.paths import CONTROLS, require
from analysis.stats import rng_for
from calibration import verbose_ciphers as VC
from controls import languages as L
from methods import verbose_decoder as VD
from methods.charlm import CharLM

LAT_HM = ("lat-phil-cpp-10a135", "lat-bis-193", "lat-vat-pal-lat-373", "lat-biu-sante-5119")
LAT_HU = ("lat-laur-53-08", "lat-laur-53-09", "lat-lisboa-bn-il-134")
ITA_IM = ("ita-bodl-canon-ital-260", "ita-rouen-leber-1158")
MIN_DEU15_LM_LETTERS = 50_000
MIN_DEU15_TEST_LETTERS = 20_000
MIN_REGISTER_TEST_TOKENS = 5_000
MODEL_LANG = {"LAT-P": "LAT", "LAT-D": "LAT", "LAT-DM": "LAT", "ITA-V": "ITA", "ITA-D": "ITA", "DEU-0": "DEU",
              "DEU-0-15": "DEU", "HEB-S8": "HEB", "ARA-S8": "ARA"}
NEW_LAT_MODELS = ("LAT-D", "LAT-DM")


@lru_cache(maxsize=None)
def manuscripts() -> dict[str, dict]:
    with open(require(CONTROLS / "diplomatic" / "manuscripts.csv"), encoding="utf-8") as fh:
        return {r["ms"]: r for r in csv.DictReader(fh)}


@lru_cache(maxsize=None)
def dipl_words_by_ms(lang_code: str) -> dict[str, tuple[str, ...]]:
    """Words of every manuscript of `lang_code` ('lat', 'ita', 'deu') in page/line order, R11 normalisation."""
    lang = {"lat": "LAT", "ita": "ITA", "deu": "DEU"}[lang_code]
    path = require(CONTROLS / "diplomatic" / "lines.tsv")
    rows = [r for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t") if r and not r[0].startswith("#")]
    hdr = {k: i for i, k in enumerate(rows[0])}
    by: dict[str, list] = {}
    for r in rows[1:]:
        if r[hdr["lang"]] == lang_code:
            by.setdefault(r[hdr["ms"]], []).append(r)
    out = {}
    for ms, rr in by.items():
        words = []
        for r in sorted(rr, key=lambda r: (int(r[hdr["page_idx"]]), int(r[hdr["line_idx"]]))):
            words.extend(L.words_of(r[hdr["tokens"]], lang))
        out[ms] = tuple(words)
    return out


def _join(by: dict[str, tuple[str, ...]], mss) -> tuple[str, ...]:
    missing = [m for m in mss if m not in by]
    if missing:
        raise KeyError(f"manuscripts not in the corpus: {missing}")
    return tuple(w for m in sorted(mss) for w in by[m])


DIPLOMATIC_MODELS = ("LAT-D", "LAT-DM", "ITA-D", "DEU-0-15")
DIPLOMATIC_TEXTS = ("HM", "HU", "IM", "DM15")
S8_MODELS = ("LAT-P", "ITA-V", "DEU-0", "HEB-S8", "ARA-S8")


def _lang_code(lang: str) -> str:
    return {"LAT": "lat", "ITA": "ita", "DEU": "deu"}[lang]


def _deu15(parity: int) -> list[str]:
    """German manuscripts of the 15th century whose index in the sorted manuscript list has the given parity
    (parity 0 = the manuscripts of the series-8 model DEU-0, parity 1 = those of the R12 plaintext stream)."""
    meta = manuscripts()
    mss = sorted(dipl_words_by_ms("deu"))
    return [m for i, m in enumerate(mss) if i % 2 == parity and meta[m]["century"] == "15"]


def model_manuscripts(name: str) -> tuple[str, ...]:
    """Diplomatic manuscripts of a new model (R13 §A.1)."""
    meta = manuscripts()
    if name in ("LAT-D", "LAT-DM"):
        keep = [m for m in dipl_words_by_ms("lat") if m not in LAT_HM + LAT_HU]
        if name == "LAT-DM":
            keep = [m for m in keep if meta[m]["med"] == "1" or meta[m]["genre"] in ("Medic.", "Schol.")]
        return tuple(sorted(keep))
    if name == "ITA-D":
        return tuple(sorted(m for m in dipl_words_by_ms("ita") if m not in ITA_IM))
    if name == "DEU-0-15":
        return tuple(_deu15(0))
    raise KeyError(name)


def text_manuscripts(name: str) -> tuple[str, ...]:
    """Diplomatic manuscripts of a held-out text (R13 §A.1)."""
    if name == "HM":
        return LAT_HM
    if name == "HU":
        return LAT_HU
    if name == "IM":
        return ITA_IM
    if name == "DM15":
        return tuple(_deu15(1))
    raise KeyError(name)


@lru_cache(maxsize=None)
def model_words(name: str) -> tuple[str, ...] | None:
    """Training words of a model; None when the registered size condition is not met (DEU-0-15)."""
    if name in S8_MODELS:
        return tuple(L.lm_corpus(MODEL_LANG[name]))
    lang = MODEL_LANG[name]
    mss = model_manuscripts(name)
    words = _join(dipl_words_by_ms(_lang_code(lang)), mss) if mss else ()
    if name == "DEU-0-15" and len(VC.letters_of("DEU", words)) < MIN_DEU15_LM_LETTERS:
        return None
    if not words:
        raise ValueError(f"model {name}: no training words")
    return words


@lru_cache(maxsize=None)
def text_words(name: str) -> tuple[str, ...] | None:
    if name == "GA":
        return tuple(L.calibration_plaintext("LAT").test)
    if name == "PAR":
        return tuple(L.calibration_plaintext("ITA").test)
    if name == "DEU-T":
        return tuple(L.calibration_plaintext("DEU").test)
    if name in ("HEB-T", "ARA-T"):
        return tuple(L.calibration_plaintext(name[:3]).test)
    lang = TEXT_LANG[name]
    mss = text_manuscripts(name)
    words = _join(dipl_words_by_ms(_lang_code(lang)), mss) if mss else ()
    if name == "DM15" and len(VC.letters_of("DEU", words)) < MIN_DEU15_TEST_LETTERS:
        return None
    return words


TEXT_LANG = {"GA": "LAT", "HM": "LAT", "HU": "LAT", "IM": "ITA", "PAR": "ITA", "DEU-T": "DEU", "DM15": "DEU",
             "HEB-T": "HEB", "ARA-T": "ARA"}
M1_PAIRS = {"LAT-P": ("GA", "HM", "HU"), "LAT-D": ("GA", "HM", "HU"), "LAT-DM": ("GA", "HM", "HU"),
            "ITA-V": ("PAR", "IM"), "ITA-D": ("PAR", "IM"), "DEU-0": ("DEU-T", "DM15"), "DEU-0-15": ("DEU-T", "DM15"),
            "HEB-S8": ("HEB-T",), "ARA-S8": ("ARA-T",)}


@lru_cache(maxsize=None)
def lm_by_name(name: str, scrambled: bool = False) -> CharLM:
    words = model_words(name)
    if words is None:
        raise ValueError(f"model {name} not built (registered size condition)")
    lang = MODEL_LANG[name]
    if name in S8_MODELS:
        return VD.lm_s8(lang, scrambled)                        # identical to the series-8 models
    if scrambled:
        words = scrambled_words(name, words)
    return VD.unspaced_lm(lang, words, VD.LM_ORDER[lang])


def scrambled_words(name: str, words) -> tuple[str, ...]:
    """SCR null LM of a new model (R13 §A.2 m4): letters shuffled within every word of that model's corpus."""
    rng = rng_for(f"R13|SCR|{name}")
    out = []
    for w in words:
        ch = list(w)
        rng.shuffle(ch)
        out.append("".join(ch))
    return tuple(out)


def letter_tokens(lang: str, words) -> list[list[int]]:
    idx = {c: i + 1 for i, c in enumerate(VC.alphabet(lang))}
    return [[idx[c]] for c in VC.letters_of(lang, words)]


def cross_entropy(lm: CharLM, lang: str, words) -> float:
    """bits per symbol of the unspaced 60-letter-chunk stream (the stream used by G, R12 §3.4)."""
    flat = [t[0] for t in letter_tokens(lang, words)]
    from methods import substitution_solver as S
    stream = S.to_stream([flat[i:i + VD.CHUNK_G] for i in range(0, len(flat), VD.CHUNK_G)])
    lp, n = lm.stream_logprob(stream)
    return float(-lp / math.log(2) / n)


def m1_m2() -> dict:
    out = {}
    for model, texts in M1_PAIRS.items():
        mw = model_words(model)
        if mw is None:
            out[model] = {"built": False, "reason": "registered size condition not met"}
            continue
        lang = MODEL_LANG[model]
        lm = lm_by_name(model)
        res = {"built": True, "train_letters": len(VC.letters_of(lang, mw)), "texts": {}}
        for t in texts:
            tw = text_words(t)
            if tw is None:
                res["texts"][t] = {"computed": False, "reason": "registered size condition not met"}
                continue
            res["texts"][t] = {"computed": True, "letters": len(VC.letters_of(lang, tw)),
                               "H_bits_per_symbol": cross_entropy(lm, lang, tw),
                               "G_truth": VD.g_tokens(lm, letter_tokens(lang, tw))}
        out[model] = res
    return out


# ------------------------------------------------------------------------------------------------------------------
def register_cipher(kind: str, text: str) -> VC.VerboseInput | None:
    """(m3) cipher of a register text: GA/PAR/DEU-T use the series-8 seed-1 ciphers; HM/HU are new streams."""
    if text in ("GA", "PAR", "DEU-T"):
        return VC.calibration_input(kind, TEXT_LANG[text], 1)
    lang = TEXT_LANG[text]
    letters = VC.letters_of(lang, text_words(text))
    if kind == "K4":
        toks, chunks = VC.k4_encrypt(letters, VC.int_seed(f"R13|A|K4|{text}|1"))
    else:
        tab = VC.k5_tables(VC.alphabet(lang), rng_for(f"R13|A|K5|key|{text}|1"))
        toks, chunks = VC.k5_encrypt(letters, tab, rng_for(f"R13|A|K5|enc|{text}|1|stream"))
    n_tr = VC.N_TRAIN
    n_te = min(VC.N_TEST, len(toks) - n_tr)
    if n_te < MIN_REGISTER_TEST_TOKENS:
        return None
    ids = VC.letter_ids(lang, chunks)
    return VC.VerboseInput(toks[:n_tr], toks[n_tr:n_tr + n_te], ids[n_tr:n_tr + n_te], ids[:n_tr])


M3_JOBS = ([(k, t, m) for m in ("LAT-P", "LAT-D", "LAT-DM") for t in ("GA", "HM", "HU") for k in ("K4", "K5")]
           + [(k, "PAR", m) for m in ("ITA-V", "ITA-D") for k in ("K4", "K5")]
           + [(k, "DEU-T", m) for m in ("DEU-0", "DEU-0-15") for k in ("K4", "K5")])


def m3_job(job: tuple) -> dict:
    kind, text, model = job
    label = f"R13|A|m3|{kind}|{text}|{model}"
    if model_words(model) is None:
        return {"job": list(job), "label": label, "computed": False, "reason": "model not built"}
    inp = register_cipher(kind, text)
    if inp is None:
        return {"job": list(job), "label": label, "computed": False, "reason": "TEST < 5000 cipher tokens"}
    lm = lm_by_name(model)
    res = VD.run_vd(inp.train, inp.test, lm, label)
    return {"job": list(job), "label": label, "computed": True, "kind": kind, "text": text, "model": model,
            "CER_test": VD.cer(res.dec_test, inp.truth_test), "G_test": res.G_test,
            "G_truth_test": VD.g_tokens(lm, inp.truth_test), "n_train": len(inp.train), "n_test": len(inp.test),
            "n_units": len(res.key), "log": res.log}
