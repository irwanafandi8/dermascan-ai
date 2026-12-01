# DERMASCAN - Prompt Siap Copy-Paste (Antigravity)

Cara pakai: satu blok prompt per sesi. Awali **sesi baru** dengan Prompt 0. Jalankan sesuai hari di `SPRINT_PLAN.md`. Setiap prompt sudah memuat acuan, lingkup, dan verifikasi.

## Pembuka Standar (tempel di awal setiap sesi kerja)
```
Kamu bekerja di repo DermaScan AI. Patuhi docs/project-kit/AGENTS.md (guardrails G-01..G-12, Definition of Done).
Kerjakan HANYA tiket yang disebut. Jangan ubah DECISIONS.md/API.md/fixtures tanpa izin. Jangan mengarang angka metrik.
Bila terblokir: berhenti, catat di TASKS.md bagian Blockers, jangan menebak.
Akhiri dengan format laporan di AGENTS.md bagian 9.
```

## Prompt 0 - Inisialisasi Konteks (awal setiap sesi)
```
Baca docs/project-kit/AGENTS.md, DECISIONS.md, TASKS.md, dan SPRINT_PLAN.md.
Jangan menulis kode. Konfirmasi: (1) guardrails utama, (2) tiket berstatus [ ] yang prioritas P0 dan dependensinya sudah selesai, (3) tiket yang kamu rekomendasikan dikerjakan berikutnya untuk saya (sebutkan owner: <Irwan/Nurmala/Tiara>).
```

## HARI 1
### Prompt 1 - Scaffold Python + Backend + Config (T1.1) [Nurmala]
```
Kerjakan T1.1. Acuan: DESIGN.md bagian 1, ML_SPEC.md bagian 1, SETUP.md.
Buat struktur ai_pipeline/ dan backend_api/, requirements-train.txt, requirements-api.txt, YAML configs (cnn_ham10000, cnn_pad_ufes, lgbm_pad_ufes, fusion_config), .gitignore.
Verifikasi: pip install di .venv, pip check, import tensorflow/lightgbm/fastapi. Centang T1.1.
```
### Prompt 2 - Scaffold Flutter (T1.2) [Irwan]
```
Kerjakan T1.2. Acuan: DESIGN.md bagian 3, TASKS.md T1.2.
Inisialisasi mobile_app/, pubspec.yaml lengkap (termasuk dev: bloc_test, mocktail, sqflite_common_ffi), salin fixtures/diseases_seed.json ke assets/seed/, deklarasikan asset, set permission CAMERA+INTERNET dan usesCleartextTraffic di AndroidManifest, struktur lib/ sesuai DESIGN.md.
Verifikasi: flutter pub get && flutter analyze. Centang T1.2.
```
### Prompt 3 - Validasi Dataset + Split Anti-Leakage (T1.4, T1.3) [Nurmala]
```
Kerjakan T1.4 lalu T1.3. Acuan: DATA_SPEC.md, ML_SPEC.md bagian 2, skills/dataset-prepare-validate/SKILL.md.
Dataset ada di ai_pipeline/data/raw/ham10000 dan pad_ufes_20 (jangan commit). Buat validate_datasets.py, src/common/{seed,class_mapping,splits}.py, scripts/prepare_splits.py dengan assertion irisan grup 0 dan semua kelas ada di val/test.
Jalankan dan laporkan distribusi kelas aktual per split dan verifikasi nama kolom/nilai aktual metadata PAD (perbarui fixtures/feature_schema_example.json bila beda; laporkan perbedaannya, jangan diam-diam).
```
### Prompt 4 - Backend Skeleton + MOCK (T3.1) [Nurmala]
```
Kerjakan T3.1. Acuan: API.md (seluruh), fixtures/, skills/fastapi-fusion-endpoint/SKILL.md.
Bangun FastAPI dengan lifespan, config (USE_MOCK_MODELS), schemas Pydantic, GET /health, GET /diseases (dari fixtures/diseases_seed.json bila artefak belum ada), POST /analyze mode mock (validasi identik dengan mode real, pemilihan respons via sha256 mod 3), dan exception handler agar SEMUA error (400/413/422/500/503) berformat standar API.md bagian 3.
Verifikasi: jalankan uvicorn mode mock dan curl health + analyze (valid, 422, bukan gambar, >5MB). Jangan menulis gambar ke disk. Centang T3.1.
```
### Prompt 5 - Cache Gambar + Benchmark (T2.0) [Tiara]
```
Kerjakan T2.0. Acuan: ML_SPEC.md bagian 3 dan 7, DATA_SPEC.md.
Buat src/common/preprocess_image.py (satu fungsi preprocessing yang akan dipakai ulang oleh backend), scripts/build_image_cache.py (224x224 uint8 untuk HAM10000 dan PAD), scripts/benchmark_speed.py (50 langkah training MobileNetV2, cetak detik/langkah dan estimasi menit/epoch untuk Stage 1 dan Stage 2).
Hasilkan outputs/logs/training_profile.md berisi rekomendasi profil (GPU/CPU-Fast/CPU-Minimal) berdasarkan angka benchmark nyata.
```

