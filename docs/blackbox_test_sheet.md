# Lembar Uji Black-Box Perangkat Fisik — DermaScan AI (T5.1)

> **Catatan Penting (G-09):** Kolom **Hasil Aktual** dan **Status** sengaja dibiarkan kosong untuk diisi langsung oleh tim saat pengujian pada perangkat Android fisik (`T4.6` / `T5.1`). Jangan mengisi angka atau status sebelum pengujian nyata dilakukan.

## 1. Informasi Sesi Pengujian
| Field | Isian |
|---|---|
| **Tanggal Uji** | |
| **Penguji** | |
| **Perangkat Android & Versi OS** | |
| **IP Laptop / Server FastAPI** | |
| **Mode Backend (`real` / `mock`)** | |
| **Versi APK** | `1.0.0+1` |

---

## 2. Tabel Kasus Uji Black-Box (`BB-01` – `BB-16`)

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

---

## 3. Panduan Uji Perangkat Fisik (T4.6 / T5.1)

1. **Jalankan Backend FastAPI Mode Real** (laptop & HP Android terhubung pada satu jaringan Wi-Fi/hotspot yang sama, port `8000` diizinkan di firewall):
   ```powershell
   cd backend_api
   $env:USE_MOCK_MODELS="false"
   ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
2. **Verifikasi Koneksi dari Browser HP:**
   Buka `http://<IP_LAPTOP>:8000/api/v1/health` di browser HP dan pastikan respons JSON menunjukkan `"status": "ok"`, `"mode": "real"`, `"models_loaded": {"cnn": true, "lgbm": true}`.
3. **Build APK Release dengan IP Laptop:**
   ```powershell
   cd mobile_app
   flutter build apk --release --dart-define=API_BASE_URL=http://<IP_LAPTOP>:8000
   ```
   *(Atau jalankan langsung via USB debugging: `flutter run --dart-define=API_BASE_URL=http://<IP_LAPTOP>:8000`)*.
4. **Acuan Pra-Demo & Sidang:** Ikuti daftar periksa lengkap pada `docs/project-kit/DEMO_CHECKLIST.md`.
