"""FastAPI application entrypoint with lifespan, CORS, and standard error handlers."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.routers import diseases, health, screenings
from app.services.catalog_service import load_diseases_catalog, load_fusion_weights
from app.services.fusion_service import FusionService
from app.services.lgbm_service import LgbmService
from app.services.mock_service import MockInferenceService

logger = logging.getLogger("dermascan.api")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.settings = settings
    app.state.diseases_catalog = load_diseases_catalog(settings)
    app.state.fusion_weights = load_fusion_weights(settings)

    app.state.mock_service = None
    app.state.cnn_service = None
    app.state.lgbm_service = None
    app.state.fusion_service = None
    app.state.models_loaded = {"cnn": False, "lgbm": False}

    if settings.use_mock_models:
        app.state.mode = "mock"
        app.state.mock_service = MockInferenceService(settings.fixtures_dir)
    else:
        app.state.mode = "real"
        _load_real_models(app, settings)

    yield


def _load_real_models(app: FastAPI, settings: Settings) -> None:
    """Load the 6 artifacts once at startup + 1 warm-up inference (never crashes startup)."""
    art = settings.artifacts_dir
    required = [
        "mobilenetv2.keras",
        "lgbm_model.joblib",
        "tabular_encoder.joblib",
        "feature_schema.json",
        "fusion_config.json",
        "diseases_catalog.json",
    ]
    missing = [name for name in required if not (art / name).is_file()]
    if missing:
        logger.warning("Model artifacts missing in %s: %s (analyze returns 503)", art, missing)
        return

    try:
        lgbm = LgbmService(
            art / "lgbm_model.joblib", art / "tabular_encoder.joblib", art / "feature_schema.json"
        )
        lgbm.warm_up()
        app.state.lgbm_service = lgbm
        app.state.models_loaded["lgbm"] = True

        from app.services.cnn_service import CnnService  # lazy: heavy TensorFlow import

        cnn = CnnService(art / "mobilenetv2.keras")
        cnn.warm_up()
        app.state.cnn_service = cnn
        app.state.models_loaded["cnn"] = True

        app.state.fusion_service = FusionService(app.state.fusion_weights, app.state.diseases_catalog)
    except Exception:  # noqa: BLE001 - startup must survive; analyze reports 503
        logger.exception("Failed to load model artifacts")
        app.state.models_loaded = {"cnn": False, "lgbm": False}
        app.state.cnn_service = None
        app.state.lgbm_service = None
        app.state.fusion_service = None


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
