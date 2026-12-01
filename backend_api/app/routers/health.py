"""Health check router (GET /api/v1/health)."""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.core.config import CLASS_ORDER
from app.schemas.screening import FusionWeights, HealthResponse, ModelsLoaded

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def get_health(request: Request) -> HealthResponse:
    state = request.app.state
    mode = state.mode
    models_loaded = state.models_loaded
    is_ready = mode == "mock" or (models_loaded["cnn"] and models_loaded["lgbm"])

    return HealthResponse(
        status="ok" if is_ready else "degraded",
        mode=mode,
        models_loaded=ModelsLoaded(**models_loaded),
        classes=list(CLASS_ORDER),
        fusion_weights=FusionWeights(**state.fusion_weights),
        version=state.settings.app_version,
    )
