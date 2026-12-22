#!/usr/bin/env bash
# Series 20 (registration R24, R24_SERIES20.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, no network. With the cache in results/series20/cache the run takes minutes;
# without it about 3-3.5 h on 2 cores (19 560 replicate samples).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in check reps targets calibrate vms report; do
  python -m analysis.run_series20 --stage "$s" --workers 2
done
