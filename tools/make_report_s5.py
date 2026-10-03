"""Generate results/series5/SUMMARY_S5.md from the series-5 JSON files (registration R9).

    python -m tools.make_report_s5
"""
from __future__ import annotations

import json
import math
import sys

from analysis.paths import RESULTS
from tools.make_report_s2 import ci, f

S5 = RESULTS / "series5"
LABEL = {"deu-ref-F002": "Runtingerbuch (F002)", "deu-ref-F281": "Landregister Sorau (F281)", "VMS": "VMS",
         "deu-ref-F007": "Algorismus (F007)", "ITA-V": "Dante, wersety (ITA-V)"}
MAIN = ("deu-ref-F002", "deu-ref-F281", "VMS")


def load(name: str):
    p = S5 / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def _pct(x: float) -> str:
    return f"{x * 100:.1f}%".replace(".", ",")


def _rel(after: float, before: float) -> str:
    return "—" if before == 0 else f"{(after / before - 1) * 100:+.0f}%".replace("-", "−")


def _row(r: dict) -> str:
    if not r.get("evaluated"):
        return "— | — | — | — | — | —"
    return (f"{f(r['adj_w'], 3)} {ci(r['adj_w_ci'])} | {f(r['adj_a'], 3)} | **{f(r['delta'], 3)}** {ci(r['delta_ci'])} | "
            f"{f(r['rho'], 3)} {ci(r['rho_ci'])} | {f(r['p_delta'], 4)} | {'**RESET**' if r['reset'] else 'nie'}")


