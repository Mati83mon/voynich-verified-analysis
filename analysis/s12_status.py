"""Series 12 (R16 A2, A3, D1): status table S12 — built from the series-11 rows with every R16 change applied, from JSON."""
from __future__ import annotations

import json

from analysis import s11_status as ST
from analysis import s12_core as C12
from analysis import s12_validate as V
from analysis.paths import ROOT
from analysis.stats import holm

L_DET, L_CRIT, L_NC, L_NOT = "WYKRYTY", "KRYTERIUM SPEŁNIONE, KALIBRACJA NIEROZSTRZYGNIĘTA", "NIESKALIBROWANY", "NIEWYKRYTY"
L_PRE, L_UB = "NIE SPEŁNIONO WARUNKU WSTĘPNEGO", "GÓRNA GRANICA PONIŻEJ PROGU"
PROD = {"S1-H1a": "H1a", "S1-H1b": "H1b", "S1-H1c": "H1c", "S1-H3-first": "P3-first", "S1-H3-last": "P3-last",
        "S2-P1-sel": "P1-sel", "S2-P2-sel": "P2-sel", "S2-P3-first": "P3-first", "S2-P3-last": "P3-last",
        "S2-H8b": "H8b", "S1-H12a": "P5a-CV", "S1-H12b": "P5b-CV", "S2-P5a": "P5a-CV", "S2-P5b": "P5b-CV"}
WHAT = {"S1-H1a": "pozycyjny efekt glifu na krawędzi wiersza", "S1-H1b": "pozycyjny efekt glifu na krawędzi wiersza",
        "S1-H1c": "pozycyjny efekt glifu na krawędzi wiersza", "S1-H3-first": "zależność glifu od pozycji w wierszu",
        "S1-H3-last": "zależność glifu od pozycji w wierszu",
        "S1-H4": "osłabienie zależności glifów na granicy wiersza (miara R; następca: P4b, seria 3)",
        "S2-P4": "osłabienie zależności glifów na granicy wiersza (miara R)",
        "S1-H12a": "przewaga predykcyjna modelu z regułą przekształcenia krawędzi (nie identyfikacja historycznej operacji)",
        "S1-H12b": "przewaga predykcyjna modelu z regułą przekształcenia krawędzi (nie identyfikacja historycznej operacji)",
        "S2-P1-sel": "efekt krawędzi wiersza w VMS", "S2-P2-sel": "efekt krawędzi wiersza w VMS",
        "S2-P3-first": "efekt krawędzi wiersza w VMS", "S2-P3-last": "efekt krawędzi wiersza w VMS",
        "S2-P5a": "efekt krawędzi wiersza w VMS", "S2-P5b": "efekt krawędzi wiersza w VMS",
        "S2-H8b": "przewaga modelu z pozycją (H8b)"}
SAME_STAT = {"S1-H3-first": "P3-first", "S2-P3-first": "P3-first", "S1-H3-last": "P3-last", "S2-P3-last": "P3-last",
             "S1-H4": "P4", "S2-P4": "P4", "S1-H12a": "P5a", "S2-P5a": "P5a", "S1-H12b": "P5b", "S2-P5b": "P5b"}


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def f3(x, nd=3):
    return ST.f3(x, nd)


def strength_text(strength: str, detail: str = "") -> str:
    t = {"ZWALIDOWANA": "zwalidowana w badanych kontrolach (nadwyżka nad α niewykryta, tolerancja 2α spełniona)",
         "OGRANICZONA": "ograniczona (tolerancja 2α spełniona, ale wykryta nadwyżka nad α)",
         "NIEROZSTRZYGNIĘTA": "nierozstrzygnięta (nadwyżka nad α niewykryta, tolerancja 2α niewykazana)",
         "NIEWYSTARCZAJĄCA": "niewystarczająca (wykryta nadwyżka nad α i tolerancja 2α niespełniona)",
         "DIAGNOSTYCZNA-ZALICZONA": "diagnostyczna (kontrola jednoziarnowa lub MS-50 zaliczona)",
         "DIAGNOSTYCZNA-NIEZALICZONA": "diagnostyczna niezaliczona", "BRAK": "bez kontroli kalibracyjnej"}[strength]
    return t + (f"; {detail}" if detail else "")


