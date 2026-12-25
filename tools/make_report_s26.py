"""Series 26 report (R29): results/series26/SUMMARY_S26.md from analysis.json, dryrun.json and design_summary.json.
Every number in the report is read from those files."""
from __future__ import annotations

import json
from pathlib import Path

from analysis.paths import RESULTS

OUT = RESULTS / "series26"
NAMES = {"C1_o_IM": "C1 o: I vs M", "C2_y_IF": "C2 y: I vs F", "C3_d_IM": "C3 d: I vs M", "C4_l_IF": "C4 l: I vs F",
         "C5_a_IM": "C5 a: I vs M", "C6_ch_IM": "C6 ch: I vs M", "KP_aM_oM": "KP a-M vs o-M (dodatnia)",
         "KN1_oM_split": "KN1 o-M losowe połowy (ujemna)", "KN2_yF_split": "KN2 y-F losowe połowy (ujemna)"}


def _load(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def f3(x) -> str:
    return "—" if x is None else f"{x:.3f}".replace(".", ",")


def render(an: dict, dry: dict, des: dict) -> str:
    L = ["# Seria 26 — formy pozycyjne znaków na skanach (R29)", "",
         f"Projekt `{des['design_sha256'][:12]}`: {des['tasks']} zadań ({des['unique_instances']} instancji, "
         f"{des['duplicates']} ukrytych powtórzeń), {des['lines']} wierszy. Oznaczenia `{an['annotations_sha256'][:12]}`, "
         f"ważnych instancji {an['n_valid_instances']}.", "",
         f"**Decyzja serii: {an['series_decision']}.**", "", "## Bramki narzędzia (R29 §6)", "",
         "| bramka | wartość | spełniona |", "|---|---|---|"]
    g = an["gates"]
    L.append(f"| G1 kontrola dodatnia | AUC {f3(g['G1']['auc'])}, p {f3(g['G1']['p'])} | {'tak' if g['G1']['passed'] else 'nie'} |")
    neg = ", ".join(f"{k}: AUC {f3(v['auc'])}, p {f3(v['p'])}" for k, v in g["G2"].items() if k != "passed")
    L.append(f"| G2 kontrole ujemne | {neg} | {'tak' if g['G2']['passed'] else 'nie'} |")
    L.append(f"| G3 zgodność powtórzeń | par {g['G3']['pairs_both_boxed']}, mediana IoU {f3(g['G3']['median_iou'])} | "
             f"{'tak' if g['G3']['passed'] else 'nie'} |")
    hs = ", ".join(f"{p} {v:.0f}" for p, v in g["G4"]["line_height_px"].items())
    L.append(f"| G4 wysokość wiersza (px) | {hs} | {'tak' if g['G4']['passed'] else 'nie'} |")
    L += ["", "## Porównania", "", "| porównanie | n A / n B | AUC | p | p Holma | decyzja |", "|---|---|---|---|---|---|"]
    for k, v in an["tests"].items():
        d = an["decisions"].get(k, {})
        L.append(f"| {NAMES[k]} | {v['n_valid_a']} / {v['n_valid_b']} | {f3(v.get('auc'))} | {f3(v.get('p'))} | "
                 f"{f3(d.get('p_holm'))} | {d.get('decision', 'kontrola')} |")
    c = an["counts"]
    L += ["", f"Liczby decyzji: KATEGORIALNA {c['KATEGORIALNA']}, STOPNIOWA {c['STOPNIOWA']}, BRAK RÓŻNICY "
              f"{c['BRAK RÓŻNICY']}, NIEROZSTRZYGNIĘTE {c['NIEROZSTRZYGNIĘTE']}.", "",
          "## Opis (bez wpływu na decyzję)", "", "ES26-1: d Cohena cech skalarnych (B względem A).", "",
          "| porównanie | szer./h | wys./h | pole/h² | wys./szer. | składowe | wypełnienie |", "|---|---|---|---|---|---|---|"]
    for k, v in an["ES26_1"].items():
        L.append(f"| {NAMES[k]} | " + " | ".join(f3(v[n]) for n in ("width_h", "height_h", "area_h2", "aspect",
                                                                     "n_components", "fill")) + " |")
    L += ["", "ES26-2 (pole ramki / h², d Cohena) i ES26-4 (AUC tylko skalary / tylko HOG):", "",
          "| porównanie | d ramki | AUC skalary | AUC HOG |", "|---|---|---|---|"]
    for k in an["ES26_2"]:
        e4 = an["ES26_4"].get(k, {})
        L.append(f"| {NAMES[k]} | {f3(an['ES26_2'][k]['d_box_area_h2'])} | {f3(e4.get('auc_scalars'))} | "
                 f"{f3(e4.get('auc_hog'))} |")
    e3 = an["ES26_3"]
    L += ["", f"ES26-3: pominięcia {e3['skips_total']} (powody: " +
          ", ".join(f"{r}: {n}" for r, n in e3["skip_reasons"].items()) +
          f"), puste maski {e3['empty_masks']}, mediana czasu zadania {e3['median_ms_per_task'] / 1000:.1f} s.", "",
          "## Przebieg na sucho (losowe ramki, przed danymi)", "",
          f"{dry['n_instances']} losowych ramek, {dry['n_perm']} permutacji: p < 0,05 w {dry['n_test_p_below_005']} "
          f"z 6 porównań testowych.", "", "## Przewidywania (R29 §9)", ""]
    for k, v in an["predictions"].items():
        L.append(f"- {k}: {'trafione' if v else 'chybione'}")
    L += ["", f"Trafione {an['predictions_hit']} z {len(an['predictions'])}.", "",
          "Granice wniosku: R29 §8. Wniosek końcowy projektu pozostaje „2” (struktura tak, odczyt nie).", ""]
    return "\n".join(L)


def write_report() -> dict:
    an = _load(OUT / "analysis.json")
    dry = _load(OUT / "dryrun.json")
    des = _load(OUT / "design_summary.json")
    if not an.get("tests"):
        raise RuntimeError("analysis.json has no tests (a gate stopped the analysis); write the report by hand")
    text = render(an, dry, des)
    (OUT / "SUMMARY_S26.md").write_text(text, encoding="utf-8")
    return {"lines": text.count("\n")}
