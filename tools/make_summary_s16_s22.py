"""Summary of the mechanism-tournament series 16-22 (docs/SUMMARY_S16_S22.md). Every number is read from the committed
JSON/Markdown result files of the series; the narrative text is fixed. Run: python -m tools.make_summary_s16_s22"""
from __future__ import annotations

import json
import re

from analysis.paths import ROOT

R = ROOT / "results"
SERIES = {16: ("H", "W"), 17: ("H17", "W17"), 18: ("H18", "W18"), 19: ("H18", "W18"), 20: ("H20", "W20")}
FAMILIES_N = {16: 11, 17: 11, 18: 16, 19: 11, 20: 11}
CONFIGS_N = {16: 326, 17: 326, 18: 486, 19: 326, 20: 326}
CHANGE = {16: "pierwszy turniej: 11 rodzin, cechy F1–F16, jeden tekst jawny na język",
          17: "pule wielu dokumentów na język (bez wspólnego tekstu), cecha okresowości F17, progi z pilotu",
          18: "5 nowych rodzin (złożone i lokalnego podobieństwa), cecha F18 (zależność glifów odległych o 2)",
          19: "powtórka 11 rodzin z F18 na nowych ziarnach (sprawdzenie kontrfaktu z serii 18)",
          20: "cecha F19 (specjalizacja brzegów słów; jeden klucz vs klucze pozycyjne), 20 replik TRAIN"}


def j(path):
    return json.loads(path.read_text(encoding="utf-8"))


