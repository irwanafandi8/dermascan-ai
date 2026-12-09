"""Generate the two Google Colab-ready notebooks for DermaScan AI:
1. notebooks/DermaScan_KB_LightGBM_PAD_UFES_20.ipynb (12-Stage AI Pipeline, Tabular LightGBM)
2. notebooks/DermaScan_VisKom_CNN_TwoStage_Fusion.ipynb (MobileNetV2 Two-Stage + Late Fusion)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NB_DIR = REPO_ROOT / "notebooks"


def md_cell(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip("\n").splitlines()],
    }


def code_cell(code: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in code.strip("\n").splitlines()],
    }


def make_notebook(cells: list[dict], accelerator: str | None = None) -> dict:
    meta = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.10.6",
        },
    }
    if accelerator:
        meta["colab"] = {"provenance": [], "gpuType": accelerator}
        meta["accelerator"] = "GPU"
    return {
        "cells": cells,
        "metadata": meta,
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def build_kb_notebook() -> dict:
    cells = [
        md_cell(
            """# DermaScan AI — Pipeline 12 Tahap Kecerdasan Buatan (Data Klinis Tabular PAD-UFES-20)

**Mata Kuliah:** Kecerdasan Buatan — Dosen Pengampu: Vera Wati, M.Kom.
**Kelompok 9 (Kelas D4RPL.C):** Irwan Afandi (2305066), Nurmala Rahmawati (2305077), Tiara Sifani (2305084)
**Institusi:** Prodi D4 Rekayasa Perangkat Lunak, Politeknik Negeri Indramayu (2026)

Notebook ini mengimplementasikan seluruh **12 Tahap Pipeline Pengembangan AI** secara reproduksibel untuk klasifikasi 6 kelas penyakit kulit (`ACK, BCC, MEL, NEV, SCC, SEK`) berbasis **9 fitur gejala klinis bebas *leakage*** menggunakan **LightGBM**, dibandingkan dengan **Random Forest, SVM, KNN, Gaussian Naive Bayes**, serta **Baseline Kelas Mayoritas**, dilengkapi **5-Fold `StratifiedGroupKFold` (`patient_id`)**, *Confusion Matrix*, *Feature Importance*, ekspor `.joblib`, dan uji inferensi mandiri."""
        ),
        md_cell("## Tahap 1: Definisi Masalah & Konfigurasi Lingkungan"),
        code_cell(
            """import json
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

print("Environment ready | LightGBM:", lgb.__version__)"""
        ),
        md_cell(
            """## Tahap 2: Akuisisi Data (`metadata.csv` PAD-UFES-20)

Sel ini mendukung 3 mode otomatis agar tidak pernah mengalami `FileNotFoundError`:
1. **Lokal Repositori:** Otomatis membaca `ai_pipeline/data/raw/pad_ufes_20/metadata.csv` jika dijalankan di dalam repo.
2. **Google Drive (Colab):** Membaca dari `/content/drive/MyDrive/dermascan/metadata.csv` jika Google Drive di-mount.
3. **Unggah Manual (Colab):** Membuka dialog `files.upload()` untuk mengunggah `metadata.csv`."""
        ),
        code_cell(
            """def resolve_metadata_path() -> Path:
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
display(df_raw.head(5)) if "display" in globals() else print(df_raw.head(5))"""
        ),
        md_cell("## Tahap 3: Exploratory Data Analysis (EDA) & Audit Kualitas Data"),
        code_cell(
            """print("Duplikat baris penuh :", int(df_raw.duplicated().sum()))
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
print("\\n=== Distribusi 6 Kelas & Bukti Target Leakage (biopsed) ===")
print(dist_df.to_string(index=False))

# Audit Usia
age_num = pd.to_numeric(df_raw["age"], errors="coerce")
q1, med, q3 = age_num.quantile([0.25, 0.50, 0.75])
iqr = q3 - q1
print(f"\\nUsia -> Min: {age_num.min():.1f} | Q1: {q1:.1f} | Median: {med:.1f} | Q3: {q3:.1f} | Max: {age_num.max():.1f}")
print(f"Outlier di luar [0, 120]: {int(((age_num < 0) | (age_num > 120)).sum())} baris")

