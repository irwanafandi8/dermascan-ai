# Perbandingan Model Tabular — PAD-UFES-20 (T2.2)

Seluruh model dilatih menggunakan **9 fitur klinis** (tanpa `biopsed`, ADR-03) dengan `ColumnTransformer` yang di-`fit` **hanya pada split `train`** dari `pad_ufes_splits.csv` (split per `patient_id`).
Catatan Naive Bayes: menggunakan `GaussianNB` pada matriks *one-hot* padat (`sparse_output=False`).

## 1. Ringkasan Metrik (Val & Test)
| Model | Val Macro F1 | Val Bal. Acc | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| LightGBM | 0.5807 | 0.6202 | 0.7207 | 0.6234 | 0.6456 | 0.4286 | 0.7847 | 0.5714 | 0.5949 |
| RandomForest | 0.5269 | 0.5209 | 0.6983 | 0.5869 | 0.5669 | 0.4286 | 0.8542 | 0.2286 | 0.5038 |
| SVM | 0.5606 | 0.5540 | 0.7067 | 0.6043 | 0.5946 | 0.7143 | 0.8472 | 0.1429 | 0.5681 |
| KNN | 0.4634 | 0.4593 | 0.6816 | 0.4682 | 0.4576 | 0.1429 | 0.8750 | 0.0571 | 0.3583 |
| NaiveBayes (GaussianNB) | 0.3173 | 0.4504 | 0.4385 | 0.3648 | 0.5075 | 1.0000 | 0.6458 | 0.0857 | 0.5772 |

## 2. Metrik Per Kelas — LightGBM (Test Split)
| Kelas | `n` Test | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| `ACK` | 100 | 0.7849 | 0.7300 | 0.7565 |
| `BCC` | 144 | 0.8760 | 0.7847 | 0.8278 |
| `MEL` | 7 | 0.3000 | 0.4286 | 0.3529 |
| `NEV` | 39 | 0.7105 | 0.6923 | 0.7013 |
| `SCC` | 35 | 0.3774 | 0.5714 | 0.4545 |
| `SEK` | 33 | 0.6286 | 0.6667 | 0.6471 |

> **Keterbatasan Data Kecil (ADR-11 / NFR-05):** Kelas `MEL` pada split `test` hanya memiliki `n = 7` sampel, sehingga 1 kesalahan prediksi mengubah Recall MEL sebesar ~14,3%. Evaluasi utama mempertimbangkan Macro F1, Balanced Accuracy, dan Recall kelas kanker (`MEL`, `BCC`, `SCC`).
