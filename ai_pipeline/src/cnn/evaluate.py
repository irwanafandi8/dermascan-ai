"""CNN evaluation and 300 DPI training curve & confusion matrix export."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf

from src.common.metrics import compute_classification_metrics
from src.common.plots import save_confusion_matrix


def plot_training_curves(
    history: dict[str, list[float]],
    phase_b_start_epoch: int,
    title: str,
    out_path: Path,
    dpi: int = 300,
) -> None:
    """Save 300 DPI loss & accuracy training curves with Phase B boundary marker."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    epochs = list(range(1, len(history.get("loss", [])) + 1))

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))

    # Loss panel
    axes[0].plot(epochs, history.get("loss", []), marker="o", label="Train Loss", color="#0D9488")
    axes[0].plot(epochs, history.get("val_loss", []), marker="s", label="Val Loss", color="#B91C1C")
    if 0 < phase_b_start_epoch < len(epochs):
        axes[0].axvline(phase_b_start_epoch + 0.5, color="#475569", linestyle="--", label="Start Phase B")
    axes[0].set_title("Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Sparse Categorical Crossentropy")
    axes[0].legend()
    axes[0].grid(alpha=0.25)

    # Accuracy panel
    axes[1].plot(epochs, history.get("accuracy", []), marker="o", label="Train Accuracy", color="#0D9488")
    axes[1].plot(epochs, history.get("val_accuracy", []), marker="s", label="Val Accuracy", color="#B91C1C")
    if 0 < phase_b_start_epoch < len(epochs):
        axes[1].axvline(phase_b_start_epoch + 0.5, color="#475569", linestyle="--", label="Start Phase B")
    axes[1].set_title("Accuracy")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Accuracy")
    axes[1].legend()
    axes[1].grid(alpha=0.25)

    fig.suptitle(title, fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=dpi)
    plt.close(fig)


def evaluate_cnn_model(
    model: tf.keras.Model,
    dataset: tf.data.Dataset,
    y_true: np.ndarray,
    class_names: Sequence[str],
    cm_path: Path,
    metrics_csv_path: Path,
    title: str,
) -> tuple[dict[str, Any], np.ndarray]:
    """Run inference on dataset, compute metrics, save 300 DPI CM and per-class CSV."""
    probs = model.predict(dataset, verbose=1)
    assert probs.shape == (len(y_true), len(class_names)), (
        f"Probability shape mismatch: {probs.shape} vs expected {(len(y_true), len(class_names))}"
    )
    y_pred = np.argmax(probs, axis=1)
    metrics = compute_classification_metrics(y_true, y_pred, class_names=class_names)

    save_confusion_matrix(
        cm=metrics["confusion_matrix"],
        class_names=class_names,
        title=title,
        out_path=cm_path,
        dpi=300,
    )

    metrics_csv_path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "class": cls,
            "n": metrics["per_class"][cls]["support"],
            "precision": metrics["per_class"][cls]["precision"],
            "recall": metrics["per_class"][cls]["recall"],
            "f1": metrics["per_class"][cls]["f1"],
        }
        for cls in class_names
    ]
    pd.DataFrame(rows).to_csv(metrics_csv_path, index=False)
    return metrics, probs
