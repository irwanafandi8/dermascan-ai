"""Stage 2 MobileNetV2 fine-tuning on PAD-UFES-20 (6 canonical classes, Ticket T2.4).

Supports both:
- Two-Stage Transfer Learning (default): loads Stage 1 HAM10000 backbone.
- Direct ImageNet baseline (`--direct-imagenet`): loads ImageNet backbone directly.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from PIL import Image

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.cnn.dataset import build_cached_dataset, compute_balanced_class_weights  # noqa: E402
from src.cnn.evaluate import evaluate_cnn_model, plot_training_curves  # noqa: E402
from src.cnn.model import build_stage2_model  # noqa: E402
from src.cnn.train import run_two_phase_training  # noqa: E402
from src.common.class_mapping import CANONICAL_CLASSES, assert_class_order  # noqa: E402
from src.common.preprocess_image import preprocess_pil  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402


def resolve_profile(profile_arg: str, profile_report: Path) -> str:
    if profile_arg != "auto":
        return profile_arg
    if profile_report.is_file():
        text = profile_report.read_text(encoding="utf-8")
        for key in ("cpu_minimal", "cpu_fast", "gpu"):
            if f"`{key}`" in text:
                return key
    return "cpu_fast"


def _index_raw_images(raw_dir: Path) -> dict[str, Path]:
    exts = {".jpg", ".jpeg", ".png"}
    mapping: dict[str, Path] = {}
    for p in raw_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts:
            mapping[p.name] = p
            mapping.setdefault(p.stem, p)
    return mapping


def _export_cnn_parity_references(
    model: Any,
    test_df: pd.DataFrame,
    raw_dir: Path,
    parity_dir: Path,
) -> Path:
    """Save 3 test images and their exact CNN probabilities using `preprocess_pil` (G-10)."""
    parity_dir.mkdir(parents=True, exist_ok=True)
    img_map = _index_raw_images(raw_dir)

    # Pick 3 representative classes (BCC, ACK, NEV) from test split
    selected_rows: list[pd.Series] = []
    for target_cls in ("BCC", "ACK", "NEV"):
        subset = test_df[test_df["diagnostic"] == target_cls]
        if len(subset) > 0:
            selected_rows.append(subset.iloc[0])
    if len(selected_rows) < 3:
        selected_rows = [test_df.iloc[i] for i in range(3)]

    cases: list[dict[str, Any]] = []
    for idx, row in enumerate(selected_rows):
        img_id = str(row["img_id"])
        src_path = img_map.get(img_id) or img_map.get(Path(img_id).stem)
        if src_path is None:
            raise FileNotFoundError(f"Raw image not found for parity export: {img_id}")

        # Save a standardized RGB PNG copy inside outputs/parity/ for standalone backend tests
        out_img_name = f"cnn_parity_{idx}.png"
        out_img_path = parity_dir / out_img_name
        with Image.open(src_path) as raw_img:
            rgb = raw_img.convert("RGB")
            rgb.save(out_img_path, format="PNG")

        # Run inference using exact `preprocess_pil` on the saved parity image
        with Image.open(out_img_path) as saved_img:
            tensor = preprocess_pil(saved_img)
        probs = model.predict(np.expand_dims(tensor, axis=0), verbose=0)[0]
        assert len(probs) == len(CANONICAL_CLASSES)

        cases.append(
            {
                "case_id": f"cnn_parity_{idx}",
                "source_img_id": img_id,
                "true_label": str(row["diagnostic"]),
                "image_file": out_img_name,
                "probabilities": [round(float(p), 8) for p in probs],
                "probabilities_by_class": {
                    cls: round(float(p), 8) for cls, p in zip(CANONICAL_CLASSES, probs)
                },
            }
        )

    ref_path = parity_dir / "cnn_parity_ref.json"
    payload = {
        "version": 1,
        "class_order": list(CANONICAL_CLASSES),
        "tolerance": 1e-3,
        "cases": cases,
    }
    ref_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return ref_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train CNN Stage 2 (PAD-UFES-20, 6 classes).")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ai_pipeline/configs/cnn_pad_ufes.yaml"),
    )
    parser.add_argument(
        "--profile",
        type=str,
        choices=["auto", "gpu", "cpu_fast", "cpu_minimal"],
        default="auto",
    )
    parser.add_argument(
        "--direct-imagenet",
        action="store_true",
        help="Train Direct ImageNet baseline without Stage 1 HAM10000 backbone.",
    )
    parser.add_argument("--resume", action="store_true", help="Resume from latest Stage 2 checkpoint.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed = int(cfg.get("seed", 42))
    seed_everything(seed)

    class_order = list(cfg["dataset"]["class_order"])
    assert_class_order(class_order, CANONICAL_CLASSES)

    logs_dir = Path(cfg["outputs"]["logs_dir"])
    figures_dir = Path(cfg["outputs"]["figures_dir"])
    tables_dir = Path(cfg["outputs"]["tables_dir"])
    checkpoints_dir = Path(cfg["outputs"]["checkpoints_dir"])
    parity_dir = Path(cfg["outputs"]["parity_dir"])

    profile_key = resolve_profile(args.profile, logs_dir / "training_profile.md")
    prof_cfg = cfg["training"]["profiles"][profile_key]
    batch_size = int(cfg["training"]["batch_size"])

    splits_df = pd.read_csv(Path(cfg["dataset"]["splits_csv"]))
    train_df = splits_df[splits_df["split"] == "train"].reset_index(drop=True)
    val_df = splits_df[splits_df["split"] == "val"].reset_index(drop=True)
    test_df = splits_df[splits_df["split"] == "test"].reset_index(drop=True)

    # Anti-leakage assertion (G-02)
    assert set(train_df["patient_id"]).isdisjoint(set(val_df["patient_id"]))
    assert set(train_df["patient_id"]).isdisjoint(set(test_df["patient_id"]))
    assert set(val_df["patient_id"]).isdisjoint(set(test_df["patient_id"]))

    cache_dir = Path(cfg["dataset"]["cache_dir"])
    train_ds, y_train = build_cached_dataset(
        df=train_df,
        id_col="img_id",
        label_col="diagnostic",
        class_order=class_order,
        cache_dir=cache_dir,
        batch_size=batch_size,
        is_training=True,
        aug_cfg=cfg.get("augmentation"),
        seed=seed,
    )
    val_ds, y_val = build_cached_dataset(
        df=val_df,
        id_col="img_id",
        label_col="diagnostic",
        class_order=class_order,
        cache_dir=cache_dir,
        batch_size=batch_size,
        is_training=False,
        seed=seed,
    )
    test_ds, y_test = build_cached_dataset(
        df=test_df,
        id_col="img_id",
        label_col="diagnostic",
        class_order=class_order,
        cache_dir=cache_dir,
        batch_size=batch_size,
        is_training=False,
        seed=seed,
    )

    class_weights = compute_balanced_class_weights(y_train, num_classes=len(class_order))
    mode_label = "direct_imagenet" if args.direct_imagenet else "two_stage"
    print(
        f"=== CNN STAGE 2 ({mode_label.upper()}) | profile={profile_key} | "
        f"train={len(train_df)} val={len(val_df)} test={len(test_df)} ==="
    )
    print("Balanced class_weights:", {class_order[k]: round(v, 3) for k, v in class_weights.items()})

    stage1_backbone_path = Path(cfg["model"]["stage1_backbone_path"])
    if not args.direct_imagenet and not stage1_backbone_path.is_file():
        raise FileNotFoundError(f"Stage 1 backbone not found: {stage1_backbone_path}")

    t0 = time.perf_counter()
    model, _ = build_stage2_model(
        num_classes=len(class_order),
        dropout=float(cfg["model"]["dropout"]),
        stage1_backbone_path=stage1_backbone_path,
        direct_imagenet=args.direct_imagenet,
    )

    run_prefix = "stage2_direct" if args.direct_imagenet else "stage2_twostage"
    model, train_info = run_two_phase_training(
        model=model,
        train_ds=train_ds,
        val_ds=val_ds,
        class_weight=class_weights,
        phase_a_epochs=int(prof_cfg["phase_a_epochs"]),
        phase_a_lr=float(prof_cfg["phase_a_lr"]),
        phase_b_epochs=int(prof_cfg["phase_b_epochs"]),
        phase_b_lr=float(prof_cfg["phase_b_lr"]),
        unfreeze_layers=int(cfg["training"]["unfreeze_last_n_layers"]),
        early_stopping_patience=int(cfg["training"]["early_stopping_patience"]),
        checkpoints_dir=checkpoints_dir,
        logs_dir=logs_dir,
        run_prefix=run_prefix,
        resume=args.resume,
    )

    # Assert output shape matches 6 canonical classes
    assert int(model.output_shape[-1]) == len(CANONICAL_CLASSES)

    model_out = Path(
        cfg["outputs"]["direct_model_path"] if args.direct_imagenet else cfg["outputs"]["model_path"]
    )
    model_out.parent.mkdir(parents=True, exist_ok=True)
    model.save(model_out)
    elapsed_min = (time.perf_counter() - t0) / 60.0

    # Curves & Confusion Matrices (300 DPI)
    curves_out = figures_dir / (
        "cnn_direct_curves.png" if args.direct_imagenet else "cnn_stage2_curves.png"
    )
    plot_training_curves(
        history=train_info["history"],
        phase_b_start_epoch=train_info["phase_b_start_epoch"],
        title=f"CNN {'Direct ImageNet' if args.direct_imagenet else 'Stage 2 Two-Stage'} Training Curves (PAD-UFES-20)",
        out_path=curves_out,
        dpi=300,
    )

    cm_out = figures_dir / (
        "cm_cnn_direct_pad_ufes.png" if args.direct_imagenet else "cm_cnn_pad_ufes.png"
    )
    metrics_csv_out = tables_dir / (
        "metrics_cnn_direct_per_class.csv" if args.direct_imagenet else "metrics_cnn_stage2_per_class.csv"
    )
    val_metrics, _ = evaluate_cnn_model(
        model=model,
        dataset=val_ds,
        y_true=y_val,
        class_names=class_order,
        cm_path=checkpoints_dir / f"{run_prefix}_val_cm.png",
        metrics_csv_path=tables_dir / f"metrics_{run_prefix}_val.csv",
        title=f"Confusion Matrix — {mode_label} Val (n={len(y_val)})",
    )
    test_metrics, _ = evaluate_cnn_model(
        model=model,
        dataset=test_ds,
        y_true=y_test,
        class_names=class_order,
        cm_path=cm_out,
        metrics_csv_path=metrics_csv_out,
        title=f"Confusion Matrix — CNN {'Direct' if args.direct_imagenet else 'Two-Stage'} PAD-UFES-20 Test (n={len(y_test)})",
    )

    parity_path_str = None
    if not args.direct_imagenet:
        parity_path = _export_cnn_parity_references(
            model=model,
            test_df=test_df,
            raw_dir=Path(cfg["dataset"]["raw_dir"]),
            parity_dir=parity_dir,
        )
        parity_path_str = str(parity_path)

    summary = {
        "mode": mode_label,
        "profile": profile_key,
        "class_order": class_order,
        "elapsed_minutes": round(elapsed_min, 2),
        "val_accuracy": val_metrics["accuracy"],
        "val_macro_f1": val_metrics["macro_f1"],
        "val_balanced_accuracy": val_metrics["balanced_accuracy"],
        "test_accuracy": test_metrics["accuracy"],
        "test_macro_f1": test_metrics["macro_f1"],
        "test_balanced_accuracy": test_metrics["balanced_accuracy"],
        "test_recall_MEL": test_metrics["recall_MEL"],
        "test_recall_BCC": test_metrics["recall_BCC"],
        "test_recall_SCC": test_metrics["recall_SCC"],
        "test_mean_cancer_recall": test_metrics["mean_cancer_recall"],
        "test_per_class": test_metrics["per_class"],
        "model_path": str(model_out),
        "curves_path": str(curves_out),
        "cm_path": str(cm_out),
        "parity_ref_path": parity_path_str,
    }
    summary_out = logs_dir / f"cnn_{mode_label}_summary.json"
    summary_out.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\n=== CNN {mode_label.upper()} SUMMARY ===")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