# Visualisasi EDA
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
sns.barplot(data=dist_df, x="Kelas", y="Jumlah (n)", color="#0D9488", ax=axes[0])
axes[0].set_title("Distribusi 6 Kelas PAD-UFES-20 (n = 2.298)")
sns.histplot(age_num.dropna(), bins=25, kde=True, color="#0284C7", ax=axes[1])
axes[1].set_title("Distribusi Usia Pasien PAD-UFES-20")
plt.tight_layout()
plt.show()"""
        ),
        md_cell("## Tahap 4 & 5: Data Cleaning, Penghapusan Leakage (`biopsed`), & Normalisasi 9 Fitur"),
        code_cell(
            """def normalize_gender(v):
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
print("Fitur bersih (9 fitur):", list(X_clean.columns))"""
        ),
        md_cell("## Tahap 6: Anti-Leakage Group Split per `patient_id` (Train / Val / Test)"),
        code_cell(
            """# Gunakan split resmi repositori jika tersedia agar 100% identik; jika tidak, bangun StratifiedGroupKFold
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
print(f"Dimensi matriks fitur terenkode: {X_tr.shape[1]} fitur")"""
        ),
        md_cell("## Tahap 7 & 8: Pemodelan LightGBM vs 4 Pembanding & Baseline Kelas Mayoritas"),
        code_cell(
            """def evaluate_predictions(y_true, y_pred) -> dict:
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

res_df = pd.DataFrame(results)
print("=== Perbandingan Model pada Held-Out Test Split (n = 358) ===")
print(res_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))"""
        ),
        md_cell("## Tahap 9: Evaluasi Mendalam (Per Kelas, Confusion Matrix, Feature Importance, & 5-Fold CV)"),
        code_cell(
            """print("=== Classification Report LightGBM (Held-Out Test Split, n = 358) ===")
print(classification_report(y_te, y_pred_lgbm, target_names=CLASS_ORDER, digits=4, zero_division=0))

# Plot Confusion Matrix & Top-15 Feature Importance
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

cm = confusion_matrix(y_te, y_pred_lgbm, labels=list(range(6)))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=CLASS_ORDER, yticklabels=CLASS_ORDER, ax=axes[0])
axes[0].set_title("Confusion Matrix LightGBM (Test n = 358)")
axes[0].set_xlabel("Prediksi")
axes[0].set_ylabel("Aktual")

