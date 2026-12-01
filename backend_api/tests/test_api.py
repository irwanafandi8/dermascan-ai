"""Contract, validation, parity, and latency tests (TESTING.md section 2, B-01..B-14).

Contract tests run in BOTH modes (mock and real). Mock-only / real-only cases are marked inline.
"""

from __future__ import annotations

import hashlib
import io
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import CLASS_ORDER, MAX_IMAGE_BYTES
from app.main import create_app
from app.services.fusion_service import FusionService

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent
PARITY_DIR = REPO_ROOT / "ai_pipeline" / "outputs" / "parity"
ARTIFACTS_DIR = BACKEND_DIR / "artifacts"
PARITY_TOLERANCE = 1e-3


def _make_image_bytes(fmt: str = "JPEG", color: tuple[int, int, int] = (120, 80, 60), size: int = 64) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (size, size), color=color).save(buf, format=fmt)
    return buf.getvalue()


def _valid_form() -> dict[str, str]:
    return {
        "age": "45", "gender": "L", "body_location": "FACE",
        "is_itching": "1", "is_painful": "0", "is_growing": "1", "is_bleeding": "0",
        "is_changed": "1", "is_elevated": "1", "duration_days": "30",
    }


def _post(client: TestClient, img: bytes, name: str = "lesion.jpg", mime: str = "image/jpeg", data=None):
    return client.post(
        "/api/v1/screenings/analyze",
        files={"image": (name, img, mime)},
        data=data if data is not None else _valid_form(),
    )


# ----------------------------------------------------------------------------- fixtures
@pytest.fixture(scope="module")
def mock_client():
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("USE_MOCK_MODELS", "true")
        with TestClient(create_app()) as client:
            yield client


@pytest.fixture(scope="module")
def real_client():
    if not (ARTIFACTS_DIR / "mobilenetv2.keras").is_file():
        pytest.skip("Real artifacts not exported to backend_api/artifacts/")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("USE_MOCK_MODELS", "false")
        with TestClient(create_app()) as client:
            assert client.app.state.models_loaded == {"cnn": True, "lgbm": True}
            yield client


@pytest.fixture(scope="module", params=["mock", "real"])
def client(request):
    """Same test body executed against mock mode and real mode."""
    return request.getfixturevalue(f"{request.param}_client")


# ----------------------------------------------------------------------------- B-01 / B-02
def test_b01_health(client: TestClient) -> None:
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["mode"] in ("mock", "real")
    assert body["classes"] == CLASS_ORDER
    assert abs(body["fusion_weights"]["cnn"] + body["fusion_weights"]["lgbm"] - 1.0) < 1e-6
    if body["mode"] == "real":
        assert body["models_loaded"] == {"cnn": True, "lgbm": True}


def test_b02_diseases(client: TestClient) -> None:
    res = client.get("/api/v1/diseases")
    assert res.status_code == 200
    body = res.json()
    assert len(body["diseases"]) == 6
    assert [d["disease_code"] for d in body["diseases"]] == CLASS_ORDER


# ----------------------------------------------------------------------------- B-03 / B-04
def test_b03_analyze_valid_jpeg(client: TestClient) -> None:
    res = _post(client, _make_image_bytes("JPEG"))
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "success"
    assert isinstance(body["inference_time_ms"], int)
    top = body["top_predictions"]
    assert [t["rank_order"] for t in top] == [1, 2, 3]
    fusion = [t["fusion_prob"] for t in top]
    assert fusion == sorted(fusion, reverse=True)
    assert body["primary_prediction"]["final_confidence"] == top[0]["fusion_prob"]
    assert body["primary_prediction"]["disease_code"] == top[0]["disease_code"]
    assert "bukan merupakan diagnosis" in body["medical_disclaimer"].lower()
    for t in top:
        for key in ("cnn_prob", "lgbm_prob", "fusion_prob"):
            assert 0.0 <= t[key] <= 100.0
            assert round(t[key], 2) == t[key]


