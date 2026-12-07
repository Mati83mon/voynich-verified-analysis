"""Series 11 (R15 G1): one status table for the registered results of series 1-10, built only from JSON files.

Labels (R15 G1): WYKRYTY, NIEWYKRYTY, NIESKALIBROWANY, ZA MAŁO DANYCH, EFEKT ≥ PROGU WYKLUCZONY (may accompany 2 or 3),
POZA ZAKRESEM METODY, NIE DOTYCZY. Calibration column: S11 status at alpha = 0.01 (1000 seeds, two controls) where
part B covers the test; otherwise DIAGNOSTYCZNA-ZALICZONA / DIAGNOSTYCZNA-NIEZALICZONA with the number of seeds, or BRAK.
"""
from __future__ import annotations

import json
import math

from analysis.paths import ROOT
from analysis.stats import holm

L_DET, L_NOT, L_NC, L_ND, L_EXC, L_OUT, L_NA = ("WYKRYTY", "NIEWYKRYTY", "NIESKALIBROWANY", "ZA MAŁO DANYCH",
                                               "EFEKT ≥ PROGU WYKLUCZONY", "POZA ZAKRESEM METODY", "NIE DOTYCZY")
DESIGN_BLIND = "ślepy (test i reguła przed pierwszym kontaktem z TEST)"
DESIGN_KNOWN = "efekt znany przed rejestracją (R1 §0) — replikacja/odporność, nie odkrycie"
DESIGN_SEQ = "TEST znany (projekt sekwencyjny)"
DESIGN_SPLIT = "nowy podział oglądanego korpusu (analiza odporności)"
MODEL_HELD = "TEST odłożony"


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def f3(x, nd: int = 3) -> str:
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "tak" if x else "nie"
    if isinstance(x, (int,)) and not isinstance(x, bool):
        return str(x)
    x = float(x)
    if math.isinf(x):
        return "∞" if x > 0 else "−∞"
    if math.isnan(x):
        return "nd."
    if x != 0 and abs(x) < 10 ** (-nd):
        s = f"{x:.1e}".replace("e-0", "·10⁻").replace("e-", "·10⁻")
        return s.replace(".", ",").replace("-", "−")
    return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")


def ci_txt(c, nd: int = 3) -> str:
    return f"[{f3(c[0], nd)}; {f3(c[1], nd)}]"


# ------------------------------------------------------------------------------------------------------------------
# calibration helpers
# ------------------------------------------------------------------------------------------------------------------
def s11_cal(cal: dict, test: str) -> tuple[str, str]:
    """(status at 0.01, detail) from the 1000-seed calibration (R15 B)."""
    vt = cal["vms_tests"]
    st = vt["status"][test]["0.01"]
    parts = []
    flag = False
    for ctrl, short in (("NULL-SHUF", "NS"), ("BANANA", "BAN")):
        s = vt[ctrl][test]
        lv = s["levels"]
        if lv is None:
            parts.append(f"{short}: brak p")
            continue
        a1, a5 = lv["0.01"], lv["0.05"]
        flag = flag or a1["rate_significantly_above_alpha"]
        und = f", nieokreślone {s['n_undefined']}" if s["n_undefined"] else ""
        parts.append(f"{short} {a1['k']}/{a1['n']} (α=0,01; CP {ci_txt((a1['cp_lo'], a1['cp_hi']))}), "
                     f"{a5['k']}/{a5['n']} (α=0,05){und}")
    detail = "; ".join(parts) + (" — odsetek istotnie > α (D1)" if flag else "")
    return st, detail


def cal_label_ok(status: str) -> bool:
    return status not in ("LIBERALNA", "DIAGNOSTYCZNA-NIEZALICZONA")


def label_for(criterion: bool | None, cal_status: str, excluded: bool = False) -> str:
    if criterion is None:
        return L_ND
    if not cal_label_ok(cal_status):
        lab = L_NC
    else:
        lab = L_DET if criterion else L_NOT
    if excluded and lab != L_DET:
        lab = f"{lab} + {L_EXC}"
    return lab


def cal_strength(cal_status: str) -> str:
    return {"POTWIERDZONA": "kalibracja potwierdzona na 1000 ziarnach przy α = 0,01",
            "NIEROZSTRZYGNIĘTA": "kalibracja przy α = 0,01 nierozstrzygnięta (1000 ziaren)",
            "LIBERALNA": "kontrola daje za dużo fałszywych alarmów",
            "DIAGNOSTYCZNA-ZALICZONA": "kalibracja tylko diagnostyczna (kontrola jednoziarnowa lub MS-50)",
            "DIAGNOSTYCZNA-NIEZALICZONA": "kontrola diagnostyczna niezaliczona",
            "BRAK": "bez kontroli kalibracyjnej"}.get(cal_status, cal_status)


# ------------------------------------------------------------------------------------------------------------------
def row(**kw) -> dict:
    base = {"id": "", "series": "", "test": "", "estimate": "", "decision_original": "", "reclassifications": "",
            "calibration": "", "calibration_detail": "", "indep_model": "", "indep_design": "", "label": "",
            "conclusion": "", "sources": []}
    base.update(kw)
    return base


