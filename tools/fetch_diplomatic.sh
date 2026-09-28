#!/usr/bin/env bash
# Fetch the series-2 diplomatic sources at the pinned versions and rebuild data/controls/diplomatic/.
#   bash tools/fetch_diplomatic.sh /path/to/sources
# Git sources are cloned without image files (sparse checkout of the XML, README and metadata files only).
set -euo pipefail
DEST="${1:?usage: tools/fetch_diplomatic.sh DEST_DIR}"
mkdir -p "$DEST"
cd "$DEST"

clone() {  # repo  dir  commit
  local repo="$1" dir="$2" commit="$3"
  if [ ! -d "$dir/.git" ]; then
    git clone -q --filter=blob:none --no-checkout "https://github.com/$repo.git" "$dir"
  fi
  git -C "$dir" sparse-checkout set --no-cone '/*.md' '/*.yml' '/*.csv' '/*.cff' '*.xml'
  git -C "$dir" checkout -q "$commit"
  test "$(git -C "$dir" rev-parse HEAD)" = "$commit"
}

clone HTRomance-Project/medieval-latin        HTRomance_medieval-latin              fe25eb9ffaa37a32333fe0e3f4093ff4dd8186db
clone HTRomance-Project/medieval-italian      HTRomance-Project_medieval-italian    af3644de3abf2aae544766675e15311aac1963c7
clone HTRomance-Project/middle-ages-in-spain  HTRomance-Project_middle-ages-in-spain 6a5f7d0a7b549e5afa458c8949b1e052e863e50d
clone HTRomance-Project/medieval-french       HTRomance-Project_medieval-french     b7a1a7dbc2d84027384f79a228e509b3010c1cbc
clone HTR-United/CREMMA-Medieval-LAT          HTR-United_CREMMA-Medieval-LAT        292525969ad98380b398e6606a9c2a36d51913ae
clone HTRogene/latin                          HTRogene_latin                        c2bed97d415192e21461576a63b1d7c19c8370e9
clone HTRogene/italian                        HTRogene_italian                      617dd9f2c653795545ac735a755aa63f151ce24d
clone HTRogene/spanish                        HTRogene_spanish                      febc846c3d54bd1465c61e78fbdaa28529cd9178
clone CIHAM-HTR/Liber                         CIHAM-HTR_Liber                       c4d4d3e388f96639c44e9776674e279cc17e26fb

if [ ! -d ReF-v1.0.2 ]; then
  curl -sSL -o ReF-v1.0.2.tar.gz "https://zenodo.org/api/records/5793616/files/ReF-v1.0.2.tar.gz/content"
  echo "288a478d02de5796d14faa0b669879dc6bf67c47e2d7ee261815e15120b99f0e  ReF-v1.0.2.tar.gz" | sha256sum -c -
  tar xzf ReF-v1.0.2.tar.gz
fi

cd - >/dev/null
python -m tools.build_diplomatic --sources "$DEST"
sha256sum -c <(grep 'data/controls/diplomatic/' data/SHA256SUMS)
