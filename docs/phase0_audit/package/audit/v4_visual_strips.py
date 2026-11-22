"""V4. Cut Beinecke full-resolution pages into numbered line strips for visual inspection.
Line positions come from the glyph-agnostic line detector of V3 (no transcription is used)."""
from __future__ import annotations

import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.v3_image_metrics import IMG, WORK_W, ink_mask, lines_of  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "visual" / "strips"


def strips(folio: str, per_strip: int = 5, x_from: float = 0.04, x_to: float = 0.985, halves: bool = False) -> list[Path]:
    OUT.mkdir(parents=True, exist_ok=True)
    full = cv2.imread(str(IMG / f"{folio}.jpg"))
    if full is None:
        raise FileNotFoundError(folio)
    s = full.shape[1] / WORK_W
    mask = ink_mask(folio)
    (_, _, _, _), pitch, peaks = lines_of(mask)
    ys = [int(p * s) for p in peaks]
    P = int(pitch * s)
    x0, x1 = int(x_from * full.shape[1]), int(x_to * full.shape[1])
    paths = []
    for k in range(0, len(ys), per_strip):
        grp = ys[k:k + per_strip]
        top, bot = max(0, grp[0] - int(0.75 * P)), min(full.shape[0], grp[-1] + int(0.75 * P))
        crop = full[top:bot, x0:x1].copy()
        for i, y in enumerate(grp):
            cv2.putText(crop, str(k + i + 1), (5, y - top + 12), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 220), 3)
        parts = [crop] if not halves else [crop[:, : crop.shape[1] // 2 + 60], crop[:, crop.shape[1] // 2 - 60:]]
        for j, part in enumerate(parts):
            p = OUT / f"{folio}_L{k + 1:02d}-{k + len(grp):02d}{'' if not halves else 'ab'[j]}.jpg"
            cv2.imwrite(str(p), part, [cv2.IMWRITE_JPEG_QUALITY, 70])
            paths.append(p)
    return paths


if __name__ == "__main__":
    for f in sys.argv[1:]:
        for p in strips(f):
            print(p)