def series1_rows(ap: dict, cal: dict) -> list[dict]:
    d1 = load("results/test/decisions.json")
    s3 = load("results/series3/test/decisions.json")["series1_VMS"]
    sec = ap["secondary_holm"]["p_holm_R15"]
    rows = []
    # H0
    h0 = ap["H0"]
    est = "; ".join(f"{k}: czułość {f3(v['sensitivity'])}, precyzja {f3(v['precision'])}, κ {f3(v['kappa'])} "
                    f"(TP {v['TP']}, FP {v['FP']}, FN {v['FN']}, TN {v['TN']})" for k, v in h0.items())
    rows.append(row(id="S1-H0", series="1", test="H0 — odczyt skanów a ZL3b (4 folia TEST)", estimate=est,
                    decision_original="zgodność ≥ 90% dla każdej cechy: tak", reclassifications="R15 F: macierze pomyłek",
                    calibration="BRAK", calibration_detail="porównanie dwóch odczytów (ZL3b = odniesienie)",
                    indep_model="nie dotyczy", indep_design=DESIGN_BLIND, label=L_DET,
                    conclusion="Na 4 foliach TEST odczyt krawędzi wierszy ze skanów zgadza się z ZL3b w trzech cechach "
                               "binarnych; to nie jest walidacja całej transliteracji (4 folia, odczyt wykonany przez "
                               "model znający hipotezy).",
                    sources=["results/scan_check/comparison.json"]))
    # H1a-c
    for t in ("H1a", "H1b", "H1c"):
        o = d1[t]
        crit = bool(o["effect_criterion"] and o["p_holm"] < 0.01)
        st, det = s11_cal(cal, t)
        lab = label_for(crit, st)
        rows.append(row(id=f"S1-{t}", series="1", test=f"{t} — glif krawędzi wiersza (E)",
                        estimate=f"E = {f3(o['detail']['E'])}, p_Holm = {f3(o['p_holm'], 4)}",
                        decision_original="dodatni" if o["positive"] else "niedodatni",
                        reclassifications=f"R7: {'dodatni' if s3[t]['positive_R7'] else 'niedodatni'}",
                        calibration=st, calibration_detail=det, indep_model=MODEL_HELD, indep_design=DESIGN_KNOWN,
                        label=lab, conclusion=_concl_effect(t, lab, st, "pozycyjny efekt glifu na krawędzi wiersza"),
                        sources=["results/test/decisions.json", "results/series11/calibration.json"]))
    # H2
    h2 = d1["H2"]
    est = "; ".join(f"{k}: odtworzony przez {', '.join(v['reproduced_by']) or 'żaden'}" for k, v in h2.items())
    rows.append(row(id="S1-H2", series="1", test="H2 — czy opublikowany Naibbe odtwarza H1", estimate=est,
                    decision_original="H1b, H1c niewyjaśnione przez Naibbe", calibration="BRAK",
                    indep_model=MODEL_HELD, indep_design=DESIGN_KNOWN, label=L_NOT,
                    conclusion="Badane konfiguracje Naibbe nie odtwarzają efektów H1b/H1c; to dotyczy tych konfiguracji, "
                               "nie całej rodziny szyfrów.", sources=["results/test/decisions.json"]))
    # H3
    for t in ("H3-first", "H3-last"):
        o = d1[t]
        crit = bool(o["effect_criterion"] and sec[t] < 0.01)
        st, det = s11_cal(cal, t)
        lab = label_for(crit, st)
        rows.append(row(id=f"S1-{t}", series="1", test=f"{t} — glif a pozycja (U)",
                        estimate=f"U = {f3(o['detail']['U_VMS']['U_median'], 4)}, p_Holm(R15) = {f3(sec[t], 4)}",
                        decision_original="dodatni" if o["positive"] else "niedodatni",
                        reclassifications=f"R7: {'dodatni' if s3[t]['positive_R7'] else 'niedodatni'}; R15: Holm z p H5–H7/H12 wg S11",
                        calibration=st, calibration_detail=det, indep_model=MODEL_HELD, indep_design=DESIGN_BLIND,
                        label=lab, conclusion=_concl_effect(t, lab, st, "zależność glifu od pozycji w wierszu"),
                        sources=["results/test/decisions.json", "results/series11/apply.json",
                                 "results/series11/calibration.json"]))
    # H4
    o = d1["H4"]
    crit = bool(o["effect_criterion"] and o["p_holm"] < 0.01)
    st, det = s11_cal(cal, "H4")
    lab = label_for(crit, st)
    rows.append(row(id="S1-H4", series="1", test="H4 — zależność przez granicę wiersza (iloraz R)",
                    estimate=f"R = {f3(o['detail']['R'])} {ci_txt(o['detail']['R_ci'])} (zakres bootstrapu)",
                    decision_original="dodatni" if o["positive"] else "niedodatni",
                    reclassifications=f"R7: {'dodatni' if s3['H4']['positive_R7'] else 'niedodatni'} (NULL-SHUF-50 7/50)",
                    calibration=st, calibration_detail=det, indep_model=MODEL_HELD, indep_design=DESIGN_BLIND,
                    label=lab, conclusion=_concl_effect("H4", lab, st, "osłabienie zależności glifów na granicy wiersza "
                                                        "(miara R; następca: P4b, seria 3)"),
                    sources=["results/test/decisions.json", "results/series11/calibration.json"]))
    # H5-H7
    h5 = ap["H5"]
    prim_raw = _primary_raw()
    prim_raw_r15 = dict(prim_raw, H5a=h5["H5a"]["E1_p_strat"])
    prim_r15 = holm(prim_raw_r15)
    for t in ("H5a", "H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7"):
        o, e = d1[t], h5[t]
        ph = prim_r15["H5a"] if t == "H5a" else sec[t]
        crit = bool(e["RR"] >= 1.5 and ph < 0.01)
        excl = bool(e["E2_RR_ci"][1] < 1.5)
        cs = "DIAGNOSTYCZNA-ZALICZONA" if o["negative_control_ok"] else "DIAGNOSTYCZNA-NIEZALICZONA"
        lab = label_for(crit, cs, excl)
        note = (" Efekt znika bez słów sh- (E2 serii 1, eksploracyjnie)." if t == "H5b-s" else "")
        rows.append(row(id=f"S1-{t}", series="1", test=f"{t} — słowo wnętrza z dopisanym/zmienionym glifem (RR)",
                        estimate=(f"RR = {f3(e['RR'])}, przedział bootstrapu po foliach {ci_txt(e['E2_RR_ci'])}; "
                                  f"p Fishera {f3(e['p_fisher'], 4)}, p warstwowe {f3(e['E1_p_strat'], 4)}; "
                                  f"typy: RR {f3(e['E3_types']['RR'])}, p {f3(e['E3_types']['p_fisher'], 4)}"),
                        decision_original="dodatni" if o["positive"] else "niedodatni",
                        reclassifications=f"R15: p_Holm z permutacji warstwowej = {f3(ph, 4)}",
                        calibration=cs, calibration_detail="kontrola jednoziarnowa serii 1 (NULL-SHUF / BANANA)",
                        indep_model=MODEL_HELD, indep_design=DESIGN_KNOWN if t == "H6" else DESIGN_BLIND, label=lab,
                        conclusion=_concl_h5(t, lab, e) + note,
                        sources=["results/test/decisions.json", "results/series11/apply.json"]))
    # H8
    o = d1["H8"]
    rows.append(row(id="S1-H8", series="1", test="H8 — model języka z pozycją",
                    estimate=f"G = {f3(o['detail']['G'])} {ci_txt(o['detail']['G_ci'])}, max G kontroli {f3(o['detail']['max_control_G'])}",
                    decision_original="niedodatni (kryterium efektu: G ≥ 2 × max G kontroli)",
                    calibration="DIAGNOSTYCZNA-ZALICZONA" if o["negative_control_ok"] else "DIAGNOSTYCZNA-NIEZALICZONA",
                    indep_model=MODEL_HELD, indep_design=DESIGN_BLIND, label=L_NOT,
                    conclusion="Przewaga modelu z pozycją jest istotna, ale nie przekracza zarejestrowanego progu "
                               "względem kontroli; brak testu wykluczenia wielkości.",
                    sources=["results/test/decisions.json"]))
    # H9, H10, H11
    rows.append(row(id="S1-H9", series="1", test="H9 — odporność H1 (IT2a, ręce, przerwy, spacje)",
                    estimate=json.dumps(d1["H9"]["per_hypothesis"], ensure_ascii=False),
                    decision_original="dodatni" if d1["H9"]["positive"] else "niedodatni", calibration="BRAK",
                    indep_model=MODEL_HELD, indep_design=DESIGN_KNOWN, label=L_DET if d1["H9"]["positive"] else L_NOT,
                    conclusion="Efekty H1a/H1b utrzymują się w IT2a, w obrębie rąk i przy innej obsłudze przerw i spacji.",
                    sources=["results/test/decisions.json"]))
    laws = d1["H10"]["laws"]
    n_spec = sum(1 for v in laws.values() if v.get("specific_to_VMS"))
    rows.append(row(id="S1-H10", series="1", test="H10 — „prawa” Stalneckera",
                    estimate=f"replikacja na TEST i brak odtworzenia przez kontrole Naibbe: {n_spec}/{len(laws)}",
                    decision_original=f"specyficzne dla VMS: {n_spec}/{len(laws)}", calibration="BRAK",
                    indep_model=MODEL_HELD, indep_design="prawa opublikowane wcześniej na całym tekście", label=L_DET,
                    conclusion=f"{n_spec} z {len(laws)} ilorazów replikuje się na TEST i nie jest odtwarzanych przez "
                               "badane kontrole (zamiast: „specyficzne dla VMS”).",
                    sources=["results/test/decisions.json"]))
    o = d1["H11"]
    st11 = "DIAGNOSTYCZNA-ZALICZONA" if o["negative_control_ok"] else "DIAGNOSTYCZNA-NIEZALICZONA"
    rows.append(row(id="S1-H11", series="1", test="H11 — związek słownictwa z sekcją (dawniej „test semantyczny”)",
                    estimate=f"trafność {f3(o['detail']['accuracy'])} vs losowe słowniki {f3(o['detail']['random_mean'])}, "
                             f"p_Holm = {f3(o['p_holm'], 4)}",
                    decision_original="dodatni" if o["positive"] else "niedodatni", calibration=st11,
                    calibration_detail="1000 losowych słowników + permutacja etykiet sekcji",
                    indep_model=MODEL_HELD, indep_design=DESIGN_BLIND,
                    label=label_for(bool(o["effect_criterion"] and o["p_holm"] < 0.01), st11),
                    conclusion="Rozkład słownictwa zależy od sekcji; to nie dotyczy znaczenia słów, a ręka i sekcja są "
                               "nierozdzielne (w obrębie ręki 3 brak przewagi).",
                    sources=["results/test/decisions.json"]))
    # H12
    for t, e in (("H12a", "F"), ("H12b", "L")):
        n = ap["H12"][f"s1|VMS|{e}"]
        crit = bool(n["nested"]["dLL"] > 0 and n["nested"]["dLL_ci"][0] > 0 and sec[t] < 0.01)
        key = "P5a-N" if e == "F" else "P5b-N"
        st, det = s11_cal(cal, key)
        lab = label_for(crit, st)
        rows.append(row(id=f"S1-{t}", series="1", test=f"{t} — przekształcenie słowa vs słownictwo pozycji (ΔLL)",
                        estimate=(f"ΔLL (zagnieżdżone LOO) = {f3(n['nested']['dLL'])} {ci_txt(n['nested']['dLL_ci'])}; "
                                  f"pierwotnie {f3(n['original']['dLL'])}; b′ {f3(n['b_both'], 0)} → {f3(n['b_both_nested'], 0)}"),
                        decision_original="dodatni" if d1[t]["positive"] else "niedodatni",
                        reclassifications=(f"R7: {'dodatni' if s3[t]['positive_R7'] else 'niedodatni'}; "
                                           f"R15: p_Holm = {f3(sec[t], 4)}"),
                        calibration=st, calibration_detail=det + f" (test {key})", indep_model=MODEL_HELD,
                        indep_design=DESIGN_BLIND, label=lab,
                        conclusion=_concl_effect(t, lab, st, "przewaga predykcyjna modelu z regułą przekształcenia "
                                                 "krawędzi (nie identyfikacja historycznej operacji)"),
                        sources=["results/series11/apply.json", "results/series11/calibration.json"]))
    return rows


