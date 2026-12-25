"""Series 26 (R29 §4): load and validate an annotation file exported by the HTML tool.

Strict by default: the file must belong to the registered design (SHA-256), every transliteration line must have a
line start or an explicit skip, every task a box or a skip with reason 1-3, and every coordinate must lie on the scan.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

SCHEMA = "s26-annotations-v1"
SKIP_REASONS = {1: "nie mogę znaleźć słowa", 2: "skan nie zgadza się z transliteracją", 3: "znak nieczytelny"}


@dataclass
class Annotations:
    raw: dict
    line_starts: dict[str, dict]
    boxes: dict[str, dict]


def _num(v, what: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"{what}: not a number ({v!r})")
    return float(v)


def validate(raw: dict, design: dict, design_sha256: str, strict: bool = True) -> Annotations:
    if raw.get("schema") != SCHEMA:
        raise ValueError(f"schema {raw.get('schema')!r} is not {SCHEMA}")
    if raw.get("design_sha256") != design_sha256:
        raise ValueError("annotation file belongs to another design")
    scans = design["scans"]
    lines = {ln["line_id"]: ln for ln in design["lines"]}
    tasks = {t["task"]: t for t in design["tasks"]}
    ls, bx = raw.get("line_starts"), raw.get("boxes")
    if not isinstance(ls, dict) or not isinstance(bx, dict):
        raise ValueError("line_starts and boxes must be objects")
    extra = (set(ls) - set(lines)) | (set(bx) - set(tasks))
    if extra:
        raise ValueError(f"unknown ids: {sorted(extra)[:5]}")
    if strict:
        miss_l = [k for k in lines if k not in ls]
        miss_t = [k for k in tasks if k not in bx]
        if miss_l or miss_t:
            raise ValueError(f"incomplete: {len(miss_l)} lines and {len(miss_t)} tasks without an answer")
    for lid, v in ls.items():
        if v.get("skip") is True:
            continue
        sc = scans[lines[lid]["page"]]
        x, y = _num(v.get("x"), lid), _num(v.get("y"), lid)
        if not (0 <= x <= sc["width"] and 0 <= y <= sc["height"]):
            raise ValueError(f"{lid}: line start off the scan")
    for tid, v in bx.items():
        if "skip" in v:
            if v["skip"] not in SKIP_REASONS:
                raise ValueError(f"{tid}: bad skip reason {v['skip']!r}")
            continue
        sc = scans[tasks[tid]["page"]]
        x0, x1 = _num(v.get("x0"), tid), _num(v.get("x1"), tid)
        y0, y1 = _num(v.get("y0"), tid), _num(v.get("y1"), tid)
        if not (0 <= x0 < x1 <= sc["width"] and 0 <= y0 < y1 <= sc["height"]):
            raise ValueError(f"{tid}: box off the scan or empty")
    return Annotations(raw, ls, bx)


def load(path: Path, design: dict, design_sha256: str, strict: bool = True) -> Annotations:
    if not path.exists():
        raise FileNotFoundError(path)
    return validate(json.loads(path.read_text(encoding="utf-8")), design, design_sha256, strict)
