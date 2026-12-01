"""Benchmark MobileNetV2 training speed (50 steps) and select training profile (Ticket T2.0).

Measures steady-state step time for Phase A (frozen backbone) and Phase B (last 30 layers
unfrozen) using cached 224x224 tensors, estimates epoch & total Stage 1 / Stage 2 durations,
and writes `ai_pipeline/outputs/logs/training_profile.md` per ML_SPEC.md section 7.
"""

from __future__ import annotations

import argparse
import math
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf
import yaml

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.preprocess_image import IMAGE_SIZE, preprocess_uint8  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402


def build_mobilenetv2_Classifier(
    num_classes: int = 7,
    dropout: float = 0.3,
) -> tuple[tf.keras.Model, tf.keras.Model, str]:
    """Construct MobileNetV2 head matching Stage 1 architecture."""
    for env_key in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        val = os.environ.get(env_key)
        if val and not Path(val).is_file():
            os.environ.pop(env_key, None)

    weights_used = "imagenet"
    try:
        backbone = tf.keras.applications.MobileNetV2(
            input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
            include_top=False,
            weights="imagenet",
        )
    except Exception as exc:
        print(f"[WARN] Could not download ImageNet weights ({exc}); falling back to weights=None for speed benchmark.")
        weights_used = "none (offline fallback)"
        backbone = tf.keras.applications.MobileNetV2(
            input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
            include_top=False,
            weights=None,
        )

    backbone.trainable = False
    inputs = tf.keras.Input(shape=(IMAGE_SIZE, IMAGE_SIZE, 3))
    x = backbone(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(dropout)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs=inputs, outputs=outputs)
    return model, backbone, weights_used


def load_benchmark_dataset(
    cache_dir: Path,
    batch_size: int,
    num_steps: int,
    num_classes: int = 7,
) -> tf.data.Dataset:
    """Build a cached tensor tf.data pipeline reading real .npy files from cache_224."""
    npy_files = sorted(cache_dir.glob("*.npy"))
    needed = batch_size * (num_steps + 5)
    if npy_files:
        selected = [npy_files[i % len(npy_files)] for i in range(min(len(npy_files), batch_size * 8))]
        imgs = np.stack([np.load(p) for p in selected], axis=0)
    else:
        imgs = np.random.randint(0, 256, size=(batch_size * 4, IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.uint8)

    labels = np.arange(len(imgs), dtype=np.int32) % num_classes
    ds = tf.data.Dataset.from_tensor_slices((imgs, labels))
    ds = ds.repeat(math.ceil(needed / len(imgs)) + 1)
    ds = ds.map(
        lambda img, y: (tf.py_function(preprocess_uint8, [img], tf.float32), y),
        num_parallel_calls=tf.data.AUTOTUNE,
    )
    ds = ds.map(
        lambda x, y: (tf.ensure_shape(x, (IMAGE_SIZE, IMAGE_SIZE, 3)), y),
        num_parallel_calls=tf.data.AUTOTUNE,
    )
    ds = ds.batch(batch_size, drop_remainder=True).prefetch(tf.data.AUTOTUNE)
    return ds


def time_n_steps(
    model: tf.keras.Model,
    dataset: tf.data.Dataset,
    steps: int,
    lr: float,
    warmup_steps: int = 3,
) -> float:
    """Compile model, run warmup steps via model.fit, then return seconds/step over `steps`."""
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
        loss="sparse_categorical_crossentropy",
    )
    model.fit(dataset, epochs=1, steps_per_epoch=warmup_steps, verbose=0)

    t0 = time.perf_counter()
    model.fit(dataset, epochs=1, steps_per_epoch=steps, verbose=0)
    elapsed = time.perf_counter() - t0
    return elapsed / steps