def _primary_raw() -> dict:
    r = {}
    h1 = load("results/test/H1.json")
    for t in ("H1a", "H1b", "H1c"):
        r[t] = h1[t]["VMS"]["p"]
    r["H4"] = load("results/test/H4.json")["VMS"]["p"]
    r["H5a"] = load("results/test/H5.json")["H5a"]["p"]
    r["H8"] = load("results/test/H8.json")["VMS"]["p"]
    return r


def _concl_effect(t: str, lab: str, st: str, what: str) -> str:
    if lab == L_DET:
        return f"Wykryto: {what}; {cal_strength(st)}."
    if lab.startswith(L_NC):
        return f"Nierozstrzygnięte: {what} — {cal_strength(st)}, więc wynik nie jest interpretowany."
    if lab.startswith(L_NOT):
        return f"Nie wykryto: {what} (bez wykluczenia wielkości)."
    return f"{lab}: {what}."


def _concl_h5(t: str, lab: str, e: dict) -> str:
    if lab == L_DET:
        return (f"Tokeny krawędzi częściej są słowem wnętrza po dopisaniu glifu (RR {f3(e['RR'])}), także przy "
                "permutacji w obrębie folio.")
    if L_EXC in lab:
        return f"Efekt o wielkości progu (RR ≥ 1,5) wykluczony: górna granica {f3(e['E2_RR_ci'][1])}."
    return "Nie wykryto (bez wykluczenia progu)."