def main() -> None:
    rem, dec, man = load("removal.json"), load("decisions.json"), load("manifest.json")
    L = ["# SUMMARY_S5 — seria 5: powtarzane zwroty w wierszu a reset (wygenerowane przez `tools/make_report_s5.py`)", "",
         f"Uruchomienie: {man['finished_utc']}, commit `{man['git_head_at_run'][:7]}` (rejestracja R9 `"
         f"{man['registration_commit'][:7]}` → kod `{man['code_commit'][:7]}`), czas {man['runtime_s']} s.", "",
         "## 1. Zwroty powtarzane (R9.1)", "",
         "θ3 / θ2 — próg liczności trigramu / bigramu = max(3, ⌈3·N/120⌉) (częstość R3 na całej połówce); "
         "„usunięto” — odsetek użytecznych par w wierszu (oba tokeny ≥ 2 glify).", "",
         "| jednostka | część | θ3 | typów trigramów | θ2 | typów bigramów | usunięto C1 | usunięto C2 | "
         "najczęstsze zwroty (liczność) |", "|---|---|---|---|---|---|---|---|---|"]
    for u in MAIN + ("deu-ref-F007", "ITA-V"):
        for part in ("test", "train"):
            k = f"{u}|{part}"
            if k not in rem:
                continue
            r, ph = rem[k], rem[k]["phrases"]
            top = "; ".join(f"`{t['phrase']}` {t['count']}" for t in (ph["top_trigrams"][:3] or ph["top_bigrams"][:3]))
            L.append(f"| {LABEL[u]} | {part.upper()} | {ph['theta3']} | {ph['n_trigram_types']} | {ph['theta2']} | "
                     f"{ph['n_bigram_types']} | {_pct(r['variants']['C1']['removed_within_share'])} | "
                     f"{_pct(r['variants']['C2']['removed_within_share'])} | {top or '—'} |")
    L += ["", "## 2. P4b-S przed i po usunięciu (R9.2)", "",
          "| jednostka | część | wariant | adj_w | adj_a | Δ | ρ | p_Δ | reset | zmiana adj_w | zmiana Δ | ρ* |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for u in MAIN + ("deu-ref-F007", "ITA-V"):
        for part in ("test", "train"):
            k = f"{u}|{part}"
            if k not in rem:
                continue
            r = rem[k]
            full = r["full"]
            L.append(f"| {LABEL[u]} | {part.upper()} | przed | {_row(full)} | — | — | {f(r['rho_star_full'], 3)} |")
            for v in ("C1", "C2", "C1-S", "C2-S"):
                a = r["variants"][v]["after"]
                L.append(f"| | | {v} | {_row(a)} | {_rel(a['adj_w'], full['adj_w'])} | "
                         f"{_rel(a['delta'], full['delta'])} | {f(r['variants'][v]['rho_star_after'], 3)} |")
    L += ["", "ρ* = adj′_a / adj_w (adj′_a — zależność przez granicę wobec niezależności przy rozkładach brzegowych, "
          "2000 permutacji; R9.3).", "",
          "## 3. Kontrole i decyzje (R9.2, R9.4)", "",
          "Swoistość = ρ^R > 95. percentyl ρ kontroli **i** Δ^R < 5. percentyl Δ kontroli (100 losowań; NC-F oceniana "
          "przy niedoborze ≤ 10%).", "",
          "| jednostka | część | wariant | usunięto | reset po | Δ^R | Δ q05 NC-R | Δ^R < q05 | ρ^R | ρ q95 NC-R | "
          "ρ^R > q95 | reset w NC-R | NC-F: ocen. (niedobór), Δ^R < q05, ρ^R > q95 | **klasa** |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, row in dec["per_unit"].items():
        u, part = k.split("|")
        for v, x in row.items():
            r, n = x["NC_R"], x["NC_F"]
            a = rem[k]["variants"][v]["after"]
            if r.get("evaluated"):
                rinf = math.inf if math.isinf(a["rho"]) else a["rho"]
                ncr = (f"{f(r['delta_q05'], 3)} | {'tak' if a['delta'] < r['delta_q05'] else 'nie'} | {f(a['rho'], 3)} | "
                       f"{f(r['rho_q95'], 3)} | {'tak' if rinf > r['rho_q95'] else 'nie'} | {_pct(r['share_draws_reset'])}")
                ncf = (f"{'tak' if n.get('assessed') else 'nie'} ({_pct(n['mean_shortfall_share'])}), "
                       f"{'tak' if a['delta'] < n['delta_q05'] else 'nie'}, {'tak' if rinf > n['rho_q95'] else 'nie'}")
            else:
                ncr, ncf = "— | — | — | — | — | —", "—"
            L.append(f"| {LABEL[u]} | {part.upper()} | {v} | {_pct(x['removed_within_share'])} | {f(x['reset_after'])} | "
                     f"{f(a['delta'], 3)} | {ncr} | {ncf} | **{x['class']}** |")
    for part in ("TEST", "TRAIN"):
        an = dec[f"answer_{part}"]
        L += ["", f"**Odpowiedź R9.4 ({part}): {an['verdict']}** — warunek dla VMS spełniony: {f(an['vms_condition'])}; "
              f"reset VMS zależny od częstych bigramów: {f(an['vms_reset_depends_on_frequent_bigrams'])}."]
    p = dec["population"]
    L += ["", "## 4. Populacja rękopisów (R9.5, opisowo)", "",
          f"{p['n_units']} rękopisów spełniających kryterium (1) P4b w TEST; P4b-S (B = 200, bez przedziałów) przed i po "
          f"usunięciu C1. Mediana odsetka usuniętych par: {_pct(p['median_removed_share'])}; mediana spadku Δ: "
          f"{f(p['median_delta_drop'], 4)}.", "",
          f"- Spearman spadku Δ z R3 (seria 4): ρ_S = {f(p['drop_vs_R3']['spearman'], 3)}, "
          f"p = {f(p['drop_vs_R3']['p_two_sided'], 4)} (n = {p['drop_vs_R3']['n']}).",
          f"- Spearman spadku Δ z odsetkiem usuniętych par: ρ_S = {f(p['drop_vs_removed_share']['spearman'], 3)}, "
          f"p = {f(p['drop_vs_removed_share']['p_two_sided'], 4)} (n = {p['drop_vs_removed_share']['n']}).", ""]
    (S5 / "SUMMARY_S5.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {S5 / 'SUMMARY_S5.md'}")


if __name__ == "__main__":
    sys.exit(main())
