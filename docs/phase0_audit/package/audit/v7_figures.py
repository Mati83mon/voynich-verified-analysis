"""V7. Figures for the visual-verification report."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import RESULTS  # noqa: E402
from audit.figures import BLUE, ORANGE, AQUA, GRAY, SURFACE, INK, INK2, GRID, style  # noqa: E402

IMG = Path(__file__).resolve().parents[1] / "data" / "beinecke" / "img"
FIG = RESULTS / "figures"


def fig_counts():
    t = json.loads((RESULTS / "v6_visual_table.json").read_text())
    pages = ["f108r", "f112v", "f114v", "f115r", "f115v"]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), facecolor=SURFACE)
    style(ax)
    for i, f in enumerate(pages[::-1]):
        r = t[f]
        y = i
        ax.plot([0.5, r["raw_tokens"]], [y, y], color=GRID, linewidth=2, zorder=1)
        ax.scatter([r["image_word_blobs"]], [y + 0.12], s=70, color=BLUE, marker="s", edgecolor=SURFACE, linewidth=2, zorder=3)
        ax.scatter([r["raw_ytedy"]], [y - 0.12], s=70, color=ORANGE, marker="o", edgecolor=SURFACE, linewidth=2, zorder=3)
        ax.scatter([r["raw_tokens"]], [y - 0.12], s=70, facecolor=SURFACE, edgecolor=ORANGE, linewidth=2, marker="o", zorder=3)
        ax.scatter([0.6], [y + 0.12], s=70, color=AQUA, marker="^", edgecolor=SURFACE, linewidth=1.5, zorder=3)
        ax.text(r["raw_ytedy"], y - 0.36, f"{r['raw_ytedy']}", ha="center", fontsize=8, color=INK2)
        ax.text(r["image_word_blobs"], y + 0.3, f"{r['image_word_blobs']}", ha="center", fontsize=8, color=INK2)
    ax.set_xscale("symlog", linthresh=1)
    ax.set_xlim(0, 3000)
    ax.set_yticks(range(len(pages)))
    ax.set_yticklabels([f"{f}  ({t[f]['repo_image']})" for f in pages[::-1]], fontsize=9, color=INK)
    ax.set_xlabel("liczba (skala log.)", color=INK2, fontsize=9)
    ax.scatter([], [], color=ORANGE, marker="o", label="„ytedy” w pliku _raw.txt (LLM)")
    ax.scatter([], [], facecolor=SURFACE, edgecolor=ORANGE, marker="o", label="wszystkie słowa w pliku _raw.txt")
    ax.scatter([], [], color=BLUE, marker="s", label="wszystkie słowa zmierzone na skanie Beinecke")
    ax.scatter([], [], color=AQUA, marker="^", label="„ytedy” na skanie = ZL3b = IT2a = FSG = Takahashi (0)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=8, labelcolor=INK)
    ax.set_title("Strony receptur: „ytedy” w plikach LLM przekracza liczbę wszystkich słów na stronie",
                 loc="left", color=INK, fontsize=11.5, pad=44)
    fig.tight_layout()
    fig.savefig(FIG / "fig4_recipe_pages_counts.png", dpi=160, facecolor=SURFACE)
    plt.close(fig)


def fig_controls():
    z = RESULTS / "visual" / "zoom"
    panels = [
        (z / "f26r_top.jpg", "f26r (page-052) — ZL3b l.2: …chedy YTEDY dy…; l.4: …cheos YTEDY qokedy YTEDY…  → 4× ytedy widoczne"),
        (z / "f81v_L12-14_ytedy_ytedy.jpg", "f81v (page-149), l.13: ykeshey dchsed YTEDY YTEDY dar …  — jedyne „ytedy ytedy” w MS; ZL3b/IT2a je notują"),
        (z / "f115v_yshedy_L19.jpg", "f115v (page-205), l.19: YSHEDY qokeedy lxor xoiin … — jedyne yshedy na stronach receptur"),
        (z / "f75r_L10-16.jpg", "f75r (page-136), l.13: pchedy keedy QOKEDY | QOKEDY QOKEDY QOKEDY qokain — najdłuższa seria w MS (4×), zanotowana"),
    ]
    imgs = [cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB) for p, _ in panels]
    heights = [im.shape[0] / im.shape[1] for im in imgs]
    fig, axes = plt.subplots(len(imgs), 1, figsize=(10, 10 * sum(heights) * 1.0 + 1.6),
                             gridspec_kw={"height_ratios": heights}, facecolor=SURFACE)
    for ax, im, (_, cap) in zip(axes, imgs, panels):
        ax.imshow(im)
        ax.set_axis_off()
        ax.set_title(cap, loc="left", fontsize=8.5, color=INK)
    fig.suptitle("Kontrole pozytywne: gdy słowo lub powtórzenie jest na skanie, transliteracje EVA je zapisują",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig5_positive_controls.jpg", dpi=120, facecolor=SURFACE, pil_kwargs={"quality": 85})
    plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    fig_counts()
    fig_controls()


if __name__ == "__main__":
    main()
