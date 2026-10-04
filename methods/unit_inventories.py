"""Series 9, plan 3a (R13 §D.1–D.2): MDL morph counts under alternative unit inventories.

U1 = EVA glyphs; U2 = `eva_units` of R11 (cth, ckh, cph, cfh, ch, sh); U3 = U2 plus aiiin, aiin, aiir, ain, air, iin,
iir (longest match from the left). A token is re-encoded as a string of unit symbols (one character per unit), so the
R12 MDL segmentation (`methods.verbose_decoder.MDLSeg`, unchanged) can split only at unit boundaries and its lexicon
cost counts units.
"""
from __future__ import annotations

import re
from collections import Counter

from calibration import verbose_ciphers as VC
from controls import corpora_s7 as CS
from methods import verbose_decoder as VD
from methods.generators import UNITS_U2

INVENTORIES = ("U1", "U2", "U3")
UNITS_U3_EXTRA = ("aiiin", "aiin", "aiir", "ain", "air", "iin", "iir")
_MULTI = {"U2": tuple(UNITS_U2), "U3": UNITS_U3_EXTRA + tuple(UNITS_U2)}
GATE_FACTOR = 1.2
VMS_TEXTS = ("VMS-ZL3b", "VMS-IT2a")
CAL_TEXTS = ("K4-LAT", "K4-ITA", "K5-LAT", "K5-ITA", "K5-ARA")


def _regex(inv: str) -> re.Pattern:
    units = sorted(_MULTI[inv], key=lambda u: (-len(u), u))       # longest match first
    return re.compile("|".join(re.escape(u) for u in units) + "|.")


_RE = {inv: _regex(inv) for inv in ("U2", "U3")}
_CODE = {inv: {u: chr(0xE000 + k) for k, u in enumerate(sorted(_MULTI[inv]))} for inv in ("U2", "U3")}


def units(token: str, inv: str) -> list[str]:
    if inv == "U1":
        return list(token)
    return _RE[inv].findall(token)


def encode(token: str, inv: str) -> str:
    if inv == "U1":
        return token
    code = _CODE[inv]
    return "".join(code.get(u, u) for u in units(token, inv))


def text_tokens(text: str) -> list[str]:
    if text.startswith("VMS-"):
        return CS.vms_part("train", text.split("-", 1)[1]).tokens()
    fam, lang = text.split("-")
    return VC.calibration_input(fam, lang, 1).train


def jobs() -> list[tuple[str, str]]:
    return [(t, inv) for t in VMS_TEXTS + CAL_TEXTS for inv in INVENTORIES]


def job_label(job: tuple[str, str]) -> str:
    return f"R13|D|mdl|{job[0]}|{job[1]}"


def morph_count_job(job: tuple[str, str]) -> dict:
    text, inv = job
    enc = [encode(t, inv) for t in text_tokens(text)]
    mdl = VD.MDLSeg(Counter(enc))
    seg = mdl.fit(VD.int_seed(job_label(job)))
    lex = {r: len(mdl.n[r]) for r in "UPS"}
    return {"job": list(job), "label": job_label(job), "text": text, "inventory": inv, "n_tokens": len(enc),
            "n_types": len(seg), "A_units": mdl.A, "lexicon": lex, "n_morphs": sum(lex.values()),
            "split_share_types": sum(1 for s in seg.values() if s != "U") / len(seg), "epochs": mdl.history}


def evaluate_gate(rows: list[dict]) -> dict:
    """R13 §D.2: inventory X opens 3b when the VMS morph count (ZL3b and IT2a) <= 1.2 x max over the ciphers."""
    by = {(r["text"], r["inventory"]): r["n_morphs"] for r in rows}
    out = {"per_inventory": {}, "factor": GATE_FACTOR}
    for inv in INVENTORIES:
        missing = [t for t in VMS_TEXTS + CAL_TEXTS if (t, inv) not in by]
        if missing:
            raise RuntimeError(f"missing morph counts for {inv}: {missing}")
        cal_max = max(by[(t, inv)] for t in CAL_TEXTS)
        vms_n = {t: by[(t, inv)] for t in VMS_TEXTS}
        out["per_inventory"][inv] = {"cal_max": cal_max, "limit": GATE_FACTOR * cal_max, "vms": vms_n,
                                     "cal": {t: by[(t, inv)] for t in CAL_TEXTS},
                                     "ratio_vms_to_cal_max": {t: n / cal_max for t, n in vms_n.items()},
                                     "opens": all(n <= GATE_FACTOR * cal_max for n in vms_n.values())}
    out["opened"] = [inv for inv, v in out["per_inventory"].items() if v["opens"]]
    return out