def test_b04_analyze_valid_png(client: TestClient) -> None:
    res = _post(client, _make_image_bytes("PNG", (10, 200, 30)), "lesion.png", "image/png")
    assert res.status_code == 200
    assert res.json()["status"] == "success"


# ----------------------------------------------------------------------------- B-05 / B-06
def test_b05_non_image_400(client: TestClient) -> None:
    res = _post(client, b"plain text pretending to be a jpeg", "fake.jpg")
    assert res.status_code == 400
    body = res.json()
    assert body["status"] == "error" and body["error_code"] == "INVALID_IMAGE_FORMAT"


def test_b06_oversize_413(client: TestClient) -> None:
    res = _post(client, b"\xff\xd8\xff" + b"\x00" * (MAX_IMAGE_BYTES + 10), "huge.jpg")
    assert res.status_code == 413
    body = res.json()
    assert body["status"] == "error" and body["error_code"] == "IMAGE_TOO_LARGE"


# ----------------------------------------------------------------------------- B-07 / B-08
@pytest.mark.parametrize(
    "override",
    [{"age": "130"}, {"gender": "X"}, {"body_location": "KNEE"}, {"is_itching": "2"}],
)
def test_b07_validation_standard_envelope(client: TestClient, override: dict) -> None:
    data = _valid_form()
    data.update(override)
    res = _post(client, _make_image_bytes(), data=data)
    assert res.status_code == 422
    body = res.json()
    assert body["status"] == "error" and body["error_code"] == "VALIDATION_ERROR"
    assert "detail" not in body
    assert isinstance(body["details"], list) and body["details"]


def test_b08_missing_required_field_422(client: TestClient) -> None:
    for missing in ("age", "gender", "body_location", "is_itching"):
        data = _valid_form()
        del data[missing]
        res = _post(client, _make_image_bytes(), data=data)
        assert res.status_code == 422
        body = res.json()
        assert body["status"] == "error" and body["error_code"] == "VALIDATION_ERROR"
        assert any(missing in d["field"] for d in body["details"])


# ----------------------------------------------------------------------------- B-09
def test_b09_stateless_no_new_files(client: TestClient) -> None:
    def listing() -> set[Path]:
        return {p for p in BACKEND_DIR.rglob("*") if "__pycache__" not in p.parts and ".pytest_cache" not in p.parts}

    before = listing()
    assert _post(client, _make_image_bytes()).status_code == 200
    assert _post(client, b"not an image").status_code == 400
    assert listing() == before


# ----------------------------------------------------------------------------- B-10
def test_b10_fusion_probabilities_sum_to_100() -> None:
    catalog = json.loads((ARTIFACTS_DIR / "diseases_catalog.json").read_text(encoding="utf-8"))["diseases"]
    svc = FusionService({"cnn": 0.5, "lgbm": 0.5}, catalog)
    rng = np.random.default_rng(42)
    for _ in range(20):
        p_cnn = rng.dirichlet(np.ones(6))
        p_lgbm = rng.dirichlet(np.ones(6))
        fused = svc.fuse_probabilities(p_cnn, p_lgbm)
        assert abs(fused.sum() * 100.0 - 100.0) < 0.05
        payload = svc.build_response(p_cnn, p_lgbm, inference_time_ms=1)
        assert payload["top_predictions"][0]["fusion_prob"] == payload["primary_prediction"]["final_confidence"]
        assert int(np.argmax(fused)) == CLASS_ORDER.index(payload["primary_prediction"]["disease_code"])


