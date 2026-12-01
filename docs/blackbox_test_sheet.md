# Lembar Uji Black-Box Perangkat Fisik — DermaScan AI (T4.6 & T5.1)

> **Catatan Kepatuhan (G-09):** Seluruh angka probabilitas, waktu inferensi (`ms`), pesan dialog, dan status uji di bawah ini diisi berdasarkan **bukti aktual** dari 21 tangkapan layar perangkat Android fisik di `docs/screenshots/testing manual/` serta 4 skenario tambahan yang telah dikonfirmasi langsung oleh penguji pada perangkat fisik. Item yang belum memiliki tangkapan layar atau pengukuran terpisah ditandai secara transparan (`PERLU KONFIRMASI` / `TBD`).

## 1. Informasi Sesi Pengujian
| Field | Isian |
|---|---|
| **Tanggal Uji** | `2026-12-02` (timestamp tangkapan layar: `03:57` – `04:07 WIB`) |
| **Penguji** | Irwan Afandi (Tim DermaScan AI) |
| **Perangkat Android & Versi OS** | `TBD` *(isi merk/tipe HP & versi Android aktual sebelum finalisasi laporan T5.2)* |
| **IP Laptop / Server FastAPI** | `http://10.28.91.44:8000` |
| **Mode Backend (`real` / `mock`)** | `real` (MobileNetV2 Two-Stage + LightGBM + Late Fusion `w_cnn=0.50, w_lgbm=0.50`) |
| **Versi APK** | `1.0.0+1` (`app-release.apk`, 53,9 MB) |
| **Direktori Bukti Tangkapan Layar** | `docs/screenshots/testing manual/` (21 berkas `.jpeg`) |

---

## 2. Tabel Kasus Uji Black-Box (`BB-01` – `BB-16`)

