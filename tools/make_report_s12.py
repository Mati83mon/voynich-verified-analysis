"""Series 12 report (R16): STATUS_TABLE_S12.{md,json}, SUMMARY_S12.md and decisions.json.

Every number is read from results/series12/{regression,tune,validate,exclusion,calibration,apply}.json or from the JSON
files of series 1-11; nothing is typed in by hand.
"""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis import s12_status as ST
from analysis.paths import ROOT

OUT = ROOT / "results" / "series12"
f3, ci_txt = ST11.f3, ST11.ci_txt


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def kn(x: dict) -> str:
    return f"{x['k']}/{x['n']} {ci_txt((x['cp_lo'], x['cp_hi']))}"


def status_table(rows: list[dict], stats: dict) -> str:
    head = ("# Tabela statusów wyników serii 1–11 po serii 12 (R16 A2)\n\n"
            "Generowana z JSON (`analysis/s12_status.py`, `tools/make_report_s12.py`). Etykiety R16: WYKRYTY; KRYTERIUM "
            "SPEŁNIONE, KALIBRACJA NIEROZSTRZYGNIĘTA; NIESKALIBROWANY; NIEWYKRYTY; ZA MAŁO DANYCH; POZA ZAKRESEM METODY; "
            "NIE SPEŁNIONO WARUNKU WSTĘPNEGO; GÓRNA GRANICA PONIŻEJ PROGU (może współwystępować, z dopiskiem o pokryciu). "
            "Kolumna „siła wnioskowania” (R16 A1): ZWALIDOWANA / OGRANICZONA / NIEROZSTRZYGNIĘTA / NIEWYSTARCZAJĄCA z "
            "dwóch osi (nadwyżka nad α; tolerancja 2α) albo siła kontroli diagnostycznej. Dla testów objętych częścią D "
            "— budżet produkcyjny (ten sam n permutacji/bootstrapu co wynik VMS), gorsza z NULL-SHUF i BANANA przy α = "
            "0,01.\n\n")
    hdr = ["id", "seria", "test", "estymata [niepewność]", "decyzja pierwotna", "reklasyfikacje", "kryterium efektu",
           "siła wnioskowania",
           "szczegóły kalibracji", "niezależność: model", "niezależność: projekt", "etykieta R16", "dopuszczalny wniosek"]
    crit = {True: "tak", False: "nie", None: "nd."}
    body = [[r["id"], r["series"], r["test"], r["estimate"], r["decision_original"], r["reclassifications"],
             crit[r["criterion_met"]], r["strength"], r["calibration_detail"], r["indep_model"], r["indep_design"], f"**{r['label']}**",
             r["conclusion"]] for r in rows]
    counts: dict = {}
    for r in rows:
        counts[r["label"]] = counts.get(r["label"], 0) + 1
    d = stats["distinct_analyses"]
    tail = ("\n\nLiczba wierszy według etykiety: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) +
            f".\n\nWierszy z etykietą WYKRYTY (z dopiskami): {d['rows_detected']}; **różnych analiz** (pary wierszy z tą "
            f"samą statystyką na tych samych danych liczone raz — R16 A2): {d['distinct_detected']}. Z siłą ZWALIDOWANA: "
            f"{d['rows_detected_validated']} wierszy = {d['distinct_detected_validated']} różnych analiz. Pary: " +
            (", ".join(f"{k} ≡ {v}" for k, v in d["same_statistic_pairs"].items()) or "—") + ".\n")
    return head + md_table(hdr, body) + tail


def _val_rows(val: dict) -> list[list]:
    rows = []
    for cell, c in val["cells"].items():
        t = c["truth"]
        for m in ("N", "Q"):
            x = c["methods"][m]
            os_ = x["one_sided"]
            st = x["status"]
            rows.append([cell, m, f"{c['n_evaluated']}/{c['n']}",
                         f"{f3(t['adj_w'], 4)} / {f3(t['adj_a'], 4)} / {f3(t['rho']) if t['rho'] is not None else '—'} / "
                         f"{f3(t['C'], 4)}",
                         kn(os_["adj_w_lower"]) + f" ({st['adj_w_lower']['tolerance']})",
                         (kn(os_["C_upper"]) + f" ({st['C_upper']['tolerance']})") if "C_upper" in os_ else "—",
                         kn(os_["rho_upper"]) if "rho_upper" in os_ else "—",
                         f3(x["two_sided"]["delta"]["rate"]) if "delta" in x["two_sided"] else "—",
                         f3(x["resets"]["reset_R72"]["rate"]), f3(x["resets"]["reset_ratio_free"]["rate"]),
                         f3(x["resets"]["reset_C"]["rate"]),
                         "tak" if any(v.get("status_changes") for v in x["truth_sensitivity"].values()) else "nie"])
    return rows


