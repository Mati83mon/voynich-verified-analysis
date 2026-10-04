"""Series 9, plan 5 (R13 §C): TRAIN/TEST split by quire instead of by folio.

Quires come from the $Q variable of the ZL3b page headers. Quire labels are put in a random permutation (`R13|QUIRE`)
and assigned to TRAIN in that order while TRAIN holds < 55% of the readable paragraph-text tokens (the quire that
crosses the threshold goes to TRAIN); the rest is TEST. The folio universe is that of `data/split/folio_split.json`.
"""
from __future__ import annotations

import json
import re
from collections import Counter

from analysis.controls import vms
from analysis.corpus import UNK
from analysis.paths import DATA, RAW, require, sha256
from analysis.stats import rng_for
from analysis.split import load_split

QUIRE_FILE = DATA / "split" / "quire_split.json"
THRESHOLD = 0.55
SEED_LABEL = "R13|QUIRE"
CENTRAL = ("H1a", "H1b", "H1c", "H4", "H11", "H12a", "H12b")
_HDR = re.compile(r"^<(f\d+[rv])\d*>\s*<!(.*)>")
_Q = re.compile(r"\$Q=(\w+)")


def folio_quires(translit: str = "ZL3b-n.txt") -> dict[str, str]:
    """folio side -> quire, in reading order; every page of a folio side must carry the same quire."""
    out: dict[str, str] = {}
    for line in require(RAW / translit).read_text(encoding="utf-8", errors="replace").splitlines():
        m = _HDR.match(line)
        if not m:
            continue
        q = _Q.search(m.group(2))
        if not q:
            raise ValueError(f"page header without $Q: {line[:60]}")
        if out.setdefault(m.group(1), q.group(1)) != q.group(1):
            raise ValueError(f"folio {m.group(1)} has pages in different quires")
    return out


def make() -> dict:
    fq = folio_quires()
    folio_split = load_split()
    universe = set(folio_split["train"]) | set(folio_split["test"])
    missing = universe - set(fq)
    if missing:
        raise ValueError(f"folios without quire: {sorted(missing)}")
    full = vms("all")
    tok = Counter()
    for ln in full.lines:
        if ln.folio in universe:
            tok[ln.folio] += sum(1 for t in ln.tokens if t != UNK)
    order_folios = [f for f in fq if f in universe]
    quires = sorted({fq[f] for f in order_folios})
    perm = [quires[int(i)] for i in rng_for(SEED_LABEL).permutation(len(quires))]
    q_tok = Counter()
    for f in order_folios:
        q_tok[fq[f]] += tok[f]
    total = sum(q_tok.values())
    train_q, test_q, n_train = [], [], 0
    for q in perm:
        if n_train < THRESHOLD * total:
            train_q.append(q)
            n_train += q_tok[q]
        else:
            test_q.append(q)
    return {"seed_label": SEED_LABEL, "unit": "quire ($Q of the ZL3b page headers)", "threshold": THRESHOLD,
            "source": "data/raw/ZL3b-n.txt", "source_sha256": sha256(RAW / "ZL3b-n.txt"),
            "quire_order": perm, "quire_tokens": dict(sorted(q_tok.items())), "quires_train": train_q,
            "quires_test": test_q, "train_tokens": n_train, "test_tokens": total - n_train,
            "train_share": n_train / total,
            "train": [f for f in order_folios if fq[f] in train_q], "test": [f for f in order_folios if fq[f] in test_q]}


def load_or_create() -> dict:
    new = make()
    if QUIRE_FILE.exists():
        old = json.loads(QUIRE_FILE.read_text(encoding="utf-8"))
        if old != new:
            raise RuntimeError("data/split/quire_split.json differs from the deterministic construction")
        return old
    QUIRE_FILE.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return new


def compare_decisions(s1: dict, s9: dict) -> dict:
    """Replication = the same decision category (positive / not positive) as in series 1."""
    per = {}
    for h, v in s1.items():
        if isinstance(v, dict) and "positive" in v and h in s9:
            if s9[h].get("not_computable"):                 # R13 D3: neither replication nor its absence
                per[h] = {"series1_positive": bool(v["positive"]), "quire_positive": None, "replicates": None,
                          "not_computable": True, "central": h in CENTRAL}
                continue
            per[h] = {"series1_positive": bool(v["positive"]), "quire_positive": bool(s9[h]["positive"]),
                      "replicates": bool(v["positive"]) == bool(s9[h]["positive"]), "central": h in CENTRAL}
    h10 = {law: {"series1": s1["H10"]["laws"][law]["specific_to_VMS"], "quire": s9["H10"]["laws"][law]["specific_to_VMS"]}
           for law in s1["H10"]["laws"]}
    h2 = {hyp: {"series1": s1["H2"][hyp]["unexplained_by_published_Naibbe"],
                "quire": s9["H2"][hyp]["unexplained_by_published_Naibbe"]} for hyp in s1["H2"]}
    central = {h: per[h] for h in CENTRAL}
    comparable = {h: v for h, v in central.items() if v["replicates"] is not None}
    return {"per_hypothesis": per, "central": central,
            "central_replicated": sum(v["replicates"] for v in comparable.values()), "central_n": len(comparable),
            "central_not_computable": [h for h, v in central.items() if v["replicates"] is None],
            "H10_specific_to_VMS": h10, "H2_unexplained_by_Naibbe": h2}