## HARI 2
### Prompt 6 - EDA, Cleaning, LightGBM + Baseline (T2.1, T2.2) [Nurmala]
```
Kerjakan T2.1 dan T2.2. Acuan: DATA_SPEC.md bagian 4 dan 7, ML_SPEC.md bagian 4, DECISIONS.md ADR-03, skills/ml-train-evaluate-export/SKILL.md.
EDA/cleaning (grafik + cleaning_log.md), drop kolom terlarang, ColumnTransformer (fit hanya train), LightGBM + RF/SVM/KNN/NaiveBayes pada pad_ufes_splits.csv, ekspor lgbm_model.joblib, tabular_encoder.joblib, feature_schema.json, CM 300 DPI, metrics_tabular_comparison.csv/.md (sertakan kolom n per kelas), dan 3 baris referensi paritas.
Aturan: urutan predict_proba = CLASS_ORDER; assert. Jangan menulis angka metrik manual.
```
### Prompt 7 - CNN Stage 1 (T2.3) [Tiara]
```
Kerjakan T2.3. Acuan: ML_SPEC.md bagian 3 dan 7, outputs/logs/training_profile.md, skills/ml-train-evaluate-export/SKILL.md.
Implementasikan src/cnn/{dataset,model,train,evaluate}.py dan scripts/train_cnn_stage1.py memakai profil yang direkomendasikan benchmark, cache gambar, class_weight balanced, checkpoint tiap epoch, log ke outputs/logs. Skrip harus dapat dilanjutkan dari checkpoint (--resume).
Jalankan smoke test 1 epoch kecil dulu, lalu berikan perintah final untuk dijalankan di latar belakang. Jangan klaim selesai sebelum backbone .keras tersimpan.
```
### Prompt 8 - Core Flutter: Tema, DB, Seeder, DioClient (T4.1) [Irwan]
```
Kerjakan T4.1. Acuan: DESIGN.md bagian 2-4, DATABASE.md, skills/sqlite-local-3nf/SKILL.md, skills/flutter-clean-feature/SKILL.md.
Buat core/theme (Clinical Minimalist), AppDatabase (PRAGMA FK di onConfigure + DDL + indeks), DiseaseSeeder, LocalImageStorage, DioClient (timeout, mapping error), error/ (Exception & Failure), Result type, injection_container.dart.
Buat unit test F-01, F-02, F-03, F-05 (TESTING.md bagian 4) dengan sqflite_common_ffi. Verifikasi: flutter analyze && flutter test.
```
### Prompt 9 - Fitur Profil (T4.2) [Irwan: logika; Tiara: UI]
```
Kerjakan T4.2 (domain -> data -> ProfileCubit, lalu layar Onboarding dan Profile Switcher). Acuan: DESIGN.md bagian 2 dan 6, skills/flutter-clean-feature/SKILL.md.
Auto-fill usia dihitung dari birth_date. Tidak ada import sqflite/dio di domain/ atau presentation/. Test F-10. Verifikasi flutter analyze && flutter test.
```

