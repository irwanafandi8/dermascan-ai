"""Diseases catalog router (GET /api/v1/diseases)."""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.schemas.screening import DiseaseItem, DiseasesResponse

router = APIRouter(tags=["diseases"])


@router.get("/diseases", response_model=DiseasesResponse)
async def get_diseases(request: Request) -> DiseasesResponse:
    diseases = [DiseaseItem(**item) for item in request.app.state.diseases_catalog]
    return DiseasesResponse(status="success", diseases=diseases)