# ------------------------------------------------------------------------------------------------------------------
def series2_rows(ap: dict, cal: dict) -> list[dict]:
    s3d = load("results/series3/test/decisions.json")
    units = load("results/series2/test/units.json")
    v = units["VMS"]["tests"]
    p_r15 = {k: x["p"] for k, x in v.items() if "undefined" not in x}
    nest = {"P5a": ap["H12"]["s2|VMS|F"]["nested"], "P5b": ap["H12"]["s2|VMS|L"]["nested"]}
    for k in ("P5a", "P5b"):
        p_r15[k] = nest[k]["p"]
    adj = holm(p_r15)
    rows = []
    for t in ("P1-sel", "P2-sel", "P3-first", "P3-last", "P4", "P5a", "P5b"):
        x = v[t]
        r7 = s3d["series2_VMS"][t]
        if t in ("P5a", "P5b"):
            eff = bool(nest[t]["dLL"] > 0 and nest[t]["dLL_ci"][0] > 0)
            est = f"ΔLL (zagn. LOO) = {f3(nest[t]['dLL'])} {ci_txt(nest[t]['dLL_ci'])}"
            st, det = s11_cal(cal, f"{t}-N")
        else:
            eff = bool(x.get("effect_ok"))
            est = _s2_est(t, x)
            st, det = s11_cal(cal, t)
        crit = bool(eff and adj[t] < 0.01)
        lab = label_for(crit, st)
        rows.append(row(id=f"S2-{t}", series="2", test=f"{t} (VMS TEST)", estimate=est + f"; p_Holm(R15) {f3(adj[t], 4)}",
                        decision_original="dodatni" if r7["original_positive"] else "niedodatni",
                        reclassifications=f"R7: {'dodatni' if r7['positive_R7'] else 'niedodatni'}",
                        calibration=st, calibration_detail=det, indep_model=MODEL_HELD, indep_design=DESIGN_SEQ,
                        label=lab, conclusion=_concl_effect(t, lab, st, "efekt krawędzi wiersza w VMS"),
                        sources=["results/series2/test/units.json", "results/series3/test/decisions.json",
                                 "results/series11/calibration.json"]))
    h8 = s3d["series2_VMS"]["H8b"]
    st, det = s11_cal(cal, "H8b")
    rows.append(row(id="S2-H8b", series="2", test="H8b (VMS TEST)", estimate=f"G = {f3(h8['G'])} {ci_txt(h8['G_ci'])}",
                    decision_original="dodatni" if h8["original_positive"] else "niedodatni",
                    reclassifications=f"R7: {'dodatni' if h8['positive_R7'] else 'niedodatni'}",
                    calibration=st, calibration_detail=det, indep_model=MODEL_HELD, indep_design=DESIGN_SEQ,
                    label=label_for(bool(h8["effect_criterion"]), st),
                    conclusion=_concl_effect("H8b", label_for(bool(h8["effect_criterion"]), st), st,
                                             "przewaga modelu z pozycją (H8b)"),
                    sources=["results/series3/test/decisions.json"]))
    # R5.4
    r54 = s3d["R5.4_R7"]
    p4 = ap["P4b"]["R5.4_P4"]
    msonly = ap["R5.4_manuscripts_only"]
    sens_p5 = _p5_sensitive(ap)
    for ref in ("REF-LAT", "REF-ALL"):
        cls = {k: x["class"] for k, x in r54[ref]["per_test"].items()}
        cls_r15 = dict(cls, P4=p4[ref]["class_P4_M"])
        n_exc = sum(1 for c in cls_r15.values() if c == "WYJĄTKOWY")
        n_not = sum(1 for c in cls_r15.values() if c == "NIEWYJĄTKOWY")
        verdict = "wyjątkowe" if n_exc >= 5 and n_not == 0 else "niewyjątkowe" if n_not >= 5 else "mieszane"
        est = ", ".join(f"{k}: {_cls_word(c)}" for k, c in cls_r15.items())
        ms = ", ".join(f"{k}: {_cls_word(c)}" for k, c in msonly[ref]["per_test"].items())
        lab = L_DET if verdict == "wyjątkowe" else L_NOT
        rows.append(row(id=f"S2-R5.4-{ref}", series="2", test=f"R5.4 — porównanie z jednostkami {ref}",
                        estimate=est, decision_original=f"R7: {r54[ref]['verdict']}",
                        reclassifications=(f"R15: P4 wg M* = {_cls_word(p4[ref]['class_P4_M'])}; werdykt {verdict}; "
                                           f"tylko pojedyncze rękopisy (opisowo): {ms}; "
                                           f"P5 wrażliwe na H12-N: {'tak' if sens_p5 else 'nie'}"),
                        calibration="DIAGNOSTYCZNA-ZALICZONA", calibration_detail="pozytywność jednostek wg R7 (MS-50)",
                        indep_model=MODEL_HELD, indep_design="korpusy dyplomatyczne: ślepy; VMS: TEST znany", label=lab,
                        conclusion=("Na tle badanego zbioru jednostek odniesienia " +
                                    ("profil VMS przekracza wszystkie jednostki w ≥ 5 z 7 testów."
                                     if verdict == "wyjątkowe" else
                                     f"profil VMS nie przekracza wszystkich jednostek (werdykt: {verdict}); "
                                     "to nie jest twierdzenie o „typowości dla średniowiecza”.")),
                        sources=["results/series3/test/decisions.json", "results/series11/apply.json"]))
    return rows


