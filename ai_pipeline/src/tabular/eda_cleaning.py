"""EDA & data cleaning audit for PAD-UFES-20 metadata (Ticket T2.1).

Audits:
- Column dtypes, duplicate img_id rows
- Missing value percentages (~35% on demographic/clinical columns)
- Outlier check on `age` (<0 or >120, plus IQR summary)
- Distribution of the 6 canonical classes (highlighting small MEL count)
- Strict dropping of all 17 forbidden columns (including `biopsed`, ADR-03)

Exports 300 DPI figures (`outputs/figures/eda_*.png`) and `outputs/cleaning_log.md`
(also mirrored to `outputs/logs/cleaning_log.md`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.common.class_mapping import CANONICAL_CLASSES
from src.tabular.preprocess import (
    ALL_MODEL_FEATURES,
    BINARY_SYMPTOM_FEATURES,
    FORBIDDEN_COLUMNS,
    normalize_tabular_dataframe,
)


def run_eda_and_cleaning(
    metadata_csv: Path,
    figures_dir: Path,
    cleaning_log_paths: list[Path],
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run full EDA & cleaning audit, export plots + markdown log, return cleaned DataFrame."""
    df = pd.read_csv(metadata_csv)
    figures_dir.mkdir(parents=True, exist_ok=True)

    # 1. Duplicates & missing values
    n_rows, n_cols = df.shape
    n_dup_rows = int(df.duplicated().sum())
    n_dup_img_id = int(df["img_id"].duplicated().sum())
    missing_pct = (df.isna().mean() * 100.0).round(2)
    overall_missing_pct = round(float(df.isna().mean().mean() * 100.0), 2)

    # 2. Age audit
    age_num = pd.to_numeric(df["age"], errors="coerce")
    age_invalid_range = int(((age_num < 0) | (age_num > 120)).sum())
    age_q1, age_med, age_q3 = (
        float(age_num.quantile(0.25)),
        float(age_num.median()),
        float(age_num.quantile(0.75)),
    )
    age_iqr = age_q3 - age_q1
    age_iqr_outliers = int(
        ((age_num < age_q1 - 1.5 * age_iqr) | (age_num > age_q3 + 1.5 * age_iqr)).sum()
    )

    # 3. Class distribution
    class_counts = df["diagnostic"].value_counts().reindex(CANONICAL_CLASSES, fill_value=0)

    # 4. Biopsed leakage check (ADR-03 evidence)
    biopsed_by_class = (
        df.groupby("diagnostic")["biopsed"]
        .apply(lambda s: round(float((s.astype(str).str.upper() == "TRUE").mean() * 100.0), 2))
        .reindex(CANONICAL_CLASSES)
    )

    # 5. Normalize 9 model features & verify drop of forbidden columns
    cleaned_features = normalize_tabular_dataframe(df)
    dropped_cols = [c for c in FORBIDDEN_COLUMNS if c in df.columns]

    # Plot 1: Class distribution
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    colors = ["#0D9488", "#B91C1C", "#B91C1C", "#15803D", "#B91C1C", "#15803D"]
    bars = ax.bar(class_counts.index, class_counts.values, color=colors, edgecolor="#0F172A", linewidth=0.6)
    for bar, val in zip(bars, class_counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 12,
            str(int(val)),
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_title("Distribusi 6 Kelas Kanonis PAD-UFES-20 (n = 2.298)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Kode Penyakit")
    ax.set_ylabel("Jumlah Gambar")
    ax.set_ylim(0, max(class_counts.values) * 1.15)
    fig.tight_layout()
    fig.savefig(figures_dir / "eda_class_distribution.png", dpi=300)
    plt.close(fig)

    # Plot 2: Missing values per column (non-zero columns)
    nonzero_missing = missing_pct[missing_pct > 0].sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    ax.barh(nonzero_missing.index, nonzero_missing.values, color="#0D9488", alpha=0.85)
    for idx, val in enumerate(nonzero_missing.values):
        ax.text(val + 0.5, idx, f"{val:.2f}%", va="center", fontsize=8)
    ax.set_title("Persentase Missing Value per Kolom PAD-UFES-20", fontsize=12, fontweight="bold")
    ax.set_xlabel("Missing (%)")
    ax.set_xlim(0, 42)
    fig.tight_layout()
    fig.savefig(figures_dir / "eda_missing_values.png", dpi=300)
    plt.close(fig)

    # Plot 3: Age distribution by class
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    plot_df = pd.DataFrame({"diagnostic": df["diagnostic"], "age": age_num})
    sns.boxplot(data=plot_df, x="diagnostic", y="age", order=CANONICAL_CLASSES, color="#CCFBF1", ax=ax)
    ax.set_title("Distribusi Usia Pasien per Kelas Penyakit (PAD-UFES-20)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Kode Penyakit")
    ax.set_ylabel("Usia (Tahun)")
    fig.tight_layout()
    fig.savefig(figures_dir / "eda_age_distribution.png", dpi=300)
    plt.close(fig)

    # Plot 4: Binary symptom 'True' rate per class
    sym_rates = pd.DataFrame(index=CANONICAL_CLASSES)
    for col in BINARY_SYMPTOM_FEATURES:
        sym_rates[col] = (
            (cleaned_features[col] == "True")
            .groupby(df["diagnostic"])
            .mean()
            .reindex(CANONICAL_CLASSES)
            * 100.0
        )
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    sns.heatmap(sym_rates, annot=True, fmt=".1f", cmap="YlGnBu", ax=ax)
    ax.set_title("Persentase Gejala Klinis 'True' per Kelas (%)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Fitur Gejala")
    ax.set_ylabel("Kode Penyakit")
    fig.tight_layout()
    fig.savefig(figures_dir / "eda_symptom_rates.png", dpi=300)
    plt.close(fig)

    # Write cleaning_log.md
    log_lines = [
        "# EDA & Cleaning Audit Log — PAD-UFES-20 (T2.1)",
        "",
        "## 1. Ringkasan Dataset Mentah",
        f"- **File sumber:** `{metadata_csv}`",
        f"- **Dimensi:** `{n_rows}` baris x `{n_cols}` kolom",
        f"- **Duplikat baris penuh:** `{n_dup_rows}` | **Duplikat `img_id`:** `{n_dup_img_id}`",
        f"- **Rata-rata missing seluruh sel:** `{overall_missing_pct:.2f}%`",
        f"- **Kolom dengan missing ~35%:** `{len(nonzero_missing)}` kolom (termasuk `gender` = `{missing_pct['gender']:.2f}%`).",
        "",
        "## 2. Distribusi 6 Kelas Kanonis & Bukti Leakage `biopsed` (ADR-03)",
        "| Kelas | Jumlah (`n`) | Proporsi (%) | `biopsed == True` (%) |",
        "|---|---:|---:|---:|",
    ]
    for cls in CANONICAL_CLASSES:
        cnt = int(class_counts[cls])
        pct = cnt / n_rows * 100.0
        bio = float(biopsed_by_class[cls])
        log_lines.append(f"| `{cls}` | {cnt} | {pct:.2f}% | {bio:.2f}% |")

    log_lines.extend(
        [
            "",
            "> **Catatan ADR-03:** 100% kasus kanker (`BCC`, `MEL`, `SCC`) memiliki `biopsed == True`, sehingga kolom `biopsed` adalah *target leakage* dan wajib di-drop.",
            "",
            "## 3. Audit Usia (`age`)",
            f"- **Min / Median / Max:** `{age_num.min():.1f}` / `{age_med:.1f}` / `{age_num.max():.1f}` tahun",
            f"- **Q1 / Q3 / IQR:** `{age_q1:.1f}` / `{age_q3:.1f}` / `{age_iqr:.1f}`",
            f"- **Outlier di luar rentang biologis `[0, 120]`:** `{age_invalid_range}` baris",
            f"- **Outlier statistik (aturan 1.5*IQR):** `{age_iqr_outliers}` baris (tetap dipertahankan karena usia valid secara klinis; nilai di luar `[0, 120]` di-set `NaN` lalu diimputasi median *train*).",
            "",
            "## 4. Pembersihan & Normalisasi Fitur",
            f"- **9 Fitur Model dipertahankan:** `{ALL_MODEL_FEATURES}`",
            f"- **17 Kolom Terlarang di-drop ({len(dropped_cols)}):** `{dropped_cols}`",
            "- **Normalisasi Gejala Biner (temuan T1.4):** nilai aktual di CSV (`'TRUE'`, `'FALSE'`, `'UNK'`) dinormalisasi seragam menjadi `'True'`, `'False'`, `'UNK'` (identik dengan pemetaan API `1 -> 'True'`, `0 -> 'False'`).",
            "- **Normalisasi `gender`:** `'MALE'` / `'FEMALE'` / `NaN -> 'UNK'` (API: `'L' -> 'MALE'`, `'P' -> 'FEMALE'`).",
            "- **Normalisasi `region`:** 14 enum lokasi tubuh valid; nilai lain/`NaN` -> `'UNK'`.",
            "",
            "## 5. Grafik EDA yang Dihasilkan (300 DPI)",
            "- `ai_pipeline/outputs/figures/eda_class_distribution.png`",
            "- `ai_pipeline/outputs/figures/eda_missing_values.png`",
            "- `ai_pipeline/outputs/figures/eda_age_distribution.png`",
            "- `ai_pipeline/outputs/figures/eda_symptom_rates.png`",
        ]
    )

    log_text = "\n".join(log_lines) + "\n"
    for log_path in cleaning_log_paths:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(log_text, encoding="utf-8")

    summary = {
        "n_rows": n_rows,
        "n_cols": n_cols,
        "overall_missing_pct": overall_missing_pct,
        "gender_missing_pct": float(missing_pct["gender"]),
        "age_min": float(age_num.min()),
        "age_median": age_med,
        "age_max": float(age_num.max()),
        "age_invalid_range": age_invalid_range,
        "dropped_columns_count": len(dropped_cols),
    }
    return cleaned_features, summary