def _fam_txt(f: dict) -> str:
    return (f"**{f['status']}** (granic: {f['n_bounds']}; tolerancja przekroczona: {len(f['failed'])}; nominalne "
            f"niedopokrycie: {len(f['nominal_undercoverage'])}; tolerancja nierozstrzygnięta: "
            f"{len(f['tolerance_unresolved'])}; wrażliwe na prawdę ±2 SE: {len(f['truth_sensitive'])})")


def _prod_rows(prod: dict, keys: list[str]) -> list[list]:
    rows = []
    for t in keys:
        cells = []
        for c in ("NULL-SHUF", "BANANA"):
            v = prod[c][t]
            if "levels" in v:
                lv = v["levels"]
                if lv is None:
                    cells += ["—", "—"]
                    continue
                cells += [kn(lv["0.05"]) + f" {lv['0.05']['strength']}", kn(lv["0.01"]) +
                          f" {lv['0.01']['nominal_axis']}; 2α {lv['0.01']['tolerance_axis']}"]
            else:
                cells += ["—", kn(v) + f" {v['nominal_axis']}; 2α {v['tolerance_axis']}"]
        rows.append([t, *cells, prod["strength_0.01"].get(t) or "—"])
    return rows


def predictions(val: dict, exc: dict, cal: dict, ap: dict, rows11: dict, rows12: dict) -> list[list]:
    fam = ST.d1_families(val)
    out = []
    p1 = (f"HOM|line {fam['HOM|line']['status']}, HOM (wszystkie) {val['families']['HOM']['status']}, HET "
          f"{val['families']['HET']['status']}, MASK {val['families']['MASK']['status']}")
    ok1 = (val["families"]["HOM"]["status"] != "NIEZWALIDOWANE" and val["families"]["HET"]["status"] ==
           "CZĘŚCIOWO ZWALIDOWANE" and val["families"]["MASK"]["status"] == "CZĘŚCIOWO ZWALIDOWANE")
    out.append(["1", "N: HOM ZWALIDOWANE/CZĘŚCIOWO; HET CZĘŚCIOWO; MASK CZĘŚCIOWO", p1, "trafione" if ok1 else "chybione"])
    r50 = [(k, c["methods"]["N"]["resets"]) for k, c in val["cells"].items()
           if k.split("|")[2] == "R50" and k.split("|")[3] == "LARGE" and k.split("|")[1] == "line"]
    ok2 = all(r["reset_R72"]["rate"] > 0.40 and r["reset_C"]["rate"] < 0.05 for _, r in r50)
    out.append(["2", "ρ = 0,5, duże teksty: reset (3) R7.2 > 40%, kryterium C < 5%",
                "; ".join(f"{k}: R7.2 {f3(r['reset_R72']['rate'])}, C {f3(r['reset_C']['rate'])}" for k, r in r50),
                "trafione" if ok2 else "chybione"])
    a = ap["reset_C"]["answer_0_of_N_C"]
    ok3 = bool(ap["reset_C"]["VMS"]["reset_C"]) and any(u in ("deu-ref-F002", "deu-ref-F281") for u in a["reset_units"])
    out.append(["3", "VMS spełnia C; ≥ 1 z F002/F281 nadal spełnia",
                f"VMS: {'tak' if ap['reset_C']['VMS']['reset_C'] else 'nie'}; rękopisy: {', '.join(a['reset_units']) or '—'}",
                "trafione" if ok3 else "chybione"])
    order = ["NIEWYSTARCZAJĄCA", "NIEROZSTRZYGNIĘTA", "OGRANICZONA", "ZWALIDOWANA"]
    old = {"POTWIERDZONA": "ZWALIDOWANA", "LIBERALNA": "NIEWYSTARCZAJĄCA", "NIEROZSTRZYGNIĘTA": "NIEROZSTRZYGNIĘTA"}
    jumps = []
    for rid in ST.PROD:
        o = old.get(rows11[rid]["calibration"])
        n = rows12[rid]["strength"]
        if o is not None and n in order:
            jumps.append((rid, o, n, abs(order.index(n) - order.index(o))))
    ok4 = all(j[3] <= 1 for j in jumps)
    out.append(["4", "budżety produkcyjne: żadna siła nie zmienia się o > 1 stopień",
                "; ".join(f"{r}: {o}→{n}" for r, o, n, d in jumps if d > 0) or "bez zmian",
                "trafione" if ok4 else "chybione"])
    h = ap["H12_CV"]
    dd = [abs(h[f"s1|VMS|{e}"]["cv_result"]["dLL"] - h[f"s1|VMS|{e}"]["original"]["dLL"]) for e in ("F", "L")]
    out.append(["5", "H12-CV: ΔLL VMS zmienia się o < 0,05 bita", f"|zmiana| F {f3(dd[0], 4)}, L {f3(dd[1], 4)}",
                "trafione" if max(dd) < 0.05 else "chybione"])
    fe = {k: v["false_exclusion"] for k, v in exc["RR"].items() if "false_exclusion" in v}
    ok6 = all(v["rate"] <= 0.05 for k, v in fe.items() if k.endswith("|0.0") or k.endswith("|0.5") or k.endswith("|0"))
    out.append(["6", "RR = 1,5: fałszywe wykluczenie ≤ 5% przy σ = 0 i σ = 0,5",
                "; ".join(f"{k}: {kn(v)}" for k, v in fe.items()), "trafione" if ok6 else "chybione"])
    s6 = ap["series6"]
    ok7 = all(v["D_rand_strength"] in ("OGRANICZONA", "ZWALIDOWANA") for v in s6.values()) and \
        not any(v["label_R16"] == "WYKRYTY" for v in s6.values())
    out.append(["7", "seria 6: p randomizacyjne D ≥ OGRANICZONA w 4 komórkach; żadna WYKRYTY",
                "; ".join(f"{k}: {v['D_rand_strength']}, {v['label_R16']}" for k, v in s6.items()),
                "trafione" if ok7 else "chybione"])
    return out