top15 = sorted(zip(encoded_feature_names, lgbm_clf.feature_importances_), key=lambda x: x[1], reverse=True)[:15]
f_labels = [x[0].replace("num__", "").replace("cat__", "") for x in top15][::-1]
f_vals = [x[1] for x in top15][::-1]
axes[1].barh(f_labels, f_vals, color="#0D9488")
axes[1].set_title("Top-15 Feature Importance (Split Count)")
axes[1].set_xlabel("Split Count")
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
print("\\n=== Validasi Silang 5-Fold StratifiedGroupKFold (patient_id overlap = 0) ===")
print(cv_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print(
    f"\\nMean ± Std -> Acc: {cv_df['Acc'].mean():.4f} ± {cv_df['Acc'].std(ddof=1):.4f} | "
    f"Macro F1: {cv_df['Macro F1'].mean():.4f} ± {cv_df['Macro F1'].std(ddof=1):.4f} | "
    f"Bal. Acc: {cv_df['Bal. Acc'].mean():.4f} ± {cv_df['Bal. Acc'].std(ddof=1):.4f}"
)"""
        ),
        md_cell("## Tahap 10, 11, & 12: Ekspor Artefak `.joblib` dan Uji Inferensi Kasus Klinis"),
        code_cell(
            """EXPORT_DIR = Path("exported_kb_artifacts")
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

print("\\n=== Hasil Uji Inferensi Model .joblib ===")
for case in test_cases:
    row_df = normalize_tabular_df(pd.DataFrame([case]))
    probs = loaded_model.predict_proba(loaded_encoder.transform(row_df))[0]
    top_idx = int(np.argmax(probs))
    print(f"- {case['name']}")
    print(f"  Prediksi Utama: {CLASS_ORDER[top_idx]} ({probs[top_idx]*100:.2f}%) | Distribusi: "
          + ", ".join(f"{c}: {p*100:.2f}%" for c, p in zip(CLASS_ORDER, probs)))"""
        ),
    ]
    return make_notebook(cells)


def build_viskom_notebook() -> dict:
    cells = [
        md_cell(
            """# DermaScan AI — Visi Komputer: MobileNetV2 Two-Stage Transfer Learning & Multimodal Late Fusion

**Mata Kuliah:** Visi Komputer — Dosen Pengampu: Rosena Shintabella, S.T., M.Kom.
**Kelompok 9 (Kelas D4RPL.C):** Irwan Afandi (2305066), Nurmala Rahmawati (2305077), Tiara Sifani (2305084)
**Institusi:** Prodi D4 Rekayasa Perangkat Lunak, Politeknik Negeri Indramayu (2026)

Notebook ini dirancang untuk dijalankan di **Google Colab (Runtime GPU T4)** guna mereproduksi *pipeline* Visi Komputer DermaScan AI:
1. Prapemrosesan citra seragam (`PIL RGB -> Bilinear 224x224 -> mobilenet_v2.preprocess_input [-1, 1]`).
2. **Stage 1:** Pre-training MobileNetV2 pada HAM10000 (7 kelas, split `lesion_id`).
3. **Stage 2:** Fine-tuning **Model B (Two-Stage HAM10000 -> PAD-UFES-20)** vs **Model A (Direct ImageNet -> PAD-UFES-20)** pada 6 kelas kanonis (`ACK, BCC, MEL, NEV, SCC, SEK`, split `patient_id`).
4. Evaluasi **Multimodal Late Fusion** (`w_cnn = 0.50, w_lgbm = 0.50`), kurva training, *Confusion Matrix*, serta uji prediksi 1 gambar."""
        ),
        md_cell("## 1. Setup Lingkungan & Cek GPU T4 Colab"),
        code_cell(
            """import os
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import tensorflow as tf
from PIL import Image
from sklearn.metrics import accuracy_score, balanced_accuracy_score, classification_report, confusion_matrix, f1_score, recall_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.utils.class_weight import compute_class_weight

SEED = 42
tf.keras.utils.set_random_seed(SEED)
print("TensorFlow:", tf.__version__, "| GPU:", tf.config.list_physical_devices("GPU"))

HAM_CLASSES = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
PAD_CLASSES = ["ACK", "BCC", "MEL", "NEV", "SCC", "SEK"]
CANCER_CLASSES = ["MEL", "BCC", "SCC"]
IMG_SIZE = 224
BATCH_SIZE = 32"""
        ),
        md_cell(
            """## 2. Mount Google Drive / Konfigurasi Path Dataset

Sesuaikan `DATA_ROOT` ke folder Google Drive Anda yang berisi `ham10000/` dan `pad_ufes_20/` (atau biarkan default jika dijalankan di dalam repositori lokal)."""
        ),
        code_cell(
            """# Uncomment di Google Colab untuk mount Drive:
# from google.colab import drive
# drive.mount('/content/drive')

DATA_ROOT = Path("/content/drive/MyDrive/dermascan/raw")
if not DATA_ROOT.exists():
    DATA_ROOT = Path("ai_pipeline/data/raw")
if not DATA_ROOT.exists():
    DATA_ROOT = Path("../ai_pipeline/data/raw")

HAM_DIR = DATA_ROOT / "ham10000"
PAD_DIR = DATA_ROOT / "pad_ufes_20"
print("DATA_ROOT :", DATA_ROOT.resolve())
print("HAM_DIR   :", HAM_DIR.exists(), "| PAD_DIR:", PAD_DIR.exists())"""
        ),
        md_cell("## 3. Prapemrosesan Citra Seragam (Identik dengan FastAPI) & Augmentasi Train"),
        code_cell(
            """def load_and_preprocess_image(img_path: str | Path) -> np.ndarray:
    \"\"\"PIL RGB -> Bilinear 224x224 -> mobilenet_v2.preprocess_input [-1, 1].\"\"\"
    with Image.open(img_path) as im:
        im = im.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
        arr = np.asarray(im, dtype=np.float32)
    return tf.keras.applications.mobilenet_v2.preprocess_input(arr)


data_augmentation = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal_and_vertical"),
    tf.keras.layers.RandomRotation(20.0 / 360.0),
    tf.keras.layers.RandomZoom(0.15),
    tf.keras.layers.RandomContrast(0.1),
], name="train_augmentation")


def build_mobilenetv2_classifier(num_classes: int, dropout: float = 0.35, backbone: tf.keras.Model | None = None) -> tuple[tf.keras.Model, tf.keras.Model]:
    if backbone is None:
        backbone = tf.keras.applications.MobileNetV2(
            input_shape=(IMG_SIZE, IMG_SIZE, 3),
            include_top=False,
            weights="imagenet",
        )
    backbone.trainable = False
    inputs = tf.keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3), name="image_input")
    x = backbone(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(dropout)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)
    model = tf.keras.Model(inputs, outputs)
    return model, backbone


