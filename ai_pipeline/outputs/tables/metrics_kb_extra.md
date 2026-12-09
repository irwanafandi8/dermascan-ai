# Evaluasi Tambahan Kecerdasan Buatan — PAD-UFES-20 (LightGBM Tabular)

## 1. Baseline Kelas Mayoritas (Held-Out Test Split, n = 358)
- **Strategi:** Selalu memprediksi kelas mayoritas (`BCC`, n=144/358).
- **Test Accuracy:** `0.4022` (40.22%)
- **Test Macro F1:** `0.0956`
- **Test Balanced Accuracy:** `0.1667`
- **Recall MEL (n=7):** `0.0000` | **Recall BCC (n=144):** `1.0000` | **Recall SCC (n=35):** `0.0000`
- **Mean Cancer Recall:** `0.3333`

## 2. Validasi Silang 5-Fold (`StratifiedGroupKFold` per `patient_id`, n = 2.298)
Seluruh `ColumnTransformer` di-`fit` secara ketat di dalam masing-masing fold latih (`patient_id` overlap = 0 di semua 5 fold).

| Fold | `n` Val | `n` MEL | Accuracy | Macro F1 | Balanced Acc | Recall MEL | Recall BCC | Recall SCC | Mean Cancer Recall |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fold 1 | 460 | 11 | 0.6630 | 0.5583 | 0.5850 | 0.4545 | 0.6746 | 0.2368 | 0.4553 |
| Fold 2 | 460 | 10 | 0.7043 | 0.6435 | 0.6678 | 0.6000 | 0.7633 | 0.4872 | 0.6168 |
| Fold 3 | 460 | 10 | 0.6848 | 0.5782 | 0.5870 | 0.2000 | 0.7515 | 0.4359 | 0.4625 |
| Fold 4 | 459 | 10 | 0.6906 | 0.5887 | 0.6197 | 0.5000 | 0.7574 | 0.3421 | 0.5332 |
| Fold 5 | 459 | 11 | 0.7124 | 0.6421 | 0.6761 | 0.7273 | 0.7219 | 0.2632 | 0.5708 |
| **Mean ± Std** | **459.6** | **10.4** | **0.6910 ± 0.0191** | **0.6022 ± 0.0387** | **0.6271 ± 0.0433** | **0.4964 ± 0.1960** | **0.7337 ± 0.0367** | **0.3530 ± 0.1079** | **0.5277 ± 0.0695** |

## 3. Top-15 Feature Importance LightGBM (`backend_api/artifacts/lgbm_model.joblib`)
Grafik 300 DPI tersimpan pada `ai_pipeline/outputs/figures/feature_importance_lgbm.png`.

| Peringkat | Nama Fitur Terenkode | Split Importance |
|---:|---|---:|
| 1 | `num__age` | 2314 |
| 2 | `cat__itch_False` | 353 |
| 3 | `cat__gender_UNK` | 341 |
| 4 | `cat__elevation_False` | 338 |
| 5 | `cat__region_BACK` | 320 |
| 6 | `cat__region_FOREARM` | 216 |
| 7 | `cat__changed_True` | 207 |
| 8 | `cat__bleed_False` | 204 |
| 9 | `cat__region_FACE` | 201 |
| 10 | `cat__grew_False` | 197 |
| 11 | `cat__gender_FEMALE` | 187 |
| 12 | `cat__grew_True` | 181 |
| 13 | `cat__region_NOSE` | 164 |
| 14 | `cat__gender_MALE` | 160 |
| 15 | `cat__region_THIGH` | 145 |

## 4. Contoh 5 Baris Aktual Dataset PAD-UFES-20 (`metadata.csv`)

| `patient_id` | `age` | `gender` | `region` | `itch` | `hurt` | `grew` | `bleed` | `changed` | `elevation` | `diagnostic` |
|---|---:|---|---|---|---|---|---|---|---|---|
| `PAT_705` | 58 | FEMALE | FOREARM | FALSE | FALSE | TRUE | FALSE | FALSE | FALSE | **ACK** |
| `PAT_46` | 55 | FEMALE | NECK | TRUE | FALSE | TRUE | TRUE | TRUE | TRUE | **BCC** |
| `PAT_680` | 78 | MALE | BACK | FALSE | FALSE | TRUE | FALSE | TRUE | TRUE | **MEL** |
| `PAT_793` | 36 | MALE | BACK | TRUE | FALSE | FALSE | FALSE | FALSE | FALSE | **NEV** |
| `PAT_380` | 60 | MALE | NOSE | TRUE | FALSE | FALSE | FALSE | FALSE | FALSE | **SCC** |
