"""Series 27 (R30): DINOv2-small embeddings of 56 x 56 glyph crops (CPU, deterministic settings).

Model facebook/dinov2-small from the local Hugging Face cache, pinned to the snapshot commit below; the crop (ink black
on white) is replicated to three channels, scaled to [0, 1] and normalised with the ImageNet mean and standard
deviation; the embedding is the pooled CLS output (384 values), L2-normalised.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

MODEL = "facebook/dinov2-small"
REVISION_FILE = Path.home() / ".cache" / "huggingface" / "hub" / "models--facebook--dinov2-small" / "refs" / "main"
BATCH = 256
THREADS = 2
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
_MODEL = None


def revision() -> str:
    if not REVISION_FILE.exists():
        raise FileNotFoundError(f"{REVISION_FILE}: the DINOv2-small snapshot is not in the local cache")
    return REVISION_FILE.read_text().strip()


def model():
    global _MODEL
    if _MODEL is None:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        import torch
        from transformers import AutoModel
        torch.set_num_threads(THREADS)
        torch.use_deterministic_algorithms(True)
        m = AutoModel.from_pretrained(MODEL, revision=revision())
        m.eval()
        _MODEL = m
    return _MODEL


def embed(crops: np.ndarray) -> np.ndarray:
    """(n, 56, 56) uint8 -> (n, 384) float32, rows of unit length."""
    import torch
    if crops.ndim != 3 or crops.dtype != np.uint8:
        raise ValueError("expected (n, H, W) uint8 crops")
    m = model()
    out = []
    with torch.no_grad():
        for i in range(0, len(crops), BATCH):
            x = crops[i:i + BATCH].astype(np.float32) / 255.0
            x = np.repeat(x[:, None, :, :], 3, axis=1)
            x = (x - MEAN[None, :, None, None]) / STD[None, :, None, None]
            y = m(pixel_values=torch.from_numpy(np.ascontiguousarray(x))).pooler_output.numpy()
            out.append(y)
    e = np.concatenate(out) if out else np.zeros((0, 384), np.float32)
    n = np.linalg.norm(e, axis=1, keepdims=True)
    if np.any(n == 0) or not np.all(np.isfinite(e)):
        raise ValueError("degenerate embedding")
    return (e / n).astype(np.float32)
