"""Generate results/series8/SUMMARY_S8.md from the series-8 JSON files (registration R12, R12_VERBOSE_CRIB.md).

    python -m tools.make_report_s8

Requires calibration.json, vms.json, cribs.json, decisions.json and manifest.json (fail-fast if any is missing).
"""
from __future__ import annotations

import json
from statistics import median

from analysis.paths import RESULTS
from tools.make_report_s2 import f

S8 = RESULTS / "series8"
LANG_PL = {"LAT": "łacina", "ITA": "włoski", "DEU": "niemiecki", "HEB": "hebrajski", "ARA": "arabski"}


def load(rel: str):
    p = S8 / rel
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def fl(xs, d=3) -> str:
    return ", ".join(f(x, d) for x in xs)


def part_a_cal(cal: dict) -> list[str]:
    pl = cal["per_language"]
    L = ["## A. Dekoder szyfru rozwlekłego (VD) — kalibracja (przed VMS)", "",
         "CER_TEST = błąd znakowy odszyfrowania TEST kluczem z TRAIN (wyrównanie po tokenach), 5 ziaren; (a) CER ≤ 0,20 "
         "w ≥ 4/5 ziaren dla każdej rodziny szyfru języka; (b) min G_TEST udanych przebiegów > max G_TEST przebiegów "
         "zerowych; τ = środek. VMS tylko, gdy zaliczony LAT lub ITA.", "",
         "| język | rodzina | CER_TEST (ziarna 1–5) | udane | G_TEST (ziarna 1–5) |", "|---|---|---|---|---|"]
    for lang, c in pl.items():
        for fam, v in c["families"].items():
            L.append(f"| {LANG_PL[lang]} | {fam} | {fl(v['CER_test'])} | {v['n_success']}/5 | {fl(v['G_test'])} |")
    L += ["", "| język | (a) | min G udanych | max G zerowych | (b) | τ | zalicza | zastosowany do VMS |",
          "|---|---|---|---|---|---|---|---|"]
    for lang, c in pl.items():
        L.append(f"| {LANG_PL[lang]} | {f(c['a_recovery'])} | {f(c['min_G_true_success'])} | {f(c['max_G_null'])} | "
                 f"{f(c['b_separation'])} | {f(c['tau'])} | {f(c['passes'])} | {f(c['applied_to_vms'])} |")
    L += ["", "### Przebiegi zerowe (G_TEST)", "",
          "BANANA-V — losowe tokeny o długościach i rozkładzie glifów VMS; NAT — niezaszyfrowany tekst jawny kalibracji "
          "jako tokeny; NAI-R, NAI-L — Naibbe łaciny (zerowe dla ℓ ≠ LAT); WL-Kx-ℓ′ — szyfr Kx innego języka ℓ′; "
          "SCR-Kx — szyfr Kx języka ℓ dekodowany modelem z literami przetasowanymi w słowach (G pod tym modelem).", "",
          "| język | przebieg zerowy | G_TEST |", "|---|---|---|"]
    for lang, c in pl.items():
        for k, g in sorted(c["null_G"].items(), key=lambda kv: -kv[1]):
            what, _, seed = k.rpartition("|")
            L.append(f"| {LANG_PL[lang]} | {what} (ziarno {seed}) | {f(g)} |")
    pos = [r for r in cal["runs"] if r["kind"] == "pos"]
    if pos:
        L += ["", "Opisowo (dodatnie): Naibbe łaciny z LM łaciny — " +
              "; ".join(f"{r['what']}: G_TEST = {f(r['G_test'])}" for r in pos) + "."]
    rt = [r["runtime_s"] for r in cal["runs"] if "runtime_s" in r]
    if rt:
        L += ["", f"Czas jednego przebiegu VD: mediana {f(median(rt), 0)} s (min {f(min(rt), 0)}, max {f(max(rt), 0)})."]
    return L


