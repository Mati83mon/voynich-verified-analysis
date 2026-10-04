"""Generate results/series9/SUMMARY_S9.md from the series-9 JSON files (registration R13, R13_SERIES9.md).

    python -m tools.make_report_s9 [--sections A,B,C,D,E]

Default: every section (requires lm_audit.json, p1_calibration.json, p1_vms.json, quire/test/summary.json,
units_3a.json, decisions.json, manifest.json). With --sections only the listed sections are written (interim reports at
checkpoints); a listed section whose JSON is missing raises (fail-fast).
"""
from __future__ import annotations

import argparse
import json
from statistics import median

from analysis.paths import RESULTS
from tools.make_report_s2 import f

S9 = RESULTS / "series9"
MODEL_PL = {"LAT-P": "LAT-P (Pliniusz, seria 8)", "LAT-D": "LAT-D (łacina średniowieczna)",
            "LAT-DM": "LAT-DM (łacina medyczno-scholastyczna)", "ITA-V": "ITA-V (Dante, seria 8)",
            "ITA-D": "ITA-D (włoski średniowieczny)", "DEU-0": "DEU-0 (seria 8)", "DEU-0-15": "DEU-0-15 (XV w.)",
            "HEB-S8": "HEB (seria 8)", "ARA-S8": "ARA (seria 8)"}
TEXT_PL = {"GA": "GA (Gesta + Apicius, TEST R12)", "HM": "HM (odłożone: scholastyka/medycyna)",
           "HU": "HU (odłożone: łacina literacka XV w.)", "IM": "IM (odłożone włoskie)", "PAR": "Paradiso (TEST R12)",
           "DEU-T": "DEU TEST R12", "DM15": "DM15 (odłożone XV w.)", "HEB-T": "HEB TEST R12", "ARA-T": "ARA TEST R12"}


def load(rel: str):
    p = S9 / rel
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def fl(xs, d=3) -> str:
    return ", ".join(f(x, d) for x in xs)


