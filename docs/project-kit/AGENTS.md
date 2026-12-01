# AGENTS.md - Aturan Utama Agent AI (DermaScan AI)

Baca dokumen ini **pertama** sebelum menulis, mengubah, atau menghapus apa pun di repo. Waktu proyek terbatas (7 hari): bekerja **tepat sesuai tiket**, jangan memperluas lingkup.

## 1. Ringkasan Arsitektur Terkunci
- **Monorepo 3 modul:** `ai_pipeline/` (Python lokal, latih model), `backend_api/` (FastAPI stateless), `mobile_app/` (Flutter + Clean Architecture + flutter_bloc + sqflite).
- **6 kelas kanonis (urutan alfabetis, identik di SELURUH sistem):** `ACK, BCC, MEL, NEV, SCC, SEK`.
- **CNN:** MobileNetV2 two-stage (HAM10000 7 kelas -> fine-tune PAD-UFES-20 6 kelas) -> `mobilenetv2.keras`.
- **Tabular:** LightGBM pada 9 fitur form + 4 pembanding (RF, SVM, KNN, Naive Bayes) -> `lgbm_model.joblib` + `tabular_encoder.joblib`.
- **Late Fusion** di FastAPI: `P = w_cnn*P_cnn + w_lgbm*P_lgbm`, hasil: prediksi utama + Top-3 + disclaimer.
- **Lokal-first:** riwayat di SQLite 5 tabel 3NF; foto di direktori privat aplikasi.

## 2. Urutan Baca (hemat konteks)
1. `AGENTS.md` (ini) -> 2. tiket terkait di `TASKS.md` -> 3. hanya spesifikasi yang relevan (peta di bawah) -> 4. `skills/<nama>/SKILL.md` yang disebut tiket -> 5. `fixtures/` bila menyentuh kontrak/mocking.

| Topik | Dokumen |
|---|---|
| Produk, FR/NFR, MVP | `PRD.md` |
| Arsitektur Flutter, UI, Android | `DESIGN.md` |
| SQLite | `DATABASE.md` |
| REST API, error, mock | `API.md` + `fixtures/` |
| Dataset, kolom, mapping kelas | `DATA_SPEC.md` |
| Pipeline AI, artefak | `ML_SPEC.md` |
| Keputusan terkunci | `DECISIONS.md` |
| Cara menguji | `TESTING.md` |
| Setup lingkungan | `SETUP.md` |

## 3. Aturan Keras (Guardrails)
- **G-01 NON-COLAB:** dilarang `google.colab`, `!pip`, `%matplotlib`, `/content/drive`. Semua kode `ai_pipeline/` berupa skrip `.py` lokal, `pathlib.Path`, konfigurasi `.yaml`, seed 42.
- **G-02 ANTI LEAKAGE:** split HAM10000 per `lesion_id`; split PAD-UFES-20 per `patient_id`, **satu file** `pad_ufes_splits.csv` dipakai CNN Stage 2, LightGBM, dan Fusion. Kolom terlarang LightGBM: lihat `DATA_SPEC.md` bagian 4 (termasuk `biopsed`).
- **G-03 STATELESS BACKEND:** dilarang menulis foto pengguna ke disk server. Baca `await image.read()` -> `io.BytesIO`. Dilarang logging isi/byte gambar.
- **G-04 CLEAN ARCHITECTURE:** `domain/` dan `presentation/` dilarang mengimpor `dio`/`sqflite`. Alur: UI -> BLoC/Cubit -> UseCase -> Repository -> DataSource.
- **G-05 SQLITE INTEGRITY:** `PRAGMA foreign_keys = ON` di `onConfigure`; simpan skrining via satu `db.transaction` ke 3 tabel; bersihkan file foto bila transaksi gagal.
- **G-06 ETIKA MEDIS:** setiap respons API dan layar hasil/detail wajib memuat disclaimer "skrining awal berbasis AI, bukan diagnosis dokter". Dilarang kata "pasti", "terdiagnosis", "positif kanker" di UI.
- **G-07 BAHASA:** kode/DB/JSON/commit Bahasa Inggris (snake_case Python/SQL/JSON, camelCase Dart); teks UI, pesan error pengguna, dan dokumen akademik Bahasa Indonesia.
- **G-08 CONTRACT-FIRST:** `API.md` dan `fixtures/` adalah kontrak. Dilarang mengubah nama field/enum/kode status tanpa persetujuan eksplisit user, lalu perbarui semua sisi (backend, Flutter, fixtures, test) dalam satu perubahan.
- **G-09 DILARANG MENGARANG ANGKA:** metrik di laporan/slide/README hanya dari file di `ai_pipeline/outputs/`. Bila belum ada, tulis `TBD`.
- **G-10 PARITAS TRAIN/SERVE:** preprocessing gambar & fitur di backend harus identik dengan saat training (lihat `ML_SPEC.md` bagian 6) dan diuji dengan tes paritas.
- **G-11 TANPA RAHASIA/DATA BESAR DI GIT:** dataset mentah, `.venv`, `outputs/checkpoints`, `*.keras` besar tidak di-commit kecuali artefak final di `backend_api/artifacts/` (ukuran kecil/Git LFS bila perlu). Lihat `.gitignore` di `SETUP.md`.
- **G-12 LINGKUP MINIMAL:** jangan menambah fitur, dependensi besar, atau refactor di luar tiket. Ide tambahan -> catat di `TASKS.md` bagian "Backlog", jangan dikerjakan.

