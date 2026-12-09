# LAPORAN TUGAS AKHIR MATA KULIAH KECERDASAN BUATAN

**Judul Proyek:**
**Implementasi Algoritma LightGBM pada Sistem Skrining Awal Penyakit Kulit (DermaScan AI) Berbasis Data Gejala Klinis Tabular Dataset PAD-UFES-20**

| Keterangan | Detail |
|---|---|
| **Mata Kuliah** | Kecerdasan Buatan |
| **Dosen Pengampu** | Vera Wati, M.Kom. |
| **Kelompok / Kelas** | Kelompok 9 — Kelas D4RPL.C |
| **Anggota Tim** | 1. Irwan Afandi (2305066)<br>2. Nurmala Rahmawati (2305077)<br>3. Tiara Sifani (2305084) |
| **Program Studi** | D4 Rekayasa Perangkat Lunak |
| **Jurusan** | Teknik Informatika |
| **Institusi** | Politeknik Negeri Indramayu |
| **Tahun** | 2026 |

---

## BAB I

## PENDAHULUAN

### 1.1 Latar Belakang

Penyakit kulit merupakan salah satu kelompok gangguan kesehatan dengan prevalensi tertinggi di dunia, mulai dari lesi jinak seperti *Melanocytic Nevus* (`NEV`) dan *Seborrheic Keratosis* (`SEK`), lesi prakanker seperti *Actinic Keratosis* (`ACK`), hingga kanker kulit ganas seperti *Basal Cell Carcinoma* (`BCC`), *Squamous Cell Carcinoma* (`SCC`), dan *Melanoma* (`MEL`). Deteksi dini pada kelainan kulit berisiko tinggi sangat menentukan keberhasilan terapi dan menekan angka morbiditas. Namun demikian, keterbatasan akses terhadap dokter spesialis kulit (Sp.KK/Sp.DVE), biaya pemeriksaan, serta minimnya pemahaman masyarakat terhadap gejala peringatan dini kerap memicu keterlambatan pemeriksaan medis.

Dalam praktik klinis dermatologi, dokter tidak hanya mengandalkan pengamatan visual, melainkan juga melakukan anamnesis terstruktur atas gejala klinis pasien—meliputi usia, jenis kelamin, lokasi anatomis lesi pada tubuh, keluhan gatal (*itch*), nyeri (*hurt*), pembesaran ukuran (*grew*), perdarahan (*bleed*), perubahan bentuk/warna (*changed*), serta permukaan menonjol (*elevation*). Studi dermatologi komputasional membuktikan bahwa informasi klinis pasien memiliki kontribusi diskriminatif yang signifikan dalam membantu deteksi otomatis kanker kulit (Pacheco et al., 2020; Pacheco & Krohling, 2020).

Di sisi lain, pemodelan *Machine Learning* pada data klinis tabular medis menghadapi tantangan metodologis serius. Pada dataset publik PAD-UFES-20 (Pacheco et al., 2020), terdapat proporsi nilai hilang (*missing values*) mencapai `34,99%` pada 13 kolom atribut, ketidakseimbangan kelas (*class imbalance*) yang tajam di mana kelas `MEL` hanya mencakup `2,26%` dari total data, serta ancaman **kebocoran data (*data leakage*)**. Kebocoran data pada PAD-UFES-20 terutama berasal dari kolom `biopsed` yang tercatat bernilai `True` pada `100,00%` kasus kanker (`BCC`, `MEL`, `SCC`) dan dari pemisahan acak (*random split*) yang berpotensi menempatkan lesi milik pasien yang sama (`patient_id`) pada himpunan latih dan uji secara bersamaan.

Berbagai penelitian sebelumnya telah membuktikan keunggulan teknik *Machine Learning* maupun *Deep Learning* dalam klasifikasi kelainan kulit (Esteva et al., 2017; Tschandl et al., 2018; Anjani et al., 2026; Herimanto et al., 2024; Kushartanto et al., 2024; Rizqya et al., 2025; Sari & Irawan, 2026). Untuk data medis berbentuk **tabular heterogen**, keluarga *Gradient Boosted Decision Trees* (GBDT)—khususnya **LightGBM** (Ke et al., 2017)—unggul karena mampu menangani fitur campuran numerik-kategorikal secara efisien melalui *histogram-based splitting*, pertumbuhan pohon *leaf-wise*, dan pembobotan kelas seimbang (`class_weight='balanced'`).

Oleh karena itu, pada proyek **DermaScan AI** ini disusun *pipeline* pengembangan Kecerdasan Buatan secara lengkap dalam **12 tahap terstruktur** untuk membangun, mengevaluasi, memvalidasi silang, dan mengekspor model klasifikasi gejala klinis berbasis **LightGBM** pada dataset PAD-UFES-20, kemudian membandingkannya secara objektif terhadap empat algoritma pembanding (*Random Forest, SVM, KNN, Gaussian Naive Bayes*) serta *Baseline Kelas Mayoritas*, dan mengintegrasikannya pada layanan REST API *stateless* FastAPI.

### 1.2 Rumusan Masalah

1. Bagaimana melakukan audit kualitas data, penanganan *missing values*, penghapusan fitur *target leakage* (`biopsed`), dan pemisahan data *anti-leakage* berbasis `patient_id` pada dataset klinis PAD-UFES-20?
2. Bagaimana kinerja algoritma **LightGBM** dibandingkan empat algoritma pembanding (**Random Forest, SVM, KNN, Gaussian Naive Bayes**) serta **Baseline Kelas Mayoritas** dalam mengklasifikasikan 6 kelas penyakit kulit dari 9 fitur gejala klinis?
3. Bagaimana tingkat konsistensi dan stabilitas generalisasi model LightGBM ketika diuji melalui **Validasi Silang 5-Fold (`StratifiedGroupKFold`)** serta fitur klinis apa saja yang paling berpengaruh berdasarkan *Feature Importance*?
4. Bagaimana mekanisme serialisasi artefak model (`.joblib`, `.json`), verifikasi paritas inferensi, dan pengujian fungsional model pada layanan REST API FastAPI serta perangkat Android fisik?

### 1.3 Tujuan

1. Melaksanakan seluruh **12 Tahap Pipeline Pengembangan AI** pada dataset tabular PAD-UFES-20 secara reproduksibel dengan pencegahan kebocoran data yang ketat (*zero `patient_id` overlap* dan *drop `biopsed`*).
2. Mengevaluasi dan membuktikan keunggulan komparatif algoritma **LightGBM** terhadap *Random Forest, SVM, KNN, Gaussian Naive Bayes*, dan *Baseline Kelas Mayoritas* berdasarkan metrik medis (*Accuracy, Macro F1, Balanced Accuracy*, dan *Recall* kelas kanker `MEL`, `BCC`, `SCC`).
3. Mengukur kestabilan model melalui **5-Fold `StratifiedGroupKFold`** serta mengidentifikasi Top-15 fitur klinis paling berpengaruh melalui analisis *Feature Importance*.
4. Mengekspor artefak model tabular terverifikasi (`lgbm_model.joblib`, `tabular_encoder.joblib`, `feature_schema.json`) ke dalam REST API FastAPI *stateless* dan membuktikan paritas numerik serta fungsionalitasnya pada aplikasi DermaScan AI.

### 1.4 Batasan Masalah

1. **Fokus Domain Data Tabular:** Laporan ini hanya memodelkan **9 fitur gejala klinis tabular** dari dataset PAD-UFES-20 (`2.298` baris, 6 kelas kanonis: `ACK, BCC, MEL, NEV, SCC, SEK`) tanpa memasukkan kelas kulit sehat (*healthy skin*).
2. **Penghapusan 17 Kolom Terlarang:** Kolom `biopsed` (penyebab *target leakage*) dan 16 kolom non-aplikasi lainnya dihapus agar model realistis digunakan masyarakat awam sebelum tindakan medis.
3. **Keterbatasan Statistik Sampel Kecil:** Kelas `MEL` hanya berjumlah 52 data (`2,26%`; split uji `n = 7`), sehingga metrik *Recall* `MEL` memiliki varians tinggi. Populasi data berasal dari klinik di Brasil sehingga belum divalidasi klinis pada populasi Indonesia.
4. **Status Non-Diagnostik:** Keluaran sistem berfungsi sebagai panduan skrining awal (triase risiko), bukan diagnosis dokter spesialis kulit.

### 1.5 Manfaat Penelitian

1. **Manfaat Akademik:** Menyajikan rujukan implementasi *pipeline* 12 tahap Kecerdasan Buatan pada data klinis tabular yang taat kaidah *anti-leakage* dan evaluasi medis berbasis *Recall* kelas kanker.
2. **Manfaat Praktis:** Menyediakan mesin inferensi gejala klinis yang cepat, ringan (`889,5 KB`), dan transparan untuk membantu triase awal kelainan kulit pada aplikasi DermaScan AI.
3. **Manfaat Rekayasa AI:** Menunjukkan praktik terbaik *training-serving parity* antara pelatihan *offline* (Scikit-Learn/LightGBM) dan layanan produksi *online* (FastAPI).
4. **Manfaat Penelitian Lanjutan:** Mendokumentasikan analisis kesalahan dan varians 5-Fold CV secara transparan sebagai dasar perbaikan dataset dan kalibrasi probabilitas di masa mendatang.

### 1.6 Deskripsi Singkat Sistem dan Metode

