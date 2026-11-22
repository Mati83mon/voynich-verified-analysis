"""Generate Naibbe-cipher ciphertexts (Greshko 2025, Cryptologia, doi:10.1080/01611194.2025.2566408)
from the audit's Latin and Italian plaintexts, using the author's own reference implementation
(vendored unmodified in audit/third_party/naibbe_greshko.py, modified-MIT licence, citation required).

Deterministic: each plaintext is encrypted with a fixed random seed.
"""
from __future__ import annotations

import importlib.util
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit.common import CORPORA, NAIBBE  # noqa: E402

JOBS = {
    "naibbe_audit_latin_medieval.txt": (["latin_albertanus.txt", "latin_gesta_romanorum.txt"], 11),
    "naibbe_audit_latin_apicius.txt": (["latin_apicius.txt"], 12),
    "naibbe_audit_italian_dante.txt": (["italian_dante_commedia.txt"], 13),
}


def load_module():
    cwd = os.getcwd()
    os.chdir(NAIBBE)                      # the module reads references/naibbe_tables.csv relative to cwd
    try:
        spec = importlib.util.spec_from_file_location("naibbe_greshko", ROOT / "audit/third_party/naibbe_greshko.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        os.chdir(cwd)
    return mod


def main() -> dict:
    nb = load_module()
    stats = {}
    for out_name, (inputs, seed) in JOBS.items():
        random.seed(seed)
        lines_out = []
        for fn in inputs:
            for line in (CORPORA / fn).read_text(encoding="utf-8", errors="replace").splitlines():
                cleaned = nb.clean_line(line)
                if cleaned:
                    toks = nb.encrypt_naibbe(cleaned, nb.naibbe_tables, nb.placeholder_to_glyph,
                                             use_78=nb.USE_78_CARD_DECK)
                    lines_out.append(" ".join(toks))
        (NAIBBE / out_name).write_text("\n".join(lines_out) + "\n", encoding="utf-8")
        stats[out_name] = sum(len(l.split()) for l in lines_out)
    return stats


if __name__ == "__main__":
    print(main())
