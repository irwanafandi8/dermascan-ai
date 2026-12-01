"""Late Fusion weight calibration on PAD-UFES-20 validation split (Ticket T2.5)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.common.class_mapping import CANONICAL_CLASSES
from src.common.metrics import compute_classification_metrics


def fuse_probabilities(
    p_cnn: np.ndarray,
    p_lgbm: np.ndarray,
    w_cnn: float,
) -> np.ndarray:
    """Weighted linear late fusion with row-wise re-normalization to sum to 1.0."""
    w_lgbm = 1.0 - w_cnn
    fused = (w_cnn * np.asarray(p_cnn, dtype=np.float64)) + (
        w_lgbm * np.asarray(p_lgbm, dtype=np.float64)
    )
    row_sums = fused.sum(axis=1, keepdims=True)
    row_sums = np.where(row_sums > 0.0, row_sums, 1.0)
    return fused / row_sums


def calibrate_fusion_weights(
    p_cnn_val: np.ndarray,
    p_lgbm_val: np.ndarray,
    y_val: np.ndarray,
    w_min: float = 0.50,
    w_max: float = 0.80,
    w_step: float = 0.05,
) -> tuple[dict[str, Any], pd.DataFrame]:
    """Grid-search w_cnn on validation split maximizing 0.5*MacroF1 + 0.5*mean_recall(MEL,BCC,SCC)."""
    assert p_cnn_val.shape == p_lgbm_val.shape
    assert p_cnn_val.shape[1] == len(CANONICAL_CLASSES)

    n_steps = int(round((w_max - w_min) / w_step)) + 1
    candidates = [round(w_min + i * w_step, 4) for i in range(n_steps)]

    rows: list[dict[str, Any]] = []
    for w_cnn in candidates:
        w_lgbm = round(1.0 - w_cnn, 4)
        fused = fuse_probabilities(p_cnn_val, p_lgbm_val, w_cnn=w_cnn)
        y_pred = np.argmax(fused, axis=1)
        m = compute_classification_metrics(y_val, y_pred, class_names=CANONICAL_CLASSES)
        score = 0.5 * m["macro_f1"] + 0.5 * m["mean_cancer_recall"]
        rows.append(
            {
                "w_cnn": w_cnn,
                "w_lgbm": w_lgbm,
                "val_accuracy": m["accuracy"],
                "val_macro_f1": m["macro_f1"],
                "val_balanced_acc": m["balanced_accuracy"],
                "val_recall_MEL": m["recall_MEL"],
                "val_recall_BCC": m["recall_BCC"],
                "val_recall_SCC": m["recall_SCC"],
                "val_mean_cancer_recall": m["mean_cancer_recall"],
                "selection_score": round(float(score), 4),
            }
        )

    grid_df = pd.DataFrame(rows)
    # Sort by selection_score DESC, tie-break by val_mean_cancer_recall DESC, then val_macro_f1 DESC
    best_row = grid_df.sort_values(
        by=["selection_score", "val_mean_cancer_recall", "val_macro_f1"],
        ascending=[False, False, False],
    ).iloc[0]

    best_config = {
        "version": 1,
        "w_cnn": round(float(best_row["w_cnn"]), 4),
        "w_lgbm": round(float(best_row["w_lgbm"]), 4),
        "selection_metric": "0.5*macro_f1 + 0.5*mean_recall(MEL,BCC,SCC)",
        "selection_score_val": round(float(best_row["selection_score"]), 4),
        "calibrated_on": "pad_ufes val split",
        "class_order": list(CANONICAL_CLASSES),
    }
    return best_config, grid_df
