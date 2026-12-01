# EDA & Cleaning Audit Log — PAD-UFES-20 (T2.1)

## 1. Ringkasan Dataset Mentah
- **File sumber:** `ai_pipeline\data\raw\pad_ufes_20\metadata.csv`
- **Dimensi:** `2298` baris x `26` kolom
- **Duplikat baris penuh:** `0` | **Duplikat `img_id`:** `0`
- **Rata-rata missing seluruh sel:** `17.55%`
- **Kolom dengan missing ~35%:** `13` kolom (termasuk `gender` = `34.99%`).

## 2. Distribusi 6 Kelas Kanonis & Bukti Leakage `biopsed` (ADR-03)
| Kelas | Jumlah (`n`) | Proporsi (%) | `biopsed == True` (%) |
|---|---:|---:|---:|
| `ACK` | 730 | 31.77% | 24.38% |
| `BCC` | 845 | 36.77% | 100.00% |
| `MEL` | 52 | 2.26% | 100.00% |
| `NEV` | 244 | 10.62% | 24.59% |
| `SCC` | 192 | 8.36% | 100.00% |
| `SEK` | 235 | 10.23% | 6.38% |

> **Catatan ADR-03:** 100% kasus kanker (`BCC`, `MEL`, `SCC`) memiliki `biopsed == True`, sehingga kolom `biopsed` adalah *target leakage* dan wajib di-drop.

## 3. Audit Usia (`age`)
- **Min / Median / Max:** `6.0` / `62.0` / `94.0` tahun
- **Q1 / Q3 / IQR:** `52.0` / `72.0` / `20.0`
- **Outlier di luar rentang biologis `[0, 120]`:** `0` baris
- **Outlier statistik (aturan 1.5*IQR):** `53` baris (tetap dipertahankan karena usia valid secara klinis; nilai di luar `[0, 120]` di-set `NaN` lalu diimputasi median *train*).

## 4. Pembersihan & Normalisasi Fitur
- **9 Fitur Model dipertahankan:** `['age', 'gender', 'region', 'itch', 'hurt', 'grew', 'bleed', 'changed', 'elevation']`
- **17 Kolom Terlarang di-drop (17):** `['biopsed', 'patient_id', 'lesion_id', 'img_id', 'diagnostic', 'diameter_1', 'diameter_2', 'smoke', 'drink', 'background_father', 'background_mother', 'pesticide', 'skin_cancer_history', 'cancer_history', 'has_piped_water', 'has_sewage_system', 'fitspatrick']`
- **Normalisasi Gejala Biner (temuan T1.4):** nilai aktual di CSV (`'TRUE'`, `'FALSE'`, `'UNK'`) dinormalisasi seragam menjadi `'True'`, `'False'`, `'UNK'` (identik dengan pemetaan API `1 -> 'True'`, `0 -> 'False'`).
- **Normalisasi `gender`:** `'MALE'` / `'FEMALE'` / `NaN -> 'UNK'` (API: `'L' -> 'MALE'`, `'P' -> 'FEMALE'`).
- **Normalisasi `region`:** 14 enum lokasi tubuh valid; nilai lain/`NaN` -> `'UNK'`.

## 5. Grafik EDA yang Dihasilkan (300 DPI)
- `ai_pipeline/outputs/figures/eda_class_distribution.png`
- `ai_pipeline/outputs/figures/eda_missing_values.png`
- `ai_pipeline/outputs/figures/eda_age_distribution.png`
- `ai_pipeline/outputs/figures/eda_symptom_rates.png`