## HARI 3
### Prompt 10 - Fitur Skrining: Domain, Data, ScreeningBloc (T4.3) [Irwan]
```
Kerjakan T4.3. Acuan: API.md, DATABASE.md bagian 6, DESIGN.md bagian 2-3, fixtures/, skills/flutter-clean-feature + sqlite-local-3nf.
Remote datasource Dio multipart (semua field sesuai API.md; kirim keenam gejala), parsing sukses & error (fixtures), local datasource dengan transaksi atomik 3 tabel + salin foto + cleanup saat gagal, UseCases, ScreeningBloc (events/states di DESIGN.md; ScreeningFailureState membawa draf; RetryScreeningEvent).
Test F-04, F-06, F-07, F-08, F-09. Verifikasi terhadap server mock (T3.1) dan flutter test.
```
### Prompt 11 - UI Layar Skrining (T4.4) [Tiara]
```
Kerjakan T4.4. Acuan: DESIGN.md bagian 4-6, API.md (bentuk data), skills/flutter-clean-feature.
Implementasikan shell BottomNav 3 tab + Beranda, Pindai (camera, focus guide, flash, galeri, pratinjau, kompresi flutter_image_compress, izin ditolak), Form Gejala (14 chip lokasi berlabel Indonesia dari fixtures/body_location_labels.json, 6 toggle, durasi opsional, mode Skrining Baru/Pantau Lesi Lama, UUID lesion_group_id), Loading + dialog error Coba Lagi, Hasil (badge teks+warna, bar CNN vs LGBM, Top-3, saran, banner disclaimer tetap, user_notes).
Gunakan hanya BlocBuilder/BlocListener dari ScreeningBloc. Test F-12. Verifikasi: flutter analyze dan jalankan alur penuh terhadap server mock.
```
### Prompt 12 - Draf Laporan Awal (BAB I-III) [Tiara, paralel selama training]
```
Gunakan skills/write-report-section/SKILL.md. Tulis draf BAB I (Latar Belakang, Rumusan, Batasan, Tujuan, Manfaat) dan BAB III (Metode: dataset, EDA, preprocessing, arsitektur) untuk [Visi Komputer / Kecerdasan Buatan / Pemrograman Mobile 2] dari docs/project-kit/. Metrik BELUM ada: tulis placeholder "TBD (isi dari outputs/)". Sertakan batasan dari PRD.md bagian 8. Bahasa akademik formal.
```

## HARI 4
### Prompt 13 - CNN Stage 2 + Direct (T2.4) [Nurmala]
```
Kerjakan T2.4. Acuan: ML_SPEC.md bagian 3 dan 5, DATA_SPEC.md bagian 6, skills/ml-train-evaluate-export.
Muat backbone Stage 1, head 6 kelas, fine-tune dengan split bersama, class_weight balanced, EarlyStopping. Tambah --direct-imagenet untuk baseline. Ekspor mobilenetv2.keras, CM 300 DPI, laporan per kelas dengan n per kelas, dan referensi paritas CNN (3 gambar uji + probabilitas) ke outputs/parity/. Assert urutan kelas.
```
### Prompt 14 - Fusion + Export (T2.5) [Nurmala]
```
Kerjakan T2.5. Acuan: ML_SPEC.md bagian 5 dan 8.
calibrate.py (grid w_cnn 0.50-0.80 step 0.05 pada val; skor 0.5*MacroF1+0.5*mean Recall MEL/BCC/SCC), evaluate_fusion.py (test sekali; CM + tabel pembanding CNN Direct vs Two-Stage vs LightGBM vs Fusion), export_to_backend.py (6 artefak + VERSIONS.txt + verifikasi urutan kelas di semua artefak).
```
### Prompt 15 - Riwayat, Detail, Linimasa (T4.5) [Irwan + Tiara]
```
Kerjakan T4.5. Acuan: DESIGN.md bagian 6 (layar 7), DATABASE.md bagian 5-6, skills/sqlite-local-3nf + flutter-clean-feature.
HistoryCubit 100% offline: daftar (JOIN), tab Semua/Kelompok Lesi, Detail lengkap (gejala, Top-3, disclaimer, edit catatan), timeline ASC per lesion_group_id, hapus dengan konfirmasi (cascade + hapus file). Test F-11. Uji manual mode pesawat dan laporkan.
```