def summary(reg, tune, val, exc, cal, ap, rows, stats, concl, rows11) -> str:
    s = []
    man = load("manifest.json")
    s.append("# SUMMARY_S12 — seria 12: domknięcie warstwy wnioskowania po drugim przeglądzie (generowane przez "
             "`tools/make_report_s12.py`)\n")
    s.append(f"Rejestracja `R16_SERIES12.md` (commit {man['registration_commit'][:7]}) → kod (commit "
             f"{man['code_commit'][:7]}). Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in man["stages"].items() if k != "report")
             + ".\n")
    s.append(f"**Wniosek końcowy projektu po serii 12 (R16 §12): {concl}** — " +
             ("co najmniej jeden efekt strukturalny VMS ma etykietę WYKRYTY z siłą ZWALIDOWANA W BADANYCH KONTROLACH: "
              "„metoda wykrywa strukturę/statystykę, ale nie daje odczytu”." if concl == 2 else
              "żaden efekt strukturalny nie ma etykiety WYKRYTY z siłą ZWALIDOWANA.") +
             " Seria 12 nie zawiera próby odczytu.\n")
    # 1 regression
    s.append("## 1. Regresja (R16 §13)\n")
    s.append(f"Nowy kod odtworzył przedziały N i decyzje „reset” {reg['p4b_records_checked']} rekordów P4b "
             f"(niezgodności: {len(reg['p4b_mismatches'])}), ΔLL ścieżki pierwotnej H12 (niezgodności: "
             f"{len(reg['cv_original_path_mismatches'])}) i przedziały Clopper–Pearson serii 11 (niezgodności: "
             f"{len(reg['cp_mismatches'])}).\n")
    # 2 tuning
    s.append("## 2. Strojenie scenariuszy granicznych (R16 B3)\n")
    s.append(md_table(["generator", "cel ρ", "λ_a", "ρ przy λ_a (strojenie)", "kroków"],
                      [[g, f3(v["target"], 2), f3(v["lambda_a"], 4), f3(v["rho_at_lambda"]), len(v["path"])]
                       for g, d in tune.items() for v in d.values()]))
    s.append("\nPrawdziwe wartości do pokrycia są liczone osobno (etap `validate`, 20 dużych próbek, B = 200), nie z "
             "kroku strojenia.\n")
    # 3 validation
    s.append(f"## 3. Walidacja zamrożonej metody N na nowych ziarnach (R16 B4–B6), R = {val['R']}\n")
    s.append(md_table(["komórka (generator|tasowanie|scenariusz|rozmiar)", "metoda", "ocenione",
                       "prawda adj_w / adj_a / ρ / C", "pokr. 1-str. adj_w (dolna)", "pokr. 1-str. C (górna)",
                       "pokr. 1-str. ρ (górna)", "pokr. 2-str. Δ", "reset R7.2", "reset bez ilorazu", "reset C",
                       "wrażliwe na prawdę ±2 SE"], _val_rows(val)))
    fam = ST.d1_families(val)
    s.append("\n\nStatus rodzin (metoda N, reguła B6): " + "; ".join(f"{f}: {_fam_txt(v)}" for f, v in val["families"].items())
             + ".\n\nRodziny bramkujące etykiety resetu (odstępstwo D1 — komórki `line` HOM i HET, MASK dla serii 5): "
             + "; ".join(f"{f}: **{v['status']}**" for f, v in fam.items()) + ".\n")
    for f, v in val["families"].items():
        if v["failed"]:
            s.append(f"\nPrzekroczona tolerancja w {f}: " + "; ".join(
                f"{r['cell']} {r['bound']} {f3(r['rate'])} {ci_txt(r['cp'])}" for r in v["failed"]) + ".\n")
    cc = val["criterion_C"]
    s.append("\n## 4. Kryterium C (R16 C)\n\nFałszywy „reset C” przy prawdziwym ρ ≥ 0,5 (komórki line NONE, R50, R55, "
             "R65, R80; reguła: CP górna ≤ 0,05):\n\n" + md_table(
                 ["komórka", "prawdziwe ρ", "reset C", "CP 95%", "spełnia"],
                 [[r["cell"], f3(r["rho_true"]) if r["rho_true"] is not None else "—", f"{r['k']}/{r['n']}",
                   ci_txt((r["cp_lo"], r["cp_hi"])), "tak" if r["ok"] else "nie"] for r in cc["cells"]]) +
             f"\n\n**Kryterium C skalibrowane: {'tak' if cc['calibrated'] else 'nie'}.**\n")
    # 5 exclusion
    s.append("## 5. Pokrycie przedziałów używanych do górnych granic (R16 E)\n")
    s.append(md_table(["scenariusz", "pokr. 2-str.", "pokr. 1-str. (górna granica ≥ prawdy)", "fałszywe wykluczenie",
                       "status"],
                      [[v["label"], "—", "—", "—", f"{v['status']} ({v['reason']})"] if v.get("infeasible") else
                       [v["label"], kn(v["two_sided"]), kn(v["upper"]),
                        kn(v["false_exclusion"]) if "false_exclusion" in v else "—", v["status"]]
                       for d in (exc["RR"], exc["LL"]) for v in d.values()]))
    s.append(f"\n\nRodziny: RR (H5–H7) **{exc['families']['RR']}**; ΔLL (seria 6) **{exc['families']['LL']}**.\n")
    # 6 production calibration
    pv = cal["production_VMS"]
    s.append(f"## 6. Kalibracja z budżetem produkcyjnym (R16 D), {cal['n_seeds']} ziaren\n")
    s.append(md_table(["test", "NULL-SHUF α=0,05", "NULL-SHUF α=0,01 (osie)", "BANANA α=0,05", "BANANA α=0,01 (osie)",
                       "siła (α=0,01)"],
                      _prod_rows(pv, list(pv["strength_0.01"]))))
    lat = cal["production_LAT_P4b"]
    s.append("\n\nP4b na LAT-DIPL z B = 400: " + "; ".join(
        f"{w}: p_Δ<0,01 {kn(v['p_delta']['levels']['0.01']) if v['p_delta']['levels'] else '—'} "
        f"({v['p_delta']['levels']['0.01']['strength'] if v['p_delta']['levels'] else '—'}), fałszywy reset C (N) "
        f"{kn(v['reset_C_N'])}, R7.2 (N) {kn(v['reset_R72_N'])}" for w, v in lat.items()) + ".\n")
    dc = cal["D_calibration"]
    s.append("\nKalibracja kontrastu D (R16 H(ii); tasowanie w wierszu obu wariantów tą samą permutacją):\n\n" + md_table(
        ["pismo|krawędź", "p bootstrapu <0,01", "siła", "p randomizacyjne <0,01", "siła"],
        [[k, kn(v["p_boot"]["levels"]["0.01"]), v["p_boot"]["levels"]["0.01"]["strength"],
          kn(v["p_rand"]["levels"]["0.01"]), v["p_rand"]["levels"]["0.01"]["strength"]] for k, v in dc.items()]))
    # 7 reset C
    rc = ap["reset_C"]
    v = rc["VMS"]
    s.append(f"\n\n## 7. Kryterium C na wszystkich wynikach P4b (R16 C)\n\nRekordów: {rc['n_records']}; reset R7.2 (N): "
             f"{rc['n_reset_R72_N']}; reset C (N): {rc['n_reset_C_N']}; zmian decyzji: {len(rc['changes'])}.\n\n"
             f"VMS TEST: C = {f3(v['C'])}, przedział N {ci_txt(v['C_bounds'])}; Δ {ci_txt(v['delta_bounds'])}; adj_w "
             f"{ci_txt(v['adj_w_bounds'])}; **reset C: {'tak' if v['reset_C'] else 'nie'}**.\n")
    if rc["changes"]:
        s.append(md_table(["źródło", "jednostka", "część", "reset R7.2", "reset C", "ρ", "C", "górna C"],
                          [[c["src"], c["key"], c["part"] or "—", "tak" if c["reset_R72_N"] else "nie",
                            "tak" if c["reset_C_N"] else "nie", f3(c["rho"]), f3(c["C"], 4), f3(c["C_upper"], 4)]
                           for c in rc["changes"]]))
    a = rc["answer_0_of_N_C"]
    s.append(f"\n\n„0 z N” z kryterium C: resety w rękopisach {len(a['reset_units'])} z {a['n_evaluated']} "
             f"({', '.join(a['reset_units']) or '—'}); po Holmie (B = 20 000): {len(a['holm']['resets_after_holm'])}; "
             f"werdykt: **{a['verdict']}**. Jednostki odniesienia R5.4 z resetem C: " +
             "; ".join(f"{k}: {', '.join(u) or '—'}" for k, u in rc["R5.4_reference_units_reset_C"].items()) + ".\n")
    # 8 series 5
    s5 = ap["series5"]
    rows5 = []
    for u, d in s5["per_unit"].items():
        for var, x in d.items():
            sp = x["specificity"]
            rows5.append([u, var, f3(x["removed_within_share"]), "tak" if x["reset_full_C"] else "nie",
                          "tak" if x["reset_after_C"] else "nie", x["class_R16"],
                          "tak" if sp["NCR"].get("specific") else "nie" if sp["NCR"].get("evaluated") else "—",
                          "tak" if sp["NCF"].get("specific") else "nie" if sp["NCF"].get("evaluated") else "—",
                          ("tak" if sp["NCM"].get("specific") else "nie") +
                          f" (niedobór {f3(sp['NCM']['mean_shortfall_share'])})"
                          if "NCM" in sp and sp["NCM"].get("evaluated") else "—"])
    s.append("\n## 8. Seria 5 z kryterium C i kontrolą NC-M (R16 F)\n\n" + md_table(
        ["jednostka", "wariant", "udział usuniętych par", "reset C przed", "reset C po", "klasa R16", "swoiste NC-R",
         "swoiste NC-F", "swoiste NC-M"], rows5) + f"\n\nOdpowiedź R9.4 wg R16 (TEST): **{s5['answer_R16']['verdict']}**.\n")
    # 9 H12 CV
    h = ap["H12_CV"]
    rows_h = []
    for k, x in h.items():
        if "undefined" in x:
            rows_h.append([k, "—", "—", "—", "—", x["undefined"]])
            continue
        rows_h.append([k, f"{f3(x['original']['dLL'])} {ci_txt(x['original']['dLL_ci'])}",
                       f"{f3(x['cv_result']['dLL'])} {ci_txt(x['cv_result']['dLL_ci'])}", f3(x["cv_result"]["p"], 4),
                       f"{f3(x['b_voc'], 0)}/{f3(x['b_both'], 0)} → {f3(x['b_voc_cv'], 0)}/{f3(x['b_both_cv'], 0)}",
                       x["cv"]["k_folds"]])
    s.append("\n## 9. H12 / P5 z pełnym blokowym CV (R16 G)\n\n" + md_table(
        ["przebieg", "ΔLL pierwotne", "ΔLL (pełne CV)", "p (CV)", "b/b′ pierwotne → CV", "bloki"], rows_h))
    # 10 series 6
    s6 = ap["series6"]
    s.append("\n\n## 10. Seria 6 — kontrast D z p randomizacyjnym (R16 H)\n\n" + md_table(
        ["pismo|test", "klasa R10", "D [95%]", "p bootstrapu", "p randomizacyjne", "siła p rand.", "etykieta R16",
         "górna ΔLL_A < progu", "pokrycie ΔLL (rodzina)"],
        [[k, x["classification_R10"], f"{f3(x['D']['D'])} {ci_txt(x['D']['D_ci'])}", f3(x["D"]["p_boot"], 4),
          f3(x["D"]["p_rand"], 4), x["D_rand_strength"], x["label_R16"],
          f"{'tak' if x['upper_below_threshold'] else 'nie'} ({f3(x['upper_dLL_A'])} vs {f3(x['threshold_R10.4'])})",
          x["LL_interval_family_status"]] for k, x in s6.items()]))
    # 11 predictions
    rows12 = {r["id"]: r for r in rows}
    s.append("\n\n## 11. Przewidywania R16 §10 — sprawdzenie\n\n" + md_table(
        ["nr", "przewidywanie", "wynik", "ocena"], predictions(val, exc, cal, ap, rows11, rows12)))
    # 12 status table
    d = stats["distinct_analyses"]
    s.append("\n\n## 12. Tabela statusów\n\n`STATUS_TABLE_S12.md` (" + str(len(rows)) + " wierszy). Etykiety: " +
             ", ".join(f"{k}: {sum(1 for r in rows if r['label'] == k)}" for k in sorted({r['label'] for r in rows})) +
             f".\n\nWykrycia (z dopiskami): {d['rows_detected']} wierszy = **{d['distinct_detected']} różnych analiz**; z "
             f"siłą ZWALIDOWANA: {d['rows_detected_validated']} wierszy = **{d['distinct_detected_validated']} różnych "
             "analiz**.\n")
    ch = [[r["id"], rows11[r["id"]]["label"], rows11[r["id"]]["calibration"], r["label"], r["strength"]]
          for r in rows if r["label"] != rows11[r["id"]]["label"] or r["strength"] != rows11[r["id"]]["calibration"]]
    s.append("\nZmiany względem serii 11:\n\n" + md_table(["id", "etykieta S11", "kalibracja S11", "etykieta S12",
                                                          "siła S12"], ch))
    return "\n".join(s) + "\n"


