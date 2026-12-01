# TASKS - Tiket Implementasi (Sprint 7 Hari)

Legenda: **Prio** P0 wajib / P1 diharapkan / P2 bonus. **Owner**: IA=Irwan, NR=Nurmala, TS=Tiara. **Hari** = target selesai (D1..D7). Ubah `[ ]` -> `[x]` hanya bila Definition of Done (AGENTS.md bagian 5) terpenuhi.

## Fase 0-1: Fondasi (D1)
- [x] **T1.1 Scaffold ai_pipeline/ & backend_api/ + YAML** | NR | P0 | D1 | dep: -
  - Buat struktur `ML_SPEC.md` bagian 1, `requirements-train.txt`, `requirements-api.txt`, YAML config, `.gitignore`, `README` modul.
  - Verifikasi: `pip install -r` di `.venv` sukses, `pip check` bersih, `python -c "import tensorflow, lightgbm, fastapi"`.
- [x] **T1.2 Scaffold mobile_app/ + dependensi + seed + izin Android** | IA | P0 | D1 | dep: -
  - `pubspec.yaml`: flutter_bloc, equatable, dio, sqflite, path, path_provider, camera, image_picker, flutter_image_compress, get_it, intl, uuid; dev: bloc_test, mocktail, sqflite_common_ffi. Salin `fixtures/diseases_seed.json` ke `assets/seed/`. Manifest: CAMERA, INTERNET, `usesCleartextTraffic` (DESIGN.md bagian 3).
  - Verifikasi: `cd mobile_app && flutter pub get && flutter analyze`.
- [x] **T1.3 Seed, class mapping, anti-leakage splits** | NR | P0 | D1 | dep: T1.1, dataset terunduh
  - `src/common/{seed,class_mapping,splits}.py`, `scripts/prepare_splits.py` (ML_SPEC bagian 2; skill `dataset-prepare-validate`).
  - Verifikasi: skrip mencetak irisan `lesion_id`=0 dan `patient_id`=0, distribusi kelas per split, setiap kelas ada di val/test.
- [x] **T1.4 Validasi dataset** | NR | P0 | D1 | dep: dataset terunduh
  - `scripts/validate_datasets.py` sesuai `DATA_SPEC.md` bagian 8; perbarui `feature_schema_example.json` bila nilai kolom berbeda.
  - Verifikasi: `outputs/data_validation_report.md` terbentuk, semua cek PASS.
- [x] **T3.1 Kerangka FastAPI + health/diseases + MODE MOCK analyze** | NR | P0 | D1 | dep: T1.1
  - `app/main.py` (lifespan), `core/config.py`, `schemas/`, routers, exception handler format standar, **mock analyze** (API.md bagian 4). Ini membuka kerja paralel Flutter (ADR-08/10).
  - Verifikasi: `USE_MOCK_MODELS=true uvicorn app.main:app --host 0.0.0.0 --port 8000`; `curl` health & analyze sesuai fixtures. **Titik integrasi I-1: kontrak dibekukan setelah tiket ini.**

## Fase 2: Pemodelan AI (D1-D4)
- [x] **T2.0 Cache gambar + benchmark kecepatan** | TS | P0 | D1-D2 | dep: T1.3
  - `build_image_cache.py` (224x224), `benchmark_speed.py` (ML_SPEC bagian 7). Putuskan profil training dan catat di `outputs/logs/training_profile.md`.
- [x] **T2.1 EDA & cleaning PAD-UFES-20** | NR | P0 | D2 | dep: T1.4
  - `src/tabular/eda_cleaning.py`; grafik `eda_*.png`, `cleaning_log.md` (missing ~35%, outlier age, distribusi 6 kelas, drop kolom terlarang).
- [x] **T2.2 LightGBM + 4 baseline** | NR | P0 (LGBM), P1 (4 baseline) | D2 | dep: T1.3, T2.1
  - `train_lgbm.py`; artefak `lgbm_model.joblib`, `tabular_encoder.joblib`, `feature_schema.json`; `metrics_tabular_comparison.csv/.md`; CM 300 DPI.
  - Verifikasi: skrip sukses; tes paritas tabular (3 baris referensi) tersimpan.
- [x] **T2.3 CNN Stage 1 (HAM10000)** | TS | P0 | D2 mulai, selesai D3 pagi | dep: T2.0
  - `src/cnn/*`, `train_cnn_stage1.py`; jalankan di latar belakang; checkpoint tiap epoch.
  - Verifikasi: `mobilenetv2_ham10000_backbone.keras`, kurva training, CM HAM10000.