## HARI 5
### Prompt 16 - Backend Real (T3.2, T3.3) [Nurmala]
```
Kerjakan T3.2 lalu T3.3. Acuan: API.md, ML_SPEC.md bagian 6, TESTING.md bagian 2, skills/fastapi-fusion-endpoint/SKILL.md.
Muat 6 artefak sekali saat startup (warm-up), preprocessing IDENTIK dengan ai_pipeline/src/common/preprocess_image.py, inferensi CNN dan LGBM paralel (asyncio.to_thread + gather), fusion sesuai fusion_config.json, tanpa tulis disk. Lengkapi tests/test_api.py (B-01..B-14), jalankan pytest -v. Ukur median waktu 10 request dan laporkan.
```
### Prompt 17 - Integrasi & Audit Sinkronisasi (T4.6, T5.0) [Irwan + semua]
```
Kerjakan T4.6 dan T5.0 memakai skills/qa-sync-audit/SKILL.md. Ganti server mock -> real di HP fisik, jalankan audit: 6 kode kelas, nama field multipart/JSON, format error, urutan kelas, layer lint (tanpa dio/sqflite di domain/presentation), pytest, flutter analyze/test. Keluarkan daftar ketidaksesuaian dan perbaiki yang kecil; laporkan yang butuh keputusan.
```

## HARI 6-7
### Prompt 18 - Uji Black-Box & Demo (T5.1)
```
Berdasarkan TESTING.md bagian 5 dan DEMO_CHECKLIST.md, siapkan lembar uji Black-Box (BB-01..BB-16) yang siap diisi tim, dan skrip kecil (opsional) untuk mengukur median/p95 waktu analyze dari 10 request. Jangan mengisi hasil aktual.
```
### Prompt 19 - Penulisan Bab Laporan (hasil)
```
Gunakan skills/write-report-section/SKILL.md. Tulis BAB IV Hasil dan Pembahasan untuk [mata kuliah] memakai HANYA angka dari ai_pipeline/outputs/tables dan figures. Sertakan n per kelas, keterbatasan MEL, domain gap, bias populasi, dan perbandingan Direct vs Two-Stage vs Fusion. Sitasi APA (Tschandl et al., 2018; Pacheco et al., 2020). Jangan mengarang angka; tulis TBD bila file belum ada.
```

## Prompt Darurat
**Debug terarah**
```
Tiket: T?.?. Gejala: <tempel error>. Hipotesis: <jika ada>. Reproduksi masalah dulu dengan perintah minimal, jelaskan akar penyebab, perbaiki dengan perubahan sekecil mungkin, tambahkan test regresi, jalankan verifikasi tiket. Jangan refactor di luar akar masalah.
```
**Review diff sebelum merge**
```
Tinjau perubahan di branch ini terhadap AGENTS.md (G-01..G-12), API.md, DECISIONS.md. Daftar pelanggaran per file:baris, risiko leakage/privasi/disclaimer, dan test yang kurang. Jangan memperbaiki; hanya laporan.
```
**Context reset (sesi terlalu panjang)**
```
Ringkas keadaan: tiket [x] terakhir, file yang berubah, blocker, dan langkah berikutnya, dalam < 15 baris. Lalu baca ulang AGENTS.md dan tiket aktif saja.
```
**Hemat waktu (D5+)**
```
Sisa waktu terbatas. Kerjakan hanya P0 tiket ini; tandai P1/P2 sebagai Backlog di TASKS.md tanpa mengerjakannya.
```