def _cls_word(c: str) -> str:
    return {"WYJĄTKOWY": "przekracza wszystkie badane jednostki", "NIEWYJĄTKOWY": "jest jednostka co najmniej tak silna",
            "NIEROZSTRZYGNIĘTY": "nierozstrzygnięte"}.get(c, c)


def _s2_est(t: str, x: dict) -> str:
    if "undefined" in x:
        return "nieobliczalny"
    if t in ("P1-sel", "P2-sel"):
        return f"E = {f3(x['E'])}"
    if t.startswith("P3"):
        return f"U = {f3(x['U'], 4)}"
    if t == "P4":
        return f"R = {f3(x['R'])} {ci_txt(x['R_ci'])}"
    return f"ΔLL = {f3(x['dLL'])}"


def _p5_sensitive(ap: dict) -> bool:
    h = ap["H12"]
    out = False
    for e in ("F", "L"):
        vms = h[f"s2|VMS|{e}"]["nested"]["dLL"]
        for k, v in h.items():
            if not k.startswith("s2|") or k.startswith("s2|VMS|") or not k.endswith(f"|{e}"):
                continue
            n = v["nested"]
            if n["dLL"] >= vms and n["dLL"] > 0 and n["dLL_ci"][0] > 0:
                out = True
    return out


# ------------------------------------------------------------------------------------------------------------------
def series3_rows(ap: dict, cov: dict) -> list[dict]:
    p = ap["P4b"]
    ans = p["answer_0_of_N"]
    rec = p["records"]["s3-test|VMS|2|"]
    val = ans["validity"]["VMS"]["overall"]
    ist = p["interval_status"]
    crit = bool(rec["reset_M"])
    if ist != "SKALIBROWANY" or val == "LIBERALNA":
        lab = L_NC
    else:
        lab = L_DET if crit else L_NOT
    b = rec["bounds_M"]
    rows = [row(id="S3-P4b-VMS", series="3", test="P4b — reset zależności na granicy wiersza (VMS TEST)",
                estimate=(f"Δ = {f3(rec['delta'])}, przedział {p['M_star']} {ci_txt(b['delta'])}; ρ = {f3(rec['rho'])}, "
                          f"górna granica {f3(b['rho'][1])}; adj_w dolna {f3(b['adj_w'][0])}"),
                decision_original="reset (R7.2, przedział Q)",
                reclassifications=f"R15: reset wg {p['M_star']} = {'tak' if crit else 'nie'}; kryterium bez ilorazu: "
                                  f"{'tak' if rec['reset_ratio_free_M'] else 'nie'}",
                calibration=val, calibration_detail=(f"ważność P4b (1000 ziaren, VMS): {json.dumps(ans['validity']['VMS'], ensure_ascii=False)}; "
                                                     f"przedział: {ist}"),
                indep_model="nie dotyczy (bez modelu)", indep_design=DESIGN_SEQ, label=lab,
                conclusion=("Zależność glifów sąsiednich słów (nadwyżka nad tasowaniem w wierszu) zeruje się na granicy "
                            "wiersza w VMS; " + cal_strength("POTWIERDZONA" if val == "POTWIERDZONA" else val)
                            if lab == L_DET else f"{lab}: reset VMS."),
                sources=["results/series11/apply.json", "results/series11/calibration.json", "results/series11/coverage.json"])]
    holm_r = ans["holm"]["resets_after_holm"]
    lab0 = L_NOT if ans["reset_units_M"] else L_DET
    rows.append(row(id="S3-0zN", series="3", test="P4b — „0 z N rękopisów zeruje zależność jak VMS”",
                    estimate=f"resety wg {p['M_star']}: {len(ans['reset_units_M'])} z {ans['n_evaluated']} "
                             f"({', '.join(ans['reset_units_M']) or '—'}); po Holmie (B = 20 000): {len(holm_r)}",
                    decision_original="nie utrzymuje się (3 resety; po Holmie przy B = 400: 0)",
                    reclassifications=f"R15: {ans['verdict_0_of_N']}",
                    calibration=K_worst(ans["validity"]["VMS"]["false_reset_M"], ans["validity"]["LAT-DIPL"]["false_reset_M"]),
                    calibration_detail=(f"fałszywe „reset” (1000 ziaren, VMS i LAT-DIPL): "
                                        f"{ans['validity']['VMS']['false_reset_M']} / {ans['validity']['LAT-DIPL']['false_reset_M']}; "
                                        f"p_Δ pod BANANA na LAT-DIPL: {ans['validity']['LAT-DIPL']['banana_p_delta_0.01']} "
                                        f"(dlatego klasa P4 w R5.4 = nierozstrzygnięta); V1 wg M*: "
                                        f"{'zaliczone' if ans['validity']['V1_passes'] else 'niezaliczone'}"),
                    indep_model="nie dotyczy", indep_design="rękopisy: ślepy (seria 2); VMS: TEST znany",
                    label=lab0, conclusion=("Reset nie jest unikatowy dla VMS w badanym zbiorze: " +
                                            ", ".join(ans["reset_units_M"]) + " też go spełniają."
                                            if ans["reset_units_M"] else "Żaden badany rękopis nie spełnia kryterium."),
                    sources=["results/series11/apply.json"]))
    return rows


def K_worst(*s: str) -> str:
    order = {"LIBERALNA": 0, "NIEROZSTRZYGNIĘTA": 1, "POTWIERDZONA": 2}
    return min(s, key=lambda x: order[x])


