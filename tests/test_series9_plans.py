"""Series 9, plans 5 and 3a (R13 §C, §D): structural tests of the quire split and synthetic tests of the unit
inventories and the 3a gate. No series-1 statistic and no VMS morph count is computed here."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from analysis.split import load_split
from methods import quire_split as QS
from methods import unit_inventories as UI
from methods import verbose_decoder as VD


# ------------------------------------------------------------------------------------------------------------------
# plan 5: quire split
# ------------------------------------------------------------------------------------------------------------------
def test_quire_split_rule_and_determinism():
    a, b = QS.make(), QS.make()
    assert a == b
    fs = load_split()
    universe = set(fs["train"]) | set(fs["test"])
    assert set(a["train"]) | set(a["test"]) == universe and not set(a["train"]) & set(a["test"])
    fq = QS.folio_quires()
    assert {fq[f] for f in a["train"]} == set(a["quires_train"])
    assert {fq[f] for f in a["test"]} == set(a["quires_test"])
    assert not set(a["quires_train"]) & set(a["quires_test"])
    total = a["train_tokens"] + a["test_tokens"]
    assert a["train_share"] >= QS.THRESHOLD
    last = a["quires_train"][-1]
    assert a["train_tokens"] - a["quire_tokens"][last] < QS.THRESHOLD * total     # the crossing quire is the last one
    assert a["quire_order"][:len(a["quires_train"])] == a["quires_train"]
    assert total == 19_136 + 15_690                                                 # all readable paragraph tokens


def test_compare_decisions():
    s1 = {h: {"positive": True} for h in QS.CENTRAL}
    s1["H5a"] = {"positive": False}
    s1["H10"] = {"laws": {"L1": {"specific_to_VMS": True}}}
    s1["H2"] = {"H1a": {"unexplained_by_published_Naibbe": False}}
    s9 = {h: {"positive": h != "H11"} for h in QS.CENTRAL}
    s9["H5a"] = {"positive": True}
    s9["H10"] = {"laws": {"L1": {"specific_to_VMS": False}}}
    s9["H2"] = {"H1a": {"unexplained_by_published_Naibbe": False}}
    c = QS.compare_decisions(s1, s9)
    assert c["central_n"] == 7 and c["central_replicated"] == 6
    assert not c["per_hypothesis"]["H5a"]["replicates"] and not c["per_hypothesis"]["H5a"]["central"]
    assert c["H10_specific_to_VMS"]["L1"] == {"series1": True, "quire": False}
    s9["H11"] = {"positive": False, "not_computable": True}
    c2 = QS.compare_decisions(s1, s9)
    assert c2["central_n"] == 6 and c2["central_replicated"] == 6 and c2["central_not_computable"] == ["H11"]
    assert c2["per_hypothesis"]["H11"]["replicates"] is None


# ------------------------------------------------------------------------------------------------------------------
# plan 3a: unit inventories
# ------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("tok,inv,expect", [
    ("qokaiin", "U3", ["q", "o", "k", "aiin"]), ("chaiiin", "U3", ["ch", "aiiin"]), ("daiir", "U3", ["d", "aiir"]),
    ("okain", "U3", ["o", "k", "ain"]), ("dair", "U3", ["d", "air"]), ("diin", "U3", ["d", "iin"]),
    ("qokaiin", "U2", ["q", "o", "k", "a", "i", "i", "n"]), ("cthy", "U2", ["cth", "y"]),
    ("shckhey", "U2", ["sh", "ckh", "e", "y"]), ("chol", "U1", ["c", "h", "o", "l"])])
def test_units(tok, inv, expect):
    assert UI.units(tok, inv) == expect
    assert len(UI.encode(tok, inv)) == len(expect)


def test_encoding_is_injective_on_units():
    toks = ["chedy", "shedy", "qokaiin", "okaiin", "daiin", "cthaiin", "ckhy", "ain", "aiin", "iin"]
    for inv in UI.INVENTORIES:
        enc = [UI.encode(t, inv) for t in toks]
        assert len(set(enc)) == len(set(toks))


def test_mdl_splits_only_at_unit_boundaries():
    rng = np.random.default_rng(0)
    pre = ["qok", "ch", "sh", "ok", "d"]
    suf = ["aiin", "ey", "edy", "ol", "ar", "aiiin"]
    toks = [pre[int(rng.integers(0, 5))] + suf[int(rng.integers(0, 6))] for _ in range(3000)]
    enc = [UI.encode(t, "U3") for t in toks]
    mdl = VD.MDLSeg(Counter(enc))
    seg = mdl.fit(1)
    inv = {v: k for k, v in UI._CODE["U3"].items()}
    for t, s in seg.items():
        if s != "U":
            left = "".join(inv.get(c, c) for c in t[:s])
            full = "".join(inv.get(c, c) for c in t)
            boundaries = np.cumsum([len(u) for u in UI.units(full, "U3")])
            assert len(left) in set(boundaries.tolist())


def test_gate_rule():
    rows = []
    for inv, vms_n, cal in (("U1", 1500, 600), ("U2", 700, 600), ("U3", 721, 600)):
        for t in UI.VMS_TEXTS:
            rows.append({"text": t, "inventory": inv, "n_morphs": vms_n})
        for k, t in enumerate(UI.CAL_TEXTS):
            rows.append({"text": t, "inventory": inv, "n_morphs": cal - 10 * k})
    g = UI.evaluate_gate(rows)
    assert g["opened"] == ["U2"]
    assert g["per_inventory"]["U3"]["limit"] == pytest.approx(720.0)
    with pytest.raises(RuntimeError):
        UI.evaluate_gate(rows[1:])
