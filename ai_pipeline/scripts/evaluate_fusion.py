"""Calibrate Late Fusion on val split and evaluate ONCE on held-out test split (Ticket T2.5)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
import yaml

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.cnn.dataset import build_cached_dataset  # noqa: E402
from src.common.class_mapping import CANONICAL_CLASSES, assert_class_order  # noqa: E402
from src.common.metrics import compute_classification_metrics  # noqa: E402
from src.common.plots import save_confusion_matrix  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402
from src.fusion.calibrate import calibrate_fusion_weights, fuse_probabilities  # noqa: E402
from src.tabular.model import build_canonical_label_encoder  # noqa: E402
from src.tabular.preprocess import normalize_tabular_dataframe  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calibrate Late Fusion and evaluate final models.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ai_pipeline/configs/fusion_config.yaml"),
    )
    parser.add_argument(
        "--pad-cache-dir",
        type=Path,
        default=Path("ai_pipeline/data/processed/cache_224/pad_ufes_20"),
    )
    return parser.parse_args()


def _predict_cnn_probs(model_path: Path, df: pd.DataFrame, cache_dir: Path) -> np.ndarray:
    model = tf.keras.models.load_model(model_path)
    assert int(model.output_shape[-1]) == len(CANONICAL_CLASSES)
    ds, _ = build_cached_dataset(
        df=df,
        id_col="img_id",
        label_col="diagnostic",
        class_order=CANONICAL_CLASSES,
        cache_dir=cache_dir,
        batch_size=32,
        is_training=False,
        seed=42,
    )
    probs = model.predict(ds, verbose=0)
    assert probs.shape == (len(df), len(CANONICAL_CLASSES))
    return probs


def _predict_lgbm_probs(
    lgbm_path: Path,
    encoder_path: Path,
    df: pd.DataFrame,
) -> np.ndarray:
    model = joblib.load(lgbm_path)
    encoder = joblib.load(encoder_path)
    assert list(model.classes_) == list(range(len(CANONICAL_CLASSES)))
    X_norm = normalize_tabular_dataframe(df)
    X_enc = encoder.transform(X_norm)
    probs = model.predict_proba(X_enc)
    assert probs.shape == (len(df), len(CANONICAL_CLASSES))
    return probs


def main() -> int:
    args = parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed_everything(int(cfg.get("seed", 42)))
    assert_class_order(cfg["class_order"], CANONICAL_CLASSES)

    splits_df = pd.read_csv(Path(cfg["inputs"]["splits_csv"]))
    meta_df = pd.read_csv(Path(cfg["inputs"]["metadata_csv"]))
    merged = splits_df[["img_id", "patient_id", "split"]].merge(
        meta_df, on=["img_id", "patient_id"], how="inner", validate="one_to_one"
    )
    assert len(merged) == len(splits_df)

    val_df = merged[merged["split"] == "val"].reset_index(drop=True)
    test_df = merged[merged["split"] == "test"].reset_index(drop=True)
    assert set(val_df["patient_id"]).isdisjoint(set(test_df["patient_id"]))

    le = build_canonical_label_encoder()
    y_val = le.transform(val_df["diagnostic"].astype(str))
    y_test = le.transform(test_df["diagnostic"].astype(str))

    cnn_twostage_path = Path(cfg["inputs"]["cnn_model_path"])
    cnn_direct_path = Path(cfg["inputs"]["cnn_direct_model_path"])
    lgbm_path = Path(cfg["inputs"]["lgbm_model_path"])
    encoder_path = Path(cfg["inputs"]["tabular_encoder_path"])

    # 1. Calibrate fusion weights strictly on VAL split
    p_cnn_val = _predict_cnn_probs(cnn_twostage_path, val_df, args.pad_cache_dir)
    p_lgbm_val = _predict_lgbm_probs(lgbm_path, encoder_path, val_df)

    cal_cfg = cfg["calibration"]
    fusion_config, grid_df = calibrate_fusion_weights(
        p_cnn_val=p_cnn_val,
        p_lgbm_val=p_lgbm_val,
        y_val=y_val,
        w_min=float(cal_cfg["w_cnn_min"]),
        w_max=float(cal_cfg["w_cnn_max"]),
        w_step=float(cal_cfg["w_cnn_step"]),
    )

    tables_dir = Path(cfg["outputs"]["tables_dir"])
    figures_dir = Path(cfg["outputs"]["figures_dir"])
    fusion_config_out = Path(cfg["outputs"]["fusion_config_json"])
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)
    fusion_config_out.parent.mkdir(parents=True, exist_ok=True)

    grid_df.to_csv(tables_dir / "fusion_calibration_grid.csv", index=False)
    fusion_config_out.write_text(json.dumps(fusion_config, indent=2), encoding="utf-8")

    print("=== LATE FUSION CALIBRATION GRID (VAL SPLIT) ===")
    print(grid_df.to_string(index=False))
    print(f"Selected fusion weights: w_cnn={fusion_config['w_cnn']}, w_lgbm={fusion_config['w_lgbm']}")

    # 2. Evaluate ONCE on held-out TEST split (n = 358, aligned per img_id)
    p_cnn_test = _predict_cnn_probs(cnn_twostage_path, test_df, args.pad_cache_dir)
    p_lgbm_test = _predict_lgbm_probs(lgbm_path, encoder_path, test_df)
    p_fusion_test = fuse_probabilities(p_cnn_test, p_lgbm_test, w_cnn=fusion_config["w_cnn"])

    eval_entries: list[tuple[str, np.ndarray]] = []
    if cnn_direct_path.is_file():
        p_direct_test = _predict_cnn_probs(cnn_direct_path, test_df, args.pad_cache_dir)
        eval_entries.append(("CNN Direct (ImageNet -> PAD)", p_direct_test))
    eval_entries.append(("CNN Two-Stage (HAM10000 -> PAD)", p_cnn_test))
    eval_entries.append(("LightGBM (9 Clinical Features)", p_lgbm_test))
    eval_entries.append(
        (
            f"Multimodal Late Fusion (w_cnn={fusion_config['w_cnn']:.2f}, w_lgbm={fusion_config['w_lgbm']:.2f})",
            p_fusion_test,
        )
    )

    rows: list[dict[str, Any]] = []
    fusion_metrics: dict[str, Any] = {}
    for label, probs in eval_entries:
        y_pred = np.argmax(probs, axis=1)
        m = compute_classification_metrics(y_test, y_pred, class_names=CANONICAL_CLASSES)
        if label.startswith("Multimodal Late Fusion"):
            fusion_metrics = m
        rows.append(
            {
                "model": label,
                "test_accuracy": m["accuracy"],
                "test_macro_f1": m["macro_f1"],
                "test_balanced_acc": m["balanced_accuracy"],
                "recall_MEL": m["recall_MEL"],
                "recall_BCC": m["recall_BCC"],
                "recall_SCC": m["recall_SCC"],
                "mean_cancer_recall": m["mean_cancer_recall"],
                "n_test": m["n_samples"],
            }
        )

    comp_df = pd.DataFrame(rows)
    comp_df.to_csv(tables_dir / "metrics_cnn_fusion_comparison.csv", index=False)

    # Save 300 DPI Fusion Confusion Matrix
    save_confusion_matrix(
        cm=fusion_metrics["confusion_matrix"],
        class_names=CANONICAL_CLASSES,
        title=(
            f"Confusion Matrix — Multimodal Late Fusion "
            f"(w_cnn={fusion_config['w_cnn']:.2f}, w_lgbm={fusion_config['w_lgbm']:.2f}, n={len(y_test)})"
        ),
        out_path=figures_dir / "cm_fusion_pad_ufes.png",
        dpi=300,
    )

    # Per-class Fusion table
    per_class_rows = [
        {
            "class": cls,
            "n_test": fusion_metrics["per_class"][cls]["support"],
            "precision": fusion_metrics["per_class"][cls]["precision"],
            "recall": fusion_metrics["per_class"][cls]["recall"],
            "f1": fusion_metrics["per_class"][cls]["f1"],
        }
        for cls in CANONICAL_CLASSES
    ]
    pd.DataFrame(per_class_rows).to_csv(tables_dir / "metrics_fusion_per_class.csv", index=False)

    # Write Markdown final comparison report
    md_lines = [
        "# Evaluasi Akhir — CNN Direct vs Two-Stage vs LightGBM vs Multimodal Late Fusion (T2.5)",
        "",
        f"- **Split Evaluasi:** Held-out `test` split `pad_ufes_splits.csv` (`n = {len(y_test)}` gambar, `patient_id` overlap = `0`).",
        f"- **Bobot Fusion Terkalibrasi (pada `val`):** `w_cnn = {fusion_config['w_cnn']:.2f}`, `w_lgbm = {fusion_config['w_lgbm']:.2f}` (skor seleksi val = `{fusion_config['selection_score_val']:.4f}`).",
        "",
        "## 1. Perbandingan Model Akhir (Test Split)",
        "| Model | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in comp_df.iterrows():
        md_lines.append(
            f"| {r['model']} | {r['test_accuracy']:.4f} | {r['test_macro_f1']:.4f} | "
            f"{r['test_balanced_acc']:.4f} | {r['recall_MEL']:.4f} | {r['recall_BCC']:.4f} | "
            f"{r['recall_SCC']:.4f} | {r['mean_cancer_recall']:.4f} |"
        )

    md_lines.extend(
        [
            "",
            "## 2. Metrik Per Kelas — Multimodal Late Fusion (Test Split)",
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
            "## 3. Grid Kalibrasi Late Fusion (Val Split, n=308)",
            "| `w_cnn` | `w_lgbm` | Val Macro F1 | Val Mean Cancer Recall | Selection Score |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for _, g in grid_df.iterrows():
        md_lines.append(
            f"| {g['w_cnn']:.2f} | {g['w_lgbm']:.2f} | {g['val_macro_f1']:.4f} | "
            f"{g['val_mean_cancer_recall']:.4f} | {g['selection_score']:.4f} |"
        )

    md_lines.extend(
        [
            "",
            "> **Catatan Keterbatasan (ADR-11 / PRD Bagian 8):** Sampel `MEL` pada split `test` hanya `n = 7` (total 52 gambar di PAD-UFES-20), sehingga variasi 1 prediksi mengubah Recall MEL ~14,3%. Terdapat domain gap antara foto dermatoskopi (HAM10000) dan foto smartphone (PAD-UFES-20).",
        ]
    )
    (tables_dir / "metrics_cnn_fusion_comparison.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print("\n=== FINAL TEST COMPARISON (n=358) ===")
    print(comp_df.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