def series4_rows(ap: dict) -> list[dict]:
    s4 = ap["series4"]
    rows = []
    lab_map = {"NIE DOTYCZY": L_NA, "NIE POTWIERDZONO": L_NOT, "NIEOCENIANY": L_ND,
               "FORMUŁA WYJAŚNIA RESET": L_DET, "FORMUŁA WYJAŚNIA CZĘŚĆ": L_DET}
    for k in ("deu-ref-F002|test", "deu-ref-F007|test", "deu-ref-F281|test", "VMS|test", "VMS-SB|test", "VMS-HA|test"):
        v = s4["per_unit"][k]
        est = f"Φ_init = {f3(v['phi_init'])}" + (f", D = {f3(v['D'])}, p_D = {f3(v['p_D'], 4)}" if v["split_evaluated"] else "")
        rows.append(row(id=f"S4-{k.split('|')[0]}", series="4", test=f"R8.2 mechanizm formułowy — {k.split('|')[0]}",
                        estimate=est, decision_original=v["decision_R8"], reclassifications=f"R15: {v['label_R15']}",
                        calibration="DIAGNOSTYCZNA-ZALICZONA", calibration_detail="kontrola NC-S (podział po parzystości)",
                        indep_model="nie dotyczy", indep_design=DESIGN_SEQ, label=lab_map[v["label_R15"]],
                        conclusion={"NIE DOTYCZY": "Formuł początkowych za mało, by mechanizm formułowy mógł działać.",
                                    "NIE POTWIERDZONO": "Nie potwierdzono mechanizmu formułowego (analiza obserwacyjna, "
                                                        "bez testu równoważności).",
                                    "NIEOCENIANY": "Za mało par w podzbiorach.",
                                    }.get(v["label_R15"], "Formuły wyjaśniają (część) resetu."),
                        sources=["results/series11/apply.json", "results/series4/mechanism.json"]))
    c = s4["counts"]
    rows.append(row(id="S4-96", series="4", test="R8.2 — wszystkie jednostki (opisowo)",
                    estimate=", ".join(f"{k}: {n}" for k, n in sorted(c.items())),
                    decision_original="BRAK MECHANIZMU FORMUŁOWEGO (zbiorczo)", reclassifications="R15 D1",
                    calibration="DIAGNOSTYCZNA-ZALICZONA", indep_model="nie dotyczy", indep_design=DESIGN_SEQ,
                    label="opis", conclusion="Etykieta zbiorcza rozbita na NIE DOTYCZY / NIE POTWIERDZONO / NIEOCENIANY.",
                    sources=["results/series11/apply.json"]))
    return rows


def series5_rows(ap: dict) -> list[dict]:
    s5 = ap["series5"]
    lab_map = {"NIEINFORMATYWNY": L_ND, "NIE DOTYCZY": L_NA, "LIKWIDUJE SWOIŚCIE": L_DET, "OSŁABIA": L_DET,
               "LIKWIDUJE NIESWOIŚCIE": L_NOT, "NIE LIKWIDUJE": L_NOT}
    rows = []
    for unit in ("deu-ref-F002|test", "deu-ref-F281|test", "VMS|test"):
        for v in ("C1", "C2"):
            x = s5["per_unit"][unit][v]
            sp = x["specificity_R9.2prime"]["NCR"]
            est = (f"usunięto {f3(100 * x['removed_within_share'], 1)}% par; reset po usunięciu wg M*: "
                   f"{'tak' if x['reset_after_M'] else 'nie'}")
            if sp.get("evaluated"):
                est += (f"; Δ^R {f3(sp['delta_after'])} vs q05 {f3(sp['delta_q05'])}, adj_w^R {f3(sp['adj_w_after'])} "
                        f"vs q05 {f3(sp['adj_w_q05'])}")
            rows.append(row(id=f"S5-{unit.split('|')[0]}-{v}", series="5", test=f"R9 usuwanie zwrotów {v} — {unit.split('|')[0]}",
                            estimate=est, decision_original=x["class_R9"], reclassifications=f"R15 (M*, R9.2′): {x['class_R15']}",
                            calibration="DIAGNOSTYCZNA-ZALICZONA", calibration_detail="kontrole NC-R/NC-F (100 losowań)",
                            indep_model="nie dotyczy", indep_design=DESIGN_SEQ, label=lab_map[x["class_R15"]],
                            conclusion=_concl_s5(x["class_R15"]), sources=["results/series11/apply.json"]))
    a = s5["answer_R15"]
    rows.append(row(id="S5-R9.4", series="5", test="R9.4 — czy reset to efekt częstych zwrotów",
                    estimate=f"werdykt {a['verdict']}", decision_original=load("results/series5/decisions.json")["answer_TEST"]["verdict"]
                    if "answer_TEST" in load("results/series5/decisions.json") else "NIEPOTWIERDZONA",
                    reclassifications=f"R15: {a['verdict']}", calibration="DIAGNOSTYCZNA-ZALICZONA",
                    indep_model="nie dotyczy", indep_design=DESIGN_SEQ, label=L_NOT if a["verdict"] != "POTWIERDZONA" else L_DET,
                    conclusion="Reset pozostaje po usunięciu najczęstszych zwrotów w obu rejestrach; zwroty mogą go "
                               "osłabiać (zob. wiersze jednostek), ale go nie wyjaśniają.",
                    sources=["results/series11/apply.json"]))
    return rows


def _concl_s5(c: str) -> str:
    return {"NIEINFORMATYWNY": "Nic nie usunięto — to nie jest sprawdzenie hipotezy zwrotów.",
            "NIE LIKWIDUJE": "Usunięcie zwrotów nie zmienia resetu ani nie osłabia go swoiście.",
            "OSŁABIA": "Reset pozostaje, ale usunięcie zwrotów swoiście osłabia zależność (Δ i adj_w poniżej kontroli).",
            "LIKWIDUJE SWOIŚCIE": "Usunięcie zwrotów swoiście likwiduje reset.",
            "LIKWIDUJE NIESWOIŚCIE": "Reset znika, ale tak samo po losowym usuwaniu.",
            "NIE DOTYCZY": "Brak resetu przed usuwaniem."}[c]


