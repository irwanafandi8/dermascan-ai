# ML_SPEC - Pipeline AI & Visi Komputer (Python lokal, non-Colab)

## 1. Struktur & Konfigurasi
```
ai_pipeline/
  configs/ cnn_ham10000.yaml cnn_pad_ufes.yaml lgbm_pad_ufes.yaml fusion_config.yaml
  src/ common/(seed.py class_mapping.py splits.py io.py preprocess_image.py metrics.py plots.py)
       cnn/(dataset.py model.py train.py evaluate.py)   tabular/(eda_cleaning.py preprocess.py models.py)   fusion/(calibrate.py)
  scripts/ validate_datasets.py prepare_splits.py build_image_cache.py benchmark_speed.py
           train_cnn_stage1.py train_cnn_stage2.py train_lgbm.py evaluate_fusion.py export_to_backend.py
  outputs/ figures/ tables/ checkpoints/ models/ logs/
```
Semua skrip: `argparse` + `--config path.yaml`, seed 42 (`random`, `numpy`, `tensorflow`), `pathlib.Path`, log ke `outputs/logs/`.

## 2. Split (satu sumber kebenaran, `prepare_splits.py`)
- HAM10000: `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)` group=`lesion_id`, fold 0 sebagai val -> 80/20. Simpan `ham10000_splits.csv` (kolom: `image_id, lesion_id, dx, split`).
- PAD-UFES-20: dua tahap `StratifiedGroupKFold` group=`patient_id`: (a) `n_splits=7` -> satu fold test (~14%); (b) sisa dengan `n_splits=6` -> satu fold val (~14%); sisanya train (~71%). Pilih fold **pertama** yang membuat setiap kelas ada di val dan test; catat fold terpilih. Toleransi proporsi 70/15/15 +-4 poin. Simpan `pad_ufes_splits.csv` (`img_id, patient_id, lesion_id, diagnostic, split`).
- Assertion wajib: irisan grup antar split = 0; semua kelas ada di setiap split; jumlah baris = total data.
- Fit imputer/encoder/scaler/class weight **hanya pada train**.

## 3. CNN (Visi Komputer)
**Preprocessing:** baca gambar -> RGB -> resize 224x224 -> `tf.keras.applications.mobilenet_v2.preprocess_input` ([-1,1]). Satu fungsi `common/preprocess_image.py::preprocess_pil(img)` dipakai training, evaluasi, dan **disalin identik** ke backend. Augmentasi (train saja): flip horizontal/vertikal, rotasi +-20 deg, zoom +-15%, brightness/contrast.
**Cache (T2.0):** `build_image_cache.py` mengubah ukuran semua gambar ke 224x224 uint8 dan menyimpan ke `data/processed/cache_224/` (npy/jpg) agar epoch cepat. Augmentasi dilakukan pada tensor ter-cache.

**Stage 1 (HAM10000, 7 kelas):** MobileNetV2 (ImageNet, `include_top=False`) -> GlobalAveragePooling2D -> Dropout(0.3) -> Dense(7, softmax). Fase A: backbone beku, `Adam(1e-3)`, epoch sesuai profil. Fase B: unfreeze 30 layer terakhir, `Adam(1e-4)`, epoch sesuai profil. `class_weight='balanced'` (hitung dengan `sklearn.utils.class_weight`). EarlyStopping(val_loss, patience 3, restore_best). Simpan backbone (tanpa head) ke `outputs/checkpoints/mobilenetv2_ham10000_backbone.keras`.

**Stage 2 (PAD-UFES-20, 6 kelas):** muat backbone Stage 1 -> GlobalAveragePooling2D -> Dropout(0.35) -> Dense(6, softmax). Fase A (backbone beku, lr 1e-3, max 8 epoch) lalu Fase B (unfreeze 30 layer terakhir, lr 1e-4, max 20 epoch). `class_weight='balanced'`, EarlyStopping(val_loss, patience 5, restore_best). Ekspor `outputs/models/mobilenetv2.keras`.
**Baseline CNN Direct (P1):** `--direct-imagenet` (tanpa Stage 1), konfigurasi dan split sama.
**Urutan output probabilitas = `class_order` alfabetis** (ACK, BCC, MEL, NEV, SCC, SEK). Tambahkan assertion `list(classes) == CLASS_ORDER`.