def label(criterion, strength: str) -> str:
    if criterion is None:
        return "ZA MAŁO DANYCH"
    if strength in ("NIEWYSTARCZAJĄCA", "DIAGNOSTYCZNA-NIEZALICZONA"):
        return L_NC
    if not criterion:
        return L_NOT
    if strength in ("ZWALIDOWANA", "DIAGNOSTYCZNA-ZALICZONA", "BRAK"):
        return L_DET
    return L_CRIT


def _prod_strength(cal12: dict, key: str) -> tuple[str, str]:
    p = cal12["production_VMS"]
    parts = []
    for c, short in (("NULL-SHUF", "NS"), ("BANANA", "BAN")):
        lv = p[c][key]["levels"]["0.01"]
        parts.append(f"{short} {lv['k']}/{lv['n']} (CP {ST.ci_txt((lv['cp_lo'], lv['cp_hi']))}; {lv['nominal_axis']}, "
                     f"tolerancja 2α {lv['tolerance_axis']})")
    return p["strength_0.01"][key], "budżet produkcyjny, α = 0,01: " + "; ".join(parts)


def _s11_strength(cal11: dict, key: str) -> tuple[str, str]:
    vt = cal11["vms_tests"]
    sts, parts = [], []
    for c, short in (("NULL-SHUF", "NS"), ("BANANA", "BAN")):
        lv = vt[c][key]["levels"]["0.01"]
        ax = C12.axes(lv["k"], lv["n"], 0.01)
        sts.append(ax["strength"])
        parts.append(f"{short} {lv['k']}/{lv['n']} ({ax['nominal_axis']}, tolerancja 2α {ax['tolerance_axis']})")
    return C12.worst_strength(*sts), "seria 11 (budżet kalibracyjny), α = 0,01: " + "; ".join(parts)


def _secondary_holm_r16(ap11: dict, ap12: dict) -> dict:
    p = dict(ap11["secondary_holm"]["p_raw_R15"])
    p["H12a"] = ap12["H12_CV"]["s1|VMS|F"]["cv_result"]["p"]
    p["H12b"] = ap12["H12_CV"]["s1|VMS|L"]["cv_result"]["p"]
    return holm(p)


