"""Sanity and parity unit tests for tabular LightGBM pipeline (TESTING.md section 3, T2.2)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.class_mapping import CANONICAL_CLASSES  # noqa: E402
from src.tabular.preprocess import (  # noqa: E402
    FORBIDDEN_COLUMNS,
    api_payload_to_model_dataframe,
)


def test_no_forbidden_columns_in_exported_encoder_and_schema() -> None:
    encoder = joblib.load(PIPELINE_ROOT / "outputs/models/tabular_encoder.joblib")
    schema = json.loads((PIPELINE_ROOT / "outputs/models/feature_schema.json").read_text(encoding="utf-8"))

    encoded_names = [str(n).lower() for n in encoder.get_feature_names_out()]
    for col in FORBIDDEN_COLUMNS:
        assert all(col.lower() not in name for name in encoded_names), (
            f"Forbidden column {col} found in encoded features!"
        )
    assert schema["class_order"] == CANONICAL_CLASSES


def test_lgbm_class_order_and_imputer_fit_on_train_only() -> None:
    model = joblib.load(PIPELINE_ROOT / "outputs/models/lgbm_model.joblib")
    encoder = joblib.load(PIPELINE_ROOT / "outputs/models/tabular_encoder.joblib")

    assert list(model.classes_) == list(range(len(CANONICAL_CLASSES)))

    # Verify age median imputer matches train split only
    meta = pd.read_csv(PIPELINE_ROOT / "data/raw/pad_ufes_20/metadata.csv")
    splits = pd.read_csv(PIPELINE_ROOT / "data/processed/pad_ufes_splits.csv")
    merged = splits[["img_id", "patient_id", "split"]].merge(meta, on=["img_id", "patient_id"])
    train_ages = pd.to_numeric(merged.loc[merged["split"] == "train", "age"], errors="coerce")
    expected_median = float(train_ages.median())
    fitted_median = float(encoder.named_transformers_["num"].named_steps["imputer"].statistics_[0])
    assert abs(fitted_median - expected_median) < 1e-6


def test_lgbm_parity_references_reproduce_exactly() -> None:
    model = joblib.load(PIPELINE_ROOT / "outputs/models/lgbm_model.joblib")
    encoder = joblib.load(PIPELINE_ROOT / "outputs/models/tabular_encoder.joblib")
    ref = json.loads((PIPELINE_ROOT / "outputs/parity/lgbm_parity_ref.json").read_text(encoding="utf-8"))

    assert ref["class_order"] == CANONICAL_CLASSES
    assert len(ref["cases"]) == 3

    for case in ref["cases"]:
        row_df = api_payload_to_model_dataframe(case["api_input"])
        X_enc = encoder.transform(row_df)
        probs = model.predict_proba(X_enc)[0]
        expected = np.asarray(case["probabilities"], dtype=np.float64)
        max_diff = float(np.max(np.abs(probs - expected)))
        assert max_diff < 1e-6, f"Parity diff too high for {case['case_id']}: {max_diff}"
