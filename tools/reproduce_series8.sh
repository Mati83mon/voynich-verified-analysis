#!/usr/bin/env bash
# Series 8 (registration R12, R12_VERBOSE_CRIB.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree. No network access is needed (all inputs are in data/ and third_party/).
# Decoder runs and crib computations are cached in results/series8/cache/; delete that directory for a cold run
# (about 6 CPU-hours, i.e. about 3 hours on 2 cores).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series8 --stage calibrate --workers 2
python -m analysis.run_series8 --stage vms --workers 2
python -m analysis.run_series8 --stage cribs --workers 2
python -m analysis.run_series8 --stage report
