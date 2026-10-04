"""Registered crib lists and the zodiac page/sign layout (R12 §1, §4.3). Spellings exactly as in R12."""
from __future__ import annotations

SIGNS = ("Pisces", "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius")
SIGN_PAGES = {
    "Pisces": ("f70v2",), "Aries": ("f70v1", "f71r"), "Taurus": ("f71v", "f72r1"), "Gemini": ("f72r2",),
    "Cancer": ("f72r3",), "Leo": ("f72v3",), "Virgo": ("f72v2",), "Libra": ("f72v1",), "Scorpio": ("f73r",),
    "Sagittarius": ("f73v",),
}
ZODIAC_PAGES = tuple(p for s in SIGNS for p in SIGN_PAGES[s])
SYNTH_PAGE_SIZES = (127, 175, 203, 112, 160, 115, 106, 100, 95, 98)      # ZL3b tokens per sign (R12 §0.3, §4.3)

HEB_FINAL = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}


def _heb(words):
    return tuple("".join(HEB_FINAL.get(c, c) for c in w) for w in words)


CRIB_LISTS: dict[str, tuple[tuple[str, ...], ...]] = {
    "GLOSS": (("mars",), ("abril", "aberil"), ("may",), ("yony", "yong"), ("jollet", "jolliz"), ("augst",),
              ("septembre", "septembr", "sepembr"), ("octembre",), ("novembre", "novebre"), ("decembre", "decebre")),
    "LAT-S": (("pisces",), ("aries",), ("taurus",), ("gemini",), ("cancer",), ("leo",), ("virgo",), ("libra",),
              ("scorpio", "scorpius"), ("sagittarius",)),
    "LAT-M": (("martius",), ("aprilis",), ("maius",), ("iunius", "junius"), ("iulius", "julius"), ("augustus",),
              ("september",), ("october",), ("november",), ("december",)),
    "ITA-S": (("pesci",), ("ariete",), ("toro",), ("gemelli",), ("cancro",), ("leone",), ("vergine",),
              ("libra", "bilancia"), ("scorpione",), ("sagittario",)),
    "ITA-M": (("marzo",), ("aprile",), ("maggio",), ("giugno",), ("luglio",), ("agosto",), ("settembre",),
              ("ottobre",), ("novembre",), ("dicembre",)),
    "DEU-S": (("fisch", "fische"), ("widder",), ("stier",), ("zwilling", "zwillinge"), ("krebs",),
              ("lewe", "leu", "loewe"), ("jungfrau",), ("waage",), ("scorpion", "skorpion"), ("schutze", "schuetze")),
    "DEU-M": (("merz", "marz", "lenzing"), ("april", "ostermonat"), ("mai", "meie"), ("juni", "brachmonat"),
              ("juli", "heumonat"), ("august", "augstmonat"), ("september", "herbstmonat"),
              ("october", "oktober", "weinmonat"), ("november", "wintermonat"), ("december", "dezember", "christmonat")),
    "HEB-S": tuple(_heb(v) for v in (("דגים",), ("טלה",), ("שור",), ("תאומים",), ("סרטן",), ("אריה",), ("בתולה",),
                                      ("מאזנים",), ("עקרב",), ("קשת",))),
    "HEB-M": tuple(_heb(v) for v in (("אדר",), ("ניסן",), ("אייר",), ("סיון", "סיוון"), ("תמוז",), ("אב",), ("אלול",),
                                      ("תשרי",), ("חשון", "חשוון", "מרחשון"), ("כסלו", "כסליו"))),
    "ARA-S": (("الحوت", "حوت"), ("الحمل", "حمل"), ("الثور", "ثور"), ("الجوزاء", "جوزاء"), ("السرطان", "سرطان"),
              ("الأسد", "أسد"), ("السنبلة", "سنبلة", "العذراء", "عذراء"), ("الميزان", "ميزان"), ("العقرب", "عقرب"),
              ("القوس", "قوس")),
}
LIST_LANG = {"GLOSS": "LAT", "LAT-S": "LAT", "LAT-M": "LAT", "ITA-S": "ITA", "ITA-M": "ITA", "DEU-S": "DEU",
             "DEU-M": "DEU", "HEB-S": "HEB", "HEB-M": "HEB", "ARA-S": "ARA"}
LATIN_SCRIPT_LISTS = ("GLOSS", "LAT-S", "LAT-M", "ITA-S", "ITA-M", "DEU-S", "DEU-M")
HK3_LISTS = {"LAT": ("LAT-S", "LAT-M", "GLOSS"), "ITA": ("ITA-S", "ITA-M"), "DEU": ("DEU-S", "DEU-M"),
             "HEB": ("HEB-S", "HEB-M"), "ARA": ("ARA-S",)}

LATIN_ORDINALS = (
    "primus", "secundus", "tertius", "quartus", "quintus", "sextus", "septimus", "octauus", "nonus", "decimus",
    "undecimus", "duodecimus", "tertius decimus", "quartus decimus", "quintus decimus", "sextus decimus",
    "septimus decimus", "duodeuicesimus", "undeuicesimus", "uicesimus", "uicesimus primus", "uicesimus secundus",
    "uicesimus tertius", "uicesimus quartus", "uicesimus quintus", "uicesimus sextus", "uicesimus septimus",
    "duodetricesimus", "undetricesimus", "tricesimus")

# Month glosses as read by E. Schwerdtfeger (cited by S. Bax 2014) and ZL3b comments (inventory only)
GLOSS_READINGS = {
    "Pisces": "mars (ZL3b: Mars)", "Aries": "aberil (ZL3b f70v1: Abril)", "Taurus": "may / mayÿ (ZL3b f71v: May)",
    "Gemini": "yony / yong / yonij (?)", "Cancer": "jolliz (?)", "Leo": "augst", "Virgo": "sepembr / septembr (?)",
    "Libra": "octembre", "Scorpio": "novembre (obraz f73r: nove(m)bre z kreską skrótu)", "Sagittarius": "decebre"}
