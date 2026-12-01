"""FastAPI application entrypoint with lifespan, CORS, and standard error handlers."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.routers import diseases, health, screenings
from app.services.catalog_service import load_diseases_catalog, load_fusion_weights
from app.services.mock_service import MockInferenceService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.settings = settings
    app.state.diseases_catalog = load_diseases_catalog(settings)
    app.state.fusion_weights = load_fusion_weights(settings)

    if settings.use_mock_models:
        app.state.mode = "mock"
        app.state.mock_service = MockInferenceService(settings.fixtures_dir)
        app.state.models_loaded = {"cnn": False, "lgbm": False}
    else:
        app.state.mode = "real"
        app.state.mock_service = None
        # Real model loading and warm-up are implemented in T3.2.
        app.state.models_loaded = {"cnn": False, "lgbm": False}

    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(health.router, prefix=settings.api_prefix)
    app.include_router(diseases.router, prefix=settings.api_prefix)
    app.include_router(screenings.router, prefix=settings.api_prefix)

    return app


app = create_app()
