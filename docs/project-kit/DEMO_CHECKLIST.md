# DEMO_CHECKLIST - Pra-Demo, Sidang, Video

## 1. H-1 & H-0: Lingkungan
- [ ] Laptop server + HP satu Wi-Fi/hotspot; IP laptop terbaru sudah di-build ke APK (`--dart-define`).
- [ ] `uvicorn app.main:app --host 0.0.0.0 --port 8000` aktif; `GET /api/v1/health` -> `mode: real`, `cnn: true`, `lgbm: true`.
- [ ] Firewall mengizinkan port 8000; health bisa dibuka dari browser HP.
- [ ] APK release terpasang, izin kamera diberikan, baterai & mode jangan ganggu aktif.
- [ ] Siapkan 3 foto uji dari **test split** PAD-UFES-20 (1 kanker, 1 ACK, 1 NEV/SEK) di galeri HP, plus 1 foto non-kulit untuk uji error 400.
- [ ] Cadangan: server mock (`USE_MOCK_MODELS=true`) siap bila model gagal; sebutkan secara transparan bila dipakai.
- [ ] Video cadangan hasil rekaman demo tersimpan lokal.

## 2. Skenario Demo Mobile (PM2) - urutan
- [ ] Onboarding & profil (auto-fill usia/gender).
- [ ] Pindai: kamera + focus guide + flash, lalu galeri.
- [ ] Validasi: tekan Analisis tanpa lokasi -> pesan muncul.
- [ ] Analisis lengkap -> loading -> hasil <= 5 s (badge, CNN vs LGBM, Top-3, saran, disclaimer).
- [ ] Tambah catatan -> **Mode Pesawat** -> Riwayat, Detail, Linimasa, Hapus tetap berfungsi.
- [ ] Error recovery: server mati -> dialog ramah (foto & isian tetap) -> nyalakan -> Coba Lagi sukses.

## 3. Bukti Teknis KB & Viskom
- [ ] Struktur `ai_pipeline/` di VS Code/Antigravity (bukti non-Colab); `scripts/prepare_splits.py` mencetak irisan 0.
- [ ] Swagger `/docs`; folder server bersih (stateless).
- [ ] Grafik: EDA & missing ~35% + drop `biopsed`; tabel LightGBM vs RF vs SVM vs KNN vs NB; kurva training Stage 1 & 2; CNN Direct vs Two-Stage vs LightGBM vs Fusion; Confusion Matrix 300 DPI + tabel Accuracy/Precision/Recall (MEL, BCC, SCC)/Macro F1 **beserta jumlah sampel per kelas**.
- [ ] Slide "Keterbatasan": domain gap, MEL sedikit, bias populasi, bukan diagnosis.

## 4. Pertanyaan Sidang yang Perlu Disiapkan
Mengapa `biopsed` dibuang? Mengapa group split per pasien? Mengapa late fusion dan bagaimana bobot dipilih? Mengapa two-stage? Mengapa backend stateless? Bagaimana menangani kelas MEL yang sedikit? Apa risiko false negative? Mengapa bukan diagnosis?

## 5. Video Demo
Durasi 3-5 menit: konteks (20 d) -> demo alur (2 m) -> offline & error (1 m) -> hasil AI + keterbatasan (1 m). Rekam layar HP + suara; cek audio sebelum final.
