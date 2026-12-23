"""Series 23 pilot (before registration R27; no VMS data is read anywhere in this script).

Part B metrics on the five plaintext pools of series 17 (letters; the TGT pool, words in reading order, cut into
pseudo-lines of 10 words): E->S rate and the direction index Delta (200 bootstrap resamples), plus the sanity check
that reversing every word flips the sign of Delta. Output: docs/s23_proposal/pilot.json.
Run: PYTHONHASHSEED=0 python -m docs.s23_proposal.pilot  (from the repo root)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from analysis.stats import rng_for  # noqa: E402
from controls import languages as L  # noqa: E402
from methods import s17_plaintext as P17  # noqa: E402
from methods import s23_models as A  # noqa: E402

N_BOOT = 200
LINE = 10


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise RuntimeError("run with PYTHONHASHSEED=0")
    out = {"what": "series-23 pilot, plaintext pools only (no VMS)"}
    for lang in L.LANGS:
        words = [list(w) for w in P17.pool_words(lang, "s17tgt")]
        lines = [words[i:i + LINE] for i in range(0, len(words), LINE)]
        es = A.e_to_s(lines)
        d = A.delta_direction(words, N_BOOT, rng_for(f"PILOT23|delta|{lang}"))
        dr = A.delta_direction([w[::-1] for w in words], 0, rng_for(f"PILOT23|rev|{lang}"))
        out[lang] = {"E_to_S": es, "delta": d, "delta_reversed_words": dr["delta"]}
        print(lang, round(es["rate"], 3), round(d["delta"], 4), [round(x, 4) for x in d["ci95"]], round(dr["delta"], 4),
              flush=True)
    (ROOT / "docs" / "s23_proposal" / "pilot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                               encoding="utf-8")


if __name__ == "__main__":
    main()