def count_capped_train_rows(splits_csv: Path, max_per_class: int | None) -> int:
    if not splits_csv.is_file():
        return 8001 if max_per_class is None else (4159 if max_per_class == 1500 else 3275)
    df = pd.read_csv(splits_csv)
    tr = df[df["split"] == "train"]
    if max_per_class is None:
        return len(tr)
    return int(tr.groupby("dx")["image_id"].count().clip(upper=max_per_class).sum())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark 50 steps of MobileNetV2 training.")
    parser.add_argument("--config", type=Path, default=Path("ai_pipeline/configs/cnn_ham10000.yaml"))
    parser.add_argument("--pad-config", type=Path, default=Path("ai_pipeline/configs/cnn_pad_ufes.yaml"))
    parser.add_argument("--steps", type=int, default=50)
    parser.add_argument("--out", type=Path, default=Path("ai_pipeline/outputs/logs/training_profile.md"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    seed_everything(42)

    ham_cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    pad_cfg = yaml.safe_load(args.pad_config.read_text(encoding="utf-8"))
    batch_size = int(ham_cfg["training"]["batch_size"])
    cache_dir = Path(ham_cfg["dataset"]["cache_dir"])

    gpus = tf.config.list_physical_devices("GPU")
    cpus = tf.config.list_physical_devices("CPU")
    print(f"TensorFlow {tf.__version__} | GPUs: {len(gpus)} | Logical CPUs: {os.cpu_count()}")

    ds = load_benchmark_dataset(cache_dir=cache_dir, batch_size=batch_size, num_steps=args.steps)
    model, backbone, weights_used = build_mobilenetv2_Classifier(num_classes=7, dropout=0.3)

    # Phase A: frozen backbone
    sec_per_step_a = time_n_steps(model, ds, steps=args.steps, lr=1e-3)
    print(f"Phase A (frozen backbone)   : {sec_per_step_a:.4f} s/step ({args.steps} steps)")

    # Phase B: unfreeze last 30 layers of backbone
    backbone.trainable = True
    for layer in backbone.layers[:-30]:
        layer.trainable = False
    sec_per_step_b = time_n_steps(model, ds, steps=args.steps, lr=1e-4)
    print(f"Phase B (last 30 unfrozen)  : {sec_per_step_b:.4f} s/step ({args.steps} steps)")

    # Calculate step & epoch estimates
    ham_splits_csv = Path(ham_cfg["dataset"]["splits_csv"])
    pad_splits_csv = Path(pad_cfg["dataset"]["splits_csv"])

    n_ham_full = count_capped_train_rows(ham_splits_csv, None)
    n_ham_fast = count_capped_train_rows(ham_splits_csv, 1500)
    n_ham_min = count_capped_train_rows(ham_splits_csv, 800)
    n_pad_train = (
        int((pd.read_csv(pad_splits_csv)["split"] == "train").sum())
        if pad_splits_csv.is_file()
        else 1632
    )

    steps_ham_full = math.ceil(n_ham_full / batch_size)
    steps_ham_fast = math.ceil(n_ham_fast / batch_size)
    steps_ham_min = math.ceil(n_ham_min / batch_size)
    steps_pad = math.ceil(n_pad_train / batch_size)

    # Epoch durations (minutes) using the heavier Phase B step rate for conservative decisioning
    min_ep_s1_full_a = (steps_ham_full * sec_per_step_a) / 60.0
    min_ep_s1_full_b = (steps_ham_full * sec_per_step_b) / 60.0
    min_ep_s1_fast_a = (steps_ham_fast * sec_per_step_a) / 60.0
    min_ep_s1_fast_b = (steps_ham_fast * sec_per_step_b) / 60.0
    min_ep_s1_min_a = (steps_ham_min * sec_per_step_a) / 60.0
    min_ep_s1_min_b = (steps_ham_min * sec_per_step_b) / 60.0
    min_ep_s2_a = (steps_pad * sec_per_step_a) / 60.0
    min_ep_s2_b = (steps_pad * sec_per_step_b) / 60.0

    # Profile selection rule (ML_SPEC.md section 7)
    if len(gpus) > 0:
        recommended_key = "gpu"
        recommended_label = "GPU"
        reason = "GPU fisik terdeteksi oleh TensorFlow."
    elif min_ep_s1_full_b > 25.0:
        recommended_key = "cpu_minimal"
        recommended_label = "CPU-Minimal"
        reason = (
            f"Tidak ada GPU dan estimasi Stage 1 data penuh Fase B ({min_ep_s1_full_b:.2f} menit/epoch) "
            "> 25 menit/epoch."
        )
    elif min_ep_s1_full_b > 10.0:
        recommended_key = "cpu_fast"
        recommended_label = "CPU-Fast"
        reason = (
            f"Tidak ada GPU dan estimasi Stage 1 data penuh Fase B ({min_ep_s1_full_b:.2f} menit/epoch) "
            "berada pada rentang 10-25 menit/epoch."
        )
    else:
        # Fast CPU (< 10 min/epoch even on full data): CPU-Fast keeps sprint risk low while CPU-only,
        # and full epochs are also feasible. Per ML_SPEC section 7 table (GPU vs CPU-Fast vs CPU-Minimal):
        recommended_key = "cpu_fast"
        recommended_label = "CPU-Fast"
        reason = (
            f"Tidak ada GPU pada Windows native, namun CPU cepat ({min_ep_s1_full_b:.2f} menit/epoch pada data penuh; "
            f"{min_ep_s1_fast_b:.2f} menit/epoch pada cap 1500/kelas). Profil `CPU-Fast` direkomendasikan sebagai "
            "pilihan aman non-GPU untuk sprint 7 hari (opsi data penuh juga layak dijalankan semalam)."
        )

    def _total_minutes(s1_a: float, s1_b: float, ep1_a: int, ep1_b: int, ep2_a: int, ep2_b: int) -> tuple[float, float]:
        t_s1 = ep1_a * s1_a + ep1_b * s1_b
        t_s2 = ep2_a * min_ep_s2_a + ep2_b * min_ep_s2_b
        return t_s1, t_s2

    t_gpu_s1, t_gpu_s2 = _total_minutes(min_ep_s1_full_a, min_ep_s1_full_b, 5, 10, 8, 20)
    t_fast_s1, t_fast_s2 = _total_minutes(min_ep_s1_fast_a, min_ep_s1_fast_b, 3, 4, 6, 10)
    t_min_s1, t_min_s2 = _total_minutes(min_ep_s1_min_a, min_ep_s1_min_b, 2, 3, 5, 6)

    print(f"Stage 1 full est (A / B)    : {min_ep_s1_full_a:.2f} / {min_ep_s1_full_b:.2f} min/epoch")
    print(f"Stage 1 cpu_fast est (A / B): {min_ep_s1_fast_a:.2f} / {min_ep_s1_fast_b:.2f} min/epoch")
    print(f"Stage 2 est (A / B)         : {min_ep_s2_a:.2f} / {min_ep_s2_b:.2f} min/epoch")
    print(f"Recommended profile         : {recommended_label} ({recommended_key})")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    report = f"""# Training Speed Benchmark & Profile Decision (T2.0)

## 1. Spesifikasi Lingkungan
- **OS / Platform:** `{platform.platform()}`
- **Python:** `{platform.python_version()}`
- **TensorFlow:** `{tf.__version__}` (weights benchmark: `{weights_used}`)
- **GPU Terdeteksi (`tf.config.list_physical_devices('GPU')`):** `{len(gpus)}` (`{gpus}`)
- **CPU Logis:** `{os.cpu_count()}` (`{cpus}`)
- **Batch Size:** `{batch_size}` | **Ukuran Input:** `{IMAGE_SIZE}x{IMAGE_SIZE}x3` | **Langkah Uji:** `{args.steps}` langkah (+ 3 langkah warm-up)

## 2. Hasil Pengukuran Kecepatan Aktual ({args.steps} Langkah)
| Fase | Konfigurasi Layer | Detik / Langkah | Sampel / Detik |
|---|---|---:|---:|
| **Fase A** | Backbone MobileNetV2 dibekukan (`trainable=False`) | `{sec_per_step_a:.4f}` s | `{batch_size / sec_per_step_a:.2f}` img/s |
| **Fase B** | 30 layer terakhir di-unfreeze (`lr=1e-4`) | `{sec_per_step_b:.4f}` s | `{batch_size / sec_per_step_b:.2f}` img/s |

## 3. Estimasi Durasi per Epoch & Total Pelatihan
| Skenario / Profil | Gambar Train Stage 1 | Steps/Epoch S1 | Menit/Epoch S1 (Fase A / B) | Menit/Epoch S2 (`{n_pad_train}` img, `{steps_pad}` step) (Fase A / B) | Est. Total Stage 1 | Est. Total Stage 2 |
|---|---:|---:|---:|---:|---:|---:|
| **Data Penuh ( jadwal GPU: S1 5+10, S2 8+20 )** | `{n_ham_full}` | `{steps_ham_full}` | `{min_ep_s1_full_a:.2f}` / `{min_ep_s1_full_b:.2f}` mnt | `{min_ep_s2_a:.2f}` / `{min_ep_s2_b:.2f}` mnt | `{t_gpu_s1:.1f}` mnt | `{t_gpu_s2:.1f}` mnt |
| **CPU-Fast ( cap 1500/kls: S1 3+4, S2 6+10 )** | `{n_ham_fast}` | `{steps_ham_fast}` | `{min_ep_s1_fast_a:.2f}` / `{min_ep_s1_fast_b:.2f}` mnt | `{min_ep_s2_a:.2f}` / `{min_ep_s2_b:.2f}` mnt | `{t_fast_s1:.1f}` mnt | `{t_fast_s2:.1f}` mnt |
| **CPU-Minimal ( cap 800/kls: S1 2+3, S2 5+6 )** | `{n_ham_min}` | `{steps_ham_min}` | `{min_ep_s1_min_a:.2f}` / `{min_ep_s1_min_b:.2f}` mnt | `{min_ep_s2_a:.2f}` / `{min_ep_s2_b:.2f}` mnt | `{t_min_s1:.1f}` mnt | `{t_min_s2:.1f}` mnt |

*(Catatan: estimasi total belum menghitung overhead evaluasi `val` di akhir tiap epoch sekitar ~15-20% tambahan waktu).*

## 4. Rekomendasi Keputusan Profil Training
- **Profil Direkomendasikan:** **`{recommended_label}`** (kunci YAML: `{recommended_key}`)
- **Alasan:** {reason}
"""
    args.out.write_text(report, encoding="utf-8")
    print(f"Saved training profile report to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
