"""Generate canonical anti-leakage splits for HAM10000 and PAD-UFES-20 (Ticket T1.3)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

# Allow running directly via `python ai_pipeline/scripts/prepare_splits.py`
PIPELINE_ROOT = Path(__file__).resolve().parents[1]
if str(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, str(PIPELINE_ROOT))

from src.common.class_mapping import CANONICAL_CLASSES, HAM_CLASSES  # noqa: E402
from src.common.seed import seed_everything  # noqa: E402
from src.common.splits import split_ham10000, split_pad_ufes  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare anti-leakage splits for HAM10000 & PAD-UFES-20.")
    parser.add_argument(
        "--ham-meta",
        type=Path,
        default=Path("ai_pipeline/data/raw/ham10000/HAM10000_metadata.csv"),
        help="Path to HAM10000_metadata.csv.",
    )
    parser.add_argument(
        "--pad-meta",
        type=Path,
        default=Path("ai_pipeline/data/raw/pad_ufes_20/metadata.csv"),
        help="Path to PAD-UFES-20 metadata.csv.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("ai_pipeline/data/processed"),
        help="Output directory for split CSV files.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed (default: 42).")
    return parser.parse_args()


def _print_distribution(
    df: pd.DataFrame,
    label_col: str,
    group_col: str,
    class_order: list[str],
    split_order: list[str],
) -> None:
    counts = pd.crosstab(df[label_col], df["split"]).reindex(index=class_order, columns=split_order, fill_value=0)
    counts["total"] = counts.sum(axis=1)
    print(counts.to_string())
    for sp in split_order:
        sub = df[df["split"] == sp]
        pct = len(sub) / len(df) * 100.0
        n_groups = sub[group_col].nunique()
        print(f"  - {sp}: {len(sub)} images ({pct:.2f}%), {n_groups} unique {group_col}")


def main() -> int:
    args = parse_args()
    seed_everything(args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    # 1. HAM10000 (80/20 by lesion_id)
    ham_df = pd.read_csv(args.ham_meta)
    ham_splits, ham_meta = split_ham10000(ham_df, n_splits=5, seed=args.seed)
    ham_out = args.out_dir / "ham10000_splits.csv"
    ham_splits.to_csv(ham_out, index=False)

    print("=== HAM10000 SPLIT SUMMARY ===")
    print(f"Saved: {ham_out} (val_fold={ham_meta['val_fold']}, seed={args.seed})")
    print(f"lesion_id OVERLAP (train vs val) = {ham_meta['lesion_overlap_train_val']}")
    _print_distribution(ham_splits, "dx", "lesion_id", HAM_CLASSES, ["train", "val"])

    # 2. PAD-UFES-20 (~70/15/15 by patient_id)
    pad_df = pd.read_csv(args.pad_meta)
    pad_splits, pad_meta = split_pad_ufes(pad_df, test_n_splits=7, val_n_splits=6, seed=args.seed)
    pad_out = args.out_dir / "pad_ufes_splits.csv"
    pad_splits.to_csv(pad_out, index=False)

    print("\n=== PAD-UFES-20 SPLIT SUMMARY ===")
    print(
        f"Saved: {pad_out} "
        f"(test_fold={pad_meta['test_fold']}, val_fold={pad_meta['val_fold']}, seed={args.seed})"
    )
    print(f"patient_id OVERLAP (train vs val)  = {pad_meta['patient_overlap_train_val']}")
    print(f"patient_id OVERLAP (train vs test) = {pad_meta['patient_overlap_train_test']}")
    print(f"patient_id OVERLAP (val vs test)   = {pad_meta['patient_overlap_val_test']}")
    _print_distribution(pad_splits, "diagnostic", "patient_id", CANONICAL_CLASSES, ["train", "val", "test"])

    return 0


if __name__ == "__main__":
    sys.exit(main())
