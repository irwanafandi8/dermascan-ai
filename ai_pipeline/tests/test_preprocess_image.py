"""Unit tests for shared MobileNetV2 image preprocessing parity (G-10, T2.0)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.preprocess_image import (  # noqa: E402
    IMAGE_SIZE,
    preprocess_pil,
    preprocess_uint8,
    resize_pil_to_uint8,
)


def test_preprocess_shape_dtype_and_range() -> None:
    img = Image.new("RGBA", (600, 450), color=(255, 128, 0, 200))
    out = preprocess_pil(img)
    assert out.shape == (IMAGE_SIZE, IMAGE_SIZE, 3)
    assert out.dtype == np.float32
    assert float(out.min()) >= -1.0 - 1e-6
    assert float(out.max()) <= 1.0 + 1e-6


def test_cache_and_direct_pil_parity_is_bit_exact() -> None:
    rng = np.random.default_rng(42)
    raw = rng.integers(0, 256, size=(380, 510, 3), dtype=np.uint8)
    img = Image.fromarray(raw, mode="RGB")

    direct = preprocess_pil(img)
    cached_uint8 = resize_pil_to_uint8(img)
    from_cache = preprocess_uint8(cached_uint8)

    np.testing.assert_array_equal(direct, from_cache)
