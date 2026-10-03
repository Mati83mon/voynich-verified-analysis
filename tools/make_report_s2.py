"""Generate results/series2/SUMMARY_S2.md and results/series2/PER_MANUSCRIPT.md from the series-2 JSON files.

    python -m tools.make_report_s2
Every number in the series-2 findings comes from these generated tables.
"""
from __future__ import annotations

import json
import math
import sys

from analysis.paths import RESULTS

S2 = RESULTS / "series2"
TESTS = ("P1-sel", "P2-sel", "P3-first", "P3-last", "P4", "P5a", "P5b")
POOLED = ("LAT-DIPL", "ITA-DIPL", "IBR-DIPL", "FRA-DIPL", "DEU-DIPL", "ALL-DIPL", "MED-DIPL")


def load(stage: str, name: str):
    p = S2 / stage / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def f(x, d=3) -> str:
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "tak" if x else "nie"
    if isinstance(x, (int,)) and not isinstance(x, bool):
        return str(x)
    if isinstance(x, float):
        if math.isnan(x):
            return "—"
        if math.isinf(x):
            return "∞" if x > 0 else "−∞"
        if x != 0 and abs(x) < 10 ** (-d):
            mant, exp = f"{x:.1e}".split("e")
            sup = str(int(exp)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
            return f"{mant}·10{sup}".replace(".", ",").replace("-", "−", 1) if x < 0 else f"{mant}·10{sup}".replace(".", ",")
        return f"{x:.{d}f}".replace(".", ",").replace("-", "−")
    return str(x)


def ci(t) -> str:
    return f"[{f(t[0])}; {f(t[1])}]" if t else "—"


def stat_of(key: str, v: dict) -> tuple[str, str]:
    if "undefined" in v:
        return "nieokreślone", v["undefined"][:60]
    if key in ("P1-sel", "P2-sel"):
        return f"E = {f(v['E'], 2)} (`{v['marker']}`, {v['k_pos']}/{v['n_pos']})", ci(v["E_ci"])
    if key.startswith("P3"):
        return f"U = {f(v['U'], 4)}", ci(v["U_ci"])
    if key == "P4":
        return (f"R = {f(v['R'], 3)} (MI_w {f(v['mi_within'], 3)}, MI_g {f(v['mi_across'], 3)}, "
                f"{v['n_across']} par)"), ci(v["R_ci"])
    return f"ΔLL = {f(v['dLL'], 3)} ({v['n_test_edge']} tok.)", ci(v["dLL_ci"])


def null_of(key: str, v: dict) -> str:
    if "undefined" in v or "NULL-SHUF" not in v:
        return "—"
    n = v["NULL-SHUF"]
    val = n.get("E", n.get("U", n.get("R", n.get("dLL"))))
    return f"{f(val, 3)} (p = {f(n['p'], 3)})"


def corpus_table(units_tr: dict, units_te: dict, name: str, ban: dict | None, dec: dict | None) -> list[str]:
    out = [f"### {name}", "",
           "| test | TRAIN (w próbie) | TEST | przedział TEST | p | p Holm | NULL-SHUF (TEST) | BANANA-50 | pozytywny |",
           "|---|---|---|---|---|---|---|---|---|"]
    for k in TESTS:
        vt = units_tr[name]["tests"][k]
        v = units_te[name]["tests"][k]
        s_tr, _ = stat_of(k, vt)
        s_te, c = stat_of(k, v)
        b = "—"
        if ban and k in ban:
            bb = ban[k]
            b = f"{bb['n_p_below_0.05']}/{bb['n_seeds']} p<0,05 ({'zal.' if bb['passes'] else 'NIEZAL.'})"
        pos = "—"
        if dec is not None:
            pos = "**TAK**" if dec[k]["positive"] else "nie"
        elif "undefined" not in v:
            pos = "**TAK**" if v["positive_wo_banana"] else "nie"
        out.append(f"| {k} | {s_tr} | **{s_te}** | {c} | {f(v.get('p'), 4)} | {f(v.get('p_holm'), 4)} | "
                   f"{null_of(k, v)} | {b} | {pos} |")
    return out + [""]


def main() -> None:
    utr = load("train", "units.json")
    ute = load("test", "units.json")
    dec = load("test", "decisions.json")
    ban = load("test", "BANANA50.json")
    h8tr, h8te = load("train", "H8b.json"), load("test", "H8b.json")
    nltr, nlte = load("train", "NaibbeL.json"), load("test", "NaibbeL.json")
    man = load("test", "manifest.json")
    L = ["# SUMMARY_S2 — seria 2 (wygenerowane przez `tools/make_report_s2.py`, nie edytować ręcznie)", "",
         f"Etap TEST: {man['finished_utc']}, commit przy uruchomieniu `{man['git_head_at_run'][:7]}`, "
         f"SHA-256 rejestracji `{man['prereg_sha256'][:12]}…`, czas {man['runtime_s']} s. "
         f"Etap TRAIN: {man['train_manifest']['finished_utc']} (`{man['train_manifest']['git_head_at_run'][:7]}`).",
         "", "## 1. P1–P5 w korpusach (TEST rozstrzyga; TRAIN = ocena w próbie)", "",
         "E — iloraz częstości znacznika na krawędzi do częstości we wnętrzu tych samych wierszy (znacznik wybrany na "
         "TRAIN); U — MI pozycja–glif po odjęciu biasu / H(glif); R — MI przez granicę wiersza / MI wewnątrz wiersza; "
         "ΔLL — zysk log2-wiarygodności modelu z przekształceniem krawędzi. Pozytywny = próg efektu + p Holma < 0,01 + "
         "NULL-SHUF p > 0,05 (+ BANANA-50 dla VMS i LAT-DIPL).", ""]
    L += corpus_table(utr, ute, "VMS", ban["VMS"], dec["per_corpus"]["VMS"])
    L += corpus_table(utr, ute, "LAT-DIPL", ban["LAT-DIPL"], dec["per_corpus"]["LAT-DIPL"])
    for c in POOLED[1:]:
        L += corpus_table(utr, ute, c, None, dec["per_corpus"][c])
    # descriptive
    L += ["## 2. Cechy opisowe (TEST)", "", "| korpus | cecha | E / R | przedział | p | NULL / uwagi |", "|---|---|---|---|---|---|"]
    for c in ("VMS",) + POOLED:
        for fname, v in ute[c]["descriptive"].items():
            if fname == "explicit_line_end_division_share":
                L.append(f"| {c} | udział wierszy z jawnym łącznikiem na końcu | {f(v, 3)} | — | — | — |")
                continue
            if "undefined" in v:
                L.append(f"| {c} | {fname} | nieokreślone | — | — | {v['undefined'][:50]} |")
            elif fname == "P4-nohyph":
                L.append(f"| {c} | P4 bez par po łączniku | R = {f(v['R'])} | {ci(v['R_ci'])} | {f(v['p'], 4)} | "
                         f"{v['n_across']} par |")
            else:
                L.append(f"| {c} | {fname} | E = {f(v['E'], 2)} ({v['k_pos']}/{v['n_pos']}) | {ci(v['E_ci'])} | "
                         f"{f(v['p'], 4)} | — |")
    L.append("")
    # comparison
    L += ["## 3. Czy efekty VMS są wyjątkowe? (R5.4)", ""]
    for ref in ("REF-LAT", "REF-ALL"):
        r = dec[ref]
        L += [f"### {ref} ({len(r['units'])} jednostek: rękopisy kwalifikujące się + korpusy zbiorcze)", "",
              "| test | S_VMS | klasa | jednostek | najsilniejsza jednostka odniesienia (estymata; granica; pozytywna) | "
              "min / mediana / max estymat | jednostki ≥ VMS i pozytywne |", "|---|---|---|---|---|---|---|"]
        for k in TESTS:
            v = r["per_test"][k]
            if "strongest_reference" not in v:
                L.append(f"| {k} | {f(v['S_VMS'])} | {v['class']} | 0 | — | — | — |")
                continue
            b = v["strongest_reference"]
            q = v["reference_points_quantiles"]
            L.append(f"| {k} | {f(v['S_VMS'], 3)} | **{v['class']}** | {v['n_reference_units']} | {b['unit']} "
                     f"({f(b['point'], 3)}; {f(b['bound'], 3)}; {f(b['positive'])}) | {f(q[0], 3)} / {f(q[1], 3)} / "
                     f"{f(q[2], 3)} | {', '.join(v['units_at_least_as_strong_and_positive'][:6]) or '—'} |")
        L += ["", f"Wyjątkowy: {r['n_WYJĄTKOWY']}, niewyjątkowy: {r['n_NIEWYJĄTKOWY']}, nierozstrzygnięty: "
              f"{r['n_NIEROZSTRZYGNIĘTY']} → werdykt reguły R5.4: **{r['verdict']}**.", "",
              "Dla P4 S = −R (większe = silniejsze zerowanie).", ""]
    # H8b
    L += ["## 4. H8b — informacja pozycyjna z wygładzaniem przez wycofanie (R5.5)", "",
          "| korpus | G TRAIN (w próbie) | **G TEST** [przedział] | p | średnia nulla | OOV TEST |", "|---|---|---|---|---|---|"]
    for c in h8te:
        L.append(f"| {c} | {f(h8tr[c]['G'], 4)} | **{f(h8te[c]['G'], 4)}** {ci(h8te[c]['G_ci'])} | {f(h8te[c]['p'], 4)} | "
                 f"{f(h8te[c]['null_mean'], 4)} | {f(h8te[c]['oov_rate_test'], 3)} |")
    d8 = dec["H8b"]
    L += ["", f"Kryterium VMS: G ≥ 0,05, dolna granica > 0, p < 0,01, G ≥ 2 × max(LAT-P, NAI-P, NAI-R) = "
          f"{f(2 * d8['max_control_G'], 4)}, NULL-SHUF p > 0,05 ({f(d8['NULL-SHUF_p'], 3)}), BANANA-50 "
          f"{'zaliczona' if d8['banana50_passes'] else 'niezaliczona'} → **{'POZYTYWNY' if d8['positive'] else 'NEGATYWNY'}**.", ""]
    # Naibbe-L
    L += ["## 5. Naibbe-L (R5.7)", "", "Reguły krawędzi z VMS TRAIN:", "",
          "| krawędź | tokenów | λ (bez zmian, dopisanie, podmiana) | najczęstsze dopisywane | najczęstsze podmieniające |",
          "|---|---|---|---|---|"]
    for k, v in nlte["rules_from_VMS_TRAIN"].items():
        L.append(f"| {k} | {v['n_edge']} | {v['lambda']} | {v['top_pi'][:4]} | {v['top_rho'][:4]} |")
    L += ["", "| efekt | NAI-L TRAIN | **NAI-L TEST** | p | odtworzony (próg VMS) |", "|---|---|---|---|---|"]
    rep = dec["Naibbe-L"]["reproduces"]
    for hyp in ("H1a", "H1b", "H1c"):
        L.append(f"| {hyp} | E = {f(nltr['H1'][hyp]['E'], 2)} | **E = {f(nlte['H1'][hyp]['E'], 2)}** | "
                 f"{f(nlte['H1'][hyp]['p'], 4)} | {f(rep.get(hyp)) if hyp in rep else 'raport'} |")
    for w in ("first", "last"):
        L.append(f"| H3-{w} | U = {f(nltr['H3'][w]['U'], 4)} | **U = {f(nlte['H3'][w]['U'], 4)}** | "
                 f"{f(nlte['H3'][w]['p'], 4)} | raport |")
    h = nlte["H4"]
    L.append(f"| H4 | R = {f(nltr['H4']['R'])} | **R = {f(h['R'])} {ci(h['R_ci'])}, MI_w = {f(h['mi_within'], 4)}** | "
             f"{f(h['p'], 4)} | {f(rep['H4'])} |")
    for k in ("H12a", "H12b"):
        L.append(f"| {k} | ΔLL = {f(nltr['H12'][k]['dLL'])} | **ΔLL = {f(nlte['H12'][k]['dLL'])} "
                 f"{ci(nlte['H12'][k]['dLL_ci'])}** | {f(nlte['H12'][k]['p'], 4)} | {f(rep[k])} |")
    L += ["", "| statystyka globalna | NAI-R | NAI-L | zmiana względna | ≤ 5% | VMS |", "|---|---|---|---|---|---|"]
    vms_g = nlte["global_stats"]["VMS (paragraph text, all folios)"]
    for k, v in nlte["fit_preserved"].items():
        if k == "all_ok":
            continue
        L.append(f"| {k} | {f(v['NAI-R'], 4)} | {f(v['NAI-L'], 4)} | {f(v['rel_change'], 4)} | {f(v['ok'])} | "
                 f"{f(vms_g[k], 4)} |")
    L += ["", f"Dopasowanie globalne zachowane: **{f(dec['Naibbe-L']['fit_preserved'])}**.", ""]
    # BANANA-50
    L += ["## 6. BANANA-50 (R5.6)", "", "| korpus | test | ziaren | p < 0,05 | p < 0,01 | min p | mediana p | zaliczona (≤ 5) |",
          "|---|---|---|---|---|---|---|---|"]
    for c, d in ban.items():
        for k, v in d.items():
            L.append(f"| {c} | {k} | {v['n_seeds']} | {v['n_p_below_0.05']} | {v['n_p_below_0.01']} | {f(v['min_p'], 4)} | "
                     f"{f(v['median_p'], 3)} | {f(v['passes'])} |")
    L += ["", "H1a serii 1 według tej reguły (post hoc, reguła przyjęta po obejrzeniu E1): "
          f"{dec['H1a_post_hoc']['banana50']['n_p_below_0.05']}/50 ziaren p < 0,05 → kontrola "
          f"{'zaliczona' if dec['H1a_post_hoc']['banana50']['passes'] else 'niezaliczona'}.", ""]
    L += exploratory_section()
    (S2 / "SUMMARY_S2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    per_manuscript(ute, utr)
    manuscripts_table()
    print(f"wrote {S2 / 'SUMMARY_S2.md'} and {S2 / 'PER_MANUSCRIPT.md'}")


def exploratory_section() -> list[str]:
    ex = S2 / "exploratory"
    need = ["E4_null_shuf_50.json", "E5_p4_stable_units.json", "E6_vms_percentiles.json", "E7_length_by_position.json"]
    for n in need:
        if not (ex / n).exists():
            raise FileNotFoundError(ex / n)
    e4, e5, e6, e7 = (json.loads((ex / n).read_text(encoding="utf-8")) for n in need)
    L = ["## 7. Analizy eksploracyjne E4–E7 (NIE pre-rejestrowane, po etapie TEST; nie zmieniają żadnej decyzji)", "",
         "**E4 — NULL-SHUF z 50 ziarnami** (VMS; testy, których kontrola z jednym ziarnem nie przeszła):", "",
         "| test | ziaren p < 0,05 | p < 0,01 | mediana p | średnia statystyki | 95. percentyl statystyki |",
         "|---|---|---|---|---|---|"]
    for k, v in e4.items():
        L.append(f"| {k} | {v['n_p_below_0.05']}/{v['n_seeds']} | {v['n_p_below_0.01']} | {f(v['median_p'], 3)} | "
                 f"{f(v['stat_mean'], 4)} | {f(v['stat_q95'], 4)} |")
    L += ["", f"**E5 — P4 tylko w jednostkach z MI wewnątrz wiersza ≥ 0,05 bita:** {e5['n_with_mi_within_ge_0.05']} z "
          f"{e5['n_units'] - 1} jednostek; R < 0,5 w {e5['n_R_below_0.5']}, górna granica przedziału R < 0,8 w "
          f"**{e5['n_R_ci_upper_below_0.8']}**; kwantyle R (5/25/50/75/95%): "
          f"{' / '.join(f(x, 2) for x in e5['R_quantiles'])}. VMS: R = {f(e5['VMS']['R'], 3)} {ci(e5['VMS']['R_ci'])}.",
          "", "**E6 — położenie VMS w rozkładzie 96 rękopisów (TEST):**", "",
          "| test | S_VMS | mediana rękopisów | odsetek rękopisów słabszych niż VMS | rękopisów pozytywnych | najsilniejsze rękopisy |",
          "|---|---|---|---|---|---|"]
    for k in TESTS:
        v = e6[k]
        if not v.get("n"):
            L.append(f"| {k} | — | — | — | — | brak kwalifikujących się |")
            continue
        tops = "; ".join(f"{t['unit']} ({f(t['S'], 3)}{', ' + t['marker'] if t.get('marker') else ''})"
                         for t in v["top_units"][:3])
        L.append(f"| {k} | {f(v['S_VMS'], 3)} | {f(v['median_units'], 3)} | {f(v['share_units_below_VMS'], 3)} "
                 f"(n = {v['n']}) | {v['n_units_positive']} | {tops} |")
    jp = e6["joint_profile"]
    L += ["", "Profil łączny — w ilu z 7 testów rękopis osiąga wartość VMS: "
          + ", ".join(f"{k} testów: {v} rękopisów" for k, v in jp["distribution_of_counts"].items())
          + f". Najwięcej: {jp['top'][0]['unit']} ({jp['top'][0]['content']}) — {jp['top'][0]['n_tests_at_or_above_VMS']} "
            f"({', '.join(jp['top'][0]['tests'])}).", "",
          "**E7 — długość tokenu i udział tokenów jednoglifowych wg pozycji (TEST):**", "",
          "| korpus | pozycja | średnia długość | udział 1-glifowych | n |", "|---|---|---|---|---|"]
    for c, d in e7.items():
        for pos, v in d.items():
            L.append(f"| {c} | {pos} | {f(v['mean_len'], 3)} | {f(v['share_len1'], 3)} | {v['n']} |")
    return L + [""]


def per_manuscript(ute: dict, utr: dict) -> None:
    from analysis import diplomatic as D
    reg = D.registry()
    L = ["# PER_MANUSCRIPT — wyniki TEST dla każdego kwalifikującego się rękopisu (wygenerowane)", "",
         "Kolumny: w. = wiersze TEST o ≥ 3 tokenach; estymata TEST [przedział z wierszy]; `*` = efekt pozytywny w rękopisie (próg + p Holma < 0,01 w "
         "rodzinie 7 testów rękopisu, 6 gdy P2 nieokreślone + NULL-SHUF p > 0,05). P2 tylko dla rękopisów z ≥ 10 wierszami początkowymi akapitu "
         "w TRAIN i TEST.", "",
         "| rękopis | jęz. | w. | P1-sel E (znacznik) | P2-sel E | P3-first U | P3-last U | P4 R | P5a ΔLL | P5b ΔLL | "
         "P1-abbr E |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    ms_units = sorted((k for k in ute if k in reg), key=lambda m: (reg[m].lang, m))
    for m in ms_units:
        t = ute[m]["tests"]
        cells = []
        for k in TESTS:
            v = t[k]
            if "undefined" in v:
                cells.append("—")
                continue
            star = "*" if v.get("positive_wo_banana") else ""
            if k in ("P1-sel", "P2-sel"):
                cells.append(f"{f(v['E'], 2)}{star} (`{v['marker']}`) {ci(v['E_ci'])}" if k == "P1-sel"
                             else f"{f(v['E'], 2)}{star} (`{v['marker']}`)")
            elif k.startswith("P3"):
                cells.append(f"{f(v['U'], 3)}{star}")
            elif k == "P4":
                cells.append(f"{f(v['R'], 2)}{star} {ci(v['R_ci'])}")
            else:
                cells.append(f"{f(v['dLL'], 3)}{star}")
        ab = ute[m]["descriptive"].get("P1-abbr: last grapheme abbreviated (L)", {})
        abs_ = f"{f(ab['E'], 2)}" if "E" in ab else "—"
        n_lines = t["P3-first"].get("lines", "—")
        L.append(f"| {m} ({reg[m].shelfmark}, {reg[m].century}. w.) | {reg[m].lang} | {n_lines} | "
                 + " | ".join(cells) + f" | {abs_} |")
    (S2 / "PER_MANUSCRIPT.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def manuscripts_table() -> None:
    """results/series2/MANUSCRIPTS.md: every manuscript considered, from data/controls/diplomatic/manuscripts.csv."""
    import csv
    from analysis.paths import CONTROLS
    rows = list(csv.DictReader(open(CONTROLS / "diplomatic" / "manuscripts.csv", encoding="utf-8")))
    sets = lambda r: ", ".join(x for x, ok in ((  # noqa: E731
        {"lat": "LAT", "ita": "ITA", "ibr": "IBR", "fra": "FRA", "deu": "DEU"}.get(r["lang"], r["lang"]) + "-DIPL",
        r["primary_1415"] == "1"), ("MED-DIPL", r["med"] == "1")) if ok)
    L = ["# MANUSCRIPTS — rękopisy serii 2 (wygenerowane z `data/controls/diplomatic/manuscripts.csv`)", "",
         f"Rozpatrzonych: {len(rows)}; włączonych: {sum(r['included'] == '1' for r in rows)}. Metadane (wiek, typ, gatunek, "
         "treść) pochodzą ze źródeł; `lines` = wiersze tekstu użyte (wszystkie długości).", "",
         "## Włączone", "",
         "| id | instytucja, sygnatura | wiek / data | język | gatunek / typ wg źródła | treść | wiersze | strony | zbiory | "
         "zbiór danych (licencja) | link |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in rows if r["included"] == "1"), key=lambda r: (r["lang"], r["ms"])):
        date = r["century"] + ". w." + (f" ({r['date'][:40]})" if r["date"] else "")
        L.append(f"| {r['ms']} | {r['shelfmark']} | {date} | {r['lang']} | {r['genre'][:40]} / {r['type']} | "
                 f"{r['content'][:110]} | {r['lines']} | {r['pages']} | {sets(r)} | {r['source']} ({r['license'][:12]}) | "
                 f"{r['link'] or ('https://doi.org/10.5281/zenodo.5793616 (' + r['folder'] + ')' if r['source'] == 'ReF' else '—')} |")
    L += ["", "## Wyłączone (z powodem)", "", "| id | sygnatura | wiek | typ | powód |", "|---|---|---|---|---|"]
    for r in sorted((r for r in rows if r["included"] != "1"), key=lambda r: r["ms"]):
        L.append(f"| {r['ms']} | {r['shelfmark']} | {r['century']} | {r['type']} | {r['reason']} |")
    (S2 / "MANUSCRIPTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
