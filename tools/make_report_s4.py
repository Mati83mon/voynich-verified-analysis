"""Generate results/series4/SUMMARY_S4.md from the series-4 JSON files (registration R8).

    python -m tools.make_report_s4
"""
from __future__ import annotations

import json
import sys

import numpy as np

from analysis.paths import RESULTS
from tools.make_report_s2 import ci, f

S4 = RESULTS / "series4"
KEY_UNITS = ("deu-ref-F002", "deu-ref-F007", "deu-ref-F281", "VMS", "VMS-HA", "VMS-HB", "VMS-SB", "VMS-BB", "VMS-PA")
CONTROLS = ("LAT-R", "NAI-R", "ITA-V", "LAT-P", "NAI-P", "NAI-V")
DECISION_UNITS = ("deu-ref-F002", "deu-ref-F007", "deu-ref-F281", "VMS", "VMS-SB", "VMS-HA")
LABEL = {"deu-ref-F002": "Runtingerbuch (F002)", "deu-ref-F007": "Algorismus (F007)",
         "deu-ref-F281": "Landregister Sorau (F281)", "VMS": "VMS", "VMS-HA": "VMS zielnik A (H/A)",
         "VMS-HB": "VMS zielnik B (H/B)", "VMS-SB": "VMS receptury (S/B)", "VMS-BB": "VMS balneologia (B/B)",
         "VMS-PA": "VMS farmacja (P/A)"}


def load(name: str):
    p = S4 / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def _pct(x: float) -> str:
    return f"{x * 100:.1f}%".replace(".", ",")


def _formulas(lst: list, n: int = 3) -> str:
    if not lst:
        return "—"
    return "; ".join(f"`{v['token']}` {_pct(v['share_lines'])} (×{f(v['enrichment'], 1)})" for v in lst[:n])


def _r3(r: dict) -> str:
    return f"{f(r['R3'], 3)} [{f(r['R3_range'][0], 3)}; {f(r['R3_range'][1], 3)}]" if r["evaluated"] else "—"


