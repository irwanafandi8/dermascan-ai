"""LightGBM tabular inference service.

Normalization functions below are copied from `ai_pipeline/src/tabular/preprocess.py`
and MUST remain identical (G-10): API gender L/P -> MALE/FEMALE, symptoms 1/0 -> 'True'/'False',
missing/unknown -> 'UNK'. Mapping is recorded in `feature_schema.json`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.core.config import CLASS_ORDER

MISSING_TOKEN = "UNK"
NUMERIC_FEATURES = ["age"]
BINARY_SYMPTOM_FEATURES = ["itch", "hurt", "grew", "bleed", "changed", "elevation"]
CATEGORICAL_FEATURES = ["gender", "region", *BINARY_SYMPTOM_FEATURES]
ALL_MODEL_FEATURES = [*NUMERIC_FEATURES, *CATEGORICAL_FEATURES]
VALID_REGIONS = {
    "ABDOMEN", "ARM", "BACK", "CHEST", "EAR", "FACE", "FOOT",
    "FOREARM", "HAND", "LIP", "NECK", "NOSE", "SCALP", "THIGH",
}


def normalize_gender_value(val: Any) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return MISSING_TOKEN
    s = str(val).strip().upper()
    if s in ("MALE", "L", "M"):
        return "MALE"
    if s in ("FEMALE", "P", "F"):
        return "FEMALE"
    return MISSING_TOKEN


def normalize_region_value(val: Any) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return MISSING_TOKEN
    s = str(val).strip().upper()
    return s if s in VALID_REGIONS else MISSING_TOKEN


def normalize_binary_symptom_value(val: Any) -> str:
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


def payload_to_model_dataframe(payload: dict[str, Any]) -> pd.DataFrame:
    """API form payload -> normalized single-row DataFrame (9 model features)."""
    age = pd.to_numeric(payload.get("age"), errors="coerce")
    if pd.notna(age) and not (0 <= float(age) <= 120):
        age = np.nan
    row = {
        "age": float(age) if pd.notna(age) else np.nan,
        "gender": normalize_gender_value(payload.get("gender")),
        "region": normalize_region_value(payload.get("body_location")),
        "itch": normalize_binary_symptom_value(payload.get("is_itching")),
        "hurt": normalize_binary_symptom_value(payload.get("is_painful")),
        "grew": normalize_binary_symptom_value(payload.get("is_growing")),
        "bleed": normalize_binary_symptom_value(payload.get("is_bleeding")),
        "changed": normalize_binary_symptom_value(payload.get("is_changed", 0)),
        "elevation": normalize_binary_symptom_value(payload.get("is_elevated", 0)),
    }
    return pd.DataFrame([row], columns=ALL_MODEL_FEATURES)


class LgbmService:
    """Loads LightGBM + ColumnTransformer once and serves single-row inference."""

    def __init__(self, model_path: Path, encoder_path: Path, schema_path: Path) -> None:
        self._model = joblib.load(model_path)
        self._encoder = joblib.load(encoder_path)
        schema = json.loads(schema_path.read_text(encoding="utf-8"))

        if schema["class_order"] != CLASS_ORDER:
            raise ValueError("feature_schema.json class_order mismatch")
        if list(self._model.classes_) != list(range(len(CLASS_ORDER))):
            raise ValueError("LightGBM classes_ do not follow CLASS_ORDER indices")
        encoded = [str(n) for n in self._encoder.get_feature_names_out()]
        if encoded != schema["encoded_feature_names"]:
            raise ValueError("Encoder feature names differ from feature_schema.json")

    def predict(self, payload: dict[str, Any]) -> np.ndarray:
        """Return 6 probabilities (0..1) ordered as CLASS_ORDER."""
        frame = payload_to_model_dataframe(payload)
        probs = self._model.predict_proba(self._encoder.transform(frame))[0]
        return np.asarray(probs, dtype=np.float64)

    def warm_up(self) -> None:
        self.predict(
            {
                "age": 50, "gender": "L", "body_location": "FACE",
                "is_itching": 0, "is_painful": 0, "is_growing": 0, "is_bleeding": 0,
            }
        )
