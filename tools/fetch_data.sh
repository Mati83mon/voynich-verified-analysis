#!/usr/bin/env bash
# Re-download every external input from its original source into a temporary directory and compare
# SHA-256 with data/SHA256SUMS. Nothing in the repository is overwritten. Fails on any error or mismatch.
#
# Note: voynich.nu may publish newer versions of ZL/IT files under the same name; a mismatch then means the
# upstream file changed, not that the repository copy is corrupt. The repository copies are the analysed ones.
set -euo pipefail
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

curl -fsSL -o "$TMP/ZL3b-n.txt" https://www.voynich.nu/data/ZL3b-n.txt
curl -fsSL -o "$TMP/IT2a-n.txt" https://www.voynich.nu/data/IT2a-n.txt
git clone -q https://github.com/greshko/naibbe-cipher.git "$TMP/naibbe"
git -C "$TMP/naibbe" checkout -q f2675ec5dd275268bc64dd48ea64fc0e0e9827a2

check () {  # $1 = downloaded file, $2 = path listed in data/SHA256SUMS
  local want got
  want=$(grep "  $2\$" data/SHA256SUMS | cut -d' ' -f1)
  got=$(sha256sum "$1" | cut -d' ' -f1)
  if [ "$want" != "$got" ]; then echo "MISMATCH $2 (upstream $got, repository $want)"; return 1; fi
  echo "ok $2"
}
status=0
check "$TMP/ZL3b-n.txt" data/raw/ZL3b-n.txt || status=1
check "$TMP/IT2a-n.txt" data/raw/IT2a-n.txt || status=1
check "$TMP/naibbe/naibbe.py" third_party/naibbe/naibbe_greshko.py || status=1
check "$TMP/naibbe/LICENSE" third_party/naibbe/LICENSE || status=1
check "$TMP/naibbe/references/naibbe_tables.csv" third_party/naibbe/references/naibbe_tables.csv || status=1
check "$TMP/naibbe/encrypted/nathist_output_ciphertext.txt" data/controls/sources/naibbe_greshko_nathist16_ciphertext.txt || status=1
check "$TMP/naibbe/input/examples/nathist_book16.txt" data/controls/sources/latin_pliny_nh16_printed_lines.txt || status=1
check "$TMP/naibbe/input/examples/divina_commedia.txt" data/controls/sources/italian_dante_commedia.txt || status=1
echo "The Latin Library texts (Gesta Romanorum, Apicius) are HTML pages converted to text; see DATA_PROVENANCE.md."
exit $status
