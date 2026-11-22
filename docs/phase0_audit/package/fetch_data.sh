#!/usr/bin/env bash
# Re-download every external input of the audit (the package already ships cached copies in data/).
# Fails fast on any HTTP error.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data/transliterations data/corpora data/naibbe/references

curl -fsSL -o data/transliterations/ZL3b-n.txt https://www.voynich.nu/data/ZL3b-n.txt   # Zandbergen-Landini IVTFF v3b
curl -fsSL -o data/transliterations/IT2a-n.txt https://www.voynich.nu/data/IT2a-n.txt   # Takahashi IVTFF

TMP=$(mktemp -d)
git clone -q https://github.com/greshko/naibbe-cipher.git "$TMP/naibbe"
cp "$TMP/naibbe/references/naibbe_tables.csv" data/naibbe/references/
cp "$TMP/naibbe/encrypted/nathist_output_ciphertext.txt" data/naibbe/naibbe_greshko_nathist16.txt
cp "$TMP/naibbe/input/examples/nathist_book16.txt" data/corpora/latin_pliny_nh16.txt
cp "$TMP/naibbe/input/examples/divina_commedia.txt" data/corpora/italian_dante_commedia.txt
cp "$TMP/naibbe/naibbe.py" audit/third_party/naibbe_greshko.py
cp "$TMP/naibbe/LICENSE" audit/third_party/NAIBBE_LICENSE
rm -rf "$TMP"

python3 - <<'EOF'
import re, subprocess, html
from urllib.parse import urljoin
BASE = 'https://www.thelatinlibrary.com/'
def get(u):
    r = subprocess.run(['curl', '-fsSL', '-m', '60', u], capture_output=True, check=True)
    return r.stdout.decode('latin-1', errors='replace')
def strip(h):
    h = re.sub(r'(?is)<(script|style|head).*?</\1>', '', h)
    return html.unescape(re.sub(r'(?s)<[^>]+>', ' ', h))
def crawl(index, name):
    idx = get(BASE + index)
    stem = index.split('.')[0]
    links = [urljoin(BASE + index, l) for l in re.findall(r'href="([^"#]+)"', idx)]
    links = [l for l in dict.fromkeys(links) if stem in l and l.rstrip('/') != BASE + index
             and not l.endswith(('index.html', 'classics.html', 'medieval.html'))]
    texts = [strip(get(l)) for l in links] or [strip(idx)]
    open('data/corpora/' + name, 'w').write('\n'.join(texts))
crawl('apicius.html', 'latin_apicius.txt')
crawl('gestarom.shtml', 'latin_gesta_romanorum.txt')
crawl('albertanus.html', 'latin_albertanus.txt')
EOF

curl -fsSL -o data/transliterations/LSI_ivtff_0d.txt https://www.voynich.nu/data/beta/LSI_ivtff_0d.txt   # Landini-Stolfi interlinear
python3 fetch_beinecke.py
echo "data refreshed"