def main() -> None:
    prof, mech, sec = load("profiles.json"), load("mechanism.json"), load("sections_P4bS.json")
    dec, ncd, man = load("decisions.json"), load("nc_detector.json"), load("manifest.json")
    L = ["# SUMMARY_S4 — seria 4: formuły w wierszach a mechanizm resetu (wygenerowane przez `tools/make_report_s4.py`)", "",
         f"Uruchomienie: {man['finished_utc']}, commit `{man['git_head_at_run'][:7]}`, SHA-256 rejestracji "
         f"`{man['prereg_sha256'][:12]}…`, czas {man['runtime_s']} s. Rejestracja R8 w `PRE_REGISTRATIONS.md`.", "",
         "## 1. Miary formułowości (R8.1)", "",
         "Φ_init / Φ_fin — udział wierszy otwieranych / zamykanych formułą pozycyjną (typ tokenu w ≥ 5 wierszach, ≥ 2% "
         "wierszy, ≥ 3× częstszy na krawędzi niż we wnętrzu; w nawiasie liczba typów); R3 — udział tokenów objętych "
         "trigramem powtórzonym ≥ 3 razy w próbie 120 wierszy (średnia z 20 losowań, zakres 2,5–97,5%).", "",
         "| jednostka | część | wierszy | Φ_init | formuły początkowe (udział wierszy, wzbogacenie) | Φ_fin | formuły końcowe | "
         "Top1 początku | R3 |", "|---|---|---|---|---|---|---|---|---|"]
    for u in KEY_UNITS + CONTROLS:
        for part in ("test", "train"):
            p = prof[f"{u}|{part}"]
            L.append(f"| {LABEL.get(u, u)} | {part.upper()} | {p['n_lines']} | **{f(p['phi_init'], 3)}** "
                     f"({p['n_formula_types_init']}) | {_formulas(p['F_init'])} | {f(p['phi_fin'], 3)} "
                     f"({p['n_formula_types_fin']}) | {_formulas(p['F_fin'])} | `{p['top1_init']['token']}` "
                     f"{_pct(p['top1_init']['share'])} | {_r3(p['R3'])} |")
    ms = sorted(k[:-5] for k in prof if k.endswith("|test") and k[:-5] not in KEY_UNITS + CONTROLS) + \
        ["deu-ref-F002", "deu-ref-F007", "deu-ref-F281"]
    phi = np.array([prof[f"{m}|test"]["phi_init"] for m in ms])
    r3 = np.array([prof[f"{m}|test"]["R3"]["R3"] for m in ms if prof[f"{m}|test"]["R3"]["evaluated"]])
    top = sorted(((prof[f"{m}|test"]["phi_init"], m) for m in ms), reverse=True)[:8]
    L += ["", f"**96 rękopisów (TEST):** Φ_init — kwantyle 0/25/50/75/90/100%: "
          + " / ".join(f(float(np.quantile(phi, q)), 3) for q in (0, .25, .5, .75, .9, 1))
          + f"; Φ_init > 0 w {int(np.sum(phi > 0))}, ≥ 0,2 w {int(np.sum(phi >= 0.2))}. Najwyższe: "
          + ", ".join(f"{m} {f(v, 3)}" for v, m in top) + ".",
          f"R3 (oceniane w {r3.size}): kwantyle 0/50/90/100%: "
          + " / ".join(f(float(np.quantile(r3, q)), 3) for q in (0, .5, .9, 1)) + ".", "",
          "**Pozycja w populacji 96 rękopisów (TEST):**", "",
          "| jednostka | Φ_init | percentyl Φ_init | „wysoki” (≥ 90. percentyl = "
          f"{f(dec['phi_init_p90_of_96'], 3)}) | R3 | percentyl R3 |", "|---|---|---|---|---|---|"]
    for u, v in dec["ranking"].items():
        L.append(f"| {LABEL.get(u, u)} | {f(v['phi_init'], 3)} | {f(v['phi_percentile_96'], 3)} | "
                 f"{'**tak**' if v['high_formula_share'] else 'nie'} | {f(v['R3'], 3)} | {f(v['R3_percentile'], 3)} |")
    n0 = int(np.sum(phi == 0))
    L += ["", f"Percentyl = odsetek rękopisów z wartością ≤ wartości jednostki; Φ_init = 0 ma {n0} z 96 rękopisów, więc "
          f"jednostka z Φ_init = 0 dostaje percentyl {f(n0 / phi.size, 3)} (remis na zerze, nie „więcej formuł niż "
          f"{n0} rękopisów”). To samo dotyczy R3 = 0."]
    L += ["", "**Kontrola detektora (NC-D):** 50 kopii z tokenami przetasowanymi w wierszu; zaliczona, gdy Φ_init ≤ 0,05 "
          "w ≥ 45 kopiach.", ""]
    for u, v in ncd.items():
        if "n_copies" in v:
            L.append(f"- {LABEL.get(u, u)}: Φ_init ≤ 0,05 w {v['n_phi_le_0.05']}/{v['n_copies']} (max {f(v['max_phi'], 3)}) "
                     f"→ {'zaliczona' if v['passes'] else '**niezaliczona**'}.")
        else:
            L.append(f"- {u} (wiersze cięte arbitralnie): Φ_init = {f(v['phi_init_test'], 3)} → "
                     f"{'zgodne z oczekiwaniem' if v['passes'] else '**powyżej 0,05**'}.")
    L += ["", "## 2. Test mechanizmu (R8.2): pary przez granicę „formułowe” (A_F) i „kontynuacje” (A_C)", "",
          "adj′_a — zależność ostatni glif → pierwszy glif następnego wiersza ponad niezależność przy rozkładach brzegowych "
          "podzbioru (2000 permutacji Y); adj_w — P4b-S w wierszu; ρ* = adj′_a / adj_w; D = adj′_a(A_C) − adj′_a(A_F), "
          "p_D z 1000 losowych przypisań; NC-S — ten sam test z podziałem po parzystości wiersza.", "",
          "| jednostka | część | par A_F / A_C | adj′_a A_F (p) | adj′_a A_C (p) | adj_w | ρ*_A_F | ρ*_A_C | ρ* wszystkie | "
          "D | p_D | NC-S p_D | **decyzja** |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for u in DECISION_UNITS:
        for part in ("test", "train"):
            m = mech[f"{u}|{part}"]
            if not m.get("evaluated"):
                L.append(f"| {LABEL.get(u, u)} | {part.upper()} | — | — | — | — | — | — | — | — | — | — | {m['decision']} |")
                continue
            s, nc = m["split"], m["NC_S"]
            if s.get("evaluated"):
                cols = (f"{s['n_A_F']} / {s['n_A_C']} | {f(s['A_F']['adj_marg'], 4)} ({f(s['A_F']['p'], 4)}) | "
                        f"{f(s['A_C']['adj_marg'], 4)} ({f(s['A_C']['p'], 4)}) | {f(s['adj_w'], 4)} | "
                        f"{f(s['A_F']['rho_star'], 3)} | {f(s['A_C']['rho_star'], 3)} | {f(s['all']['rho_star'], 3)} | "
                        f"{f(s['D'], 4)} | {f(s['p_D'], 4)}")
            else:
                cols = (f"{s['n_A_F']} / {s['n_A_C']} | — | — | {f(s['adj_w'], 4)} | — | — | {f(s['all']['rho_star'], 3)} "
                        f"| — | —")
            ncp = f(nc["p_D"], 4) if nc.get("evaluated") else "—"
            L.append(f"| {LABEL.get(u, u)} | {part.upper()} | {cols} | {ncp} | **{m['decision']}** |")
    L += ["", "Opisowo — adj_a w podzbiorach z linią bazową P4b-S (te same pozycje, B = 400):", "",
          "| jednostka | część | adj_a A_F | adj_a A_C |", "|---|---|---|---|"]
    for u in DECISION_UNITS:
        for part in ("test", "train"):
            sp = mech[f"{u}|{part}"].get("subset_P4bS")
            if sp:
                L.append(f"| {LABEL.get(u, u)} | {part.upper()} | {f(sp['A_F']['adj_a'], 4)} | {f(sp['A_C']['adj_a'], 4)} |")
    d = dec["descriptive_ms_split"]
    L += ["", f"**Pozostałe rękopisy (opisowo, TEST):** test podziału oceniony w {d['n_split_evaluated']} z {d['n_ms']} "
          f"(oba podzbiory ≥ 30 par); Φ_init ≥ 0,2 w {d['n_phi_ge_0.2']} ({', '.join(d['ms_phi_ge_0.2']) or '—'}); "
          f"D > 0 z p_D < 0,01 w {d['n_D_positive_p_lt_0.01']} ({', '.join(d['ms_D_sig']) or '—'}); NC-S p_D < 0,05 "
          f"wśród tych {d['n_split_evaluated']}: {d['n_NC_S_p_lt_0.05']}. Decyzje: "
          + "; ".join(f"{k}: {v}" for k, v in sorted(d["decision_counts"].items())) + ".", ""]
    nc_all = {k[:-5]: v["NC_S"]["p_D"] for k, v in mech.items() if k.endswith("|test") and k[:-5] in ms
              and v.get("evaluated") and v["NC_S"].get("evaluated")}
    n5 = sorted(m for m, pv in nc_all.items() if pv < 0.05)
    L += [f"**NC-S we wszystkich rękopisach, w których policzony ({len(nc_all)}):** p_D < 0,05 w {len(n5)} "
          f"({', '.join(n5) or '—'}), p_D < 0,01 w {sum(1 for pv in nc_all.values() if pv < 0.01)} "
          f"(oczekiwane przy poprawnej kalibracji: ok. {f(0.05 * len(nc_all), 1)} i {f(0.01 * len(nc_all), 1)}).", "",
          "| kontrola (TEST) | par A_F / A_C | ρ* wszystkie | D | p_D | decyzja |", "|---|---|---|---|---|---|"]
    for c in ("ITA-V", "LAT-R", "NAI-R"):
        m = mech[f"{c}|test"]
        if not m.get("evaluated"):
            L.append(f"| {c} | — | — | — | — | {m['decision']} |")
            continue
        s = m["split"]
        L.append(f"| {c} | {s['n_A_F']} / {s['n_A_C']} | {f(s['all']['rho_star'], 3)} | "
                 f"{f(s.get('D'), 4)} | {f(s.get('p_D'), 4)} | {m['decision']} |")
    L += ["", "## 3. Sekcje VMS: P4b-S (R8.3)", "",
          "| sekcja | część | par przez granicę | oceniana (≥ 150) | adj_w | adj_a | Δ | ρ | p_Δ | reset |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for u in ("VMS-HA", "VMS-HB", "VMS-SB", "VMS-BB", "VMS-PA"):
        for part in ("test", "train"):
            r = sec[f"{u}|{part}"]
            if not r["evaluated"]:
                L.append(f"| {LABEL[u]} | {part.upper()} | {r['n_across']} | nie | — | — | — | — | — | — |")
                continue
            L.append(f"| {LABEL[u]} | {part.upper()} | {r['n_across']} | {'tak' if r['section_evaluated'] else 'nie'} | "
                     f"{f(r['adj_w'], 4)} {ci(r['adj_w_ci'])} | {f(r['adj_a'], 4)} {ci(r['adj_a_ci'])} | "
                     f"{f(r['delta'], 4)} {ci(r['delta_ci'])} | {f(r['rho'], 3)} {ci(r['rho_ci'])} | {f(r['p_delta'], 4)} | "
                     f"{'**RESET**' if r['reset'] else 'nie'} |")
    L += ["", "**Reguły interpretacji R8.3 (TEST):**", "",
          f"- (i) reset VMS wyjaśniany formułami: **{f(dec['VMS_reset_explained_by_formulas'])}** "
          f"(decyzja VMS: {dec['mechanism_TEST']['VMS']});",
          f"- (ii) listowość sekcji receptur nie jest warunkiem resetu: **{f(dec['recipe_listness_not_required'])}** "
          f"(sekcje z resetem: {', '.join(LABEL[s] for s, v in dec['VMS_sections_reset_TEST'].items() if v['evaluated'] and v['reset']) or '—'});",
          f"- (iii) receptury bardziej formułowe niż zielnik A: **{f(dec['recipes_more_formulaic_than_herbal_A'])}**.", "",
          "## 4. Związek formułowości z Δ w populacji rękopisów (R8.4, opisowo)", ""]
    a = dec["association"]
    for k, lab in (("phi_init", "Φ_init"), ("R3", "R3")):
        v = a[k]
        L.append(f"- Spearman {lab} vs Δ (P4b-S, TEST): ρ_S = {f(v['spearman'], 3)}, p = {f(v['p_two_sided'], 4)} "
                 f"(n = {v['n']} rękopisów spełniających kryterium (1) P4b).")
    (S4 / "SUMMARY_S4.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {S4 / 'SUMMARY_S4.md'}")


if __name__ == "__main__":
    sys.exit(main())
