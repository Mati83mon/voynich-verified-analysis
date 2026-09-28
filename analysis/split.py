"""Access to the frozen TRAIN/TEST folio split (data/split/folio_split.json)."""
from __future__ import annotations

import json

from analysis.corpus import Corpus
from analysis.paths import SPLIT_FILE, require


def load_split() -> dict[str, list[str]]:
    s = json.loads(require(SPLIT_FILE).read_text(encoding="utf-8"))
    if set(s["train"]) & set(s["test"]):
        raise RuntimeError("TRAIN and TEST folios overlap")
    return {"train": s["train"], "test": s["test"]}


def split_corpus(corpus: Corpus, part: str) -> Corpus:
    if part not in ("train", "test", "all"):
        raise ValueError(f"part must be train/test/all, got {part!r}")
    if part == "all":
        return corpus
    folios = set(load_split()[part])
    out = corpus.filter(lambda ln: ln.folio in folios, name=f"{corpus.name}:{part}")
    if not out.lines:
        raise RuntimeError(f"no lines of {corpus.name} fall in the {part} split")
    return out
