#!/usr/bin/env bash
# Series 15 (registration R19, R19_SERIES15.md): full reproduction in the registered order.
# Needs: requirements.txt plus torch/transformers (DINOv2-small, revision pinned in analysis/s14_imagetext.py), network
# access to the Beinecke IIIF server for the 119 images (1024 px; cached in data/illustrations_cache/, not committed),
# a clean git tree and the committed human-step files (data/s15_qc/qc_labels.json, data/s15_vcheck/ratings.json and
# key.json). With the cache in results/series15/cache the association stages take minutes; without it about 6-8 h on
# 2 cores.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
for s in images qc vcheck vreveal check calibrate vms report; do
  python -m analysis.run_series15 --stage "$s" --workers 2
done
