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
           "HU": "HU (odłożone: komentarze łacińskie, kopie XV w.)", "IM": "IM (odłożone włoskie)", "PAR": "Paradiso (TEST R12)",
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


def section_b(_: dict) -> list[str]:
    cal = load("p1_calibration.json")
    ev = cal["evaluation"]
    det = ev["detections"]
    langs = ("LAT", "ITA", "DEU", "HEB", "ARA")
    L = ["## B. Plan 1 — szyfr polialfabetyczny (okresowość IC kolumn)", "",
         "### Kalibracja (20 replik na szyfr i język; wykrycie = p < 0,01, 200 replik zerowych)", "",
         "Liczba wykryć / 20. Wymagane: wariant C — C-VIG-{3, 7, 13, 26} ≥ 18/20 w każdym języku; wariant W — C-ALB-W "
         "≥ 18/20 w każdym języku; C-MONO ≤ 1/20; 0 wykryć na przebiegach zerowych stałych. C-ALB-n, C-ALB-IRR i C-VIG-p-X "
         "— zasięg mocy (ślepe plamki), nie kryterium.", "",
         "| szyfr | wariant | " + " | ".join(langs) + " |", "|---|---|" + "---|" * len(langs)]
    for v in ("C", "W"):
        for c, per in det[v].items():
            L.append(f"| {c} | {v} | " + " | ".join(str(per.get(lg, "—")) for lg in langs) + " |")
    L += ["", "| para (wariant, jednostki) | moc | fałszywie dodatnie C-MONO | wykrycia na zerowych stałych | zalicza |",
          "|---|---|---|---|---|"]
    for k, pp in ev["per_pair"].items():
        L.append(f"| {k} | {f(pp['power_ok'])} | {f(pp['fp_ok'])} | {pp['fixed_null_detections']} | {f(pp['passes'])} |")
    L += ["", "p-wartości przebiegów zerowych stałych (wariant|jednostki):", "",
          "| tekst | " + " | ".join(ev["per_pair"]) + " |", "|---|" + "---|" * len(ev["per_pair"])]
    for t in next(iter(ev["per_pair"].values()))["fixed_null_p"]:
        L.append(f"| {t} | " + " | ".join(f(pp["fixed_null_p"][t], 5) for pp in ev["per_pair"].values()) + " |")
    fm = {}
    for r in cal["rows"]:
        if r["kind"] == "cipher" and r["cipher"] in ("C-MONO", "C-VIG-7", "C-ALB-W"):
            fm.setdefault(r["cipher"], {})[r["lang"]] = median(x["C"]["F"] for x in r["reps"])
    L += ["", "Znormalizowane IC F = IC·A (mediana 20 replik, wariant C nie wpływa na F): " + "; ".join(
        f"{c}: " + ", ".join(f"{lg} {f(v)}" for lg, v in per.items()) for c, per in fm.items()) + ".",
          "", f"Pary zaliczone: {', '.join('|'.join(x) for x in ev['passing_pairs']) or 'żadna'}.", ""]
    vm = load("p1_vms.json")
    e = vm["evaluation"]
    L += ["### VMS", ""]
    if not e["applied"]:
        L.append("Test nie zastosowany do VMS (żadna para nie zaliczyła kalibracji).")
    else:
        L += ["| para | p ZL3b | p Holm ZL3b | p IT2a | H-P dodatnia |", "|---|---|---|---|---|"]
        for k, pp in e["pairs"].items():
            L.append(f"| {k} | {f(pp['p_ZL3b'], 4)} | {f(pp['p_Holm_ZL3b'], 4)} | {f(pp['p_IT2a'], 4)} | {f(pp['positive'])} |")
        L += ["", f"**H-P dodatnia: {f(e['H-P_positive'])}.**"]
    L += ["", "Opis VMS TEST (bez p-wartości dla par niezaliczonych):", "",
          "| tekst | A | N | F | D (C) / p* | D (W) / p* | TTR | udział 20 typów | Kasiski max (p) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, d in vm["descriptive"].items():
        ks = d["kasiski"]
        L.append(f"| {k} | {d['A']} | {d['N']} | {f(d['F'])} | {f(d['D']['C'], 4)} / {d['p_at_max']['C']} | "
                 f"{f(d['D']['W'], 4)} / {d['p_at_max']['W']} | {f(d['type_token_ratio'])} | {f(d['top20_share'])} | "
                 f"{f(ks.get('K_max'))} ({ks.get('K_argmax', '—')}) |")
    return L + [""]


def section_c(_: dict) -> list[str]:
    tr = load("quire/train/summary.json")
    te = load("quire/test/summary.json")
    qs = te["split"]
    cmp_ = te["comparison"]
    L = ["## C. Plan 5 — podział po składkach", "",
         f"Składki TRAIN: {', '.join(qs['quires_train'])}; TEST: {', '.join(qs['quires_test'])}; udział tokenów TRAIN "
         f"{f(qs['train_share'])} (`data/split/quire_split.json`). Etap TRAIN: {', '.join(tr['split']['quires_train'])} "
         "(ten sam podział).", "",
         "| hipoteza | seria 1 (podział po foliach) | podział po składkach | replikacja | w centrum |", "|---|---|---|---|---|"]
    cat = lambda x: "nieobliczalna (R13 D3)" if x is None else "dodatnia" if x else "niedodatnia"  # noqa: E731
    for h, v in cmp_["per_hypothesis"].items():
        L.append(f"| {h} | {cat(v['series1_positive'])} | {cat(v['quire_positive'])} | "
                 f"{'—' if v['replicates'] is None else f(v['replicates'])} | {f(v['central'])} |")
    s1 = json.loads((RESULTS / "test" / "decisions.json").read_text(encoding="utf-8"))
    qd = load("quire/test/decisions.json")
    keys = {"H1a": ("E",), "H1b": ("E",), "H1c": ("E",), "H4": ("R", "R_ci"), "H12a": ("dLL", "dLL_ci"),
            "H12b": ("dLL", "dLL_ci"), "H11": ("accuracy", "random_mean")}

    def det(d, h):
        if d[h].get("not_computable"):
            return "nieobliczalna"
        dd = d[h]["detail"]
        vals = []
        for k in keys[h]:
            x = dd[k]
            vals.append(f"{k} = " + (f"[{f(x[0])}; {f(x[1])}]" if isinstance(x, list) else f(x)))
        return (", ".join(vals) + f"; p_Holm = {f(d[h]['p_holm'], 4)}; kryterium efektu {f(d[h]['effect_criterion'])}, "
                f"kontrola ujemna {f(d[h]['negative_control_ok'])}")
    L += ["", "Wielkości efektów hipotez w centrum (seria 1 → podział po składkach):", "",
          "| hipoteza | seria 1 | składki |", "|---|---|---|"]
    for h in keys:
        L.append(f"| {h} | {det(s1, h)} | {det(qd, h)} |")
    L += ["", f"Hipotezy w centrum: replikacja {cmp_['central_replicated']}/{cmp_['central_n']} porównywalnych"
          + (f"; nieobliczalne: {', '.join(cmp_['central_not_computable'])}" if cmp_["central_not_computable"] else "")
          + ".", "", "Nieobliczalne na tym podziale (R13 D3): " + (", ".join(
              f"{k} — {v}" for k, v in te.get("not_computable", {}).items()) or "brak") + ".", "",
          "H10 (prawa Stalneckera) — specyficzne dla VMS: " + "; ".join(
              f"{law}: seria 1 {f(v['series1'])}, składki {f(v['quire'])}" for law, v in cmp_["H10_specific_to_VMS"].items()) +
          ".", "", "H2 (efekt niewyjaśniony przez opublikowany Naibbe): " + "; ".join(
              f"{h}: seria 1 {f(v['series1'])}, składki {f(v['quire'])}" for h, v in cmp_["H2_unexplained_by_Naibbe"].items()) +
          ".", ""]
    return L


def section_d(u: dict) -> list[str]:
    g = u["gate"]
    L = ["## D. Plan 3 — inne jednostki niż glif EVA (etap 3a, bramka)", "",
         "Liczba morfów MDL (|U| + |P| + |S|) na TRAIN; bramka: VMS (ZL3b i IT2a) ≤ 1,2 × maksimum szyfrogramów.", "",
         "| inwentarz | " + " | ".join(next(iter(g["per_inventory"].values()))["cal"]) +
         " | max szyfrów | limit | VMS ZL3b | VMS IT2a | VMS / max | otwiera 3b |",
         "|---|" + "---|" * (len(next(iter(g["per_inventory"].values()))["cal"]) + 6)]
    for inv, v in g["per_inventory"].items():
        L.append(f"| {inv} | " + " | ".join(str(n) for n in v["cal"].values()) + f" | {v['cal_max']} | {f(v['limit'], 1)} | "
                 f"{v['vms']['VMS-ZL3b']} | {v['vms']['VMS-IT2a']} | "
                 f"{f(v['ratio_vms_to_cal_max']['VMS-ZL3b'])} / {f(v['ratio_vms_to_cal_max']['VMS-IT2a'])} | {f(v['opens'])} |")
    L += ["", "| tekst | inwentarz | tokeny | typy | jednostek | U | P | S | udział typów dzielonych |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in u["rows"]:
        lx = r["lexicon"]
        L.append(f"| {r['text']} | {r['inventory']} | {r['n_tokens']} | {r['n_types']} | {r['A_units']} | {lx['U']} | "
                 f"{lx['P']} | {lx['S']} | {f(r['split_share_types'])} |")
    L += ["", f"**Bramka otwarta dla: {', '.join(g['opened']) or 'żadnego inwentarza'}** — etap 3b "
          f"{'do uruchomienia' if g['opened'] else 'nieuruchamiany'}.", ""]
    return L


def section_e(d: dict) -> list[str]:
    L = ["## E. Decyzja serii 9 (reguła R13 §E)", "", f"**Wniosek {d['conclusion_number']}: „{d['conclusion']}”.**", "",
         d["reason"], "", "### Prognozy zapisane przed obliczeniem a wyniki", "",
         "| # | prognoza (R13) | wynik (z JSON) | werdykt |", "|---|---|---|---|"]
    for i, p in enumerate(d["predictions"], 1):
        L.append(f"| {i} | {p['prediction']} | {p['result']} | {p['verdict']} |")
    L += ["", "### Mapa warunków „Astra”", "", "| warunek | Enigma MVUEH | ADFGVX 1918 | VMS po serii 9 |", "|---|---|---|---|"]
    for r in d["astra_map"]:
        L.append(f"| {r['warunek']} | {r['Enigma MVUEH']} | {r['ADFGVX 1918']} | {r['VMS']} |")
    return L + [""]


SECTIONS = {"A": ("lm_audit.json", section_a), "B": ("p1_calibration.json", section_b),
            "C": ("quire/test/summary.json", section_c), "D": ("units_3a.json", section_d),
            "E": ("decisions.json", section_e)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", default=",".join(SECTIONS))
    a = ap.parse_args()
    keys = [k for k in a.sections.split(",") if k]
    L = ["# Seria 9 (rejestracja R13) — podsumowanie liczbowe", ""]
    if (S9 / "manifest.json").exists():
        man = load("manifest.json")
        cpu = {}
        for sub in sorted(p.name for p in (S9 / "cache").iterdir() if p.is_dir()):
            cpu[sub] = sum(json.loads(q.read_text(encoding="utf-8")).get("runtime_s", 0.0)
                           for q in (S9 / "cache" / sub).glob("*.json"))
        L += [f"Rejestracja `{man['registration_commit'][:7]}`, kod `{man['code_commit'][:7]}`. Ostatnie uruchomienie etapów "
              "(przebiegi już policzone są czytane z cache): " + ", ".join(
                  f"{k} {f(float(v['runtime_s']), 1)} s (HEAD `{v['head_at_start'][:7]}`)" for k, v in man["stages"].items())
              + ". Suma czasów przebiegów zapisanych w cache (pierwsze obliczenie, CPU): "
              + ", ".join(f"{k} {f(v, 0)} s" for k, v in cpu.items()) + ".", ""]
    if set(keys) != set(SECTIONS):
        L += [f"**Raport cząstkowy** (sekcje: {', '.join(keys)}); pozostałe etapy jeszcze nieobliczone.", ""]
    for k in keys:
        rel, fn = SECTIONS[k]
        L += fn(load(rel))
    (S9 / "SUMMARY_S9.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", S9 / "SUMMARY_S9.md")


if __name__ == "__main__":
    main()
