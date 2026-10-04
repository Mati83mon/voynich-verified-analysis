"""Descriptive inventory of crib candidates (R12 §4.1) and the Astra conditions map (R12 §4.5)."""
from __future__ import annotations

import re
from collections import Counter

from analysis.paths import RAW, require
from cribs import zodiac as Z
from cribs.lists import GLOSS_READINGS, SIGN_PAGES, SIGNS

_PAGE_RE = re.compile(r"^<(f\d+[rv]\d*)>")


def raw_comments(translit: str = "ZL3b") -> dict[str, list[str]]:
    out, cur = {}, None
    with open(require(RAW / Z.TRANSLIT_FILE[translit]), encoding="latin-1") as fh:
        for raw in fh:
            m = _PAGE_RE.match(raw)
            if m:
                cur = m.group(1)
                out.setdefault(cur, [])
            elif cur and raw.startswith("#"):
                out[cur].append(raw.rstrip("\n"))
    return out


def inventory() -> dict:
    com = raw_comments("ZL3b")
    keylike = sorted(p for p, c in com.items() if any("key-like" in x.lower() for x in c))
    extraneous = sorted(p for p, c in com.items() if any(("extraneous" in x.lower() or "non-voynich" in x.lower())
                                                           for x in c))
    labels = Z.labels("ZL3b")
    per_page = Counter(p for _, p, _, _ in labels)
    unreadable = sum(1 for *_, lab in labels if lab is None)
    raw116 = []
    with open(require(RAW / "ZL3b-n.txt"), encoding="latin-1") as fh:
        for raw in fh:
            if raw.startswith("<f116v.") or raw.startswith("<f57v."):
                raw116.append(raw.rstrip("\n"))
    return {
        "zodiac_labels_per_page": {p: per_page[p] for s in SIGNS for p in SIGN_PAGES[s]},
        "zodiac_labels_total": len(labels), "zodiac_labels_with_unreadable_token": unreadable,
        "zodiac_tokens_per_sign": {tr: {s: len(v) for s, v in Z.sign_tokens(tr).items()} for tr in ("ZL3b", "IT2a")},
        "gloss_readings": GLOSS_READINGS,
        "pages_with_key_like_sequences": keylike, "pages_with_extraneous_or_non_voynich_writing": extraneous,
        "f57v_f116v_transcription": raw116,
        "candidates": [
            {"candidate": "etykiety nimf zodiaku", "where": "f70v2–f73v", "test": "H-K1"},
            {"candidate": "nazwy miesięcy pismem łacińskim", "where": "środki medalionów", "test": "H-K2 (GLOSS)"},
            {"candidate": "nazwy znaków i miesięcy w 5 językach", "where": "—", "test": "H-K2"},
            {"candidate": "pierścień f57v (17 symboli × 4)", "where": "f57v", "test": "opis"},
            {"candidate": "key-like sequences", "where": ", ".join(keylike), "test": "opis"},
            {"candidate": "marginalia f116v", "where": "f116v", "test": "opis"},
            {"candidate": "etykiety roślin", "where": "sekcja H", "test": "niedostępne (NS7-8)"},
        ],
    }


def astra_map(cal: dict, vms: dict, hk1: dict, hk2: dict, hk3: dict | None) -> list[dict]:
    """Rows of R12 §4.5 with the VMS column filled from the results."""
    applied = [l for l, c in cal.items() if c["applied_to_vms"]]
    v1 = {l: r.get("V1") for l, r in vms.items()}
    hk2_pos = [k for k, v in hk2.get("decisions", {}).items() if v["positive"]]
    return [
        {"warunek": "mechanizm znany (skończona przestrzeń kluczy, symulator)", "Enigma MVUEH": "tak (Enigma)",
         "ADFGVX 1918": "tak (ADFGVX)",
         "VMS": ("nie: rodzina Naibbe badana jako hipoteza; VD skalibrowany dla " + (", ".join(applied) or "żadnego języka")
                 + "; V1 na VMS: " + (", ".join(f"{l}={'tak' if v else 'nie'}" for l, v in v1.items()) or "nie liczono"))},
        {"warunek": "crib w znanym miejscu", "Enigma MVUEH": "ROSENOW ROSENOW", "ADFGVX 1918": "klucz z akt",
         "VMS": (f"nie: H-K1 {hk1.get('decision')}, H-K2 dodatnie: {', '.join(hk2_pos) if hk2_pos else 'żadne'}")},
        {"warunek": "weryfikator niezależny", "Enigma MVUEH": "jednoznaczny tekst niemiecki",
         "ADFGVX 1918": "dziennik HMS Canterbury",
         "VMS": ("nie: brak zapisu zewnętrznego; H-K3 " + ("nieliczony (żadne ℓ nie spełniło V1–V5)" if hk3 is None
                                                            else ("dodatni" if hk3.get("positive") else "niedodatni")))},
        {"warunek": "język tekstu jawnego znany", "Enigma MVUEH": "niemiecki", "ADFGVX 1918": "niemiecki",
         "VMS": "nie: 5 kandydatów (LAT, ITA, DEU, HEB, ARA), żaden nie potwierdzony"},
        {"warunek": "metadane (data, nadawca, sieć)", "Enigma MVUEH": "tak", "ADFGVX 1918": "tak",
         "VMS": "częściowo: datowanie pergaminu i proweniencja, bez treści"},
    ]