def build() -> tuple[list[dict], dict]:
    ap11, cal11, cov11 = (load(f"results/series11/{n}.json") for n in ("apply", "calibration", "coverage"))
    ap12, cal12, val12, exc12 = (load(f"results/series12/{n}.json") for n in ("apply", "calibration", "validate",
                                                                               "exclusion"))
    rows11 = ST.build(ap11, cal11, cov11)
    d1 = load("results/test/decisions.json")
    s3d = load("results/series3/test/decisions.json")
    sec = _secondary_holm_r16(ap11, ap12)
    units = load("results/series2/test/units.json")["VMS"]["tests"]
    p2 = {k: v["p"] for k, v in units.items() if "undefined" not in v}
    cvv = {"P5a": ap12["H12_CV"]["s2|VMS|F"]["cv_result"], "P5b": ap12["H12_CV"]["s2|VMS|L"]["cv_result"]}
    for k in ("P5a", "P5b"):
        p2[k] = cvv[k]["p"]
    h2 = holm(p2)
    fam = d1_families(val12)
    n_ok = all(fam[f]["status"] == "ZWALIDOWANE W BADANEJ RODZINIE" for f in ("HOM|line", "HET|line"))
    n_bad = any(fam[f]["status"] == "NIEZWALIDOWANE" for f in ("HOM|line", "HET|line"))
    c_ok = val12["criterion_C"]["calibrated"]
    out = []
    for r in rows11:
        r = dict(r)
        rid = r["id"]
        crit = None
        strength = None
        detail = ""
        if rid in ("S1-H1a", "S1-H1b", "S1-H1c"):
            o = d1[rid[3:]]
            crit = bool(o["effect_criterion"] and o["p_holm"] < 0.01)
        elif rid in ("S1-H3-first", "S1-H3-last"):
            t = rid[3:]
            crit = bool(d1[t]["effect_criterion"] and sec[t] < 0.01)
            r["estimate"] = r["estimate"].split(", p_Holm")[0] + f", p_Holm(R16) = {f3(sec[t], 4)}"
        elif rid in ("S1-H12a", "S1-H12b"):
            e = "F" if rid.endswith("a") else "L"
            cv = ap12["H12_CV"][f"s1|VMS|{e}"]
            res = cv["cv_result"]
            crit = bool(res["dLL"] > 0 and res["dLL_ci"][0] > 0 and sec[rid[3:]] < 0.01)
            r["test"] = r["test"].replace("(ΔLL)", "(ΔLL; b, b′ z pełnego blokowego CV)")
            r["estimate"] = (f"ΔLL (pełne blokowe CV) = {f3(res['dLL'])} {ST.ci_txt(res['dLL_ci'])}; b {f3(cv['b_voc_cv'], 0)}, "
                             f"b′ {f3(cv['b_both_cv'], 0)}; pierwotnie ΔLL {f3(cv['original']['dLL'])} (b′ {f3(cv['b_both'], 0)}); "
                             f"p_Holm(R16) {f3(sec[rid[3:]], 4)}")
        elif rid in ("S1-H4", "S2-P4"):
            o = d1["H4"]
            crit = bool(o["effect_criterion"] and o["p_holm"] < 0.01)
            strength, detail = _s11_strength(cal11, "H4")
        elif rid.startswith("S2-P") and rid[3:] in ("P1-sel", "P2-sel", "P3-first", "P3-last", "P5a", "P5b"):
            t = rid[3:]
            if t in ("P5a", "P5b"):
                eff = bool(cvv[t]["dLL"] > 0 and cvv[t]["dLL_ci"][0] > 0)
                r["estimate"] = f"ΔLL (pełne blokowe CV) = {f3(cvv[t]['dLL'])} {ST.ci_txt(cvv[t]['dLL_ci'])}; p_Holm(R16) {f3(h2[t], 4)}"
            else:
                eff = bool(units[t].get("effect_ok"))
                r["estimate"] = r["estimate"].split("; p_Holm")[0] + f"; p_Holm(R16) {f3(h2[t], 4)}"
            crit = bool(eff and h2[t] < 0.01)
        elif rid == "S2-H8b":
            crit = bool(s3d["series2_VMS"]["H8b"]["effect_criterion"])
        if rid in PROD:
            strength, detail = _prod_strength(cal12, PROD[rid])
        if strength is not None:
            r["criterion_met"] = crit
            r["strength"] = strength
            r["calibration"] = strength
            r["calibration_detail"] = detail
            r["label"] = label(crit, strength)
            what = WHAT[rid]
            r["conclusion"] = {L_DET: f"Wykryto: {what}; siła wnioskowania: {strength_text(strength)}.",
                               L_CRIT: f"Kryterium efektu spełnione ({what}), ale siła wnioskowania "
                                       f"{strength_text(strength)} — wynik nie jest traktowany jako potwierdzony.",
                               L_NC: f"Nierozstrzygnięte: {what} — {strength_text(strength)}.",
                               L_NOT: f"Nie wykryto: {what} (brak testu równoważności)."}[r["label"]]
        r = _other(r, ap11, ap12, cal12, val12, exc12, n_ok, n_bad, c_ok)
        if r["label"] == L_DET and r["strength"] == "DIAGNOSTYCZNA-ZALICZONA":
            r["label"] = L_DET + " (diagnostycznie)"
        elif r["label"] == L_DET and r["strength"] == "BRAK":
            r["label"] = L_DET + " (bez kontroli kalibracyjnej)"
        out.append(r)
    stats = {"n_rows": len(out), "distinct_analyses": _distinct(out)}
    return out, stats