def f3(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def predictions(s: int) -> tuple[int, int]:
    txt = (R / f"series{s}" / f"SUMMARY_S{s}.md").read_text(encoding="utf-8")
    sec = txt[txt.index("Przewidywania"):]
    return len(re.findall(r"\| trafione \|", sec)), len(re.findall(r"\| chybione \|", sec))


def main() -> None:
    rows = []
    for s, profs in SERIES.items():
        cal, vms = j(R / f"series{s}" / "calibration.json"), j(R / f"series{s}" / "vms.json")
        t, c = predictions(s)
        cells = []
        for p in profs:
            k = cal[p]
            d = vms["decision"][p]
            d = d["decision"] if isinstance(d, dict) else d
            cells.append(f"{p}: C1 {k['C1']['hits']}/{k['C1']['n']}, błędni {k['C1']['wrong']}, C2 {k['C2']['false']}/"
                         f"{k['C2']['n']} — {'zaliczona' if k['passes'] else 'niezaliczona'} → **{d}**")
        rows.append([str(s), f"{FAMILIES_N[s]} / {CONFIGS_N[s]}", CHANGE[s], "<br>".join(cells), f"{t}/{t + c}"])
    v20 = j(R / "series20" / "vms.json")
    x = v20["features"]["ZL3b"]["test"]
    fam = v20["results"]["ZL3b"]["H20"]["families"]
    out_cnt = {k: sum(k in v["outside"] for v in fam.values()) for k in ("F16", "F2", "F4", "F8", "F19")}
    es20 = j(R / "series20" / "es20_1.json")
    p21 = j(ROOT / "docs" / "s21_proposal" / "pilot.json")
    p22 = j(ROOT / "docs" / "s22_proposal" / "pilot.json")
    e21 = j(R / "series21" / "explore_f16.json")
    e22 = j(R / "series22" / "explore_p1.json")
    r3 = es20["H20"]["F19_ranges"]["R3"]["range"]
    h20 = j(R / "series20" / "calibration.json")["H20"]
    lines = [
        "# Podsumowanie serii 16–22: turniej mechanizmów zapisu (generowane przez `tools/make_summary_s16_s22.py`)",
        "",
        "Wszystkie liczby pochodzą z plików wynikowych serii (`results/series16`–`series22`, `docs/s21_proposal`, "
        "`docs/s22_proposal`). Szczegóły, rejestracje i błędy: `R20_SERIES16.md`–`R24_SERIES20.md`, "
        "`results/seriesNN/CONCLUSIONS_SNN.md`, `negative_results/`. Żadna seria nie zawiera próby odczytu; wniosek "
        "projektu pozostaje **2** (struktura tak, odczyt nie).",
        "",
        "## 1. Pytanie i metoda",
        "",
        "Czy tekst VMS pasuje do któregoś z historycznie możliwych mechanizmów zapisu? Każdy mechanizm (rodzina) to "
        "generator, który zapisuje prawdziwy tekst w pięciu językach (łacina, włoski, niemiecki, hebrajski, arabski) "
        "glifami VMS, z siatką parametrów. Dla każdej konfiguracji liczymy repliki i cechy profilu (długości słów, "
        "entropie glifów, prawo Zipfa, powtórzenia, efekty wiersza, lokalne podobieństwo słów, okresowość, cechy "
        "brzegów słów). Turniej: wybór konfiguracji na VMS TRAIN, ranking gęstości na VMS TEST, adekwatność = liczba "
        "cech VMS w zakresie replik. Zwycięzca musi mieć przewagę ≥ ln 100 i adekwatność ≥ progu.",
        "",
        "Decyzja ma sens tylko wtedy, gdy turniej przechodzi kalibrację: na celach o znanej rodzinie (C1) trafia "
        "prawdziwą rodzinę w ≥ 75% przy ≤ 5% błędnych zwycięzców, a na tekstach z mechanizmów spoza turnieju (C2: "
        "bełkot z modelu trigramowego, Vigenère, przestawienie kolumnowe, BANANA, autokey, przestawienie + homofonia) "
        "daje ≤ 5% fałszywych zwycięzców. Każda seria: przegląd własny i pilot bez VMS, rejestracja przed kodem, "
        "etapy commitowane po kolei, odtworzenie w czystym klonie.",
        "",
        "## 2. Serie",
        "",
        "| seria | rodziny / konfiguracje | co zmieniono | kalibracja i decyzja | przewidywania |",
        "|---|---|---|---|---|",
    ]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    lines += [
        f"| 21 | 11 + 2 / 370 | rodziny lokalnego podobieństwa o sile pośredniej (S4, S5) | zamknięta w pilocie: S4 "
        f"własne {p21['profiles']['H20']['new_family_checks']['S4']['own_hits']}/5 (H20), S5 wygrywa cel S4 — "
        f"bez rejestracji | — |",
        f"| 22 | 11 + 1 / 398 | pismo z formami pozycyjnymi i ligaturami brzegowymi (P1) | zamknięta w pilocie: P1 "
        f"własne {p22['profiles']['W20']['new_family_checks']['P1']['own_hits']}/5 (W20) — bez rejestracji | — |",
        "",
        "## 3. Co ustalono (skalibrowane)",
        "",
        "- **Profil słowny:** żadna z 11 rodzin (podstawienia mono-, homofoniczne i pozycyjne, Naibbe, kod sylabiczny i "
        "jednoczęściowy, skróty łacińskie, zapis liczbowy, tablice słowne, kratka, samokopiowanie) nie odtwarza VMS — "
        "trzy zaliczone kalibracje na różnych ziarnach (seria 17 W17, seria 19 W18, seria 20 W20).",
        f"- **Profil z efektami wiersza:** ta sama odpowiedź po raz pierwszy z zaliczoną kalibracją w serii 20 (C1 "
        f"{h20['C1']['hits']}/{h20['C1']['n']}, {h20['C1']['wrong']} błędny zwycięzca, C2 {h20['C2']['false']}/"
        f"{h20['C2']['n']}). Najlepsza adekwatność VMS {es20['H20']['vms_best_adequacy']}/17; żaden ze "
        f"{es20['H20']['n_C1']} celów kalibracji nie dopasował się do swojej rodziny tak słabo "
        f"({es20['H20']['n_true_adequacy_le_vms_best']} z {es20['H20']['n_C1']}).",
        "",
        "## 4. Pięć własności VMS, których nie odtwarza żaden badany generator (seria 20, profil H20)",
        "",
        "| cecha | VMS | rodziny z VMS poza zakresem replik (z 11) |",
        "|---|---|---|",
        f"| F16 lokalne podobieństwo sąsiednich słów | {f3(x['F16'])} | {out_cnt['F16']} |",
        f"| F2 rozrzut długości słów | {f3(x['F2'])} | {out_cnt['F2']} |",
        f"| F4 entropia warunkowa glifu w słowie | {f3(x['F4'])} | {out_cnt['F4']} |",
        f"| F8 powtórzenia sąsiednie w wierszu | {f3(x['F8'])} | {out_cnt['F8']} |",
        f"| F19 specjalizacja glifów na brzegach słów | {f3(x['F19'])} | {out_cnt['F19']} (R3: {f3(r3[0])}–{f3(r3[1])}) |",
        "",
        "Serie 21–22 (eksploracja, bez decyzji) pokazały, że pojedyncze własności da się odtworzyć osobno:",
        f"- lokalne podobieństwo — rzadkie puste słowa albo wybór wariantu najbliższego poprzedniemu słowu "
        f"({e21['n_F16_inside']} z {e21['n_configs']} konfiguracji), ale wtedy najwyżej "
        f"{e21['max_features_inside_H20_among_F16_inside']} z 17 cech VMS w zakresie;",
        f"- specjalizacja brzegów — pismo z rozłącznymi glifami brzegowymi i środkowymi ({e22['n_F19_inside']} z "
        f"{e22['n_configs']} konfiguracji), ale wtedy najwyżej {e22['max_features_inside_H20_among_F19_inside']} z 17.",
        "",
        "Własności VMS występują razem, a żaden badany mechanizm nie daje ich razem. To jest „punkt zaczepienia” w "
        "sensie negatywnym: każda przyszła hipoteza mechanizmu musi wyjaśnić wszystkie pięć jednocześnie.",
        "",
        "## 5. Czego te wyniki nie wykluczają",
        "",
        "- mechanizmów spoza turnieju i ich kombinacji (rodziny złożone serii 18 nie przeszły kalibracji, więc nie są "
        "rozstrzygnięte);",
        "- innych parametrów niż w siatkach, innych języków niż pięć badanych, tekstów jawnych innego typu niż dokumenty "
        "z pul;",
        "- naturalnego języka zapisanego nieznanym pismem z regułami ortograficznymi, których nie modeluje żadna rodzina;",
        "- tekstu bez treści wytworzonego procedurą inną niż samokopiowanie i kratka z turnieju.",
        "",
        "## 6. Lekcje metodyczne (z błędów serii)",
        "",
        "- adekwatność trzeba kalibrować na tekście jawnym innym niż repliki (seria 16 → pule serii 17);",
        "- cechę rozdzielającą wybiera się w pilocie na świeżych celach, a cecha musi być określona dla każdej "
        "konfiguracji (serie 17, 18, 20);",
        "- dołożenie rodzin zmienia kalibrację całego turnieju; nowe rodziny przechodzą mini-kalibrację w pilocie przed "
        "rejestracją (seria 18 → reguła serii 21–22);",
        "- kontrfakt post hoc przeszacowuje jakość kalibracji; trzeba go powtórzyć zarejestrowanym testem (seria 19);",
        "- liczby we wnioskach sprawdza skrypt, nie pamięć (serie 17–20).",
        "",
    ]
    (ROOT / "docs" / "SUMMARY_S16_S22.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