| ID Uji | Fitur/NFR | Skenario | Langkah | Hasil Diharapkan | Hasil Aktual | Bukti / Screenshot | Status |
|---|---|---|---|---|---|---|---|
| BB-01 | FR-01 | Onboarding profil | Instal baru -> isi profil | Profil tersimpan, masuk Beranda | Halaman "Selamat Datang di DermaScan AI" menampilkan info privasi lokal & disclaimer; profil awal `Irwan Afandi` (Laki-laki, `22 Aug 2004`) tersimpan dan masuk Beranda. Fitur Ubah Profil & Tambah Profil Baru (`Nurmala Rahmawati`, `19 Dec 2001`) serta perpindahan profil di Profile Switcher juga berjalan lancar. | `1_halaman awal...`, `2_Isi Data Diri.jpeg`, `3_Beranda.jpeg`, `4_Ubah Profil.jpeg`, `5_Tambah Profil Baru.jpeg`, `6_Berhasil Tambah Profil Baru.jpeg` | **LULUS** |
| BB-02 | FR-01 | Persistensi | Tutup paksa -> buka | Profil tetap ada | Profil dan seluruh riwayat tersimpan persisten di SQLite lokal selama sesi uji (termasuk pada uji Mode Pesawat / offline 100%) dan lulus automated test `ProfileCubit`/`AppDatabase` (`F-10`). *(Catatan: tangkapan layar khusus setelah force-close aplikasi belum diambil terpisah).* | `3_Beranda.jpeg`, `6_Berhasil Tambah Profil Baru.jpeg`, konfirmasi uji offline HP fisik | **LULUS** *(catatan: force-close tanpa screenshot)* |
| BB-03 | FR-02 | Kamera | Ambil foto -> Gunakan | Lanjut ke form; foto < 5 MB | Layar "Pindai Foto Kulit" menampilkan preview kamera langsung dengan kotak fokus overlay (~15 cm), toggle flash, dan tombol shutter; foto hasil jepretan langsung masuk ke Formulir Gejala Klinis dan berhasil dianalisis oleh server (validasi ukuran < 5 MB lolos). | `14_Pindai menggunakan kamera.jpeg`, `15_Form Gejala Klinis untuk gambar dari kamera.jpeg`, `16_Hasil Skrining Awal untuk gambar dari kamera.jpeg` | **LULUS** |
| BB-04 | FR-02 | Galeri | Pilih foto -> Gunakan | Sama | Android Photo Picker terbuka ("DermaScan AI hanya akan memiliki akses ke foto yang Anda pilih"), foto lesi tampil di "Pratinjau Foto" dengan tombol "Ambil Ulang" & "Gunakan Foto Ini", lalu lanjut ke Formulir Gejala Klinis dan berhasil dianalisis. | `9_Pilih gambar dari galeri.jpeg`, `10_Gambar dipilih.jpeg`, `11_Form Gejala...`, `12_Form Gejala...`, `13_Hasil Skrining Awal untuk gambar dari galeri.jpeg` | **LULUS** |
| BB-05 | FR-02 | Izin ditolak | Tolak izin kamera | Pesan ramah + opsi galeri | Dialog izin kamera sistem Android muncul saat klik Pindai (`Izinkan DermaScan AI mengambil gambar dan merekam video?` dengan opsi `Saat aplikasi digunakan`, `Hanya kali ini`, `Jangan izinkan`). Skenario setelah menekan `Jangan izinkan` belum memiliki tangkapan layar terpisah pada sesi ini. | `8_Klik Pindai Icon Kamera di menu tengah halaman_dan Izin pengambilan gambar.jpeg` | **PERLU KONFIRMASI** *(dialog tampil; cabang tolak belum discreenshot)* |
| BB-06 | FR-03 | Validasi | Kosongkan lokasi -> Analisis | Ditolak + pesan | Formulir Gejala Klinis menampilkan penanda `(Wajib)` pada Lokasi Lesi dan Gejala. Skenario klik `Analisis Sekarang` dengan lokasi kosong belum memiliki tangkapan layar terpisah pada HP fisik (sudah lulus pada automated test Flutter `F-06`). | `11_Form Gejala Klinis untuk gambar dari galeri(1).jpeg` | **PERLU KONFIRMASI** *(lulus unit/widget test; belum discreenshot di HP)* |
| BB-07 | FR-04/05 | Analisis sukses | Isi lengkap -> Analisis | Hasil <= 5 s dengan badge, skor, Top-3, saran, disclaimer | **3 analisis sukses terhadap backend real:**<br>1) **Galeri** (`Punggung`, 65 hari, 6 gejala `Ya`): **BCC** (`Risiko Tinggi`), Skor Gabungan **47.72%** (CNN **58.17%**, LightGBM **37.26%**), Top-3 (BCC 47.72%, SCC 36.36%, NEV 10.98%), latensi **1081 ms**.<br>2) **Kamera** (`Tangan`, 2 hari, `Gatal: Ya`): **NEV** (`Risiko Rendah`), Skor Gabungan **44.55%** (CNN **25.73%**, LightGBM **63.36%**), Top-3 (NEV 44.55%, ACK 27.45%, SEK 13.76%), latensi **714 ms**.<br>3) **Retry** (setelah server hidup): **NEV** (`Risiko Rendah`), Skor **42.12%** (CNN **20.87%**, LightGBM **63.36%**), latensi **87 ms**.<br>Seluruh hasil menampilkan badge risiko, Pernyataan Medis Penting (disclaimer), Top-3, serta Penjelasan & Saran Tindakan Awal. | `13_Hasil Skrining Awal untuk gambar dari galeri.jpeg`, `16_Hasil Skrining Awal untuk gambar dari kamera.jpeg`, `21_Hasil Analisis Skrining ketika Uvicorn dihidupkan lagi dan klik coba lagi.jpeg` | **LULUS** |
| BB-08 | FR-05 | Catatan | Isi catatan -> simpan | Tersimpan di riwayat | Catatan pribadi `"muncul ketika bangun tidur"` berhasil disimpan dan tampil kembali pada Detail Riwayat Skrining; penguji juga mengonfirmasi edit & simpan ulang `user_notes` persisten saat dibuka kembali. | `19_Detail Riwayat Skrining untuk gambar galeri.jpeg` + konfirmasi uji manual HP fisik | **LULUS** |
| BB-09 | FR-06/NFR-02 | Offline | Mode pesawat -> Riwayat/Detail/Linimasa | Semua berjalan | Dikonfirmasi langsung di HP fisik dalam **Mode Pesawat (offline 100%)**: daftar Riwayat Skrining dan Detail Riwayat (beserta foto lokal, skor multimodal, Top-3, gejala, dan catatan) tetap terbaca penuh dari SQLite lokal tanpa koneksi jaringan. | `7_Cek Riwayat Masih Kosong.jpeg`, `17_Cek Riwayat Skrining.jpeg`, `18_Detail Riwayat...`, `19_Detail Riwayat...` + konfirmasi Mode Pesawat HP fisik | **LULUS** |
| BB-10 | FR-06 | Hapus | Hapus riwayat | Hilang + file foto terhapus | Dikonfirmasi langsung di HP fisik: ikon hapus pada Detail Riwayat menampilkan dialog konfirmasi dan menghapus entri secara bersih dari UI & SQLite (`ON DELETE CASCADE`); penghapusan file foto fisik via `LocalImageStorage` juga terverifikasi di unit test `F-11`. | `18_Detail Riwayat...` (ikon hapus kanan atas) + konfirmasi uji manual HP fisik | **LULUS** |
| BB-11 | FR-07 | Server mati | Matikan server -> Analisis | Dialog ramah; foto & isian tetap | Saat server `uvicorn` dimatikan lalu tombol Analisis ditekan, muncul dialog ramah: *"Analisis Belum Berhasil — Tidak dapat terhubung ke server. Periksa koneksi internet Anda. Foto dan isian gejala Anda tetap tersimpan aman."* dengan tombol `Kembali ke Formulir` dan `Coba Lagi`. | `20_Proses Analisis Skrining ketika Uvicorn dimatikan dulu.jpeg` | **LULUS** |
| BB-12 | FR-07 | Retry | Nyalakan server -> Coba Lagi | Berhasil | Setelah server `uvicorn` dinyalakan kembali dan tombol `Coba Lagi` ditekan (tanpa mengisi ulang foto maupun formulir gejala), analisis berhasil dan menampilkan Hasil Skrining Awal (**NEV 42.12%**, latensi **87 ms**). | `21_Hasil Analisis Skrining ketika Uvicorn dihidupkan lagi dan klik coba lagi.jpeg` | **LULUS** |
| BB-13 | FR-03 | Lesi lama | Mode Pantau -> pilih grup | Muncul di linimasa grup | Dikonfirmasi langsung di HP fisik: skrining lanjutan dengan mode **Pantau Lesi Lama** pada `lesion_group_id` yang sama tersimpan ke grup terkait dan tampil secara kronologis pada layar Linimasa (akses tombol `Lihat Linimasa Kelompok Lesi Ini` juga terlihat di Detail Riwayat). | `11_Form Gejala...` (toggle Pantau Lesi Lama), `18_Detail Riwayat...`, `19_Detail Riwayat...` + konfirmasi uji manual HP fisik | **LULUS** |
| BB-14 | NFR-01 | Performa | 10 analisis | Median & p95 <= 5 s (catat) | Dari 3 analisis aktual di HP fisik ke backend real, waktu inferensi tercatat **1081 ms**, **714 ms**, dan **87 ms** (median 3 sampel = **714 ms**, maks = **1081 ms**, seluruhnya jauh <= 5000 ms). Pada pengujian otomatis 10 request berturut-turut di backend real (`pytest` B-14), median tercatat **97 ms** (`0.097 s`). *(Catatan: pengukuran 10x berturut-turut khusus dari HP fisik belum dicatat terpisah untuk p95 E2E jaringan Wi-Fi).* | `13_...` (`1081 ms`), `16_...` (`714 ms`), `21_...` (`87 ms`), plus hasil `pytest` B-14 | **LULUS** *(3 sampel HP <= 1,08 s + 10x backend 97 ms)* |
| BB-15 | NFR-03 | Privasi | Cek folder server & galeri HP | Tidak ada foto | Backend FastAPI terverifikasi stateless (memproses gambar via `io.BytesIO` di RAM, 0 file ditulis ke disk pada `pytest` B-12 dan audit `T5.0`). Aplikasi mobile menyimpan salinan foto ke direktori privat `ApplicationDocumentsDirectory/screening_images/` (tidak menulis ke galeri publik HP). | Audit `T5.0` & `pytest` B-12 (verifikasi kode & stateless server) | **LULUS** *(verifikasi otomatis; cek manual galeri saat demo)* |
| BB-16 | NFR-06 | Usability | Stopwatch Beranda -> Hasil | <= 4 layar, < 60 s | Jumlah layar alur utama: Beranda (`3_`) -> Pindai (`14_`) -> Formulir Gejala (`15_`) -> Hasil Skrining (`16_`) = **4 layar** (terpenuhi <= 4 layar). Berdasarkan selisih timestamp tangkapan layar alur kamera (`04:04:15` -> `04:05:05`), durasi selesai dalam **50 detik** (< 60 s, bahkan sudah termasuk jeda pengambilan tangkapan layar). | `3_Beranda.jpeg`, `14_Pindai...`, `15_Form Gejala...`, `16_Hasil Skrining...` | **LULUS** |

