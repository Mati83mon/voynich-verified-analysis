#!/usr/bin/env bash
# Series 11 (registration R15, R15_SERIES11.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree. No network access is needed.
# Every job is cached in results/series11/cache/; with the cache the run takes minutes, without it (delete the directory)
# several hours on 2 cores (coverage simulation and the 1000-seed calibration dominate).
# The apply stage refuses to run unless results/series11/coverage.json and calibration.json are committed and unchanged.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series11 --all --workers 2
