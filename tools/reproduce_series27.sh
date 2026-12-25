#!/bin/bash
# Series 27 reproduction (R30). Usage: bash tools/reproduce_series27.sh /path/to/s27_images /path/to/empty_cache
# The images must match data/s27/pool.json (download: python -m tools.s27_build_pool rules, or copy them).
set -euo pipefail
IMG="$1"; CACHE="$2"
for s in check extract embed calibrate vms search gallery report; do
  python -m analysis.run_series27 --stage "$s" --images "$IMG" --cache "$CACHE"
done
python -m tools.s27_check_conclusions