print("Fungsi prapemrosesan & pembangun MobileNetV2 siap.")"""
        ),
        md_cell("## 4. Fungsi Pelatihan Dua Fase (Phase A Frozen -> Phase B Unfreeze 30 Layer)"),
        code_cell(
            """def make_tf_dataset(paths, labels, augment: bool = False, shuffle: bool = False):
    def _gen():
        for p, y in zip(paths, labels):
            yield load_and_preprocess_image(p), int(y)

    ds = tf.data.Dataset.from_generator(
        _gen,
        output_signature=(
            tf.TensorSpec(shape=(IMG_SIZE, IMG_SIZE, 3), dtype=tf.float32),
            tf.TensorSpec(shape=(), dtype=tf.int32),
        ),
    )
    if shuffle:
        ds = ds.shuffle(512, seed=SEED)
    ds = ds.batch(BATCH_SIZE)
    if augment:
        ds = ds.map(lambda x, y: (data_augmentation(x, training=True), y), num_parallel_calls=tf.data.AUTOTUNE)
    return ds.prefetch(tf.data.AUTOTUNE)


def train_two_phase(model, backbone, ds_train, ds_val, y_train, phase_a_ep=6, phase_b_ep=10, patience=5):
    classes = np.unique(y_train)
    cw_arr = compute_class_weight("balanced", classes=classes, y=y_train)
    class_weight = {int(c): float(w) for c, w in zip(classes, cw_arr)}

    # Phase A: Train classifier head only
    backbone.trainable = False
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    hist_a = model.fit(
        ds_train, validation_data=ds_val, epochs=phase_a_ep, class_weight=class_weight,
        callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True)],
    )

    # Phase B: Fine-tune last 30 layers of backbone
    backbone.trainable = True
    for layer in backbone.layers[:-30]:
        layer.trainable = False
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-4), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    hist_b = model.fit(
        ds_train, validation_data=ds_val, epochs=phase_b_ep, class_weight=class_weight,
        callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True)],
    )
    return hist_a, hist_b"""
        ),
        md_cell(
            """## 5. Stage 1 (HAM10000) & Stage 2 (Model A Direct vs Model B Two-Stage pada PAD-UFES-20)

Jalankan sel ini pada Google Colab T4 GPU ketika folder dataset `ham10000/` dan `pad_ufes_20/` sudah tersedia di `DATA_ROOT`."""
        ),
        code_cell(
            """RUN_TRAINING = False  # Ubah menjadi True di Google Colab T4 GPU untuk melatih ulang penuh

if RUN_TRAINING:
    # --- Stage 1: HAM10000 (split per lesion_id) ---
    ham_meta = pd.read_csv(HAM_DIR / "HAM10000_metadata.csv")
    img_map_ham = {p.stem: p for p in HAM_DIR.rglob("*.jpg")}
    ham_meta["path"] = ham_meta["image_id"].map(img_map_ham)
    ham_meta["y"] = ham_meta["dx"].map({c: i for i, c in enumerate(HAM_CLASSES)})

    sgkf_ham = StratifiedGroupKFold(n_splits=5)
    tr_i, va_i = next(sgkf_ham.split(ham_meta, ham_meta["y"], ham_meta["lesion_id"]))
    ds_ham_tr = make_tf_dataset(ham_meta.iloc[tr_i]["path"], ham_meta.iloc[tr_i]["y"], augment=True, shuffle=True)
    ds_ham_va = make_tf_dataset(ham_meta.iloc[va_i]["path"], ham_meta.iloc[va_i]["y"])

    s1_model, s1_backbone = build_mobilenetv2_classifier(num_classes=7, dropout=0.30)
    train_two_phase(s1_model, s1_backbone, ds_ham_tr, ds_ham_va, ham_meta.iloc[tr_i]["y"].to_numpy(), phase_a_ep=5, phase_b_ep=10, patience=3)
    s1_backbone.save("mobilenetv2_ham10000_backbone.keras")

    # --- Stage 2: PAD-UFES-20 (split per patient_id) ---
    pad_meta = pd.read_csv(PAD_DIR / "metadata.csv")
    img_map_pad = {p.name: p for p in PAD_DIR.rglob("*.png")}
    pad_meta["path"] = pad_meta["img_id"].map(img_map_pad)
    pad_meta["y"] = pad_meta["diagnostic"].map({c: i for i, c in enumerate(PAD_CLASSES)})

    sgkf_pad = StratifiedGroupKFold(n_splits=6)
    trva_i, te_i = next(sgkf_pad.split(pad_meta, pad_meta["y"], pad_meta["patient_id"]))
    tr_rel, va_rel = next(StratifiedGroupKFold(n_splits=6).split(pad_meta.iloc[trva_i], pad_meta.iloc[trva_i]["y"], pad_meta.iloc[trva_i]["patient_id"]))
    pad_tr, pad_va, pad_te = pad_meta.iloc[trva_i[tr_rel]], pad_meta.iloc[trva_i[va_rel]], pad_meta.iloc[te_i]

    ds_pad_tr = make_tf_dataset(pad_tr["path"], pad_tr["y"], augment=True, shuffle=True)
    ds_pad_va = make_tf_dataset(pad_va["path"], pad_va["y"])
    ds_pad_te = make_tf_dataset(pad_te["path"], pad_te["y"])

    # Model A: Direct ImageNet -> PAD-UFES-20
    m_direct, bb_direct = build_mobilenetv2_classifier(num_classes=6, dropout=0.35)
    train_two_phase(m_direct, bb_direct, ds_pad_tr, ds_pad_va, pad_tr["y"].to_numpy(), phase_a_ep=8, phase_b_ep=20, patience=5)

    # Model B: Two-Stage HAM10000 -> PAD-UFES-20
    loaded_bb = tf.keras.models.load_model("mobilenetv2_ham10000_backbone.keras")
    m_twostage, bb_twostage = build_mobilenetv2_classifier(num_classes=6, dropout=0.35, backbone=loaded_bb)
    train_two_phase(m_twostage, bb_twostage, ds_pad_tr, ds_pad_va, pad_tr["y"].to_numpy(), phase_a_ep=8, phase_b_ep=20, patience=5)
    m_twostage.save("mobilenetv2.keras")
