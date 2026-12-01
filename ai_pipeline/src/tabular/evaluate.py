"""Evaluation and reporting utilities for tabular models (T2.2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.common.class_mapping import CANONICAL_CLASSES
from src.common.metrics import compute_classification_metrics
from src.common.plots import save_confusion_matrix


def evaluate_tabular_models(
    models: dict[str, Any],
    X_val: np.ndarray,
    y_val: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    tables_dir: Path,
    figures_dir: Path,
) -> tuple[pd.DataFrame, dict[str, dict[str, Any]]]:
    """Evaluate LightGBM + 4 baselines on val & test, export comparison CSV/MD and CM."""
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    test_details: dict[str, dict[str, Any]] = {}

    for name, clf in models.items():
        val_probs = clf.predict_proba(X_val)
        test_probs = clf.predict_proba(X_test)
        assert val_probs.shape[1] == len(CANONICAL_CLASSES)
        assert test_probs.shape[1] == len(CANONICAL_CLASSES)

        val_pred = np.argmax(val_probs, axis=1)
        test_pred = np.argmax(test_probs, axis=1)

        val_m = compute_classification_metrics(y_val, val_pred, CANONICAL_CLASSES)
        test_m = compute_classification_metrics(y_test, test_pred, CANONICAL_CLASSES)
        test_details[name] = test_m

        rows.append(
            {
                "model": name,
                "val_macro_f1": val_m["macro_f1"],
                "val_balanced_acc": val_m["balanced_accuracy"],
                "test_accuracy": test_m["accuracy"],
                "test_macro_f1": test_m["macro_f1"],
                "test_balanced_acc": test_m["balanced_accuracy"],
                "test_recall_MEL": test_m["recall_MEL"],
                "test_recall_BCC": test_m["recall_BCC"],
                "test_recall_SCC": test_m["recall_SCC"],
                "test_mean_cancer_recall": test_m["mean_cancer_recall"],
                "n_test": test_m["n_samples"],
            }
        )

    comparison_df = pd.DataFrame(rows)
    comparison_df.to_csv(tables_dir / "metrics_tabular_comparison.csv", index=False)

    # Detailed per-class table for primary LightGBM on test split
    lgbm_test = test_details["LightGBM"]
    per_class_rows = [
        {
            "class": cls,
            "n_test": lgbm_test["per_class"][cls]["support"],
            "precision": lgbm_test["per_class"][cls]["precision"],
            "recall": lgbm_test["per_class"][cls]["recall"],
            "f1": lgbm_test["per_class"][cls]["f1"],
        }
        for cls in CANONICAL_CLASSES
    ]
    per_class_df = pd.DataFrame(per_class_rows)
    per_class_df.to_csv(tables_dir / "metrics_lgbm_per_class.csv", index=False)

    # Save 300 DPI confusion matrix for primary LightGBM
    save_confusion_matrix(
        cm=lgbm_test["confusion_matrix"],
        class_names=CANONICAL_CLASSES,
        title=f"Confusion Matrix — LightGBM Tabular (PAD-UFES-20 Test, n={lgbm_test['n_samples']})",
        out_path=figures_dir / "cm_lgbm_pad_ufes.png",
        dpi=300,
    )

    # Save Markdown comparison report (includes n per class & cancer recall)
    md_lines = [
        "# Perbandingan Model Tabular — PAD-UFES-20 (T2.2)",
        "",
        "Seluruh model dilatih menggunakan **9 fitur klinis** (tanpa `biopsed`, ADR-03) dengan `ColumnTransformer` yang di-`fit` **hanya pada split `train`** dari `pad_ufes_splits.csv` (split per `patient_id`).",
        "Catatan Naive Bayes: menggunakan `GaussianNB` pada matriks *one-hot* padat (`sparse_output=False`).",
        "",
        "## 1. Ringkasan Metrik (Val & Test)",
        "| Model | Val Macro F1 | Val Bal. Acc | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in comparison_df.iterrows():
        md_lines.append(
            f"| {r['model']} | {r['val_macro_f1']:.4f} | {r['val_balanced_acc']:.4f} | "
            f"{r['test_accuracy']:.4f} | {r['test_macro_f1']:.4f} | {r['test_balanced_acc']:.4f} | "
            f"{r['test_recall_MEL']:.4f} | {r['test_recall_BCC']:.4f} | {r['test_recall_SCC']:.4f} | "
            f"{r['test_mean_cancer_recall']:.4f} |"
        )

    md_lines.extend(
        [
            "",
            "## 2. Metrik Per Kelas — LightGBM (Test Split)",
            "| Kelas | `n` Test | Precision | Recall | F1-Score |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for row in per_class_rows:
        md_lines.append(
            f"| `{row['class']}` | {row['n_test']} | {row['precision']:.4f} | {row['recall']:.4f} | {row['f1']:.4f} |"
        )

    md_lines.extend(
        [
            "",
            "> **Keterbatasan Data Kecil (ADR-11 / NFR-05):** Kelas `MEL` pada split `test` hanya memiliki `n = 7` sampel, sehingga 1 kesalahan prediksi mengubah Recall MEL sebesar ~14,3%. Evaluasi utama mempertimbangkan Macro F1, Balanced Accuracy, dan Recall kelas kanker (`MEL`, `BCC`, `SCC`).",
        ]
    )
    (tables_dir / "metrics_tabular_comparison.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return comparison_df, test_details