# ----------------------------------------------------------------------------- B-11
def test_b11_model_not_ready_when_mock_off(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("USE_MOCK_MODELS", "false")
    monkeypatch.setenv("ARTIFACTS_DIR", str(tmp_path))  # empty dir -> no artifacts
    with TestClient(create_app()) as c:
        # Catalog falls back to fixtures, so /diseases still works.
        assert c.get("/api/v1/diseases").status_code == 200
        health = c.get("/api/v1/health").json()
        assert health["mode"] == "real" and health["status"] == "degraded"
        res = _post(c, _make_image_bytes())
        assert res.status_code == 503
        body = res.json()
        assert body["status"] == "error" and body["error_code"] == "MODEL_NOT_READY"


# ----------------------------------------------------------------------------- B-12
def test_b12_mock_three_distinct_severities(mock_client: TestClient) -> None:
    samples: dict[int, bytes] = {}
    for c in range(256):
        raw = _make_image_bytes("PNG", (c, (c * 3) % 256, (c * 7) % 256))
        samples.setdefault(int(hashlib.sha256(raw).hexdigest(), 16) % 3, raw)
        if len(samples) == 3:
            break
    assert len(samples) == 3
    severities = []
    for mod in (0, 1, 2):
        res = _post(mock_client, samples[mod], "s.png", "image/png")
        assert res.status_code == 200
        severities.append(res.json()["primary_prediction"]["severity_level"])
    assert set(severities) == {"TINGGI", "SEDANG", "RENDAH"}
    # Deterministic: same bytes -> same answer
    again = _post(mock_client, samples[0], "s.png", "image/png").json()["primary_prediction"]["severity_level"]
    assert again == severities[0]


# ----------------------------------------------------------------------------- B-13 (real only)
def test_b13_cnn_parity_against_training_reference(real_client: TestClient) -> None:
    ref = json.loads((PARITY_DIR / "cnn_parity_ref.json").read_text(encoding="utf-8"))
    assert ref["class_order"] == CLASS_ORDER
    cnn = real_client.app.state.cnn_service
    for case in ref["cases"]:
        with Image.open(PARITY_DIR / case["image_file"]) as img:
            probs = cnn.predict(img)
        diff = float(np.max(np.abs(probs - np.asarray(case["probabilities"]))))
        assert diff < PARITY_TOLERANCE, f"{case['case_id']}: max diff {diff}"


def test_b13_lgbm_parity_against_training_reference(real_client: TestClient) -> None:
    ref = json.loads((PARITY_DIR / "lgbm_parity_ref.json").read_text(encoding="utf-8"))
    assert ref["class_order"] == CLASS_ORDER
    lgbm = real_client.app.state.lgbm_service
    for case in ref["cases"]:
        probs = lgbm.predict(case["api_input"])
        diff = float(np.max(np.abs(probs - np.asarray(case["probabilities"]))))
        assert diff < PARITY_TOLERANCE, f"{case['case_id']}: max diff {diff}"


def test_b13_preprocess_identical_to_training_function(real_client: TestClient) -> None:
    """Bit-for-bit: backend preprocessing == ai_pipeline preprocess_pil."""
    sys.path.insert(0, str(REPO_ROOT / "ai_pipeline"))
    try:
        from src.common.preprocess_image import preprocess_pil
    finally:
        sys.path.pop(0)
    rng = np.random.default_rng(7)
    img = Image.fromarray(rng.integers(0, 256, size=(300, 410, 3), dtype=np.uint8), mode="RGB")
    expected = preprocess_pil(img)
    actual = real_client.app.state.cnn_service.preprocess(img)
    np.testing.assert_array_equal(actual, expected)


# ----------------------------------------------------------------------------- B-14 (real only)
@pytest.mark.slow
def test_b14_median_latency_under_5s(real_client: TestClient) -> None:
    img = _make_image_bytes("JPEG", size=1024)
    wall: list[float] = []
    for _ in range(10):
        t0 = time.perf_counter()
        res = _post(real_client, img)
        wall.append(time.perf_counter() - t0)
        assert res.status_code == 200
    median = statistics.median(wall)
    p95 = sorted(wall)[int(round(0.95 * (len(wall) - 1)))]
    print(f"\n[B-14] end-to-end median={median:.3f}s p95={p95:.3f}s all={[round(w, 3) for w in wall]}")
    assert median <= 5.0
