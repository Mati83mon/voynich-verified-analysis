#!/usr/bin/env bash
# Series 14 (registration R18, R18_SERIES14.md): full reproduction in the registered order.
# Needs: requirements.txt (numpy, scipy, scikit-learn), a clean git tree, the committed series-7 image vectors
# (results/series7/illustrations/features.npz). No network access. With the cache in results/series14/cache it takes
# minutes; without it about 1.5 h on 2 cores. The vms stage needs the committed calibration.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series14 --all --workers 2
