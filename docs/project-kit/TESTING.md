# TESTING - Strategi & Kasus Uji

## 1. Piramida Uji
| Level | Alat | Cakupan |
|---|---|---|
| ML sanity | skrip + assert | leakage, urutan kelas, paritas, bentuk artefak |
| Backend | `pytest` + `httpx`/`TestClient` | kontrak API, validasi, stateless, error format |
| Flutter unit/bloc | `flutter_test`, `bloc_test`, `mocktail`, `sqflite_common_ffi` | DB, repository, Bloc/Cubit, parsing JSON |
| Manual E2E | HP Android fisik | alur penuh, offline, error recovery, performa |

## 2. Backend (`backend_api/tests/test_api.py`)
| ID | Kasus | Harapan |
|---|---|---|
| B-01 | GET /health | 200, `classes` = urutan alfabetis, `fusion_weights` jumlah 1.0 |
| B-02 | GET /diseases | 200, 6 item, kode sesuai `class_order` |
| B-03 | analyze valid (JPEG) | 200; skema sesuai fixtures; Top-3 menurun; `final_confidence` = `fusion_prob[0]`; disclaimer ada |
| B-04 | analyze valid (PNG) | 200 |
| B-05 | file bukan gambar (teks berekstensi .jpg) | 400 `INVALID_IMAGE_FORMAT` |
| B-06 | gambar > 5 MB | 413 `IMAGE_TOO_LARGE` |
| B-07 | `age=130`, `gender=X`, `body_location=KNEE`, `is_itching=2` | 422 `VALIDATION_ERROR` berformat standar (bukan `detail`) |
| B-08 | field wajib hilang | 422 standar |
| B-09 | stateless | sebelum/sesudah request, tidak ada file baru di direktori kerja/tmp aplikasi (bandingkan listing) |
| B-10 | jumlah fusion | `sum(6 probabilitas) ~ 100` (toleransi 0.05) dengan tes unit `fusion_service` |
| B-11 | model belum siap, mock off | 503 `MODEL_NOT_READY` |
| B-12 | mock mode | tiga gambar berbeda menghasilkan tiga severity berbeda deterministik |
| B-13 | paritas CNN/LGBM (jika artefak ada) | selisih probabilitas vs referensi < 1e-3 |
| B-14 | waktu | median 10 request <= 5 s (tandai `slow`, hanya mode real) |

## 3. ML Sanity (dijalankan oleh skrip atau test di `ai_pipeline/tests/`)
- Irisan `lesion_id` HAM = 0; irisan `patient_id` PAD = 0; setiap kelas ada di val dan test.
- `LightGBM.feature_names`/kolom encoder tidak memuat kolom terlarang (`biopsed`, dll.).
- `CLASS_ORDER` identik di CNN, LightGBM, fusion_config, diseases_catalog, feature_schema.
- Imputer/encoder hanya `fit` pada train (periksa dengan menghitung median dari train).
- Fusion: `w_cnn + w_lgbm == 1` dan `w_cnn` dalam [0.50, 0.80].

## 4. Flutter
| ID | Kasus | Alat |
|---|---|---|
| F-01 | DB: PRAGMA FK aktif, insert user_id tak ada -> gagal | sqflite_common_ffi |
| F-02 | Seeder: 6 penyakit, idempoten (2x panggil tetap 6) | sqflite_common_ffi |
| F-03 | Simpan skrining atomik: 1 screenings + 1 symptoms + 3 predictions | sqflite_common_ffi |
| F-04 | Rollback saat gagal tengah transaksi, file foto salinan terhapus | mocktail |
| F-05 | Hapus riwayat: cascade 3 tabel + file terhapus | sqflite_common_ffi |
| F-06 | Parsing semua `fixtures/analyze_success_*.json` dan `error_responses.json` ke model Dart | flutter_test |
| F-07 | ScreeningBloc: draft -> loading -> success | bloc_test |
| F-08 | ScreeningBloc: failure mempertahankan draf; retry -> success | bloc_test |
| F-09 | Validasi form: tanpa foto/lokasi -> tidak bisa submit | bloc_test/widget test |
| F-10 | ProfileCubit: buat, ganti, auto-fill usia dari `birth_date` | bloc_test |
| F-11 | HistoryCubit: filter lesion_group_id urut ASC; edit catatan; hapus | bloc_test |
| F-12 | Widget disclaimer selalu ada di halaman Hasil dan Detail | widget test |
| F-13 | Lint layer: tidak ada import `dio`/`sqflite` di `domain/` & `presentation/` | `grep` (lihat skill `qa-sync-audit`) |

## 5. Tabel Black-Box (isi saat T5.1; salin ke laporan PM2)
| ID Uji | Fitur/NFR | Skenario | Langkah | Hasil Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|---|---|
| BB-01 | FR-01 | Onboarding profil | Instal baru -> isi profil | Profil tersimpan, masuk Beranda | | |
| BB-02 | FR-01 | Persistensi | Tutup paksa -> buka | Profil tetap ada | | |
| BB-03 | FR-02 | Kamera | Ambil foto -> Gunakan | Lanjut ke form; foto < 5 MB | | |
| BB-04 | FR-02 | Galeri | Pilih foto -> Gunakan | Sama | | |
| BB-05 | FR-02 | Izin ditolak | Tolak izin kamera | Pesan ramah + opsi galeri | | |
| BB-06 | FR-03 | Validasi | Kosongkan lokasi -> Analisis | Ditolak + pesan | | |
| BB-07 | FR-04/05 | Analisis sukses | Isi lengkap -> Analisis | Hasil <= 5 s dengan badge, skor, Top-3, saran, disclaimer | | |
| BB-08 | FR-05 | Catatan | Isi catatan -> simpan | Tersimpan di riwayat | | |
| BB-09 | FR-06/NFR-02 | Offline | Mode pesawat -> Riwayat/Detail/Linimasa | Semua berjalan | | |
| BB-10 | FR-06 | Hapus | Hapus riwayat | Hilang + file foto terhapus | | |
| BB-11 | FR-07 | Server mati | Matikan server -> Analisis | Dialog ramah; foto & isian tetap | | |
| BB-12 | FR-07 | Retry | Nyalakan server -> Coba Lagi | Berhasil | | |
| BB-13 | FR-03 | Lesi lama | Mode Pantau -> pilih grup | Muncul di linimasa grup | | |
| BB-14 | NFR-01 | Performa | 10 analisis | Median & p95 <= 5 s (catat) | | |
| BB-15 | NFR-03 | Privasi | Cek folder server & galeri HP | Tidak ada foto | | |
| BB-16 | NFR-06 | Usability | Stopwatch Beranda -> Hasil | <= 4 layar, < 60 s | | |

## 6. Perintah Verifikasi Gabungan
```
cd backend_api && pytest -v
cd mobile_app && flutter analyze && flutter test
python ai_pipeline/scripts/prepare_splits.py   # harus mencetak irisan = 0
```