## 4. SOP Eksekusi Setiap Sesi
1. Identifikasi ID tiket + prioritas di `TASKS.md`; periksa dependensi sudah `[x]`.
2. Baca spesifikasi & skill relevan. Jangan mengubah `DECISIONS.md`/`API.md` tanpa persetujuan.
3. Implementasi kecil, modular, bertipe jelas, tanpa kode mati.
4. Jalankan **perintah verifikasi tiket** sampai lulus. Jangan klaim lulus tanpa menjalankannya.
5. Ubah `[ ]` -> `[x]` hanya bila **Definition of Done** (bagian 5) terpenuhi.
6. Lapor dengan **format laporan** (bagian 9).

## 5. Definition of Done (berlaku semua tiket)
- [ ] Perintah verifikasi tiket lulus (tempel ringkasan output).
- [ ] `flutter analyze` 0 error (Flutter) / `pytest` lulus (backend) / skrip berjalan tanpa error (ML).
- [ ] Tidak melanggar G-01..G-12.
- [ ] Ada/ diperbarui test untuk logika baru (lihat `TESTING.md`).
- [ ] Tidak ada TODO tanpa nomor tiket, tidak ada `print` debug tertinggal.
- [ ] `TASKS.md` diperbarui + commit sesuai konvensi.

## 6. Kepemilikan Folder & Kerja Paralel
| Anggota | Folder utama |
|---|---|
| **Irwan Afandi (2305066)** | `mobile_app/lib/core/`, `features/*/data/`, `domain/`, `presentation/bloc|cubit/` |
| **Nurmala Rahmawati (2305077)** | `ai_pipeline/src/common|tabular|fusion/`, `train_lgbm.py`, `train_cnn_stage2.py`, `evaluate_fusion.py`, **`backend_api/` (v2: T3.2-T3.3)** |
| **Tiara Sifani (2305084)** | `ai_pipeline/src/cnn/`, `train_cnn_stage1.py`, `mobile_app/lib/features/*/presentation/pages|widgets/`, laporan |

Aturan paralel: (1) satu orang = satu branch per tiket; (2) jangan mengedit folder orang lain tanpa koordinasi, kecuali tiket integrasi (T4.6, T5.0); (3) perubahan kontrak diumumkan di grup sebelum merge. Tim boleh menyesuaikan pembagian (v2 hanya usulan penyeimbangan beban).

## 7. Git
- Branch: `feat/T4.3-screening-bloc`, `fix/T3.2-fusion-rounding`. `main` selalu bisa dijalankan.
- Commit (Conventional, Inggris): `feat(screening): add ScreeningBloc retry flow [T4.3]`.
- Merge kecil & sering (minimal harian). Sebelum merge: verifikasi tiket lulus + rebase dari `main`.
- Urutan integrasi: kontrak (`API.md`, `fixtures/`) -> backend mock -> Flutter -> artefak model asli.

## 8. Bila Terblokir
Berhenti, **jangan menebak**. Tulis di `TASKS.md` bagian "Blockers" (tiket, gejala, yang sudah dicoba), gunakan fallback di `SPRINT_PLAN.md` bagian 5 atau mode mock, lalu lanjut ke tiket lain yang tidak bergantung. Jika butuh keputusan desain, ajukan 2 opsi + rekomendasi, tunggu user.

## 9. Format Laporan Akhir Sesi
```
Tiket: T?.?  | Status: selesai/sebagian/terblokir
File diubah: (daftar path)
Verifikasi: (perintah + ringkasan hasil)
Catatan/asumsi: (jika ada)
Sisa pekerjaan / blocker: (jika ada)
```

## 10. Anti-Pattern (jangan lakukan)
- Mengubah urutan kelas atau menulis kode kelas dengan huruf kecil di kontrak (selalu `ACK` dst.).
- Memakai `fit` pada imputer/encoder/scaler dengan data val/test.
- Menyimpan skor 0-1 di DB/JSON API (kontrak memakai **persen 0-100**, 2 desimal).
- Membuat state di UI untuk data yang seharusnya di BLoC/Cubit.
- Menghapus draf foto/gejala saat error jaringan.
- Menulis laporan dengan metrik "perkiraan".