def part_a_vms(vms: dict) -> list[str]:
    L = ["", "## A. VD na VMS", ""]
    if not vms["applied_languages"]:
        return L + [vms.get("note", "Brak języków po kalibracji."), ""]
    L += ["| język | G_TEST ZL3b (ziarna 1–5) | G_TEST IT2a | V1 | zgodność odszyfrowań (średnia) | V2 | V3 | V4 | V5 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for lang, r in vms["per_language"].items():
        agr = sum(r["agreement_pairs"]) / len(r["agreement_pairs"])
        L.append(f"| {LANG_PL[lang]} | {fl(r['G_test_ZL3b'])} | {fl(r['G_test_IT2a'])} | {f(r['V1'])} | {f(agr)} | "
                 f"{f(r['V2'])} | {f(r['V3'])} | {f(r['V4'])} | {f(r['V5'])} |")
    return L + [""]


def part_b(cr: dict) -> list[str]:
    inv = cr["inventory"]
    h1 = cr["H-K1"]
    L = ["## B. Criby z wnętrza manuskryptu", "", "### Inwentarz", "",
         f"Etykiety zodiaku: {inv['zodiac_labels_total']} (z nieczytelnym tokenem: "
         f"{inv['zodiac_labels_with_unreadable_token']} w ZL3b). Strony z „key-like sequence”: "
         f"{', '.join(inv['pages_with_key_like_sequences'])}. Strony z pismem obcym/niewoynichowym: "
         f"{', '.join(inv['pages_with_extraneous_or_non_voynich_writing'])}.", "",
         "### H-K1 — etykiety zodiaku jako stały kod dni", "",
         "| transliteracja | etykiet | S1 | S1 zero (średnia) | S1 zero (kwantyl 0,99) | p_high | S2 (suma, pary 30-etykietowe) |",
         "|---|---|---|---|---|---|---|"]
    for tr in ("ZL3b", "IT2a"):
        v = h1[tr]
        L.append(f"| {tr} | {v['n_labels']} | {f(v['S1'])} | {f(v['null_mean'])} | {f(v['null_q99'])} | "
                 f"{f(v['p_high'], 4)} | {v['S2']['total']} ({len(v['S2']['pairs'])} par) |")
    mm = h1["mechanism_map"]
    L += ["", "Mapa mechanizmów (liczebniki porządkowe dni, 20 replik): " +
          "; ".join(f"{m}: S1 średnio {f(v['mean'])} [{f(v['min'])}; {f(v['max'])}]" for m, v in mm.items()) + ".",
          "", f"**Decyzja H-K1: {h1['decision']}.**", "",
          "Etykiety występujące przy ≥ 2 znakach (ZL3b; ×N = łączna liczba wystąpień przy wszystkich znakach): " +
          (", ".join(f"`{l}` ×{n}" for l, n in h1["ZL3b"]["recurring_labels"]) or "brak") + ".", "",
          "### H-K2 — izomorfy nazw znaków/miesięcy", "", "Kalibracja (strony syntetyczne, 20 replik):", "",
          "| lista | P1 (crib na 10 stronach, K1) | P2 (5 stron) | N1 (bez cribu) | B1-K2 | B1-K4 | zalicza |",
          "|---|---|---|---|---|---|---|"]
    h2 = cr["H-K2"]
    for name, c in h2["calibration"].items():
        def g(k):
            return f"{c[k]['detected']}/{c[k]['n']}" if k in c else "—"
        L.append(f"| {name} | {g('P1')} | {g('P2')} | {g('N1')} | {g('B1-K2')} | {g('B1-K4')} | {f(c['passes'])} |")
    L += ["", "VMS (listy po kalibracji):", "",
          "| lista | jednostki | M ZL3b | p ZL3b | p Holm | M IT2a | p IT2a | dodatnia |", "|---|---|---|---|---|---|---|---|"]
    for key, d in h2["decisions"].items():
        name, units = key.split("|")
        L.append(f"| {name} | {units} | {f(d['M_ZL3b'])} | {f(d['p_ZL3b'], 4)} | {f(d['p_holm'], 4)} | {f(d['M_IT2a'])} | "
                 f"{f(d['p_IT2a'], 4)} | {f(d['positive'])} |")
    L += ["", "### H-K3 — criby w odszyfrowaniu VD", "",
          ("Nieliczony: żaden język nie spełnił V1–V5 (R12 §4.4)." if not cr["H-K3"]["computed"]
           else json.dumps(cr["H-K3"]["results"], ensure_ascii=False)), ""]
    return L


def astra(dec: dict) -> list[str]:
    L = ["## Mapa warunków „Astra”", "", "| warunek | Enigma MVUEH | ADFGVX 1918 | VMS po serii 8 |", "|---|---|---|---|"]
    for r in dec["astra_map"]:
        L.append(f"| {r['warunek']} | {r['Enigma MVUEH']} | {r['ADFGVX 1918']} | {r['VMS']} |")
    return L + [""]


def main() -> None:
    cal = load("calibration.json")
    vms = load("vms.json")
    cr = load("cribs.json")
    dec = load("decisions.json")
    man = load("manifest.json")
    L = ["# Seria 8 (rejestracja R12) — podsumowanie liczbowe", "",
         f"Rejestracja `{man['registration_commit'][:7]}`, kod `{man['code_commit'][:7]}`; etapy: " +
         ", ".join(f"{k} {v['runtime_s']} s (HEAD na starcie `{v['head_at_start'][:7]}`)" for k, v in man["stages"].items()) +
         ".", ""] + [f"Uwaga: {n}" for n in man.get("notes", [])] + ["", f"**Wniosek {dec['conclusion_number']}: „{dec['conclusion']}”.**", ""]
    L += part_a_cal(cal) + part_a_vms(vms) + part_b(cr) + astra(dec)
    (S8 / "SUMMARY_S8.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", S8 / "SUMMARY_S8.md")


if __name__ == "__main__":
    main()
