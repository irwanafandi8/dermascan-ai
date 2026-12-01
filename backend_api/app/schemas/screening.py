"""Pydantic v2 request enums and response schemas matching docs/project-kit/API.md."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Gender(str, Enum):
    L = "L"
    P = "P"


class BodyLocation(str, Enum):
    FACE = "FACE"
    ARM = "ARM"
    FOREARM = "FOREARM"
    CHEST = "CHEST"
    BACK = "BACK"
    ABDOMEN = "ABDOMEN"
    NECK = "NECK"
    SCALP = "SCALP"
    EAR = "EAR"
    NOSE = "NOSE"
    LIP = "LIP"
    HAND = "HAND"
    THIGH = "THIGH"
    FOOT = "FOOT"


SeverityLevel = Literal["RENDAH", "SEDANG", "TINGGI"]


class ModelsLoaded(BaseModel):
    cnn: bool
    lgbm: bool


class FusionWeights(BaseModel):
    cnn: float = Field(..., ge=0.0, le=1.0)
    lgbm: float = Field(..., ge=0.0, le=1.0)


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    mode: Literal["real", "mock"]
    models_loaded: ModelsLoaded
    classes: list[str]
    fusion_weights: FusionWeights
    version: str


class DiseaseItem(BaseModel):
    disease_code: str
    disease_name: str
    severity_level: SeverityLevel
    description: str
    initial_recommendation: str
    medical_disclaimer: str


class DiseasesResponse(BaseModel):
    status: Literal["success"] = "success"
    diseases: list[DiseaseItem]


class PrimaryPrediction(BaseModel):
    disease_code: str
    disease_name: str
    severity_level: SeverityLevel
    cnn_confidence: float = Field(..., ge=0.0, le=100.0)
    lgbm_confidence: float = Field(..., ge=0.0, le=100.0)
    final_confidence: float = Field(..., ge=0.0, le=100.0)
    description: str
    initial_recommendation: str


class TopPrediction(BaseModel):
    rank_order: int = Field(..., ge=1, le=3)
    disease_code: str
    disease_name: str
    severity_level: SeverityLevel
    cnn_prob: float = Field(..., ge=0.0, le=100.0)
    lgbm_prob: float = Field(..., ge=0.0, le=100.0)
    fusion_prob: float = Field(..., ge=0.0, le=100.0)


class AnalyzeResponse(BaseModel):
    status: Literal["success"] = "success"
    inference_time_ms: int = Field(..., ge=0)
    fusion_weights: FusionWeights
    primary_prediction: PrimaryPrediction
    top_predictions: list[TopPrediction] = Field(..., min_length=3, max_length=3)
    medical_disclaimer: str


class ErrorDetail(BaseModel):
    field: str
    issue: str


class ErrorResponse(BaseModel):
    status: Literal["error"] = "error"
    error_code: str
    message: str
    details: list[ErrorDetail] | None = None