Dalam arsitektur besar proyek lintas mata kuliah **DermaScan AI**, sistem skrining awal menggabungkan dua cabang pemodelan terpisah: (1) pemodelan **data gejala klinis tabular** menggunakan **LightGBM** dan (2) pemodelan **citra lesi kulit** menggunakan *Convolutional Neural Network* (MobileNetV2; Sandler et al., 2018). **Secara khusus, laporan mata kuliah Kecerdasan Buatan ini berfokus murni pada pemodelan, evaluasi, validasi silang, dan integrasi cabang data gejala klinis tabular menggunakan algoritma LightGBM** tanpa membahas *Computer Vision* secara mendalam, sementara analisis citra berbasis CNN dikerjakan dan dilaporkan secara terpisah pada mata kuliah Visi Komputer.

---

## BAB II

## DATASET DAN PERMASALAHAN

### 2.1 Deskripsi Dataset PAD-UFES-20

Dataset yang digunakan adalah **PAD-UFES-20** (*Dermatological Dataset from the Federal University of Espírito Santo*; Pacheco et al., 2020) yang diambil dari berkas `ai_pipeline/data/raw/pad_ufes_20/metadata.csv`. Dataset ini berisi **2.298 baris** rekaman lesi kulit dan **26 kolom** atribut pasien, dengan `0` duplikat baris penuh dan `0` duplikat `img_id`. Seluruh rekaman diklasifikasikan ke dalam **6 kelas diagnosis kanonis**: `ACK`, `BCC`, `MEL`, `NEV`, `SCC`, dan `SEK`.

### 2.2 Tabel Atribut dan Perannya dalam Pemodelan

Dari 26 kolom asli, tepat **9 atribut** dipertahankan sebagai fitur model karena relevan secara klinis dan dapat diisi secara mandiri oleh pengguna aplikasi, sementara **17 kolom lainnya** dihapus (termasuk target `diagnostic`, identitas `patient_id/lesion_id/img_id`, serta kolom *leakage* `biopsed`).

**Tabel 2.1 Daftar Atribut Dataset PAD-UFES-20 dan Perannya**

| Kelompok | Nama Kolom | Tipe Data | Missing (%) | Peran dalam Pipeline AI |
|---|---|---|---:|---|
| **Fitur Numerik (1)** | `age` | Numerik (`float64`) | 0,00% | Fitur model (imputasi median *train*, rentang valid `[0, 120]`) |
| **Fitur Kategorikal (2)** | `gender` | Kategorikal (`MALE/FEMALE/UNK`) | 34,99% | Fitur model (imputasi token `UNK` + *One-Hot Encoding*) |
| | `region` | Kategorikal (14 lokasi tubuh) | 0,00% | Fitur model (*One-Hot Encoding* 14 enum anatomis) |
| **Gejala Biner (6)** | `itch`, `hurt`, `grew`, `bleed`, `changed`, `elevation` | Kategorikal (`True/False/UNK`) | 0,00% (`UNK` eksplisit) | Fitur model (normalisasi seragam CSV & API + *One-Hot Encoding*) |
| **Target & Grup (2)** | `diagnostic` | Kategorikal (6 kelas) | 0,00% | Label target klasifikasi multi-kelas (`y`) |
| | `patient_id` | String ID | 0,00% | Kunci pemisahan *anti-leakage* (`StratifiedGroupKFold`), tidak masuk fitur |
| **Dihapus — Leakage (1)** | `biopsed` | Boolean | 0,00% | **Wajib dihapus (ADR-03):** 100% kanker bernilai `True` (*target leakage*) |
| **Dihapus — Non-Aplikasi (14)** | `lesion_id`, `img_id`, `diameter_1`, `diameter_2`, `smoke`, `drink`, `background_father`, `background_mother`, `pesticide`, `skin_cancer_history`, `cancer_history`, `has_piped_water`, `has_sewage_system`, `fitspatrick` | Campuran | 0,00% – 35,77% | Dihapus karena identitas, alat ukur klinis, atau tidak tersedia pada formulir skrining mandiri |

### 2.3 Distribusi 6 Kelas Kanonis dan Bukti Target Leakage (`biopsed`)

Audit distribusi kelas pada `ai_pipeline/outputs/logs/cleaning_log.md` (Tabel 2.2) memperlihatkan ketidakseimbangan kelas yang tajam sekaligus bukti kuantitatif mengapa kolom `biopsed` wajib dibuang.

**Tabel 2.2 Distribusi 6 Kelas PAD-UFES-20 dan Persentase `biopsed == True`**

| Kelas | Nama Kondisi Medis | Jumlah (`n`) | Proporsi (%) | `biopsed == True` (%) | Triase Risiko |
|---|---|---:|---:|---:|---|
| `ACK` | *Actinic Keratosis* | 730 | 31,77% | 24,38% | Risiko Sedang |
| `BCC` | *Basal Cell Carcinoma* | 845 | 36,77% | **100,00%** | Risiko Tinggi |
| `MEL` | *Melanoma* | 52 | 2,26% | **100,00%** | Risiko Tinggi |
| `NEV` | *Melanocytic Nevus* | 244 | 10,62% | 24,59% | Risiko Rendah |
| `SCC` | *Squamous Cell Carcinoma* | 192 | 8,36% | **100,00%** | Risiko Tinggi |
| `SEK` | *Seborrheic Keratosis* | 235 | 10,23% | 6,38% | Risiko Rendah |
| **Total** | | **2.298** | **100,00%** | — | |

### 2.4 Contoh 5 Baris Aktual Dataset PAD-UFES-20

Tabel 2.3 menampilkan 5 baris data nyata dari `metadata.csv` (terekstrak pada `ai_pipeline/outputs/tables/metrics_kb_extra.md`) yang mewakili lima kelas berbeda.

**Tabel 2.3 Contoh 5 Baris Aktual Dataset PAD-UFES-20 (9 Fitur Klinis + Target)**

| `patient_id` | `age` | `gender` | `region` | `itch` | `hurt` | `grew` | `bleed` | `changed` | `elevation` | `diagnostic` |
|---|---:|---|---|---|---|---|---|---|---|---|
| `PAT_705` | 58 | FEMALE | FOREARM | FALSE | FALSE | TRUE | FALSE | FALSE | FALSE | **ACK** |
| `PAT_46` | 55 | FEMALE | NECK | TRUE | FALSE | TRUE | TRUE | TRUE | TRUE | **BCC** |
| `PAT_680` | 78 | MALE | BACK | FALSE | FALSE | TRUE | FALSE | TRUE | TRUE | **MEL** |
| `PAT_793` | 36 | MALE | BACK | TRUE | FALSE | FALSE | FALSE | FALSE | FALSE | **NEV** |
| `PAT_380` | 60 | MALE | NOSE | TRUE | FALSE | FALSE | FALSE | FALSE | FALSE | **SCC** |

### 2.5 Visualisasi Awal Dataset (EDA 300 DPI)

Keempat grafik EDA aktual hasil `eda_cleaning.py` ditampilkan pada Gambar 2.1 hingga Gambar 2.4.

![Gambar 2.1 Distribusi 6 Kelas Penyakit Kulit pada Dataset PAD-UFES-20](../../ai_pipeline/outputs/figures/eda_class_distribution.png)

*Gambar 2.1 Distribusi 6 Kelas Penyakit Kulit pada Dataset PAD-UFES-20*

![Gambar 2.2 Proporsi Missing Values per Kolom pada Dataset PAD-UFES-20](../../ai_pipeline/outputs/figures/eda_missing_values.png)

*Gambar 2.2 Proporsi Missing Values per Kolom pada Dataset PAD-UFES-20*

![Gambar 2.3 Distribusi Usia Pasien pada Dataset PAD-UFES-20](../../ai_pipeline/outputs/figures/eda_age_distribution.png)

*Gambar 2.3 Distribusi Usia Pasien pada Dataset PAD-UFES-20*

![Gambar 2.4 Persentase Kemunculan Gejala Klinis per Kelas Penyakit](../../ai_pipeline/outputs/figures/eda_symptom_rates.png)

*Gambar 2.4 Persentase Kemunculan Gejala Klinis per Kelas Penyakit*

### 2.6 Keterkaitan Dataset dengan Permasalahan Klinis

Visualisasi EDA memperlihatkan pola klinis yang selaras dengan literatur dermatologi: pasien kanker kulit (`BCC`, `SCC`, `MEL`) dan prakanker (`ACK`) terkonsentrasi pada rentang usia lebih lanjut (median usia keseluruhan `62,0` tahun, Q1 `52,0`, Q3 `72,0`) serta lebih sering mengalami gejala progresif seperti `bleed`, `grew`, `changed`, dan `elevation`, sedangkan lesi jinak (`NEV`) lebih banyak muncul pada usia relatif muda dengan gejala perdarahan/perubahan yang jauh lebih rendah. Karakteristik inilah yang menjadi dasar pemodelan prediktif berbasis gejala klinis tabular.

### 2.7 Landasan Teori Ringkas: LightGBM, 4 Pembanding, dan Anti-Leakage

