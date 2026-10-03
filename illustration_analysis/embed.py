"""Feature vectors (R11 §E.2): DINOv2-small CLS (primary) and HSV histogram + HOG (auxiliary), both L2-normalised.

The DINOv2 input is our own 224 × 224 padded square (no processor resize/crop), normalised with the ImageNet mean/std.
The CLS vector is the model's pooler output (CLS token after the final layer norm). The model revision (commit sha on the
Hugging Face hub) is resolved once and recorded.
"""
from __future__ import annotations

import json
import subprocess

import cv2
import numpy as np

MODEL_ID = "facebook/dinov2-small"
MEAN = np.array([0.485, 0.456, 0.406])
STD = np.array([0.229, 0.224, 0.225])


def resolve_revision() -> str:
    out = subprocess.run(["curl", "-fsSL", "-m", "60", f"https://huggingface.co/api/models/{MODEL_ID}"],
                         capture_output=True, check=True).stdout
    sha = json.loads(out).get("sha")
    if not sha:
        raise RuntimeError("could not resolve the model revision")
    return sha


class Dino:
    def __init__(self, revision: str):
        import torch
        from transformers import AutoModel
        torch.set_num_threads(2)
        self.torch = torch
        self.model = AutoModel.from_pretrained(MODEL_ID, revision=revision).eval()
        self.revision = revision

    def __call__(self, imgs: list[np.ndarray], batch: int = 16) -> np.ndarray:
        out = []
        for i in range(0, len(imgs), batch):
            x = np.stack([(im.astype(np.float32) / 255.0 - MEAN) / STD for im in imgs[i:i + batch]])
            t = self.torch.from_numpy(x.transpose(0, 3, 1, 2).astype(np.float32))
            with self.torch.no_grad():
                o = self.model(pixel_values=t)
            out.append(o.pooler_output.numpy())
        v = np.concatenate(out)
        return v / np.linalg.norm(v, axis=1, keepdims=True)


_HOG = cv2.HOGDescriptor((224, 224), (32, 32), (16, 16), (16, 16), 9)


def classical(img224: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(img224, cv2.COLOR_RGB2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256]).ravel()
    h = h / max(np.linalg.norm(h), 1e-12)
    g = _HOG.compute(cv2.cvtColor(img224, cv2.COLOR_RGB2GRAY)).ravel()
    g = g / max(np.linalg.norm(g), 1e-12)
    v = np.concatenate([h, g])
    return v / np.linalg.norm(v)
