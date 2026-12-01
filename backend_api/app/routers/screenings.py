"""Screening analysis router (POST /api/v1/screenings/analyze)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, Form, Header, Request, UploadFile

from app.core.errors import ApiError
from app.schemas.screening import AnalyzeResponse, BodyLocation, Gender
from app.services.image_validator import validate_image_bytes

router = APIRouter(prefix="/screenings", tags=["screenings"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_screening(
    request: Request,
    image: UploadFile = File(...),
    age: int = Form(..., ge=0, le=120),
    gender: Gender = Form(...),
    body_location: BodyLocation = Form(...),
    is_itching: int = Form(..., ge=0, le=1),
    is_painful: int = Form(..., ge=0, le=1),
    is_growing: int = Form(..., ge=0, le=1),
    is_bleeding: int = Form(..., ge=0, le=1),
    is_changed: int = Form(0, ge=0, le=1),
    is_elevated: int = Form(0, ge=0, le=1),
    duration_days: Optional[int] = Form(None, ge=0),
    x_mock_delay_ms: Optional[int] = Header(default=None, alias="X-Mock-Delay-Ms", ge=0),
) -> AnalyzeResponse:
    # Touch validated fields explicitly so linters/type-checkers know they are part of the contract.
    _ = (
        age,
        gender,
        body_location,
        is_itching,
        is_painful,
        is_growing,
        is_bleeding,
        is_changed,
        is_elevated,
        duration_days,
    )

    # Stateless in-memory read (G-03: never write image bytes to disk, never log bytes).
    raw_bytes = await image.read()
    _rgb_image = validate_image_bytes(raw_bytes)

    state = request.app.state
    if state.mode == "mock":
        payload = await state.mock_service.analyze(
            raw_bytes=raw_bytes,
            mock_delay_ms=x_mock_delay_ms,
        )
        return AnalyzeResponse(**payload)

    # Real inference will be wired in T3.2 once artifacts are exported in T2.5.
    if not (state.models_loaded.get("cnn") and state.models_loaded.get("lgbm")):
        raise ApiError(
            status_code=503,
            error_code="MODEL_NOT_READY",
            message="Model AI belum siap. Coba beberapa saat lagi.",
        )

    raise ApiError(
        status_code=503,
        error_code="MODEL_NOT_READY",
        message="Model AI belum siap. Coba beberapa saat lagi.",
    )
