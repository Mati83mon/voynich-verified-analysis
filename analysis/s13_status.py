"""Series 13 (R17 §6, A6, C2, C3): status table S13 — the series-12 table with the 5000-seed strengths, H4 at production
budget and the RR coverage family of series 13, plus the rows of the bifolium split (A) and of the order test (B)."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis import s12_status as ST
from analysis import s13_tests as T
from analysis.paths import ROOT

L_DET, L_CRIT, L_NC, L_NOT, L_UB = ST.L_DET, ST.L_CRIT, ST.L_NC, ST.L_NOT, ST.L_UB
PROD13 = {"S1-H1a": "H1a", "S1-H1b": "H1b", "S1-H1c": "H1c", "S1-H3-first": "P3-first", "S1-H3-last": "P3-last",
          "S2-P1-sel": "P1-sel", "S2-P2-sel": "P2-sel", "S2-P3-first": "P3-first", "S2-P3-last": "P3-last",
          "S2-H8b": "H8b", "S1-H12a": "P5a-CV", "S1-H12b": "P5b-CV", "S2-P5a": "P5a-CV", "S2-P5b": "P5b-CV"}
TEST_NAMES = {"H1a": "H1a — `y` na początku wiersza (E)", "H1b": "H1b — końcowe `m` na końcu wiersza (E)",
              "H1c": "H1c — galgant na początku akapitu (E)", "P1-sel": "P1-sel — marker końca wiersza wybrany na TRAIN (E)",
              "P2-sel": "P2-sel — marker początku akapitu wybrany na TRAIN (E)",
              "P3-first": "P3-first — glif a pozycja, pierwszy glif (U)", "P3-last": "P3-last — glif a pozycja, ostatni glif (U)",
              "H8b": "H8b — model z pozycją (G)", "H11": "H11 — słownictwo a sekcja (Δ trafności)",
              "P5a": "P5a — przekształcenie początku wiersza (ΔLL, pełne CV)",
              "P5b": "P5b — przekształcenie końca wiersza (ΔLL, pełne CV)"}
f3, ci_txt = ST11.f3, ST11.ci_txt


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def kn(lv: dict) -> str:
    return f"{lv['k']}/{lv['n']} {ci_txt((lv['cp_lo'], lv['cp_hi']))}"


def _prod_detail(pc: dict, key: str) -> str:
    parts = []
    for c, short in (("NULL-SHUF", "NS"), ("BANANA", "BAN")):
        lv = pc[c][key]["levels"]["0.01"]
        parts.append(f"{short} {kn(lv)} ({lv['nominal_axis']}, tolerancja 2α {lv['tolerance_axis']})")
    return "budżet produkcyjny, 5000 ziaren, α = 0,01: " + "; ".join(parts)


def build() -> tuple[list[dict], dict]:
    rows12, _ = ST.build()
    pc, rr = load("results/series13/prodcal.json"), load("results/series13/rr.json")
    te, cal = load("results/series13/test.json"), load("results/series13/calibration.json")
    order = load("results/series13/order.json")
    out = []
    for r in rows12:
        r = dict(r)
        rid = r["id"]
        if rid in PROD13:
            key = PROD13[rid]
            strength = pc["strength_0.01"][key]
            crit = r["criterion_met"]
            r.update({"strength": strength, "calibration": strength, "calibration_detail": _prod_detail(pc, key),
                      "label": ST.label(crit, strength)})
            what = ST.WHAT[rid]
            r["conclusion"] = {L_DET: f"Wykryto: {what}; siła wnioskowania: {ST.strength_text(strength)}.",
                               L_CRIT: f"Kryterium efektu spełnione ({what}), ale siła wnioskowania "
                                       f"{ST.strength_text(strength)} — wynik nie jest traktowany jako potwierdzony.",
                               L_NC: f"Nierozstrzygnięte: {what} — {ST.strength_text(strength)}.",
                               L_NOT: f"Nie wykryto: {what} (brak testu równoważności)."}[r["label"]]
            r["reclassifications"] += f"; R17 C2: siła z 5000 ziaren — {strength}"
        if rid in ("S1-H4", "S2-P4"):
            h4 = pc["H4"]
            strength = pc["strength_0.01"]["H4"]
            r.update({"strength": strength, "calibration": strength, "label": ST.label(r["criterion_met"], strength),
                      "calibration_detail": "budżet produkcyjny (10 000 permutacji), 1000 ziaren, α = 0,01: " + "; ".join(
                          f"{s} {kn(h4[f]['levels']['0.01'])}" for f, s in (("S13-H4NS", "NS"), ("S13-H4BAN", "BAN")))})
            r["reclassifications"] += f"; R17 C2: H4 z budżetem produkcyjnym — {strength}"
        if L_UB in r["label"] and (rid.startswith("S1-H5") or rid in ("S1-H6", "S1-H7")):
            fs = rr["family_RR"]
            note = ("pokrycie zwalidowane w badanej rodzinie symulacji" if fs == "ZWALIDOWANE W BADANEJ RODZINIE"
                    else f"pokrycie niezwalidowane ({fs})")
            base = r["label"].split(f" + {L_UB}")[0]
            r["label"] = f"{base} + {L_UB} ({note})"
            r["conclusion"] = r["conclusion"].split("; pokrycie")[0].split(" poniżej progu 1,5")[0] + \
                f" poniżej progu 1,5; {note} (R17 C3: RR ∈ {{1,0; 1,25; 1,45; 1,5}}). Na typach (E3) RR bywa wyższy. " \
                "Nie wykryto efektu (brak testu równoważności)."
        out.append(r)
    st = cal["strength_0.01"]
    bif = te["bifolium"]
    reg = load("results/series13/regression.json")["tests"]
    for t in T.TESTS:
        x = bif[t]
        strength = st[t]
        crit = x.get("criterion_and_holm")
        lab = ST.label(crit, strength) if strength else "ZA MAŁO DANYCH"
        details = []
        for fam, short in (("S13-BNS", "NS"), ("S13-BBAN", "BAN")):
            lv = cal[fam][t]["levels"]
            details.append(f"{short} {kn(lv['0.01'])}" if lv else f"{short} —")
        est = f"{f3(x.get('effect'), 4)}" + (f" {ci_txt(x['effect_ci'])}" if x.get("effect_ci") else "") + \
            f"; p {f3(x.get('p'), 4)}, p_Holm {f3(x.get('p_holm'), 4)}; na podziale 1912: {f3(reg[t]['effect'], 4)}"
        out.append({"id": f"S13-A-{t}", "series": "13", "test": TEST_NAMES[t] + " — podział po bifoliach (ziarno 2027)",
                    "estimate": est, "decision_original": "—", "reclassifications": "R17 A",
                    "criterion_met": crit, "strength": strength, "calibration": strength,
                    "calibration_detail": "1000 + 1000 ziaren na podziale bifoliów, budżet produkcyjny, α = 0,01: "
                                          + "; ".join(details),
                    "indep_model": "parametry tylko z TRAIN; żadna karta ani bifolium nie jest po obu stronach podziału",
                    "indep_design": "TEST znany (projekt sekwencyjny); nowy podział tego samego rękopisu",
                    "label": lab,
                    "conclusion": {L_DET: "Efekt utrzymuje się na podziale bez przecieku między kartami i bifoliami; "
                                          "siła wnioskowania: " + ST.strength_text(strength) + ".",
                                   L_CRIT: "Kryterium spełnione na podziale bez przecieku, ale siła wnioskowania "
                                           + ST.strength_text(strength) + ".",
                                   L_NC: "Nierozstrzygnięte na podziale bez przecieku — " + ST.strength_text(strength) + ".",
                                   L_NOT: "Kryterium niespełnione na podziale bez przecieku (brak testu równoważności).",
                                   "ZA MAŁO DANYCH": "Brak danych do testu na tym podziale."}[lab]
                    + (" Uwaga (błąd projektu I3, `negative_results/IMPLEMENTATION_ERRORS_S13.md`): tasowanie w wierszu "
                       "nie przenosi słów między sekcjami, więc kontrola NULL-SHUF zachowuje badany związek i z definicji "
                       "daje „istotny” wynik; ta etykieta nie mówi nic o kalibracji H11. BANANA: siła "
                       + (cal["S13-BBAN"]["H11"]["levels"]["0.01"]["strength"] if cal["S13-BBAN"]["H11"]["levels"] else "—")
                       + "." if t == "H11" else ""),
                    "sources": ["results/series13/test.json", "results/series13/calibration.json"]})
    for q in ("M", "T"):
        x = order["quires"][f"{q}|S1"]
        v = x["vms"]
        out.append({"id": f"S13-B-{q}", "series": "13",
                    "test": f"kolejność bifoliów składki {q} (singuliony; Z_gap, TF-IDF całych stron)",
                    "estimate": (f"Z_gap {f3(v['z_gap'])}; p: N1 {f3(x['p_N1'], 3)}, N2 (maks.) {f3(x['p_N2_max'], 3)}, "
                                 f"N3 {f3(x['p_N3'], 3)}; p_Holm {f3(x['p_holm'], 3)}; moc {f3(x['power_mean'])}; "
                                 f"najlepsza kolejność: {', '.join(v['best_labels'])}; ranga L-D {v['proposed_best_rank']} "
                                 f"z {v['n_orders']}; ranga obecnej {v['current_rank']}"),
                    "decision_original": "—", "reclassifications": "R17 B",
                    "criterion_met": None, "strength": "DIAGNOSTYCZNA-NIEZALICZONA" if x["power_mean"] < 0.5 else "BRAK",
                    "calibration": "moc syntetyczna", "calibration_detail":
                        f"kolacja syntetyczna (ciągłe bloki): moc średnia {f3(x['power_mean'])}, odtworzenie prawdziwej "
                        f"kolejności {f3(min(x['recovery'].values()))}–{f3(max(x['recovery'].values()))}",
                    "indep_model": "miara niezależna od LSA Layfielda i Davis",
                    "indep_design": "kolejność L-D wybrana na tych samych stronach (cyrkularność usunięta przez "
                                    "optymalizację w każdej replice zera)",
                    "label": x["decision"],
                    "conclusion": ("Metoda (podobieństwo stron na przejściach między bifoliami) prawie nie ma mocy na "
                                   "tekstach o znanej ciągłości, więc nie rozstrzyga, czy kolejność bifoliów jest inna."
                                   if x["power_mean"] < 0.5 else "Zob. SUMMARY_S13 §B."),
                    "sources": ["results/series13/order.json"]})
    a_rows = [r for r in out if r["id"].startswith("S13-A-")]
    stats = {"n_rows": len(out), "distinct_analyses": ST._distinct([r for r in out if not r["id"].startswith("S13-")]),
             "bifolium_detected_validated": [r["id"][6:] for r in a_rows if r["label"] == L_DET],
             "phenomena_bifolium": T.phenomena({t: next(r["label"] for r in out if r["id"] == f"S13-A-{t}")
                                                for t in T.TESTS})}
    return out, stats


def conclusion_number(rows: list[dict]) -> int:
    return 2 if any(r["id"].startswith("S13-A-") and r["label"] == L_DET and r["strength"] == "ZWALIDOWANA"
                    for r in rows) else 1
