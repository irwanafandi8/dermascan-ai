"""Uniform tabular feature normalization and ColumnTransformer builder (T2.2, G-10).

Single source of truth for normalizing the 9 clinical features shared between
PAD-UFES-20 training and FastAPI serving:
- Raw CSV binary symptoms ('TRUE', 'FALSE', 'UNK') and API ints (1, 0) are
  both normalized uniformly to {'True', 'False', 'UNK'}.
- Raw CSV gender ('MALE', 'FEMALE', NaN) and API codes ('L', 'P') are
  normalized uniformly to {'MALE', 'FEMALE', 'UNK'}.
- Forbidden columns (including `biopsed`, ADR-03) are strictly dropped and asserted absent.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC_FEATURES: list[str] = ["age"]
BINARY_SYMPTOM_FEATURES: list[str] = [
    "itch",
    "hurt",
    "grew",
    "bleed",
    "changed",
    "elevation",
]
CATEGORICAL_FEATURES: list[str] = ["gender", "region", *BINARY_SYMPTOM_FEATURES]
ALL_MODEL_FEATURES: list[str] = [*NUMERIC_FEATURES, *CATEGORICAL_FEATURES]

VALID_REGIONS: set[str] = {
    "ABDOMEN",
    "ARM",
    "BACK",
    "CHEST",
    "EAR",
    "FACE",
    "FOOT",
    "FOREARM",
    "HAND",
    "LIP",
    "NECK",
    "NOSE",
    "SCALP",
    "THIGH",
}

FORBIDDEN_COLUMNS: list[str] = [
    "biopsed",
    "patient_id",
    "lesion_id",
    "img_id",
    "diagnostic",
    "diameter_1",
    "diameter_2",
    "smoke",
    "drink",
    "background_father",
    "background_mother",
    "pesticide",
    "skin_cancer_history",
    "cancer_history",
    "has_piped_water",
    "has_sewage_system",
    "fitspatrick",
]

MISSING_TOKEN: str = "UNK"


def normalize_gender_value(val: Any) -> str:
    """Normalize gender from CSV ('MALE'/'FEMALE'/NaN) or API ('L'/'P') to MALE/FEMALE/UNK."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return MISSING_TOKEN
    s = str(val).strip().upper()
    if s in ("MALE", "L", "M"):
        return "MALE"
    if s in ("FEMALE", "P", "F"):
        return "FEMALE"
    return MISSING_TOKEN


def normalize_region_value(val: Any) -> str:
    """Normalize body region to one of the 14 canonical enum codes or UNK."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return MISSING_TOKEN
    s = str(val).strip().upper()
    return s if s in VALID_REGIONS else MISSING_TOKEN


def normalize_binary_symptom_value(val: Any) -> str:
    """Normalize binary symptom from CSV ('TRUE'/'FALSE'/'UNK') or API (1/0) to True/False/UNK."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return MISSING_TOKEN
    if isinstance(val, bool):
        return "True" if val else "False"
    if isinstance(val, (int, np.integer)):
        if int(val) == 1:
            return "True"
        if int(val) == 0:
            return "False"
        return MISSING_TOKEN
    s = str(val).strip().upper()
    if s in ("TRUE", "1", "YES"):
        return "True"
    if s in ("FALSE", "0", "NO"):
        return "False"
    return MISSING_TOKEN


def normalize_tabular_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Select strictly the 9 model features, drop all forbidden columns, and normalize values."""
    missing_req = [c for c in ALL_MODEL_FEATURES if c not in df.columns]
    if missing_req:
        raise ValueError(f"Input dataframe missing required feature columns: {missing_req}")

    out = pd.DataFrame(index=df.index)

    age_series = pd.to_numeric(df["age"], errors="coerce")
    age_series = age_series.where((age_series >= 0) & (age_series <= 120), np.nan)
    out["age"] = age_series.astype(np.float64)

    out["gender"] = df["gender"].map(normalize_gender_value)
    out["region"] = df["region"].map(normalize_region_value)

    for col in BINARY_SYMPTOM_FEATURES:
        out[col] = df[col].map(normalize_binary_symptom_value)

    # Anti-leakage guard (ADR-03 / G-02)
    assert list(out.columns) == ALL_MODEL_FEATURES
    assert set(out.columns).isdisjoint(set(FORBIDDEN_COLUMNS)), "Forbidden column leaked into features!"
    return out


def api_payload_to_model_dataframe(payload: dict[str, Any]) -> pd.DataFrame:
    """Convert an API form payload (age, gender L/P, body_location, is_*) to normalized 1-row DataFrame."""
    row = {
        "age": payload.get("age"),
        "gender": payload.get("gender"),
        "region": payload.get("body_location"),
        "itch": payload.get("is_itching"),
        "hurt": payload.get("is_painful"),
        "grew": payload.get("is_growing"),
        "bleed": payload.get("is_bleeding"),
        "changed": payload.get("is_changed", 0),
        "elevation": payload.get("is_elevated", 0),
    }
    return normalize_tabular_dataframe(pd.DataFrame([row]))


def build_tabular_preprocessor() -> ColumnTransformer:
    """Create ColumnTransformer (median age imputer + constant UNK & OneHot for categoricals)."""
    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value=MISSING_TOKEN)),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, NUMERIC_FEATURES),
            ("cat", categorical_pipe, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )


def build_feature_schema(class_order: list[str], encoder: ColumnTransformer) -> dict[str, Any]:
    """Generate feature_schema.json recording exact column order and normalization mapping."""
    encoded_names = [str(name) for name in encoder.get_feature_names_out()]
    return {
        "version": 1,
        "class_order": list(class_order),
        "numeric_features": list(NUMERIC_FEATURES),
        "categorical_features": list(CATEGORICAL_FEATURES),
        "missing_token": MISSING_TOKEN,
        "raw_csv_normalization": {
            "binary_symptoms_raw_values": ["TRUE", "FALSE", "UNK"],
            "binary_symptoms_normalized_values": ["True", "False", "UNK"],
            "gender_normalized_values": ["MALE", "FEMALE", "UNK"],
            "age_valid_range": [0, 120],
        },
        "api_to_model_mapping": {
            "age": "age",
            "gender": {"L": "MALE", "P": "FEMALE"},
            "body_location": "region",
            "is_itching": "itch",
            "is_painful": "hurt",
            "is_growing": "grew",
            "is_bleeding": "bleed",
            "is_changed": "changed",
            "is_elevated": "elevation",
            "binary_encoding": {"0": "False", "1": "True"},
        },
        "forbidden_columns": list(FORBIDDEN_COLUMNS),
        "encoded_feature_names": encoded_names,
    }
