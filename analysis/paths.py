"""Repository paths and fail-fast file access.

Every input is addressed relative to the repository root. Nothing here falls back to a
default location: a missing file raises immediately.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
CONTROLS = DATA / "controls"
CONTROL_SOURCES = CONTROLS / "sources"
SPLIT_FILE = DATA / "split" / "folio_split.json"
RESULTS = ROOT / "results"
THIRD_PARTY = ROOT / "third_party"
HASH_FILE = DATA / "SHA256SUMS"


def require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"required input missing: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    return path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(require(path), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def registration_intact(path: Path, recorded_sha256: str) -> bool:
    """True if the registration text recorded (by its SHA-256) at a TRAIN stage is still a byte-for-byte prefix of the
    current file. PRE_REGISTRATIONS.md is append-only: a later series appends its own sections, nothing written before
    may change. A prefix match at a line boundary (or the whole file) is accepted; any edit inside the recorded text
    makes every prefix hash differ."""
    data = require(path).read_bytes()
    h = hashlib.sha256()
    start = 0
    while True:
        nl = data.find(b"\n", start)
        end = len(data) if nl < 0 else nl + 1
        h.update(data[start:end])
        if h.copy().hexdigest() == recorded_sha256:
            return True
        if nl < 0 or end == len(data):
            return False
        start = end


def verify_hashes() -> dict[str, str]:
    """Check every file listed in data/SHA256SUMS. Raises on any mismatch."""
    listed: dict[str, str] = {}
    for line in require(HASH_FILE).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split(maxsplit=1)
        rel = rel.strip().lstrip("*")
        actual = sha256(ROOT / rel)
        if actual != digest:
            raise RuntimeError(f"SHA-256 mismatch for {rel}: expected {digest}, got {actual}")
        listed[rel] = digest
    if not listed:
        raise RuntimeError("data/SHA256SUMS lists no files")
    return listed


def write_json(obj, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=False, default=_json_default) + "\n",
                    encoding="utf-8")
    return path


def _json_default(o):
    import numpy as np
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, frozenset, tuple)):
        return list(o)
    raise TypeError(f"not JSON serialisable: {type(o)}")