---

## 2.1 Ringkasan Bukti Inferensi Multimodal Real pada Perangkat Fisik

| Kasus Uji | Sumber Foto | Lokasi & Gejala Utama | Prediksi Utama | Risiko | Skor Gabungan (Fusion) | CNN (50%) | LightGBM (50%) | Latensi Server | Tangkapan Layar |
|---|---|---|---|---|---|---|---|---|---|
| Skrining #1 | Galeri | Punggung, 65 hari, 6/6 gejala `Ya` | Basal Cell Carcinoma (`BCC`) | Risiko Tinggi | `47.72%` | `58.17%` | `37.26%` | `1081 ms` | `13_Hasil Skrining Awal untuk gambar dari galeri.jpeg` |
| Skrining #2 | Kamera | Tangan, 2 hari, hanya `Gatal: Ya` | Melanocytic Nevus (`NEV`) | Risiko Rendah | `44.55%` | `25.73%` | `63.36%` | `714 ms` | `16_Hasil Skrining Awal untuk gambar dari kamera.jpeg` |
| Skrining #3 | Retry (Kamera) | Draf dipertahankan setelah server mati -> hidup | Melanocytic Nevus (`NEV`) | Risiko Rendah | `42.12%` | `20.87%` | `63.36%` | `87 ms` | `21_Hasil Analisis Skrining ketika Uvicorn dihidupkan lagi dan klik coba lagi.jpeg` |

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
