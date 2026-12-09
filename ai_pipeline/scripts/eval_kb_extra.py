"""Export LightGBM Feature Importance PNG + Majority Baseline + 5-Fold StratifiedGroupKFold CV.

Outputs:
- ai_pipeline/outputs/figures/feature_importance_lgbm.png (300 DPI, Top-15 features)
- ai_pipeline/outputs/tables/metrics_kb_extra.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, recall_score
from sklearn.model_selection import StratifiedGroupKFold

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "ai_pipeline"))

from src.tabular.preprocess import build_tabular_preprocessor, normalize_tabular_dataframe  # noqa: E402

CLASS_ORDER = ["ACK", "BCC", "MEL", "NEV", "SCC", "SEK"]
CANCER_CLASSES = ["MEL", "BCC", "SCC"]


def export_feature_importance() -> list[tuple[str, float]]:
    model_path = REPO_ROOT / "backend_api" / "artifacts" / "lgbm_model.joblib"
    schema_path = REPO_ROOT / "backend_api" / "artifacts" / "feature_schema.json"
    fig_path = REPO_ROOT / "ai_pipeline" / "outputs" / "figures" / "feature_importance_lgbm.png"

    model = joblib.load(model_path)
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    feat_names = schema["encoded_feature_names"]
    importances = np.asarray(model.feature_importances_, dtype=float)

    assert len(feat_names) == len(importances), (
        f"Mismatch feature count: {len(feat_names)} vs {len(importances)}"
    )

    pairs = sorted(zip(feat_names, importances), key=lambda x: x[1], reverse=True)
    top15 = pairs[:15]

    labels = [p[0].replace("num__", "").replace("cat__", "") for p in top15][::-1]
    vals = [p[1] for p in top15][::-1]

    fig, ax = plt.subplots(figsize=(9, 6), dpi=300)
    bars = ax.barh(labels, vals, color="#0D9488", edgecolor="#0F766E", alpha=0.92)
    ax.set_xlabel("Feature Importance (Split Count — LightGBM)", fontsize=11, fontweight="bold")
    ax.set_title("Top-15 Fitur Klinis Terpenting pada Model LightGBM (PAD-UFES-20)", fontsize=12, fontweight="bold", pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    max_v = max(vals) if vals else 1.0
    for bar, v in zip(bars, vals):
        ax.text(
            bar.get_width() + max_v * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{int(v)}",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#111827",
        )
    ax.set_xlim(0, max_v * 1.12)
    plt.tight_layout()
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_path, dpi=300)
    plt.close(fig)
    return top15


def eval_majority_and_5fold() -> tuple[dict, list[dict], dict, pd.DataFrame]:
    meta_path = REPO_ROOT / "ai_pipeline" / "data" / "raw" / "pad_ufes_20" / "metadata.csv"
    splits_path = REPO_ROOT / "ai_pipeline" / "data" / "processed" / "pad_ufes_splits.csv"

    meta_df = pd.read_csv(meta_path)
    splits_df = pd.read_csv(splits_path)

    # Merge split info by img_id
    df = meta_df.merge(splits_df[["img_id", "split"]], on="img_id", how="inner")
    assert len(df) == 2298, f"Expected 2298 rows, got {len(df)}"

    label_to_idx = {c: i for i, c in enumerate(CLASS_ORDER)}
    y_all = df["diagnostic"].map(label_to_idx).to_numpy()
    groups = df["patient_id"].astype(str).to_numpy()

    # 1. Majority Class Baseline on held-out test split (n = 358) -> always predict BCC
    test_mask = df["split"] == "test"
    y_test = y_all[test_mask]
    bcc_idx = label_to_idx["BCC"]
    y_pred_maj = np.full_like(y_test, fill_value=bcc_idx)

    per_class_rec = recall_score(y_test, y_pred_maj, labels=list(range(6)), average=None, zero_division=0)
    maj_metrics = {
        "n_test": int(len(y_test)),
        "predicted_class": "BCC",
        "accuracy": float(accuracy_score(y_test, y_pred_maj)),
        "macro_f1": float(f1_score(y_test, y_pred_maj, average="macro", zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, y_pred_maj)),
        "recall_MEL": float(per_class_rec[label_to_idx["MEL"]]),
        "recall_BCC": float(per_class_rec[label_to_idx["BCC"]]),
        "recall_SCC": float(per_class_rec[label_to_idx["SCC"]]),
        "mean_cancer_recall": float(
            np.mean([per_class_rec[label_to_idx[c]] for c in CANCER_CLASSES])
        ),
    }

    # 2. 5-Fold StratifiedGroupKFold per patient_id on full 2298 rows
    X_norm_all = normalize_tabular_dataframe(df)
    sgkf = StratifiedGroupKFold(n_splits=5)
    fold_rows: list[dict] = []

    for fold_idx, (tr_idx, va_idx) in enumerate(sgkf.split(X_norm_all, y_all, groups), start=1):
        # Verify zero patient_id leakage
        tr_patients = set(groups[tr_idx])
        va_patients = set(groups[va_idx])
        assert len(tr_patients.intersection(va_patients)) == 0, "Patient leakage detected!"

        X_tr_raw = X_norm_all.iloc[tr_idx]
        X_va_raw = X_norm_all.iloc[va_idx]
        y_tr, y_va = y_all[tr_idx], y_all[va_idx]

        pre = build_tabular_preprocessor()
        X_tr = pre.fit_transform(X_tr_raw)
        X_va = pre.transform(X_va_raw)

        clf = lgb.LGBMClassifier(
            objective="multiclass",
            num_class=6,
            class_weight="balanced",
            n_estimators=300,
            learning_rate=0.05,
            num_leaves=15,
            min_child_samples=10,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            verbose=-1,
        )
        clf.fit(
            X_tr,
            y_tr,
            eval_set=[(X_va, y_va)],
            callbacks=[lgb.early_stopping(stopping_rounds=30, verbose=False)],
        )
        y_pred = clf.predict(X_va)
        rec = recall_score(y_va, y_pred, labels=list(range(6)), average=None, zero_division=0)
        mel_n = int(np.sum(y_va == label_to_idx["MEL"]))
        fold_rows.append(
            {
                "fold": fold_idx,
                "n_val": int(len(y_va)),
                "mel_n": mel_n,
                "accuracy": float(accuracy_score(y_va, y_pred)),
                "macro_f1": float(f1_score(y_va, y_pred, average="macro", zero_division=0)),
                "balanced_accuracy": float(balanced_accuracy_score(y_va, y_pred)),
                "recall_MEL": float(rec[label_to_idx["MEL"]]),
                "recall_BCC": float(rec[label_to_idx["BCC"]]),
                "recall_SCC": float(rec[label_to_idx["SCC"]]),
                "mean_cancer_recall": float(
                    np.mean([rec[label_to_idx[c]] for c in CANCER_CLASSES])
                ),
            }
        )

    summary = {}
    for k in ["accuracy", "macro_f1", "balanced_accuracy", "recall_MEL", "recall_BCC", "recall_SCC", "mean_cancer_recall"]:
        arr = np.array([r[k] for r in fold_rows], dtype=float)
        summary[f"{k}_mean"] = float(np.mean(arr))
        summary[f"{k}_std"] = float(np.std(arr, ddof=1))

    # 5 real sample rows (covering diverse classes) for Bab II table
    sample_cols = ["patient_id", "age", "gender", "region", "itch", "hurt", "grew", "bleed", "changed", "elevation", "diagnostic"]
    sample_df = (
        meta_df.dropna(subset=["gender"])
        .groupby("diagnostic", as_index=False)
        .first()
        .head(5)[sample_cols]
    )

    return maj_metrics, fold_rows, summary, sample_df


def write_markdown(top15: list[tuple[str, float]], maj: dict, folds: list[dict], summary: dict, sample_df: pd.DataFrame):
    out_path = REPO_ROOT / "ai_pipeline" / "outputs" / "tables" / "metrics_kb_extra.md"
    lines = [
        "# Evaluasi Tambahan Kecerdasan Buatan — PAD-UFES-20 (LightGBM Tabular)",
        "",
        "## 1. Baseline Kelas Mayoritas (Held-Out Test Split, n = 358)",
        f"- **Strategi:** Selalu memprediksi kelas mayoritas (`{maj['predicted_class']}`, n=144/358).",
        f"- **Test Accuracy:** `{maj['accuracy']:.4f}` ({maj['accuracy']*100:.2f}%)",
        f"- **Test Macro F1:** `{maj['macro_f1']:.4f}`",
        f"- **Test Balanced Accuracy:** `{maj['balanced_accuracy']:.4f}`",
        f"- **Recall MEL (n=7):** `{maj['recall_MEL']:.4f}` | **Recall BCC (n=144):** `{maj['recall_BCC']:.4f}` | **Recall SCC (n=35):** `{maj['recall_SCC']:.4f}`",
        f"- **Mean Cancer Recall:** `{maj['mean_cancer_recall']:.4f}`",
        "",
        "## 2. Validasi Silang 5-Fold (`StratifiedGroupKFold` per `patient_id`, n = 2.298)",
        "Seluruh `ColumnTransformer` di-`fit` secara ketat di dalam masing-masing fold latih (`patient_id` overlap = 0 di semua 5 fold).",
        "",
        "| Fold | `n` Val | `n` MEL | Accuracy | Macro F1 | Balanced Acc | Recall MEL | Recall BCC | Recall SCC | Mean Cancer Recall |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in folds:
        lines.append(
            f"| Fold {r['fold']} | {r['n_val']} | {r['mel_n']} | {r['accuracy']:.4f} | {r['macro_f1']:.4f} | "
            f"{r['balanced_accuracy']:.4f} | {r['recall_MEL']:.4f} | {r['recall_BCC']:.4f} | "
            f"{r['recall_SCC']:.4f} | {r['mean_cancer_recall']:.4f} |"
        )
    lines.append(
        f"| **Mean ± Std** | **459.6** | **10.4** | **{summary['accuracy_mean']:.4f} ± {summary['accuracy_std']:.4f}** | "
        f"**{summary['macro_f1_mean']:.4f} ± {summary['macro_f1_std']:.4f}** | "
        f"**{summary['balanced_accuracy_mean']:.4f} ± {summary['balanced_accuracy_std']:.4f}** | "
        f"**{summary['recall_MEL_mean']:.4f} ± {summary['recall_MEL_std']:.4f}** | "
        f"**{summary['recall_BCC_mean']:.4f} ± {summary['recall_BCC_std']:.4f}** | "
        f"**{summary['recall_SCC_mean']:.4f} ± {summary['recall_SCC_std']:.4f}** | "
        f"**{summary['mean_cancer_recall_mean']:.4f} ± {summary['mean_cancer_recall_std']:.4f}** |"
    )

    lines.extend([
        "",
        "## 3. Top-15 Feature Importance LightGBM (`backend_api/artifacts/lgbm_model.joblib`)",
        "Grafik 300 DPI tersimpan pada `ai_pipeline/outputs/figures/feature_importance_lgbm.png`.",
        "",
        "| Peringkat | Nama Fitur Terenkode | Split Importance |",
        "|---:|---|---:|",
    ])
    for idx, (fname, val) in enumerate(top15, start=1):
        lines.append(f"| {idx} | `{fname}` | {int(val)} |")

    lines.extend([
        "",
        "## 4. Contoh 5 Baris Aktual Dataset PAD-UFES-20 (`metadata.csv`)",
        "",
        "| `patient_id` | `age` | `gender` | `region` | `itch` | `hurt` | `grew` | `bleed` | `changed` | `elevation` | `diagnostic` |",
        "|---|---:|---|---|---|---|---|---|---|---|---|",
    ])
    for _, row in sample_df.iterrows():
        lines.append(
            f"| `{row['patient_id']}` | {int(row['age'])} | {row['gender']} | {row['region']} | "
            f"{row['itch']} | {row['hurt']} | {row['grew']} | {row['bleed']} | {row['changed']} | "
            f"{row['elevation']} | **{row['diagnostic']}** |"
        )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Saved {out_path}")


if __name__ == "__main__":
    top15 = export_feature_importance()
    maj, folds, summary, sample_df = eval_majority_and_5fold()
    write_markdown(top15, maj, folds, summary, sample_df)
    print(f"Majority Baseline -> Acc: {maj['accuracy']:.4f}, Macro F1: {maj['macro_f1']:.4f}")
    print(
        f"5-Fold CV Mean ± Std -> Acc: {summary['accuracy_mean']:.4f} ± {summary['accuracy_std']:.4f}, "
        f"Macro F1: {summary['macro_f1_mean']:.4f} ± {summary['macro_f1_std']:.4f}, "
        f"Bal Acc: {summary['balanced_accuracy_mean']:.4f} ± {summary['balanced_accuracy_std']:.4f}, "
        f"Mean Cancer Recall: {summary['mean_cancer_recall_mean']:.4f} ± {summary['mean_cancer_recall_std']:.4f}"
    )
