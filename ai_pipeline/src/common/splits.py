"""Anti-leakage group splitting utilities for HAM10000 and PAD-UFES-20 (G-02)."""

from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.common.class_mapping import CANONICAL_CLASSES, HAM_CLASSES


def _pick_fold_with_all_classes(
    df: pd.DataFrame,
    n_splits: int,
    label_col: str,
    group_col: str,
    expected_classes: set[str],
    seed: int,
) -> tuple[int, pd.Index, pd.Index]:
    """Select the first StratifiedGroupKFold split where held-out fold contains all classes."""
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    for fold_idx, (train_pos, holdout_pos) in enumerate(
        sgkf.split(df, df[label_col], df[group_col])
    ):
        holdout_classes = set(df.iloc[holdout_pos][label_col].astype(str))
        if holdout_classes == expected_classes:
            return fold_idx, df.index[train_pos], df.index[holdout_pos]
    raise RuntimeError(
        f"No fold out of {n_splits} contained all classes {sorted(expected_classes)} "
        f"with seed={seed}."
    )


def split_ham10000(
    df: pd.DataFrame,
    n_splits: int = 5,
    seed: int = 42,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Split HAM10000 80/20 grouped by lesion_id using StratifiedGroupKFold (fold 0 = val)."""
    required = {"image_id", "lesion_id", "dx"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"HAM10000 metadata missing columns: {sorted(missing)}")

    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    train_pos, val_pos = next(sgkf.split(df, df["dx"], df["lesion_id"]))

    out = df[["image_id", "lesion_id", "dx"]].copy()
    out["split"] = "train"
    out.iloc[val_pos, out.columns.get_loc("split")] = "val"

    train_df = out[out["split"] == "train"]
    val_df = out[out["split"] == "val"]

    overlap = set(train_df["lesion_id"]).intersection(set(val_df["lesion_id"]))
    assert len(overlap) == 0, f"HAM10000 lesion_id overlap != 0: {len(overlap)}"
    assert len(train_df) + len(val_df) == len(df), "HAM10000 split row count mismatch"
    assert set(train_df["dx"]) == set(HAM_CLASSES), "HAM10000 train missing classes"
    assert set(val_df["dx"]) == set(HAM_CLASSES), "HAM10000 val missing classes"

    meta = {
        "val_fold": 0,
        "lesion_overlap_train_val": len(overlap),
        "total_rows": len(out),
    }
    return out, meta


def split_pad_ufes(
    df: pd.DataFrame,
    test_n_splits: int = 7,
    val_n_splits: int = 6,
    seed: int = 42,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Split PAD-UFES-20 ~70/15/15 grouped by patient_id using two-stage StratifiedGroupKFold."""
    required = {"img_id", "patient_id", "lesion_id", "diagnostic"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"PAD-UFES-20 metadata missing columns: {sorted(missing)}")

    expected_classes = set(CANONICAL_CLASSES)

    test_fold, rem_idx, test_idx = _pick_fold_with_all_classes(
        df=df,
        n_splits=test_n_splits,
        label_col="diagnostic",
        group_col="patient_id",
        expected_classes=expected_classes,
        seed=seed,
    )
    rem_df = df.loc[rem_idx]
    val_fold, train_idx, val_idx = _pick_fold_with_all_classes(
        df=rem_df,
        n_splits=val_n_splits,
        label_col="diagnostic",
        group_col="patient_id",
        expected_classes=expected_classes,
        seed=seed,
    )

    out = df[["img_id", "patient_id", "lesion_id", "diagnostic"]].copy()
    out["split"] = "train"
    out.loc[val_idx, "split"] = "val"
    out.loc[test_idx, "split"] = "test"

    train_df = out[out["split"] == "train"]
    val_df = out[out["split"] == "val"]
    test_df = out[out["split"] == "test"]

    train_patients = set(train_df["patient_id"])
    val_patients = set(val_df["patient_id"])
    test_patients = set(test_df["patient_id"])

    overlap_tv = len(train_patients.intersection(val_patients))
    overlap_tt = len(train_patients.intersection(test_patients))
    overlap_vt = len(val_patients.intersection(test_patients))

    assert overlap_tv == 0, f"PAD patient_id train/val overlap = {overlap_tv}"
    assert overlap_tt == 0, f"PAD patient_id train/test overlap = {overlap_tt}"
    assert overlap_vt == 0, f"PAD patient_id val/test overlap = {overlap_vt}"
    assert len(train_df) + len(val_df) + len(test_df) == len(df), "PAD split row count mismatch"

    assert set(train_df["diagnostic"]) == expected_classes, "PAD train missing canonical classes"
    assert set(val_df["diagnostic"]) == expected_classes, "PAD val missing canonical classes"
    assert set(test_df["diagnostic"]) == expected_classes, "PAD test missing canonical classes"

    meta = {
        "test_fold": test_fold,
        "val_fold": val_fold,
        "patient_overlap_train_val": overlap_tv,
        "patient_overlap_train_test": overlap_tt,
        "patient_overlap_val_test": overlap_vt,
        "total_rows": len(out),
    }
    return out, meta
