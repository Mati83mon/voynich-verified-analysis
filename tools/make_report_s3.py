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
    (S3 / "SUMMARY_S3.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {S3 / 'SUMMARY_S3.md'}")


if __name__ == "__main__":
    sys.exit(main())
