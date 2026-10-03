"""Generate results/series3/SUMMARY_S3.md from the series-3 JSON files (registration R7).

    python -m tools.make_report_s3
"""
from __future__ import annotations

import json
import sys

from analysis.paths import RESULTS
from tools.make_report_s2 import ci, f

S3 = RESULTS / "series3"
TESTS = ("P1-sel", "P2-sel", "P3-first", "P3-last", "P4", "P5a", "P5b")
P4B_MAIN = ("VMS", "LAT-DIPL", "ITA-DIPL", "IBR-DIPL", "FRA-DIPL", "DEU-DIPL", "ALL-DIPL", "MED-DIPL",
            "LAT-R", "NAI-R", "LAT-P", "ITA-V", "NAI-P", "NAI-V")


def load(stage: str, name: str):
    p = S3 / stage / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def _ctl(b: dict | None) -> str:
    if not b:
        return "—"
    return f"{b['n_p_below_0.05']}/{b['n_seeds']} ({'zal.' if b['passes'] else '**NIEZAL.**'})"


def _pos(x: bool) -> str:
    return "**TAK**" if x else "nie"


def reclass_table(title: str, d: dict) -> list[str]:
    L = [f"### {title}", "", "| test | decyzja pierwotna | kryterium efektu + Holm | NULL-SHUF-50 (p<0,05) | BANANA-50 (p<0,05) | "
         "**decyzja wg R7** | zmiana |", "|---|---|---|---|---|---|---|"]
    for t, v in d.items():
        eff = v.get("effect_criterion", v.get("effect_and_holm"))
        if "p_holm" in v:
            eff_s = f"{f(eff)} (p_Holm = {f(v['p_holm'], 4)})"
        else:
            eff_s = f(eff)
        L.append(f"| {t} | {_pos(v['original_positive'])} | {eff_s} | {_ctl(v['nullshuf50'])} | {_ctl(v.get('banana50'))} | "
                 f"{_pos(v['positive_R7'])} | {'**TAK**' if v['changed'] else '—'} |")
    return L + [""]


def p4b_row(name: str, r: dict) -> str:
    if not r["evaluated"]:
        return f"| {name} | — | — | — | — | — | — | {r['n_across']} | nieoceniany ({r['reason']}) |"
    return (f"| {name} | {f(r['adj_w'], 4)} {ci(r['adj_w_ci'])} | {f(r['adj_a'], 4)} {ci(r['adj_a_ci'])} | "
            f"**{f(r['delta'], 4)}** {ci(r['delta_ci'])} | {f(r['rho'], 3)} {ci(r['rho_ci'])} | {f(r['p_w'], 4)} | "
            f"{f(r['p_delta'], 4)} | {r['n_across']} | {'**RESET**' if r['reset'] else 'nie'} |")


def _pct(x: float) -> str:
    return f"{x * 100:+.1f}%".replace(".", ",").replace("-", "−")


