#!/usr/bin/env bash
# Series 10 (registration R14, R14_SERIES10.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree. No network access is needed.
# Every DIPL-15 sample is cached in results/series10/cache/; delete that directory for a cold run (about 50 minutes for the
# calibration stage and 8 minutes for the VMS stage on 2 cores).
# The vms stage refuses to run unless results/series10/calibration.json is committed and unchanged.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series10 --all --workers 2
