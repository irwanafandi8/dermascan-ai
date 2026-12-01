# Evaluasi Akhir — CNN Direct vs Two-Stage vs LightGBM vs Multimodal Late Fusion (T2.5)

- **Split Evaluasi:** Held-out `test` split `pad_ufes_splits.csv` (`n = 358` gambar, `patient_id` overlap = `0`).
- **Bobot Fusion Terkalibrasi (pada `val`):** `w_cnn = 0.50`, `w_lgbm = 0.50` (skor seleksi val = `0.6324`).

## 1. Perbandingan Model Akhir (Test Split)
| Model | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| CNN Direct (ImageNet -> PAD) | 0.5978 | 0.4951 | 0.4996 | 0.2857 | 0.6042 | 0.3429 | 0.4109 |
| CNN Two-Stage (HAM10000 -> PAD) | 0.6536 | 0.5533 | 0.5628 | 0.7143 | 0.8403 | 0.2571 | 0.6039 |
| LightGBM (9 Clinical Features) | 0.7207 | 0.6234 | 0.6456 | 0.4286 | 0.7847 | 0.5714 | 0.5949 |
| Multimodal Late Fusion (w_cnn=0.50, w_lgbm=0.50) | 0.7654 | 0.6880 | 0.6963 | 0.7143 | 0.8889 | 0.4857 | 0.6963 |

## 2. Metrik Per Kelas — Multimodal Late Fusion (Test Split)
| Kelas | `n` Test | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| `ACK` | 100 | 0.7917 | 0.7600 | 0.7755 |
| `BCC` | 144 | 0.8205 | 0.8889 | 0.8533 |
| `MEL` | 7 | 0.5000 | 0.7143 | 0.5882 |
| `NEV` | 39 | 0.7941 | 0.6923 | 0.7397 |
| `SCC` | 35 | 0.5484 | 0.4857 | 0.5152 |
| `SEK` | 33 | 0.6774 | 0.6364 | 0.6562 |

## 3. Grid Kalibrasi Late Fusion (Val Split, n=308)
| `w_cnn` | `w_lgbm` | Val Macro F1 | Val Mean Cancer Recall | Selection Score |
|---:|---:|---:|---:|---:|
| 0.50 | 0.50 | 0.6754 | 0.5894 | 0.6324 |
| 0.55 | 0.45 | 0.6553 | 0.5751 | 0.6152 |
| 0.60 | 0.40 | 0.6484 | 0.5988 | 0.6236 |
| 0.65 | 0.35 | 0.6218 | 0.5780 | 0.5999 |
| 0.70 | 0.30 | 0.6121 | 0.5751 | 0.5936 |
| 0.75 | 0.25 | 0.5902 | 0.5486 | 0.5694 |
| 0.80 | 0.20 | 0.5765 | 0.5306 | 0.5535 |

> **Catatan Keterbatasan (ADR-11 / PRD Bagian 8):** Sampel `MEL` pada split `test` hanya `n = 7` (total 52 gambar di PAD-UFES-20), sehingga variasi 1 prediksi mengubah Recall MEL ~14,3%. Terdapat domain gap antara foto dermatoskopi (HAM10000) dan foto smartphone (PAD-UFES-20).
