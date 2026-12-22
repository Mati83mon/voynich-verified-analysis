"""Series 19 report (R23): SUMMARY_S19.md and decisions.json — every number from results/series19/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT
from methods import s18_mechanisms as M

OUT = ROOT / "results" / "series19"
f3, ci_txt = ST11.f3, ST11.ci_txt
PROF_NAME = {"H18": "profil główny H18 (16 cech: F1–F12, F15–F18)",
             "W18": "profil słowny W18 (12 cech: F1–F8, F15–F18)"}
MAX_A = {"H18": 16, "W18": 12}


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


FAMS = M.OLD_FAMILIES


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def predictions(cal: dict, vms: dict, es: dict) -> list[list]:
    h = vms["results"]["ZL3b"]["H18"]
    c2 = cal["H18"]["C2"]["per_type"]
    tr = sum(v for w, v in c2["TRANS"].items() if w != "None")
    vg = sum(v for w, v in c2["VIG"].items() if w != "None")
    dh, dw = vms["decision"]["H18"]["decision"], vms["decision"]["W18"]["decision"]
    maxA = max(v["adequacy"] for v in h["families"].values())
    e = es["H18"]
    return [
        ["1", "H18: kalibracja zaliczona", f"C1 {cal['H18']['C1']['hits']}/110, błędni {cal['H18']['C1']['wrong']}, "
         f"C2 {cal['H18']['C2']['false']}/150", "trafione" if cal["H18"]["passes"] else "chybione"],
        ["2", "W18: kalibracja zaliczona (≈ 0,55)", f"C1 {cal['W18']['C1']['hits']}/110, błędni "
         f"{cal['W18']['C1']['wrong']}, C2 {cal['W18']['C2']['false']}/150", "trafione" if cal["W18"]["passes"] else "chybione"],
        ["3", "C2 (H18): TRANS 0/25, VIG ≤ 1/25", f"TRANS {tr}/25, VIG {vg}/25", "trafione" if tr == 0 and vg <= 1 else "chybione"],
        ["4", "VMS (H18): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 11/16", f"{dh}; max A = {maxA}/16",
         "trafione" if dh == "ŻADNA Z BADANYCH RODZIN" and maxA <= 11 else "chybione"],
        ["5", "VMS (W18): ŻADNA Z BADANYCH RODZIN", dw, "trafione" if dw == "ŻADNA Z BADANYCH RODZIN" else "chybione"],
        ["6", "ES19-1 (H18): ta sama konfiguracja w ≥ 8/11 rodzin i |ΔA| ≤ 1 w ≥ 8/11",
         f"ta sama konfiguracja {e['same_config']}/11; |ΔA| ≤ 1 {e['adequacy_within_1']}/11",
         "trafione" if e["same_config"] >= 8 and e["adequacy_within_1"] >= 8 else "chybione"]]


def main() -> None:
    chk, reps, tg = load("check.json"), load("reps.json"), load("targets.json")
    cal, vms, man = load("calibration.json"), load("vms.json"), load("manifest.json")
    st = man["stages"]
    s = ["# SUMMARY_S19 — seria 19: powtórka turnieju 11 rodzin z F18 na nowych ziarnach (generowane przez `tools/make_report_s19.py`)\n",
         f"Rejestracja `R23_SERIES19.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in st.items()) + ".\n",
         f"**Decyzja główna (R23 §5, profil H18): {vms['decision']['H18']['decision']}.** Uzupełniająca (profil W18): "
         f"**{vms['decision']['W18']['decision']}**. Seria 19 nie zawiera próby odczytu.\n",
         "## 1. Turniej\n",
         f"Konfiguracji: {chk['n_configs']} w {len(FAMS)} rodzinach; próbek replik: {reps['n_samples']}; jednostek VMS TRAIN: "
         f"{chk['n_units']}; ciągów Σ: {chk['n_sigma']}; celów C1: {tg['n_C1']}, C2: {tg['n_C2']}.\n",
         md_table(["rodzina", "opis", "konfiguracji"],
                  [[f, M.FAMILY_NAMES[f], chk["per_family"][f]] for f in FAMS]) + "\n"]
    for prof in ("H18", "W18"):
        c = cal[prof]
        s.append(f"## 2{'a' if prof == 'H18' else 'b'}. Kalibracja — {PROF_NAME[prof]}\n")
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
    for prof in ("H18", "W18"):
        r = vms["results"]["ZL3b"][prof]
        s.append(f"## 3{'a' if prof == 'H18' else 'b'}. VMS (ZL3b) — {PROF_NAME[prof]}\n")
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
                        it[p]["winner"] or "brak"] for p in ("H18", "W18")]) + "\n")
    vf = vms["features"]["ZL3b"]["test"]
    s.append("## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)\n")
    s.append(md_table(["cecha"] + list(vf), [["wartość"] + [f3(v, 4) for v in vf.values()]]) + "\n")
    s.append("\n## 6. Przewidywania R23 §7\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                        predictions(cal, vms, load("es19_1.json"))) + "\n")
    (OUT / "SUMMARY_S19.md").write_text("\n".join(s), encoding="utf-8")
    dec = {"decision_H18": vms["decision"]["H18"], "decision_W18": vms["decision"]["W18"], "rule": "R23 §5",
           "calibration_passes": {p: cal[p]["passes"] for p in ("H18", "W18")}, "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
