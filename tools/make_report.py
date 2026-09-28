"""Render results/SUMMARY.md from the JSON results (TRAIN, TEST, exploratory, H0).

Every number quoted in README.md, results/positive_findings.md and results/negative_findings.md comes from
this file, which is regenerated from the JSON outputs - no number is typed by hand.

Run:  python -m tools.make_report
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.paths import RESULTS, require  # noqa: E402


def load(stage: str, name: str) -> dict:
    return json.loads(require(RESULTS / stage / f"{name}.json").read_text(encoding="utf-8"))


def f(x, nd=3) -> str:
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "tak" if x else "nie"
    if isinstance(x, (list, tuple)) and len(x) == 2:
        return f"[{f(x[0], nd)}; {f(x[1], nd)}]"
    if isinstance(x, float):
        if math.isnan(x):
            return "nieokr."
        if math.isinf(x):
            return "∞"
        if x != 0 and abs(x) < 10 ** -nd:
            return f"{x:.1e}"
        return f"{x:.{nd}f}"
    return str(x)


def table(rows: list[list], head: list[str]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(f(c) if not isinstance(c, str) else c for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def main() -> None:
    D = load("test", "decisions")
    TR = {k: load("train", k) for k in ("H1", "H3", "H4", "H5", "H8", "H11", "H12")}
    TE = {k: load("test", k) for k in ("H1", "H2", "H3", "H4", "H5", "H8", "H9", "H10", "H11", "H12")}
    EX = json.loads(require(RESULTS / "exploratory" / "exploratory.json").read_text(encoding="utf-8"))
    H0 = json.loads(require(RESULTS / "scan_check" / "comparison.json").read_text(encoding="utf-8"))
    man_tr = load("train", "manifest")
    man_te = load("test", "manifest")
    md = ["# SUMMARY — wszystkie liczby (generowane przez `tools/make_report.py`)\n",
          f"TRAIN: {man_tr['finished_utc']}, commit kodu `{man_tr['git_head_at_run'][:7]}`; "
          f"TEST: {man_te['finished_utc']}, commit kodu `{man_te['git_head_at_run'][:7]}`; "
          f"SHA-256 PRE_REGISTRATIONS.md `{man_te['prereg_sha256'][:12]}…` (ten sam w obu etapach: "
          f"{'tak' if man_tr['prereg_sha256'] == man_te['prereg_sha256'] else 'NIE'}).\n"]

    # --- decisions ---------------------------------------------------------------------------
    md.append("## 1. Rozstrzygnięcia pre-rejestrowane (TEST)\n")
    rows = []
    for h in ["H1a", "H1b", "H1c", "H4", "H5a", "H8", "H3-first", "H3-last", "H5b-d", "H5b-s", "H5b-o", "H5b-q",
              "H6", "H7", "H11", "H12a", "H12b"]:
        d = D[h]
        rows.append([h, "POZYTYWNY" if d["positive"] else "negatywny", f(d["effect_criterion"]),
                     f(d["negative_control_ok"]), f(d["p_holm"], 4)])
    md.append(table(rows, ["hipoteza", "wynik", "próg efektu spełniony", "kontrola negatywna OK", "p (Holm)"]))
    md.append(f"H2 (czy Naibbe odtwarza H1a–c): " + "; ".join(
        f"{h}: odtwarzają {v['reproduced_by'] or 'żadna kontrola'}, niewyjaśniony przez Naibbe = {f(v['unexplained_by_published_Naibbe'])}"
        for h, v in D["H2"].items()) + "\n")
    md.append(f"H9 (odporność H1a/H1b): {f(D['H9']['positive'])} — {json.dumps(D['H9']['per_hypothesis'], ensure_ascii=False)}\n")
    md.append(f"H10 kalibracja portu Stalneckera: {f(D['H10']['calibration_ok'])}; " + "; ".join(
        f"{law}: replikuje na TEST = {f(v['replicates_on_TEST'])}, odtwarza Naibbe = {v['reproduced_by_naibbe'] or 'nie'}"
        for law, v in D["H10"]["laws"].items()) + "\n")

    # --- H1 -----------------------------------------------------------------------------------
    md.append("## 2. H1 — wzbogacenie glifów na krawędziach wiersza (TRAIN i TEST)\n")
    rows = []
    for h in ("H1a", "H1b", "H1c"):
        for stage, R in (("TRAIN", TR["H1"]), ("TEST", TE["H1"])):
            r = R[h]
            rows.append([h, stage, r["VMS"]["E"], f"{r['VMS']['k_pos']}/{r['VMS']['n_pos']}", r["VMS"]["p"],
                         r["NULL-SHUF"]["E"], r["NULL-SHUF"]["p"], r["BANANA"]["E"], r["BANANA"]["p"]])
    md.append(table(rows, ["hip.", "etap", "E (VMS)", "k/n na pozycji", "p", "E NULL-SHUF", "p", "E BANANA", "p"]))
    tl = TE["H1"]["H1d"]["token_length"]
    md.append("Długość tokenu (TEST, wiersze ≥ 4 tokeny): " + ", ".join(f"{k} {v['mean']:.2f} (n={v['n']})" for k, v in tl.items()) + "\n")
    prof = TE["H1"]["H1d"]
    md.append("Profil H1d (TEST, E i p Holma w profilu): pierwszy glif na F — " + ", ".join(
        f"{g} {v['E']:.2f} ({f(v['p_holm'], 3)})" for g, v in sorted(prof["first_at_F"].items(), key=lambda kv: -kv[1]["E"])) +
        "; ostatni glif na L — " + ", ".join(
        f"{g} {v['E']:.2f} ({f(v['p_holm'], 3)})" for g, v in sorted(prof["last_at_L"].items(), key=lambda kv: -kv[1]["E"])) + "\n")

    md.append("### H2 — te same statystyki na kontrolach (pełne korpusy)\n")
    rows = []
    for c, v in TE["H2"].items():
        rows.append([c, v["role"]] + [(f"{v[h]['E']:.2f} (p={f(v[h]['p'], 4)})" if "E" in v[h] else "nieokr.") for h in ("H1a", "H1b", "H1c")])
    md.append(table(rows, ["korpus", "rola", "H1a", "H1b", "H1c"]))

    # --- H3 -----------------------------------------------------------------------------------
    md.append(f"## 3. H3 — U = zdebiasowane MI(pozycja; glif)/H(glif), {TE['H3']['n_lines_matched']} wierszy na korpus (TEST)\n")
    rows = []
    names = sorted({k.split("|")[0] for k in TE["H3"]["subsampled"]}, key=lambda s: (not s.startswith("VMS"), s))
    for n in names:
        a, b = TE["H3"]["subsampled"][f"{n}|first"], TE["H3"]["subsampled"][f"{n}|last"]
        rows.append([n, a["U_median"], [a["U_lo"], a["U_hi"]], b["U_median"], [b["U_lo"], b["U_hi"]]])
    md.append(table(rows, ["korpus", "U pierwszy glif", "2,5–97,5%", "U ostatni glif", "2,5–97,5%"]))
    md.append("Pełny VMS TEST: " + ", ".join(f"{k}: U={v['U']:.4f}, p={f(v['p'], 4)}" for k, v in TE["H3"]["full"].items()) + "\n")

    # --- H4 -----------------------------------------------------------------------------------
    md.append("## 4. H4 — zależność glifów na styku słów: wewnątrz wiersza vs przez granicę wiersza (TEST)\n")
    rows = [[k, v["n_within"], v["n_across"], v["mi_within"], v["mi_across"], v["D"], v["R"], v["R_ci"], v["p"]]
            for k, v in TE["H4"].items()]
    md.append(table(rows, ["korpus", "par wewn.", "par gran.", "MI wewn. [bit]", "MI gran. [bit]", "D", "R", "przedział R (50% podpróbki)", "p"]))

    # --- H5-H7 --------------------------------------------------------------------------------
    md.append("## 5. H5–H7 — czy tokeny krawędzi to zwykłe słowa z dodanym/zmienionym glifem\n")
    rows = []
    for key in ("H5a", "H5b-d", "H5b-s", "H5b-o", "H5b-q", "H6", "H7"):
        for stage, R in (("TRAIN (w próbie)", TR["H5"]), ("TEST", TE["H5"])):
            r = R[key]
            rows.append([key, stage, f"{r['hits_A']}/{r['n_A']}", f"{r['hits_B']}/{r['n_B']}", r["RR"], r["p"]])
    md.append(table(rows, ["test", "etap", "trafienia A (krawędź)", "trafienia B (wnętrze)", "RR", "p Fishera"]))
    rows = [[k.split("|")[1], TE["H5"][k]["RR"], TE["H5"][k]["p"]] for k in TE["H5"] if k.startswith("H5a|")]
    md.append(table(rows, ["H5a na kontroli", "RR", "p"]))

    # --- H8 -----------------------------------------------------------------------------------
    md.append("## 6. H8 — informacja niesiona przez pozycję (bity/token, model uczony na TRAIN, oceniany na TEST)\n")
    rows = [[k, v["tokens_test"], v["oov_rate_test"], v["G"], v["G_ci"], v["p"],
             EX["E3_h8_known_vs_unknown"].get(k if k != "NULL-SHUF" else "__", {}).get("G_known_tokens")]
            for k, v in TE["H8"].items()]
    md.append(table(rows, ["korpus", "tokenów", "odsetek nieznanych", "G", "95% CI", "p", "G tylko znane tokeny (E3, eksploracyjne)"]))

    # --- H9, H10 ------------------------------------------------------------------------------
    md.append("## 7. H9 — odporność H1a/H1b (TEST)\n")
    rows = [["IT2a", TE["H9"]["IT2a"]["H1a"]["E"], TE["H9"]["IT2a"]["H1a"]["p"], TE["H9"]["IT2a"]["H1b"]["E"], TE["H9"]["IT2a"]["H1b"]["p"]],
            ["bez przerw rysunkowych", TE["H9"]["no_gap"]["H1a"]["E"], TE["H9"]["no_gap"]["H1a"]["p"], TE["H9"]["no_gap"]["H1b"]["E"], TE["H9"]["no_gap"]["H1b"]["p"]],
            ["',' jako brak spacji", TE["H9"]["comma_joined"]["H1a"]["E"], TE["H9"]["comma_joined"]["H1a"]["p"], TE["H9"]["comma_joined"]["H1b"]["E"], TE["H9"]["comma_joined"]["H1b"]["p"]]]
    for hd, v in TE["H9"]["hands"].items():
        if "skipped" in v:
            rows.append([f"ręka {hd}", "pominięta", v["skipped"], "", ""])
        else:
            rows.append([f"ręka {hd}", v["H1a"]["E"], v["H1a"]["p"], v["H1b"]["E"], v["H1b"]["p"]])
    md.append(table(rows, ["wariant", "E H1a", "p", "E H1b", "p"]))
    md.append("## 8. H10 — prawa Stalneckera (iloraz jak w oryginale; p z permutacji wewnątrz wiersza)\n")
    cal = TE["H10"]["calibration_full_ZL3b_original_loader"]
    rows = [[law, cal[law]["published"], cal[law]["ratio"], TE["H10"]["VMS"][law]["ratio"], TE["H10"]["VMS"][law]["p"]] +
            [TE["H10"]["controls"][c][law]["ratio"] for c in ("NAI-P", "NAI-V", "NAI-R")] for law in cal if law != "n_lines"]
    md.append(table(rows, ["prawo", "opublikowane", "nasz port (pełny ZL3b)", "VMS TEST", "p", "NAI-P", "NAI-V", "NAI-R"]))

    # --- H11 ----------------------------------------------------------------------------------
    md.append("## 9. H11 — słownik słowo → sekcja na ślepo (Currier B, sekcje H/B/S) vs losowe słowniki\n")
    m = TE["H11"]["main"]
    rows = [["TRAIN (w próbie)", m["train_accuracy"], m["train_tokens_covered"], m["train_random_mean"], "—", "—"],
            ["TEST (folia nieużyte)", m["test_accuracy"], m["test_tokens_covered"], m["test_random_mean"], m["p_vs_random"], m["label_perm_mean"]]]
    md.append(table(rows, ["próba", "trafność słownika", "pokrytych tokenów", "średnia 1000 losowych słowników", "p vs losowe", "średnia przy permutacji etykiet"]))
    md.append(f"Rozmiar słownika: {m['dictionary_size']} ({m['dictionary_by_section']}); udział najliczniejszej sekcji wśród tokenów TEST: "
              f"{m['majority_token_share']:.3f}. Skład rąk (wiersze): {json.dumps(m['lines_per_section_by_hand'])}.\n")
    for hd, v in TE["H11"]["within_hand"].items():
        if "skipped" in v:
            md.append(f"- w obrębie ręki {hd}: pominięte ({v['skipped']})\n")
        else:
            md.append(f"- w obrębie ręki {hd} (sekcje {v['sections']}): trafność {v['test_accuracy']:.3f} vs losowe "
                      f"{v['test_random_mean']:.3f}, p={f(v['p_vs_random'], 4)}, słownik {v['dictionary_size']} haseł\n")

    # --- H12 ----------------------------------------------------------------------------------
    md.append("## 10. H12 — mechanizm: przekształcenie glifu krawędzi vs pamięć słownictwa pozycji (TEST)\n")
    rows = []
    for key in ("H12a", "H12b"):
        for c, v in TE["H12"][key].items():
            rows.append([key, c, v["n_test_edge"], v["LL_test"]["M0"], v["LL_test"]["M_voc"], v["LL_test"]["M_tr"],
                         v["LL_test"]["M_both"], v["dLL"], v["dLL_ci"], v["p"]])
    md.append(table(rows, ["hip.", "korpus", "tokenów", "LL M0", "LL M_voc", "LL M_tr", "LL M_both", "ΔLL (M_both−M_voc)", "95% CI", "p"]))
    for key in ("H12a", "H12b"):
        v = TE["H12"][key]["VMS"]
        md.append(f"- {key} VMS: λ krawędzi {v['theta_edge']['lambda']} vs wnętrza {v['theta_interior']['lambda']}; "
                  f"dopisywany glif π {v['theta_edge']['top_pi'][:4]}; glif podmieniający ρ {v['theta_edge']['top_rho'][:4]}\n")

    # --- H0, exploratory ------------------------------------------------------------------------
    md.append("## 11. H0 — odczyt ze skanów Beinecke vs ZL3b (4 folia TEST)\n")
    rows = [[fo, v["lines_read"], v["lines_ZL3b"]] + [v["agreement"][k]["agreement"] for k in
            ("first_is_y", "first_is_gallows", "last_is_m", "first_glyph_exact", "last_glyph_exact")]
            for fo, v in H0["per_folio"].items()]
    rows.append(["razem", sum(v["lines_read"] for v in H0["per_folio"].values()),
                 sum(v["lines_ZL3b"] for v in H0["per_folio"].values())] +
                [H0["pooled"][k]["agreement"] for k in ("first_is_y", "first_is_gallows", "last_is_m", "first_glyph_exact", "last_glyph_exact")])
    md.append(table(rows, ["folio", "wierszy odczytanych", "wierszy ZL3b", "zgodność: 1. glif = y", "1. glif = galgant",
                           "ostatni glif = m", "1. glif dokładnie", "ostatni glif dokładnie"]))
    md.append(f"Kryterium H0 (≥ 90% dla każdej cechy): {f(H0['criterion_90pct_each_feature'])}. Pozytywy: "
              + ", ".join(f"{k}: odczyt {v['positives_reading']}, ZL3b {v['positives_ZL3b']}, oba {v['positives_both']}"
                          for k, v in H0["pooled"].items() if "positives_both" in v) + "\n")
    md.append("## 12. Analizy eksploracyjne po TEST (nie zmieniają rozstrzygnięć)\n")
    md.append("E1 — ile razy kontrola BANANA daje p < 0,05 przy 50 różnych ziarnach: " + ", ".join(
        f"{h}: {v['frac_p_below_0.05']:.2f} (p<0,01: {v['frac_p_below_0.01']:.2f}, min p {v['p_min']:.3f})"
        for h, v in EX["E1_banana_seed_sweep"].items()) + "\n")
    e2 = EX["E2_s_prefix_without_sh"]
    md.append("E2 — H5b-s bez słów sh-: " + ", ".join(
        f"{k}: RR={v['RR']:.3f}, p={v['p']:.3f}, udział sh- wśród s-słów na F {v['share_sh_among_s_words_F']:.2f} vs we wnętrzu {v['share_sh_among_s_words_I']:.2f}"
        for k, v in e2.items()) + "\n")
    rows = [[k, v["share_unknown"], v["G_known_tokens"], v["null_mean_known"], v["p_known"], v["G_unknown_tokens"]]
            for k, v in EX["E3_h8_known_vs_unknown"].items()]
    md.append(table(rows, ["korpus", "odsetek nieznanych", "G znane tokeny", "średnia null (znane)", "p", "G nieznane tokeny"]))
    (RESULTS / "SUMMARY.md").write_text("\n".join(md), encoding="utf-8")
    print("written results/SUMMARY.md")


if __name__ == "__main__":
    main()
