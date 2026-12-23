#!/usr/bin/env bash
# Series 24 (registration R28, R28_SERIES24.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, no network. With the cache in results/series24/cache the run takes minutes;
# without it the 80 new configurations (4 800 replicate samples); the series-20 configurations reuse results/series20/cache.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in check reps targets calibrate vms report; do
  python -m analysis.run_series24 --stage "$s" --workers 2
done
