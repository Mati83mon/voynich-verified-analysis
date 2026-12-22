"""Series 20 report (R24): SUMMARY_S20.md and decisions.json — every number from results/series20/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT
from methods import s18_mechanisms as M

OUT = ROOT / "results" / "series20"
f3, ci_txt = ST11.f3, ST11.ci_txt
PROF_NAME = {"H20": "profil główny H20 (17 cech: F1–F12, F15–F19)",
             "W20": "profil słowny W20 (13 cech: F1–F8, F15–F19)"}
MAX_A = {"H20": 17, "W20": 13}


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


FAMS = M.OLD_FAMILIES


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def predictions(cal: dict, vms: dict, es: dict) -> list[list]:
    dh, dw = vms["decision"]["H20"]["decision"], vms["decision"]["W20"]["decision"]
    r1 = cal["H20"]["C1"]["per_family"]["R1"]["hits"]
    f19 = es["H20"]["F19_vms"]
    r1rng = es["H20"]["F19_ranges"]["R1"]["range"]
    c2 = cal["H20"]["C2"]["false"]
    no_win = vms["results"]["ZL3b"]["H20"]["winner"] is None and vms["results"]["ZL3b"]["W20"]["winner"] is None
    return [
        ["1", "H20: R1 rozpoznane w ≥ 5/10 celów C1", f"{r1}/10", "trafione" if r1 >= 5 else "chybione"],
        ["2", "H20: kalibracja zaliczona", f"C1 {cal['H20']['C1']['hits']}/110, błędni {cal['H20']['C1']['wrong']}, "
         f"C2 {c2}/150", "trafione" if cal["H20"]["passes"] else "chybione"],
        ["3", "W20: kalibracja zaliczona", f"C1 {cal['W20']['C1']['hits']}/110, błędni {cal['W20']['C1']['wrong']}, "
         f"C2 {cal['W20']['C2']['false']}/150", "trafione" if cal["W20"]["passes"] else "chybione"],
        ["4", "VMS (H20 i W20): brak zwycięzcy", f"H20: {dh}; W20: {dw}", "trafione" if no_win else "chybione"],
        ["5", "F19 VMS powyżej zakresu replik wybranej konfiguracji R1 (H20)",
         f"F19 VMS {f3(f19, 3)}; R1 [{f3(r1rng[0], 3)}; {f3(r1rng[1], 3)}]",
         "trafione" if f19 > r1rng[1] else "chybione"],
        ["6", "C2 (H20): ≤ 2/150 fałszywych zwycięzców", f"{c2}/150", "trafione" if c2 <= 2 else "chybione"]]


def main() -> None:
    chk, reps, tg = load("check.json"), load("reps.json"), load("targets.json")
    cal, vms, man = load("calibration.json"), load("vms.json"), load("manifest.json")
    st = man["stages"]
    s = ["# SUMMARY_S20 — seria 20: turniej 11 rodzin z cechą F19 (generowane przez `tools/make_report_s20.py`)\n",
         f"Rejestracja `R24_SERIES20.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in st.items()) + ".\n",
         f"**Decyzja główna (R24 §5, profil H20): {vms['decision']['H20']['decision']}.** Uzupełniająca (profil W20): "
         f"**{vms['decision']['W20']['decision']}**. Seria 20 nie zawiera próby odczytu.\n",
         "## 1. Turniej\n",
         f"Konfiguracji: {chk['n_configs']} w {len(FAMS)} rodzinach; próbek replik: {reps['n_samples']}; jednostek VMS TRAIN: "
         f"{chk['n_units']}; ciągów Σ: {chk['n_sigma']}; celów C1: {tg['n_C1']}, C2: {tg['n_C2']}.\n",
         md_table(["rodzina", "opis", "konfiguracji"],
                  [[f, M.FAMILY_NAMES[f], chk["per_family"][f]] for f in FAMS]) + "\n"]
    for prof in ("H20", "W20"):
        c = cal[prof]
        s.append(f"## 2{'a' if prof == 'H20' else 'b'}. Kalibracja — {PROF_NAME[prof]}\n")
        s.append(f"C1: trafienia {c['C1']['hits']}/{c['C1']['n']} ({f3(c['C1']['rate'])}, CP {ci_txt(tuple(c['C1']['cp']))}); "
                 f"fałszywi zwycięzcy {c['C1']['wrong']}/{c['C1']['n']} (CP {ci_txt(tuple(c['C1']['wrong_cp']))}). "
                 f"C2: fałszywi zwycięzcy {c['C2']['false']}/{c['C2']['n']} (CP {ci_txt(tuple(c['C2']['cp']))}). "
                 f"**Kalibracja zaliczona: {'tak' if c['passes'] else 'nie'}.**\n")
        s.append(md_table(["rodzina celu", "trafienia (z 10)", "najwyższe ℓ = prawdziwa", "zwycięzcy (rozkład)"],
                          [[f, c["C1"]["per_family"][f]["hits"], c["C1"]["per_family"][f]["best_is_true"],
                            ", ".join(f"{k}: {v}" for k, v in sorted(c["C1"]["confusion"][f].items()))]
                           for f in FAMS]) + "\n")
        s.append("\n" + md_table(["typ C2", "zwycięzcy (rozkład)"],
                                 [[k, ", ".join(f"{a}: {b}" for a, b in sorted(v.items()))]
                                  for k, v in c["C2"]["per_type"].items()]) + "\n")
    for prof in ("H20", "W20"):
        r = vms["results"]["ZL3b"][prof]
        s.append(f"## 3{'a' if prof == 'H20' else 'b'}. VMS (ZL3b) — {PROF_NAME[prof]}\n")
        s.append(f"Najwyższe ℓ: {r['best']}; przewaga nad drugą rodziną {f3(r['margin'], 2)} (próg ln 100 = 4,61); "
                 f"adekwatność najlepszej: {r['families'][r['best']]['adequacy']}/{MAX_A[prof]}; zwycięzca: "
                 f"{r['winner'] or 'brak'}{'' if r['winner'] else ' (' + r['reason'] + ')'}.\n")
        s.append(md_table(["miejsce", "rodzina", "wybrana konfiguracja (TRAIN)", "D", "ℓ (TEST)", f"A (z {MAX_A[prof]})",
                           "cechy w 95% (z 16)", "cechy VMS poza [min; max] replik"],
                          [[i + 1, f, r["families"][f]["config"], f3(r["families"][f]["D"], 3),
                            f3(r["families"][f]["loglik"], 1), r["families"][f]["adequacy"], r["families"][f]["count95"],
                            ", ".join(f"{k} ({v})" for k, v in r["families"][f]["outside"].items()) or "—"]
                           for i, f in enumerate(r["ranking"])]) + "\n")
    it = vms["results"]["IT2a"]
    s.append("## 4. IT2a (opis, bez decyzji)\n")
    s.append(md_table(["profil", "najwyższe ℓ", "przewaga", "adekwatność najlepszej", "zwycięzca"],
                      [[p, it[p]["best"], f3(it[p]["margin"], 2), it[p]["families"][it[p]["best"]]["adequacy"],
                        it[p]["winner"] or "brak"] for p in ("H20", "W20")]) + "\n")
    vf = vms["features"]["ZL3b"]["test"]
    s.append("## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)\n")
    s.append(md_table(["cecha"] + list(vf), [["wartość"] + [f3(v, 4) for v in vf.values()]]) + "\n")
    s.append("\n## 6. Przewidywania R24 §7\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                        predictions(cal, vms, load("es20_1.json"))) + "\n")
    (OUT / "SUMMARY_S20.md").write_text("\n".join(s), encoding="utf-8")
    dec = {"decision_H20": vms["decision"]["H20"], "decision_W20": vms["decision"]["W20"], "rule": "R24 §5",
           "calibration_passes": {p: cal[p]["passes"] for p in ("H20", "W20")}, "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
