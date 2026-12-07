"""Series 11 report (R15 G): STATUS_TABLE.{md,json}, TERMINOLOGY_ERRATA.md, SUMMARY_S11.md and decisions.json.

Every number is read from results/series11/{regression,coverage,calibration,apply}.json or from the JSON files of
series 1-10; nothing is typed in by hand.
"""
from __future__ import annotations

import json
import re
import subprocess

from analysis import s11_status as ST
from analysis.paths import ROOT

OUT = ROOT / "results" / "series11"
f3, ci_txt = ST.f3, ST.ci_txt

ERRATA = [
    (r"jedyny test semantyczny|test semantyczny|testem semantycznym", "test związku słownictwa z sekcją (H11)"),
    (r"BRAK MECHANIZMU", "R15: „NIE DOTYCZY” (Φ_init < 0,2) albo „nie potwierdzono badanego mechanizmu”"),
    (r"BRAK EFEKTU", "R15: przy niezaliczonych kontrolach — „nierozstrzygnięte (test nieskalibrowany)”"),
    (r"WYJĄTKOW|wyjątkow", "„przekracza wszystkie badane jednostki odniesienia wg R5.4” / „istnieje badana jednostka co "
                          "najmniej tak silna” (na tle badanego zbioru)"),
    (r"specyficzn\w* dla VMS", "„nieodtworzony przez badane kontrole”"),
    (r"VMS nie zachowuje się jak", "„solver/dekoder nie odzyskał … w skalibrowanych warunkach”"),
    (r"morfem", "„morfy segmentacji MDL” (cecha algorytmu, nie morfemy języka)"),
    (r"podpróbek połówkowych|podpróbki połówkowe|kwantyle 2,5–97,5%", "„95% zakres podpróbkowania” (metoda Q; "
                                                                     "pokrycie — results/series11/coverage.json)"),
    (r"konserwatywn\w* \(utrudnia", "uzasadnienie nieaktualne: zakres Q nie jest wycentrowany na estymacie (R15 A)"),
    (r"niezależn\w* replikacj", "„analiza odporności” (TEST znany przy projektowaniu)"),
]
SKIP = ("third_party/", "docs/phase0_audit/", "docs/s11_review/", "R15_SERIES11.md", "results/series11/",
        "node_modules/")
REGISTRATIONS = ("PRE_REGISTRATIONS.md", "R10_AI_DECIPHERMENT.md", "R12_VERBOSE_CRIB.md", "R13_SERIES9.md",
                 "R14_SERIES10.md", "PLAN_S9.md")


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def kind_of(path: str) -> str:
    if path in REGISTRATIONS:
        return "rejestracja (nie edytowana, append-only)"
    if re.search(r"SUMMARY(_S\d+)?\.md$", path) or path.endswith("negative_findings.md") or \
            path.endswith("positive_findings.md"):
        return "raport generowany (nie edytowany)"
    return "tekst ręczny"


def errata() -> str:
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.md"], capture_output=True, text=True,
                           check=True).stdout.split()
    rows = []
    for f in sorted(files):
        if any(f.startswith(s) or f == s for s in SKIP):
            continue
        lines = (ROOT / f).read_text(encoding="utf-8").splitlines()
        for i, ln in enumerate(lines, 1):
            for pat, rep in ERRATA:
                m = re.search(pat, ln)
                if m:
                    ctx = ln.strip()
                    a = max(0, m.start() - 50)
                    snippet = ("…" if a > 0 else "") + ctx[a:m.end() + 60].strip() + ("…" if m.end() + 60 < len(ctx) else "")
                    rows.append([f"{f}:{i}", kind_of(f), snippet.replace("|", "/"), rep])
    head = ("# Erraty terminologiczne (R15 G2) — generowane wyszukiwaniem\n\n"
            "Każdy wiersz: miejsce w dokumentach serii 1–10, rodzaj dokumentu, fragment i sformułowanie obowiązujące od "
            "serii 11. Rejestracje i raporty generowane nie są edytowane (zmieniłoby to zapis historyczny); README.md, "
            "RESEARCH_LOG.md i CONCLUSIONS_S7–S10 mają dopisek odsyłający do serii 11. Wystąpienia, w których słowo jest "
            "użyte poprawnie (np. „nie jest wyjątkowy”), też są wypisane — lista jest mechaniczna, nie ocenia kontekstu.\n\n"
            f"Liczba wystąpień: {len(rows)}.\n\n")
    return head + md_table(["miejsce", "rodzaj", "fragment", "obowiązujące sformułowanie"], rows) + "\n"


