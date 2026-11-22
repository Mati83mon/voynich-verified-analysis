#!/usr/bin/env python3
"""Run the complete independent audit end-to-end.

Usage:
    VOYNICH_REPO=/path/to/voynich-morphemic-decryption python3 run_all.py

Fails fast if the audited repository path or any input file is missing.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit import (a1_transcription_fidelity, a2_frequency_claims, a3_dictionary_coverage,  # noqa: E402
                   a4_semantic_tests, a5_entropy_ngrams, a6_morphology_oos, a7_zipf_bayes,
                   a8_repo_tests_mutation, figures, gen_naibbe, v1_page_mapping, v2_interlinear,
                   v3_image_metrics, v4_visual_strips, v5_zoom, v6_visual_table, v7_figures)
from audit.common import RESULTS, repo_root  # noqa: E402

STEPS = [
    ("gen_naibbe", gen_naibbe.main),
    ("a1_transcription_fidelity", a1_transcription_fidelity.main),
    ("a2_frequency_claims", a2_frequency_claims.main),
    ("a3_dictionary_coverage", a3_dictionary_coverage.main),
    ("a4_semantic_tests", a4_semantic_tests.main),
    ("a5_entropy_ngrams", a5_entropy_ngrams.main),
    ("a6_morphology_oos", a6_morphology_oos.main),
    ("a7_zipf_bayes", a7_zipf_bayes.main),
    ("a8_repo_tests_mutation", a8_repo_tests_mutation.main),
    ("figures", figures.main),
    # visual verification on Beinecke scans (requires data/beinecke/img, see fetch_beinecke.py)
    ("v1_page_mapping", lambda: v1_page_mapping.main(range(40, 215))),
    ("v2_interlinear", v2_interlinear.main),
    ("v3_image_metrics", v3_image_metrics.main),
    ("v4_visual_strips", lambda: [v4_visual_strips.strips(f, per_strip=7) for f in ("f108r", "f112v", "f114v", "f115r", "f115v")]),
    ("v5_zoom", v5_zoom.make_all),
    ("v6_visual_table", v6_visual_table.main),
    ("v7_figures", v7_figures.main),
]


def main() -> None:
    repo = repo_root()
    import subprocess
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    log = {"audited_repo": str(repo), "audited_commit": commit, "steps": {}}
    for name, fn in STEPS:
        t0 = time.time()
        fn()
        log["steps"][name] = round(time.time() - t0, 2)
        print(f"[ok] {name} ({log['steps'][name]} s)")
    (RESULTS / "run_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(f"results in {RESULTS}")


if __name__ == "__main__":
    main()
