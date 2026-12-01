"""Screening analysis router (POST /api/v1/screenings/analyze)."""

from __future__ import annotations

import asyncio
import time
from typing import Optional

from fastapi import APIRouter, File, Form, Header, Request, UploadFile

from app.core.errors import ApiError
from app.schemas.screening import AnalyzeResponse, BodyLocation, Gender
from app.services.image_validator import validate_image_bytes

router = APIRouter(prefix="/screenings", tags=["screenings"])

_MODEL_NOT_READY = ApiError(
    status_code=503,
    error_code="MODEL_NOT_READY",
    message="Model AI belum siap. Coba beberapa saat lagi.",
)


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
    duration_days: Optional[int] = Form(None, ge=0),  # accepted, NOT used by the model
    x_mock_delay_ms: Optional[int] = Header(default=None, alias="X-Mock-Delay-Ms", ge=0),
) -> AnalyzeResponse:
    # Stateless in-memory read (G-03: never write image bytes to disk, never log bytes).
    raw_bytes = await image.read()
    rgb_image = validate_image_bytes(raw_bytes)

    state = request.app.state
    if state.mode == "mock":
        payload = await state.mock_service.analyze(
            raw_bytes=raw_bytes,
            mock_delay_ms=x_mock_delay_ms,
        )
        return AnalyzeResponse(**payload)

    if not (state.models_loaded.get("cnn") and state.models_loaded.get("lgbm")):
        raise _MODEL_NOT_READY

    form_payload = {
        "age": age,
        "gender": gender.value,
        "body_location": body_location.value,
        "is_itching": is_itching,
        "is_painful": is_painful,
        "is_growing": is_growing,
        "is_bleeding": is_bleeding,
        "is_changed": is_changed,
        "is_elevated": is_elevated,
    }

    started = time.perf_counter()
    try:
        p_cnn, p_lgbm = await asyncio.gather(
            asyncio.to_thread(state.cnn_service.predict, rgb_image),
            asyncio.to_thread(state.lgbm_service.predict, form_payload),
        )
        elapsed_ms = int(round((time.perf_counter() - started) * 1000))
        payload = state.fusion_service.build_response(p_cnn, p_lgbm, inference_time_ms=elapsed_ms)
    except Exception:  # noqa: BLE001 - never leak internals to the client
        raise ApiError(
            status_code=500,
            error_code="INFERENCE_ERROR",
            message="Terjadi kesalahan saat analisis. Silakan coba lagi.",
        ) from None

    return AnalyzeResponse(**payload)