def e8_section(p_te: dict) -> list[str]:
    s = load("exploratory", "E8_summary.json")
    strat = load("exploratory", "E8b_P4bS.json")
    imb = load("exploratory", "E8a_pair_count_imbalance.json")
    marg = load("exploratory", "E8e_marginal_permutation.json")
    ms = sorted(n for n, v in strat.items() if v.get("kind") == "ms")
    check = sorted(set(s["P4b_registered_ms_resets"]) | set(s["P4bS_ms_resets"]))
    q = s["imbalance_ms_quantiles_across_excess"]
    L = ["## 4. E8 — analiza eksploracyjna po TEST (nie zmienia żadnej decyzji)", "",
         "Kod E8a–E8d zacommitowany przed uruchomieniem (`47d9625`), E8e dopisany po przeczytaniu E8a/E8b i też "
         "zacommitowany przed uruchomieniem (`d0dbfc3`). Opis i reguła interpretacji: docstring "
         "`analysis/exploratory_s3.py`.", "",
         "### E8a — liczba użytecznych par: porządek obserwowany vs tasowanie w wierszu (filtr ≥ 2 glify)", "",
         "| jednostka | par przez granicę: obserwowane | średnio po tasowaniu | nadwyżka | nadwyżka par w wierszu |",
         "|---|---|---|---|---|"]
    for n in ["VMS", "LAT-DIPL", "ITA-DIPL", "IBR-DIPL", "FRA-DIPL", "DEU-DIPL", "ALL-DIPL", "MED-DIPL", "ITA-V",
              "LAT-R", "NAI-R"] + check:
        r = imb[n]
        L.append(f"| {n} | {r['n_across_obs']} | {f(r['n_across_shuf_mean'], 1)} | {_pct(r['across_excess'])} | "
                 f"{_pct(r['within_excess'])} |")
    L += ["", f"96 rękopisów: nadwyżka par przez granicę min {_pct(q[0])}, mediana {_pct(q[len(q) // 2])}, "
          f"max {_pct(q[-1])}; > 5% w {sum(1 for x in q if x > 0.05)} rękopisach.", "",
          "### E8b — P4b-S (tasowanie warstwowe: tokeny ≥ 2 glify tylko między miejscami ≥ 2 glify)", "",
          "| jednostka (TEST) | adj_w | adj_a | Δ | ρ | p_w | p_Δ | par przez granicę | reset |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n in list(P4B_MAIN) + check:
        L.append(p4b_row(n, strat[n]))
    L += ["", f"Rękopisy (96): zależność w wierszu (1) w {s['P4bS_ms_meeting_within']}, Δ > 0 z p < 0,01 w "
          f"{s['P4bS_ms_meeting_delta']}, **reset w {len(s['P4bS_ms_resets'])}** ({', '.join(s['P4bS_ms_resets']) or '—'}); "
          f"P4b (rejestrowany): {len(s['P4b_registered_ms_resets'])} ({', '.join(s['P4b_registered_ms_resets'])}).", "",
          "**Kalibracja (B = 100, 50 ziaren; V2 = przetasowane kopie, V3 = BANANA; dane syntetyczne te same co w "
          "rejestrowanych przebiegach):**", "",
          "| warunek | korpus | linia bazowa | p_Δ < 0,05 | p_Δ < 0,01 | reset | reguła R7.2 |", "|---|---|---|---|---|---|---|"]
    for key, v in s["validity"].items():
        if key.startswith("V1"):
            continue
        cond, corp, base = key.split("|")
        rule = v["passes_V2_rule"] if cond == "V2" else v["passes_V3_rule"]
        L.append(f"| {cond} | {corp} | {base} | {v['n_p_delta_below_0.05']}/{v['n_seeds']} | "
                 f"{v['n_p_delta_below_0.01']}/{v['n_seeds']} | {v['n_reset']} | "
                 f"{'zaliczony' if rule else '**niezaliczony**'} |")
    v1 = s["validity"]["V1_strat"]
    L += ["", f"V1 dla P4b-S: LAT-R reset = {f(v1['LAT-R'])}, NAI-R reset = {f(v1['NAI-R'])}.", "",
          "### E8c — p wysokiej rozdzielczości (B = 20 000) i korekta Holma między 96 rękopisami", ""]
    L += ["| jednostka | linia bazowa | Δ | p_w | p_Δ |", "|---|---|---|---|---|"]
    for k, v in sorted(s["high_resolution"].items()):
        n, base = k.split("|")
        L.append(f"| {n} | {base} | {f(v['delta'], 4)} | {f(v['p_w'], 5)} | {f(v['p_delta'], 5)} |")
    for base in ("line", "strat"):
        h = s[f"holm_{base}"]
        rows = "; ".join(f"{m}: p_max = {f(v['p_max'], 5)} ({v['p_source']}), p_Holm = {f(v['p_holm'], 4)}"
                         for m, v in h["per_reset_unit"].items())
        L += ["", f"- {'P4b' if base == 'line' else 'P4b-S'}: reset {len(h['resets'])}, po Holmie (α = 0,01, "
              f"{h['n_tested']} rękopisów): **{len(h['resets_after_holm'])}** "
              f"({', '.join(h['resets_after_holm']) or '—'}). {rows}."]
    L += ["", "### E8e — obciążenie adj_a: zależność wobec niezależności przy obserwowanych rozkładach brzegowych", "",
          "| jednostka | par przez granicę | MI_a plug-in | średnia MI_a po permutacji Y | adj′_a | p′_a | adj_w (P4b) | "
          "ρ* = adj′_a / adj_w | MI_a plug-in / adj_w | udział najczęstszego 1. glifu wiersza |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    mu = marg["units"]
    for n in ["VMS", "ITA-V", "LAT-DIPL", "DEU-DIPL", "LAT-R"] + check:
        r = mu[n]
        L.append(f"| {n} | {r['n_across']} | {f(r['MI_a'], 4)} | {f(r['perm_mean_a'], 4)} | {f(r['adj_a_marg'], 4)} | "
                 f"{f(r['p_a_marg'], 4)} | {f(r['adj_w_P4b'], 4)} | {f(r['rho_conservative_marg'], 3)} | "
                 f"{f(r['conservative_rho_plugin'], 3)} | {f(r['share_top_line_initial_glyph_across'], 3)} |")
    L += ["", f"Rękopisy ze spełnionym kryterium (1) P4b: {marg['ms_with_within_dependence_P4b']}; z ρ* < 0,5: "
          f"{len(marg['ms_rho_conservative_marg_below_0.5'])} ({', '.join(marg['ms_rho_conservative_marg_below_0.5']) or '—'}); "
          f"bez wykrywalnej zależności przez granicę (p′_a > 0,05): "
          f"{len(marg['ms_no_across_dependence_p_a_marg_above_0.05'])} "
          f"({', '.join(marg['ms_no_across_dependence_p_a_marg_above_0.05']) or '—'}).", "",
          "### E8d — czym są rękopisy z resetem", ""]
    for m, d in s["describe"].items():
        ini = ", ".join(f"`{t}` {f(sh * 100, 1)}%" for t, _, sh in d["top_line_initial"][:3])
        fin = ", ".join(f"`{t}` {f(sh * 100, 1)}%" for t, _, sh in d["top_line_final"][:3])
        L += [f"- **{m}** — {d['shelfmark']} ({d['lang']}, w. {d['century']}, {d['genre']}): {d['content']}. "
              f"TEST: {d['n_lines_test']} wierszy, {f(d['mean_tokens_per_line'], 1)} tokenu/wiersz; najczęstsze "
              f"pierwsze tokeny wiersza: {ini}; ostatnie: {fin}.",
              "  Przykładowe wiersze TEST: " + " / ".join(f"«{x}»" for x in d["sample_lines"])]
    return L + [""]


def main() -> None:
    dec = load("test", "decisions.json")
    p_te, p_tr = load("test", "P4b.json"), load("train", "P4b.json")
    val = load("test", "P4b_validity.json")
    nsr = load("test", "NULLSHUF50.json")
    man = load("test", "manifest.json")
    s2dec = json.loads((RESULTS / "series2" / "test" / "decisions.json").read_text(encoding="utf-8"))
    L = ["# SUMMARY_S3 — seria 3: kontrole wieloziarnowe i P4b (wygenerowane przez `tools/make_report_s3.py`)", "",
         f"Etap TEST: {man['finished_utc']}, commit `{man['git_head_at_run'][:7]}`, SHA-256 rejestracji "
         f"`{man['prereg_sha256'][:12]}…`, czas {man['runtime_s']} s; TRAIN: {man['train_manifest']['finished_utc']} "
         f"(`{man['train_manifest']['git_head_at_run'][:7]}`). Reguła R7.1: kontrola zaliczona, gdy ≤ 5 z 50 ziaren daje "
         "p < 0,05.", "", "## 1. Reklasyfikacja wg R7.1 (NULL-SHUF-50 + BANANA-50)", ""]
    L += reclass_table("Seria 1, VMS TEST", dec["series1_VMS"])
    L += reclass_table("Seria 2, VMS TEST", dec["series2_VMS"])
    L += reclass_table("Seria 2, LAT-DIPL TEST", dec["series2_LAT-DIPL"])
    L += ["### Jednostki odniesienia R5.4 o estymacie ≥ VMS (R7.1 d)", "",
          "| jednostka | test | NULL-SHUF-50 (p<0,05) | pozytywna wcześniej (1 ziarno) |", "|---|---|---|---|"]
    units2 = json.loads((RESULTS / "series2" / "test" / "units.json").read_text(encoding="utf-8"))
    for u, tests in nsr["scope_reference_units"].items():
        for t in tests:
            prev = units2[u]["tests"][t].get("positive_wo_banana")
            L.append(f"| {u} | {t} | {_ctl(nsr[u][t])} | {f(prev)} |")
    L += ["", "## 2. Reguła R5.4 po R7 (P4 zastąpione przez P4b)", ""]
    for ref in ("REF-LAT", "REF-ALL"):
        r = dec["R5.4_R7"][ref]
        old = s2dec[ref]
        L += [f"### {ref}", "", "| test | klasa seria 2 | **klasa po R7** | uwagi |", "|---|---|---|---|"]
        for t in TESTS:
            v = r["per_test"][t]
            note = ""
            if t == "P4":
                note = (f"P4b; VMS reset: {f(v['VMS_reset'])}; metoda ważna: {f(v['method_valid'])}; jednostki z resetem: "
                        f"{', '.join(v['reference_units_reset']) or '—'} (ocenianych: {v['reference_units_evaluated']})")
            elif v.get("units_at_least_as_strong_and_positive"):
                note = "≥ VMS i pozytywne: " + ", ".join(v["units_at_least_as_strong_and_positive"])
            L.append(f"| {t} | {old['per_test'][t]['class']} | **{v['class']}** | {note} |")
        L += ["", f"Werdykt seria 2: **{old['verdict']}** ({old['n_WYJĄTKOWY']}/{old['n_NIEWYJĄTKOWY']}/"
              f"{old['n_NIEROZSTRZYGNIĘTY']}) → po R7: **{r['verdict']}** ({r['n_WYJĄTKOWY']}/{r['n_NIEWYJĄTKOWY']}/"
              f"{r['n_NIEROZSTRZYGNIĘTY']}) [wyjątkowy/niewyjątkowy/nierozstrzygnięty].", ""]
    # P4b
    a = dec["P4b_answer"]
    L += ["## 3. P4b — zerowanie zależności na granicy wiersza (R7.2)", "",
          "adj_w / adj_a — zależność ostatni glif → pierwszy glif sąsiada ponad linię bazową z 400 tasowań w wierszach "
          "(bity); Δ = adj_w − adj_a; ρ = adj_a / adj_w; przedziały z 200 podpróbek połówkowych; pary tylko z tokenów "
          "≥ 2 glify.", "",
          "| jednostka (TEST) | adj_w | adj_a | Δ | ρ | p_w | p_Δ | par przez granicę | reset |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n in P4B_MAIN:
        L.append(p4b_row(n, p_te[f"{n}|2"]))
    L += ["", "TRAIN (w próbie, tylko raport):", "", "| jednostka (TRAIN) | adj_w | adj_a | Δ | ρ | p_w | p_Δ | par | reset |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n in P4B_MAIN:
        L.append(p4b_row(n, p_tr[f"{n}|2"]))
    L += ["", "**Warunki ważności metody:**", "",
          f"- V1 (wiersze cięte arbitralnie bez resetu): LAT-R reset = {f(val['V1']['LAT-R']['reset'])}, "
          f"NAI-R reset = {f(val['V1']['NAI-R']['reset'])} → {'spełniony' if val['V1']['passes'] else '**NIESPEŁNIONY**'}."]
    for n in ("VMS", "LAT-DIPL"):
        v2, v3 = val[f"V2_{n}"], val[f"V3_{n}"]
        L.append(f"- {n}: V2 (50 przetasowanych kopii) p_Δ < 0,05 w {v2['n_p_delta_below_0.05']}/{v2['n_seeds']}, "
                 f"reset w {v2['n_reset']}/{v2['n_seeds']} → {'spełniony' if v2['passes'] else '**NIESPEŁNIONY**'}; "
                 f"V3 (BANANA-50) p_Δ < 0,05 w {v3['n_p_delta_below_0.05']}/{v3['n_seeds']}, reset {v3['n_reset']} → "
                 f"{'spełniony' if v3['passes'] else '**NIESPEŁNIONY**'}.")
    L += ["", "**Odpowiedź na pytanie „0 z N rękopisów zeruje zależność jak VMS”:**", "",
          f"- kwalifikujących się rękopisów: {a['n_eligible']}, ocenianych (≥ 50 par przez granicę): {a['n_evaluated']}",
          f"- spełnia (1) zależność w wierszu: {a['n_meeting_within_dependence']}; spełnia (2) Δ > 0, p < 0,01: "
          f"{a['n_meeting_delta']}",
          f"- **spełnia kryterium reset: {a['n_reset']}** ({', '.join(a['reset_units']) or '—'}); po korekcie Holma między "
          f"rękopisami: {a['n_reset_after_holm']}",
          f"- VMS reset: {f(a['VMS_reset'])}; metoda ważna: {f(a['method_valid'])} → wniosek **{a['verdict_0_of_N']}**.", ""]
    ms = sorted(k[:-2] for k, v in p_te.items() if k.endswith("|2") and v.get("kind") == "ms")
    L += ["### P4b w pojedynczych rękopisach (TEST)", "",
          "| rękopis | adj_w | adj_a | Δ | ρ | p_w | p_Δ | par przez granicę | reset |", "|---|---|---|---|---|---|---|---|---|"]
    for m in ms:
        L.append(p4b_row(m, p_te[f"{m}|2"]))
    L += ["", "### Wrażliwość: P4b bez filtra ≥ 2 glify (wszystkie pary)", "",
          "| jednostka | adj_w | adj_a | Δ | ρ | p_w | p_Δ | par | reset |", "|---|---|---|---|---|---|---|---|---|"]
    for n in P4B_MAIN:
        L.append(p4b_row(n, p_te[f"{n}|1"]))
    n1 = [m for m in ms if p_te[f"{m}|1"]["evaluated"] and p_te[f"{m}|1"]["reset"]]
    L += ["", f"Rękopisy z resetem bez filtra: {len(n1)} ({', '.join(n1) or '—'}).", ""]
    L += e8_section(p_te)
    (S3 / "SUMMARY_S3.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {S3 / 'SUMMARY_S3.md'}")


if __name__ == "__main__":
    sys.exit(main())
