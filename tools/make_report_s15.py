"""Series 15 report (R19): SUMMARY_S15.md and decisions.json — every number from results/series15/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT

OUT = ROOT / "results" / "series15"
f3, ci_txt = ST11.f3, ST11.ci_txt
AUX_NAMES = {"T1|B|CS": "T1 × IMG-B (sama warstwa pisma), N-CS", "T1|F|CS": "T1 × IMG-F (cała strona, seria 7), N-CS",
             "T1|P|Q": "T1 × IMG-P, zero N-Q", "T1|P|S14": "T1 × IMG-P, zero N-S14 (jak seria 14)",
             "T2|P|CS": "T2 (pierwsze tokeny akapitów) × IMG-P, N-CS", "T2p|P|CS": "T2p (pierwszy token strony) × IMG-P, N-CS",
             "T3|P|CS": "T3 (bigramy glifów) × IMG-P, N-CS", "T3|B|CS": "T3 × IMG-B, N-CS"}
K3_NAMES = {"EXACT1": "EXACT m = 1", "EXACT2": "EXACT m = 2", "NOISY2": "NOISY m = 2", "PARTIAL2": "PARTIAL m = 2",
            "MISMATCH2": "MISMATCH m = 2"}


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def kn(x: dict) -> str:
    return f"{x['k']}/{x['n']} {ci_txt((x['cp_lo'], x['cp_hi']))} — {x['strength']}"


def q3(q: list[float]) -> str:
    return "; ".join(f3(v, 4) for v in q)


def test_row(name: str, r: dict) -> list:
    return [name, f3(r["S_A"], 4), f3(r["p_A"], 4), f3(r["p_holm_A"], 4), f3(r["S_B"], 4), f3(r["p_B"], 4),
            f3(r["p_holm_B"], 4), q3(r["null_A_q"]), q3(r["null_B_q"])]


def predictions(qc: dict, cal: dict, vms: dict, vc: dict) -> list[list]:
    ctrl = {c: cal[c] for c in ("K1", "K-SS", "K2")}
    all_val = all(v[s]["strength"] == "ZWALIDOWANA" for v in ctrl.values() for s in ("S_A", "S_B"))
    k3 = cal["K3"]
    f = vms["auxiliary"]["T1|F|CS"]
    return [
        ["1", "kontrola jakości wyłącza ≤ 10 stron", f"wyłączonych {qc['n_excluded']}",
         "trafione" if qc["n_excluded"] <= 10 else "chybione"],
        ["2", "K1, K-SS, K2: siła ZWALIDOWANA dla S-A i S-B",
         "; ".join(f"{c}: S-A {v['S_A']['strength']}, S-B {v['S_B']['strength']}" for c, v in ctrl.items()),
         "trafione" if all_val else "chybione"],
        ["3", "moc: EXACT m = 2 ≥ 0,8; NOISY ≥ 0,8; MISMATCH < 0,8",
         f"EXACT2 {f3(k3['EXACT2']['power_rule'])}; NOISY2 {f3(k3['NOISY2']['power_rule'])}; "
         f"MISMATCH2 {f3(k3['MISMATCH2']['power_rule'])}",
         "trafione" if (k3["EXACT2"]["power_rule"] >= 0.8 and k3["NOISY2"]["power_rule"] >= 0.8
                        and k3["MISMATCH2"]["power_rule"] < 0.8) else "chybione"],
        ["4", "VMS T1 × IMG-P: decyzja NIEWYKRYTA", f"decyzja {vms['decision']}",
         "trafione" if vms["decision"] == "NIEWYKRYTA" else "chybione"],
        ["5", "IMG-F × T1 pod N-CS: p_Holm ≥ 0,01 dla obu", f"p_Holm S-A {f3(f['p_holm_A'], 4)}, S-B {f3(f['p_holm_B'], 4)}",
         "trafione" if f["p_holm_A"] >= 0.01 and f["p_holm_B"] >= 0.01 else "chybione"],
        ["6", "V-CHECK: NN wybrany w ≥ 60% ocen", f"{vc['nn_chosen']}/{vc['n']} ({f3(vc['share'])})",
         "trafione" if vc["share"] >= 0.6 else "chybione"]]


def main() -> None:
    im, qc, vc, chk = load("images/images.json"), load("qc.json"), load("vcheck_result.json"), load("check.json")
    cal, vms, man = load("calibration.json"), load("vms.json"), load("manifest.json")
    m = vms["T1_P_CS"]
    st = man["stages"]
    s = ["# SUMMARY_S15 — seria 15: rysunek rośliny bez pisma a tekst strony (generowane przez `tools/make_report_s15.py`)\n",
         f"Rejestracja `R19_SERIES15.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in st.items()) + ".\n",
         f"**Decyzja (R19 §8): {vms['decision']}.** Seria 15 nie zawiera próby odczytu.\n"]
    if vms["decision"] == "WYKRYTA ZGODNOŚĆ":
        s.append("Sformułowanie z rejestracji: wykryto zgodność podobieństwa obrazu rośliny (po usunięciu pisma) i "
                 "tekstu, niewyjaśnioną przez zastosowane kontrole.\n")
    elif vms["decision"] == "NIEWYKRYTA":
        s.append("Sformułowanie z rejestracji: nie wykryto związku tą reprezentacją i procedurą; w symulacji procedura "
                 "wykrywała z mocą podaną w §4 modele wstawionego wspólnego tokenu (warianty K3).\n")
    s.append("## 1. Obrazy i kontrola jakości (R19 §2–3)\n")
    s.append(f"Stron: {im['n_pages']}; pustych masek: {im['n_mask_empty']}; plansz kontrolnych: {im['n_qc_sheets']}. "
             f"Wyłączone (`text` = 2 lub `plant` = 2): {qc['n_excluded']} — {', '.join(qc['excluded']) or 'brak'}. "
             f"Analizowane: {qc['n_keep']}; w analizie czułości (`plant` = 0): {qc['n_keep_strict']}. "
             f"Wejście adekwatne (≤ 23 wyłączonych): {'tak' if qc['input_adequate'] else 'nie'}.\n")
    lc = qc["label_counts"]
    s.append(md_table(["etykieta", "0", "1", "2"],
                      [[k, lc[k].get("0", 0), lc[k].get("1", 0), lc[k].get("2", "—")] for k in ("text", "plant", "edge")])
             + "\n")
    s.append(f"Liczba roślin na stronie (`multi`): 1 — {lc['multi'].get('1', 0)}, 2+ — {lc['multi'].get('2', 0)}.\n")
    s.append("## 2. Kontrola wizualna sąsiadów V-CHECK (R19 §4, opis)\n")
    s.append(f"NN wybrany w {vc['nn_chosen']}/{vc['n']} ocen ({f3(vc['share'])}), przedział CP "
             f"{ci_txt((vc['cp_lo'], vc['cp_hi']))}, p jednostronne {f3(vc['p_one_sided'], 4)}. Oceniał autor analizy "
             "(model językowy), bez dostępu do klucza; ocena nie jest niezależna.\n")
    b = chk["blocks"]
    s.append("## 3. Bloki i zero N-CS (R19 §6)\n")
    s.append(f"Stron: {chk['n_pages']}; par dozwolonych: {chk['n_allowed_pairs']}; stron w S-B: {chk['n_rows_B']}; bloków "
             f"(składka × język × ręka): {b['n_blocks']}; stron nieruchomych: {b['n_fixed_pages']}; liczba różnych przypisań "
             f"N-CS: 10^{f3(b['log10_cs_arrangements'], 1)}. Model K-SS: φ = {f3(chk['kss']['phi'], 3)}, 20 składowych "
             f"wyjaśnia {f3(chk['kss']['explained_variance_20pc'], 3)} wariancji.\n")
    s.append(md_table(["blok", "stron"], [[k, v] for k, v in b["sizes"].items()]) + "\n")
    s.append("## 4. Kontrole (R19 §7)\n")
    s.append(md_table(["kontrola", "ziaren", "S-A: p < 0,01 (CP; siła)", "S-B: p < 0,01 (CP; siła)",
                       "alarmy pełnej reguły", "zaliczona"],
                      [[c, cal[c]["n"], kn(cal[c]["S_A"]), kn(cal[c]["S_B"]), cal[c]["rule_alarms"],
                        "tak" if cal[c]["passes"] else "nie"] for c in ("K1", "K-SS", "K2")]) + "\n")
    s.append("\nK3 — moc pełnej reguły (obie p_Holm < 0,01), grupy k = 20 z IMG-P:\n")
    s.append(md_table(["wariant", "moc reguły", "moc S-A", "moc S-B", "grup łączących składki (mediana)"],
                      [[K3_NAMES[v], f3(x["power_rule"]), f3(x["power_A"]), f3(x["power_B"]),
                        f3(x["cross_quire_groups_median"], 1)] for v, x in cal["K3"].items()]) + "\n")
    s.append("\nOgraniczenie zapisane w rejestracji: grupy K3 pochodzą z tej samej reprezentacji, którą mierzy test (moc "
             "optymistyczna).\n")
    s.append("## 5. Wynik na VMS (R19 §8)\n")
    s.append(md_table(["test", "S-A", "p", "p_Holm", "S-B", "p", "p_Holm", "zero S-A (mediana; q95; q99)",
                       "zero S-B (mediana; q95; q99)"],
                      [test_row("**T1 × IMG-P, N-CS (główny)**", m)]
                      + [test_row(AUX_NAMES[k], r) for k, r in vms["auxiliary"].items()]) + "\n")
    se = vms["sensitivity"]
    pc = se["partial_control_B"]
    s.append(f"\nAnaliza czułości: tylko strony z `plant` = 0 — S-A {f3(se['strict_plant0']['S_A'], 4)} "
             f"(p_Holm {f3(se['strict_plant0']['p_holm_A'], 4)}), S-B {f3(se['strict_plant0']['S_B'], 4)} "
             f"(p_Holm {f3(se['strict_plant0']['p_holm_B'], 4)}). Korelacja częściowa S-A z kontrolą podobieństwa IMG-B: "
             f"ρ {f3(pc['partial_rho'], 4)} (surowe {f3(pc['raw_rho'], 4)}; IMG-P↔IMG-B {f3(pc['rho_image_control'], 4)}; "
             f"tekst↔IMG-B {f3(pc['rho_text_control'], 4)}; par {pc['n_pairs']}). Odsetek par z podobieństwem 0: T2 "
             f"{f3(se['T2_zero_jaccard_share'], 3)}, T2p {f3(se['T2p_zero_share'], 3)}.\n")
    if vms["candidate_pairs"]:
        s.append("\n## 6. Pary kandydackie (opis, bez interpretacji)\n\n" + md_table(
            ["strony", "podob. IMG-P", "podob. T1", "wspólne typy (do 30)"],
            [[" / ".join(c["pages"]), f3(c["image_sim"], 3), f3(c["text_sim"], 3), " ".join(c["common_types"])]
             for c in vms["candidate_pairs"]]) + "\n")
    else:
        s.append("\n## 6. Pary kandydackie\n\nNie wypisano (R19 §8: lista tylko przy decyzji WYKRYTA ZGODNOŚĆ).\n")
    s.append("\n## 7. Przewidywania R19 §9\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                       predictions(qc, cal, vms, vc)) + "\n")
    (OUT / "SUMMARY_S15.md").write_text("\n".join(s), encoding="utf-8")
    dec = {"decision": vms["decision"], "rule": "R19 §8", "S_A": m["S_A"], "p_holm_A": m["p_holm_A"], "S_B": m["S_B"],
           "p_holm_B": m["p_holm_B"], "controls_pass": vms["controls_pass"], "power_exact2": vms["power_exact2"],
           "input_adequate": vms["input_adequate"], "n_pages": chk["n_pages"], "n_excluded": qc["n_excluded"],
           "vcheck_share": vc["share"], "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