def series6_rows(ap: dict) -> list[dict]:
    rows = []
    for k, v in ap["series6"].items():
        lab = v["label_R15"] + (f" + {L_EXC}" if v["VMS_scale_excluded"] else "")
        dn = v["D_nested"]
        rows.append(row(id=f"S6-{k.replace('|', '-')}", series="6", test=f"R10 alografia pozycyjna — {k}",
                        estimate=(f"ΔLL_A (zagn.) {f3(v['dLL_A_nested']['dLL'])} {ci_txt(v['dLL_A_nested']['dLL_ci'])}; "
                                  f"D = ΔLL_A − ΔLL_Z = {f3(dn['D'])} {ci_txt(dn['D_ci'])}, p {f3(dn['p'], 4)} "
                                  f"(n par {dn['n_paired']})"),
                        decision_original=v["classification_R10"],
                        reclassifications=f"R15: {v['label_R15']}; próg skali VMS {f3(v['VMS_lower_bound_R10.4'])}",
                        calibration=v["worst_control"], calibration_detail=json.dumps(v["control_status_0.01"], ensure_ascii=False),
                        indep_model=MODEL_HELD, indep_design="korpusy alograficzne: ślepy", label=lab,
                        conclusion=("Standardowe formy pozycyjne w badanej reprezentacji " +
                                    ("nie wytwarzają efektu o skali VMS (górna granica poniżej progu R10.4)"
                                     if v["VMS_scale_excluded"] else "— skala VMS nie jest wykluczona") +
                                    ("; test kontrastu nieskalibrowany." if v["label_R15"] == L_NC else
                                     "; kontrast D " + ("dodatni." if v["label_R15"] == L_DET else "niewykryty."))),
                        sources=["results/series11/apply.json", "results/series11/calibration.json"]))
    return rows


