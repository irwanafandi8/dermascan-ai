"""Shared MobileNetV2 image preprocessing for train/eval/serve parity (G-10).

Single source of truth for resizing and scaling skin lesion images:
1. Convert PIL image to RGB.
2. Resize to (224, 224) using PIL BILINEAR resampling -> uint8 [0, 255].
3. Apply MobileNetV2 `preprocess_input` -> float32 [-1.0, 1.0].

`backend_api` MUST reuse the exact same logic so train and serve tensors match bit-for-bit.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

IMAGE_SIZE: int = 224


def resize_pil_to_uint8(img: Image.Image, size: int = IMAGE_SIZE) -> np.ndarray:
    """Convert PIL Image to RGB and resize with BILINEAR to uint8 (size, size, 3)."""
    rgb = img.convert("RGB")
    resized = rgb.resize((size, size), resample=Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.uint8)
    if arr.shape != (size, size, 3):
        raise ValueError(f"Unexpected resized image shape: {arr.shape}")
    return arr


def preprocess_uint8(arr_uint8: np.ndarray) -> np.ndarray:
    """Scale uint8 RGB image/batch [0, 255] to float32 [-1.0, 1.0] via MobileNetV2."""
    arr_float = np.asarray(arr_uint8, dtype=np.float32)
    return preprocess_input(arr_float)


def preprocess_pil(img: Image.Image, size: int = IMAGE_SIZE) -> np.ndarray:
    """End-to-end preprocessing from PIL Image to float32 (size, size, 3) in [-1, 1]."""
    arr_uint8 = resize_pil_to_uint8(img, size=size)
    return preprocess_uint8(arr_uint8)


def load_and_preprocess_path(path: Path, size: int = IMAGE_SIZE) -> np.ndarray:
    """Open an image file from disk and return preprocessed float32 tensor."""
    with Image.open(path) as img:
        return preprocess_pil(img, size=size)
