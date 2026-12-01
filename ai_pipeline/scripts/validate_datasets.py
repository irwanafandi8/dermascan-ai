"""Dataset validation script for HAM10000 and PAD-UFES-20 (Ticket T1.4).

Checks all criteria in docs/project-kit/DATA_SPEC.md section 8, compares
PAD-UFES-20 column values against fixtures/feature_schema_example.json,
prints PASS/FAIL status per check, and writes outputs/data_validation_report.md.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

CANONICAL_CLASSES = ["ACK", "BCC", "MEL", "NEV", "SCC", "SEK"]
HAM_CLASSES = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
MODEL_FEATURES = [
    "age",
    "gender",
    "region",
    "itch",
    "hurt",
    "grew",
    "bleed",
    "changed",
    "elevation",
]
FORBIDDEN_COLUMNS = [
    "biopsed",
    "patient_id",
    "lesion_id",
    "img_id",
    "diagnostic",
    "diameter_1",
    "diameter_2",
    "smoke",
    "drink",
    "background_father",
    "background_mother",
    "pesticide",
    "skin_cancer_history",
    "cancer_history",
    "has_piped_water",
    "has_sewage_system",
    "fitspatrick",
]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def index_images(root_dir: Path) -> dict[str, Path]:
    """Build a mapping from filename (and stem) to image Path across all subfolders."""
    mapping: dict[str, Path] = {}
    for path in root_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
            mapping[path.name] = path
            mapping.setdefault(path.stem, path)
    return mapping


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate HAM10000 & PAD-UFES-20 datasets.")
    parser.add_argument(
        "--ham-dir",
        type=Path,
        default=Path("ai_pipeline/data/raw/ham10000"),
        help="Path to raw HAM10000 directory.",
    )
    parser.add_argument(
        "--pad-dir",
        type=Path,
        default=Path("ai_pipeline/data/raw/pad_ufes_20"),
        help="Path to raw PAD-UFES-20 directory.",
    )
    parser.add_argument(
        "--schema-fixture",
        type=Path,
        default=Path("docs/project-kit/fixtures/feature_schema_example.json"),
        help="Path to feature_schema_example.json fixture.",
    )
    parser.add_argument(
        "--report-out",
        type=Path,
        default=Path("ai_pipeline/outputs/data_validation_report.md"),
        help="Output markdown report path.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    checks: list[tuple[str, bool, str]] = []
    warnings: list[str] = []

    ham_meta_path = args.ham_dir / "HAM10000_metadata.csv"
    pad_meta_path = args.pad_dir / "metadata.csv"

    # Check 1: HAM10000
    ham_meta_exists = ham_meta_path.is_file()
    ham_df: pd.DataFrame | None = None
    ham_img_map: dict[str, Path] = {}
    if ham_meta_exists:
        ham_df = pd.read_csv(ham_meta_path)
        ham_img_map = index_images(args.ham_dir)
        ham_missing_imgs = [
            img_id for img_id in ham_df["image_id"].astype(str) if img_id not in ham_img_map
        ]
        ham_dx_vals = sorted(ham_df["dx"].dropna().astype(str).unique().tolist())
        ham_ok = (
            len(ham_df) == 10015
            and len(ham_missing_imgs) == 0
            and ham_dx_vals == sorted(HAM_CLASSES)
        )
        ham_detail = (
            f"rows={len(ham_df)} (expected 10015), "
            f"missing_images={len(ham_missing_imgs)}, "
            f"dx_classes={ham_dx_vals}"
        )
        checks.append(("1. HAM10000 metadata, jumlah baris, file gambar, 7 kelas dx", ham_ok, ham_detail))
    else:
        checks.append(("1. HAM10000 metadata, jumlah baris, file gambar, 7 kelas dx", False, f"File not found: {ham_meta_path}"))

    # Check 2: PAD-UFES-20
    pad_meta_exists = pad_meta_path.is_file()
    pad_df: pd.DataFrame | None = None
    pad_img_map: dict[str, Path] = {}
    if pad_meta_exists:
        pad_df = pd.read_csv(pad_meta_path)
        pad_img_map = index_images(args.pad_dir)
        pad_missing_imgs = [
            img_id
            for img_id in pad_df["img_id"].astype(str)
            if img_id not in pad_img_map and Path(img_id).stem not in pad_img_map
        ]
        pad_diag_vals = sorted(pad_df["diagnostic"].dropna().astype(str).unique().tolist())
        pad_ok = (
            len(pad_df) == 2298
            and len(pad_df.columns) == 26
            and len(pad_missing_imgs) == 0
            and pad_diag_vals == CANONICAL_CLASSES
        )
        pad_detail = (
            f"rows={len(pad_df)} (expected 2298), cols={len(pad_df.columns)} (expected 26), "
            f"missing_images={len(pad_missing_imgs)}, diagnostic_classes={pad_diag_vals}"
        )
        checks.append(("2. PAD-UFES-20 metadata, 2298 baris, 26 kolom, file gambar, 6 kelas", pad_ok, pad_detail))
    else:
        checks.append(("2. PAD-UFES-20 metadata, 2298 baris, 26 kolom, file gambar, 6 kelas", False, f"File not found: {pad_meta_path}"))

    # Check 3: Model features & forbidden columns
    if pad_df is not None:
        missing_features = [c for c in MODEL_FEATURES if c not in pad_df.columns]
        missing_forbidden = [c for c in FORBIDDEN_COLUMNS if c not in pad_df.columns]
        cols_ok = len(missing_features) == 0 and len(missing_forbidden) == 0
        cols_detail = (
            f"missing_model_features={missing_features}, "
            f"missing_forbidden_columns={missing_forbidden}"
        )
        checks.append(("3. Kolom 9 fitur model & daftar kolom terlarang ada di CSV", cols_ok, cols_detail))
    else:
        checks.append(("3. Kolom 9 fitur model & daftar kolom terlarang ada di CSV", False, "PAD metadata unavailable"))

    # Check 4: Class distribution & missing percentage
    ham_dist: dict[str, int] = {}
    pad_dist: dict[str, int] = {}
    pad_missing_pct: dict[str, float] = {}
    pad_overall_missing_pct = 0.0
    if ham_df is not None and pad_df is not None:
        ham_dist = ham_df["dx"].value_counts().to_dict()
        pad_dist = pad_df["diagnostic"].value_counts().to_dict()
        pad_missing_pct = (pad_df.isna().mean() * 100.0).round(2).to_dict()
        pad_overall_missing_pct = round(float(pad_df.isna().mean().mean() * 100.0), 2)
        checks.append(
            (
                "4. Distribusi kelas & persentase missing terhitung",
                True,
                f"PAD overall cell missing={pad_overall_missing_pct}%",
            )
        )
    else:
        checks.append(("4. Distribusi kelas & persentase missing terhitung", False, "Metadata unavailable"))

    # Check 5: Duplicates & unique values of categorical features
    pad_dup_img_id = 0
    ham_dup_img_id = 0
    pad_cat_uniques: dict[str, list[Any]] = {}
    schema_diffs: list[str] = []
    if ham_df is not None and pad_df is not None:
        ham_dup_img_id = int(ham_df["image_id"].duplicated().sum())
        pad_dup_img_id = int(pad_df["img_id"].duplicated().sum())
        cat_cols = [c for c in MODEL_FEATURES if c != "age"]
        for col in cat_cols:
            vals = sorted(pad_df[col].dropna().astype(str).unique().tolist())
            pad_cat_uniques[col] = vals

        if args.schema_fixture.is_file():
            fixture = json.loads(args.schema_fixture.read_text(encoding="utf-8"))
            mapping = fixture.get("api_to_model_mapping", {})
            expected_genders = set(mapping.get("gender", {}).values())
            actual_genders = set(pad_cat_uniques.get("gender", []))
            if actual_genders != expected_genders:
                schema_diffs.append(
                    f"`gender` actual={sorted(actual_genders)} vs fixture={sorted(expected_genders)}"
                )
            expected_bools = set(mapping.get("binary_encoding", {}).values())
            for col in ["itch", "hurt", "grew", "bleed", "changed", "elevation"]:
                actual_vals = set(pad_cat_uniques.get(col, []))
                if not actual_vals.issubset(expected_bools):
                    schema_diffs.append(
                        f"`{col}` actual={sorted(actual_vals)} vs fixture={sorted(expected_bools)}"
                    )

        dup_ok = pad_dup_img_id == 0 and ham_dup_img_id == 0
        checks.append(
            (
                "5. Duplikat img_id/image_id & nilai unik fitur kategorikal",
                dup_ok,
                f"HAM dup image_id={ham_dup_img_id}, PAD dup img_id={pad_dup_img_id}",
            )
        )
    else:
        checks.append(("5. Duplikat img_id/image_id & nilai unik fitur kategorikal", False, "Metadata unavailable"))

    # Check 6: Small class warning (< 10 images)
    if ham_df is not None and pad_df is not None:
        small_ham = {k: int(v) for k, v in ham_dist.items() if v < 10}
        small_pad = {k: int(v) for k, v in pad_dist.items() if v < 10}
        if small_ham:
            warnings.append(f"HAM10000 classes < 10 images: {small_ham}")
        if small_pad:
            warnings.append(f"PAD-UFES-20 classes < 10 images: {small_pad}")
        checks.append(
            (
                "6. Cek kelas < 10 gambar",
                True,
                f"warnings={len(warnings)} (small_ham={small_ham}, small_pad={small_pad})",
            )
        )

    # Print console summary
    all_passed = all(ok for _, ok, _ in checks)
    print("=== DATA VALIDATION SUMMARY (T1.4) ===")
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")
    if warnings:
        for w in warnings:
            print(f"[WARN] {w}")
    if schema_diffs:
        print("[SCHEMA DIFF vs feature_schema_example.json]:")
        for diff in schema_diffs:
            print(f"  - {diff}")
    else:
        print("[SCHEMA PARITY] PAD-UFES-20 categorical values match feature_schema_example.json.")

    # Write markdown report
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        "# Data Validation Report (T1.4)",
        "",
        f"**Overall Status:** {'PASS' if all_passed else 'FAIL'}",
        "",
        "## 1. Checklist Validasi (DATA_SPEC.md Bagian 8)",
        "| Check | Status | Detail |",
        "|---|---|---|",
    ]
    for name, ok, detail in checks:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")

    if warnings:
        lines.extend(["", "## Peringatan Kelas < 10 Gambar"])
        for w in warnings:
            lines.append(f"- {w}")

    if ham_df is not None:
        lines.extend(["", "## 2. Distribusi Kelas HAM10000 (n = 10.015)", "| dx | Jumlah |", "|---|---|"])
        for k in sorted(ham_dist):
            lines.append(f"| {k} | {ham_dist[k]} |")

    if pad_df is not None:
        lines.extend(["", "## 3. Distribusi Kelas PAD-UFES-20 (n = 2.298)", "| diagnostic | Jumlah |", "|---|---|"])
        for k in CANONICAL_CLASSES:
            lines.append(f"| {k} | {pad_dist.get(k, 0)} |")

        lines.extend(
            [
                "",
                f"## 4. Persentase Missing per Kolom PAD-UFES-20 (Rata-rata seluruh sel: {pad_overall_missing_pct}%)",
                "| Kolom | Missing (%) |",
                "|---|---|",
            ]
        )
        for col, pct in pad_missing_pct.items():
            lines.append(f"| {col} | {pct:.2f}% |")

        lines.extend(["", "## 5. Nilai Unik Fitur Kategorikal PAD-UFES-20 (Non-NaN)"])
        for col, vals in pad_cat_uniques.items():
            lines.append(f"- `{col}`: `{vals}`")

        lines.extend(["", "## 6. Perbandingan terhadap `fixtures/feature_schema_example.json`"])
        if schema_diffs:
            for diff in schema_diffs:
                lines.append(f"- PERBEDAAN: {diff}")
        else:
            lines.append("- Tidak ada perbedaan: nilai dan kapitalisasi kolom kategorikal sesuai dengan `feature_schema_example.json`.")

    args.report_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report written to {args.report_out}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