def series7_10_rows() -> list[dict]:
    rows = []
    s7 = load("results/series7/solve_vms.json")["candidates"]
    n_c1 = sum(1 for v in s7.values() if v["C1"])
    rows.append(row(id="S7-C1", series="7", test="Solver podstawieniowy na VMS (11 skalibrowanych par × U1/U2)",
                    estimate=f"C1 (G_TEST ≥ τ): {n_c1}/{len(s7)}",
                    decision_original="wniosek 2", calibration="DIAGNOSTYCZNA-ZALICZONA",
                    calibration_detail="kalibracja solvera na tekstach znanych (R11)", indep_model=MODEL_HELD,
                    indep_design=DESIGN_SEQ, label=L_NOT,
                    conclusion="Solver nie odzyskał podstawienia w 11 skalibrowanych parach (wariant × język); progi zależą "
                               "od domeny modelu języka (seria 9), więc to nie wyklucza podstawienia w innym języku/domenie.",
                    sources=["results/series7/solve_vms.json"]))
    dec = load("results/series7/structure.json")["decision"]["deltas"]
    names = {"class": "klasy słów poprawiają przewidywanie", "pos": "pozycja w wierszu zmienia następstwo klas",
             "hand": "ręka zmienia następstwo klas", "dep": "kolejność sąsiadów (przejścia)", "sec": "sekcja"}
    for k, v in dec.items():
        cs = "DIAGNOSTYCZNA-ZALICZONA" if v["control_passes"] else "DIAGNOSTYCZNA-NIEZALICZONA"
        lab = label_for(bool(v["detected"] or (v["ZL3b_lower_gt0"] and v["ZL3b_p_holm"] < 0.01)), cs)
        rows.append(row(id=f"S7-B-{k}", series="7", test=f"HMM — {names.get(k, k)}",
                        estimate=f"p_Holm (ZL3b) {f3(v['ZL3b_p_holm'], 4)}; kontrola {v['control']}: {v['control_hits']}/10",
                        decision_original="wykryty" if v["detected"] else "niewykryty",
                        calibration=cs, calibration_detail="10 ziaren kontroli (diagnostycznie)",
                        indep_model=MODEL_HELD, indep_design=DESIGN_SEQ, label=lab,
                        conclusion=("Efekt zostaje po tasowaniu w wierszach (10/10) — przewaga modelu nie dowodzi roli "
                                    "kolejności sąsiadów." if k == "dep" else _concl_effect(k, lab, cs, names.get(k, k))),
                        sources=["results/series7/structure.json"]))
    rows.append(row(id="S7-D", series="7", test="Minimalne generatory (26 konfiguracji)",
                    estimate="najlepsza konfiguracja 4/16 cech (D7)", decision_original="nierozstrzygnięte (próg 13/16)",
                    calibration="DIAGNOSTYCZNA-ZALICZONA", indep_model="nie dotyczy", indep_design=DESIGN_SEQ, label=L_NOT,
                    conclusion="Żaden z badanych minimalnych generatorów nie odtwarza cech wiersza; to dotyczy tych "
                               "implementacji (np. self-citation w wersji minimalnej), nie całych rodzin hipotez.",
                    sources=["results/series7/CONCLUSIONS_S7.md"]))
    rows.append(row(id="S7-E", series="7", test="Ilustracje — poziom 2 (rośliny)", estimate="kalibracja E-CAL-2 niewykonalna",
                    decision_original="poziom 2 zablokowany", calibration="BRAK", indep_model="nie dotyczy",
                    indep_design=DESIGN_SEQ, label=L_OUT,
                    conclusion="Brak skalibrowanej metody rozpoznawania roślin; poziom 1 to podobieństwo układu strony.",
                    sources=["results/series7/CONCLUSIONS_S7.md"]))
    s8 = load("results/series8/vms.json")["per_language"]
    gmax = max(max(v["G_test_ZL3b"]) for v in s8.values())
    rows.append(row(id="S8-VD", series="8", test="Dekoder szyfru rozwlekłego (LAT, ITA, ARA × 5 ziaren × 2 transliteracje)",
                    estimate=f"V1 spełnione: {sum(1 for v in s8.values() if v['V1'])}/{len(s8)} języków; max G_TEST (ZL3b) {f3(gmax)}",
                    decision_original="wniosek 2", calibration="DIAGNOSTYCZNA-ZALICZONA",
                    calibration_detail="kalibracja CER na Naibbe/K5 (5 ziaren)", indep_model=MODEL_HELD,
                    indep_design=DESIGN_SEQ, label=L_OUT,
                    conclusion="VMS leży poza sprawdzonym obszarem dekodera (liczba morfów segmentacji MDL ok. 1450–1510 "
                               "wobec ≤ ok. 605 w kalibracji; NAI-L nieodzyskany); ujemny wynik to brak odzysku, nie "
                               "dowód przeciw rodzinie szyfrów.", sources=["results/series8/vms.json", "results/series8/CONCLUSIONS_S8.md"]))
    cr = load("results/series8/cribs.json")
    hk1 = cr["H-K1"]["ZL3b"]
    rows.append(row(id="S8-HK1", series="8", test="H-K1 — etykiety zodiaku jako stały kod dni",
                    estimate=f"powtarzalność etykiet {f3(hk1['S1'])} vs słowa VMS {f3(hk1['null_mean'])} (p {f3(hk1['p_high'], 3)})",
                    decision_original=cr["H-K1"]["decision"], calibration="DIAGNOSTYCZNA-ZALICZONA",
                    indep_model="nie dotyczy", indep_design=DESIGN_SEQ, label=L_NOT,
                    conclusion="Nie wykryto stałego kodu dni w sensie powtarzalności etykiet przy znakach; inne sposoby "
                               "kodowania dni nie są tym wykluczone.", sources=["results/series8/cribs.json"]))
    hk2 = cr["H-K2"]["decisions"]
    rows.append(row(id="S8-HK2", series="8", test="H-K2 — listy cribów", estimate=f"dodatnie: {sum(1 for v in hk2.values() if v['positive'])}/{len(hk2)}",
                    decision_original="żadne dodatnie", calibration="DIAGNOSTYCZNA-ZALICZONA", indep_model="nie dotyczy",
                    indep_design=DESIGN_SEQ, label=L_NOT,
                    conclusion="Żadna lista cribów nie dała dodatniego wyniku w skalibrowanych listach.",
                    sources=["results/series8/cribs.json"]))
    s9 = load("results/series9/decisions.json")
    rows.append(row(id="S9-m5", series="9", test="Dekoder VD z modelem LAT-D (m5)", estimate="V1 niespełnione (10 przebiegów)",
                    decision_original="wniosek 2", calibration="DIAGNOSTYCZNA-ZALICZONA", indep_model=MODEL_HELD,
                    indep_design=DESIGN_SEQ, label=L_OUT,
                    conclusion="Jak S8-VD: VMS poza zasięgiem mocy dekodera; brak wykrycia, nie dowód przeciw.",
                    sources=["results/series9/decisions.json"]))
    rows.append(row(id="S9-plan1", series="9", test="Test okresowości (plan 1)",
                    estimate=f"zastosowano do VMS: {len(s9['applied_to_vms']['plan 1'])}", decision_original="kalibracja niezaliczona",
                    calibration="DIAGNOSTYCZNA-NIEZALICZONA", indep_model="nie dotyczy", indep_design=DESIGN_SEQ, label=L_OUT,
                    conclusion="Metoda nie przeszła kalibracji i nie była stosowana.", sources=["results/series9/decisions.json"]))
    rows.append(row(id="S9-plan5", series="9", test="Potok serii 1 na podziale po składkach (plan 5)",
                    estimate="replikacja 4/6 porównywalnych hipotez (CONCLUSIONS_S9)", decision_original="bez etapu kalibracji",
                    calibration="BRAK", calibration_detail="H4 na składce: zob. S1-H4 (kalibracja 1000 ziaren dotyczy podziału folio)",
                    indep_model=MODEL_HELD, indep_design=DESIGN_SPLIT, label=L_DET,
                    conclusion="Analiza odporności na nowym podziale oglądanego korpusu (jedna składka TEST); nie jest "
                               "replikacją całego rękopisu, a dodatni H4 nie usuwa zastrzeżeń kalibracyjnych H4.",
                    sources=["results/series9/CONCLUSIONS_S9.md"]))
    rows.append(row(id="S9-3a", series="9", test="Bramka planu 3 (inwentarze jednostek)", estimate="bramka nieotwarta",
                    decision_original="3b nieuruchamiany", calibration="BRAK", indep_model="nie dotyczy",
                    indep_design=DESIGN_SEQ, label=L_OUT, conclusion="Etap nieuruchomiony z powodu bramki.",
                    sources=["results/series9/decisions.json"]))
    s10 = load("results/series10/vms.json")
    rows.append(row(id="S10-DIPL15", series="10", test="DIPL-15 (48 konfiguracji) a VMS TEST",
                    estimate=f"najlepsza {s10['best_any']['config']}: {s10['best_any']['ZL3b']}/16 (ZL3b), rodziny serii 7: {s10['best_reference']}/16",
                    decision_original="bramka Fazy 2 nieotwarta", calibration="DIAGNOSTYCZNA-ZALICZONA",
                    calibration_detail="moc K1 sprawdzona dla 4 z 48 konfiguracji (po jednej próbce)",
                    indep_model=MODEL_HELD, indep_design=DESIGN_SEQ, label=L_NOT,
                    conclusion="Negatywny wynik tego symulatora (bez mechanizmu wiersza); nie wyklucza XV-wiecznych szyfrów "
                               "dyplomatycznych; reguła 13/16 nie ma pełnej kalibracji (wybór najlepszej z 48 konfiguracji).",
                    sources=["results/series10/vms.json"]))
    return rows


def build(ap: dict, cal: dict, cov: dict) -> list[dict]:
    rows = (series1_rows(ap, cal) + series2_rows(ap, cal) + series3_rows(ap, cov) + series4_rows(ap) +
            series5_rows(ap) + series6_rows(ap) + series7_10_rows())
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise RuntimeError("duplicate row ids in the status table")
    return rows


def conclusion_number(rows: list[dict]) -> int:
    """R15 §10: 2 if at least one structural VMS effect is WYKRYTY with calibration POTWIERDZONA at alpha 0.01."""
    ok = [r for r in rows if r["label"] == L_DET and r["calibration"] == "POTWIERDZONA"]
    return 2 if ok else 1
