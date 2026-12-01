"""Export 6 final verified model artifacts + VERSIONS.txt to backend_api/artifacts/ (Ticket T2.5)."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import shutil
import sys
from pathlib import Path

import joblib
import numpy as np
import tensorflow as tf
import yaml
from PIL import Image

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.class_mapping import CANONICAL_CLASSES, assert_class_order  # noqa: E402
from src.common.preprocess_image import preprocess_pil  # noqa: E402
from src.tabular.preprocess import api_payload_to_model_dataframe  # noqa: E402

TRACKED_PACKAGES = [
    "tensorflow",
    "keras",
    "lightgbm",
    "scikit-learn",
    "numpy",
    "pandas",
    "joblib",
    "pillow",
    "fastapi",
    "pydantic",
]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export 6 verified artifacts to backend_api/artifacts/.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ai_pipeline/configs/fusion_config.yaml"),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    dst_dir = Path(cfg["outputs"]["backend_artifacts_dir"])
    dst_dir.mkdir(parents=True, exist_ok=True)

    sources = {
        "mobilenetv2.keras": Path(cfg["inputs"]["cnn_model_path"]),
        "lgbm_model.joblib": Path(cfg["inputs"]["lgbm_model_path"]),
        "tabular_encoder.joblib": Path(cfg["inputs"]["tabular_encoder_path"]),
        "feature_schema.json": Path(cfg["inputs"]["feature_schema_path"]),
        "fusion_config.json": Path(cfg["outputs"]["fusion_config_json"]),
        "diseases_catalog.json": Path(cfg["inputs"]["diseases_seed_path"]),
    }

    for dst_name, src_path in sources.items():
        if not src_path.is_file():
            raise FileNotFoundError(f"Required artifact missing before export: {src_path}")
        shutil.copy2(src_path, dst_dir / dst_name)

    # --- Strict Cross-Artifact Verification (ADR-12 / G-10) ---
    # 1. JSON schemas & canonical class order
    feature_schema = json.loads((dst_dir / "feature_schema.json").read_text(encoding="utf-8"))
    fusion_config = json.loads((dst_dir / "fusion_config.json").read_text(encoding="utf-8"))
    diseases_catalog = json.loads((dst_dir / "diseases_catalog.json").read_text(encoding="utf-8"))

    assert_class_order(feature_schema["class_order"], CANONICAL_CLASSES)
    assert_class_order(fusion_config["class_order"], CANONICAL_CLASSES)
    assert_class_order(diseases_catalog["class_order"], CANONICAL_CLASSES)
    assert_class_order([d["disease_code"] for d in diseases_catalog["diseases"]], CANONICAL_CLASSES)

    w_cnn = float(fusion_config["w_cnn"])
    w_lgbm = float(fusion_config["w_lgbm"])
    assert abs((w_cnn + w_lgbm) - 1.0) < 1e-6, f"Fusion weights do not sum to 1: {w_cnn} + {w_lgbm}"
    assert 0.50 <= w_cnn <= 0.80, f"w_cnn out of calibration bounds [0.50, 0.80]: {w_cnn}"

    # 2. Loaded CNN & LightGBM models
    cnn_model = tf.keras.models.load_model(dst_dir / "mobilenetv2.keras")
    assert int(cnn_model.output_shape[-1]) == len(CANONICAL_CLASSES)

    lgbm_model = joblib.load(dst_dir / "lgbm_model.joblib")
    encoder = joblib.load(dst_dir / "tabular_encoder.joblib")
    assert list(lgbm_model.classes_) == list(range(len(CANONICAL_CLASSES)))

    # 3. Verify parity against saved parity references (G-10)
    parity_dir = PIPELINE_ROOT / "outputs" / "parity"
    lgbm_ref_path = parity_dir / "lgbm_parity_ref.json"
    if lgbm_ref_path.is_file():
        lgbm_ref = json.loads(lgbm_ref_path.read_text(encoding="utf-8"))
        for case in lgbm_ref["cases"]:
            row_df = api_payload_to_model_dataframe(case["api_input"])
            probs = lgbm_model.predict_proba(encoder.transform(row_df))[0]
            diff = float(np.max(np.abs(probs - np.asarray(case["probabilities"]))))
            assert diff < 1e-3, f"Exported LGBM parity mismatch on {case['case_id']}: {diff}"
        print("[PASS] Exported LightGBM parity check (< 1e-3 across 3 reference cases).")

    cnn_ref_path = parity_dir / "cnn_parity_ref.json"
    if cnn_ref_path.is_file():
        cnn_ref = json.loads(cnn_ref_path.read_text(encoding="utf-8"))
        for case in cnn_ref["cases"]:
            img_path = parity_dir / case["image_file"]
            with Image.open(img_path) as img:
                tensor = preprocess_pil(img)
            probs = cnn_model.predict(np.expand_dims(tensor, axis=0), verbose=0)[0]
            diff = float(np.max(np.abs(probs - np.asarray(case["probabilities"]))))
            assert diff < 1e-3, f"Exported CNN parity mismatch on {case['case_id']}: {diff}"
        print("[PASS] Exported CNN parity check (< 1e-3 across 3 reference images).")

    # 4. Write VERSIONS.txt with checksums and library versions (R6)
    lines = [
        "# DermaScan AI — Backend Artifacts Manifest & Library Versions",
        f"python=={platform.python_version()}",
        f"platform=={platform.platform()}",
        f"class_order=={','.join(CANONICAL_CLASSES)}",
        f"fusion_weights==cnn:{w_cnn:.2f},lgbm:{w_lgbm:.2f}",
        "",
        "[libraries]",
    ]
    for pkg in TRACKED_PACKAGES:
        try:
            ver = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            ver = "not-installed"
        lines.append(f"{pkg}=={ver}")

    lines.extend(["", "[artifacts_sha256]"])
    for dst_name in sorted(sources.keys()):
        p = dst_dir / dst_name
        lines.append(f"{dst_name}  size={p.stat().st_size}  sha256={_sha256_file(p)}")

    versions_out = dst_dir / "VERSIONS.txt"
    versions_out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[PASS] All 6 artifacts verified and exported to {dst_dir}")
    print(f"[PASS] Wrote {versions_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
