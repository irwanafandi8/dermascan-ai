"""tf.data dataset pipeline reading 224x224 uint8 cache with train-only augmentation."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight

from src.common.preprocess_image import IMAGE_SIZE


def cap_samples_per_class(
    df: pd.DataFrame,
    label_col: str,
    max_per_class: int | None,
    seed: int = 42,
) -> pd.DataFrame:
    """Deterministically cap per-class row count (used for CPU-Fast / CPU-Minimal profiles)."""
    if max_per_class is None:
        return df.reset_index(drop=True)
    parts: list[pd.DataFrame] = []
    for _, grp in df.groupby(label_col, sort=True):
        if len(grp) > max_per_class:
            parts.append(grp.sample(n=max_per_class, random_state=seed))
        else:
            parts.append(grp)
    return pd.concat(parts, ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)


def compute_balanced_class_weights(y: np.ndarray, num_classes: int) -> dict[int, float]:
    """Compute sklearn balanced class weights mapped to integer class indices."""
    present = np.unique(y)
    weights = compute_class_weight(class_weight="balanced", classes=present, y=y)
    out = {int(c): 1.0 for c in range(num_classes)}
    for c, w in zip(present, weights):
        out[int(c)] = float(w)
    return out


def build_augmentation_layer(aug_cfg: dict | None, seed: int = 42) -> tf.keras.Sequential:
    """Create Keras augmentation pipeline applied ONLY to training batches (on [0, 255] float32)."""
    cfg = aug_cfg or {}
    layers: list[tf.keras.layers.Layer] = []

    h_flip = bool(cfg.get("horizontal_flip", True))
    v_flip = bool(cfg.get("vertical_flip", True))
    if h_flip and v_flip:
        layers.append(tf.keras.layers.RandomFlip("horizontal_and_vertical", seed=seed))
    elif h_flip:
        layers.append(tf.keras.layers.RandomFlip("horizontal", seed=seed))
    elif v_flip:
        layers.append(tf.keras.layers.RandomFlip("vertical", seed=seed))

    rot_deg = float(cfg.get("rotation_deg", 20))
    if rot_deg > 0:
        layers.append(
            tf.keras.layers.RandomRotation(
                factor=rot_deg / 360.0,
                fill_mode="nearest",
                seed=seed,
            )
        )

    zoom = float(cfg.get("zoom_range", 0.15))
    if zoom > 0:
        layers.append(tf.keras.layers.RandomZoom(height_factor=zoom, fill_mode="nearest", seed=seed))

    brightness = float(cfg.get("brightness_delta", 0.1))
    if brightness > 0:
        layers.append(
            tf.keras.layers.RandomBrightness(
                factor=brightness,
                value_range=(0.0, 255.0),
                seed=seed,
            )
        )

    contrast_range = cfg.get("contrast_range", [0.9, 1.1])
    if contrast_range and len(contrast_range) == 2:
        delta = max(abs(1.0 - float(contrast_range[0])), abs(float(contrast_range[1]) - 1.0))
        if delta > 0:
            layers.append(tf.keras.layers.RandomContrast(factor=delta, seed=seed))

    return tf.keras.Sequential(layers, name="train_augmentation")


def _load_npy_uint8(path_bytes: bytes) -> np.ndarray:
    path_str = path_bytes.decode("utf-8") if isinstance(path_bytes, (bytes, bytearray)) else str(path_bytes)
    return np.load(path_str)


def build_cached_dataset(
    df: pd.DataFrame,
    id_col: str,
    label_col: str,
    class_order: Sequence[str],
    cache_dir: Path,
    batch_size: int = 32,
    is_training: bool = False,
    aug_cfg: dict | None = None,
    seed: int = 42,
) -> tuple[tf.data.Dataset, np.ndarray]:
    """Create a tf.data.Dataset reading 224x224 uint8 .npy files and scaling to [-1, 1]."""
    class_to_idx = {c: i for i, c in enumerate(class_order)}
    paths: list[str] = []
    labels: list[int] = []

    for raw_id, raw_label in zip(df[id_col].astype(str), df[label_col].astype(str)):
        stem = Path(raw_id).stem
        npy_path = cache_dir / f"{stem}.npy"
        if not npy_path.is_file():
            raise FileNotFoundError(f"Cached .npy not found: {npy_path}")
        if raw_label not in class_to_idx:
            raise ValueError(f"Unknown label '{raw_label}' not in class_order={list(class_order)}")
        paths.append(str(npy_path))
        labels.append(class_to_idx[raw_label])

    y_arr = np.asarray(labels, dtype=np.int32)
    ds = tf.data.Dataset.from_tensor_slices((paths, y_arr))

    if is_training:
        ds = ds.shuffle(buffer_size=min(len(paths), 2048), seed=seed, reshuffle_each_iteration=True)

    def _read_and_cast(path_tensor: tf.Tensor, label_tensor: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
        img_u8 = tf.numpy_function(_load_npy_uint8, [path_tensor], tf.uint8)
        img_u8.set_shape((IMAGE_SIZE, IMAGE_SIZE, 3))
        img_f32 = tf.cast(img_u8, tf.float32)
        return img_f32, label_tensor

    ds = ds.map(_read_and_cast, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size)

    if is_training:
        aug_layer = build_augmentation_layer(aug_cfg, seed=seed)

        def _augment_and_scale(x: tf.Tensor, y: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
            x = aug_layer(x, training=True)
            x = tf.clip_by_value(x, 0.0, 255.0)
            x = (x / 127.5) - 1.0  # Identical to mobilenet_v2.preprocess_input
            return x, y

        ds = ds.map(_augment_and_scale, num_parallel_calls=tf.data.AUTOTUNE)
    else:
        ds = ds.map(
            lambda x, y: ((x / 127.5) - 1.0, y),
            num_parallel_calls=tf.data.AUTOTUNE,
        )

    ds = ds.prefetch(tf.data.AUTOTUNE)
    return ds, y_arr