1. **LightGBM (*Light Gradient Boosting Machine*):** Implementasi *Gradient Boosted Decision Trees* (GBDT) yang membangun pohon keputusan secara sekuensial untuk meminimalkan gradien fungsi kerugian *multiclass log-loss* ($F_t(\mathbf{x}) = F_{t-1}(\mathbf{x}) + \eta \cdot h_t(\mathbf{x})$). LightGBM memanfaatkan *Histogram-Based Split Finding*, pertumbuhan pohon *Leaf-Wise*, *Gradient-based One-Side Sampling* (GOSS), dan *Exclusive Feature Bundling* (EFB) sehingga sangat cepat dan akurat pada fitur tabular hasil *one-hot encoding* (Ke et al., 2017). Penanganan ketidakseimbangan kelas dilakukan melalui `class_weight='balanced'` ($w_c = N / (K \cdot n_c)$).
2. **Empat Algoritma Pembanding:** *Random Forest* (ansambel *bagging* pohon keputusan; Breiman, 2001), *Support Vector Machine* (SVM kernel RBF dengan margin maksimum & kalibrasi probabilitas), *K-Nearest Neighbors* (klasifikasi non-parametrik berbasis jarak $k=7$ tetangga terdekat), dan *Gaussian Naive Bayes* (klasifier probabilistik berbasis Teorema Bayes dengan asumsi independensi bersyarat).
3. **Anti-Leakage & StratifiedGroupKFold:** Mencegah *target leakage* (menghapus `biopsed`), *patient leakage* (memisahkan seluruh rekaman milik satu `patient_id` ke split yang sama), dan *preprocessing leakage* (melakukan `fit` pada `ColumnTransformer` **hanya** pada data latih).

---

## BAB III

## PIPELINE PENGEMBANGAN ARTIFICIAL INTELLIGENCE

### 3.1 Flowchart Pipeline Umum 12 Tahap

Agar setiap simbol dan teks terbaca besar serta tajam pada halaman A4, Flowchart Pipeline Umum 12 Tahap (ISO/ANSI) dibagi menjadi dua bagian yang dihubungkan oleh simbol *Off-page Reference* **`A`**: Bagian 1 (Tahap 1–6) pada Gambar 3.1 dan Bagian 2 (Tahap 7–12) pada Gambar 3.2.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#F8FAFC', 'primaryBorderColor': '#1E293B', 'primaryTextColor': '#0F172A', 'lineColor': '#334155', 'fontFamily': 'Times New Roman'}}}%%
flowchart TD
    S(["Mulai"]) --> T1{{"Tahap 1: Definisi Masalah & Konfigurasi<br/>6 Kelas Kanonis, SEED=42, Metrik Medis"}}
    T1 --> DB_RAW[("Dataset Mentah PAD-UFES-20<br/>metadata.csv (2.298 x 26)")]
    DB_RAW --> T2[/"Tahap 2: Akuisisi & Validasi Skema Data"/]
    T2 --> T3["Tahap 3: EDA & Audit Kualitas Data<br/>Missing 17,55%, Usia 6-94, Bukti Leakage biopsed"]
    T3 --> T4["Tahap 4: Data Cleaning & Drop 17 Kolom Terlarang<br/>Drop biopsed + Normalisasi 9 Fitur Klinis"]
    T4 --> T5[["Tahap 5: Feature Engineering<br/>ColumnTransformer (Median Imputer + OneHot -> 35 Fitur)"]]
    T5 --> T6[["Tahap 6: Anti-Leakage Group Split<br/>StratifiedGroupKFold per patient_id (overlap=0)<br/>Train 1.632 | Val 308 | Test 358"]]
    T6 --> OFF(("A"))
```

*Gambar 3.1 Flowchart Pipeline Pengembangan AI 12 Tahap — Bagian 1 (Tahap 1–6, Simbol ISO/ANSI)*

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#F8FAFC', 'primaryBorderColor': '#1E293B', 'primaryTextColor': '#0F172A', 'lineColor': '#334155', 'fontFamily': 'Times New Roman'}}}%%
flowchart TD
    OFF(("A")) --> T7[["Tahap 7: Pemodelan Baseline & 4 Pembanding<br/>Mayoritas BCC, RF, SVM, KNN, GaussianNB"]]
    T7 --> T8[["Tahap 8: Pelatihan Model Utama LightGBM<br/>LGBMClassifier (balanced, EarlyStopping=30)"]]
    T8 --> T9["Tahap 9: Evaluasi Held-Out Test (n=358)<br/>& Validasi Silang 5-Fold StratifiedGroupKFold"]
    T9 --> T10["Tahap 10: Interpretabilitas Model<br/>Top-15 Feature Importance & Analisis Kesalahan"]
    T10 --> T11[("Tahap 11: Serialisasi Artefak & Uji Paritas<br/>lgbm_model.joblib + encoder (selisih < 1e-3)")]
    T11 --> DEC{"Kriteria evaluasi &<br/>paritas tercapai?"}
    DEC -->|Tidak| T8
    DEC -->|Ya| T12[["Tahap 12: Integrasi Produksi & Monitoring<br/>FastAPI Stateless -> DermaScan AI (Android)"]]
    T12 --> OUT[/"Keluaran: Probabilitas 6 Kelas & Triase Risiko"/]
    OUT --> E(["Selesai"])
```

*Gambar 3.2 Flowchart Pipeline Pengembangan AI 12 Tahap — Bagian 2 (Tahap 7–12, Simbol ISO/ANSI)*

### 3.2 Flowchart Mekanisme Algoritma LightGBM

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#F8FAFC', 'primaryBorderColor': '#1E293B', 'primaryTextColor': '#0F172A', 'lineColor': '#334155', 'fontFamily': 'Times New Roman'}}}%%
flowchart TD
    S(["Mulai"]) --> PREP{{"Inisialisasi Hyperparameter LightGBM<br/>lr=0.05, num_leaves=15, class_weight=balanced"}}
    PREP --> IN[/"Masukan 9 Fitur Klinis (age, gender, region, 6 gejala)"/]
    IN --> PRE[["ColumnTransformer<br/>Imputasi Median + OneHot (35 Fitur)"]]
    PRE --> HIST["Histogram Binning & Exclusive Feature Bundling"]
    HIST --> GRAD["Hitung Gradien & Hessian Multiclass Log-Loss"]
    GRAD --> LEAF["Leaf-Wise Tree Growth (Pilih Split Gain Terbesar)"]
    LEAF --> UPD["Pembaruan Aditif: F_t(x) = F_(t-1)(x) + 0.05 * h_t(x)"]
    UPD --> DEC{"Val Loss membaik dalam 30 iterasi<br/>dan t < 300?"}
    DEC -->|Ya| GRAD
    DEC -->|Tidak| SOFT["Aktivasi Softmax 6 Kelas Kanonis"]
    SOFT --> OUT[/"Keluaran Probabilitas P(ACK, BCC, MEL, NEV, SCC, SEK)"/]
    OUT --> E(["Selesai"])
```

*Gambar 3.3 Flowchart Mekanisme Pelatihan dan Inferensi Algoritma LightGBM (Simbol ISO/ANSI)*

### 3.3 Implementasi 12 Tahap Pipeline AI

#### 3.3.1 Tahap 1 — Definisi Masalah dan Penentuan Metrik

**(a) Konsep dan Teori:** Perumusan masalah mengklasifikasikan permasalahan ke dalam *supervised multi-class classification* (6 kelas) dengan kondisi *imbalanced data* di domain medis, sehingga evaluasi wajib memprioritaskan *Macro F1*, *Balanced Accuracy*, dan *Mean Cancer Recall* ($\frac{1}{3}[\text{Rec}_{\text{MEL}} + \text{Rec}_{\text{BCC}} + \text{Rec}_{\text{SCC}}]$) selain *Overall Accuracy*.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 1 | Repo: ai_pipeline/configs/lgbm_pad_ufes.yaml
import json
import os
import warnings
from pathlib import Path

import joblib
import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    recall_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC

warnings.filterwarnings("ignore")

SEED = 42
np.random.seed(SEED)

CLASS_ORDER = ["ACK", "BCC", "MEL", "NEV", "SCC", "SEK"]
CANCER_CLASSES = ["MEL", "BCC", "SCC"]
LABEL_TO_IDX = {c: i for i, c in enumerate(CLASS_ORDER)}

NUMERIC_FEATURES = ["age"]
BINARY_SYMPTOMS = ["itch", "hurt", "grew", "bleed", "changed", "elevation"]
CATEGORICAL_FEATURES = ["gender", "region", *BINARY_SYMPTOMS]
ALL_MODEL_FEATURES = [*NUMERIC_FEATURES, *CATEGORICAL_FEATURES]
VALID_REGIONS = {
    "ABDOMEN", "ARM", "BACK", "CHEST", "EAR", "FACE", "FOOT",
    "FOREARM", "HAND", "LIP", "NECK", "NOSE", "SCALP", "THIGH",
}
FORBIDDEN_COLUMNS = [
    "biopsed", "patient_id", "lesion_id", "img_id", "diagnostic",
    "diameter_1", "diameter_2", "smoke", "drink", "background_father",
    "background_mother", "pesticide", "skin_cancer_history", "cancer_history",
    "has_piped_water", "has_sewage_system", "fitspatrick",
]

print("Environment ready | LightGBM:", lgb.__version__)
```

**(c) Hasil dan Analisis:** Kontrak urutan 6 kelas kanonis dibekukan sejak awal pada konfigurasi `ai_pipeline/configs/lgbm_pad_ufes.yaml` dan dijaga identik hingga *backend* FastAPI dan seeder SQLite Flutter.

#### 3.3.2 Tahap 2 — Akuisisi dan Validasi Dataset

