"""Generate results/series10/SUMMARY_S10.md from the series-10 JSON files (registration R14, R14_SERIES10.md).

    python -m tools.make_report_s10

Requires calibration.json, vms.json, decisions.json and manifest.json (fail-fast if any is missing).
"""
from __future__ import annotations

import json
import re
from statistics import median

from analysis.paths import RESULTS
from methods.ppc import FEATURE_NAMES, FEATURES
from tools.make_report_s2 import f

S10 = RESULTS / "series10"
E_NAMES = {"E1": "liczba typów znaków EVA", "E2": "liczba morfów MDL", "E3": "entropia warunkowa znaku w słowie (= F4)",
           "E4": "nachylenie Zipfa (= F5)", "E5": "R² dopasowania Zipfa"}


def clean(line: str) -> str:
    """Configuration keys such as 'LAT|H21-…' contain '|', which breaks Markdown tables: '|' between two non-space
    characters (never a column separator here) becomes ' · '; 'D0|None' becomes 'D0'."""
    if re.fullmatch(r"\|[-|]+\|", line):
        return line
    return re.sub(r"(?<=\S)\|(?=\S)", " · ", line).replace(" · None", "")


def load(rel: str):
    p = S10 / rel
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def calibration(cal: dict) -> list[str]:
    L = ["## 1. Kalibracja procedury porównania (R14 §5, przed VMS)", "",
         "Pseudo-VMS = próbka długości VMS TEST z repliką 41 (poza 40 replikami porównania). Liczba cech F1–F16 w przedziale "
         "2,5–97,5% 40 replik.", "",
         "| pseudo-VMS | K1: prawdziwa konfiguracja | K2: najlepsza rodzina serii 7 (max) |", "|---|---|---|"]
    for k, v in cal["K1"]["scores"].items():
        k2 = cal["K2"]["scores"][k]
        best = max(k2, key=k2.get)
        L.append(f"| DIPL-15 {k} | {v}/16 | {k2[best]}/16 ({best}) |")
    L += ["", "| pseudo-VMS (generator serii 7) | K3: najlepsza konfiguracja DIPL-15 (max z 48) |", "|---|---|"]
    for k, v in cal["K3"]["scores"].items():
        best = max(v, key=v.get)
        L.append(f"| {k} | {v[best]}/16 ({best}) |")
    k4 = cal["K4"]["per_translit"]
    L += ["", f"K4 (cechy VMS TEST zgodne z serią 7 w tolerancji 10⁻¹², odchylenie D2; bitowo — osobno): " + ", ".join(
        f"{tr} {f(v['identical'])} (bitowo {f(v['bitwise_identical'])}; max |różnica| {f(v['max_abs_diff'])})"
        for tr, v in k4.items()) + ".", "",
          f"K1 ≥ 13/16 dla wszystkich: {f(cal['K1']['all_ge_13'])} (min {cal['K1']['min']}); K2 < 13: {f(cal['K2']['ok'])} "
          f"(max {cal['K2']['max']}); K3 < 13: {f(cal['K3']['ok'])} (max {cal['K3']['max']}); K4: {f(cal['K4']['ok'])}.", "",
          f"**Kalibracja zaliczona: {f(cal['passes'])}.** Replik: {cal['n_replicates']} ({cal['n_configs']} konfiguracji × 40).", ""]
    return L


