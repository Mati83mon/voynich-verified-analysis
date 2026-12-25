"""Series 27 report (R30): results/series27/SUMMARY_S27.md from the stage JSON files. Every number is read from them."""
from __future__ import annotations

import json
from pathlib import Path

from analysis.paths import RESULTS

OUT = RESULTS / "series27"
NAMES = {"LAT": "łacińskie", "GRC": "greckie", "HEB": "hebrajskie", "ARA": "arabskie", "SYR": "syryjskie",
         "ARM": "ormiańskie", "KAT": "gruzińskie", "ETH": "etiopskie", "COP": "koptyjskie",
         "SLA": "słowiańskie (cyrylica/głagolica)", "SAM": "samarytańskie"}


def _load(name: str) -> dict:
    p = OUT / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def f3(x) -> str:
    return f"{x:.3f}".replace(".", ",")


def pct(x) -> str:
    return f"{100 * x:.1f}%".replace(".", ",")


def render(chk: dict, ext: dict, cal: dict, vms: dict, sea: dict, gal: dict) -> str:
    L = ["# Seria 27 — kształty znaków VMS a datowane rękopisy wielu pism (R30)", "",
         f"**Decyzja: {vms['decision']}.**", "", "## Pula", "",
         "| tradycja pisma | rękopisy (R / Q) | poza oknem 1200–1700 | fragmentów | mediana h |", "|---|---|---|---|---|"]
    for t, v in chk["traditions"].items():
        e = ext[t]
        L.append(f"| {t} {NAMES.get(t, '')} | {v['n']} ({v['R']} / {v['Q']}) | {v['wide_date']} | {e['crops']} | "
                 f"{e['h_med_median']:.0f} |")
    if chk["dropped"]:
        L.append(f"\nOdrzucone (< 12 rękopisów): {', '.join(chk['dropped'])}.")
    L += ["", f"VMS: {chk['vms_pages']} stron w {len(chk['vms_groups'])} pseudo-rękopisach po 4 strony; "
              f"{ext['VMS']['crops']} fragmentów. Wymyślone pisma: {ext['SYN']['crops']} fragmentów.", "",
          "## Kalibracja (R30 §5)", "",
          "| test | wynik | próg | spełniony |", "|---|---|---|---|",
          f"| C1 trafne przypisanie rękopisów odłożonych | {pct(cal['C1']['rate'])} z {cal['C1']['n']} | ≥ 75% | "
          f"{'tak' if cal['C1']['passed'] else 'nie'} |",
          f"| C2a fałszywe przypisanie przy pominiętej tradycji | {pct(cal['C2a']['rate'])} z {cal['C2a']['n']} | "
          f"≤ 10% | {'tak' if cal['C2a']['passed'] else 'nie'} |",
          f"| C2b fałszywe przypisanie pisma wymyślonego | {pct(cal['C2b']['rate'])} z {cal['C2b']['n']} | ≤ 5% | "
          f"{'tak' if cal['C2b']['passed'] else 'nie'} |", "",
          "C1 według tradycji: " + ", ".join(f"{t} {pct(v)}" for t, v in cal["per_tradition_C1"].items()) + ".", "",
          "ES27-4 (kontrola biblioteki, LAT): " + ", ".join(
              f"{'Watykan' if lib == 'vat' else 'Heidelberg'} {v['correct']}/{v['n']}"
              for lib, v in cal["ES27_4_library"].items()) + ".", "",
          "## VMS (R30 §6)", "", "| pseudo-rękopis | przypisanie | najbliższa tradycja (stosunek d/τ) |",
          "|---|---|---|"]
    for i, g in enumerate(vms["groups"]):
        best = min(g["ratios"], key=g["ratios"].get)
        L.append(f"| {i + 1} ({', '.join(g['pages'])}) | {g['attributed']} | {best} {f3(g['ratios'][best])} |")
    e1 = vms["ES27_1"]
    L += ["", "ES27-1: mediana stosunku d/τ (≤ 1 = w zakresie rękopisów odłożonych tej tradycji): " +
          ", ".join(f"{t} {f3(e1['median_ratio'][t])}" for t in e1["ranking"]) + ".", "",
          "Udział tradycji wśród 10 najbliższych sąsiadów fragmentów VMS: " +
          ", ".join(f"{t} {pct(v)}" for t, v in sorted(e1["knn_share"].items(), key=lambda kv: -kv[1])) + ".", "",
          "## Wyszukiwanie rękopisów podobnych do VMS (ES27-3)", "",
          f"Próg z samego VMS (najgorszy pseudo-rękopis względem pozostałych): τ = {f3(sea['tau_vms'])}. "
          f"Kandydatów (stosunek ≤ 1) wśród {sea['n_manuscripts']} rękopisów: **{len(sea['candidates'])}**. "
          f"Wymyślone pisma: najmniejszy stosunek {f3(sea['invented_ratio_min'])}.", "",
          "| rękopis | tradycja | data | stosunek |", "|---|---|---|---|"]
    for r in sea["nearest_10"]:
        L.append(f"| {r['manuscript']} | {r['tradition']} | {r['date'][:30]} | {f3(r['ratio'])} |")
    tot = gal["nearest_tradition_totals"]
    s = sum(tot.values())
    L += ["", "## Galeria skupień (ES27-2)", "",
          f"{gal['k']} skupień kształtów VMS, `results/series27/gallery.html`. Tradycje 8 najbliższych kształtów "
          "puli, łącznie: " + ", ".join(f"{t} {pct(n / s)}" for t, n in sorted(tot.items(), key=lambda kv: -kv[1]))
          + ".", "", "Granice wniosku: R30 §8. Wniosek końcowy projektu pozostaje „2” (struktura tak, odczyt nie).", ""]
    return "\n".join(L)


def write_report() -> dict:
    text = render(_load("check.json"), _load("extract_summary.json"), _load("calibration.json"), _load("vms.json"),
                  _load("search.json"), _load("gallery.json"))
    (OUT / "SUMMARY_S27.md").write_text(text, encoding="utf-8")
    return {"lines": text.count("\n")}
