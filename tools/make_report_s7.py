"""Generate results/series7/SUMMARY_S7.md from the series-7 JSON files (registration R11, R10_AI_DECIPHERMENT.md).

    python -m tools.make_report_s7

Requires structure.json, calibration.json, solve_vms.json, ppc.json, decisions.json, exploratory_d6b.json and
illustrations/results.json (fail-fast if any is missing).
"""
from __future__ import annotations

import datetime as dt
import json
import sys

import numpy as np

from analysis.run_all import git

from analysis.paths import RESULTS
from tools.make_report_s2 import ci, f

S7 = RESULTS / "series7"
LANG_PL = {"LAT": "łacina", "ITA": "włoski", "DEU": "niemiecki", "HEB": "hebrajski", "ARA": "arabski"}
DELTA_PL = {"class": "Δ_class (M0 − B1: klasy)", "pos": "Δ_pos (B0 − B1: pozycja w wierszu)",
            "dep": "Δ_dep (B1ind − B1: zależność sąsiednia)", "sec": "Δ_sec (B1 − B2s: sekcja)",
            "hand": "Δ_hand (B1 − B2h: ręka)"}


def stage_line(name: str, v: dict) -> str:
    if v.get("head_at_start"):
        return f"{name} {v['runtime_s']} s (HEAD na starcie `{v['head_at_start'][:7]}`)"
    # older manifest entries recorded only the HEAD at the end of the stage (implementation note E2)
    end = dt.datetime.fromisoformat(v["finished_utc"])
    start = end - dt.timedelta(seconds=float(v["runtime_s"]))
    during = git("log", f"--since={start.isoformat()}", f"--until={end.isoformat()}", "--format=%h")
    if not during:
        return f"{name} {v['runtime_s']} s (HEAD `{v['head'][:7]}`, bez commitów w trakcie)"
    first = git("log", f"--until={start.isoformat()}", "-1", "--format=%h")
    return (f"{name} {v['runtime_s']} s (HEAD na końcu `{v['head'][:7]}`, na starcie `{first}`; "
            f"commity w trakcie: {', '.join(during.split())} — zob. E2)")


def cfg(key: str) -> str:
    """'D1/2|LAT' -> 'D1/2·LAT', 'D0|None' -> 'D0'."""
    fam, _, lang = key.partition("|")
    return fam if lang in ("None", "") else f"{fam}·{lang}"