## 4. LightGBM & Baselines (Kecerdasan Buatan)
- Fitur: 9 (DATA_SPEC bagian 4). EDA & cleaning (`eda_cleaning.py`): audit tipe, duplikat, outlier age, missing (~35%), distribusi 6 kelas -> `outputs/figures/eda_*.png` + `outputs/logs/cleaning_log.md`.
- `ColumnTransformer`: `age` -> `SimpleImputer(median)`; kategorikal/gejala -> `SimpleImputer(strategy='constant', fill_value='UNK')` + `OneHotEncoder(handle_unknown='ignore')`. Ekspor `tabular_encoder.joblib` (fit di train saja).
- Model utama: `LGBMClassifier(objective='multiclass', num_class=6, class_weight='balanced', n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=10, subsample=0.8, colsample_bytree=0.8, random_state=42)`; early stopping pada val (callback). Ekspor `lgbm_model.joblib`.
- Pembanding (preprocessing & split sama): RandomForest(300, balanced), SVC(probability=True, balanced), KNN(k=7), GaussianNB/CategoricalNB (pilih yang kompatibel dengan one-hot; catat). Tabel perbandingan -> `outputs/tables/metrics_tabular_comparison.csv/.md`.
- Urutan `predict_proba` harus mengikuti `class_order`: gunakan `LabelEncoder` dengan `classes_` = `CLASS_ORDER` dan assert.

## 5. Late Fusion (`evaluate_fusion.py`)
- Grid `w_cnn` dari 0.50 sampai 0.80 langkah 0.05, `w_lgbm = 1 - w_cnn`, pada **val**. Skor seleksi: `0.5*MacroF1 + 0.5*mean(Recall MEL, BCC, SCC)`; seri -> pilih Recall kanker lebih tinggi. Simpan `fusion_config.json`.
- Pasangan CNN-LGBM harus untuk **gambar yang sama** (satu baris metadata per `img_id`).
- Evaluasi final **sekali** di test. Output: CM 300 DPI (`cm_cnn_ham10000`, `cm_cnn_pad_ufes`, `cm_lgbm_pad_ufes`, `cm_fusion_pad_ufes`), kurva training Stage 1/2, tabel Accuracy/Precision/Recall/F1 per kelas + Macro F1 + Balanced Accuracy + (P2) ROC-AUC OvR, **kolom jumlah sampel per kelas**.
- Tabel pembanding akhir: CNN Direct (P1) vs CNN Two-Stage vs LightGBM vs Fusion.
- Keterbatasan statistik: tulis jumlah sampel kelas kecil; (P2) bootstrap CI.

## 6. Paritas Train/Serve (G-10)
- Backend memakai fungsi preprocessing yang identik (PIL RGB -> resize 224 bilinear -> `preprocess_input`). Catat metode resize yang dipakai training (mis. `tf.image.resize` bilinear vs PIL); **samakan satu metode** di kedua sisi.
- Simpan 3 gambar uji + probabilitas CNN referensi dari training (`ai_pipeline/outputs/parity/`), dan tes backend memastikan selisih probabilitas < 1e-3.
- Tes serupa untuk LightGBM: 3 baris input form -> probabilitas referensi.

## 7. Profil Training (waktu 1 minggu)
**Wajib dijalankan dulu:** `scripts/benchmark_speed.py` (50 langkah, cetak detik/langkah dan estimasi detik/epoch). Pilih profil:
| Profil | Kondisi | Stage 1 | Stage 2 |
|---|---|---|---|
| **GPU** | GPU tersedia | A: 5 ep, B: 10 ep, data penuh | A: 8, B: 20 |
| **CPU-Fast** | estimasi > 10 menit/epoch | cap per kelas maks 1500 gambar (nv diturunkan), A: 3 ep, B: 4 ep, batch 32 | A: 6, B: 10 |
| **CPU-Minimal** | estimasi > 25 menit/epoch | cap 800/kelas, A: 2, B: 3 | A: 5, B: 6 |
Jalankan Stage 1 di latar belakang (malam hari). Simpan checkpoint tiap epoch agar bisa dipakai bila waktu habis. Fallback ladder: `SPRINT_PLAN.md` bagian 5.

## 8. Artefak Final ke `backend_api/artifacts/` (`export_to_backend.py`)
`mobilenetv2.keras`, `lgbm_model.joblib`, `tabular_encoder.joblib`, `feature_schema.json`, `fusion_config.json`, `diseases_catalog.json` (turunan `fixtures/diseases_seed.json`). Skrip memverifikasi urutan kelas di semua artefak dan mencetak checksum + versi library (`pip freeze` ringkas ke `artifacts/VERSIONS.txt`).
