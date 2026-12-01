"""Late Fusion service: P = w_cnn * P_cnn + w_lgbm * P_lgbm (API.md section 3)."""

from __future__ import annotations

from typing import Any

import numpy as np

from app.core.config import CLASS_ORDER


class FusionService:
    def __init__(self, weights: dict[str, float], catalog: list[dict[str, Any]]) -> None:
        if abs((weights["cnn"] + weights["lgbm"]) - 1.0) > 1e-6:
            raise ValueError("Fusion weights must sum to 1.0")
        if [d["disease_code"] for d in catalog] != CLASS_ORDER:
            raise ValueError("Disease catalog order must equal CLASS_ORDER")
        self._w_cnn = float(weights["cnn"])
        self._w_lgbm = float(weights["lgbm"])
        self._catalog = catalog

    @property
    def weights(self) -> dict[str, float]:
        return {"cnn": self._w_cnn, "lgbm": self._w_lgbm}

    def fuse_probabilities(self, p_cnn: np.ndarray, p_lgbm: np.ndarray) -> np.ndarray:
        """Weighted fusion, re-normalized to sum to 1.0 (shape (6,))."""
        fused = self._w_cnn * np.asarray(p_cnn, dtype=np.float64) + self._w_lgbm * np.asarray(
            p_lgbm, dtype=np.float64
        )
        total = fused.sum()
        return fused / total if total > 0 else fused

    def build_response(
        self, p_cnn: np.ndarray, p_lgbm: np.ndarray, inference_time_ms: int
    ) -> dict[str, Any]:
        """Build the AnalyzeResponse payload with percent scores (0-100, 2 decimals)."""
        fused = self.fuse_probabilities(p_cnn, p_lgbm)
        order = np.argsort(-fused)[:3]

        def pct(v: float) -> float:
            return round(float(v) * 100.0, 2)

        top: list[dict[str, Any]] = []
        for rank, k in enumerate(order, start=1):
            disease = self._catalog[int(k)]
            top.append(
                {
                    "rank_order": rank,
                    "disease_code": disease["disease_code"],
                    "disease_name": disease["disease_name"],
                    "severity_level": disease["severity_level"],
                    "cnn_prob": pct(p_cnn[k]),
                    "lgbm_prob": pct(p_lgbm[k]),
                    "fusion_prob": pct(fused[k]),
                }
            )

        main = self._catalog[int(order[0])]
        return {
            "status": "success",
            "inference_time_ms": int(inference_time_ms),
            "fusion_weights": self.weights,
            "primary_prediction": {
                "disease_code": main["disease_code"],
                "disease_name": main["disease_name"],
                "severity_level": main["severity_level"],
                "cnn_confidence": top[0]["cnn_prob"],
                "lgbm_confidence": top[0]["lgbm_prob"],
                "final_confidence": top[0]["fusion_prob"],
                "description": main["description"],
                "initial_recommendation": main["initial_recommendation"],
            },
            "top_predictions": top,
            "medical_disclaimer": main["medical_disclaimer"],
        }