**(a) Konsep dan Teori:** Akuisisi data yang baik diawali dengan validasi skema otomatis (*automated data validation*) untuk memastikan keutuhan dimensi, ketiadaan duplikat ID, dan keberadaan seluruh kolom wajib sebelum pelatihan dimulai.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 2 | Repo: ai_pipeline/scripts/validate_datasets.py
def resolve_metadata_path() -> Path:
    candidates = [
        Path("ai_pipeline/data/raw/pad_ufes_20/metadata.csv"),
        Path("../ai_pipeline/data/raw/pad_ufes_20/metadata.csv"),
        Path("/content/drive/MyDrive/dermascan/metadata.csv"),
        Path("/content/metadata.csv"),
        Path("metadata.csv"),
    ]
    for p in candidates:
        if p.exists():
            return p.resolve()

    # Jika di Google Colab, tawarkan unggah langsung
    try:
        from google.colab import files  # type: ignore
        print("File metadata.csv belum ditemukan. Silakan unggah metadata.csv PAD-UFES-20:")
        uploaded = files.upload()
        for fname in uploaded.keys():
            return Path(fname).resolve()
    except ImportError:
        pass

    raise FileNotFoundError(
        "metadata.csv PAD-UFES-20 tidak ditemukan. Letakkan di ai_pipeline/data/raw/pad_ufes_20/metadata.csv "
        "atau unggah saat menjalankan di Google Colab."
    )


META_PATH = resolve_metadata_path()
df_raw = pd.read_csv(META_PATH)
print(f"Dataset dimuat dari : {META_PATH}")
print(f"Dimensi             : {df_raw.shape[0]} baris x {df_raw.shape[1]} kolom")
display(df_raw.head(5)) if "display" in globals() else print(df_raw.head(5))
```

**(c) Hasil dan Analisis:** Skrip `validate_datasets.py` lulus `6/6` pemeriksaan (`data_validation_report.md`): terverifikasi tepat `2.298` baris, `26` kolom, `0` duplikat baris penuh, `0` duplikat `img_id`, serta seluruh 6 kelas teridentifikasi tanpa anomali label.

#### 3.3.3 Tahap 3 — Exploratory Data Analysis (EDA) dan Audit Kualitas Data

**(a) Konsep dan Teori:** EDA bertujuan memahami distribusi kelas, pola *missing values*, sebaran fitur numerik (*outlier*), serta mendeteksi potensi *target leakage* secara statistik.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 3 | Repo: ai_pipeline/src/tabular/eda_cleaning.py
print("Duplikat baris penuh :", int(df_raw.duplicated().sum()))
print("Duplikat img_id      :", int(df_raw["img_id"].duplicated().sum()))
print(f"Rata-rata missing    : {df_raw.isna().mean().mean()*100:.2f}%")
print(f"Missing gender       : {df_raw['gender'].isna().mean()*100:.2f}%")

# Distribusi 6 kelas + bukti Target Leakage pada kolom biopsed
dist_rows = []
for cls in CLASS_ORDER:
    sub = df_raw[df_raw["diagnostic"] == cls]
    biopsed_pct = (sub["biopsed"].astype(str).str.upper() == "TRUE").mean() * 100
    dist_rows.append({
        "Kelas": cls,
        "Jumlah (n)": len(sub),
        "Proporsi (%)": round(len(sub) / len(df_raw) * 100, 2),
        "biopsed == True (%)": round(biopsed_pct, 2),
    })
dist_df = pd.DataFrame(dist_rows)
print("\n=== Distribusi 6 Kelas & Bukti Target Leakage (biopsed) ===")
print(dist_df.to_string(index=False))

# Audit Usia
age_num = pd.to_numeric(df_raw["age"], errors="coerce")
q1, med, q3 = age_num.quantile([0.25, 0.50, 0.75])
iqr = q3 - q1
print(f"\nUsia -> Min: {age_num.min():.1f} | Q1: {q1:.1f} | Median: {med:.1f} | Q3: {q3:.1f} | Max: {age_num.max():.1f}")
print(f"Outlier di luar [0, 120]: {int(((age_num < 0) | (age_num > 120)).sum())} baris")

# Visualisasi EDA
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
sns.barplot(data=dist_df, x="Kelas", y="Jumlah (n)", color="#0D9488", ax=axes[0])
axes[0].set_title("Distribusi 6 Kelas PAD-UFES-20 (n = 2.298)")
sns.histplot(age_num.dropna(), bins=25, kde=True, color="#0284C7", ax=axes[1])
axes[1].set_title("Distribusi Usia Pasien PAD-UFES-20")
plt.tight_layout()
plt.show()
```

**(c) Hasil dan Analisis:** Ditemukan rata-rata nilai hilang keseluruhan `17,55%` dengan 13 kolom hilang `34,99%–35,77%` (termasuk `gender` `34,99%`), usia berkisar `6,0–94,0` tahun (median `62,0`, Q1 `52,0`, Q3 `72,0`, `0` nilai di luar rentang biologis `[0, 120]`, `53` *outlier* statistik usia muda dipertahankan karena valid secara klinis), serta bukti kritis bahwa `100,00%` kelas kanker (`BCC`, `MEL`, `SCC`) memiliki `biopsed == True` (Gambar 2.1–2.4).

#### 3.3.4 Tahap 4 — Data Cleaning dan Penghapusan Kolom Leakage

**(a) Konsep dan Teori:** Pembersihan data menstandardisasi representasi nilai agar konsisten antara CSV mentah dan input pengguna aplikasi serta membuang seluruh kolom terlarang guna mencegah kebocoran target.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 4 | Repo: ai_pipeline/src/tabular/preprocess.py
def normalize_gender(v):
    if pd.isna(v):
        return "UNK"
    s = str(v).strip().upper()
    if s in ("MALE", "L", "M"):
        return "MALE"
    if s in ("FEMALE", "P", "F"):
        return "FEMALE"
    return "UNK"


def normalize_region(v):
    if pd.isna(v):
        return "UNK"
    s = str(v).strip().upper()
    return s if s in VALID_REGIONS else "UNK"


def normalize_symptom(v):
    if pd.isna(v):
        return "UNK"
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, (int, np.integer)):
        return "True" if int(v) == 1 else ("False" if int(v) == 0 else "UNK")
    s = str(v).strip().upper()
    if s in ("TRUE", "1", "YES"):
        return "True"
    if s in ("FALSE", "0", "NO"):
        return "False"
    return "UNK"


