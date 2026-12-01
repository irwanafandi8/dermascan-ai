"""Catalog and fusion configuration loader with fixture fallback (T3.1)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import CLASS_ORDER, DEFAULT_FUSION_WEIGHTS, Settings


def load_diseases_catalog(settings: Settings) -> list[dict[str, Any]]:
    """Load diseases catalog from artifacts/diseases_catalog.json or fallback to fixtures."""
    artifact_path = settings.artifacts_dir / "diseases_catalog.json"
    fixture_path = settings.fixtures_dir / "diseases_seed.json"

    source_path: Path | None = None
    if artifact_path.is_file():
        source_path = artifact_path
    elif fixture_path.is_file():
        source_path = fixture_path

    if source_path is None:
        raise FileNotFoundError(
            f"Diseases catalog not found in {artifact_path} or {fixture_path}"
        )

    data = json.loads(source_path.read_text(encoding="utf-8"))
    diseases = data.get("diseases", data) if isinstance(data, dict) else data
    if not isinstance(diseases, list) or len(diseases) != len(CLASS_ORDER):
        raise ValueError("Invalid diseases catalog format or class count.")

    by_code = {item["disease_code"]: item for item in diseases}
    return [by_code[code] for code in CLASS_ORDER]


def load_fusion_weights(settings: Settings) -> dict[str, float]:
    """Load fusion weights from artifacts/fusion_config.json or fixture/default."""
    for candidate in (
        settings.artifacts_dir / "fusion_config.json",
        settings.fixtures_dir / "fusion_config_example.json",
    ):
        if candidate.is_file():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if "w_cnn" in data and "w_lgbm" in data:
                return {"cnn": float(data["w_cnn"]), "lgbm": float(data["w_lgbm"])}
    return dict(DEFAULT_FUSION_WEIGHTS)
