#!/usr/bin/env bash
# Series 16 (registration R20, R20_SERIES16.md): full reproduction in the registered order.
# Needs: requirements.txt (numpy, scipy, scikit-learn, rapidfuzz), a clean git tree, no network. With the cache in
# results/series16/cache the run takes minutes; without it about 3-4 h on 2 cores (16 300 replicate samples).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in check reps targets calibrate vms report; do
  python -m analysis.run_series16 --stage "$s" --workers 2
done
