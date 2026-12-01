"""Stage 1 MobileNetV2 pretraining on HAM10000 (7 classes, Ticket T2.3)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd
import yaml

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.cnn.dataset import (  # noqa: E402
    build_cached_dataset,
    cap_samples_per_class,
    compute_balanced_class_weights,
)
from src.cnn.evaluate import evaluate_cnn_model, plot_training_curves  # noqa: E402
from src.cnn.model import build_stage1_model, extract_and_save_backbone  # noqa: E402
from src.cnn.train import run_two_phase_training  # noqa: E402
from src.common.class_mapping import HAM_CLASSES, assert_class_order  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402


def resolve_profile(profile_arg: str, profile_report: Path) -> str:
    """Resolve `auto` from training_profile.md or return explicit profile key."""
    if profile_arg != "auto":
        return profile_arg
    if profile_report.is_file():
        text = profile_report.read_text(encoding="utf-8")
        for key in ("cpu_minimal", "cpu_fast", "gpu"):
            if f"`{key}`" in text:
                return key
    return "cpu_fast"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train CNN Stage 1 (MobileNetV2 on HAM10000).")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("ai_pipeline/configs/cnn_ham10000.yaml"),
    )
    parser.add_argument(
        "--profile",
        type=str,
        choices=["auto", "gpu", "cpu_fast", "cpu_minimal"],
        default="auto",
    )
    parser.add_argument("--resume", action="store_true", help="Resume from latest Stage 1 checkpoint.")
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run a fast 1-epoch mini smoke test on a tiny subset without touching real outputs.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed = int(cfg.get("seed", 42))
    seed_everything(seed)

    class_order = list(cfg["dataset"]["class_order"])
    assert_class_order(class_order, HAM_CLASSES)

    logs_dir = Path(cfg["outputs"]["logs_dir"])
    profile_key = resolve_profile(args.profile, logs_dir / "training_profile.md")
    prof_cfg = cfg["training"]["profiles"][profile_key]
    batch_size = int(cfg["training"]["batch_size"])

    splits_df = pd.read_csv(Path(cfg["dataset"]["splits_csv"]))
    train_df = splits_df[splits_df["split"] == "train"].reset_index(drop=True)
    val_df = splits_df[splits_df["split"] == "val"].reset_index(drop=True)

    # Anti-leakage assertion (G-02)
    assert set(train_df["lesion_id"]).isdisjoint(set(val_df["lesion_id"])), "HAM lesion_id leakage!"

    if args.smoke_test:
        print("=== STAGE 1 SMOKE TEST MODE ===")
        train_df = cap_samples_per_class(train_df, label_col="dx", max_per_class=10, seed=seed)
        val_df = cap_samples_per_class(val_df, label_col="dx", max_per_class=5, seed=seed)
        phase_a_epochs, phase_b_epochs = 1, 1
        checkpoints_dir = Path(cfg["outputs"]["checkpoints_dir"]) / "smoke_stage1"
        backbone_path = checkpoints_dir / "mobilenetv2_ham10000_backbone_smoke.keras"
        cm_path = checkpoints_dir / "cm_smoke.png"
        curves_path = checkpoints_dir / "curves_smoke.png"
        metrics_csv_path = checkpoints_dir / "metrics_smoke.csv"
        run_prefix = "stage1_smoke"
    else:
        max_per_class = prof_cfg.get("max_per_class")
        train_df = cap_samples_per_class(train_df, label_col="dx", max_per_class=max_per_class, seed=seed)
        phase_a_epochs = int(prof_cfg["phase_a_epochs"])
        phase_b_epochs = int(prof_cfg["phase_b_epochs"])
        checkpoints_dir = Path(cfg["outputs"]["checkpoints_dir"])
        backbone_path = Path(cfg["outputs"]["backbone_path"])
        cm_path = Path(cfg["outputs"]["figures_dir"]) / "cm_cnn_ham10000.png"
        curves_path = Path(cfg["outputs"]["figures_dir"]) / "cnn_stage1_curves.png"
        metrics_csv_path = Path(cfg["outputs"]["tables_dir"]) / "metrics_cnn_ham10000_val.csv"
        run_prefix = "stage1"

    print(
        f"Profile={profile_key} | train={len(train_df)} | val={len(val_df)} | "
        f"Phase A={phase_a_epochs} ep | Phase B={phase_b_epochs} ep"
    )

    cache_dir = Path(cfg["dataset"]["cache_dir"])
    train_ds, y_train = build_cached_dataset(
        df=train_df,
        id_col="image_id",
        label_col="dx",
        class_order=class_order,
        cache_dir=cache_dir,
        batch_size=batch_size,
        is_training=True,
        aug_cfg=cfg.get("augmentation"),
        seed=seed,
    )
    val_ds, y_val = build_cached_dataset(
        df=val_df,
        id_col="image_id",
        label_col="dx",
        class_order=class_order,
        cache_dir=cache_dir,
        batch_size=batch_size,
        is_training=False,
        seed=seed,
    )

    class_weights = compute_balanced_class_weights(y_train, num_classes=len(class_order))
    print("Balanced class_weights:", {class_order[k]: round(v, 3) for k, v in class_weights.items()})

    t0 = time.perf_counter()
    model, _ = build_stage1_model(
        num_classes=len(class_order),
        dropout=float(cfg["model"]["dropout"]),
        weights=cfg["model"].get("weights", "imagenet"),
    )

    model, train_info = run_two_phase_training(
        model=model,
        train_ds=train_ds,
        val_ds=val_ds,
        class_weight=class_weights,
        phase_a_epochs=phase_a_epochs,
        phase_a_lr=float(prof_cfg["phase_a_lr"]),
        phase_b_epochs=phase_b_epochs,
        phase_b_lr=float(prof_cfg["phase_b_lr"]),
        unfreeze_layers=int(cfg["training"]["unfreeze_last_n_layers"]),
        early_stopping_patience=int(cfg["training"]["early_stopping_patience"]),
        checkpoints_dir=checkpoints_dir,
        logs_dir=logs_dir if not args.smoke_test else checkpoints_dir,
        run_prefix=run_prefix,
        resume=args.resume,
    )

    # Save backbone without classification head
    extract_and_save_backbone(model, backbone_path)
    assert backbone_path.is_file(), f"Backbone not saved at {backbone_path}"
    elapsed_min = (time.perf_counter() - t0) / 60.0

    # Curves & Confusion Matrix (300 DPI)
    plot_training_curves(
        history=train_info["history"],
        phase_b_start_epoch=train_info["phase_b_start_epoch"],
        title=f"CNN Stage 1 Training Curves (HAM10000, profile={profile_key})",
        out_path=curves_path,
        dpi=300,
    )
    metrics, _ = evaluate_cnn_model(
        model=model,
        dataset=val_ds,
        y_true=y_val,
        class_names=class_order,
        cm_path=cm_path,
        metrics_csv_path=metrics_csv_path,
        title=f"Confusion Matrix — CNN Stage 1 HAM10000 Val (n={len(y_val)})",
    )

    summary = {
        "profile": profile_key,
        "smoke_test": args.smoke_test,
        "train_samples": len(train_df),
        "val_samples": len(val_df),
        "elapsed_minutes": round(elapsed_min, 2),
        "val_accuracy": metrics["accuracy"],
        "val_macro_f1": metrics["macro_f1"],
        "val_balanced_accuracy": metrics["balanced_accuracy"],
        "per_class": metrics["per_class"],
        "backbone_path": str(backbone_path),
        "curves_path": str(curves_path),
        "cm_path": str(cm_path),
    }
    summary_path = (checkpoints_dir if args.smoke_test else logs_dir) / "cnn_stage1_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n=== STAGE 1 SUMMARY ===")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
