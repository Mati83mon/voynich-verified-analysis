"""Series 16 report (R20): SUMMARY_S16.md and decisions.json — every number from results/series16/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT
from methods import s16_mechanisms as M

OUT = ROOT / "results" / "series16"
f3, ci_txt = ST11.f3, ST11.ci_txt
PROF_NAME = {"H": "profil główny H (14 cech: F1–F12, F15, F16)", "W": "profil słowny W (10 cech: F1–F8, F15, F16)"}
MAX_A = {"H": 14, "W": 10}


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def predictions(cal: dict, vms: dict) -> list[list]:
    h, w = vms["results"]["ZL3b"]["H"], vms["results"]["ZL3b"]["W"]
    maxA_h = max(v["adequacy"] for v in h["families"].values())
    maxA_w = max(v["adequacy"] for v in w["families"].values())
    best95 = max(v["count95"] for v in h["families"].values())
    c1, c2 = cal["H"]["C1"], cal["H"]["C2"]
    dh, dw = vms["decision"]["H"]["decision"], vms["decision"]["W"]["decision"]
    top = h["families"][h["ranking"][0]]
    return [
        ["1", "C1 (H): trafienia ≥ 0,75", f"{c1['hits']}/{c1['n']} ({f3(c1['rate'])})",
         "trafione" if c1["rate"] >= 0.75 else "chybione"],
        ["2", "C2 (H): fałszywi zwycięzcy ≤ 5/100", f"{c2['false']}/{c2['n']}", "trafione" if c2["false"] <= 5 else "chybione"],
        ["3", "VMS (H): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 10/14", f"{dh}; max A = {maxA_h}/14",
         "trafione" if dh == "ŻADNA Z BADANYCH RODZIN" and maxA_h <= 10 else "chybione"],
        ["4", "VMS (W): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 8/10", f"{dw}; max A = {maxA_w}/10",
         "trafione" if dw == "ŻADNA Z BADANYCH RODZIN" and maxA_w <= 8 else "chybione"],
        ["5", "rodzina z najwyższym ℓ (H) ma L = 1", f"{h['ranking'][0]}: {top['config']}",
         "trafione" if top["L"] == 1 else "chybione"],
        ["6", "opis porównawczy: najlepsza rodzina ≤ 8/16 (przedziały 95%)", f"max {best95}/16",
         "trafione" if best95 <= 8 else "chybione"]]


def main() -> None:
    chk, reps, tg = load("check.json"), load("reps.json"), load("targets.json")
    cal, vms, man = load("calibration.json"), load("vms.json"), load("manifest.json")
    st = man["stages"]
    s = ["# SUMMARY_S16 — seria 16: turniej historycznych mechanizmów zapisu (generowane przez `tools/make_report_s16.py`)\n",
         f"Rejestracja `R20_SERIES16.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in st.items()) + ".\n",
         f"**Decyzja główna (R20 §7, profil H): {vms['decision']['H']['decision']}.** Uzupełniająca (profil W): "
         f"**{vms['decision']['W']['decision']}**. Seria 16 nie zawiera próby odczytu.\n",
         "## 1. Turniej\n",
         f"Konfiguracji: {chk['n_configs']} w 11 rodzinach; próbek replik: {reps['n_samples']}; jednostek VMS TRAIN: "
         f"{chk['n_units']}; ciągów Σ: {chk['n_sigma']}; celów C1: {tg['n_C1']}, C2: {tg['n_C2']}.\n",
         md_table(["rodzina", "opis", "konfiguracji"],
                  [[f, M.FAMILY_NAMES[f], chk["per_family"][f]] for f in M.FAMILIES]) + "\n"]
    for prof in ("H", "W"):
        c = cal[prof]
        s.append(f"## 2{'a' if prof == 'H' else 'b'}. Kalibracja — {PROF_NAME[prof]}\n")
        s.append(f"C1: trafienia {c['C1']['hits']}/{c['C1']['n']} ({f3(c['C1']['rate'])}, CP {ci_txt(tuple(c['C1']['cp']))}); "
                 f"fałszywi zwycięzcy {c['C1']['wrong']}/{c['C1']['n']} (CP {ci_txt(tuple(c['C1']['wrong_cp']))}). "
                 f"C2: fałszywi zwycięzcy {c['C2']['false']}/{c['C2']['n']} (CP {ci_txt(tuple(c['C2']['cp']))}). "
                 f"**Kalibracja zaliczona: {'tak' if c['passes'] else 'nie'}.**\n")
        s.append(md_table(["rodzina celu", "trafienia (z 10)", "najwyższe ℓ = prawdziwa", "zwycięzcy (rozkład)"],
                          [[f, c["C1"]["per_family"][f]["hits"], c["C1"]["per_family"][f]["best_is_true"],
                            ", ".join(f"{k}: {v}" for k, v in sorted(c["C1"]["confusion"][f].items()))]
                           for f in M.FAMILIES]) + "\n")
        s.append("\n" + md_table(["typ C2", "zwycięzcy (rozkład)"],
                                 [[k, ", ".join(f"{a}: {b}" for a, b in sorted(v.items()))]
                                  for k, v in c["C2"]["per_type"].items()]) + "\n")
    for prof in ("H", "W"):
        r = vms["results"]["ZL3b"][prof]
        s.append(f"## 3{'a' if prof == 'H' else 'b'}. VMS (ZL3b) — {PROF_NAME[prof]}\n")
        s.append(f"Najwyższe ℓ: {r['best']}; przewaga nad drugą rodziną {f3(r['margin'], 2)} (próg ln 100 = 4,61); "
                 f"adekwatność najlepszej: {r['families'][r['best']]['adequacy']}/{MAX_A[prof]}; zwycięzca: "
                 f"{r['winner'] or 'brak'}{'' if r['winner'] else ' (' + r['reason'] + ')'}.\n")
        s.append(md_table(["miejsce", "rodzina", "wybrana konfiguracja (TRAIN)", "D", "ℓ (TEST)", f"A (z {MAX_A[prof]})",
                           "cechy w 95% (z 16)"],
                          [[i + 1, f, r["families"][f]["config"], f3(r["families"][f]["D"], 3),
                            f3(r["families"][f]["loglik"], 1), r["families"][f]["adequacy"], r["families"][f]["count95"]]
                           for i, f in enumerate(r["ranking"])]) + "\n")
    it = vms["results"]["IT2a"]
    s.append("## 4. IT2a (opis, bez decyzji)\n")
    s.append(md_table(["profil", "najwyższe ℓ", "przewaga", "adekwatność najlepszej", "zwycięzca"],
                      [[p, it[p]["best"], f3(it[p]["margin"], 2), it[p]["families"][it[p]["best"]]["adequacy"],
                        it[p]["winner"] or "brak"] for p in ("H", "W")]) + "\n")
    vf = vms["features"]["ZL3b"]["test"]
    s.append("## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)\n")
    s.append(md_table(["cecha"] + list(vf), [["wartość"] + [f3(v, 4) for v in vf.values()]]) + "\n")
    s.append("\n## 6. Przewidywania R20 §8\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                        predictions(cal, vms)) + "\n")
    (OUT / "SUMMARY_S16.md").write_text("\n".join(s), encoding="utf-8")
    dec = {"decision_H": vms["decision"]["H"], "decision_W": vms["decision"]["W"], "rule": "R20 §7",
           "calibration_passes": {p: cal[p]["passes"] for p in ("H", "W")}, "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
