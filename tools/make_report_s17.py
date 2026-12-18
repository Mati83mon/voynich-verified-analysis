"""Series 17 report (R21): SUMMARY_S17.md and decisions.json — every number from results/series17/*.json."""
from __future__ import annotations

import json

from analysis import s11_status as ST11
from analysis.paths import ROOT
from methods import s16_mechanisms as M

OUT = ROOT / "results" / "series17"
f3, ci_txt = ST11.f3, ST11.ci_txt
PROF_NAME = {"H17": "profil główny H17 (15 cech: F1–F12, F15, F16, F17)",
             "W17": "profil słowny W17 (11 cech: F1–F8, F15, F16, F17)"}
MAX_A = {"H17": 15, "W17": 11}


def load(name: str):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def predictions(cal: dict, vms: dict) -> list[list]:
    h = vms["results"]["ZL3b"]["H17"]
    maxA_h = max(v["adequacy"] for v in h["families"].values())
    c1, c2 = cal["H17"]["C1"], cal["H17"]["C2"]
    dh, dw = vms["decision"]["H17"]["decision"], vms["decision"]["W17"]["decision"]
    vig_r2 = c2["per_type"]["VIG"].get("R2", 0)
    out = [
        ["1", "C1 (H17): trafienia ≥ 0,75", f"{c1['hits']}/{c1['n']} ({f3(c1['rate'])})",
         "trafione" if c1["rate"] >= 0.75 else "chybione"],
        ["2", "C2 (H17): fałszywi zwycięzcy ≤ 5/100; żaden VIG nie wygrywa jako R2",
         f"{c2['false']}/{c2['n']}; VIG → R2: {vig_r2}", "trafione" if c2["false"] <= 5 and vig_r2 == 0 else "chybione"],
        ["3", "VMS (H17): ŻADNA Z BADANYCH RODZIN; najlepsza adekwatność ≤ 11/15", f"{dh}; max A = {maxA_h}/15",
         "trafione" if dh == "ŻADNA Z BADANYCH RODZIN" and maxA_h <= 11 else "chybione"],
        ["4", "VMS (W17): ŻADNA Z BADANYCH RODZIN", dw, "trafione" if dw == "ŻADNA Z BADANYCH RODZIN" else "chybione"]]
    top = h["ranking"][0]
    f17_out = "F17" in h["families"][top]["outside"]
    cnt = {k: sum(k in v["outside"] for v in h["families"].values()) for k in ("F8", "F16")}
    out += [["5", "F17 VMS w zakresie replik rodziny z najwyższym ℓ", f"{top}: F17 {'poza' if f17_out else 'w'} zakresie",
             "chybione" if f17_out else "trafione"],
            ["6", "F8 i F16 poza zakresem u ≥ 8 z 11 rodzin", f"F8: {cnt['F8']}, F16: {cnt['F16']}",
             "trafione" if cnt["F8"] >= 8 and cnt["F16"] >= 8 else "chybione"]]
    return out


def main() -> None:
    chk, reps, tg = load("check.json"), load("reps.json"), load("targets.json")
    cal, vms, man = load("calibration.json"), load("vms.json"), load("manifest.json")
    st = man["stages"]
    s = ["# SUMMARY_S17 — seria 17: turniej mechanizmów zapisu z pulami tekstów jawnych (generowane przez `tools/make_report_s16.py`)\n",
         f"Rejestracja `R21_SERIES17.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Etapy: " + ", ".join(f"{k} {v['finished_utc']}" for k, v in st.items()) + ".\n",
         f"**Decyzja główna (R21 §5, profil H): {vms['decision']['H17']['decision']}.** Uzupełniająca (profil W17): "
         f"**{vms['decision']['W17']['decision']}**. Seria 16 nie zawiera próby odczytu.\n",
         "## 1. Turniej\n",
         f"Konfiguracji: {chk['n_configs']} w 11 rodzinach; próbek replik: {reps['n_samples']}; jednostek VMS TRAIN: "
         f"{chk['n_units']}; ciągów Σ: {chk['n_sigma']}; celów C1: {tg['n_C1']}, C2: {tg['n_C2']}.\n",
         md_table(["rodzina", "opis", "konfiguracji"],
                  [[f, M.FAMILY_NAMES[f], chk["per_family"][f]] for f in M.FAMILIES]) + "\n"]
    for prof in ("H17", "W17"):
        c = cal[prof]
        s.append(f"## 2{'a' if prof == 'H17' else 'b'}. Kalibracja — {PROF_NAME[prof]}\n")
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
    for prof in ("H17", "W17"):
        r = vms["results"]["ZL3b"][prof]
        s.append(f"## 3{'a' if prof == 'H17' else 'b'}. VMS (ZL3b) — {PROF_NAME[prof]}\n")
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
                        it[p]["winner"] or "brak"] for p in ("H17", "W17")]) + "\n")
    vf = vms["features"]["ZL3b"]["test"]
    s.append("## 5. Cechy VMS TEST (ZL3b, podział po bifoliach)\n")
    s.append(md_table(["cecha"] + list(vf), [["wartość"] + [f3(v, 4) for v in vf.values()]]) + "\n")
    s.append("\n## 6. Przewidywania R21 §6\n\n" + md_table(["nr", "przewidywanie", "wynik", "ocena"],
                                                        predictions(cal, vms)) + "\n")
    (OUT / "SUMMARY_S17.md").write_text("\n".join(s), encoding="utf-8")
    dec = {"decision_H17": vms["decision"]["H17"], "decision_W17": vms["decision"]["W17"], "rule": "R21 §5",
           "calibration_passes": {p: cal[p]["passes"] for p in ("H17", "W17")}, "project_conclusion": 2}
    (OUT / "decisions.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
