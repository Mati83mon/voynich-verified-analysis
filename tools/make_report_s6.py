"""Generate results/series6/SUMMARY_S6.md from the series-6 JSON files (registration R10).

    python -m tools.make_report_s6
"""
from __future__ import annotations

import json
import sys

from analysis import allograph_text as A
from analysis.paths import RESULTS
from tools.make_report_s2 import ci, f

S6 = RESULTS / "series6"
NAMES = {"HEB-AL": "HEB-AL (jak zapisano, z wypełniaczami)", "HEB-L": "HEB-L (litery, formy końcowe)",
         "HEB-0": "HEB-0 (bez form końcowych)", "ARA-AL": "ARA-AL (formy pozycyjne)", "ARA-0": "ARA-0 (litery bazowe)"}


def load(name: str):
    p = S6 / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def _ctl(c: dict) -> str:
    return f"{c['n_p_below_0.05']}/{c['n_seeds']} ({'zal.' if c['passes'] else '**NIEZAL.**'})"


def main() -> None:
    m, pc, dec = load("p5_main.json"), load("positive_control.json"), load("decisions.json")
    ms, man = load("p5_manuscripts.json"), load("manifest.json")
    L = ["# SUMMARY_S6 — seria 6: alografia pozycyjna (hebrajski, arabski) a P5 (wygenerowane przez "
         "`tools/make_report_s6.py`)", "",
         f"Uruchomienie: {man['finished_utc']}, commit `{man['git_head_at_run'][:7]}` (rejestracja R10 "
         f"`{man['registration_commit'][:7]}` → kod `{man['code_commit'][:7]}`), czas {man['runtime_s']} s.", "",
         "## 1. P5 na jednostkach zbiorczych (TEST)", "",
         "ΔLL = LL(M_both) − LL(M_voc) [bit/token] na tokenach krawędzi TEST; przedział i p z bootstrapu 1000 po stronach; "
         "Holm w rodzinie {P5a, P5b}; kontrole: liczba ziaren z p < 0,05 na 50 (zaliczona przy ≤ 5).", "",
         "| wariant | krawędź | tokenów krawędzi | ΔLL [przedział] | p | p_Holm | NULL-SHUF-50 | BANANA-50 | **pozytywny** |",
         "|---|---|---|---|---|---|---|---|---|"]
    for v in A.VARIANTS:
        for k in ("P5a", "P5b"):
            p = dec["positive"][v][k]
            L.append(f"| {NAMES[v]} | {k} | {m[v]['P5'][k]['n_test_edge']} | {f(p['dLL'], 4)} {ci(p['dLL_ci'])} | "
                     f"{f(p['p'], 4)} | {f(p['p_holm'], 4)} | {_ctl(p['NULL-SHUF-50'])} | {_ctl(p['BANANA-50'])} | "
                     f"{'**TAK**' if p['positive'] else 'nie'} |")
    L += ["", "Odniesienie (seria 2, VMS TEST): P5a +0,364 [0,300; 0,440]; P5b +0,256 [0,188; 0,334]; `LAT-DIPL` P5b "
          "+0,032 [0,016; 0,049].", "",
          "## 2. Kontrola pozytywna R10.3 (wszczep krawędzi wiersza o natężeniu VMS z istniejących glifów)", "",
          "| wariant | krawędź | ΔLL [przedział] | p | zaliczona |", "|---|---|---|---|---|"]
    for v in pc:
        for k in ("P5a", "P5b"):
            d = pc[v][k]
            L.append(f"| {NAMES[v]} | {k} | {f(d['dLL'], 4)} {ci(d['dLL_ci'])} | {f(d['p'], 4)} | "
                     f"{f(dec['positive_control_passes'][v])} |")
    L += ["", "## 3. Klasy (R10.4) i odpowiedzi", "", "| pismo | P5a | P5b |", "|---|---|---|"]
    for s, c in dec["classes"].items():
        L.append(f"| {s} | {c['P5a']} | {c['P5b']} |")
    L += ["", f"**Q1 — czy alografia słowna wytwarza P5 jak w VMS: {dec['Q1']}.**", "",
          "**Q2 — wypełniacze wiersza (BiblIA, HEB-AL vs HEB-L):**", ""]
    for k, q in dec["Q2"].items():
        L.append(f"- {k}: HEB-AL pozytywny = {f(q['HEB-AL_positive'])}, HEB-L pozytywny = {f(q['HEB-L_positive'])} → "
                 f"wypełniacze wytwarzają efekt krawędzi: **{f(q['fillers_produce_edge_effect'])}**; ΔLL HEB-AL = "
                 f"{f(q['dLL_HEB-AL'], 4)} (dolna granica VMS {f(q['VMS_lower_bound'], 3)}; skala VMS: "
                 f"{f(q['reaches_VMS_scale'])}).")
    L += ["", "## 4. Opisowo: P1-sel i P3 (TEST)", "",
          "| wariant | P1-sel: znacznik końca wiersza, E [przedział], p | P3-first U [przedział] | P3-last U [przedział] |",
          "|---|---|---|---|"]
    for v in A.VARIANTS:
        d = m[v]["descriptive"]
        p1 = d["P1-sel"]
        p1s = (f"`{p1['marker']}` {f(p1['E'], 2)} {ci(p1['E_ci'])}, p = {f(p1['p'], 4)}" if "undefined" not in p1
               else "nieokreślone")
        L.append(f"| {NAMES[v]} | {p1s} | {f(d['P3-first']['U'], 4)} {ci(d['P3-first'].get('U_ci'))} | "
                 f"{f(d['P3-last']['U'], 4)} {ci(d['P3-last'].get('U_ci'))} |")
    L += ["", "Odniesienie VMS (seria 2): P1-sel `g` E = 22,3; P3 U = 0,060 / 0,033.", "",
          "## 5. Pojedyncze rękopisy (opisowo; ≥ 80 wierszy o ≥ 3 tokenach w obu połówkach)", "",
          "| rękopis | wariant | wierszy TEST | P5a ΔLL [przedział] | P5b ΔLL [przedział] |", "|---|---|---|---|---|"]
    for key in sorted(ms):
        v, name = key.split("|", 1)
        r = ms[key]["P5"]
        L.append(f"| {name} | {v} | {ms[key]['n_lines_test']} | {f(r['P5a']['dLL'], 4)} {ci(r['P5a']['dLL_ci'])} | "
                 f"{f(r['P5b']['dLL'], 4)} {ci(r['P5b']['dLL_ci'])} |")
    (S6 / "SUMMARY_S6.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {S6 / 'SUMMARY_S6.md'}")


if __name__ == "__main__":
    sys.exit(main())
