"""Build 224x224 uint8 image cache (.npy) for HAM10000 and PAD-UFES-20 (Ticket T2.0).

Stores lossless uint8 arrays produced by `resize_pil_to_uint8` so training epochs
load pre-decoded 224x224 RGB tensors directly and preserve exact parity with `preprocess_pil`.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from tqdm import tqdm

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.preprocess_image import IMAGE_SIZE, resize_pil_to_uint8  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def index_images(root_dir: Path) -> dict[str, Path]:
    """Map filename and stem to Path across all subdirectories."""
    mapping: dict[str, Path] = {}
    for path in root_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
            mapping[path.name] = path
            mapping.setdefault(path.stem, path)
    return mapping


def _cache_one(task: tuple[str, Path, Path, int, bool]) -> str:
    key, src_path, dst_path, size, overwrite = task
    if dst_path.is_file() and not overwrite:
        return key
    with Image.open(src_path) as img:
        arr = resize_pil_to_uint8(img, size=size)
    np.save(dst_path, arr)
    return key


def build_dataset_cache(
    name: str,
    ids: list[str],
    img_map: dict[str, Path],
    out_dir: Path,
    size: int,
    workers: int,
    overwrite: bool,
) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks: list[tuple[str, Path, Path, int, bool]] = []
    for raw_id in ids:
        stem = Path(raw_id).stem
        src = img_map.get(raw_id) or img_map.get(stem)
        if src is None:
            raise FileNotFoundError(f"[{name}] Missing source image for id={raw_id}")
        dst = out_dir / f"{stem}.npy"
        tasks.append((stem, src, dst, size, overwrite))

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_cache_one, t) for t in tasks]
        for fut in tqdm(as_completed(futures), total=len(futures), desc=f"Caching {name}"):
            fut.result()
    elapsed = time.perf_counter() - t0

    # Sanity-check one cached tensor
    sample_arr = np.load(tasks[0][2])
    assert sample_arr.shape == (size, size, 3), f"Invalid shape: {sample_arr.shape}"
    assert sample_arr.dtype == np.uint8, f"Invalid dtype: {sample_arr.dtype}"

    summary = {
        "dataset": name,
        "count": len(tasks),
        "image_size": size,
        "dtype": "uint8",
        "elapsed_sec": round(elapsed, 2),
        "cache_dir": str(out_dir),
    }
    (out_dir / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build 224x224 uint8 cache for HAM10000 & PAD-UFES-20.")
    parser.add_argument("--ham-dir", type=Path, default=Path("ai_pipeline/data/raw/ham10000"))
    parser.add_argument("--pad-dir", type=Path, default=Path("ai_pipeline/data/raw/pad_ufes_20"))
    parser.add_argument("--cache-root", type=Path, default=Path("ai_pipeline/data/processed/cache_224"))
    parser.add_argument("--size", type=int, default=IMAGE_SIZE)
    parser.add_argument("--workers", type=int, default=min(8, (os.cpu_count() or 4)))
    parser.add_argument("--overwrite", action="store_true", help="Re-generate existing .npy files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    seed_everything(42)

    ham_df = pd.read_csv(args.ham_dir / "HAM10000_metadata.csv")
    ham_map = index_images(args.ham_dir)
    ham_summary = build_dataset_cache(
        name="ham10000",
        ids=ham_df["image_id"].astype(str).tolist(),
        img_map=ham_map,
        out_dir=args.cache_root / "ham10000",
        size=args.size,
        workers=args.workers,
        overwrite=args.overwrite,
    )
    print("HAM10000 cache summary:", ham_summary)

    pad_df = pd.read_csv(args.pad_dir / "metadata.csv")
    pad_map = index_images(args.pad_dir)
    pad_summary = build_dataset_cache(
        name="pad_ufes_20",
        ids=pad_df["img_id"].astype(str).tolist(),
        img_map=pad_map,
        out_dir=args.cache_root / "pad_ufes_20",
        size=args.size,
        workers=args.workers,
        overwrite=args.overwrite,
    )
    print("PAD-UFES-20 cache summary:", pad_summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