def status_table(rows: list[dict]) -> str:
    head = ("# Tabela statusów wyników serii 1–10 po serii 11 (R15 G1)\n\n"
            "Generowana z JSON (`analysis/s11_status.py`). Etykiety R15: WYKRYTY, NIEWYKRYTY, NIESKALIBROWANY, ZA MAŁO "
            "DANYCH, EFEKT ≥ PROGU WYKLUCZONY (może współwystępować), POZA ZAKRESEM METODY, NIE DOTYCZY. Kolumna "
            "„kalibracja”: status przy α = 0,01 z 1000 ziaren (NULL-SHUF i BANANA, gorszy z dwóch) dla testów objętych "
            "częścią B; w pozostałych — siła kontroli diagnostycznej. Niezależność danych w dwóch kolumnach: model "
            "(czy parametry pochodzą tylko z TRAIN) i projekt (czy test i reguła powstały przed kontaktem z TEST).\n\n")
    hdr = ["id", "seria", "test", "estymata [niepewność]", "decyzja pierwotna", "reklasyfikacje", "kalibracja",
           "szczegóły kalibracji", "niezależność: model", "niezależność: projekt", "etykieta R15", "dopuszczalny wniosek"]
    body = [[r["id"], r["series"], r["test"], r["estimate"], r["decision_original"], r["reclassifications"],
             r["calibration"], r["calibration_detail"], r["indep_model"], r["indep_design"], f"**{r['label']}**",
             r["conclusion"]] for r in rows]
    counts: dict = {}
    for r in rows:
        counts[r["label"]] = counts.get(r["label"], 0) + 1
    tail = "\n\nLiczba wierszy według etykiety: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) + "\n"
    return head + md_table(hdr, body) + tail


