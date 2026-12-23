"""Series 24 data: plaintext of eight more languages from Universal Dependencies treebanks (GitHub), normalised to
lower-case letter words and cut into pseudo-documents of 200 consecutive sentences.

Input: local clones of the UD repositories (and the Czech PDT file) under UD_DIR; the commit of every clone is
recorded. Output: data/controls/ud24/<code>.tsv (one pseudo-document per line: id TAB words) and
data/controls/ud24/PROVENANCE.json. Mandarin (UD_Chinese-GSD) is converted to Hanyu Pinyin syllables with tone numbers
(pypinyin, style TONE3); Vietnamese and Mandarin words are split into syllables. Run once:
    python -m tools.build_ud24 /path/to/ud
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "controls" / "ud24"
BLOCK = 200
SOURCES = {          # language -> list of (repository directory, file relative to it), read in this order
    "CES": [("UD_Czech-PDT", "../cs_pdtc-ud-train-ca.conllu"), ("UD_Czech-PDT", "../cs_pdtc-ud-train-ct.conllu")],
    "TUR": [("UD_Turkish-BOUN", f"tr_boun-ud-{p}.conllu") for p in ("train", "dev", "test")],
    "FIN": [("UD_Finnish-TDT", f"fi_tdt-ud-{p}.conllu") for p in ("train", "dev", "test")],
    "EUS": [("UD_Basque-BDT", f"eu_bdt-ud-{p}.conllu") for p in ("train", "dev", "test")],
    "FRO": [("UD_Old_French-PROFITEROLE", f"fro_profiterole-ud-{p}.conllu") for p in ("train", "dev", "test")],
    "ORV": [("UD_Old_East_Slavic-TOROT", f"orv_torot-ud-{p}.conllu") for p in ("train", "dev", "test")],
    "VIE": [("UD_Vietnamese-VTB", f"vi_vtb-ud-{p}.conllu") for p in ("train", "dev", "test")]
           + [("UD_Vietnamese-TueCL", "vi_tuecl-ud-test.conllu")],
    "ZHO": [("UD_Chinese-GSD", f"zh_gsd-ud-{p}.conllu") for p in ("train", "dev", "test")],
}
PINYIN = re.compile(r"^[a-zü]+[1-5]?$")


def sentences(path: Path):
    toks, skip_to = [], 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            if toks:
                yield toks
            toks, skip_to = [], 0
            continue
        if line.startswith("#"):
            continue
        cols = line.split("\t")
        idx = cols[0]
        if "." in idx:
            continue
        if "-" in idx:
            a, b = idx.split("-")
            skip_to = int(b)
            toks.append(cols[1])
            continue
        if int(idx) <= skip_to:
            continue
        toks.append(cols[1])
    if toks:
        yield toks


def words_of(form: str, code: str) -> list[str]:
    form = unicodedata.normalize("NFC", form).casefold()
    if code == "ZHO":
        from pypinyin import Style, lazy_pinyin
        return [s for s in lazy_pinyin(form, style=Style.TONE3, neutral_tone_with_five=False) if PINYIN.match(s)]
    return [p for p in form.split() if p.isalpha()]


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m tools.build_ud24 /path/to/ud")
    ud = Path(sys.argv[1]).resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    prov = {"what": "UD plaintext for series 24", "block_sentences": BLOCK, "languages": {}}
    for code, items in SOURCES.items():
        commits, sents = {}, []
        for repo, f in items:
            rdir = ud / repo
            commits[repo] = subprocess.run(["git", "-C", str(rdir), "rev-parse", "HEAD"], capture_output=True,
                                           text=True, check=True).stdout.strip()
            p = (rdir / f).resolve()
            if not p.exists():
                raise FileNotFoundError(p)
            sents.extend(sentences(p))
        lines, n_words = [], 0
        for b in range(0, len(sents), BLOCK):
            ws = [w for s in sents[b:b + BLOCK] for t in s for w in words_of(t, code)]
            if ws:
                lines.append(f"{code}-{b // BLOCK:04d}\t{' '.join(ws)}")
                n_words += len(ws)
        (OUT / f"{code}.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
        prov["languages"][code] = {"repositories": {r: {"url": f"https://github.com/UniversalDependencies/{r}",
                                                        "commit": c} for r, c in commits.items()},
                                   "files": [f"{r}/{f}" for r, f in items], "n_sentences": len(sents),
                                   "n_documents": len(lines), "n_words": n_words}
        print(code, len(sents), len(lines), n_words, flush=True)
    import pypinyin
    prov["pypinyin"] = pypinyin.__version__
    (OUT / "PROVENANCE.json").write_text(json.dumps(prov, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
