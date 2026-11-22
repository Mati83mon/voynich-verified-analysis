"""Static figures for the report (PNG, light surface). Palette: reference categorical slots 1-3
(validated all-pairs: CVD dE >= 9.2, normal-vision dE >= 24.0); aqua < 3:1 contrast -> every figure
carries direct labels / legend and the same numbers appear as tables in the report."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import RESULTS  # noqa: E402

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GRAY = "#8a8984"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
FIG = RESULTS / "figures"


def style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_claims():
    d = json.loads((RESULTS / "a2_frequency_claims.json").read_text())
    keep = ["ytedy tokens (whole MS)", "ytol tokens", "chedy tokens", "dar tokens", "yt- prefixed tokens",
            "ar tokens in astronomical sections (A+Z+C)", "ytain tokens in astro section", "ytol tokens in astro section",
            "yshedy tokens in zodiac section", "yshedy tokens (whole MS, 'approx. 200')", "bigram 'othey yshedy'",
            "ytedy tokens in recipe section S (claimed dominant)"]
    label = {"ytedy tokens (whole MS)": "ytedy (cały MS)", "ytol tokens": "ytol", "chedy tokens": "chedy",
             "dar tokens": "dar", "yt- prefixed tokens": "prefiks yt-", "ar tokens in astronomical sections (A+Z+C)": "ar w sekcji astro",
             "ytain tokens in astro section": "ytain w astro", "ytol tokens in astro section": "ytol w astro",
             "yshedy tokens in zodiac section": "yshedy w zodiaku", "yshedy tokens (whole MS, 'approx. 200')": "yshedy (cały MS)",
             "bigram 'othey yshedy'": "bigram othey yshedy", "ytedy tokens in recipe section S (claimed dominant)": "ytedy w recepturach"}
    rows = [r for r in d["claims"] if r["claim"] in keep]
    rows.sort(key=lambda r: keep.index(r["claim"]))
    fig, ax = plt.subplots(figsize=(8.6, 5.6), facecolor=SURFACE)
    style(ax)
    y = list(range(len(rows)))[::-1]
    floor = 0.5
    for yi, r in zip(y, rows):
        claimed = r["claimed"] if r["claimed"] is not None else r["LLM files 108r-116v"]
        real = max(r["ZL3b"], floor)
        ax.plot([real, claimed], [yi, yi], color=GRID, linewidth=2, zorder=1)
        ax.scatter([claimed], [yi], s=64, color=ORANGE, edgecolor=SURFACE, linewidth=2, zorder=3, marker="o")
        ax.scatter([real], [yi], s=64, color=BLUE, edgecolor=SURFACE, linewidth=2, zorder=3, marker="s")
        ax.text(claimed * 1.25, yi, f"{claimed:,}".replace(",", " "), va="center", fontsize=8.5, color=INK2)
        ax.text(real / 1.3, yi, f"{r['ZL3b']}", va="center", ha="right", fontsize=8.5, color=INK2)
    ax.set_xscale("log")
    ax.set_xlim(0.2, 30000)
    ax.set_yticks(y)
    ax.set_yticklabels([label[r["claim"]] for r in rows], color=INK, fontsize=9)
    ax.set_xlabel("liczba wystąpień (skala log; 0 wykreślone jako 0.5)", color=INK2, fontsize=9)
    ax.scatter([], [], color=ORANGE, marker="o", s=50, label="twierdzenie w repozytorium")
    ax.scatter([], [], color=BLUE, marker="s", s=50, label="ZL3b (niezależna transliteracja)")
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False, fontsize=8.5, labelcolor=INK)
    ax.set_title("Liczby z repozytorium vs rzeczywisty tekst (ZL3b)", loc="left", color=INK, fontsize=12, pad=26)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_claims_vs_real.png", dpi=160, facecolor=SURFACE)
    plt.close(fig)


def fig_fidelity():
    d = json.loads((RESULTS / "a1_transcription_fidelity.json").read_text())
    groups = [("IT2a — druga ludzka\ntransliteracja (kontrola +)", [r["cos"] for r in d["positive_control"]], BLUE, "s"),
              ("inne folio tej samej\nsekcji (kontrola −)", [r["cos"] for r in d["negative_control"]], GRAY, "D"),
              ("pliki *_raw.txt z LLM\n(repozytorium)", [r["cos"] for r in d["files"] if r.get("n_tokens")], ORANGE, "o")]
    fig, ax = plt.subplots(figsize=(8.6, 4.2), facecolor=SURFACE)
    style(ax)
    import random
    rng = random.Random(0)
    for i, (name, vals, col, mk) in enumerate(groups):
        ys = [i + rng.uniform(-0.18, 0.18) for _ in vals]
        ax.scatter(vals, ys, s=34, color=col, edgecolor=SURFACE, linewidth=1.2, marker=mk, alpha=0.9, zorder=3)
        m = sum(vals) / len(vals)
        ax.plot([m, m], [i - 0.3, i + 0.3], color=INK, linewidth=2, zorder=4)
        ax.text(m, i + 0.36, f"średnia {m:.2f}", ha="center", fontsize=8.5, color=INK2)
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([g[0] for g in groups], fontsize=9, color=INK)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.6, 2.7)
    ax.set_xlabel("podobieństwo kosinusowe do tekstu deklarowanego folio w ZL3b (1 = identyczne)", color=INK2, fontsize=9)
    ax.set_title("Czy „surowe transkrypcje” z repozytorium odpowiadają manuskryptowi?", loc="left", color=INK, fontsize=12)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_transcription_fidelity.png", dpi=160, facecolor=SURFACE)
    plt.close(fig)


def fig_entropy():
    d = json.loads((RESULTS / "a5_entropy_ngrams.json").read_text())["table"]
    fam = {}
    for k in d:
        if k.startswith("VMS") and "shuffle" not in k:
            fam[k] = ("Voynich (ZL3b / IT2a)", BLUE, "s")
        elif k.startswith("Naibbe"):
            fam[k] = ("szyfr Naibbe", AQUA, "^")
        elif k.startswith(("Latin", "Italian")):
            fam[k] = ("łacina / włoski", ORANGE, "o")
        else:
            fam[k] = ("generatory zerowe", GRAY, "D")
    short = {"VMS ZL3b (all)": "VMS", "VMS Currier A": "VMS A", "VMS Currier B": "VMS B", "VMS IT2a (all)": "",
             "Latin medieval prose": "łac. średniow.", "Latin Apicius (recipes)": "Apicius (receptury)",
             "Latin Pliny NH16 (botany)": "Pliniusz", "Latin medieval stem5 (telegraphic proxy)": "łac. 'telegraficzna'",
             "Italian Dante": "Dante", "Random chars (VMS letter+length dist.)": "losowe znaki",
             "Monkey typing, Li 1992 (VMS letters)": "monkey typing", "VMS word-shuffle (bag-of-words)": "VMS przetasowany"}
    fig, ax = plt.subplots(figsize=(8.6, 5.2), facecolor=SURFACE)
    style(ax)
    seen = set()
    for k, v in d.items():
        name, col, mk = fam[k]
        ax.scatter(v["h2"], v["MI_excess"], s=70, color=col, edgecolor=SURFACE, linewidth=2, marker=mk, zorder=3,
                   label=name if name not in seen else None)
        seen.add(name)
        lab = short.get(k, "")
        off = {"monkey typing": (-4, -14), "losowe znaki": (-60, 8), "VMS A": (-40, -4), "VMS": (8, 6), "VMS przetasowany": (8, -14)}.get(lab, (6, 4))
        if lab:
            ax.annotate(lab, (v["h2"], v["MI_excess"]), xytext=off, textcoords="offset points", fontsize=8, color=INK2)
    nb = [v for k, v in d.items() if k.startswith("Naibbe")]
    ax.annotate("Naibbe ×4", (sum(v["h2"] for v in nb) / 4, min(v["MI_excess"] for v in nb)), xytext=(70, 14),
                textcoords="offset points", fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.set_xlabel("h2 — warunkowa entropia znaku H(cₙ | cₙ₋₁) [bit]", color=INK2, fontsize=9)
    ax.set_ylabel("zależność słowo→słowo ponad tasowanie [bit]", color=INK2, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
    ax.set_title("Profil statystyczny: Voynich leży przy szyfrze Naibbe, nie przy łacinie", loc="left", color=INK, fontsize=12)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_entropy_profile.png", dpi=160, facecolor=SURFACE)
    plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    fig_claims()
    fig_fidelity()
    fig_entropy()


if __name__ == "__main__":
    main()
