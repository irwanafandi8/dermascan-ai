"""MobileNetV2 model builders for Stage 1 (HAM10000) and Stage 2 (PAD-UFES-20)."""

from __future__ import annotations

import os
from pathlib import Path

import tensorflow as tf

from src.common.preprocess_image import IMAGE_SIZE

BACKBONE_LAYER_NAME = "mobilenetv2_backbone"


def _clear_invalid_ssl_env() -> None:
    """Clear broken SSL cert env vars on Windows if pointing to non-existent paths."""
    for key in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        val = os.environ.get(key)
        if val and not Path(val).is_file():
            os.environ.pop(key, None)


def build_stage1_model(
    num_classes: int = 7,
    dropout: float = 0.30,
    weights: str | None = "imagenet",
) -> tuple[tf.keras.Model, tf.keras.Model]:
    """Build MobileNetV2 Stage 1 model with frozen backbone and 7-class softmax head."""
    _clear_invalid_ssl_env()
    base = tf.keras.applications.MobileNetV2(
        input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
        include_top=False,
        weights=weights,
    )
    backbone = tf.keras.Model(inputs=base.input, outputs=base.output, name=BACKBONE_LAYER_NAME)
    backbone.trainable = False

    inputs = tf.keras.Input(shape=(IMAGE_SIZE, IMAGE_SIZE, 3), name="input_image")
    x = backbone(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(dropout, name="head_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="dermascan_mobilenetv2_stage1")
    return model, backbone


def build_stage2_model(
    num_classes: int = 6,
    dropout: float = 0.35,
    stage1_backbone_path: Path | None = None,
    direct_imagenet: bool = False,
) -> tuple[tf.keras.Model, tf.keras.Model]:
    """Build MobileNetV2 Stage 2 model from Stage 1 backbone (or direct ImageNet baseline)."""
    _clear_invalid_ssl_env()
    if direct_imagenet or stage1_backbone_path is None:
        base = tf.keras.applications.MobileNetV2(
            input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
            include_top=False,
            weights="imagenet",
        )
        backbone = tf.keras.Model(inputs=base.input, outputs=base.output, name=BACKBONE_LAYER_NAME)
    else:
        backbone = tf.keras.models.load_model(stage1_backbone_path)
        backbone.name = BACKBONE_LAYER_NAME

    backbone.trainable = False

    inputs = tf.keras.Input(shape=(IMAGE_SIZE, IMAGE_SIZE, 3), name="input_image")
    x = backbone(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(dropout, name="head_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="dermascan_mobilenetv2_stage2")
    return model, backbone


def get_backbone_submodel(model: tf.keras.Model) -> tf.keras.Model:
    """Retrieve the nested MobileNetV2 backbone submodel from a compiled/loaded Keras model."""
    return model.get_layer(BACKBONE_LAYER_NAME)


def unfreeze_last_n_layers(backbone: tf.keras.Model, n_layers: int = 30) -> int:
    """Unfreeze the last `n_layers` of backbone while keeping BatchNorm layers frozen."""
    backbone.trainable = True
    freeze_until = max(0, len(backbone.layers) - n_layers)
    unfrozen_count = 0
    for idx, layer in enumerate(backbone.layers):
        if idx < freeze_until or isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False
        else:
            layer.trainable = True
            unfrozen_count += 1
    return unfrozen_count


def extract_and_save_backbone(model: tf.keras.Model, backbone_path: Path) -> None:
    """Save the Stage 1 backbone (without classification head) to `.keras`."""
    backbone_path.parent.mkdir(parents=True, exist_ok=True)
    backbone = get_backbone_submodel(model)
    backbone.save(backbone_path)