def d1_families(val12: dict) -> dict:
    """R16 D1: the N families that gate reset labels are the `line` cells of HOM and HET, and MASK for series 5."""
    return {f: V.family_status(val12["cells"], f) for f in ("HOM|line", "HET|line", "MASK")}


def _distinct(rows: list[dict]) -> dict:
    det = [r["id"] for r in rows if r["label"].startswith(L_DET)]
    keys = {SAME_STAT.get(i, i) for i in det}
    val = [r["id"] for r in rows if r["label"] == L_DET]
    return {"rows_detected": len(det), "distinct_detected": len(keys), "detected_rows": det,
            "rows_detected_validated": len(val), "distinct_detected_validated": len({SAME_STAT.get(i, i) for i in val}),
            "same_statistic_pairs": {k: v for k, v in SAME_STAT.items() if k in det}}


def _other(r: dict, ap11, ap12, cal12, val12, exc12, n_ok: bool, n_bad: bool, c_ok: bool) -> dict:
    rid = r["id"]
    r.setdefault("criterion_met", {"WYKRYTY": True, "NIEWYKRYTY": False}.get(r["label"].split(" + ")[0]))
    r.setdefault("strength", {"DIAGNOSTYCZNA-ZALICZONA": "DIAGNOSTYCZNA-ZALICZONA",
                              "DIAGNOSTYCZNA-NIEZALICZONA": "DIAGNOSTYCZNA-NIEZALICZONA", "BRAK": "BRAK"}.get(
        r["calibration"], r["calibration"]))
    if rid.startswith("S1-H5") or rid in ("S1-H6", "S1-H7"):
        if "EFEKT ≥ PROGU WYKLUCZONY" in r["label"]:
            fs = exc12["families"]["RR"]
            note = ("pokrycie zwalidowane w badanej rodzinie symulacji" if fs == "ZWALIDOWANE W BADANEJ RODZINIE"
                    else f"pokrycie niezwalidowane ({fs})")
            r["label"] = r["label"].replace("EFEKT ≥ PROGU WYKLUCZONY", f"{L_UB} ({note})")
            up = ap11["H5"][rid[3:]]["E2_RR_ci"][1]
            r["conclusion"] = (f"Górna granica RR (wystąpienia, bootstrap po foliach, przedział punktowy) {f3(up)} poniżej "
                               f"progu 1,5; {note}. Na typach (E3) RR bywa wyższy. Nie wykryto efektu (brak testu "
                               "równoważności).")
    if rid == "S3-P4b-VMS":
        v = ap12["reset_C"]["VMS"]
        st_p = cal12["production_VMS"]["strength_0.01"]
        strength = C12.worst_strength(st_p["P4b_reset_C_N"], st_p["P4b_p_delta"])
        crit = bool(v["reset_C"])
        lab = label(crit, strength)
        if crit and n_bad:
            lab = L_NC
        elif lab == L_DET and not (n_ok and c_ok):
            lab = L_CRIT
        r.update({"criterion_met": crit, "strength": strength, "calibration": strength, "label": lab,
                  "test": "P4b — kryterium C (adj_a − 0,5·adj_w; R16) na granicy wiersza (VMS TEST)",
                  "estimate": (f"C = {f3(v['C'])}, przedział N {ST.ci_txt(v['C_bounds'])}; Δ {ST.ci_txt(v['delta_bounds'])}; "
                               f"adj_w {ST.ci_txt(v['adj_w_bounds'])}"),
                  "reclassifications": r["reclassifications"] + f"; R16: kryterium C {'spełnione' if crit else 'niespełnione'}",
                  "calibration_detail": (f"budżet produkcyjny (B = 400): fałszywe „reset C” i p_Δ — {st_p['P4b_reset_C_N']} / "
                                         f"{st_p['P4b_p_delta']}; walidacja N (D1, komórki line): HOM "
                                         f"{d1_families(val12)['HOM|line']['status']}, HET "
                                         f"{d1_families(val12)['HET|line']['status']}; kryterium C skalibrowane: "
                                         f"{'tak' if c_ok else 'nie'}"),
                  "conclusion": ("Kryterium C niespełnione." if not crit else
                                 "Nadwyżka zależności glifów przez granicę wiersza (ponad tasowanie w wierszu) jest istotnie "
                                 "mniejsza niż połowa nadwyżki w wierszu (kryterium C); to nie jest wykazanie zerowej "
                                 "zależności." if lab == L_DET else
                                 "Na danych VMS kryterium C jest spełnione (górna granica C < 0), ale wynik nie jest "
                                 "interpretowany: " + "; ".join(x for x in (
                                     "przedziały N nie przeszły walidacji w rodzinie z heterogenicznością folio (HET)"
                                     if n_bad else "", "kryterium C nie jest skalibrowane (fałszywy reset przy ρ ≈ 0,5)"
                                     if not c_ok else "", f"siła kalibracji na kontrolach: {strength}"
                                     if strength != "ZWALIDOWANA" else "") if x) + f". Etykieta: {lab} (R16 D1).")})
    if rid == "S3-0zN":
        a = ap12["reset_C"]["answer_0_of_N_C"]
        st_p = cal12["production_VMS"]["strength_0.01"]
        strength = C12.worst_strength(st_p["P4b_reset_C_N"], st_p["P4b_p_delta"])
        vms_c = bool(ap12["reset_C"]["VMS"]["reset_C"])
        if not vms_c or a["reset_units"]:
            lab0 = L_NOT
        else:
            lab0 = label(True, strength)
            if lab0 == L_DET and not (n_ok and c_ok):
                lab0 = L_NC if n_bad else L_CRIT
        if not vms_c:
            concl = "VMS nie spełnia kryterium C, więc pytanie o unikatowość upada."
        elif a["reset_units"]:
            concl = ("Kryterium C spełniają też rękopisy: " + ", ".join(a["reset_units"]) +
                     " — osłabienie na granicy wiersza nie jest unikatowe dla VMS w badanym zbiorze.")
        else:
            concl = "Żaden badany rękopis poza VMS nie spełnia kryterium C."
        r.update({"estimate": f"resety (kryterium C): {len(a['reset_units'])} z {a['n_evaluated']} "
                              f"({', '.join(a['reset_units']) or '—'}); po Holmie (B = 20 000): {len(a['holm']['resets_after_holm'])}",
                  "reclassifications": r["reclassifications"] + f"; R16 (C): {a['verdict']}",
                  "label": lab0, "criterion_met": bool(vms_c and not a["reset_units"]), "strength": strength, "calibration": strength, "conclusion": concl})
    if rid.startswith("S4-") and r["label"] == "NIE DOTYCZY":
        r["label"] = f"{L_PRE} (Φ_init < 0,2)"
        r["conclusion"] = ("Nie testowano mechanizmu w ramach reguły wymagającej Φ_init ≥ 0,2; Φ_init = 0 oznacza brak "
                           "formuł wykrytych przy przyjętych progach i tokenizacji, nie brak wszelkiej formułowości.")
    if rid.startswith("S5-") and rid != "S5-R9.4":
        unit = rid[3:].rsplit("-", 1)[0] + "|test"
        v = rid.rsplit("-", 1)[1]
        x = ap12["series5"]["per_unit"][unit][v]
        cls = x["class_R16"]
        mask = d1_families(val12)["MASK"]["status"]
        lab = {"NIEINFORMATYWNY": "ZA MAŁO DANYCH", "NIE DOTYCZY": L_PRE, "LIKWIDUJE SWOIŚCIE": L_DET,
               "OSŁABIA": L_DET, "LIKWIDUJE NIESWOIŚCIE": L_NOT, "NIE LIKWIDUJE": L_NOT}[cls]
        if lab == L_DET and not (n_ok and c_ok and mask == "ZWALIDOWANE W BADANEJ RODZINIE"):
            lab = L_NC if (n_bad or mask == "NIEZWALIDOWANE") else L_CRIT
        ncm = x.get("NCM_specific")
        r["criterion_met"] = None if cls in ("NIEINFORMATYWNY", "NIE DOTYCZY") else cls in ("LIKWIDUJE SWOIŚCIE", "OSŁABIA")
        r["estimate"] = (f"usunięto {f3(100 * x['removed_within_share'], 1)}% par; reset C przed: "
                         f"{'tak' if x['reset_full_C'] else 'nie'}, po: {'tak' if x['reset_after_C'] else 'nie'}; "
                         + r["estimate"].split("; ", 2)[-1])
        r.update({"label": lab, "reclassifications": r["reclassifications"] + f"; R16 (C, NC-M): {cls}"
                  + ("" if ncm is None else f"; swoiste wobec NC-M: {'tak' if ncm else 'nie'}"),
                  "conclusion": {"NIEINFORMATYWNY": "Interwencja poniżej progu informatywności (< 1% par) — to nie jest "
                                                    "sprawdzenie hipotezy zwrotów.",
                                 "OSŁABIA": "Reset (kryterium C) pozostaje, a usunięcie zwrotów swoiście osłabia zależność "
                                            f"(rodzina symulacji MASK: {mask}).",
                                 "NIE LIKWIDUJE": "Usunięcie zwrotów nie zmienia resetu ani nie osłabia go swoiście.",
                                 "LIKWIDUJE SWOIŚCIE": "Usunięcie zwrotów swoiście likwiduje reset.",
                                 "LIKWIDUJE NIESWOIŚCIE": "Reset znika, ale tak samo po losowym usuwaniu.",
                                 "NIE DOTYCZY": "Brak resetu (kryterium C) przed usuwaniem — warunek wstępny niespełniony."}[cls]
                  + ("" if lab in (L_DET, L_NOT, "ZA MAŁO DANYCH", L_PRE) else
                     f" Wynik nie jest interpretowany. Etykieta: {lab} (R16 D1: przedziały N w rodzinach HET/MASK "
                     "niezwalidowane, kryterium C nieskalibrowane).")})
    if rid == "S5-R9.4":
        a = ap12["series5"]["answer_R16"]
        r.update({"reclassifications": r["reclassifications"] + f"; R16: {a['verdict']}",
                  "label": L_NOT if a["verdict"] != "POTWIERDZONA" else L_DET})
    if rid.startswith("S6-"):
        key = rid[3:].replace("-", "|")
        x = ap12["series6"][key]
        fs = exc12["families"]["LL"]
        note = ("pokrycie zwalidowane w badanej rodzinie symulacji" if fs == "ZWALIDOWANE W BADANEJ RODZINIE"
                else f"pokrycie niezwalidowane ({fs})")
        lab = x["label_R16"] + (f" + {L_UB} ({note})" if x["upper_below_threshold"] else "")
        d = x["D"]
        r.update({"label": lab, "criterion_met": bool(d["D"] > 0 and d["D_ci"][0] > 0 and d["p_rand"] < 0.01),
                  "strength": x["D_rand_strength"], "calibration": x["D_rand_strength"],
                  "calibration_detail": "bezpośrednia kalibracja p randomizacyjnego D (1000 ziaren, tasowanie obu wariantów)",
                  "estimate": r["estimate"].split("; D =")[0] + f"; D = {f3(d['D'])} {ST.ci_txt(d['D_ci'])}, "
                              f"p randomizacyjne {f3(d['p_rand'], 4)} (n par {d['n_paired']}, stron {d['n_pages']})",
                  "conclusion": ("Kontrast D " + {"WYKRYTY": "dodatni", "NIEWYKRYTY": "niewykryty",
                                                   "NIESKALIBROWANY": "nieskalibrowany"}[x["label_R16"]] +
                                 (f"; górna granica ΔLL w wariancie z alografią poniżej ustalonego progu R10.4 "
                                  f"({f3(x['threshold_R10.4'])} — dolna granica wyniku VMS, nie potwierdzona skala efektu); {note}."
                                  if x["upper_below_threshold"] else "."))})
    return r


def conclusion_number(rows: list[dict]) -> int:
    return 2 if any(r["label"] == L_DET and r["strength"] == "ZWALIDOWANA" for r in rows) else 1