def comparison(vm: dict) -> list[str]:
    if not vm["applied"]:
        return ["## 2. Porównanie z VMS", "", vm["reason"], ""]
    per = vm["per_config"]
    L = ["## 2. Porównanie z VMS TEST (R14 §4)", "",
         f"Rodziny odniesienia serii 7 (zamrożone; najlepszy język): " + ", ".join(
             f"{k} {v['n']}/16 ({v['lang'] or '—'})" for k, v in vm["reference_families_best"].items())
         + f"; najlepsza: {vm['best_reference']}/16.", "",
         "| konfiguracja | ZL3b | IT2a | wynik TRAIN (10 próbek) | E2 mediana replik | udział warstw (A/B/C/D/E/F, średnio) |",
         "|---|---|---|---|---|---|"]
    for key in sorted(per, key=lambda k: (-per[k]["ZL3b"]["n_reproduced"], k)):
        v = per[key]
        ls = v["layer_share_mean"]
        shares = "/".join(f(sum(ls.get(x, 0.0) for x in grp), 2) for grp in
                          (("A",), ("B",), ("C",), ("D", "D&", "Dq", "D9"), ("E",), ("F",)))
        L.append(f"| {key} | {v['ZL3b']['n_reproduced']} | {v['IT2a']['n_reproduced']} | {vm['train_score'][key]} | "
                 f"{f(v['E']['ZL3b']['per_feature']['E2']['median'], 0)} | {shares} |")
    sel = vm["selected_test_scores"]
    L += ["", "Wybór na TRAIN (§4.2): " + "; ".join(f"{lg}: {v['config']} → ZL3b {v['ZL3b']}/16, IT2a {v['IT2a']}/16"
                                                    for lg, v in sel.items())
          + f". Najlepsza z 48 na TEST (wynik optymistyczny): {vm['best_any']['config']} → ZL3b {vm['best_any']['ZL3b']}/16, "
            f"IT2a {vm['best_any']['IT2a']}/16.", "",
          "DIPL-15-R (kody E i F losowe): " + "; ".join(
              f"{k}: ZL3b {v['ZL3b']}/16, IT2a {v['IT2a']}/16" for k, v in vm["dipl15_R"].items()) + ".", "",
          f"**Bramka Fazy 2 (§4.3) otwarta: {f(vm['gate_open_any'])}**"
          + (f" ({', '.join(vm['gate_open_configs'])})" if vm["gate_open_configs"] else "") + ".", ""]
    vt = vm["vms_test"]
    for lg, v in sel.items():
        key = v["config"]
        L += [f"### Cechy — konfiguracja wybrana na TRAIN, {lg}: {key} (VMS ZL3b vs przedział 2,5–97,5% replik)", "",
              "| cecha | VMS ZL3b | q2,5 | mediana | q97,5 | odtworzona |", "|---|---|---|---|---|---|"]
        for ft in FEATURES:
            p = per[key]["ZL3b"]["per_feature"][ft]
            L.append(f"| {ft} {FEATURE_NAMES[ft]} | {f(p['value'])} | {f(p['q025'])} | {f(p['median'])} | {f(p['q975'])} | "
                     f"{f(p['reproduced'])} |")
        for ek in ("E1", "E2", "E3", "E4", "E5"):
            p = per[key]["E"]["ZL3b"]["per_feature"][ek]
            L.append(f"| {ek} {E_NAMES[ek]} (opisowo) | {f(p['value'])} | {f(p['q025'])} | {f(p['median'])} | "
                     f"{f(p['q975'])} | {f(p['reproduced'])} |")
        L.append("")
    counts = {ft: sum(per[k]["ZL3b"]["per_feature"][ft]["reproduced"] for k in per) for ft in FEATURES}
    L += ["Liczba konfiguracji (z 48), w których cecha jest odtworzona na ZL3b: "
          + ", ".join(f"{ft} {n}" for ft, n in counts.items()) + ".", "",
          "VMS TEST (opisowo): " + "; ".join(f"{tr}: " + ", ".join(f"{ek} {f(vt[tr]['E'][ek])}" for ek in vt[tr]["E"])
                                             for tr in vt) + ".", ""]
    return L


def decision(d: dict) -> list[str]:
    L = ["## 3. Decyzja (R14 §6)", "", f"**Wniosek {d['conclusion_number']}: „{d['conclusion']}”.**", "",
         f"Zastrzeżenie: {d['caveat']}. Faza 2 (kalibracja dekodera) zaplanowana: {f(d['phase2_planned'])} "
         f"(bramka otwarta: {f(d['gate_phase2_open'])}).", "", "### Prognozy zapisane przed obliczeniem a wyniki", "",
         "| # | prognoza (R14 §7) | wynik (z JSON) | werdykt |", "|---|---|---|---|"]
    for i, p in enumerate(d["predictions"], 1):
        L.append(f"| {i} | {p['prediction']} | {p['result']} | {p['verdict']} |")
    return L + [""]


def main() -> None:
    cal = load("calibration.json")
    vm = load("vms.json")
    d = load("decisions.json")
    man = load("manifest.json")
    rt = []
    for sub in ("test", "train", "pseudo"):
        p = S10 / "cache" / sub
        if p.exists():
            rt += [json.loads(q.read_text(encoding="utf-8")).get("runtime_s", 0.0) for q in p.glob("*.json")]
    L = ["# Seria 10 (rejestracja R14) — podsumowanie liczbowe", "",
         f"Rejestracja `{man['registration_commit'][:7]}`, kod `{man['code_commit'][:7]}`. Ostatnie uruchomienie etapów: "
         + ", ".join(f"{k} {f(float(v['runtime_s']), 1)} s (HEAD `{v['head_at_start'][:7]}`)" for k, v in man["stages"].items())
         + (f". Próbki w cache: {len(rt)}, czas jednej (generacja + cechy): mediana {f(median(rt), 1)} s" if rt else "") + ".", ""]
    L += calibration(cal) + comparison(vm) + decision(d)
    L = [clean(x) for x in L]
    (S10 / "SUMMARY_S10.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", S10 / "SUMMARY_S10.md")


if __name__ == "__main__":
    main()
