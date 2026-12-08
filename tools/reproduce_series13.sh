#!/usr/bin/env bash
# Series 13 (registration R17, R17_SERIES13.md): full reproduction in the registered order.
# Needs: requirements.txt, a clean git tree, the committed series-12 results and production cache
# (results/series12/cache/pns, pban). No network access.
# Every job is cached in results/series13/cache/; with the cache the run takes minutes, without it many hours on 2 cores.
# The split files (data/split/bifolium_split.json, leaf_split.json) must be committed before the test stage, and every
# stage result before the report stage.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series13 --all --workers 2