- [x] **T2.4 CNN Stage 2 (PAD-UFES-20) (+ Direct baseline P1)** | NR | P0 (Two-Stage), P1 (Direct) | D3-D4 | dep: T2.3
  - `train_cnn_stage2.py [--direct-imagenet]`; `outputs/models/mobilenetv2.keras`, CM 300 DPI, laporan per kelas, referensi paritas CNN.
- [x] **T2.5 Kalibrasi Fusion + export artefak** | NR | P0 | D4 | dep: T2.2, T2.4
  - `src/fusion/calibrate.py`, `evaluate_fusion.py`, `export_to_backend.py` -> 6 artefak di `backend_api/artifacts/` + `VERSIONS.txt`. **Titik integrasi I-2.**

## Fase 3: Backend (D3-D5)
- [x] **T3.2 Layanan inferensi in-memory + POST /analyze (real)** | NR | P0 | D3 (mock-compatible), D4-D5 (real) | dep: T3.1; model asli dari T2.5
  - `cnn_service`, `lgbm_service`, `fusion_service`; inferensi paralel (`asyncio.to_thread` + `gather`); validasi magic bytes + 5 MB; Top-3 + disclaimer; muat model **sekali** saat startup (warm-up 1 inferensi).
  - Verifikasi: Swagger `/docs` mengembalikan JSON mengikuti `API.md`; median waktu <= 5 s (10 percobaan).
- [x] **T3.3 Pytest** | NR | P0 | D5 | dep: T3.2
  - `tests/test_api.py` sesuai `TESTING.md` bagian 2. Verifikasi: `cd backend_api && pytest -v` 100% lulus (mode mock dan real bila artefak ada).

## Fase 4: Flutter (D1-D5)
- [x] **T4.1 Core: tema, DB 5 tabel, seeder, penyimpanan foto, DioClient, error, DI** | IA | P0 | D2 | dep: T1.2
  - Verifikasi: unit test DB & seeding 6 kelas, FK, cascade; `flutter analyze` bersih.
- [x] **T4.2 Profil + Onboarding + Profile Switcher** | IA (logika), TS (UI) | P0 | D2-D3 | dep: T4.1
  - Verifikasi: profil persisten setelah restart; test ProfileCubit.
- [x] **T4.3 Skrining: domain+data+ScreeningBloc** | IA | P0 | D3 | dep: T4.1, T3.1 (mock)
  - Dio multipart sesuai API.md; transaksi 3 tabel; retry tanpa hapus draf.
  - Verifikasi: bloc_test (draft -> loading -> success; failure -> retry -> success); tes parsing semua fixtures.
- [x] **T4.4 UI: shell BottomNav, Beranda, Pindai, Form Gejala, Loading, Hasil** | TS | P0 | D3-D4 | dep: T4.3 (kontrak state)
  - Verifikasi: alur penuh berjalan terhadap server mock; `flutter analyze` 0 error.
- [x] **T4.5 Riwayat, Detail, Linimasa, edit catatan, hapus** | IA (Cubit), TS (UI) | P0 (daftar/detail/hapus), P1 (linimasa, edit) | D4 | dep: T4.1
  - Verifikasi: uji manual mode pesawat; test HistoryCubit.
- [x] **T4.6 Integrasi dengan backend asli + tuning UX** | IA + TS | P0 | D5 | dep: T2.5, T3.2, T4.4
  - Ganti mock -> real, uji di HP fisik, perbaiki mismatch kontrak.

## Fase 5: Final (D5-D7)
- [x] **T5.0 Audit sinkronisasi kontrak** | semua | P0 | D5 | dep: T3.3, T4.6 (skill `qa-sync-audit`)
- [x] **T5.1 Uji perangkat fisik + Black-Box** | semua | P0 | D5-D6 | dep: T5.0
  - Isi tabel di `TESTING.md` bagian 5; semua FR/NFR lulus atau dicatat sebagai keterbatasan.
- [ ] **T5.2 APK release + laporan 3 matkul + video demo** | TS (laporan), IA (APK), semua (video) | P0 | D6-D7
  - `flutter build apk --release`; laporan memakai skill `write-report-section` (BAB I-III boleh ditulis paralel mulai D3).

## Blockers (isi saat terblokir)
| Tanggal | Tiket | Gejala | Sudah dicoba | Status |
|---|---|---|---|---|

## Backlog Ide (JANGAN dikerjakan sebelum P0 selesai)
- (kosong)