# ------------------------------------------------------------------------------------------------------------------
def section_a(a: dict) -> list[str]:
    L = ["## A. Faza 0.5 — audyt domeny modeli języka", "",
         "### (m1)–(m2) Entropia krzyżowa H i G prawdy", "",
         "H = −log₂ P_LM / N [bit/symbol] na strumieniu G (kawałki 60 liter z separatorem); G prawdy = G niezaszyfrowanego "
         "tekstu (R12 §3.4). Litery = liczba liter tekstu.", "",
         "| model | litery modelu | tekst | litery tekstu | H | G prawdy |", "|---|---|---|---|---|---|"]
    for model, r in a["m1_m2"].items():
        if not r["built"]:
            L.append(f"| {MODEL_PL[model]} | — | — | — | nie zbudowany: {r['reason']} | — |")
            continue
        for t, v in r["texts"].items():
            if not v["computed"]:
                L.append(f"| {MODEL_PL[model]} | {r['train_letters']} | {TEXT_PL[t]} | — | nieliczone: {v['reason']} | — |")
                continue
            L.append(f"| {MODEL_PL[model]} | {r['train_letters']} | {TEXT_PL[t]} | {v['letters']} | "
                     f"{f(v['H_bits_per_symbol'])} | {f(v['G_truth'])} |")
    L += ["", "### (m3) Odzysk dekoderem VD (K4, K5 ziarno 1)", "",
          "CER_TEST ≤ 0,20 = odzysk (kryterium (a) R12). G_TEST — G odszyfrowania; G prawdy TEST — G niezaszyfrowanego TEST "
          "pod tym samym modelem.", "",
          "| szyfr | tekst | model | CER_TEST | odzysk | G_TEST | G prawdy TEST | tokeny TRAIN/TEST | morfy |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(a["m3"], key=lambda r: (r["job"][2], r["job"][1], r["job"][0])):
        k, t, m = r["job"]
        if not r["computed"]:
            L.append(f"| {k} | {TEXT_PL[t]} | {MODEL_PL[m]} | nieliczone: {r['reason']} | — | — | — | — | — |")
            continue
        L.append(f"| {k} | {TEXT_PL[t]} | {MODEL_PL[m]} | {f(r['CER_test'])} | {f(r['CER_test'] <= 0.20)} | "
                 f"{f(r['G_test'])} | {f(r['G_truth_test'])} | {r['n_train']}/{r['n_test']} | {r['n_units']} |")
    worst = {}
    for r in a["m3"]:
        if r["computed"] and r["text"] in ("GA", "HM", "HU"):
            worst.setdefault(r["model"], []).append(r)
    if worst:
        L += ["", "Najgorzej odzyskiwany tekst łaciński (średni CER z K4 i K5) przy każdym modelu: " + "; ".join(
            f"{m}: {max(('GA', 'HM', 'HU'), key=lambda t: sum(x['CER_test'] for x in rr if x['text'] == t))}"
            for m, rr in worst.items()) + "."]
    s8 = a["s8_lat_p"]
    L += ["", "### (m4) Pełna kalibracja R12 dla nowych modeli łaciny", "",
          f"Odniesienie — LAT-P (seria 8): τ = {f(s8['tau'])}, max G zerowych = {f(s8['max_G_null'])}, "
          f"min G udanych = {f(s8['min_G_true_success'])}.", "",
          "| model | rodzina | CER_TEST (ziarna 1–5) | udane | G_TEST (ziarna 1–5) |", "|---|---|---|---|---|"]
    for model, c in a["calibration"].items():
        for fam, v in c["families"].items():
            L.append(f"| {model} | {fam} | {fl(v['CER_test'])} | {v['n_success']}/5 | {fl(v['G_test'])} |")
    L += ["", "| model | (a) | min G udanych | max G zerowych | (b) | τ | zalicza | NAI-R / NAI-L (opisowo) |",
          "|---|---|---|---|---|---|---|---|"]
    for model, c in a["calibration"].items():
        pos = c["positive_descriptive_G"]
        L.append(f"| {model} | {f(c['a_recovery'])} | {f(c['min_G_true_success'])} | {f(c['max_G_null'])} | "
                 f"{f(c['b_separation'])} | {f(c['tau'])} | {f(c['passes'])} | {f(pos.get('NAI-R'))} / {f(pos.get('NAI-L'))} |")
    L += ["", "Przebiegi zerowe (G_TEST):", "", "| model | przebieg zerowy | G_TEST |", "|---|---|---|"]
    for model, c in a["calibration"].items():
        for k, g in sorted(c["null_G"].items(), key=lambda kv: -kv[1]):
            what, _, seed = k.rpartition("|")
            L.append(f"| {model} | {what.replace('|', ' ')} (ziarno {seed}) | {f(g)} |")
    L += ["", f"Maksimum G_TEST przebiegów zerowych wszystkich modeli łaciny (strażnik A.3): {f(a['all_lat_null_max'])}.",
          "", "### (m5) VMS z nowymi modelami łaciny", ""]
    any_applied = False
    for model, v in a["vms"].items():
        if not v["applied"]:
            L.append(f"- {model}: niezastosowany (kalibracja niezaliczona).")
            continue
        any_applied = True
        ev = v["evaluation"]
        agr = sum(ev["agreement_pairs"]) / len(ev["agreement_pairs"])
        L += [f"- **{model}:** G_TEST ZL3b = {fl(ev['G_test_ZL3b'])}; IT2a = {fl(ev['G_test_IT2a'])}; "
              f"V1 {f(ev['V1'])}, V2 {f(ev['V2'])} (zgodność {f(agr)}), V3 {f(ev['V3'])}, V4 {f(ev['V4'])}, "
              f"V5 {f(ev['V5'])}; strażnik: mediana ZL3b {f(v['guard']['median_G_vms_ZL3b'])} vs "
              f"{f(v['guard']['all_lat_null_max'])} → {f(v['guard']['ok'])}; H-K3: "
              f"{'nieliczony (V1–V5 lub strażnik niespełnione)' if v['H-K3'] is None else json.dumps(v['H-K3'])}; "
              f"kandydat: {f(v['candidate'])}."]
        morphs = [r["n_units"] for r in v["runs"]]
        L.append(f"  Morfy VMS (ZL3b, IT2a): {min(morphs)}–{max(morphs)}.")
    if not any_applied:
        L.append("Żaden nowy model łaciny nie trafił na VMS.")
    rt = [r["runtime_s"] for r in a["calibration_runs"] + a["m3"] if "runtime_s" in r]
    if rt:
        L += ["", f"Czas jednego przebiegu VD: mediana {f(median(rt), 0)} s (min {f(min(rt), 0)}, max {f(max(rt), 0)})."]
    return L + [""]


SECTIONS = {"A": ("lm_audit.json", section_a)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", default=",".join(SECTIONS))
    a = ap.parse_args()
    keys = [k for k in a.sections.split(",") if k]
    L = ["# Seria 9 (rejestracja R13) — podsumowanie liczbowe", ""]
    if set(keys) != set(SECTIONS):
        L += [f"**Raport cząstkowy** (sekcje: {', '.join(keys)}); pozostałe etapy jeszcze nieobliczone.", ""]
    for k in keys:
        rel, fn = SECTIONS[k]
        L += fn(load(rel))
    (S9 / "SUMMARY_S9.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", S9 / "SUMMARY_S9.md")


if __name__ == "__main__":
    main()