def normalize_tabular_df(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    age_s = pd.to_numeric(df["age"], errors="coerce")
    out["age"] = age_s.where((age_s >= 0) & (age_s <= 120), np.nan).astype(np.float64)
    out["gender"] = df["gender"].map(normalize_gender)
    out["region"] = df["region"].map(normalize_region)
    for col in BINARY_SYMPTOMS:
        out[col] = df[col].map(normalize_symptom)
    assert list(out.columns) == ALL_MODEL_FEATURES
    assert set(out.columns).isdisjoint(set(FORBIDDEN_COLUMNS)), "Forbidden column leaked!"
    return out
```

**(c) Hasil dan Analisis:** Sebanyak 17 kolom terlarang berhasil dihapus secara tegas, nilai gejala mentah (`TRUE`/`FALSE`/`UNK`) diseragamkan menjadi `True`/`False`/`UNK`, dan `gender` diseragamkan menjadi `MALE`/`FEMALE`/`UNK` sehingga identik dengan pemetaan API (`L -> MALE`, `P -> FEMALE`, `1 -> True`, `0 -> False`).

#### 3.3.5 Tahap 5 — Feature Engineering dan Transformasi (`ColumnTransformer`)

**(a) Konsep dan Teori:** Algoritma ML memerlukan representasi numerik seragam. `ColumnTransformer` menggabungkan `SimpleImputer(strategy="median")` untuk fitur numerik `age` dan `SimpleImputer(strategy="constant", fill_value="UNK")` + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` untuk 8 fitur kategorikal (`gender`, `region`, dan 6 gejala biner).

**(b) Implementasi Kode:**

```python
# Colab: Tahap 5 | Repo: ai_pipeline/src/tabular/preprocess.py
def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", Pipeline([("imputer", SimpleImputer(strategy="median"))]), NUMERIC_FEATURES),
            (
                "cat",
                Pipeline([
                    ("imputer", SimpleImputer(strategy="constant", fill_value="UNK")),
                    ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
                ]),
                CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )


X_clean = normalize_tabular_df(df_raw)
y_all = df_raw["diagnostic"].map(LABEL_TO_IDX).to_numpy()
groups_all = df_raw["patient_id"].astype(str).to_numpy()
print("Fitur bersih (9 fitur):", list(X_clean.columns))
```

**(c) Hasil dan Analisis:** Sembilan fitur klinis mentah ditransformasikan menjadi matriks padat **35 fitur terenkode** (`feature_schema.json`: 1 `num__age`, 3 `gender`, 14 `region`, 17 gejala biner/UNK), siap dikonsumsi oleh LightGBM maupun model pembanding tanpa *error* ketika menerima kategori tak dikenal.

#### 3.3.6 Tahap 6 — Pemisahan Data Anti-Leakage (`patient_id`)

**(a) Konsep dan Teori:** Karena satu pasien dapat memiliki beberapa lesi, pemisahan acak standar menyebabkan *patient leakage*. `StratifiedGroupKFold` berdasarkan `patient_id` menjamin seluruh rekaman pasien yang sama berada pada satu split saja dengan proporsi kelas tetap seimbang.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 6 | Repo: ai_pipeline/scripts/prepare_splits.py
# Gunakan split resmi repositori jika tersedia agar 100% identik; jika tidak, bangun StratifiedGroupKFold
split_candidates = [
    Path("ai_pipeline/data/processed/pad_ufes_splits.csv"),
    Path("../ai_pipeline/data/processed/pad_ufes_splits.csv"),
]
split_path = next((p for p in split_candidates if p.exists()), None)

if split_path is not None:
    splits_df = pd.read_csv(split_path)
    df_merged = df_raw[["img_id", "patient_id"]].merge(splits_df[["img_id", "split"]], on="img_id", how="inner")
    split_col = df_merged["split"].to_numpy()
    print(f"Memakai split anti-leakage resmi: {split_path}")
else:
    sgkf_outer = StratifiedGroupKFold(n_splits=6)
    tr_val_idx, test_idx = next(sgkf_outer.split(X_clean, y_all, groups_all))
    sgkf_inner = StratifiedGroupKFold(n_splits=6)
    tr_rel, val_rel = next(sgkf_inner.split(X_clean.iloc[tr_val_idx], y_all[tr_val_idx], groups_all[tr_val_idx]))
    split_col = np.full(len(df_raw), "train", dtype=object)
    split_col[tr_val_idx[val_rel]] = "val"
    split_col[test_idx] = "test"
    print("Split StratifiedGroupKFold baru berhasil dibuat.")

tr_mask = split_col == "train"
va_mask = split_col == "val"
te_mask = split_col == "test"

assert set(groups_all[tr_mask]).isdisjoint(set(groups_all[va_mask]))
assert set(groups_all[tr_mask]).isdisjoint(set(groups_all[te_mask]))
assert set(groups_all[va_mask]).isdisjoint(set(groups_all[te_mask]))

print(f"Ukuran Split -> Train: {tr_mask.sum()} | Val: {va_mask.sum()} | Test: {te_mask.sum()} | Patient overlap: 0")

# Fit ColumnTransformer HANYA pada Train!
preprocessor = build_preprocessor()
X_tr = preprocessor.fit_transform(X_clean[tr_mask])
X_va = preprocessor.transform(X_clean[va_mask])
X_te = preprocessor.transform(X_clean[te_mask])
y_tr, y_va, y_te = y_all[tr_mask], y_all[va_mask], y_all[te_mask]
encoded_feature_names = list(preprocessor.get_feature_names_out())
print(f"Dimensi matriks fitur terenkode: {X_tr.shape[1]} fitur")
```

**(c) Hasil dan Analisis:** Diperoleh split resmi `pad_ufes_splits.csv` dengan ukuran **Train = 1.632**, **Val = 308**, dan **Test = 358** (`patient_id` *overlap* = **0** antar seluruh split), dengan keenam kelas terwakili lengkap di tiap split (`Test`: ACK=100, BCC=144, MEL=7, NEV=39, SCC=35, SEK=33).

#### 3.3.7 Tahap 7 — Pemodelan Baseline dan Empat Algoritma Pembanding

**(a) Konsep dan Teori:** Model utama harus dibandingkan terhadap *baseline* naif (menebak kelas mayoritas `BCC`) serta empat algoritma klasifikasi klasik (*Random Forest, SVM RBF, KNN $k=7$, GaussianNB*) pada split yang persis sama untuk memastikan keunggulan algoritmik nyata.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 7 | Repo: ai_pipeline/scripts/train_lgbm.py
def evaluate_predictions(y_true, y_pred) -> dict:
    rec = recall_score(y_true, y_pred, labels=list(range(6)), average=None, zero_division=0)
    return {
        "Acc": accuracy_score(y_true, y_pred),
        "Macro F1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "Bal. Acc": balanced_accuracy_score(y_true, y_pred),
        "Rec MEL": rec[LABEL_TO_IDX["MEL"]],
        "Rec BCC": rec[LABEL_TO_IDX["BCC"]],
        "Rec SCC": rec[LABEL_TO_IDX["SCC"]],
        "Mean Cancer Rec": float(np.mean([rec[LABEL_TO_IDX[c]] for c in CANCER_CLASSES])),
    }


results = []

# 0. Baseline Kelas Mayoritas (selalu tebak BCC)
y_pred_maj = np.full_like(y_te, fill_value=LABEL_TO_IDX["BCC"])
results.append({"Model": "Baseline Mayoritas (BCC)", **evaluate_predictions(y_te, y_pred_maj)})

# 2-5. Empat Model Pembanding (SVM & KNN memakai StandardScaler agar skala usia setara one-hot)
baselines = {
    "RandomForest": RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=SEED),
    "SVM (RBF)": Pipeline([("scaler", StandardScaler()), ("clf", SVC(probability=True, class_weight="balanced", random_state=SEED))]),
    "KNN (k=7)": Pipeline([("scaler", StandardScaler()), ("clf", KNeighborsClassifier(n_neighbors=7))]),
    "GaussianNB": GaussianNB(),
}
for name, clf in baselines.items():
    clf.fit(X_tr, y_tr)
    results.append({"Model": name, **evaluate_predictions(y_te, clf.predict(X_te))})
```

**(c) Hasil dan Analisis:** *Baseline* kelas mayoritas hanya mencapai *Test Accuracy* `40,22%` dan *Macro F1* `0,0956`, sementara model pembanding terbaik pada konfigurasi *pipeline* pelatihan adalah SVM (*Test Macro F1* `0,6043`, *Recall SCC* hanya `14,29%`) dan Random Forest (*Test Macro F1* `0,5869`, *Recall SCC* `22,86%`). Rincian perbandingan lengkap disajikan pada Bab IV (Tabel 4.3).

#### 3.3.8 Tahap 8 — Pelatihan Model Utama LightGBM

**(a) Konsep dan Teori:** LightGBM dikonfigurasi untuk klasifikasi 6 kelas dengan *regularisasi* daun (`num_leaves=15`, `min_child_samples=10`, `subsample=0.8`, `colsample_bytree=0.8`), pembobotan kelas seimbang (`class_weight="balanced"`), serta *EarlyStopping* 30 iterasi pada split validasi untuk mencegah *overfitting*.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 8 | Repo: ai_pipeline/scripts/train_lgbm.py
# 1. LightGBM (Model Utama)
lgbm_clf = lgb.LGBMClassifier(
    objective="multiclass",
    num_class=6,
    class_weight="balanced",
    n_estimators=300,
    learning_rate=0.05,
    num_leaves=15,
    min_child_samples=10,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=SEED,
    verbose=-1,
)
lgbm_clf.fit(
    X_tr, y_tr,
    eval_set=[(X_va, y_va)],
    callbacks=[lgb.early_stopping(stopping_rounds=30, verbose=False)],
)
y_pred_lgbm = lgbm_clf.predict(X_te)
results.append({"Model": "LightGBM", **evaluate_predictions(y_te, y_pred_lgbm)})

res_df = pd.DataFrame(results)
print("=== Perbandingan Model pada Held-Out Test Split (n = 358) ===")
print(res_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
```

**(c) Hasil dan Analisis:** Model LightGBM konvergen stabil pada split validasi (*Val Macro F1* `0,5807`, *Val Balanced Accuracy* `0,6202`) dan mencapai performa tertinggi pada *held-out test split* (`n = 358`): **Test Accuracy `72,07%`**, **Test Macro F1 `0,6234`**, **Test Balanced Accuracy `0,6456`**, serta **Mean Cancer Recall `0,5949`** (dengan *Recall SCC* `57,14%`, lebih dari 2x lipat seluruh pembandingnya).

#### 3.3.9 Tahap 9 — Evaluasi Mendalam dan Validasi Silang 5-Fold

**(a) Konsep dan Teori:** Selain pengujian satu kali pada *held-out test split*, dilakukan **5-Fold `StratifiedGroupKFold`** pada seluruh `2.298` baris dengan `ColumnTransformer` di-`fit` ulang di dalam setiap fold latih untuk mengukur rata-rata dan simpangan baku generalisasi.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 9 | Repo: ai_pipeline/scripts/eval_kb_extra.py
print("=== Classification Report LightGBM (Held-Out Test Split, n = 358) ===")
print(classification_report(y_te, y_pred_lgbm, target_names=CLASS_ORDER, digits=4, zero_division=0))

# Plot Confusion Matrix & Top-15 Feature Importance
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

cm = confusion_matrix(y_te, y_pred_lgbm, labels=list(range(6)))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=CLASS_ORDER, yticklabels=CLASS_ORDER, ax=axes[0])
axes[0].set_title("Confusion Matrix LightGBM (Test n = 358)")
axes[0].set_xlabel("Prediksi")
axes[0].set_ylabel("Aktual")
plt.tight_layout()
plt.show()

# Validasi Silang 5-Fold (StratifiedGroupKFold per patient_id)
sgkf = StratifiedGroupKFold(n_splits=5)
cv_rows = []
for fold_i, (f_tr, f_va) in enumerate(sgkf.split(X_clean, y_all, groups_all), start=1):
    assert set(groups_all[f_tr]).isdisjoint(set(groups_all[f_va]))
    pre_f = build_preprocessor()
    X_ftr = pre_f.fit_transform(X_clean.iloc[f_tr])
    X_fva = pre_f.transform(X_clean.iloc[f_va])
    clf_f = lgb.LGBMClassifier(
        objective="multiclass", num_class=6, class_weight="balanced",
        n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=10,
        subsample=0.8, colsample_bytree=0.8, random_state=SEED, verbose=-1,
    )
    clf_f.fit(
        X_ftr, y_all[f_tr],
        eval_set=[(X_fva, y_all[f_va])],
        callbacks=[lgb.early_stopping(stopping_rounds=30, verbose=False)],
    )
    cv_rows.append({"Fold": f"Fold {fold_i}", **evaluate_predictions(y_all[f_va], clf_f.predict(X_fva))})

cv_df = pd.DataFrame(cv_rows)
print("\n=== Validasi Silang 5-Fold StratifiedGroupKFold (patient_id overlap = 0) ===")
print(cv_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print(
    f"\nMean ± Std -> Acc: {cv_df['Acc'].mean():.4f} ± {cv_df['Acc'].std(ddof=1):.4f} | "
    f"Macro F1: {cv_df['Macro F1'].mean():.4f} ± {cv_df['Macro F1'].std(ddof=1):.4f} | "
    f"Bal. Acc: {cv_df['Bal. Acc'].mean():.4f} ± {cv_df['Bal. Acc'].std(ddof=1):.4f}"
)
```

**(c) Hasil dan Analisis:** Visualisasi *Confusion Matrix* LightGBM pada *test split* ditampilkan pada Gambar 3.4, sedangkan hasil 5-Fold CV mencatat **Accuracy `0,6910 ± 0,0191`**, **Macro F1 `0,6022 ± 0,0387`**, dan **Balanced Accuracy `0,6271 ± 0,0433`** (selengkapnya pada Bab IV Tabel 4.2).

![Gambar 3.4 Confusion Matrix Model LightGBM pada Held-Out Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_lgbm_pad_ufes.png)

*Gambar 3.4 Confusion Matrix Model LightGBM pada Held-Out Test Split PAD-UFES-20 (n = 358)*

#### 3.3.10 Tahap 10 — Interpretabilitas Model (*Feature Importance*)

**(a) Konsep dan Teori:** Pada domain kesehatan, transparansi fitur yang paling menentukan keputusan model sangat penting untuk memverifikasi kesesuaian klinis (*clinical plausibility*). LightGBM menyediakan metrik *split importance* yang menghitung frekuensi sebuah fitur dipilih sebagai titik pemisah pada seluruh pohon.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 10 | Repo: ai_pipeline/scripts/eval_kb_extra.py
fig, ax = plt.subplots(figsize=(8, 5.5))
top15 = sorted(zip(encoded_feature_names, lgbm_clf.feature_importances_), key=lambda x: x[1], reverse=True)[:15]
f_labels = [x[0].replace("num__", "").replace("cat__", "") for x in top15][::-1]
f_vals = [x[1] for x in top15][::-1]
ax.barh(f_labels, f_vals, color="#0D9488")
ax.set_title("Top-15 Feature Importance (Split Count)")
ax.set_xlabel("Split Count")
plt.tight_layout()
plt.show()
```

**(c) Hasil dan Analisis:** Gambar 3.5 menampilkan grafik **Top-15 Feature Importance** aktual dari `backend_api/artifacts/lgbm_model.joblib`. Fitur **`age`** mendominasi secara mutlak (`2.314` split), diikuti status gatal **`itch_False`** (`353`), **`gender_UNK`** (`341`), elevasi **`elevation_False`** (`338`), lokasi tubuh **`region_BACK`** (`320`) dan **`region_FOREARM`** (`216`), perubahan lesi **`changed_True`** (`207`), perdarahan **`bleed_False`** (`204`), **`region_FACE`** (`201`), serta pertumbuhan **`grew_False`** (`197`). Temuan ini selaras dengan faktor epidemiologi klinis bahwa usia pasien, lokasi paparan matahari (*face, forearm, nose*), dan perubahan/perdarahan lesi adalah indikator utama triase dermatologi.

![Gambar 3.5 Top-15 Fitur Klinis Terpenting pada Model LightGBM (PAD-UFES-20)](../../ai_pipeline/outputs/figures/feature_importance_lgbm.png)

*Gambar 3.5 Top-15 Fitur Klinis Terpenting pada Model LightGBM (PAD-UFES-20)*

#### 3.3.11 Tahap 11 — Serialisasi Artefak dan Uji Paritas Numerik

**(a) Konsep dan Teori:** Model dan *encoder* wajib diserialisasi bersama skema fitur (`feature_schema.json`) serta diverifikasi terhadap kasus referensi (*parity test*) guna memastikan probabilitas keluaran di server produksi identik dengan *pipeline* pelatihan (`selisih < 1e-3`).

**(b) Implementasi Kode:**

```python
# Colab: Tahap 11 | Repo: ai_pipeline/scripts/export_to_backend.py
EXPORT_DIR = Path("exported_kb_artifacts")
EXPORT_DIR.mkdir(exist_ok=True)
joblib.dump(lgbm_clf, EXPORT_DIR / "lgbm_model.joblib")
joblib.dump(preprocessor, EXPORT_DIR / "tabular_encoder.joblib")
(EXPORT_DIR / "feature_schema.json").write_text(
    json.dumps({"class_order": CLASS_ORDER, "encoded_feature_names": encoded_feature_names}, indent=2),
    encoding="utf-8",
)
print(f"Artefak berhasil diekspor ke: {EXPORT_DIR.resolve()}")

# Uji Inferensi 3 Kasus Profil Klinis (identik dengan lgbm_parity_ref.json)
loaded_model = joblib.load(EXPORT_DIR / "lgbm_model.joblib")
loaded_encoder = joblib.load(EXPORT_DIR / "tabular_encoder.joblib")

test_cases = [
    {"name": "Kasus 1 (Risiko Tinggi - Usia 68, FACE, 5/6 gejala Ya)", "age": 68, "gender": "L", "region": "FACE", "itch": 1, "hurt": 0, "grew": 1, "bleed": 1, "changed": 1, "elevation": 1},
    {"name": "Kasus 2 (Risiko Sedang - Usia 54, FOREARM, Gatal saja)", "age": 54, "gender": "P", "region": "FOREARM", "itch": 1, "hurt": 0, "grew": 0, "bleed": 0, "changed": 0, "elevation": 0},
    {"name": "Kasus 3 (Risiko Rendah - Usia 26, BACK, Menonjol saja)", "age": 26, "gender": "P", "region": "BACK", "itch": 0, "hurt": 0, "grew": 0, "bleed": 0, "changed": 0, "elevation": 1},
]

print("\n=== Hasil Uji Inferensi Model .joblib ===")
for case in test_cases:
    row_df = normalize_tabular_df(pd.DataFrame([case]))
    probs = loaded_model.predict_proba(loaded_encoder.transform(row_df))[0]
    top_idx = int(np.argmax(probs))
    print(f"- {case['name']}")
    print(f"  Prediksi Utama: {CLASS_ORDER[top_idx]} ({probs[top_idx]*100:.2f}%) | Distribusi: "
          + ", ".join(f"{c}: {p*100:.2f}%" for c, p in zip(CLASS_ORDER, probs)))
```

**(c) Hasil dan Analisis:** Artefak berhasil diekspor dan diverifikasi SHA-256 pada `backend_api/artifacts/VERSIONS.txt`: `lgbm_model.joblib` (`889.500` byte), `tabular_encoder.joblib` (`4.693` byte), dan `feature_schema.json` (`2.371` byte). Pengujian paritas terhadap 3 profil klinis (`lgbm_parity_ref.json`) lulus dengan selisih probabilitas **`< 1e-3`**.

#### 3.3.12 Tahap 12 — Integrasi Produksi FastAPI Stateless dan Pemantauan

**(a) Konsep dan Teori:** Model `.joblib` dimuat satu kali ke memori saat *startup* layanan FastAPI (`lifespan`) agar latensi rendah, dan diproses secara *stateless* tanpa menyimpan data pribadi pasien di server.

**(b) Implementasi Kode:**

```python
# Colab: Tahap 12 | Repo: backend_api/app/services/lgbm_service.py
def payload_to_model_dataframe(payload: dict[str, Any]) -> pd.DataFrame:
    """API form payload -> normalized single-row DataFrame (9 model features)."""
    age = pd.to_numeric(payload.get("age"), errors="coerce")
    if pd.notna(age) and not (0 <= float(age) <= 120):
        age = np.nan
    row = {
        "age": float(age) if pd.notna(age) else np.nan,
        "gender": normalize_gender_value(payload.get("gender")),
        "region": normalize_region_value(payload.get("body_location")),
        "itch": normalize_binary_symptom_value(payload.get("is_itching")),
        "hurt": normalize_binary_symptom_value(payload.get("is_painful")),
        "grew": normalize_binary_symptom_value(payload.get("is_growing")),
        "bleed": normalize_binary_symptom_value(payload.get("is_bleeding")),
        "changed": normalize_binary_symptom_value(payload.get("is_changed", 0)),
        "elevation": normalize_binary_symptom_value(payload.get("is_elevated", 0)),
    }
    return pd.DataFrame([row], columns=ALL_MODEL_FEATURES)


class LgbmService:
    """Loads LightGBM + ColumnTransformer once and serves single-row inference."""

    def __init__(self, model_path: Path, encoder_path: Path, schema_path: Path) -> None:
        self._model = joblib.load(model_path)
        self._encoder = joblib.load(encoder_path)
        schema = json.loads(schema_path.read_text(encoding="utf-8"))

        if schema["class_order"] != CLASS_ORDER:
            raise ValueError("feature_schema.json class_order mismatch")
        if list(self._model.classes_) != list(range(len(CLASS_ORDER))):
            raise ValueError("LightGBM classes_ do not follow CLASS_ORDER indices")
        encoded = [str(n) for n in self._encoder.get_feature_names_out()]
        if encoded != schema["encoded_feature_names"]:
            raise ValueError("Encoder feature names differ from feature_schema.json")

    def predict(self, payload: dict[str, Any]) -> np.ndarray:
        """Return 6 probabilities (0..1) ordered as CLASS_ORDER."""
        frame = payload_to_model_dataframe(payload)
        probs = self._model.predict_proba(self._encoder.transform(frame))[0]
        return np.asarray(probs, dtype=np.float64)

    def warm_up(self) -> None:
        self.predict(
            {
                "age": 50, "gender": "L", "body_location": "FACE",
                "is_itching": 0, "is_painful": 0, "is_growing": 0, "is_bleeding": 0,
            }
        )
```

**(c) Hasil dan Analisis:** Layanan `lgbm_service.py` terverifikasi lulus `38/38` `pytest` (`test_api.py`), menghasilkan median latensi server **`97 ms` (`0,097 s`)** pada 10 permintaan beruntun, dan telah diuji *end-to-end* pada perangkat Android fisik **Samsung Galaxy A25 5G (Android 16)** (Bab IV Skenario S4).

---

## BAB IV

## PENGUJIAN DAN EVALUASI

### 4.1 Skenario S1 — Evaluasi Held-Out Test Split (`n = 358`)

Tabel 4.1 menampilkan hasil evaluasi per kelas model **LightGBM** pada *held-out test split* PAD-UFES-20 (`n = 358`, `patient_id` *overlap* = 0; sumber: `ai_pipeline/outputs/tables/metrics_tabular_comparison.md`).

**Tabel 4.1 Evaluasi Per Kelas Model LightGBM pada Held-Out Test Split (`n = 358`)**

| Kelas | Support (`n`) | Precision | Recall | F1-Score | Interpretasi Klinis |
|---|---:|---:|---:|---:|---|
| `ACK` | 100 | 0.7849 | 0.7300 | 0.7565 | Stabil (lesi prakanker di area terpapar UV) |
| `BCC` | 144 | 0.8760 | 0.7847 | 0.8278 | Kinerja tertinggi pada kelas kanker mayoritas |
| `MEL` | 7 | 0.3000 | 0.4286 | 0.3529 | Sampel sangat kecil (`n=7`), sensitif terhadap variasi 1 data |
| `NEV` | 39 | 0.7105 | 0.6923 | 0.7013 | Baik dalam mengenali lesi jinak pada usia lebih muda |
| `SCC` | 35 | 0.3774 | 0.5714 | 0.4545 | *Recall* tertinggi dibanding seluruh model pembanding tabular |
| `SEK` | 33 | 0.6286 | 0.6667 | 0.6471 | Cukup seimbang antara presisi dan *recall* |
| **Agregat** | **358** | **0.6129 (Macro)** | **0.6456 (Bal. Acc)** | **0.6234 (Macro F1)** | **Test Accuracy = 0.7207 (72,07%)** |

### 4.2 Skenario S2 — Validasi Silang 5-Fold (`StratifiedGroupKFold` per `patient_id`)

Untuk menguji kestabilan model terhadap perbedaan partisi pasien, dilakukan **5-Fold `StratifiedGroupKFold`** pada seluruh `2.298` baris PAD-UFES-20 (`patient_id` *overlap* = 0 di seluruh 5 fold; sumber: `ai_pipeline/outputs/tables/metrics_kb_extra.md`).

**Tabel 4.2 Hasil Validasi Silang 5-Fold LightGBM (PAD-UFES-20, `n = 2.298`)**

| Fold | `n` Val | `n` MEL | Accuracy | Macro F1 | Balanced Acc | Recall MEL | Recall BCC | Recall SCC | Mean Cancer Recall |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fold 1 | 460 | 11 | 0.6630 | 0.5583 | 0.5850 | 0.4545 | 0.6746 | 0.2368 | 0.4553 |
| Fold 2 | 460 | 10 | 0.7043 | 0.6435 | 0.6678 | 0.6000 | 0.7633 | 0.4872 | 0.6168 |
| Fold 3 | 460 | 10 | 0.6848 | 0.5782 | 0.5870 | 0.2000 | 0.7515 | 0.4359 | 0.4625 |
| Fold 4 | 459 | 10 | 0.6906 | 0.5887 | 0.6197 | 0.5000 | 0.7574 | 0.3421 | 0.5332 |
| Fold 5 | 459 | 11 | 0.7124 | 0.6421 | 0.6761 | 0.7273 | 0.7219 | 0.2632 | 0.5708 |
| **Mean ± Std** | **459,6** | **10,4** | **0.6910 ± 0.0191** | **0.6022 ± 0.0387** | **0.6271 ± 0.0433** | **0.4964 ± 0.1960** | **0.7337 ± 0.0367** | **0.3530 ± 0.1079** | **0.5277 ± 0.0695** |

Simpangan baku *Accuracy* yang sangat kecil (`± 0,0191`) dan *Recall BCC* (`± 0,0367`) membuktikan kestabilan generalisasi LightGBM lintas pasien. Sebaliknya, simpangan baku *Recall MEL* yang tinggi (`0,4964 ± 0,1960`) secara matematis mengonfirmasi ketidakstabilan statistik akibat sangat sedikitnya sampel `MEL` (`10–11` sampel per fold).

### 4.3 Skenario S3 — Komparasi 5 Algoritma Tabular dan Baseline Kelas Mayoritas

Tabel 4.3 membandingkan LightGBM terhadap *Baseline Kelas Mayoritas* (selalu memprediksi `BCC`) dan 4 algoritma pembanding pada *held-out test split* (`n = 358`; sumber: `metrics_tabular_comparison.md` dan `metrics_kb_extra.md`).

**Tabel 4.3 Komparasi Baseline Mayoritas dan 5 Algoritma Tabular (Test Split, `n = 358`)**

| Model | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline Kelas Mayoritas (`BCC`) | 0.4022 | 0.0956 | 0.1667 | 0.0000 | 1.0000 | 0.0000 | 0.3333 |
| **LightGBM (Model Terpilih)** | **0.7207** | **0.6234** | **0.6456** | 0.4286 | 0.7847 | **0.5714** | **0.5949** |
| SVM | 0.7067 | 0.6043 | 0.5946 | 0.7143 | 0.8472 | 0.1429 | 0.5681 |
| Random Forest | 0.6983 | 0.5869 | 0.5669 | 0.4286 | 0.8542 | 0.2286 | 0.5038 |
| KNN ($k=7$) | 0.6816 | 0.4682 | 0.4576 | 0.1429 | 0.8750 | 0.0571 | 0.3583 |
| Naive Bayes (GaussianNB) | 0.4385 | 0.3648 | 0.5075 | 1.0000 | 0.6458 | 0.0857 | 0.5772 |

LightGBM melampaui *Baseline Kelas Mayoritas* secara masif (`+31,85%` *Accuracy*, `+0,5278` *Macro F1*, `+0,4789` *Balanced Accuracy*) sekaligus mengungguli seluruh 4 algoritma pembanding pada *Test Accuracy*, *Test Macro F1*, *Test Balanced Accuracy*, dan *Mean Cancer Recall*.

### 4.4 Skenario S4 — Uji Fungsional REST API dan Perangkat Android Fisik

Pengujian fungsional dilakukan pada dua tingkat: (1) uji paritas 3 profil klinis terhadap `lgbm_parity_ref.json` via `pytest` (`38/38` lulus, selisih `< 1e-3`, median latensi server `97 ms`) dan (2) pengujian *end-to-end* pada perangkat Android fisik **Samsung Galaxy A25 5G (Android 16)** yang terhubung ke server FastAPI real (`http://10.28.91.44:8000`; sumber: `docs/blackbox_test_sheet.md`).

**Tabel 4.4 Hasil Uji Fungsional Paritas API (`lgbm_parity_ref.json`) dan Uji HP Fisik**

| Kode Uji | Profil Input Klinis | Prediksi Utama LightGBM | Probabilitas LightGBM | Status / Keterangan |
|---|---|---|---|---|
| API-P1 | Usia 68, L, `FACE`, 5/6 gejala `Ya` (`hurt=0`) | **`BCC`** (Risiko Tinggi) | `57,54%` (`SCC 34,82%`) | **LULUS** (Paritas `< 1e-3`) |
| API-P2 | Usia 54, P, `FOREARM`, hanya `itch=1` | **`ACK`** (Risiko Sedang) | `92,69%` (`BCC 4,06%`) | **LULUS** (Paritas `< 1e-3`) |
| API-P3 | Usia 26, P, `BACK`, hanya `elevation=1` | **`NEV`** (Risiko Rendah) | `97,03%` (`BCC 1,50%`) | **LULUS** (Paritas `< 1e-3`) |
| HP-01 (Galaxy A25 5G) | Usia 22, L, `BACK`, 6/6 gejala `Ya` (durasi 65 hr) | Kontribusi pada **`BCC`** | `37,26%` (Fusion `47,72%`, `1081 ms`) | **LULUS** (`13_Hasil...galeri.jpeg`) |
| HP-02 (Galaxy A25 5G) | Usia 22, L, `HAND`, hanya `itch=1` (durasi 2 hr) | Kontribusi pada **`NEV`** | `63,36%` (Fusion `44,55%`, `714 ms`) | **LULUS** (`16_Hasil...kamera.jpeg`) |
| HP-03 (Galaxy A25 5G) | Retry setelah server mati -> hidup (draf utuh) | Kontribusi pada **`NEV`** | `63,36%` (Fusion `42,12%`, `87 ms`) | **LULUS** (`21_Hasil...coba lagi.jpeg`) |

### 4.5 Analisis Kesalahan dan Keterbatasan Ilmiah

1. **Ketidakstabilan Statistik Kelas `MEL`:** Dengan hanya 52 data total (`n = 7` di *test split*, `10–11` di tiap fold CV), simpangan baku *Recall MEL* mencapai `± 0,1960`. Oleh karena itu, performa `MEL` tidak boleh diklaim stabil secara klinis.
2. **Tumpang Tindih Gejala `SCC` vs `BCC`/`ACK`:** Berdasarkan *Confusion Matrix* (Gambar 3.4), kesalahan tersering pada `SCC` (`Precision 37,74%`) terjadi karena gejala klinis `SCC` (usia lanjut, area terpapar matahari, mudah berdarah/menonjol) sangat mirip dengan `BCC` dan `ACK`. Ketika diintegrasikan pada sistem produksi dengan cabang visual CNN (dikerjakan di mata kuliah Visi Komputer), *Multimodal Late Fusion* (`w_cnn=0,50, w_lgbm=0,50`) menaikkan *Test Accuracy* dari `72,07%` menjadi `76,54%` dan *Macro F1* dari `0,6234` menjadi `0,6880`.
3. **Ketiadaan Kelas Kulit Sehat & Bias Populasi Brasil:** Model tidak memiliki kelas kulit normal (*healthy skin*) dan seluruh data berasal dari klinik di Brasil, sehingga validasi pada populasi Indonesia mutlak diperlukan sebelum penggunaan klinis formal.
4. **Dampak Penghapusan `biopsed`:** Menghapus `biopsed` menurunkan skor artifisial tetapi menjamin kejujuran ilmiah dan relevansi penggunaan nyata.

---

## BAB V

## KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

1. Seluruh **12 Tahap Pipeline Pengembangan AI** pada dataset tabular PAD-UFES-20 (`2.298` baris, `26` kolom) berhasil dilaksanakan secara bersih dan bebas kebocoran data: penghapusan 17 kolom terlarang termasuk `biopsed` (`100%` bernilai `True` pada `BCC/MEL/SCC`), normalisasi 9 fitur klinis menjadi 35 fitur terenkode via `ColumnTransformer`, serta pemisahan `StratifiedGroupKFold` berbasis `patient_id` (`overlap = 0`).
2. Pada *held-out test split* (`n = 358`), **LightGBM** terbukti menjadi model tabular terbaik dengan **Test Accuracy `72,07%`**, **Test Macro F1 `0,6234`**, **Test Balanced Accuracy `0,6456`**, dan **Mean Cancer Recall `0,5949`** (`Recall SCC 57,14%`), jauh melampaui *Baseline Kelas Mayoritas* (`Accuracy 40,22%`, `Macro F1 0,0956`) maupun SVM (`Macro F1 0,6043`), Random Forest (`0,5869`), KNN (`0,4682`), dan GaussianNB (`0,3648`).
3. Validasi Silang **5-Fold `StratifiedGroupKFold`** mengonfirmasi stabilitas generalisasi LightGBM dengan **Accuracy `0,6910 ± 0,0191`**, **Macro F1 `0,6022 ± 0,0387`**, dan **Balanced Accuracy `0,6271 ± 0,0433`**, sementara analisis *Feature Importance* menunjukkan fitur `age` (`2.314` split), status gatal (`itch`), elevasi (`elevation`), dan lokasi anatomis (`BACK`, `FOREARM`, `FACE`) sebagai determinan utama.
4. Artefak model (`lgbm_model.joblib`, `tabular_encoder.joblib`, `feature_schema.json`) berhasil diintegrasikan ke REST API FastAPI *stateless* (`38/38 pytest` lulus, paritas `< 1e-3`, median latensi `97 ms`) dan terverifikasi berfungsi nyata pada perangkat **Samsung Galaxy A25 5G (Android 16)**.

### 5.2 Saran

1. **Perluasan Sampel Minoritas & Kelas Kulit Sehat:** Menambah data kelas `MEL` dan `SCC`, menambahkan kelas kulit sehat/normal, serta mengumpulkan data gejala klinis populasi Indonesia bersama dokter spesialis kulit.
2. **Kalibrasi Probabilitas & Penyetelan Threshold Risiko:** Menerapkan *Isotonic Regression* atau *Platt Scaling* serta optimasi ambang batas keputusan (*threshold tuning*) khusus kelas kanker untuk menekan angka *False Negative*.
3. **Explainable AI Tingkat Pasien (SHAP):** Menambahkan penjelasan kontribusi fitur lokal per pasien berbasis nilai SHAP agar rekomendasi triase semakin transparan secara klinis.
4. **Validasi Klinis Prospektif:** Melaksanakan uji banding prospektif terhadap diagnosis dokter spesialis kulit (Sp.KK/Sp.DVE) sebelum diadopsi di fasilitas kesehatan primer.

---

## DAFTAR PUSTAKA

### Jurnal & Publikasi Internasional

Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324

Esteva, A., Kuprel, B., Novoa, R. A., Ko, J., Swetter, S. M., Blau, H. M., & Thrun, S. (2017). Dermatologist-level classification of skin cancer with deep neural networks. *Nature*, 542(7639), 115–118. https://doi.org/10.1038/nature21056

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 3146–3154.

Pacheco, A. G. C., & Krohling, R. A. (2020). The impact of patient clinical information on automated skin cancer detection. *Computers in Biology and Medicine*, 116, 103545. https://doi.org/10.1016/j.compbiomed.2019.103545

Pacheco, A. G. C., Lima, G. R., Salomão, A. S., Krohling, B., Biral, I. P., de Angelo, G. G., Alves Jr, F. C. R., Esgario, J. G. M., Simora, A. C., Castro, P. B. C., Rodrigues, F. B., Frasson, P. H. L., Krohling, R. A., Knidel, H., Santos, M. C. S., do Espírito Santo, R. B., Macedo, T. L. S. G., Canuto, T. R. P., & de Barros, L. F. S. (2020). PAD-UFES-20: A skin lesion dataset composed of patient data and clinical images collected from smartphones. *Data in Brief*, 32, 106221. https://doi.org/10.1016/j.dib.2020.106221

Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 4510–4520. https://doi.org/10.1109/CVPR.2018.00474

Tschandl, P., Rosendahl, C., & Kittler, H. (2018). The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions. *Scientific Data*, 5(1), 180161. https://doi.org/10.1038/sdata.2018.161

### Jurnal Nasional

Anjani, I. A. D. P., Bimantoro, F., & Akhyar, H. (2026). Klasifikasi Citra Kelainan Kulit Menggunakan ResNet50 dan MobileNetV2 pada Dataset HAM10000. *Jurnal Teknologi Informasi, Komputer, dan Aplikasinya (JTIKA)*, 8(2), 167–180. https://doi.org/10.29303/jtika.v8i2.612

Herimanto, Dharma, A. S., Amalia, J., Largo, D., & Sihite, C. A. P. (2024). Performance Analysis of MobileNetV3-based Convolutional Neural Network for Facial Skin Disorder Classification. *Jurnal RESTI (Rekayasa Sistem dan Teknologi Informasi)*, 8(6), 701–709. https://doi.org/10.29207/resti.v8i6.5982

Kushartanto, A. I., Fauziah, F., & Aldisa, R. T. (2024). Comparison of CNN and SVM Methods on Web-based Skin Disease Classification Process. *Sinkron: Jurnal dan Penelitian Teknik Informatika*, 8(2), 778–788. https://doi.org/10.33395/sinkron.v8i2.13349

Rizqya, A. I., Anggadimas, N. M., & Misdram, M. (2025). Deteksi Penyakit Kulit dengan Metode Convolutional Neural Network Menggunakan Arsitektur VGG19. *Jurnal Teknologi Terpadu*, 11(2), 87–93. https://doi.org/10.54914/jtt.v11i2.1900

Sari, D. P., & Irawan, B. (2026). Implementasi CNN MobileNetV2 untuk Klasifikasi Kanker Kulit Dermatoskopi Digital Medis. *RIGGS: Journal of Artificial Intelligence and Digital Business*, 4(4), 14959–14968. https://doi.org/10.31004/riggs.v4i4.6050

---

## LAMPIRAN

1. **Notebook Google Colab Pipeline 12 Tahap (Kecerdasan Buatan):** `notebooks/DermaScan_KB_LightGBM_PAD_UFES_20.ipynb` (teruji eksekusi lokal penuh tanpa error pada `.venv` dengan hasil identik terhadap `ai_pipeline/outputs/`).
2. **Dataset Publik PAD-UFES-20:** Pacheco et al. (2020), *Data in Brief*, 32, 106221 — https://doi.org/10.1016/j.dib.2020.106221 (Mendeley Data: https://data.mendeley.com/datasets/zr7vgbcyr2/1).
3. **Dokumentasi & Artefak Repositori:**
   - Log audit pembersihan & validasi: `ai_pipeline/outputs/logs/cleaning_log.md`, `ai_pipeline/outputs/data_validation_report.md`.
   - Tabel evaluasi & 5-Fold CV: `ai_pipeline/outputs/tables/metrics_tabular_comparison.md`, `ai_pipeline/outputs/tables/metrics_kb_extra.md`.
   - Artefak produksi & paritas: `backend_api/artifacts/{lgbm_model.joblib, tabular_encoder.joblib, feature_schema.json, VERSIONS.txt}`, `ai_pipeline/outputs/parity/lgbm_parity_ref.json`.
   - Lembar uji perangkat fisik: `docs/blackbox_test_sheet.md` (Samsung Galaxy A25 5G — Android 16).