def load(rel: str):
    p = S7 / rel
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def part_c(cal: dict, sol: dict) -> list[str]:
    ev = cal["evaluation"]["per_variant_language"]
    L = ["## C. Solver podstawieniowy — kalibracja (przed VMS)", "",
         "acc_TEST = odzysk liter na TEST kluczem z TRAIN (5 ziaren, mediana [min; max]); (a) odzysk ≥ progu w ≥ 4/5 "
         "ziaren; (b) min G prawdziwych > max G zerowych (BANANA-V, NAI-R, NAI-L); τ = środek; (c) G na Naibbe (K4) < τ.",
         "", "| wariant | język | acc_TEST mediana [min; max] | (a) | min G prawdziwe | max G zerowe | (b) | τ | "
         "G na K4 (maks.) | (c) | **zalicza** | stosowany do VMS |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, v in ev.items():
        acc = v["acc_test"]
        k4 = f(max(v["K4_G"]), 3) if v["K4_G"] else "—"
        L.append(f"| {v['variant']} | {LANG_PL[v['lang']]} | {f(float(np.median(acc)), 4)} [{f(min(acc), 4)}; "
                 f"{f(max(acc), 4)}] | {f(v['a_recovery'])} | {f(v['min_G_true'], 3)} | {f(v['max_G_null'], 3)} | "
                 f"{f(v['b_separation'])} | {f(v['tau'], 3)} | {k4} | {f(v['c_no_naibbe_fp'])} | "
                 f"**{f(v['passes'])}** | {f(v['applied_to_vms'])} |")
    L += ["", "Przebiegi zerowe — G_TEST (5 ziaren, maksimum) według wariantu i języka:", "",
          "| wariant | język | BANANA-V | NAI-R | NAI-L |", "|---|---|---|---|---|"]
    for key, v in ev.items():
        L.append(f"| {v['variant']} | {LANG_PL[v['lang']]} | " + " | ".join(f(max(v["null_G"][n]), 3)
                                                                      for n in ("BANANA-V", "NAI-R", "NAI-L")) + " |")
    disc = cal["evaluation"]["family_discrimination"]
    L += ["", "Dyskryminacja rodzin (opisowo): mediana acc_TEST wariantu na szyfrze (liczba ziaren z sukcesem / 5). "
          "K4 (Naibbe) nie ma acc_TEST — szyfr słowo → 1–2 litery nie ma klucza na poziomie znaków; jego G jest w tabeli "
          "kalibracji (kolumna „G na K4”).", "",
          "| język | szyfr | V1 | V2 | V3 |", "|---|---|---|---|---|"]
    for lang in LANG_PL:
        for fam in ("K1", "K2", "K3"):
            row = [f"{f(disc[f'{v}|{fam}|{lang}']['acc_median'], 3)} ({disc[f'{v}|{fam}|{lang}']['n_success']}/5)"
                   for v in ("V1", "V2", "V3")]
            L.append(f"| {LANG_PL[lang]} | {fam} | " + " | ".join(row) + " |")
    L += ["", "## C. Zastosowanie do VMS (tylko pary, które zaliczyły kalibrację)", ""]
    if not sol.get("candidates"):
        L.append(f"Brak zastosowań: {sol.get('note', 'żadna para nie zaliczyła kalibracji')}.")
        return L
    L += ["| wariant | język | jednostki | τ | G_TEST ZL3b (5 ziaren) | G_TEST IT2a | C1 | zgodność kluczy (ziarna) | C2 | "
          "zgodność ZL3b–IT2a | C3 | C4 | C5 | C6 | **wszystkie** |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, c in sol["candidates"].items():
        c5 = "—" if c["C5"] is None else f(c["C5"]["passes"])
        c6 = "—" if c["C6"] is None else f"{c['C6']['n_reproduced']}/16"
        L.append(f"| {c['variant']} | {LANG_PL[c['lang']]} | {c['units']} | {f(c['tau'], 3)} | "
                 f"{', '.join(f(g, 3) for g in c['G_test_ZL3b'])} | {', '.join(f(g, 3) for g in c['G_test_IT2a'])} | "
                 f"{f(c['C1'])} | {f(c['key_agreement_seeds'], 3)} | {f(c['C2'])} | {f(c['key_agreement_ZL3b_IT2a'], 3)} | "
                 f"{f(c['C3'])} | {f(c['C4'])} | {c5} | {c6} | **{f(c['all_C1_C6'])}** |")
    return L


B_ORDER = ("VMS-ZL3b", "VMS-IT2a", "LAT-R", "LAT-P", "ITA-V", "NAI-R", "NAI-L", "BANANA-V", "MONO-LAT")


def cell(x: str) -> str:
    """Pipes inside table cells break Markdown tables."""
    return x.replace("|", "·")


def part_b(st: dict) -> list[str]:
    cor = {k: st["corpora"][k] for k in B_ORDER}
    dec = st["decision"]
    L = ["## B. Model struktury (HMM klas słów) — TEST", "",
         "bit/token na TEST; Δ dodatnie = poprawa; przedział: bootstrap 1000 (strony; akapity dla korpusów jednodokumentowych, D1).",
         "", "| korpus | jednostka | tokeny TRAIN / TEST | K | M0 | B0 | B1 | B1ind | B2s | B2h |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in cor.items():
        b = r["bits"]
        L.append(f"| {name} | {r['unit']} | {r['n_train']} / {r['n_test']} | {r['K']} | " +
                 " | ".join(f(b[v], 4) for v in ("M0", "B0", "B1", "B1ind", "B2s", "B2h")) + " |")
    L += ["", "| korpus | " + " | ".join(DELTA_PL[k].split(" (")[0] for k in DELTA_PL) + " |",
          "|---|" + "---|" * len(DELTA_PL)]
    for name, r in cor.items():
        cells = []
        for k in DELTA_PL:
            d = r["deltas"][k]
            cells.append(f"{f(d['delta'], 4)} {ci(d['ci'])}")
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    L += ["", "### Decyzje B (R11 §B.4)", "", "| efekt | p_Holm ZL3b | dolna gr. > 0 ZL3b | dolna gr. > 0 IT2a | kontrola | "
          "trafienia / 10 | kontrola zal. | **wykryty** |", "|---|---|---|---|---|---|---|---|"]
    for k, v in dec["deltas"].items():
        L.append(f"| {DELTA_PL[k]} | {f(v['ZL3b_p_holm'], 4)} | {f(v['ZL3b_lower_gt0'])} | {f(v['IT2a_lower_gt0'])} | "
                 f"{v['control']} | {v['control_hits']} | {f(v['control_passes'])} | **{f(v['detected'])}** |")
    a, ab = dec["ARI"], dec["ARI_banana"]
    L += ["", f"Stabilność klas: ARI_seed = {f(a['seed'], 3)} (BANANA-V {f(ab['ARI_seed_median'], 3)}), "
              f"ARI_half = {f(a['half'], 3)} (BANANA-V {f(ab['ARI_half'], 3)}), ARI_translit ZL3b–IT2a = "
              f"{f(a['translit'], 3)} na {dec['ARI_translit_n_types']} typach (dwie BANANA-V: {f(ab['ARI_translit'], 3)}). "
              f"**Klasy stabilne: {f(dec['classes_stable'])}; role pozycyjne wolno opisać: "
              f"{f(dec['positional_roles_reportable'])}.**", "",
          f"Test niezmienniczości (MONO-LAT vs LAT-R, maks. |różnica| bit/token): "
          f"{f(max(dec['invariance_MONO_LAT']['abs_diff_bits'].values()), 3)} → "
          f"{'zaliczony' if dec['invariance_MONO_LAT']['passes'] else '**NIEZALICZONY (błąd implementacji)**'}.", "",
          "Ta sama zależność (dolna granica > 0) w kontrolach:", "", "| kontrola | " +
          " | ".join(DELTA_PL[k].split(" (")[0] for k in DELTA_PL) + " |", "|---|" + "---|" * len(DELTA_PL)]
    for name, v in dec["same_dependency_in_controls"].items():
        L.append(f"| {name} | " + " | ".join(f(v[k]) for k in DELTA_PL) + " |")
    zl = cor["VMS-ZL3b"]
    if dec["positional_roles_reportable"] and "class_description" in zl:
        L += ["", "Opis klas B1 (VMS ZL3b, bez etykiet semantycznych): wzbogacenie pozycji P/F/M/L i najczęstsze typy.", "",
              "| klasa | masa | P | F | M | L | najczęstsze typy |", "|---|---|---|---|---|---|---|"]
        for c in zl["class_description"]:
            e = c["position_enrichment"]
            L.append(f"| {c['class']} | {f(c['mass'], 0)} | {f(e['P'], 2)} | {f(e['F'], 2)} | {f(e['M'], 2)} | "
                     f"{f(e['L'], 2)} | {', '.join(t for t, _ in c['top_types'][:6])} |")
    else:
        L += ["", "Opis klas nie jest raportowany jako „role pozycyjne”, bo nie spełniono warunków B.4."]
    return L


def part_d(pp: dict) -> list[str]:
    from methods.ppc import FEATURE_NAMES, FEATURES
    L = ["## D. Kontrole predykcyjne rodzin mechanizmów (VMS ZL3b TEST)", "",
         f"Parametr S (typy glifów EVA ≥ 0,1% w VMS TRAIN) = {pp['S_symbols']} (D3/D4/D7 wg odchylenia D2); D6 "
         f"dopasowany na TRAIN: p₀ = {f(pp['d6_fit']['p0'], 2)}, g_line = {f(pp['d6_fit']['g_line'], 2)}.", ""]
    if pp["skipped"]:
        L += ["Pominięte konfiguracje: " + "; ".join(f"{k}: {v}" for k, v in pp["skipped"].items()), ""]
    keys = list(pp["per_config"])
    L += ["| cecha | VMS ZL3b TEST | VMS IT2a TEST |", "|---|---|---|"]
    for ft in FEATURES:
        L.append(f"| {ft} {FEATURE_NAMES[ft]} | {f(pp['vms_features']['ZL3b'][ft], 4)} | "
                 f"{f(pp['vms_features']['IT2a'][ft], 4)} |")
    L += ["", "Odtworzenie cech (✔ = wartość VMS ZL3b w przedziale 2,5–97,5% z 40 replikacji):", "",
          "| konfiguracja | " + " | ".join(FEATURES) + " | razem |", "|---|" + "---|" * (len(FEATURES) + 1)]
    for k in keys:
        fx = pp["per_config"][k]["features"]
        L.append(f"| {cfg(k)} | " + " | ".join("✔" if fx[ft]["reproduced"] else "✘" for ft in FEATURES) +
                 f" | {pp['per_config'][k]['n_reproduced']} |")
    best_keys = [f"{fam}|{pp['best_lang'][fam]}" for fam in pp["scores"]]
    L += ["", "Przedziały replikacji [2,5%; 97,5%] dla najlepszej konfiguracji każdej rodziny:", "",
          "| cecha | VMS | " + " | ".join(cfg(k) for k in best_keys) + " |", "|---|---|" + "---|" * len(best_keys)]
    for ft in FEATURES:
        row = [ft, f(pp["vms_features"]["ZL3b"][ft], 3)]
        for k in best_keys:
            x = pp["per_config"][k]["features"][ft]
            row.append(f"[{f(x['q025'], 3)}; {f(x['q975'], 3)}]")
        L.append("| " + " | ".join(row) + " |")
    d = pp["decision"]
    L += ["", "| rodzina | wynik S (najlepszy język) | złożoność c |", "|---|---|---|"]
    for fam, s in sorted(pp["scores"].items(), key=lambda kv: -kv[1]):
        L.append(f"| {fam} | {s} ({pp['best_lang'][fam] or '—'}) | {pp['complexity'][fam]} |")
    L += ["", f"**Rozstrzygnięcie D: {d['verdict']}**" + (f" — zwycięzca {d['winner']}" if d["winner"] else
                                                          f" ({d['reason']}; remis: {', '.join(d['tie_set'])}; "
                                                          f"najprostsza w remisie: {d['simplest_in_tie']})") + "."]
    return L


def part_es7(x: dict, d6: dict) -> list[str]:
    d = x["decision_if_D6_replaced_by_D6b"]
    rep = [k for k, v in x["features"].items() if v["reproduced"]]
    ch = next(r for r in d6["grid"] if r["p0"] == d6["chosen"]["p0"] and r["g_line"] == d6["chosen"]["g_line"])
    return ["## ES7-1 (post hoc, poza rejestracją): self-citation z kontrolą długości (D6b)", "",
            f"Zarejestrowany D6 dryfuje (średnia długość tokenu {f(ch['detail']['F1']['mean'], 2)} glifu w replikacjach "
            f"wielkości TRAIN wobec {f(ch['detail']['F1']['vms_train'], 2)} w VMS TRAIN). D6b dodaje regułę "
            f"skracania do L95 = {x['L95']} glifów; dopasowanie na TRAIN: p₀ = {f(x['chosen']['p0'], 2)}, "
            f"g_line = {f(x['chosen']['g_line'], 2)}. Odtworzone cechy VMS ZL3b TEST: **{x['n_reproduced']}/16** "
            f"({', '.join(rep) or 'żadna'}). Rozstrzygnięcie D, gdyby D6b zastąpił D6 (tylko informacyjnie): "
            f"{d['verdict']}" + (f", zwycięzca {d['winner']}" if d["winner"] else f" ({d['reason']})") + ". "
            "Zarejestrowane rozstrzygnięcie D się nie zmienia.", "",
            "| cecha | VMS | D6b [2,5%; 97,5%] | odtworzona |", "|---|---|---|---|"] + [
            f"| {k} | {f(v['vms'], 4)} | [{f(v['q025'], 3)}; {f(v['q975'], 3)}] | {f(v['reproduced'])} |"
            for k, v in x["features"].items()]


def part_e(ill: dict) -> list[str]:
    p = ill["primary_dino"]
    cnt = ill["counts"]
    L = ["## E. Ilustracje (moduł oddzielny; cechy DINOv2-small, rewizja " + ill["model"]["revision"][:10] + ")", "",
         f"Pule: VMS-H {cnt['VMS-H']} stron, VMS-OTHER {cnt['VMS-OTHER']}; poziom 1–2: " +
         ", ".join(f"{k} {v}" for k, v in cnt["level"].items()) + "; kalibracja: " +
         ", ".join(f"{k} {v}" for k, v in cnt["calibration"].items()) +
         f"; pełne liczności: " + ", ".join(f"{k} {v}" for k, v in cnt["full"].items()) +
         f"; odsetek obrazów z wycinkiem rośliny {f(cnt['cropped_share'], 2)}.", "",
         "| kalibracja | zapytania | recall@10 | średnia zerowa | p | wykonalna | **zaliczona** | pary dodatnie (prawie duplikaty) |",
         "|---|---|---|---|---|---|---|---|"]
    for k, c in p["calibration"].items():
        L.append(f"| {k} | {c['n_queries']} | {f(c.get('recall_at_10'), 3)} | {f(c.get('null_recall_mean'), 3)} | "
                 f"{f(c.get('p'), 4)} | {f(c['feasible'])} | **{f(c['passes'])}** | {c.get('n_positive_pairs', '—')} "
                 f"({c.get('n_near_duplicate_positive_pairs', '—')}) |")
    l1 = p["level1"]
    L += ["", f"**Poziom 1 (układ/styl):** najbliższa pula {l1['top_pool']}, średni margines {f(l1['top_margin'], 4)}, "
              f"p = {f(l1['p'], 4)} (statystyka zarejestrowana pierwotnie: p = {f(l1['p_registered_share_statistic'], 4)}); "
              f"przydział stron VMS-H: " + ", ".join(f"{k} {f(v, 2)}" for k, v in l1["assignment_share"].items()) +
              f"; kontrola dodatnia (MOD-BOT → MOD-BOT) {f(l1['positive_control_share_MOD_BOT'], 2)}; kontrola układu "
              f"(strony VMS spoza H): " + ", ".join(f"{k} {f(v, 2)}" for k, v in l1["layout_control_assignment"].items()) +
              f". Twierdzenie poziomu 1 dozwolone: **{f(l1['claim_allowed'])}**.", "",
          f"**Poziom 2 (konkretna roślina):** {p['level2']['status']}" +
          (f"; mediana różnicy ref − losowe rośliny {f(p['level2']['median_diff_ref_minus_random_plants'], 4)}, "
           f"p Wilcoxona {f(p['level2']['wilcoxon_p'], 4)}, metoda wiarygodna dla VMS: "
           f"{f(p['level2']['method_reliable_for_vms'])}, kandydatów: {len(p['level2']['candidates'])}"
           if p["level2"].get("status") == "wykonany" else "") + ".", "",
          f"**Poziom 3 (gatunek):** {p['level3']['status']}.", ""]
    a = ill["auxiliary_classical"]
    L += [f"Cechy pomocnicze (HSV + HOG): E-CAL-1 zaliczona {f(a['calibration']['E-CAL-1']['passes'])}, E-CAL-2 "
          f"{f(a['calibration']['E-CAL-2']['passes'])}; poziom 1: {a['level1']['top_pool']}, p = {f(a['level1']['p'], 4)}."]
    return L


def claims(st, cal, sol, pp, ill, dec) -> list[str]:
    ev = cal["evaluation"]["per_variant_language"]
    any_cal = [k for k, v in ev.items() if v["passes"]]
    cands = sol.get("candidates", {})
    t1 = [k for k, v in cands.items() if v.get("all_C1_C6")]
    bd = st["decision"]
    det = {k: v["detected"] for k, v in bd["deltas"].items()}
    same = bd["same_dependency_in_controls"]
    spec = {k: det[k] and not any(same[c][k] for c in ("NAI-R", "NAI-L", "LAT-R", "LAT-P", "ITA-V", "BANANA-V"))
            for k in det}
    p = ill["primary_dino"]
    rows = [
        ("T1", "VMS jest podstawieniem języka ℓ (kandydacka hipoteza odszyfrowania)", "kalibracja (a)–(c) + C1–C7",
         f"pary po kalibracji: {len([k for k, v in ev.items() if v['applied_to_vms']])}; trójki z C1: "
         f"{sum(1 for v in cands.values() if v['C1'])}; ze wszystkimi C1–C6: {len(t1)}",
         "spełnione" if t1 else "niespełnione"),
        ("T2", "Solver jest wiarygodny na szyfrach tej długości", "kalibracja (a)–(c)",
         f"zaliczone pary (wariant|język): {', '.join(any_cal) or 'brak'}", "spełnione dla wymienionych par" if any_cal
         else "niespełnione"),
        ("T3", "Klasy słów o stabilnych rolach pozycyjnych", "klasy stabilne + Δ_class, Δ_pos wykryte",
         f"stabilne: {f(bd['classes_stable'])}; Δ_class: {f(det['class'])}; Δ_pos: {f(det['pos'])}",
         "spełnione" if bd["positional_roles_reportable"] else "niespełnione"),
        ("T4", "Zależność sąsiednia w wierszu ponad pozycją", "Δ_dep wykryte + NULL-SHUF-10",
         f"Δ_dep: {f(det['dep'])}", "spełnione" if det["dep"] else "niespełnione"),
        ("T5", "Sekcja / ręka zmienia przejścia klas", "Δ_sec / Δ_hand wykryte + LABEL-PERM-10",
         f"Δ_sec: {f(det['sec'])}; Δ_hand: {f(det['hand'])}",
         "spełnione" if det["sec"] or det["hand"] else "niespełnione"),
        ("T6", "Zależności T3–T5 specyficzne dla VMS", "dolne granice w kontrolach ≤ 0",
         "; ".join(f"{k}: {('tak' if spec[k] else 'nie') if det[k] else 'n/d (niewykryte w VMS)'}" for k in spec), "częściowo" if any(spec.values()) and not
         all(spec[k] for k in det if det[k]) else ("spełnione" if any(spec.values()) else "niespełnione")),
        ("T7", "Mechanizm X najlepiej wyjaśnia VMS", "reguła D.4", f"{pp['decision']['verdict']}; najlepszy wynik "
         f"{pp['decision']['best_score']}/16", "spełnione" if pp["decision"]["winner"] else "nierozstrzygnięte"),
        ("T8", "Strony zielnikowe VMS przypominają układem/stylem pulę X", "poziom 1: p < 0,01 + kontrola dodatnia",
         f"pula {p['level1']['top_pool']}, p = {f(p['level1']['p'], 4)}, kontrola dodatnia "
         f"{f(p['level1']['positive_control_share_MOD_BOT'], 2)}", "spełnione" if p["level1"]["claim_allowed"]
         else "niespełnione"),
        ("T9", "Roślina z f. N przypomina konkretną ilustrację Y", "kalibracja + kontrola MOD-BOT + progi",
         p["level2"]["status"] + (f"; kandydatów {len(p['level2']['candidates'])}" if p["level2"].get("status") ==
                                  "wykonany" else ""),
         "spełnione (tylko jako kandydaci)" if p["level2"].get("candidates") else "niespełnione"),
        ("T10", "Roślina z f. N to gatunek Z", "poziom 3 — poza zakresem", "niewykonywane", "niedopuszczalne"),
    ]
    L = ["## Tabela: twierdzenie → wymagany dowód → uzyskany dowód → werdykt", "",
         "| # | twierdzenie | wymagany dowód | uzyskany dowód | werdykt |", "|---|---|---|---|---|"]
    for r in rows:
        L.append("| " + " | ".join(cell(x) for x in r) + " |")
    return L


def main() -> None:
    st, cal, sol = load("structure.json"), load("calibration.json"), load("solve_vms.json")
    pp, dec, man = load("ppc.json"), load("decisions.json"), load("manifest.json")
    ill = load("illustrations/results.json")
    es7 = load("exploratory_d6b.json")
    d6 = load("d6_fit.json")
    L = ["# SUMMARY_S7 — seria 7 (rejestracja R11, `R10_AI_DECIPHERMENT.md`): metody AI i kryptoanalizy "
         "(wygenerowane przez `tools/make_report_s7.py`)", "",
         f"Rejestracja `{man['registration_commit'][:7]}` → kod `{man['code_commit'][:7]}`. Etapy (ostatnie "
         "uruchomienie): " + "; ".join(stage_line(k, v) for k, v in man["stages"].items()) +
         (". Wcześniejsze uruchomienia: " + "; ".join(stage_line(h["stage"], h) for h in man["history"])
          if man.get("history") else "") +
         f". Ilustracje (ostatnie przeliczenie statystyk): HEAD `{ill['git_head_at_run'][:7]}`, {ill['runtime_s']} s; "
         "wektory cech z `illustrations/features.npz`, policzone w pełnym przebiegu po naprawie błędu E1 (log "
         "`log_illustrations.txt`).", "",
         f"## Wniosek końcowy (R11 §8): **{dec['conclusion_number']} — „{dec['conclusion']}”**", "",
         f"Pary (wariant|język) zastosowane do VMS po kalibracji: {', '.join(dec['applied_pairs']) or 'brak'}; "
         f"trójki spełniające wszystkie C1–C6: {', '.join(dec['candidates_all_criteria']) or 'brak'}.", ""]
    L += claims(st, cal, sol, pp, ill, dec) + [""]
    L += part_c(cal, sol) + [""] + part_b(st) + [""] + part_d(pp) + [""] + part_es7(es7, d6) + [""] + part_e(ill)
    (S7 / "SUMMARY_S7.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {S7 / 'SUMMARY_S7.md'}")


if __name__ == "__main__":
    sys.exit(main())
