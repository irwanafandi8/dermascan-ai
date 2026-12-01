"""CNN inference service (MobileNetV2, in-memory only, G-03 / G-10).

Preprocessing MUST stay identical to `ai_pipeline/src/common/preprocess_image.py`:
PIL RGB -> BILINEAR resize 224x224 -> uint8 -> mobilenet_v2.preprocess_input (float32 [-1, 1]).
"""

from __future__ import annotations

import threading
from pathlib import Path

import numpy as np
from PIL import Image

from app.core.config import CLASS_ORDER

IMAGE_SIZE = 224


class CnnService:
    """Loads the Keras model once and serves thread-safe single-image inference."""

    def __init__(self, model_path: Path) -> None:
        # Imported lazily so mock mode never pays the TensorFlow import cost.
        import tensorflow as tf
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

        self._preprocess_input = preprocess_input
        self._model = tf.keras.models.load_model(model_path)
        if int(self._model.output_shape[-1]) != len(CLASS_ORDER):
            raise ValueError(
                f"CNN output size {self._model.output_shape[-1]} != {len(CLASS_ORDER)} classes"
            )
        self._lock = threading.Lock()

    def preprocess(self, img: Image.Image) -> np.ndarray:
        """Identical to ai_pipeline `preprocess_pil` (bit-for-bit parity)."""
        rgb = img.convert("RGB")
        resized = rgb.resize((IMAGE_SIZE, IMAGE_SIZE), resample=Image.Resampling.BILINEAR)
        arr = np.asarray(resized, dtype=np.uint8)
        if arr.shape != (IMAGE_SIZE, IMAGE_SIZE, 3):
            raise ValueError(f"Unexpected resized image shape: {arr.shape}")
        return self._preprocess_input(np.asarray(arr, dtype=np.float32))

    def predict(self, img: Image.Image) -> np.ndarray:
        """Return 6 probabilities (0..1) ordered as CLASS_ORDER."""
        tensor = np.expand_dims(self.preprocess(img), axis=0)
        with self._lock:
            probs = self._model.predict(tensor, verbose=0)[0]
        return np.asarray(probs, dtype=np.float64)

    def warm_up(self) -> None:
        self.predict(Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), (128, 128, 128)))
