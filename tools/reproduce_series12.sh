#!/usr/bin/env bash
# Series 12 (registration R16, R16_SERIES12.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, the committed series-11 cache (results/series11/cache). No network access.
# Every job is cached in results/series12/cache/; with the cache the run takes minutes, without it many hours on 2 cores.
# The validate stage needs a committed tune.json; the apply stage needs committed tune, validate, exclusion and calibration.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series12 --all --workers 2
