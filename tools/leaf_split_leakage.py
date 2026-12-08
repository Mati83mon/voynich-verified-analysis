"""Exploratory (after series 12, not registered): how many physical leaves of the VMS have their recto and verso in
different parts of the frozen TRAIN/TEST split (unit = folio side). Input for the series-13 proposal."""
from __future__ import annotations

import json
import re

from analysis.paths import ROOT
from analysis.split import load_split

OUT = ROOT / "results" / "series12" / "exploratory" / "leaf_split_leakage.json"


def main() -> None:
    s = load_split()
    leaves: dict[str, dict[str, list[str]]] = {}
    for part in ("train", "test"):
        for page in s[part]:
            m = re.fullmatch(r"f(\d+)([rv])", page)
            if m is None:
                raise ValueError(f"unexpected page id {page!r}")
            leaves.setdefault(m.group(1), {"train": [], "test": []})[part].append(page)
    split_leaves = sorted((k for k, v in leaves.items() if v["train"] and v["test"]), key=int)
    out = {"split_unit": json.loads((ROOT / "data/split/folio_split.json").read_text(encoding="utf-8"))["unit"],
           "n_pages": sum(len(v) for v in s.values()), "n_leaves": len(leaves),
           "n_leaves_split_across_train_test": len(split_leaves),
           "n_leaves_only_train": sum(1 for v in leaves.values() if v["train"] and not v["test"]),
           "n_leaves_only_test": sum(1 for v in leaves.values() if v["test"] and not v["train"]),
           "split_leaves": [{"leaf": f"f{k}", **leaves[k]} for k in split_leaves],
           "note": "bifolium (conjugate-leaf) level not computed: the repository has no quire map"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in out.items() if k != "split_leaves"})


if __name__ == "__main__":
    main()
