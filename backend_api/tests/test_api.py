"""Contract & validation tests for DermaScan AI FastAPI backend (T3.1 mock mode)."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import CLASS_ORDER, MAX_IMAGE_BYTES
from app.main import create_app


def _make_image_bytes(fmt: str = "JPEG", color: tuple[int, int, int] = (120, 80, 60)) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (32, 32), color=color)
    img.save(buf, format=fmt)
    return buf.getvalue()


def _valid_form_data() -> dict[str, str]:
    return {
        "age": "45",
        "gender": "L",
        "body_location": "FACE",
        "is_itching": "1",
        "is_painful": "0",
        "is_growing": "1",
        "is_bleeding": "0",
        "is_changed": "1",
        "is_elevated": "1",
        "duration_days": "30",
    }


@pytest.fixture()
def mock_client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("USE_MOCK_MODELS", "true")
    app = create_app()
    with TestClient(app) as client:
        yield client


def test_b01_health_mock(mock_client: TestClient) -> None:
    res = mock_client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["mode"] == "mock"
    assert body["classes"] == CLASS_ORDER
    weights = body["fusion_weights"]
    assert abs((weights["cnn"] + weights["lgbm"]) - 1.0) < 1e-6


def test_b02_diseases_catalog(mock_client: TestClient) -> None:
    res = mock_client.get("/api/v1/diseases")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "success"
    codes = [d["disease_code"] for d in body["diseases"]]
    assert codes == CLASS_ORDER


def test_b03_analyze_valid_jpeg(mock_client: TestClient) -> None:
    img_bytes = _make_image_bytes("JPEG")
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("lesion.jpg", img_bytes, "image/jpeg")},
        data=_valid_form_data(),
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "success"
    assert body["primary_prediction"]["final_confidence"] == body["top_predictions"][0]["fusion_prob"]
    probs = [p["fusion_prob"] for p in body["top_predictions"]]
    assert probs == sorted(probs, reverse=True)
    assert "bukan merupakan diagnosis" in body["medical_disclaimer"].lower()


def test_b04_analyze_valid_png(mock_client: TestClient) -> None:
    img_bytes = _make_image_bytes("PNG", color=(10, 200, 30))
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("lesion.png", img_bytes, "image/png")},
        data=_valid_form_data(),
    )
    assert res.status_code == 200


def test_b05_non_image_returns_400(mock_client: TestClient) -> None:
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("fake.jpg", b"this is plain text, not a jpeg", "image/jpeg")},
        data=_valid_form_data(),
    )
    assert res.status_code == 400
    body = res.json()
    assert body["status"] == "error"
    assert body["error_code"] == "INVALID_IMAGE_FORMAT"


def test_b06_oversize_image_returns_413(mock_client: TestClient) -> None:
    oversize = b"\xff\xd8\xff" + (b"\x00" * (MAX_IMAGE_BYTES + 10))
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("huge.jpg", oversize, "image/jpeg")},
        data=_valid_form_data(),
    )
    assert res.status_code == 413
    body = res.json()
    assert body["status"] == "error"
    assert body["error_code"] == "IMAGE_TOO_LARGE"


@pytest.mark.parametrize(
    "overrides",
    [
        {"age": "130"},
        {"gender": "X"},
        {"body_location": "KNEE"},
        {"is_itching": "2"},
    ],
)
def test_b07_validation_errors_standard_envelope(
    mock_client: TestClient, overrides: dict[str, str]
) -> None:
    data = _valid_form_data()
    data.update(overrides)
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("lesion.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
        data=data,
    )
    assert res.status_code == 422
    body = res.json()
    assert body["status"] == "error"
    assert body["error_code"] == "VALIDATION_ERROR"
    assert "detail" not in body
    assert isinstance(body.get("details"), list) and len(body["details"]) >= 1


def test_b08_missing_required_field_returns_422(mock_client: TestClient) -> None:
    data = _valid_form_data()
    del data["body_location"]
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("lesion.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
        data=data,
    )
    assert res.status_code == 422
    body = res.json()
    assert body["status"] == "error"
    assert body["error_code"] == "VALIDATION_ERROR"


def test_b09_stateless_no_files_written(mock_client: TestClient) -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    before = set(backend_dir.rglob("*"))
    res = mock_client.post(
        "/api/v1/screenings/analyze",
        files={"image": ("lesion.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
        data=_valid_form_data(),
    )
    assert res.status_code == 200
    after = set(backend_dir.rglob("*"))
    # Ignore __pycache__ if created during import/execution
    new_files = {p for p in (after - before) if "__pycache__" not in p.parts}
    assert new_files == set()


def test_b11_model_not_ready_when_mock_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("USE_MOCK_MODELS", "false")
    app = create_app()
    with TestClient(app) as client:
        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json()["status"] == "degraded"
        assert health.json()["mode"] == "real"

        res = client.post(
            "/api/v1/screenings/analyze",
            files={"image": ("lesion.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
            data=_valid_form_data(),
        )
        assert res.status_code == 503
        body = res.json()
        assert body["status"] == "error"
        assert body["error_code"] == "MODEL_NOT_READY"


def test_b12_mock_deterministic_three_severities(mock_client: TestClient) -> None:
    # Find three distinct valid PNG payloads whose sha256 % 3 hits 0, 1, and 2.
    samples_by_mod: dict[int, bytes] = {}
    for c in range(256):
        raw = _make_image_bytes("PNG", color=(c, (c * 3) % 256, (c * 7) % 256))
        mod = int(hashlib.sha256(raw).hexdigest(), 16) % 3
        if mod not in samples_by_mod:
            samples_by_mod[mod] = raw
        if len(samples_by_mod) == 3:
            break

    assert len(samples_by_mod) == 3
    severities = set()
    for mod in (0, 1, 2):
        res = mock_client.post(
            "/api/v1/screenings/analyze",
            files={"image": (f"sample_{mod}.png", samples_by_mod[mod], "image/png")},
            data=_valid_form_data(),
        )
        assert res.status_code == 200
        severities.add(res.json()["primary_prediction"]["severity_level"])

    assert severities == {"TINGGI", "SEDANG", "RENDAH"}
