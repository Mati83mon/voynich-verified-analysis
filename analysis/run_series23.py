"""Series 23 runner (registration R27, R27_SERIES23.md): surrogate models of VMS (part A) and two literature claims
(part B).

    python -m analysis.run_series23 --stage surrogates   # part A: 6 models x 40 TEST-size samples, VMS TEST features
    python -m analysis.run_series23 --stage literature   # part B: E->S and Delta on VMS (all, A, B), IT2a, pools
    python -m analysis.run_series23 --stage report       # SUMMARY_S23.md, decisions-free description

Gate as in series 8-22: the registration commit must be a strict ancestor of the commit that added this file, the
registration text a byte prefix of the current file, code directories clean, data hashes intact.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from analysis import run_series8 as R8  # noqa: E402
from analysis.paths import RESULTS, ROOT, verify_hashes  # noqa: E402
from analysis.run_all import git, log  # noqa: E402
from analysis.stats import rng_for  # noqa: E402

PREREG = ROOT / "R27_SERIES23.md"
OUT = RESULTS / "series23"
N_SAMPLES = 40
FIVE = ("F2", "F4", "F8", "F16", "F19")
LINEFX = ("F11", "F12")
H20 = tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18, 19))
POOL_MAX = {"E_to_S": 0.506, "delta": 0.0015}
N_BOOT = 200
_CTX = None
_SUR = None


def ctx():
    global _CTX
    if _CTX is None:
        from methods import s16_mechanisms as M
        _CTX = M.Ctx16()
    return _CTX


def sur():
    global _SUR
    if _SUR is None:
        from methods import s23_models as A
        _SUR = A.Surrogates(ctx().train)
    return _SUR


def check_gate() -> dict:
    return R8.check_gate("analysis/run_series23.py", PREREG)


def require_committed(rel: str, what: str) -> None:
    if not (ROOT / rel).exists() or not git("log", "--format=%H", "--", rel):
        raise RuntimeError(f"{what} ({rel}) is not committed")
    if git("status", "--porcelain", "--", rel).strip():
        raise RuntimeError(f"{what} ({rel}) has uncommitted changes")


def _job(spec):
    from methods import s20_features as F
    model, r = spec
    name = f"R27|{model}|{r}"
    rng = rng_for(name)
    toks = sur().stream(model, ctx().n["test"], rng)
    c = ctx().finish(toks, rng, name, "test")
    return spec, F.features(c, name)


def stage_surrogates(workers: int) -> dict:
    from analysis import s13_codicology as K13
    from analysis.controls import vms
    from methods import s16_mechanisms as M16
    from methods import s20_features as F
    from methods import s23_models as A
    specs = [(m, r) for m in A.MODELS for r in range(N_SAMPLES)]
    with mp.get_context("fork").Pool(workers) as pool:
        res = list(pool.imap(_job, specs, chunksize=2))
    feats: dict = {m: [] for m in A.MODELS}
    for (m, _r), f in res:
        feats[m].append(f)
    split = json.loads(M16.SPLIT.read_text(encoding="utf-8"))
    x = F.features(K13.subcorpus(vms("all", "ZL3b-n.txt"), split["test"], "VMS:ZL3b:test"), "R27|VMS|ZL3b|test")
    out = {"vms_test": x, "models": {}}
    for m in A.MODELS:
        rows = feats[m]
        rng_ = {k: [min(f[k] for f in rows), max(f[k] for f in rows)] for k in H20}
        inside = {k: rng_[k][0] <= x[k] <= rng_[k][1] for k in H20}
        out["models"][m] = {"ranges": rng_, "inside": inside, "n_inside_H20": sum(inside.values()),
                            "medians": {k: float(np.median([f[k] for f in rows])) for k in H20}}
    interp = {}
    for k in FIVE + LINEFX:
        if out["models"]["A3"]["inside"][k]:
            interp[k] = "gramatyka słowa"
        elif out["models"]["A4"]["inside"][k]:
            interp[k] = "słownik"
        elif out["models"]["A5"]["inside"][k]:
            interp[k] = "zależność sąsiednich słów"
        else:
            interp[k] = "poza tymi modelami"
    out["interpretation"] = interp
    R8.dump(OUT / "surrogates.json", out)
    log(f"surrogates: inside counts {[(m, out['models'][m]['n_inside_H20']) for m in A.MODELS]}; interpretation {interp}")
    return out


def _vms_lines(corpus) -> tuple[list, list]:
    from analysis.corpus import UNK
    from methods.s16_mechanisms import units
    lines, words = [], []
    for ln in corpus.lines:
        cur = []
        for t in ln.tokens:
            if t == UNK:
                if len(cur) >= 1:
                    lines.append(cur)
                cur = []
                continue
            u = units(t)
            cur.append(u)
            words.append(u)
        if cur:
            lines.append(cur)
    return lines, words


def stage_literature(workers: int) -> dict:
    require_committed("results/series23/surrogates.json", "surrogates stage")
    from analysis.controls import vms
    from methods import s23_models as A
    pil = R8.load(ROOT / "docs" / "s23_proposal" / "pilot.json")
    out = {"pools": {k: {"E_to_S": v["E_to_S"]["rate"], "delta": v["delta"]["delta"], "delta_ci95": v["delta"]["ci95"]}
                     for k, v in pil.items() if isinstance(v, dict)}, "vms": {}}
    for tr, fn in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        full = vms("all", fn)
        parts = {"all": full}
        if tr == "ZL3b":
            parts["A"] = full.filter(lambda ln: ln.language == "A", "VMS:A")
            parts["B"] = full.filter(lambda ln: ln.language == "B", "VMS:B")
        for p, c in parts.items():
            lines, words = _vms_lines(c)
            es = A.e_to_s(lines)
            d = A.delta_direction(words, N_BOOT if tr == "ZL3b" else 0, rng_for(f"R27|delta|{tr}|{p}"))
            out["vms"][f"{tr}:{p}"] = {"E_to_S": es, "delta": d}
            log(f"literature {tr}:{p}: E->S {es['rate']:.3f}, delta {d['delta']:.4f} {d['ci95']}")
    v = out["vms"]["ZL3b:all"]
    out["replication"] = {
        "E_to_S": bool(v["E_to_S"]["rate"] > POOL_MAX["E_to_S"]),
        "delta": bool(v["delta"]["delta"] > 0 and v["delta"]["ci95"][0] > 0 and v["delta"]["delta"] > POOL_MAX["delta"])}
    R8.dump(OUT / "literature.json", out)
    return out


def _f(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def stage_report(workers: int) -> dict:
    require_committed("results/series23/surrogates.json", "surrogates stage")
    require_committed("results/series23/literature.json", "literature stage")
    from methods import s23_models as A
    s = R8.load(OUT / "surrogates.json")
    lit = R8.load(OUT / "literature.json")
    man = R8.load(OUT / "manifest.json")
    L = ["# SUMMARY_S23 — seria 23: modele zastępcze VMS i dwa twierdzenia z literatury (generowane przez "
         "`analysis/run_series23.py --stage report`)", "",
         f"Rejestracja `R27_SERIES23.md` (commit {man['registration_commit'][:7]}) → kod (commit {man['code_commit'][:7]}). "
         "Seria 23 nie zawiera próby odczytu i nie ma decyzji o mechanizmie.", "",
         "## 1. Część A — które cechy VMS TEST leżą w zakresie 40 próbek modelu", "",
         "| cecha | VMS TEST | " + " | ".join(A.MODELS) + " |", "|---|---|" + "---|" * len(A.MODELS)]
    for k in H20:
        cells = []
        for m in A.MODELS:
            r = s["models"][m]["ranges"][k]
            mark = "**w**" if s["models"][m]["inside"][k] else ("↑" if s["vms_test"][k] > r[1] else "↓")
            cells.append(f"{mark} [{_f(r[0])}; {_f(r[1])}]")
        L.append(f"| {k} | {_f(s['vms_test'][k])} | " + " | ".join(cells) + " |")
    L += ["", "„**w**” — VMS w zakresie; „↑” — VMS powyżej zakresu; „↓” — poniżej.", "",
          "| model | cech H20 w zakresie (z 17) |", "|---|---|"]
    L += [f"| {m} | {s['models'][m]['n_inside_H20']} |" for m in A.MODELS]
    L += ["", "**Interpretacja wg R27 §4:**", ""]
    L += [f"- {k}: {v}" for k, v in s["interpretation"].items()]
    L += ["", "## 2. Część B — E→S i Δ", "", "| korpus | E→S | Δ (bity/symbol) | przedział 95% |", "|---|---|---|---|"]
    for k, v in lit["vms"].items():
        ci = v["delta"]["ci95"]
        L.append(f"| VMS {k} | {_f(v['E_to_S']['rate'])} | {_f(v['delta']['delta'], 4)} | "
                 f"{'—' if ci is None else _f(ci[0], 4) + ' – ' + _f(ci[1], 4)} |")
    for k, v in lit["pools"].items():
        ci = v["delta_ci95"]
        L.append(f"| pula {k} | {_f(v['E_to_S'])} | {_f(v['delta'], 4)} | {_f(ci[0], 4)} – {_f(ci[1], 4)} |")
    L += ["", f"Replikacja E→S (R27 §5): {'potwierdzona' if lit['replication']['E_to_S'] else 'niepotwierdzona'}; "
          f"replikacja Δ: {'potwierdzona' if lit['replication']['delta'] else 'niepotwierdzona'}.", ""]
    m = s["models"]
    pred = [
        ("1", "A3 odtwarza F2, F4 i F19", all(m["A3"]["inside"][k] for k in ("F2", "F4", "F19"))),
        ("2", "A3 nie odtwarza F16 ani F8", not m["A3"]["inside"]["F16"] and not m["A3"]["inside"]["F8"]),
        ("3", "A4 nie odtwarza F16", not m["A4"]["inside"]["F16"]),
        ("4", "A5 nie odtwarza F16", not m["A5"]["inside"]["F16"]),
        ("5", "E→S VMS > 0,506", lit["replication"]["E_to_S"]),
        ("6", "replikacja Δ potwierdzona", lit["replication"]["delta"])]
    L += ["## 3. Przewidywania R27 §6", "", "| nr | przewidywanie | ocena |", "|---|---|---|"]
    L += [f"| {a} | {b} | {'trafione' if c else 'chybione'} |" for a, b, c in pred]
    (OUT / "SUMMARY_S23.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    R8.dump(OUT / "predictions.json", {a: {"text": b, "hit": bool(c)} for a, b, c in pred})
    return {}


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-m", "analysis.run_series23", *sys.argv[1:]])
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("surrogates", "literature", "report"), required=True)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    gate = check_gate()
    verify_hashes()
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = R8.load(man_path) if man_path.exists() else {"stages": {}}
    man.update({**gate, "python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()})
    fns = {"surrogates": stage_surrogates, "literature": stage_literature, "report": stage_report}
    t0 = time.time()
    head = git("rev-parse", "HEAD")
    log(f"=== stage {a.stage}")
    fns[a.stage](a.workers)
    man["stages"][a.stage] = {"finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                              "runtime_s": round(time.time() - t0, 1), "head_at_start": head}
    R8.dump(man_path, man)


if __name__ == "__main__":
    main()
