#!/usr/bin/env bash
# Series 23 (registration R27, R27_SERIES23.md): full reproduction in the registered order (about 10 min on 2 cores).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in surrogates literature report; do
  python -m analysis.run_series23 --stage "$s" --workers 2
done
