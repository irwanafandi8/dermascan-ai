# DermaScan AI - AI & Computer Vision Pipeline

Modul pelatihan lokal (non-Colab) untuk DermaScan AI:
- **Stage 1 CNN:** MobileNetV2 pada HAM10000 (7 kelas, split per `lesion_id`).
- **Stage 2 CNN:** Fine-tuning MobileNetV2 pada PAD-UFES-20 (6 kelas kanonis: `ACK, BCC, MEL, NEV, SCC, SEK`, split per `patient_id`).
- **Tabular:** LightGBM + 4 model pembanding pada 9 fitur klinis PAD-UFES-20 (kolom `biopsed` di-drop).
- **Late Fusion:** Kalibrasi bobot `w_cnn` & `w_lgbm` pada split validasi dan ekspor artefak ke `backend_api/artifacts/`.

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r ai_pipeline/requirements-train.txt
```

Acuan spesifikasi lengkap: `docs/project-kit/ML_SPEC.md` dan `docs/project-kit/DATA_SPEC.md`.
