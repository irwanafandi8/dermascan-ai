# SETUP - Lingkungan & Perintah

> Versi di bawah adalah **rekomendasi yang perlu diverifikasi** saat instalasi (saya tidak dapat menguji di mesin Anda). Setelah berhasil, jalankan `pip freeze` dan kunci versi pada `requirements-*.txt` yang sama untuk training & backend (R6).

## 1. Prasyarat
Python 3.10 atau 3.11 (hindari 3.12+ bila ada konflik TensorFlow), Git, Flutter stable terbaru (Dart 3.x), Android Studio/SDK + 1 HP Android (USB debugging), VS Code/Antigravity. Internet diperlukan sekali untuk bobot ImageNet MobileNetV2 dan paket.

## 2. Python
```
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install --upgrade pip
pip install -r ai_pipeline/requirements-train.txt
pip install -r backend_api/requirements-api.txt
```
`requirements-train.txt` (rekomendasi): `tensorflow` (2.15-2.17, satu versi saja), `numpy<2` bila perlu, `pandas`, `scikit-learn`, `lightgbm`, `joblib`, `matplotlib`, `seaborn`, `pillow`, `opencv-python`, `pyyaml`, `tqdm`.
`requirements-api.txt` (rekomendasi): `fastapi`, `uvicorn[standard]`, `python-multipart`, `pydantic>=2`, `pillow`, `numpy`, `joblib`, `lightgbm`, `scikit-learn` (**sama dengan training**), `tensorflow` (**sama dengan training**), `pytest`, `httpx`.
Windows native tidak mendukung GPU TensorFlow terbaru; gunakan CPU atau WSL2 bila ingin GPU.

## 3. Menjalankan
```
# Data & split
python ai_pipeline/scripts/validate_datasets.py
python ai_pipeline/scripts/prepare_splits.py
# Backend (mock dulu)
cd backend_api
USE_MOCK_MODELS=true uvicorn app.main:app --host 0.0.0.0 --port 8000     # Windows PowerShell: $env:USE_MOCK_MODELS="true"; uvicorn ...
pytest -v
# Flutter
cd mobile_app && flutter pub get && flutter analyze && flutter test
flutter run                                                    # emulator
flutter run --dart-define=API_BASE_URL=http://192.168.x.x:8000 # HP fisik
flutter build apk --release --dart-define=API_BASE_URL=http://192.168.x.x:8000
```

## 4. Jaringan (HP fisik)
Laptop dan HP satu Wi-Fi/hotspot; cek IP laptop (`ipconfig`/`ifconfig`); izinkan port 8000 di firewall; uji dari browser HP: `http://<IP>:8000/api/v1/health`. APK release berisi IP yang di-`dart-define` saat build, jadi build ulang jika IP berubah.

## 5. `.gitignore` (inti)
```
.venv/
__pycache__/
ai_pipeline/data/raw/
ai_pipeline/data/processed/cache_224/
ai_pipeline/outputs/checkpoints/
*.npy
mobile_app/build/
.dart_tool/
.env
```
Artefak final kecil di `backend_api/artifacts/` boleh di-commit (atau bagikan via Drive bila besar).

## 6. Smoke Test Lingkungan (Hari 1)
`python -c "import tensorflow as tf, lightgbm, sklearn; print(tf.__version__, tf.config.list_physical_devices('GPU'))"`; `flutter doctor`; `curl health`.
