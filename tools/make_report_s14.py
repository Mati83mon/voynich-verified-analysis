"""Series 14 report (R18): SUMMARY_S14.md and decisions.json — every number from results/series14/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT

OUT = ROOT / "results" / "series14"
f3, ci_txt = ST11.f3, ST11.ci_txt


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def kn(x: dict) -> str:
    return f"{x['k']}/{x['n']} {ci_txt((x['cp_lo'], x['cp_hi']))} — {x['strength']}"


def predictions(cal: dict, vms: dict, k2x: dict) -> list[list]:
    k1 = cal["K1"]
    k2 = cal["K2"]
    k3 = cal["K3"]
    m = vms["T1_crop"]
    aux = vms["auxiliary"]
    out = [["1", "K1: siła ZWALIDOWANA dla S-A i S-B", f"S-A {k1['S_A']['strength']}, S-B {k1['S_B']['strength']}",
            "trafione" if k1["S_A"]["strength"] == k1["S_B"]["strength"] == "ZWALIDOWANA" else "chybione"],
           ["2", "K2: siła ZWALIDOWANA", f"S-A {k2['S_A']['strength']}, S-B {k2['S_B']['strength']} (200 ziaren; poza rejestracją, wg D1 na 1000 "
            f"ziarnach: S-A {k2x['S_A']['strength']}, S-B {k2x['S_B']['strength']})",
            "trafione" if k2["S_A"]["strength"] == k2["S_B"]["strength"] == "ZWALIDOWANA" else "chybione"],
           ["3", "K3: moc ≥ 0,8 dla (k=20, m=2); dla m=1 < 0,8",
            f"(20,2) {f3(k3['k20|m2']['power_both'])}; (20,1) {f3(k3['k20|m1']['power_both'])}",
            "trafione" if k3["k20|m2"]["power_both"] >= 0.8 and k3["k20|m1"]["power_both"] < 0.8 else "chybione"],
           ["4", "VMS: S-A dodatnia, p_Holm ≥ 0,01; decyzja NIEWYKRYTY",
            f"S-A {f3(m['S_A'], 4)}, p_Holm {f3(m['p_holm_A'], 4)}; decyzja główna {vms['decision']} "
            f"(uzupełniająca wg D1: {vms['decision_supplementary_D1']})",
            "trafione" if m["S_A"] > 0 and m["p_holm_A"] >= 0.01 and vms["decision"] == "NIEWYKRYTY" else "chybione"],
           ["5", "T2 i T3: p > 0,05",
            f"T2 p_A {f3(aux['T2_crop']['p_A'], 4)}, p_B {f3(aux['T2_crop']['p_B'], 4)}; T3 p_A {f3(aux['T3_crop']['p_A'], 4)}, "
            f"p_B {f3(aux['T3_crop']['p_B'], 4)}",
            "trafione" if min(aux["T2_crop"]["p_A"], aux["T2_crop"]["p_B"], aux["T3_crop"]["p_A"],
                              aux["T3_crop"]["p_B"]) > 0.05 else "chybione"]]
    return out


def main() -> None:
    chk, cal, vms, man = load("check.json"), load("calibration.json"), load("vms.json"), load("manifest.json")
    k2x = load("k2ext.json")
    s = ["# SUMMARY_S14 — seria 14: rysunek rośliny a tekst strony (generowane przez `tools/make_report_s14.py`)\n",
         f"Rejestracja `R18_SERIES14.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in man["stages"].items() if k != "report") + ".\n",
         f"**Decyzja główna (R18 §5): {vms['decision']}.** Decyzja uzupełniająca wg D1 (K2 na 1000 ziarnach): "
         f"**{vms['decision_supplementary_D1']}**. Seria 14 nie zawiera próby odczytu.\n",
         f"## 1. Dane\n\nStron zielnikowych z wektorem obrazu: {chk['n_pages']}; warstwy (język × ręka): " +
         ", ".join(f"{k} {v}" for k, v in chk["strata"].items()) + f"; par dozwolonych (różne składki, ten sam język): "
         f"{chk['n_allowed_pairs']}; stron w S-B: {chk['n_rows_B']}.\n"]
    k1, k2 = cal["K1"], cal["K2"]
    s.append("## 2. Kalibracja (R18 §4)\n\n" + md_table(
        ["kontrola", "ziaren", "S-A: p < 0,01 (CP; siła)", "S-B: p < 0,01 (CP; siła)", "zaliczona"],
        [["K1 — tokeny przetasowane między stronami", k1["n"], kn(k1["S_A"]), kn(k1["S_B"]),
          "tak" if cal["K1_passes"] else "nie"],
         ["K2 — tekst z reguł samokopiowania (rejestracja: 200 ziaren)", k2["n"], kn(k2["S_A"]), kn(k2["S_B"]),
          "tak" if cal["K2_passes"] else "nie"],
         ["K2 rozszerzona wg D1 (1000 ziaren)", k2x["n"], kn(k2x["S_A"]), kn(k2x["S_B"]), "tak" if k2x["passes"] else "nie"]]))
    s.append("\n\nK3 — moc (wstawiona „nazwa” wspólna dla grupy wizualnej; Holm, α = 0,01):\n\n" + md_table(
        ["k grup", "m wstawień", "moc S-A", "moc S-B", "moc obu"],
        [[key.split("|")[0][1:], key.split("|")[1][1:], f3(v["power_A"]), f3(v["power_B"]), f3(v["power_both"])]
         for key, v in cal["K3"].items()]))
    m = vms["T1_crop"]
    s.append("\n\nUwaga: K3 wstawia „nazwy” do prawdziwego tekstu VMS, więc moc jest liczona na tle ewentualnego "
             "istniejącego związku (zapisane w rejestracji; ograniczenie omówione w CONCLUSIONS_S14).\n")
    s.append("## 3. Wynik na VMS (R18 §3)\n\n" + md_table(
        ["reprezentacja", "S-A", "p", "p_Holm", "S-B", "p", "p_Holm", "zero S-A (mediana; q95; q99)",
         "zero S-B (mediana; q95; q99)"],
        [[name, f3(r["S_A"], 4), f3(r["p_A"], 4), f3(r.get("p_holm_A"), 4), f3(r["S_B"], 4), f3(r["p_B"], 4),
          f3(r.get("p_holm_B"), 4), "; ".join(f3(x, 4) for x in r["null_A_q"]), "; ".join(f3(x, 4) for x in r["null_B_q"])]
         for name, r in [("T1 × wycinek (główna)", m), ("T2 × wycinek", vms["auxiliary"]["T2_crop"]),
                         ("T3 × wycinek", vms["auxiliary"]["T3_crop"]), ("T1 × cała strona", vms["auxiliary"]["T1_full"])]]))
    se = vms["sensitivity"]
    s.append(f"\n\nAnaliza czułości (wszystkie pary tego samego języka, n = {se['n_pairs']}): ρ surowe "
             f"{f3(se['raw_rho_same_language'], 4)}, ρ częściowe (kontrola odległości folio i tej samej składki) "
             f"{f3(se['partial_rho'], 4)}.\n")
    if vms["candidate_pairs"]:
        s.append("\n## 4. Pary kandydackie (opis, bez interpretacji)\n\n" + md_table(
            ["strony", "podob. obrazu", "podob. T1", "wspólne typy (do 30)"],
            [[" / ".join(c["pages"]), f3(c["image_sim"], 3), f3(c["text_sim"], 3), " ".join(c["common_types"])]
             for c in vms["candidate_pairs"]]))
    else:
        s.append("\n## 4. Pary kandydackie\n\nNie wypisano (R18 §5: lista tylko przy decyzji WYKRYTY).\n")
    s.append("\n## 5. Przewidywania R18 §6\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                          predictions(cal, vms, k2x)))
    (OUT / "SUMMARY_S14.md").write_text("\n".join(s) + "\n", encoding="utf-8")
    dec = {"decision": vms["decision"], "decision_supplementary_D1": vms["decision_supplementary_D1"], "rule": "R18 §5", "S_A": m["S_A"], "p_holm_A": m["p_holm_A"], "S_B": m["S_B"],
           "p_holm_B": m["p_holm_B"], "K1_passes": cal["K1_passes"], "K2_passes": cal["K2_passes"], "K2_D1_passes": k2x["passes"],
           "power_k20_m2": cal["power_k20_m2"], "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
