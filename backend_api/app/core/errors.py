"""Standardized error classes and FastAPI exception handlers (API.md section 3)."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ApiError(Exception):
    """Structured API error mapped directly to the standard JSON error envelope."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        details: list[dict[str, str]] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.details = details


def _build_error_payload(
    error_code: str,
    message: str,
    details: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "status": "error",
        "error_code": error_code,
        "message": message,
    }
    if details is not None:
        payload["details"] = details
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers so all error responses follow API.md."""

    @app.exception_handler(ApiError)
    async def api_error_handler(_request: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_payload(exc.error_code, exc.message, exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details: list[dict[str, str]] = []
        for err in exc.errors():
            loc = err.get("loc", ())
            field = ".".join(str(part) for part in loc[1:]) if len(loc) > 1 else str(loc[0] if loc else "request")
            details.append({"field": field, "issue": str(err.get("msg", "invalid value"))})
        return JSONResponse(
            status_code=422,
            content=_build_error_payload(
                error_code="VALIDATION_ERROR",
                message="Data gejala tidak valid. Periksa kembali isian formulir.",
                details=details,
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        _request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code_map = {
            400: "INVALID_IMAGE_FORMAT",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
            413: "IMAGE_TOO_LARGE",
            422: "VALIDATION_ERROR",
            503: "MODEL_NOT_READY",
        }
        error_code = code_map.get(exc.status_code, f"HTTP_{exc.status_code}")
        message = str(exc.detail) if exc.detail else "Permintaan tidak dapat diproses."
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_payload(error_code=error_code, message=message),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request, _exc: Exception
    ) -> JSONResponse:
        # Never leak stack traces or internal details to client.
        return JSONResponse(
            status_code=500,
            content=_build_error_payload(
                error_code="INFERENCE_ERROR",
                message="Terjadi kesalahan saat analisis. Silakan coba lagi.",
            ),
        )
