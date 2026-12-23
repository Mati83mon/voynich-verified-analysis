"""Series 24 pilot (before registration R28; no VMS data is read): every new configuration (80) generates one
TRAIN-size and one TEST-size sample on the REP pool and one C1 pair on the TGT pool without error; pool sizes.
Output: docs/s24_proposal/pilot.json. Run: PYTHONHASHSEED=0 python -m docs.s24_proposal.pilot  (from the repo root)"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from analysis.stats import rng_for  # noqa: E402
from methods import s24_languages as S  # noqa: E402

_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        _CTX = S.Ctx16()
    return _CTX


def job(label):
    t0 = time.time()
    cfg = S.by_label()[label]
    for part in ("train", "test"):
        name = f"PILOT24|{label}|{part}"
        S.sample(cfg, ctx(), part, "s17rep", rng_for(name), name)
    name = f"PILOT24|{label}|pair"
    S.pseudo_pair(cfg, ctx(), rng_for(name), name, "s17tgt")
    return label, round(time.time() - t0, 1)


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    labels = [c.label for c in S.new_grid()]
    with mp.get_context("fork").Pool(2) as pool:
        res = list(pool.imap(job, labels, chunksize=2))
    out = {"what": "series-24 pilot, generation only, no VMS", "pools": S.describe(), "n_configs": len(res),
           "errors": 0, "slowest": sorted(([lb, t] for lb, t in res), key=lambda x: -x[1])[:5]}
    (ROOT / "docs" / "s24_proposal" / "pilot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")
    print(out["n_configs"], out["slowest"])


if __name__ == "__main__":
    main()
