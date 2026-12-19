#!/usr/bin/env bash
# Series 18 (registration R22, R22_SERIES18.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, no network. With the cache in results/series18/cache the run takes minutes;
# without it about 4-5 h on 2 cores (24 300 replicate samples).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in check reps targets calibrate vms report; do
  python -m analysis.run_series18 --stage "$s" --workers 2
done
