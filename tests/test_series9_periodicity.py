"""Series 9, plan 1 (R13 §B): unit tests and synthetic control tests of the column-IC periodicity test.
Synthetic data only (no calibration plaintext statistic, no VMS statistic)."""
from __future__ import annotations

import numpy as np
import pytest

from calibration import protocol_s9_p1 as P1
from methods import periodicity as PD

ALPHA = list("abcdefghilmnopqrstuvxyz")


def _plain(n_par: int, seed: int) -> list[list[list[str]]]:
    rng = np.random.default_rng(seed)
    T = np.random.default_rng(5).dirichlet(np.full(len(ALPHA), 0.15), size=len(ALPHA))
    a = 0
    paras = []
    for _ in range(n_par):
        para = []
        for _ in range(int(rng.integers(6, 12))):
            line = []
            for _ in range(int(rng.integers(6, 11))):
                w = []
                for _ in range(int(rng.integers(2, 8))):
                    a = int(rng.choice(len(ALPHA), p=T[a]))
                    w.append(ALPHA[a])
                line.append("".join(w))
            para.append(line)
        paras.append(para)
    return paras


def _brute_ic_col(sym, pos, p):
    tot = 0.0
    N = len(sym)
    for c in range(p):
        col = [s for s, q in zip(sym, pos) if q % p == c]
        n = len(col)
        if n < 2:
            continue
        f = np.bincount(col)
        tot += n / N * float((f * (f - 1)).sum()) / (n * (n - 1))
    return tot


def test_ic_profile_matches_brute_force():
    rng = np.random.default_rng(1)
    sym = rng.integers(0, 6, size=400)
    pos = np.arange(400)
    prof = PD.ic_profile(sym, pos, 6, p_max=8)
    for p in range(1, 9):
        assert prof[p - 1] == pytest.approx(_brute_ic_col(list(sym), list(pos), p))


def test_build_stream_drops_unk_and_empty_lines():
    ps = PD.build_stream([[["ab", "?", "c"], ["?"]], [["de"]]], "U1")
    assert ps.n_tokens == 3 and len(ps.sym) == 5 and len(ps.line_first) == 2
    assert list(ps.line_para) == [0, 1]
    ps2 = PD.build_stream([[["chedy", "shol"]]], "U2")
    assert len(ps2.sym) == len(["ch", "e", "d", "y", "sh", "o", "l"])


def test_positions_reset_per_paragraph_and_line():
    ps = PD.build_stream(_plain(4, 2), "U1")
    st = PD._starts(ps.tok_len, np.arange(len(ps.tok_len)))
    pc, pw = PD.positions(ps, "C", st), PD.positions(ps, "W", st)
    first_sym_of_line = np.searchsorted(ps.tok_of_sym, ps.line_first)
    assert (pw[first_sym_of_line] == 0).all()
    starts_par = first_sym_of_line[np.r_[True, ps.line_para[1:] != ps.line_para[:-1]]]
    assert (pc[starts_par] == 0).all() and (pc >= pw).all()


def test_shuffle_keeps_line_totals_and_edges():
    ps = PD.build_stream(_plain(3, 3), "U1")
    st0 = PD._starts(ps.tok_len, np.arange(len(ps.tok_len)))
    rng = np.random.default_rng(0)
    for variant in PD.VARIANTS:
        st = PD.shuffled_starts(ps, variant, rng)
        pos = PD.positions(ps, "W", st)
        for li in range(len(ps.line_first)):
            toks = np.arange(ps.line_first[li], ps.line_last[li] + 1)
            m = np.isin(ps.tok_of_sym, toks)
            assert sorted(pos[m]) == list(range(int(ps.tok_len[toks].sum())))
        if variant == "W":
            assert (st[ps.line_first] == st0[ps.line_first]).all()
            assert (st[ps.line_last] == st0[ps.line_last]).all()
    assert (PD.shuffled_starts(ps, "C", np.random.default_rng(9)) != st0).any()


def test_encipher_keeps_structure_and_mono_is_bijection():
    plain = _plain(3, 4)
    for c in PD.CIPHERS + PD.CIPHERS_X:
        enc = PD.encipher(plain, ALPHA, c, np.random.default_rng(1))
        assert [[[len(t) for t in ln] for ln in p] for p in enc] == [[[len(t) for t in ln] for ln in p] for p in plain]
    enc = PD.encipher(plain, ALPHA, "C-MONO", np.random.default_rng(1))
    m = {}
    for p0, p1 in zip(plain, enc):
        for l0, l1 in zip(p0, p1):
            for a, b in zip("".join(l0), "".join(l1)):
                assert m.setdefault(a, b) == b
    assert len(set(m.values())) == len(m)


def test_vigenere_key_restarts_per_paragraph_but_not_for_x():
    plain = [[["aaaa", "aaa"]], [["aaaaaaa"]]]
    enc = PD.encipher(plain, ALPHA, "C-VIG-3", np.random.default_rng(2))
    assert "".join(enc[0][0]) == "".join(enc[1][0])
    enc_x = PD.encipher(plain, ALPHA, "C-VIG-3-X", np.random.default_rng(2))
    s0, s1 = "".join(enc_x[0][0]), "".join(enc_x[1][0])
    assert s1 == s0[1:] + s0[1]                     # the key continues at letter 7 = 1 (mod 3)


