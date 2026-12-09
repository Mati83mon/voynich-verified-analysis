"""Series 13 report (R17): STATUS_TABLE_S13.{md,json}, SUMMARY_S13.md and decisions.json — every number from
results/series13/*.json (and the series-12 files the table starts from)."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis import s13_status as ST
from analysis import s13_tests as T
from analysis.paths import ROOT

OUT = ROOT / "results" / "series13"
f3, ci_txt, kn = ST11.f3, ST11.ci_txt, ST.kn


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def status_table(rows: list[dict], stats: dict) -> str:
    head = ("# Tabela statusów po serii 13 (R17)\n\nGenerowana z JSON (`analysis/s13_status.py`, `tools/make_report_s13.py`). "
            "Zawiera wiersze serii 1–12 (podział po stronach, ziarno 1912) z siłą z 5000 ziaren (R17 C2), H4 z budżetem "
            "produkcyjnym i rodziną pokrycia RR z R17 C3, oraz nowe wiersze: S13-A (podział po bifoliach, bez przecieku "
            "między kartami) i S13-B (kolejność bifoliów). Etykiety i siła wnioskowania wg R16 A1–A2. Kolumna „szczegóły "
            "kalibracji” podaje liczby k/n z przedziałem CP (ciągła informacja obok etykiety).\n\n")
    hdr = ["id", "seria", "test", "estymata [niepewność]", "decyzja pierwotna", "reklasyfikacje", "kryterium efektu",
           "siła wnioskowania", "szczegóły kalibracji", "niezależność: model", "niezależność: projekt", "etykieta",
           "dopuszczalny wniosek"]
    crit = {True: "tak", False: "nie", None: "nd."}
    body = [[r["id"], r["series"], r["test"], r["estimate"], r["decision_original"], r["reclassifications"],
             crit[r["criterion_met"]], r["strength"], r["calibration_detail"], r["indep_model"], r["indep_design"],
             f"**{r['label']}**", r["conclusion"]] for r in rows]
    counts: dict = {}
    for r in rows:
        counts[r["label"]] = counts.get(r["label"], 0) + 1
    d = stats["distinct_analyses"]
    ph = stats["phenomena_bifolium"]
    tail = ("\n\nLiczba wierszy według etykiety: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) +
            f".\n\nPodział 1912 (wiersze serii 1–12): WYKRYTY z siłą ZWALIDOWANA — {d['rows_detected_validated']} wierszy = "
            f"{d['distinct_detected_validated']} różnych analiz. Podział po bifoliach (S13-A): WYKRYTY z siłą ZWALIDOWANA — "
            f"{len(stats['bifolium_detected_validated'])} testów ({', '.join(stats['bifolium_detected_validated']) or '—'}); "
            f"zjawiska (R17 A6) z co najmniej jednym takim wykryciem: {sum(1 for v in ph.values() if v)} z {len(ph)} ("
            + ", ".join(f"{k}: {', '.join(v) or '—'}" for k, v in ph.items()) + ").\n")
    return head + md_table(hdr, body) + tail


def summary(reg, te, cal, folds, leak, order, het, pc, rr, rows, stats, concl, rows12) -> str:
    s = []
    man = load("manifest.json")
    s.append("# SUMMARY_S13 — seria 13 (generowane przez `tools/make_report_s13.py`)\n")
    s.append(f"Rejestracja `R17_SERIES13.md` (commit {man['registration_commit'][:7]}) → kod (commit "
             f"{man['code_commit'][:7]}). Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in man["stages"].items()
                                                               if k != "report") + ".\n")
    s.append(f"**Wniosek końcowy po serii 13 (R17 §6): {concl}** — " +
             ("co najmniej jeden efekt strukturalny VMS ma etykietę WYKRYTY z siłą ZWALIDOWANA na podziale po bifoliach: "
              "„metoda wykrywa strukturę/statystykę, ale nie daje odczytu”." if concl == 2 else
              "żaden efekt nie ma etykiety WYKRYTY z siłą ZWALIDOWANA na podziale po bifoliach.") +
             " Seria 13 nie zawiera próby odczytu.\n")
    s.append("## 1. Regresja\n\n" + md_table(["test", "efekt (S13)", "efekt zapisany", "p (S13)", "p zapisane", "zgodność"],
             [[t, f3(v["effect"], 5), f3(v["effect_ref"], 5), f3(v["p"], 5), f3(v["p_ref"], 5),
               "tak" if v["ok_effect"] and v["ok_p"] else "NIE"] for t, v in reg["tests"].items()]) +
             f"\n\nZiarna 0–2 kalibracji produkcyjnej odtwarzają cache serii 12 bit w bit: "
             f"{'tak' if not reg['prodcal_seed_mismatches'] else 'NIE'}.\n")
    sb, sl = json.loads((ROOT / "data/split/bifolium_split.json").read_text(encoding="utf-8")), \
        json.loads((ROOT / "data/split/leaf_split.json").read_text(encoding="utf-8"))
    s.append(f"## 2. Podziały (R17 A1)\n\nBifolia (ziarno 2027): TRAIN {len(sb['train'])} stron / {sb['n_groups_train']} "
             f"bifoliów, TEST {len(sb['test'])} / {sb['n_groups_test']}; kart po obu stronach {sb['leaves_across']}, "
             f"bifoliów {sb['bifolia_across']}. Karty (ziarno 2028): TRAIN {len(sl['train'])} / TEST {len(sl['test'])} "
             f"stron; kart po obu stronach {sl['leaves_across']}, bifoliów {sl['bifolia_across']}. Podział 1912: 46 kart po "
             "obu stronach.\n")
    rows_a = []
    for t in T.TESTS:
        b, lf = te["bifolium"][t], te["leaf"][t]
        rows_a.append([t, f3(b.get("effect"), 4), f3(b.get("p"), 4), f3(b.get("p_holm"), 4),
                       {True: "tak", False: "nie", None: "nd."}[b.get("criterion_and_holm")],
                       f3(lf.get("effect"), 4), f3(lf.get("p"), 4),
                       {True: "tak", False: "nie", None: "nd."}[lf.get("criterion_and_holm")],
                       f3(reg["tests"][t]["effect"], 4)])
    s.append("## 3. Testy na podziałach bez przecieku (R17 A2)\n\n" + md_table(
        ["test", "efekt (bifolia)", "p", "p_Holm", "kryterium + Holm", "efekt (karty)", "p", "kryterium + Holm",
         "efekt (1912)"], rows_a))
    rows_c = []
    for t in T.TESTS:
        cells = []
        for fam in ("S13-BNS", "S13-BBAN"):
            lv = cal[fam][t]["levels"]
            cells += [kn(lv["0.05"]) if lv else "—", (kn(lv["0.01"]) + f" {lv['0.01']['strength']}") if lv else "—"]
        rows_c.append([t, *cells, cal["strength_0.01"][t] or "—"])
    s.append("\n\n## 4. Kalibracja na podziale bifoliów (R17 A3)\n\n" + md_table(
        ["test", "NULL-SHUF α=0,05", "NULL-SHUF α=0,01", "BANANA α=0,05", "BANANA α=0,01", "siła (α=0,01)"], rows_c))
    s.append("\n\n## 5. Pięć fałd po bifoliach i ręka wyłączona (R17 A4, opis)\n\n" + md_table(
        ["test", "efekty w 5 fałdach", "fałd z kryterium i p < 0,01", "ręka wyłączona: efekt (p) dla rąk 1–5"],
        [[t, ", ".join(f3(x, 3) for x in v["fold_effects"]), v["folds_criterion_and_p01"],
          "; ".join(f"{h}: {f3(x.get('effect'), 3)} ({f3(x.get('p'), 3)})" if x.get("undefined") is None else
                    f"{h}: nd." for h, x in v["hand_out"].items())] for t, v in folds["summary"].items()]))
    s.append(f"\n\n## 6. Przeciek (R17 A5)\n\n{leak['n_splits']} losowych podziałów stron (średnio "
             f"{f3(leak['leaves_across_page_mean'], 1)} kart po obu stronach) i {leak['n_splits']} podziałów bifoliów (0).\n\n"
             + md_table(["test", "średni efekt — strony", "średni efekt — bifolia", "różnica [95%]", "werdykt"],
                        [[t, f3(v["mean_page"], 4), f3(v["mean_bifolium"], 4), f"{f3(v['diff'], 4)} {ci_txt(v['ci'])}",
                          v["verdict"]] for t, v in leak["tests"].items()]))
    rows_b = []
    for k, x in order["quires"].items():
        v = x["vms"]
        rows_b.append([k, f3(v["z_gap"]), f3(x["p_N1"], 3), f3(x["p_N2_max"], 3), f3(x["p_N3"], 3), f3(x["p_max"], 3),
                       f3(x["p_holm"], 3), f3(x["power_mean"]), ", ".join(v["best_labels"]),
                       f"{v['proposed_best_rank']} / {v['n_orders']} (Kendall {v['proposed_best_kendall_to_best']})",
                       f"{v['current_rank']} / {v['n_orders']}", x.get("decision", "opis (S2)")])
    s.append("\n\n## 7. Kolejność bifoliów (R17 B)\n\n" + md_table(
        ["składka|miara", "Z_gap", "p N1", "p N2 (maks.)", "p N3", "p maks.", "p_Holm", "moc", "najlepsza kolejność",
         "ranga L-D (odl. od najlepszej)", "ranga obecnej", "decyzja"], rows_b))
    pw = [[k, t, f3(x["power"][t]), f3(x["recovery"][t]), f3(x["kendall_mean"][t], 2)]
          for k, x in order["quires"].items() if k.endswith("S1") for t in x["power"]]
    s.append("\n\nMoc i odtworzenie na kolacji syntetycznej (S1):\n\n" + md_table(
        ["składka", "tekst", "moc", "odtworzenie prawdziwej kolejności", "średnia odl. Kendalla"], pw))
    exc = {k: x["excluded_texts"] for k, x in order["quires"].items() if x["excluded_texts"]}
    s.append("\n\nTeksty wyłączone: " + "; ".join(f"{k}: " + ", ".join(f"{t} ({r})" for t, r in v.items())
                                                for k, v in exc.items()) + ".\n")
    s.append("\nStrony sprzężone (Xv–Yr) a naprzeciwległe między bifoliami tej samej ręki w obecnej oprawie (S1, opis):\n\n"
             + md_table(["składka", "sprzężone (n)", "naprzeciwległe (n)", "różnica"],
                        [[q, f"{f3(v['conjoint_mean'], 3)} ({v['n_conjoint']})",
                          f"{f3(v['facing_same_hand_mean'], 3)} ({v['n_facing']})", f3(v["diff"], 3)]
                         for q, v in order["conjoint_vs_facing"]["S1"].items()]))
    rows_h = []
    for cell, c in het["cells"].items():
        n = c["methods"]["N"]
        d = het["diagnostics"][cell]
        rows_h.append([cell, kn(n["one_sided"]["adj_w_lower"]) + f" {n['status']['adj_w_lower']['tolerance']}",
                       (kn(n["one_sided"]["C_upper"]) + f" {n['status']['C_upper']['tolerance']}")
                       if "C_upper" in n["one_sided"] else "—",
                       f"{f3(d['C']['bias'], 4)} ± {f3(d['C']['bias_mc_se'], 4)}",
                       f"{f3(d['adj_w']['sd_estimate'], 4)} / {f3(d['adj_w']['mean_interval_se'], 4)}",
                       f"{f3(d['C']['sd_estimate'], 4)} / {f3(d['C']['mean_interval_se'], 4)}",
                       f"{f3(d['C']['truth40_minus_20'], 4)} ± {f3(d['C']['se_truth_diff'], 4)}"])
    s.append("\n\n## 8. Rozbicie generatora HET (R17 C1)\n\n" + md_table(
        ["komórka", "pokr. 1-str. adj_w (dolna)", "pokr. 1-str. C (górna)", "obciążenie C (± MC SE)",
         "adj_w: SD estymaty / średni SE przedziału", "C: SD / SE", "prawda C 40× − 20× (± SE)"], rows_h))
    s.append("\n\nStatus rodzin: " + "; ".join(f"{g}: **{v['status']}** (przekroczonych {len(v['failed'])} z "
                                              f"{v['n_bounds']})" for g, v in het["families"].items()) +
             ". Stabilność prawdy HET (wszystko) 40× − 20×: " + "; ".join(
                 f"{k}: C {f3(v['C']['diff'], 4)} ± {f3(v['C']['se'], 4)}" for k, v in het["het_truth_stability"].items())
             + ".\n")
    rows_p = []
    for t in T.PRODCAL_TESTS:
        cells = []
        for c in ("NULL-SHUF", "BANANA"):
            x = pc[c][t]
            cells += [kn(x["first_1000"]["levels"]["0.01"]), kn(x["levels"]["0.01"]) + " " +
                      x["levels"]["0.01"]["strength"]]
        rows_p.append([t, *cells, pc["strength_0.01"][t]])
    h4 = pc["H4"]
    rows_p.append(["H4 (1000 ziaren, budżet produkcyjny)", "—", kn(h4["S13-H4NS"]["levels"]["0.01"]) + " " +
                   h4["S13-H4NS"]["levels"]["0.01"]["strength"], "—",
                   kn(h4["S13-H4BAN"]["levels"]["0.01"]) + " " + h4["S13-H4BAN"]["levels"]["0.01"]["strength"],
                   pc["strength_0.01"]["H4"]])
    s.append(f"\n## 9. Kalibracja produkcyjna na {pc['n_seeds']} ziarnach (R17 C2), α = 0,01\n\n" + md_table(
        ["test", "NULL-SHUF: pierwsze 1000", "NULL-SHUF: 5000", "BANANA: pierwsze 1000", "BANANA: 5000", "siła"], rows_p))
    s.append("\n\n## 10. RR (R17 C3)\n\n" + md_table(
        ["scenariusz", "pokr. 2-str.", "pokr. 1-str. górne", "status"],
        [[v["label"], kn(v["two_sided"]), kn(v["upper"]), v["status"]] for v in rr["new"].values()
         if not v.get("infeasible")]) + f"\n\nRodzina RR (1,0; 1,25; 1,45; 1,5): **{rr['family_RR']}**.\n")
    s.append("\n## 11. Przewidywania R17 §5\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                            predictions(te, leak, order, het, pc, rr)))
    ch = [[r["id"], rows12[r["id"]]["label"], rows12[r["id"]]["strength"], r["label"], r["strength"]]
          for r in rows if r["id"] in rows12 and (r["label"] != rows12[r["id"]]["label"]
                                                  or r["strength"] != rows12[r["id"]]["strength"])]
    s.append("\n\n## 12. Zmiany w tabeli statusów względem serii 12\n\n" + md_table(
        ["id", "etykieta S12", "siła S12", "etykieta S13", "siła S13"], ch))
    return "\n".join(s) + "\n"


def predictions(te, leak, order, het, pc, rr) -> list[list]:
    b = te["bifolium"]
    p1 = [t for t in ("H1b", "H1c", "P1-sel", "P3-first", "P3-last", "P5b") if not b[t].get("criterion_and_holm")]
    out = [["1", "H1b, H1c, P1-sel, P3-first, P3-last, P5b: kryterium na podziale bifoliów",
            "spełnione we wszystkich" if not p1 else f"niespełnione: {', '.join(p1)}", "trafione" if not p1 else "chybione"]]
    lt = leak["tests"]
    ok2 = (lt["H11"]["verdict"] == "przeciek zawyża" and lt["P1-sel"]["verdict"] == "przeciek zawyża"
           and lt["P2-sel"]["verdict"] == "przeciek zawyża" and lt["P5a"]["verdict"] == "różnicy nie wykryto"
           and lt["P5b"]["verdict"] == "różnicy nie wykryto")
    out.append(["2", "przeciek zawyża H11 i P1/P2; dla P5 różnicy nie wykryto",
                "; ".join(f"{t}: {v['verdict']}" for t, v in lt.items()), "trafione" if ok2 else "chybione"])
    q = order["quires"]
    ok3 = all(q[f"{x}|S1"]["decision"] != "CIĄGŁOŚĆ WYKRYTA" for x in ("M", "T")) and q["M|S1"]["power_mean"] < 0.5
    out.append(["3", "ciągłości nie wykryto (S1); moc dla M < 0,5",
                "; ".join(f"{x}: {q[f'{x}|S1']['decision']}, moc {f3(q[f'{x}|S1']['power_mean'])}" for x in ("M", "T")),
                "trafione" if ok3 else "chybione"])
    ok4 = all(q[f"{x}|S1"]["vms"]["proposed_best_kendall_to_best"] > 0 for x in ("M", "T"))
    out.append(["4", "najlepsza kolejność S1 ≠ kolejność L-D w obu składkach",
                "; ".join(f"{x}: odległość Kendalla {q[f'{x}|S1']['vms']['proposed_best_kendall_to_best']}"
                          for x in ("M", "T")), "trafione" if ok4 else "chybione"])
    f = het["families"]
    ok5 = (f["HETP"]["status"] == "NIEZWALIDOWANE" and f["HETL"]["status"] != "NIEZWALIDOWANE"
           and (f["HETF"]["status"] != "NIEZWALIDOWANE" or all(r["cell"].endswith("SMALL") for r in f["HETF"]["failed"])))
    out.append(["5", "HET-P niezwalidowane; HET-F tylko przez małe teksty; HET-L co najmniej częściowo",
                "; ".join(f"{g}: {v['status']}" for g, v in f.items()), "trafione" if ok5 else "chybione"])
    ok6 = pc["strength_0.01"]["H1a"] == "ZWALIDOWANA" and pc["strength_0.01"]["H8b"] == "ZWALIDOWANA"
    out.append(["6", "5000 ziaren: H1a i H8b ZWALIDOWANA",
                f"H1a {pc['strength_0.01']['H1a']}, H8b {pc['strength_0.01']['H8b']}", "trafione" if ok6 else "chybione"])
    out.append(["7", "H4 przy budżecie produkcyjnym NIEWYSTARCZAJĄCA", pc["strength_0.01"]["H4"],
                "trafione" if pc["strength_0.01"]["H4"] == "NIEWYSTARCZAJĄCA" else "chybione"])
    out.append(["8", "rodzina RR pozostaje ZWALIDOWANE", rr["family_RR"],
                "trafione" if rr["family_RR"] == "ZWALIDOWANE W BADANEJ RODZINIE" else "chybione"])
    return out


def main() -> None:
    reg, te, cal, folds, leak, order, het, pc, rr = (load(f"{n}.json") for n in (
        "regression", "test", "calibration", "folds", "leakage", "order", "het", "prodcal", "rr"))
    rows, stats = ST.build()
    concl = ST.conclusion_number(rows)
    rows12 = {r["id"]: r for r in json.loads((ROOT / "results/series12/STATUS_TABLE_S12.json").read_text(encoding="utf-8"))}
    (OUT / "STATUS_TABLE_S13.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "STATUS_TABLE_S13.md").write_text(status_table(rows, stats), encoding="utf-8")
    (OUT / "SUMMARY_S13.md").write_text(summary(reg, te, cal, folds, leak, order, het, pc, rr, rows, stats, concl, rows12),
                                        encoding="utf-8")
    labels: dict = {}
    for r in rows:
        labels[r["label"]] = labels.get(r["label"], 0) + 1
    dec = {"conclusion_number": concl,
           "conclusion": ("Metoda wykrywa strukturę/statystykę, ale nie daje odczytu" if concl == 2 else
                          "Kalibracja nie przeszła (warstwa strukturalna)"),
           "rule": "R17 §6", "labels": labels, "distinct_analyses_1912": stats["distinct_analyses"],
           "bifolium_detected_validated": stats["bifolium_detected_validated"],
           "phenomena_bifolium": stats["phenomena_bifolium"],
           "order": {k: v.get("decision") for k, v in order["quires"].items() if k.endswith("S1")},
           "het_families": {g: v["status"] for g, v in het["families"].items()}, "RR_family": rr["family_RR"]}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
