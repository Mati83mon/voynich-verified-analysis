#!/usr/bin/env bash
# Series 19 (registration R23, R23_SERIES19.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, no network. With the cache in results/series19/cache the run takes minutes;
# without it about 2.5-3 h on 2 cores (16 300 replicate samples).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in check reps targets calibrate vms report; do
  python -m analysis.run_series19 --stage "$s" --workers 2
done
