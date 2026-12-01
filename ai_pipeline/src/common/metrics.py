"""Shared classification metrics helpers for CNN, Tabular, and Fusion evaluation."""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

from src.common.class_mapping import CANONICAL_CLASSES

CANCER_CLASSES = ("MEL", "BCC", "SCC")


def compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: Sequence[str] = CANONICAL_CLASSES,
) -> dict[str, Any]:
    """Compute standard metrics, per-class report with support, and cancer recall."""
    labels = list(range(len(class_names)))
    report = classification_report(
        y_true,
        y_pred,
        labels=labels,
        target_names=list(class_names),
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    per_class: dict[str, dict[str, float | int]] = {}
    for cls in class_names:
        entry = report[cls]
        per_class[cls] = {
            "precision": round(float(entry["precision"]), 4),
            "recall": round(float(entry["recall"]), 4),
            "f1": round(float(entry["f1-score"]), 4),
            "support": int(entry["support"]),
        }

    cancer_recalls = [
        float(report[c]["recall"]) for c in CANCER_CLASSES if c in report
    ]
    mean_cancer_recall = float(np.mean(cancer_recalls)) if cancer_recalls else 0.0

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "mean_cancer_recall": round(mean_cancer_recall, 4),
        "recall_MEL": round(float(report.get("MEL", {}).get("recall", 0.0)), 4),
        "recall_BCC": round(float(report.get("BCC", {}).get("recall", 0.0)), 4),
        "recall_SCC": round(float(report.get("SCC", {}).get("recall", 0.0)), 4),
        "per_class": per_class,
        "confusion_matrix": cm,
        "n_samples": int(len(y_true)),
    }
