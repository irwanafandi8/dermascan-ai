"""Two-phase CNN training loop with per-epoch checkpointing and --resume support."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import tensorflow as tf

from src.cnn.model import get_backbone_submodel, unfreeze_last_n_layers


class _ResumeStateCallback(tf.keras.callbacks.Callback):
    """Persist latest completed phase & epoch after every epoch for reliable --resume."""

    def __init__(self, state_path: Path, phase: str, latest_ckpt_path: Path) -> None:
        super().__init__()
        self.state_path = state_path
        self.phase = phase
        self.latest_ckpt_path = latest_ckpt_path

    def on_epoch_end(self, epoch: int, logs: dict[str, Any] | None = None) -> None:
        self.model.save(self.latest_ckpt_path)
        payload = {
            "phase": self.phase,
            "last_completed_epoch": int(epoch + 1),
            "val_loss": float(logs["val_loss"]) if logs and "val_loss" in logs else None,
            "val_accuracy": float(logs["val_accuracy"]) if logs and "val_accuracy" in logs else None,
            "latest_checkpoint": str(self.latest_ckpt_path),
        }
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _append_history(combined: dict[str, list[float]], hist: tf.keras.callbacks.History) -> None:
    for key in ("loss", "val_loss", "accuracy", "val_accuracy"):
        if key in hist.history:
            combined[key].extend(float(v) for v in hist.history[key])


def run_two_phase_training(
    model: tf.keras.Model,
    train_ds: tf.data.Dataset,
    val_ds: tf.data.Dataset,
    class_weight: dict[int, float],
    phase_a_epochs: int,
    phase_a_lr: float,
    phase_b_epochs: int,
    phase_b_lr: float,
    unfreeze_layers: int,
    early_stopping_patience: int,
    checkpoints_dir: Path,
    logs_dir: Path,
    run_prefix: str,
    resume: bool = False,
) -> tuple[tf.keras.Model, dict[str, Any]]:
    """Train Phase A (frozen backbone) then Phase B (unfreeze last N layers) with checkpoints."""
    checkpoints_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)

    state_path = checkpoints_dir / f"{run_prefix}_resume_state.json"
    latest_ckpt = checkpoints_dir / f"{run_prefix}_latest.keras"
    best_ckpt = checkpoints_dir / f"{run_prefix}_best.keras"
    history_csv = logs_dir / f"{run_prefix}_history.csv"

    start_phase = "A"
    initial_epoch_a = 0
    initial_epoch_b = 0

    if resume and state_path.is_file() and latest_ckpt.is_file():
        saved = json.loads(state_path.read_text(encoding="utf-8"))
        print(f"[RESUME] Loading checkpoint {latest_ckpt} (state={saved})")
        model = tf.keras.models.load_model(latest_ckpt)
        if saved.get("phase") == "A":
            if int(saved.get("last_completed_epoch", 0)) < phase_a_epochs:
                start_phase = "A"
                initial_epoch_a = int(saved["last_completed_epoch"])
            else:
                start_phase = "B"
                initial_epoch_b = 0
        else:
            start_phase = "B"
            initial_epoch_b = int(saved.get("last_completed_epoch", 0))

    combined: dict[str, list[float]] = {
        "loss": [],
        "val_loss": [],
        "accuracy": [],
        "val_accuracy": [],
    }
    phase_b_start_epoch = 0

    # --- Phase A: Frozen backbone ---
    if start_phase == "A" and initial_epoch_a < phase_a_epochs:
        backbone = get_backbone_submodel(model)
        backbone.trainable = False
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=phase_a_lr),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        callbacks_a = [
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(checkpoints_dir / f"{run_prefix}_phaseA_ep{{epoch:02d}}.keras"),
                save_best_only=False,
            ),
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(best_ckpt),
                monitor="val_loss",
                save_best_only=True,
                mode="min",
            ),
            tf.keras.callbacks.EarlyStopping(
                monitor="val_loss",
                patience=early_stopping_patience,
                restore_best_weights=True,
            ),
            tf.keras.callbacks.CSVLogger(str(history_csv), append=resume and history_csv.is_file()),
            _ResumeStateCallback(state_path, phase="A", latest_ckpt_path=latest_ckpt),
        ]
        print(f"=== {run_prefix.upper()} Phase A (frozen backbone, lr={phase_a_lr}, epochs={phase_a_epochs}) ===")
        hist_a = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=phase_a_epochs,
            initial_epoch=initial_epoch_a,
            class_weight=class_weight,
            callbacks=callbacks_a,
            verbose=1,
        )
        _append_history(combined, hist_a)

    phase_b_start_epoch = len(combined["loss"])

    # --- Phase B: Unfreeze last N layers ---
    if initial_epoch_b < phase_b_epochs:
        backbone = get_backbone_submodel(model)
        unfrozen = unfreeze_last_n_layers(backbone, n_layers=unfreeze_layers)
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=phase_b_lr),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        callbacks_b = [
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(checkpoints_dir / f"{run_prefix}_phaseB_ep{{epoch:02d}}.keras"),
                save_best_only=False,
            ),
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(best_ckpt),
                monitor="val_loss",
                save_best_only=True,
                mode="min",
            ),
            tf.keras.callbacks.EarlyStopping(
                monitor="val_loss",
                patience=early_stopping_patience,
                restore_best_weights=True,
            ),
            tf.keras.callbacks.CSVLogger(str(history_csv), append=True),
            _ResumeStateCallback(state_path, phase="B", latest_ckpt_path=latest_ckpt),
        ]
        print(
            f"=== {run_prefix.upper()} Phase B (unfrozen={unfrozen} layers, lr={phase_b_lr}, epochs={phase_b_epochs}) ==="
        )
        hist_b = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=phase_b_epochs,
            initial_epoch=initial_epoch_b,
            class_weight=class_weight,
            callbacks=callbacks_b,
            verbose=1,
        )
        _append_history(combined, hist_b)

    return model, {
        "history": combined,
        "phase_b_start_epoch": phase_b_start_epoch,
        "best_checkpoint": str(best_ckpt),
        "history_csv": str(history_csv),
    }