def summary(reg: dict, cov: dict, cal: dict, ap: dict, rows: list[dict], concl: int) -> str:
    s = []
    man = load("manifest.json")
    s.append("# SUMMARY_S11 — seria 11: korekta metodologiczna po przeglądzie zewnętrznym (generowane przez "
             "`tools/make_report_s11.py`)\n")
    s.append(f"Rejestracja `R15_SERIES11.md` (commit {man['registration_commit'][:7]}) → kod (commit "
             f"{man['code_commit'][:7]}). Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in man["stages"].items())
             + ".\n")
    s.append(f"**Wniosek końcowy projektu po serii 11 (R15 §10): {concl}** — "
             + ("„metoda wykrywa strukturę/statystykę, ale nie daje odczytu”." if concl == 2 else
                "„kalibracja nie przeszła” dla warstwy strukturalnej.") + " Seria 11 nie zawiera próby odczytu.\n")
    s.append("## 1. Regresja (R15 A1)\n")
    s.append(f"Odtworzono {reg['p4b_records']} zapisanych wyników P4b/P4b-S ({reg['p4b_entries']} wpisów), "
             f"{reg['h12_runs']} przebiegów H12 i {reg['h5_tests']} testów H5–H7 z tolerancją {reg['tolerance']}: "
             f"niezgodności P4b {reg['p4b_mismatching_records']}, H12 {len(reg['h12_mismatches'])}, H5 "
             f"{len(reg['h5_mismatches'])}. Pierwszy przebieg zatrzymał błąd porównania (I1, "
             "`negative_results/IMPLEMENTATION_ERRORS_S11.md`).\n")
    # coverage
    s.append("## 2. Pokrycie przedziałów P4b (R15 A3–A5)\n")
    g = cov["generator"]
    s.append(f"Generator: {g['n_types']} typów tokenów VMS TRAIN, {g['n_glyphs']} glifów krawędzi, S w "
             f"[{f3(g['S_range'][0])}; {f3(g['S_range'][1])}]; szablony: {g['template_lines']} wierszy. Powtórzenia: "
             f"{cov['replicates']}.\n")
    rows_c = []
    for cell, c in cov["cells"].items():
        t = c["truth"]
        for m, r in c["methods"].items():
            rho_t = "nd. (λ_w = 0)" if "|ZERO|" in cell else f3(t["rho"])
            rows_c.append([cell, f"{c['n_evaluated']}/{c['n']}", f"{f3(t['adj_w'], 4)} / {f3(t['adj_a'], 4)} / "
                           f"{rho_t}", m, f3(r["one_sided_adj_w_lower"]), f3(r.get("one_sided_rho_upper")),
                           f3(r["delta"]["two_sided"]), f3(r["adj_w"]["two_sided"]), f3(r["adj_a"]["two_sided"]),
                           f3(r["rho"]["two_sided"]) if "rho" in r else "—", f3(r["reset_rate"]),
                           f3(r["reset_rate_ratio_free"])])
    s.append(md_table(["komórka (tasowanie|scenariusz|rozmiar)", "ocenione", "prawda adj_w / adj_a / ρ", "metoda",
                       "pokr. 1-str. adj_w (dolna)", "pokr. 1-str. ρ (górna)", "pokr. Δ", "pokr. adj_w", "pokr. adj_a",
                       "pokr. ρ", "odsetek reset", "reset bez ilorazu"], rows_c))
    sel = cov["selection"]
    s.append("\n\nWybór (R15 A5): " + "; ".join(
        f"{m}: min pokrycie 1-str. {f3(v['min_one_sided'])} ({v['worst_cell']}), dopuszczalna "
        f"{'tak' if v['admissible'] else 'nie'}, średni zapas górnej granicy ρ {f3(v['mean_rho_upper_margin'])}"
        for m, v in sel["per_method"].items()) +
        f". **M* = {cov['M_star']}**, status przedziału: **{cov['interval_status']}**.\n")
    # calibration
    s.append("## 3. Kalibracja kontroli na 1000 ziarnach (R15 B)\n")
    vt = cal["vms_tests"]
    rows_k = []
    for t in list(vt["status"]):
        def cell(ctrl, a):
            lv = vt[ctrl][t]["levels"]
            if lv is None:
                return "—"
            x = lv[a]
            return f"{x['k']}/{x['n']} {ci_txt((x['cp_lo'], x['cp_hi']))}" + (" *" if x["rate_significantly_above_alpha"] else "")
        rows_k.append([t, cell("NULL-SHUF", "0.05"), cell("NULL-SHUF", "0.01"), cell("BANANA", "0.05"),
                       cell("BANANA", "0.01"), vt["status"][t]["0.05"], vt["status"][t]["0.01"]])
    s.append(md_table(["test", "NULL-SHUF α=0,05", "NULL-SHUF α=0,01", "BANANA α=0,05", "BANANA α=0,01",
                       "status α=0,05", "status α=0,01"], rows_k))
    s.append("\n\n(* odsetek istotnie > α przy statusie POTWIERDZONA — odstępstwo D1.)\n")
    rows_v = []
    for k, v in cal["p4b_validity"].items():
        pdl = v["p_delta"]["levels"]
        rows_v.append([k, f"{pdl['0.05']['k']}/{pdl['0.05']['n']}", f"{pdl['0.01']['k']}/{pdl['0.01']['n']}",
                       pdl["0.01"]["status"], ", ".join(f"{m} {x['k']}" for m, x in v["false_reset"].items()),
                       v["false_reset"][cov["M_star"]]["status"]])
    s.append("Ważność P4b (B2):\n\n" + md_table(["kontrola|korpus", "p_Δ<0,05", "p_Δ<0,01", "status p_Δ (0,01)",
                                                  "fałszywe reset wg metody", f"status reset ({cov['M_star']})"], rows_v))
    rows_6 = []
    for k, v in cal["series6"].items():
        for t in ("P5a-N", "P5b-N"):
            lv = v[t]["levels"]
            rows_6.append([k, t, f"{lv['0.05']['k']}/{lv['0.05']['n']}", f"{lv['0.01']['k']}/{lv['0.01']['n']}",
                           lv["0.01"]["status"]])
    s.append("\n\nSeria 6, P5 z H12-N (D3c):\n\n" + md_table(["wariant|kontrola", "test", "p<0,05", "p<0,01",
                                                              "status (0,01)"], rows_6))
    # P4b application
    p = ap["P4b"]
    s.append(f"\n\n## 4. Zastosowanie M* do wszystkich wyników P4b (R15 A6–A7)\n\nRekordów z oceną: {p['n_records']}; "
             f"reset wg Q: {p['n_reset_Q']}, wg {p['M_star']}: {p['n_reset_M']}; resetów zależnych od ilorazu "
             f"(spełnia (3), nie spełnia (3′)): {p['n_reset_M_depending_on_ratio']}.\n")
    ch = [[c["src"], c["key"], c["part"] or "—", "tak" if c["reset_Q"] else "nie", "tak" if c["reset_M"] else "nie",
           f3(c["rho"]), f3(c["rho_upper_Q"]), f3(c["rho_upper_M"]), f3(c["adj_w_lower_Q"], 4),
           f3(c["adj_w_lower_M"], 4)] for c in p["changes"]]
    s.append(md_table(["źródło", "jednostka", "część", "reset Q", f"reset {p['M_star']}", "ρ", "górna ρ Q",
                       f"górna ρ {p['M_star']}", "dolna adj_w Q", f"dolna adj_w {p['M_star']}"], ch) if ch else
             "Żadna decyzja „reset” nie zmieniła się.")
    a = p["answer_0_of_N"]
    s.append(f"\n\nOdpowiedź „0 z N” (R7.2) wg {p['M_star']}: VMS reset {'tak' if a['VMS_reset_M'] else 'nie'}; resety "
             f"w rękopisach: {a['n_reset_M']} z {a['n_evaluated']} ({', '.join(a['reset_units_M']) or '—'}); po Holmie "
             f"(B = 20 000): {len(a['holm']['resets_after_holm'])}; werdykt: **{a['verdict_0_of_N']}**. "
             f"P4 w R5.4: " + ", ".join(f"{k}: {v['class_P4_M']}" for k, v in p["R5.4_P4"].items()) + ".\n")
    tq = ap["three_quantities"]
    s.append("\nTrzy wielkości zależności (A8) [bity]:\n\n" + md_table(
        ["jednostka", "MI surowa w wierszu", "MI surowa przez granicę", "nadwyżka nad niezależnością (marginesy) w / przez",
         "p (przez, marginesy)", "nadwyżka nad tasowaniem w wierszu w / przez", "par w / przez"],
        [[k, f3(v["raw_MI_w"]), f3(v["raw_MI_a"]), f"{f3(v['marg_excess_w'])} / {f3(v['marg_excess_a'])}",
          f3(v["p_a_marg"], 4), f"{f3(v['shuffle_excess_w'])} / {f3(v['shuffle_excess_a'])}",
          f"{v['n_within']} / {v['n_across']}"] for k, v in tq.items()]))
    # H12
    h = ap["H12"]
    rows_h = []
    for k in ("s1|VMS|F", "s1|VMS|L"):
        v = h[k]
        rows_h.append([k, f"{f3(v['original']['dLL'])} {ci_txt(v['original']['dLL_ci'])}",
                       f"{f3(v['nested']['dLL'])} {ci_txt(v['nested']['dLL_ci'])}", f3(v["b_both"], 0),
                       f3(v["b_both_nested"], 0), v["folds"]["k_folds"]])
    s.append("\n\n## 5. H12 z zagnieżdżonym LOO (R15 C)\n\n" + md_table(
        ["przebieg", "ΔLL pierwotne", "ΔLL zagnieżdżone", "b′ pierwotne", "b′ zagnieżdżone", "bloki"], rows_h))
    s2 = [(k, v) for k, v in h.items() if k.startswith("s2|")]
    dd = sorted(abs(v["nested"]["dLL"] - v["original"]["dLL"]) for _, v in s2)
    s.append(f"\n\nJednostki serii 2 ({len(s2)} przebiegów): |ΔLL_N − ΔLL| mediana {f3(dd[len(dd) // 2], 4)}, "
             f"maksimum {f3(dd[-1], 4)}; P5 w R5.4 wrażliwe na H12-N: "
             f"{'tak' if ST._p5_sensitive(ap) else 'nie'}.\n")
    sh = ap["secondary_holm"]
    s.append("\nRodzina drugorzędowa serii 1 (Holm) z p wg R15: " + ", ".join(
        f"{k} {f3(sh['p_raw_series1'][k], 4)}→{f3(sh['p_raw_R15'][k], 4)} (Holm {f3(sh['p_holm_R15'][k], 4)})"
        for k in sh["p_raw_R15"]) + ".\n")
    # H5
    rows5 = [[t, f"{v['n_A']}/{v['n_B']}", f3(v["RR"]), f3(v["p_fisher"], 4), f3(v["E1_p_strat"], 4),
              ci_txt(v["E2_RR_ci"]), f"{v['E3_types']['n_A']}/{v['E3_types']['n_B']}", f3(v["E3_types"]["RR"]),
              f3(v["E3_types"]["p_fisher"], 4)] for t, v in ap["H5"].items()]
    s.append("\n## 6. H5–H7: odporność testu Fishera (R15 E)\n\n" + md_table(
        ["test", "n A/B", "RR", "p Fishera", "p warstwowe (folio)", "RR: bootstrap po foliach", "typy A/B", "RR typów",
         "p typów"], rows5))
    # series 4/5/6
    s.append("\n\n## 7. Seria 4 — etykiety (R15 D1)\n\n" + ", ".join(
        f"{k}: {v}" for k, v in sorted(ap["series4"]["counts"].items())) + ".\n")
    s5 = ap["series5"]
    rows_s5 = [[u, v, x["class_R9"], x["class_R15"], "tak" if x["reset_after_M"] else "nie",
                "tak" if x["specificity_R9.2prime"]["NCR"].get("specific") else "nie"]
               for u, d in s5["per_unit"].items() for v, x in d.items()]
    s.append("\n## 8. Seria 5 — M* i swoistość bez ilorazu (R15 D2)\n\n" + md_table(
        ["jednostka", "wariant", "klasa R9", "klasa R15", "reset po usunięciu (M*)", "swoiste wg R9.2′ (NC-R)"], rows_s5)
        + f"\n\nOdpowiedź R9.4 wg R15 (TEST): **{s5['answer_R15']['verdict']}**.\n")
    rows6 = [[k, v["classification_R10"], v["label_R15"], "tak" if v["VMS_scale_excluded"] else "nie",
              f"{f3(v['D_nested']['D'])} {ci_txt(v['D_nested']['D_ci'])}", f3(v["D_nested"]["p"], 4),
              f"{f3(v['D_original']['D'])} {ci_txt(v['D_original']['D_ci'])}", v["worst_control"]]
             for k, v in ap["series6"].items()]
    s.append("\n## 9. Seria 6 — kontrast parowany i etykiety (R15 D3)\n\n" + md_table(
        ["pismo|test", "klasa R10", "etykieta R15", "skala VMS wykluczona", "D (H12-N)", "p_D", "D (H12 pierw.)",
         "najgorsza kontrola (0,01)"], rows6))
    rows0 = [[k, v["n"], v["TP"], v["FP"], v["FN"], v["TN"], f3(v["sensitivity"]), ci_txt(v["sensitivity_cp"]) if v["sensitivity_cp"] else "—",
              f3(v["precision"]), f3(v["kappa"])] for k, v in ap["H0"].items()]
    s.append("\n\n## 10. H0 — macierze pomyłek (R15 F)\n\n" + md_table(
        ["cecha", "n", "TP", "FP", "FN", "TN", "czułość", "CP 95%", "precyzja", "κ"], rows0))
    s.append("\n\n## 11. Tabela statusów\n\n`STATUS_TABLE.md` (" + str(len(rows)) + " wierszy). Liczba wierszy według "
             "etykiety: " + ", ".join(f"{k}: {sum(1 for r in rows if r['label'] == k)}"
                                      for k in sorted({r['label'] for r in rows})) + ".\n")
    return "\n".join(s) + "\n"


def main() -> None:
    reg, cov, cal, ap = (load(n) for n in ("regression.json", "coverage.json", "calibration.json", "apply.json"))
    rows = ST.build(ap, cal, cov)
    concl = ST.conclusion_number(rows)
    (OUT / "STATUS_TABLE.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "STATUS_TABLE.md").write_text(status_table(rows), encoding="utf-8")
    (OUT / "TERMINOLOGY_ERRATA.md").write_text(errata(), encoding="utf-8")
    (OUT / "SUMMARY_S11.md").write_text(summary(reg, cov, cal, ap, rows, concl), encoding="utf-8")
    labels: dict = {}
    for r in rows:
        labels[r["label"]] = labels.get(r["label"], 0) + 1
    dec = {"conclusion_number": concl,
           "conclusion": ("Metoda wykrywa strukturę/statystykę, ale nie daje odczytu" if concl == 2 else
                          "Kalibracja nie przeszła (warstwa strukturalna)"),
           "rule": "R15 §10", "M_star": cov["M_star"], "interval_status": cov["interval_status"],
           "labels": labels, "rows_detected_with_confirmed_calibration": [
               r["id"] for r in rows if r["label"] == ST.L_DET and r["calibration"] == "POTWIERDZONA"]}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
