"""Create the frozen TRAIN / TEST split of manuscript folios.

Unit of the split: physical folio side (f67v1 and f67v2 go together as f67v).
Strata: (IVTFF $I section, $L Currier language) of the folio's first page in ZL3b.
Inside each stratum the folios are sorted, shuffled with random.Random(SEED) and the first
n // 2 go to TEST, the rest to TRAIN. The result is written once to data/split/folio_split.json;
re-running refuses to overwrite a different split.

Run:  python -m tools.make_split
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.corpus import load_ivtff  # noqa: E402
from analysis.paths import SPLIT_FILE, sha256, RAW  # noqa: E402

SEED = 1912  # year Wilfrid Voynich acquired the manuscript; chosen before any analysis


def build() -> dict:
    zl = load_ivtff("ZL3b-n.txt", units="P")
    first_meta: dict[str, tuple[str, str]] = {}
    for ln in zl.lines:
        first_meta.setdefault(ln.folio, (ln.section, ln.language))
    strata: dict[str, list[str]] = defaultdict(list)
    for folio, (sec, lang) in first_meta.items():
        strata[f"{sec}/{lang}"].append(folio)
    rng = random.Random(SEED)
    train, test = [], []
    per_stratum = {}
    for key in sorted(strata):
        fol = sorted(strata[key], key=lambda f: (int(f[1:-1]), f[-1]))
        rng.shuffle(fol)
        k = len(fol) // 2
        test.extend(fol[:k])
        train.extend(fol[k:])
        per_stratum[key] = {"n": len(fol), "test": k, "train": len(fol) - k}
    order = lambda f: (int(f[1:-1]), f[-1])  # noqa: E731
    return {"seed": SEED, "unit": "folio side (IVTFF page stem, f67v1+f67v2 -> f67v)",
            "strata": "(section $I, Currier language $L) of the folio's first page in ZL3b",
            "source": "data/raw/ZL3b-n.txt", "source_sha256": sha256(RAW / "ZL3b-n.txt"),
            "per_stratum": per_stratum,
            "train": sorted(train, key=order), "test": sorted(test, key=order)}


def main() -> None:
    split = build()
    if SPLIT_FILE.exists():
        old = json.loads(SPLIT_FILE.read_text(encoding="utf-8"))
        if old["train"] != split["train"] or old["test"] != split["test"]:
            raise RuntimeError("existing split differs from a fresh build; refusing to overwrite a frozen split")
        print("split unchanged:", len(split["train"]), "train /", len(split["test"]), "test folios")
        return
    SPLIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    SPLIT_FILE.write_text(json.dumps(split, indent=1) + "\n", encoding="utf-8")
    print("written", SPLIT_FILE, len(split["train"]), "train /", len(split["test"]), "test folios")


if __name__ == "__main__":
    main()
