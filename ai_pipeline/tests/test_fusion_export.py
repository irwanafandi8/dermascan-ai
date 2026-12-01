"""Unit tests for Late Fusion calibration and exported backend artifacts (T2.5)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PIPELINE_ROOT.parent
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.class_mapping import CANONICAL_CLASSES  # noqa: E402
from src.fusion.calibrate import fuse_probabilities  # noqa: E402


def test_fuse_probabilities_sums_to_one() -> None:
    p_cnn = np.array([[0.7, 0.1, 0.05, 0.05, 0.05, 0.05]])
    p_lgbm = np.array([[0.2, 0.5, 0.1, 0.1, 0.05, 0.05]])
    fused = fuse_probabilities(p_cnn, p_lgbm, w_cnn=0.5)
    assert fused.shape == (1, 6)
    assert abs(float(fused.sum()) - 1.0) < 1e-6


def test_backend_artifacts_bundle_and_class_order() -> None:
    artifacts_dir = REPO_ROOT / "backend_api" / "artifacts"
    required = [
        "mobilenetv2.keras",
        "lgbm_model.joblib",
        "tabular_encoder.joblib",
        "feature_schema.json",
        "fusion_config.json",
        "diseases_catalog.json",
        "VERSIONS.txt",
    ]
    for name in required:
        assert (artifacts_dir / name).is_file(), f"Missing exported artifact: {name}"

    fusion_cfg = json.loads((artifacts_dir / "fusion_config.json").read_text(encoding="utf-8"))
    schema = json.loads((artifacts_dir / "feature_schema.json").read_text(encoding="utf-8"))
    catalog = json.loads((artifacts_dir / "diseases_catalog.json").read_text(encoding="utf-8"))

    assert fusion_cfg["class_order"] == CANONICAL_CLASSES
    assert schema["class_order"] == CANONICAL_CLASSES
    assert catalog["class_order"] == CANONICAL_CLASSES
    assert [d["disease_code"] for d in catalog["diseases"]] == CANONICAL_CLASSES
    assert abs((fusion_cfg["w_cnn"] + fusion_cfg["w_lgbm"]) - 1.0) < 1e-6
    assert 0.50 <= fusion_cfg["w_cnn"] <= 0.80
