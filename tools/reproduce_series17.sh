#!/usr/bin/env bash
# Series 17 (registration R21, R21_SERIES17.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, no network. With the cache in results/series17/cache the run takes minutes;
# without it about 3-4 h on 2 cores (16 300 replicate samples).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in check reps targets calibrate vms report; do
  python -m analysis.run_series17 --stage "$s" --workers 2
done
