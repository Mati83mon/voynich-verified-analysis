#!/usr/bin/env bash
# Series 7 (registration R11, R10_AI_DECIPHERMENT.md): full reproduction in the registered order.
# Needs: requirements.txt (incl. CPU torch + transformers for part E), network for part E, a clean git tree.
# Individual solver/HMM/PPC runs are cached in results/series7/cache/; delete that directory for a cold run.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m tools.verify_data
python -m analysis.run_series7 --stage calibrate --workers 2
python -m analysis.run_series7 --stage structure --workers 2
python -m analysis.run_series7 --stage solve --workers 2
python -m analysis.run_series7 --stage ppc --workers 2
python -m illustration_analysis.run --all
python -m methods.exploratory_s7
python -m analysis.run_series7 --stage report
