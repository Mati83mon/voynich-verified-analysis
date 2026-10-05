#!/usr/bin/env bash
# Series 9 (registration R13, R13_SERIES9.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree. No network access is needed (all inputs are in data/ and third_party/).
# Decoder runs, periodicity tests and MDL segmentations are cached in results/series9/cache/; delete that directory for a
# cold run (sum of the cached run times: about 3.4 CPU-hours for the phase-0.5 audit, i.e. about 1.7 hours on 2 cores,
# about 28 CPU-minutes for plan 1, about 6 minutes for plan 5 and seconds for plan 3a).
# Stages that depend on committed results (plans after phase 0.5, p1_vms after p1_cal, quire_test after quire_train)
# check that those files are committed and unchanged; a cached re-run rewrites them byte-identically.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series9 --all --workers 2
