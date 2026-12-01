"""Train LightGBM + 4 tabular baselines on PAD-UFES-20 and export artifacts (T2.1 & T2.2)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import yaml

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.class_mapping import CANONICAL_CLASSES, assert_class_order  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402
from src.tabular.eda_cleaning import run_eda_and_cleaning  # noqa: E402
from src.tabular.evaluate import evaluate_tabular_models  # noqa: E402
from src.tabular.model import (  # noqa: E402
    build_canonical_label_encoder,
    train_baselines,
    train_lightgbm,
)
from src.tabular.preprocess import (  # noqa: E402
    api_payload_to_model_dataframe,
    build_feature_schema,
    build_tabular_preprocessor,
    normalize_tabular_dataframe,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run PAD-UFES-20 EDA, LightGBM, and 4 baselines.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ai_pipeline/configs/lgbm_pad_ufes.yaml"),
        help="Path to lgbm_pad_ufes.yaml config.",
    )
    return parser.parse_args()


def _build_parity_references(
    encoder: Any,
    model: Any,
    parity_out: Path,
) -> None:
    """Save 3 API-form reference rows and their exact LightGBM probabilities (G-10)."""
    reference_payloads = [
        {
            "case_id": "parity_row_1_high_risk_profile",
            "api_input": {
                "age": 68,
                "gender": "L",
                "body_location": "FACE",
                "is_itching": 1,
                "is_painful": 0,
                "is_growing": 1,
                "is_bleeding": 1,
                "is_changed": 1,
                "is_elevated": 1,
            },
        },
        {
            "case_id": "parity_row_2_mid_risk_profile",
            "api_input": {
                "age": 54,
                "gender": "P",
                "body_location": "FOREARM",
                "is_itching": 1,
                "is_painful": 0,
                "is_growing": 0,
                "is_bleeding": 0,
                "is_changed": 0,
                "is_elevated": 0,
            },
        },
        {
            "case_id": "parity_row_3_low_risk_profile",
            "api_input": {
                "age": 26,
                "gender": "P",
                "body_location": "BACK",
                "is_itching": 0,
                "is_painful": 0,
                "is_growing": 0,
                "is_bleeding": 0,
                "is_changed": 0,
                "is_elevated": 1,
            },
        },
    ]

    records: list[dict[str, Any]] = []
    for item in reference_payloads:
        df_row = api_payload_to_model_dataframe(item["api_input"])
        X_enc = encoder.transform(df_row)
        probs = model.predict_proba(X_enc)[0]
        assert len(probs) == len(CANONICAL_CLASSES)
        records.append(
            {
                "case_id": item["case_id"],
                "api_input": item["api_input"],
                "normalized_features": df_row.iloc[0].to_dict(),
                "probabilities": [round(float(p), 8) for p in probs],
                "probabilities_by_class": {
                    cls: round(float(p), 8) for cls, p in zip(CANONICAL_CLASSES, probs)
                },
            }
        )

    parity_out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "class_order": list(CANONICAL_CLASSES),
        "tolerance": 1e-3,
        "cases": records,
    }
    parity_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> int:
    args = parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed = int(cfg.get("seed", 42))
    seed_everything(seed)

    assert_class_order(cfg["dataset"]["class_order"], CANONICAL_CLASSES)

    metadata_csv = Path(cfg["dataset"]["metadata_csv"])
    splits_csv = Path(cfg["dataset"]["splits_csv"])
    figures_dir = Path(cfg["outputs"]["figures_dir"])
    tables_dir = Path(cfg["outputs"]["tables_dir"])
    logs_dir = Path(cfg["outputs"]["logs_dir"])
    parity_dir = Path(cfg["outputs"]["parity_dir"])
    model_path = Path(cfg["outputs"]["model_path"])
    encoder_path = Path(cfg["outputs"]["encoder_path"])
    feature_schema_path = Path(cfg["outputs"]["feature_schema_path"])

    # Step 1 (T2.1): EDA & Cleaning Audit
    _, eda_summary = run_eda_and_cleaning(
        metadata_csv=metadata_csv,
        figures_dir=figures_dir,
        cleaning_log_paths=[
            logs_dir / "cleaning_log.md",
            Path("ai_pipeline/outputs/cleaning_log.md"),
        ],
    )
    print("EDA & Cleaning summary:", eda_summary)

    # Step 2: Merge metadata with shared anti-leakage split (`pad_ufes_splits.csv`)
    meta_df = pd.read_csv(metadata_csv)
    splits_df = pd.read_csv(splits_csv)
    merged = splits_df[["img_id", "patient_id", "split"]].merge(
        meta_df, on=["img_id", "patient_id"], how="inner", validate="one_to_one"
    )
    assert len(merged) == len(splits_df), "Row count mismatch after merging metadata and splits!"

    train_df = merged[merged["split"] == "train"].reset_index(drop=True)
    val_df = merged[merged["split"] == "val"].reset_index(drop=True)
    test_df = merged[merged["split"] == "test"].reset_index(drop=True)

    # Anti-leakage verification
    assert set(train_df["patient_id"]).isdisjoint(set(val_df["patient_id"]))
    assert set(train_df["patient_id"]).isdisjoint(set(test_df["patient_id"]))
    assert set(val_df["patient_id"]).isdisjoint(set(test_df["patient_id"]))

    # Step 3: Normalize strictly 9 features and fit ColumnTransformer ONLY on train
    X_train_df = normalize_tabular_dataframe(train_df)
    X_val_df = normalize_tabular_dataframe(val_df)
    X_test_df = normalize_tabular_dataframe(test_df)

    le = build_canonical_label_encoder()
    y_train = le.transform(train_df["diagnostic"].astype(str))
    y_val = le.transform(val_df["diagnostic"].astype(str))
    y_test = le.transform(test_df["diagnostic"].astype(str))

    encoder = build_tabular_preprocessor()
    X_train = encoder.fit_transform(X_train_df)
    X_val = encoder.transform(X_val_df)
    X_test = encoder.transform(X_test_df)

    # Step 4 (T2.2): Train LightGBM + 4 baselines
    lgbm_model = train_lightgbm(
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val,
        lgbm_cfg=cfg["lgbm_params"],
    )
    baseline_models = train_baselines(
        X_train=X_train,
        y_train=y_train,
        baselines_cfg=cfg.get("baselines", {}),
        seed=seed,
    )

    all_models = {"LightGBM": lgbm_model, **baseline_models}

    # Step 5: Evaluate & export tables + 300 DPI CM
    comparison_df, _ = evaluate_tabular_models(
        models=all_models,
        X_val=X_val,
        y_val=y_val,
        X_test=X_test,
        y_test=y_test,
        tables_dir=tables_dir,
        figures_dir=figures_dir,
    )
    print("\n=== TABULAR MODEL COMPARISON (TEST) ===")
    print(comparison_df.to_string(index=False))

    # Step 6: Export artifacts + parity references
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(lgbm_model, model_path)
    joblib.dump(encoder, encoder_path)

    schema = build_feature_schema(CANONICAL_CLASSES, encoder)
    feature_schema_path.write_text(json.dumps(schema, indent=2), encoding="utf-8")

    _build_parity_references(
        encoder=encoder,
        model=lgbm_model,
        parity_out=parity_dir / "lgbm_parity_ref.json",
    )
    print(f"\nExported artifacts:\n- {model_path}\n- {encoder_path}\n- {feature_schema_path}\n- {parity_dir / 'lgbm_parity_ref.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
