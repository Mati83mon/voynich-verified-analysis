#!/usr/bin/env bash
# Download the pinned series-6 sources (RASAM PAGE XML, BiblIA ALTO, Unicode ArabicShaping) and rebuild
# data/controls/allograph/. Usage: bash tools/fetch_allograph.sh DIR
set -euo pipefail
DIR="${1:?usage: bash tools/fetch_allograph.sh DIR}"
mkdir -p "$DIR"
cd "$DIR"
RASAM_COMMIT=c670eb6e6b3292899873d8b98c6575b8defce96f
if [ ! -d rasam-dataset ]; then
  git clone -q --filter=blob:none --no-checkout https://github.com/calfa-co/rasam-dataset rasam-dataset
fi
git -C rasam-dataset fetch -q origin "$RASAM_COMMIT" || true
git -C rasam-dataset checkout -q "$RASAM_COMMIT" -- page
git -C rasam-dataset -c advice.detachedHead=false checkout -q "$RASAM_COMMIT"
if [ ! -f BiblIA_dataset.zip ]; then
  curl -sSL -o BiblIA_dataset.zip "https://zenodo.org/records/5167263/files/BiblIA_dataset.zip?download=1"
fi
echo "8cef38c1e501afd628d245a72f49bf05  BiblIA_dataset.zip" | md5sum -c -
if [ ! -f ArabicShaping.txt ]; then
  curl -sSL -o ArabicShaping.txt https://www.unicode.org/Public/15.1.0/ucd/ArabicShaping.txt
fi
cd - >/dev/null
python -m tools.build_allograph --rasam "$DIR/rasam-dataset" --biblia "$DIR/BiblIA_dataset.zip" \
  --shaping "$DIR/ArabicShaping.txt"
python -m tools.verify_data
