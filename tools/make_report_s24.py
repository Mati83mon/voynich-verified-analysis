"""Series 24 report (R28): SUMMARY_S24.md and decisions.json — every number from results/series24/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT
from methods import s16_mechanisms as M16
from methods import s24_languages as M

OUT = ROOT / "results" / "series24"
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
    nw = all(vms["results"]["ZL3b"][p]["winner"] is None for p in ("H20", "W20"))
    bnl = es["best_new_language"]
    return [
        ["1", "kalibracja H20 zaliczona", f"C1 {cal['H20']['C1']['hits']}/{cal['H20']['C1']['n']}, błędni "
         f"{cal['H20']['C1']['wrong']}, C2 {cal['H20']['C2']['false']}/{cal['H20']['C2']['n']}",
         "trafione" if cal["H20"]["passes"] else "chybione"],
        ["2", "kalibracja W20 zaliczona", f"C1 {cal['W20']['C1']['hits']}/{cal['W20']['C1']['n']}, błędni "
         f"{cal['W20']['C1']['wrong']}, C2 {cal['W20']['C2']['false']}/{cal['W20']['C2']['n']}",
         "trafione" if cal["W20"]["passes"] else "chybione"],
        ["3", "VMS: brak zwycięzcy w obu profilach", f"H20: {vms['decision']['H20']['decision']}; W20: "
         f"{vms['decision']['W20']['decision']}", "trafione" if nw else "chybione"],
        ["4", "ES24-1: żadna konfiguracja nowego języka nie osiąga 13/17", f"maks. {es['max_adequacy_H20_new']}/17",
         "trafione" if es["max_adequacy_H20_new"] < 13 else "chybione"],
        ["5", "ES24-1: najwyższa adekwatność wśród nowych języków: VIE albo ZHO", bnl,
         "trafione" if bnl in ("VIE", "ZHO") else "chybione"],
        ["6", "ES24-1: F2 VMS w zakresie co najmniej jednej konfiguracji VIE albo ZHO",
         f"{len(es['F2_inside_VIE_ZHO'])} konfiguracji", "trafione" if es["F2_inside_VIE_ZHO"] else "chybione"]]


def main() -> None:
    chk, reps, tg = load("check.json"), load("reps.json"), load("targets.json")
    cal, vms, man = load("calibration.json"), load("vms.json"), load("manifest.json")
    st = man["stages"]
    s = ["# SUMMARY_S24 — seria 24: osiem dodatkowych języków naturalnych (generowane przez `tools/make_report_s24.py`)\n",
         f"Rejestracja `R28_SERIES24.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in st.items()) + ".\n",
         f"**Decyzja główna (R28 §4, profil H20): {vms['decision']['H20']['decision']}.** Uzupełniająca (profil W20): "
         f"**{vms['decision']['W20']['decision']}**. Seria 24 nie zawiera próby odczytu.\n",
         "## 1. Turniej\n",
         f"Konfiguracji: {chk['n_configs']} w {len(FAMS)} rodzinach; próbek replik: {reps['n_samples']}; jednostek VMS TRAIN: "
         f"{chk['n_units']}; ciągów Σ: {chk['n_sigma']}; celów C1: {tg['n_C1']}, C2: {tg['n_C2']}.\n",
         md_table(["rodzina", "opis", "konfiguracji"],
                  [[f, M16.FAMILY_NAMES[f], chk["per_family"][f]] for f in FAMS]) + "\n"]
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
    s.append("\n## 6. Przewidywania R28 §6\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                        predictions(cal, vms, load("es24_1.json"))) + "\n")
    (OUT / "SUMMARY_S24.md").write_text("\n".join(s), encoding="utf-8")
    dec = {"decision_H20": vms["decision"]["H20"], "decision_W20": vms["decision"]["W20"], "rule": "R28 §4",
           "calibration_passes": {p: cal[p]["passes"] for p in ("H20", "W20")}, "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