def test_vigenere_detected_by_variant_c_mono_not():
    plain = _plain(40, 6)
    vig = PD.build_stream(PD.encipher(plain, ALPHA, "C-VIG-7", np.random.default_rng(3)), "U1")
    r = PD.test_stream(vig, "C", "test|vig", n_null=60)
    assert r["p_at_max"] % 7 == 0 and r["D"] > r["D_null_max"] and r["p_value"] == pytest.approx(1 / 61)
    mono = PD.build_stream(PD.encipher(plain, ALPHA, "C-MONO", np.random.default_rng(3)), "U1")
    rm = PD.test_stream(mono, "C", "test|mono", n_null=60)
    assert rm["p_value"] > 0.05 and rm["D"] < r["D"]


def test_alberti_line_reset_detected_by_w_not_by_c():
    plain = _plain(40, 7)
    ps = PD.build_stream(PD.encipher(plain, ALPHA, "C-ALB-W", np.random.default_rng(4)), "U1")
    rw = PD.test_stream(ps, "W", "test|albw|W", n_null=60)
    rc = PD.test_stream(ps, "C", "test|albw|C", n_null=60)
    assert rw["p_at_max"] == 23 and rw["p_value"] == pytest.approx(1 / 61)
    assert rc["p_value"] > 0.05


def test_kasiski_finds_period_of_repeated_block():
    rng = np.random.default_rng(0)
    block = rng.integers(0, 20, size=12)
    sym = np.tile(block, 50)
    k = PD.kasiski(sym, 20)
    assert k["K_argmax"] in (2, 3, 4, 6, 12) and k["K"][12] == pytest.approx(12.0)


def _cipher_row(cipher, lang, det_c, det_w):
    variants = ["C"] if cipher.endswith("-X") else ["C", "W"]
    reps = []
    for r in range(P1.N_REP):
        reps.append({"r": r + 1, "C": {"detected": r < det_c},
                     **({"W": {"detected": r < det_w}} if "W" in variants else {})})
    return {"kind": "cipher", "cipher": cipher, "lang": lang, "variants": variants, "reps": reps}


def _rows(vig_det=20, albw_det=20, mono_det=0, null_hit=None):
    rows = []
    for lang in P1.LANGS:
        for c in PD.CIPHERS + PD.CIPHERS_X:
            if c.startswith("C-VIG"):
                rows.append(_cipher_row(c, lang, vig_det, 0))
            elif c == "C-ALB-W":
                rows.append(_cipher_row(c, lang, 0, albw_det))
            elif c == "C-MONO":
                rows.append(_cipher_row(c, lang, mono_det, mono_det))
            else:
                rows.append(_cipher_row(c, lang, 0, 0))
    for t in P1.FIXED:
        row = {"kind": "fixed", "text": t}
        for u in PD.UNITS:
            row[u] = {v: {"detected": null_hit == (t, u, v), "p_value": 0.5} for v in PD.VARIANTS}
        rows.append(row)
    return rows


def test_evaluate_calibration_rules():
    ok = P1.evaluate_calibration(_rows())
    assert sorted(ok["passing_pairs"]) == [("C", "U1"), ("C", "U2"), ("W", "U1"), ("W", "U2")]
    low = P1.evaluate_calibration(_rows(vig_det=17))
    assert sorted(low["passing_pairs"]) == [("W", "U1"), ("W", "U2")]
    fp = P1.evaluate_calibration(_rows(mono_det=2))
    assert fp["passing_pairs"] == []
    nh = P1.evaluate_calibration(_rows(null_hit=("NAI-L", "U2", "W")))
    assert ("W", "U2") not in nh["passing_pairs"] and ("W", "U1") in nh["passing_pairs"]
    with pytest.raises(RuntimeError):
        P1.evaluate_calibration([r for r in _rows() if r.get("text") != "NAI-R"])


def test_evaluate_vms_holm_and_replication():
    cal = {"passing_pairs": [("C", "U1"), ("W", "U1")]}
    rows = [{"kind": "vms", "translit": "ZL3b", "variant": "C", "units": "U1", "p_value": 1 / 201},
            {"kind": "vms", "translit": "ZL3b", "variant": "W", "units": "U1", "p_value": 0.4},
            {"kind": "vms", "translit": "IT2a", "variant": "C", "units": "U1", "p_value": 0.01},
            {"kind": "vms", "translit": "IT2a", "variant": "W", "units": "U1", "p_value": 0.01}]
    ev = P1.evaluate_vms(cal, rows)
    assert ev["pairs"]["C|U1"]["p_Holm_ZL3b"] == pytest.approx(2 / 201)
    assert ev["pairs"]["C|U1"]["positive"] and not ev["pairs"]["W|U1"]["positive"] and ev["H-P_positive"]
    assert P1.evaluate_vms({"passing_pairs": []}, rows) == {"applied": False, "H-P_positive": False}


def test_jobs_and_labels():
    jobs = P1.cipher_jobs()
    assert len(jobs) == len(PD.CIPHERS) * 5 + len(PD.CIPHERS_X) * 5 + len(P1.FIXED)
    assert len({P1.job_label(j) for j in jobs}) == len(jobs)
    assert P1.null_label("C-VIG-3-LAT-1", "U1", "C") == "R13|P1|null|C-VIG-3-LAT-1|U1|C"
