"""V8. Independent check of the THEOS / Stalnecker evidence repository
(github.com/Frederick-Stalnecker/voynich-evidence) as it relates to this audit.

Checks
  1. Which commit was audited; corpus identical to our ZL3b (SHA-256).
  2. Which of the six reproduction modules actually read the corpus (vs. hard-coded tables).
  3. Cipher module: are the 9 'expected outer positions' simply DISK_POS + 14 (mod 17)?
     Mutation tests: (a) shuffle the phoneme labels of the outer ring, (b) rebuild the cribs from an
     arbitrary rotation R' -> does the module still report a unique rotation with p = (1/17)^9?
  4. Are the pre-registration commits cited in PRE_REGISTRATIONS.md / README present publicly?
  5. Their own f108r decode (supplementary S2) and their corpus: ytedy / yshedy counts.

Set THEOS_REPO to a clone of the repository. Fails fast if missing.
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import random
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import TRANSLIT, load_ivtff, md_table, write_json, RESULTS  # noqa: E402

CITED_COMMITS = ["f4a4b59", "1660e75", "c03ed14c", "3dc19ad6", "7afca4d7"]


def theos_root() -> Path:
    p = os.environ.get("THEOS_REPO")
    if not p:
        raise RuntimeError("Set THEOS_REPO to a clone of github.com/Frederick-Stalnecker/voynich-evidence")
    root = Path(p)
    if not (root / "scripts" / "1_cipher.py").exists():
        raise FileNotFoundError(f"{root} does not look like the voynich-evidence repository")
    return root


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True).stdout.strip()


def load_cipher(root: Path):
    spec = importlib.util.spec_from_file_location("theos_cipher", root / "scripts" / "1_cipher.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def unique_rotations(mod) -> list[int]:
    rates, _ = mod.run_crib_test()
    return [R for R, v in rates.items() if v == 1.0]


def main() -> dict:
    root = theos_root()
    out: dict = {"repo": "github.com/Frederick-Stalnecker/voynich-evidence",
                 "head": git(root, "log", "-1", "--format=%H %ad %s", "--date=short"),
                 "first_commit": git(root, "log", "--reverse", "--format=%h %ad %s", "--date=short").splitlines()[0],
                 "n_commits": len(git(root, "log", "--oneline").splitlines())}

    # 1. corpus identity
    theirs = hashlib.sha256((root / "data" / "ZL3b-n.txt").read_bytes()).hexdigest()
    ours = hashlib.sha256((TRANSLIT / "ZL3b-n.txt").read_bytes()).hexdigest()
    out["corpus_sha256_theirs"], out["corpus_sha256_ours"], out["corpus_identical"] = theirs, ours, theirs == ours

    # 2. which modules read the corpus
    mods = {}
    for f in sorted((root / "scripts").glob("[1-6]_*.py")):
        src = f.read_text(encoding="utf-8")
        mods[f.name] = {"reads_corpus": bool(re.search(r"CORPUS_PATH\s*=\s*Path\(.*ZL3b-n\.txt", src))}
    out["modules"] = mods

    # 3. cipher module
    cm = load_cipher(root)
    derived = [((cm.DISK_POS[c] + 14) % 17 == pos) for c, pos, _, _ in cm.CRIBS]
    out["cipher_reads_corpus"] = mods.get("1_cipher.py", {}).get("reads_corpus")
    out["crib_positions_equal_diskpos_plus_14"] = all(derived)
    out["pass_fail_uses_outer_labels"] = "OUTER[" in re.search(r"def run_crib_test.*?return rates", (root / "scripts" / "1_cipher.py").read_text(), re.S).group(0) \
        and "actual_phoneme ==" in (root / "scripts" / "1_cipher.py").read_text()
    out["baseline_unique_R"] = unique_rotations(cm)

    rng = random.Random(57)
    # (a) shuffle the phoneme labels of the outer ring
    orig_outer = dict(cm.OUTER)
    labels = list(orig_outer.values())
    shuffled_results = []
    for _ in range(200):
        rng.shuffle(labels)
        cm.OUTER = dict(zip(orig_outer.keys(), labels))
        shuffled_results.append(tuple(unique_rotations(cm)))
    cm.OUTER = orig_outer
    out["mutation_shuffled_outer_labels"] = {"trials": 200, "distinct_outcomes": sorted(set(shuffled_results)),
                                             "all_still_unique_R14": all(r == (14,) for r in shuffled_results)}
    # (b) rebuild the cribs from an arbitrary rotation
    orig_cribs = list(cm.CRIBS)
    arb = {}
    for Rp in range(17):
        cm.CRIBS = [(c, (cm.DISK_POS[c] + Rp) % 17, ph, basis) for c, _, ph, basis in orig_cribs]
        arb[Rp] = unique_rotations(cm)
    cm.CRIBS = orig_cribs
    out["mutation_cribs_built_for_arbitrary_R"] = {str(k): v for k, v in arb.items()}
    out["every_arbitrary_R_is_unique_with_same_p"] = all(v == [k] for k, v in arb.items())
    out["p_value_reported"] = cm.combinatorial_p_value(len(cm.CRIBS), 17)

    # 4. cited pre-registration commits
    out["cited_commits_public"] = {c: bool(git(root, "cat-file", "-t", c)) for c in CITED_COMMITS}

    # 5. ytedy / yshedy in their corpus and in their f108r decode
    zl = load_ivtff("ZL3b-n.txt")
    toks = zl.tokens()
    s2 = (root / "experiments" / "results" / "supplementary_S2_f108r_full_decode.tsv").read_text(encoding="utf-8").splitlines()[1:]
    s2_tokens = [ln.split("\t")[2] for ln in s2 if ln.strip()]
    out["their_corpus_ytedy"] = toks.count("ytedy")
    out["their_corpus_yshedy"] = toks.count("yshedy")
    out["their_f108r_decode_tokens"] = len(s2_tokens)
    out["their_f108r_decode_ytedy"] = s2_tokens.count("ytedy")
    out["their_f108r_decode_y_gallows"] = sum(1 for t in s2_tokens if re.match(r"^y[tkpf]", t))
    # does their repository discuss yshedy / ytedy / Latin procedural reading?
    text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in root.rglob("*.md"))
    out["mentions"] = {k: len(re.findall(k, text)) for k in ["yshedy", "ytedy", "deinde", "Latin"]}
    # their full token-level transcript (ZL3b-based): counts and the gloss they give to ytedy / yshedy
    t4 = (root / "experiments" / "results" / "t4_final_integrated_transcript.md").read_text(encoding="utf-8")
    t4_lines = re.findall(r"^\*\*L\d+:\*\* `([^`]*)`", t4, re.M)
    t4_toks = [w for ln in t4_lines for w in re.split(r"[\s.]+", ln) if w]
    out["their_t4_transcript"] = {"lines": len(t4_lines), "tokens": len(t4_toks), "ytedy": t4_toks.count("ytedy"),
                                  "yshedy": t4_toks.count("yshedy"),
                                  "gloss_yshedy": sorted(set(re.findall(r"`yshedy` \[\[?([^\]]*)\]", t4))),
                                  "gloss_ytedy": sorted(set(re.findall(r"`ytedy` \[\[?([^\]]*)\]", t4))),
                                  "yshedy_line_initial": len(re.findall(r"^\*\*L\d+:\*\* `yshedy[ .`]", t4, re.M))}
    nr07 = re.search(r"\*\*NR-07.*?(?=\n\*\*NR-|\Z)", (root / "NEGATIVE_RESULTS.md").read_text(encoding="utf-8"), re.S)
    out["NR07_excerpt"] = nr07.group(0)[:600] if nr07 else None

    write_json(out, "v8_theos_check.json")
    rows = [{"check": k, "result": v if not isinstance(v, (dict, list)) else str(v)[:160]} for k, v in out.items() if k != "NR07_excerpt"]
    md = "# V8 — THEOS / Stalnecker evidence repository: independent checks\n\n" + md_table(rows, ["check", "result"])
    (RESULTS / "v8_theos_check.md").write_text(md, encoding="utf-8")
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(main(), indent=1, ensure_ascii=False, default=str)[:5000])