def main() -> None:
    reg, tune, val, exc, cal, ap = (load(f"{n}.json") for n in ("regression", "tune", "validate", "exclusion",
                                                                 "calibration", "apply"))
    rows, stats = ST.build()
    concl = ST.conclusion_number(rows)
    rows11 = {r["id"]: r for r in json.loads((ROOT / "results/series11/STATUS_TABLE.json").read_text(encoding="utf-8"))}
    (OUT / "STATUS_TABLE_S12.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "STATUS_TABLE_S12.md").write_text(status_table(rows, stats), encoding="utf-8")
    (OUT / "SUMMARY_S12.md").write_text(summary(reg, tune, val, exc, cal, ap, rows, stats, concl, rows11),
                                        encoding="utf-8")
    labels: dict = {}
    for r in rows:
        labels[r["label"]] = labels.get(r["label"], 0) + 1
    fam = ST.d1_families(val)
    dec = {"conclusion_number": concl,
           "conclusion": ("Metoda wykrywa strukturę/statystykę, ale nie daje odczytu" if concl == 2 else
                          "Kalibracja nie przeszła (warstwa strukturalna)"),
           "rule": "R16 §12", "N_families": {k: v["status"] for k, v in val["families"].items()},
           "N_families_D1": {k: v["status"] for k, v in fam.items()},
           "criterion_C_calibrated": val["criterion_C"]["calibrated"], "exclusion_families": exc["families"],
           "labels": labels, "distinct_analyses": stats["distinct_analyses"],
           "rows_detected_validated": [r["id"] for r in rows if r["label"] == ST.L_DET and r["strength"] == "ZWALIDOWANA"]}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