else:
    print("RUN_TRAINING=False -> Lewati training penuh (gunakan model terlatih atau ubah ke True di Colab T4 GPU).")"""
        ),
        md_cell("## 6. Evaluasi Multimodal Late Fusion (`w_cnn = 0.50, w_lgbm = 0.50`) & Uji Prediksi 1 Gambar"),
        code_cell(
            """def multimodal_late_fusion(prob_cnn: np.ndarray, prob_lgbm: np.ndarray, w_cnn: float = 0.50, w_lgbm: float = 0.50) -> np.ndarray:
    assert abs((w_cnn + w_lgbm) - 1.0) < 1e-6
    return w_cnn * prob_cnn + w_lgbm * prob_lgbm


def predict_single_image(model_path: Path, image_path: Path):
    model = tf.keras.models.load_model(model_path)
    x = np.expand_dims(load_and_preprocess_image(image_path), axis=0)
    probs = model.predict(x, verbose=0)[0]
    top3_idx = np.argsort(probs)[::-1][:3]
    print(f"Prediksi CNN untuk {image_path.name}:")
    for rank, idx in enumerate(top3_idx, start=1):
        print(f"  Top-{rank}: {PAD_CLASSES[idx]} -> {probs[idx]*100:.2f}%")
    return probs


# Contoh uji cepat jika model terlatih & gambar paritas tersedia di repositori
model_candidate = next((p for p in [Path("backend_api/artifacts/mobilenetv2.keras"), Path("../backend_api/artifacts/mobilenetv2.keras"), Path("mobilenetv2.keras")] if p.exists()), None)
img_candidate = next((p for p in [Path("ai_pipeline/outputs/parity/cnn_parity_0.png"), Path("../ai_pipeline/outputs/parity/cnn_parity_0.png")] if p.exists()), None)

if model_candidate and img_candidate:
    predict_single_image(model_candidate, img_candidate)
else:
    print("Siap untuk uji prediksi 1 gambar setelah model `mobilenetv2.keras` dan gambar uji tersedia.")"""
        ),
    ]
    return make_notebook(cells, accelerator="T4")


def main():
    NB_DIR.mkdir(parents=True, exist_ok=True)
    kb_path = NB_DIR / "DermaScan_KB_LightGBM_PAD_UFES_20.ipynb"
    vk_path = NB_DIR / "DermaScan_VisKom_CNN_TwoStage_Fusion.ipynb"

    kb_path.write_text(json.dumps(build_kb_notebook(), indent=2, ensure_ascii=False), encoding="utf-8")
    vk_path.write_text(json.dumps(build_viskom_notebook(), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Generated {kb_path}")
    print(f"[OK] Generated {vk_path}")


if __name__ == "__main__":
    main()
