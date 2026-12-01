"""Deterministic seeding utilities (G-01)."""

from __future__ import annotations

import os
import random

import numpy as np


def seed_everything(seed: int = 42) -> None:
    """Set deterministic seeds for Python, NumPy, and TensorFlow (if available)."""
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    try:
        import tensorflow as tf  # type: ignore

        tf.random.set_seed(seed)
    except Exception:
        # TensorFlow is optional for non-TF scripts (e.g., split preparation).
        pass
