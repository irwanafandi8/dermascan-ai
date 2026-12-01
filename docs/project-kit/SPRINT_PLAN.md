# SPRINT_PLAN - 7 Hari

Hari 0 (sebelum mulai): unduh kedua dataset (~4 GB lebih), pasang Python/Flutter (`SETUP.md`), cek GPU, siapkan repo & branch.

## 1. Jalur Kritis
`T1.3 splits -> T2.0 cache/benchmark -> T2.3 Stage 1 (jalan lama) -> T2.4 Stage 2 -> T2.5 fusion+export -> T3.2 real -> T4.6 integrasi -> T5.1 uji HP`.
Semua pekerjaan Flutter dan backend lain berjalan paralel terhadap **mock** (T3.1) sehingga tidak menunggu model. Training adalah risiko waktu terbesar: **mulai Stage 1 secepat mungkin (maks akhir D2)**.

## 2. Rencana Harian
| Hari | Irwan (IA) | Nurmala (NR) | Tiara (TS) | Checkpoint akhir hari |
|---|---|---|---|---|
| **D1** | T1.2, mulai T4.1 | T1.1, T1.4, T1.3, **T3.1 (mock)** | siapkan dataset loader HAM, T2.0 (cache + benchmark) | Splits lolos; mock API hidup; kontrak beku (I-1); keputusan profil training |
| **D2** | T4.1, T4.2 (logika) | T2.1, T2.2 | **T2.3 Stage 1 dijalankan (latar belakang)**; UI tema + shell | LightGBM selesai; Stage 1 berjalan; DB lolos tes |
| **D3** | T4.3 | Stage 2 (T2.4) begitu backbone siap; T3.2 versi mock-kompatibel | T4.4 (Beranda, Pindai, Form); mulai BAB I-III laporan | Stage 1 selesai; alur skrining ke server mock berjalan |
| **D4** | T4.5 (Cubit) | T2.4 selesai, **T2.5 fusion + export (I-2)** | T4.4 selesai (Loading, Hasil), UI Riwayat | 6 artefak di `backend_api/artifacts/` |
| **D5** | T4.6, T5.0 | T3.2 real, T3.3 | T4.6 UI fix, mulai T5.1 | Aplikasi + server asli jalan di HP fisik (I-3) |
| **D6** | APK release, perbaikan bug | metrik final, grafik, BAB hasil KB/Viskom | laporan PM2/KB/Viskom, T5.1 tabel Black-Box | APK stabil; laporan draf lengkap |
| **D7** | **Buffer & polish**, video demo | video demo, final check | finalisasi laporan, DEMO_CHECKLIST | Submit |
Aturan: **tidak ada fitur baru setelah D5**; D6-D7 hanya perbaikan bug, laporan, demo.

## 3. Sinkronisasi Harian (15 menit)
Format: (1) selesai kemarin, (2) target hari ini, (3) blocker. Perbarui `TASKS.md` dan merge ke `main` sebelum berhenti. Agent selalu dijalankan di branch tiket.

## 4. Cut-Line (bila waktu mepet, potong dari bawah)
1. P2 semuanya (ROC-AUC, CI, animasi, dark mode).
2. Linimasa lesi tampilan lengkap (sisakan filter per kelompok sederhana).
3. Edit catatan di Detail (sisakan catatan di Hasil).
4. 4 model pembanding tabular (sisakan LightGBM + Naive Bayes untuk kebutuhan KB).
5. CNN Direct baseline (catat sebagai keterbatasan).
**Tidak boleh dipotong:** anti-leakage, drop biopsed, disclaimer, offline riwayat, error recovery, Confusion Matrix + Recall kanker, model asli terintegrasi.

## 5. Fallback Ladder Training (bila Stage 1 tak selesai tepat waktu)
1. Pakai checkpoint epoch terbaik yang ada (Stage 1 parsial) lanjut ke Stage 2.
2. Turunkan profil ke CPU-Minimal dan jalankan ulang Stage 1 singkat (cap 800/kelas).
3. Lewati Stage 1; jalankan hanya CNN Direct sebagai model utama. **Wajib dicatat** sebagai penyimpangan dari ADR-01 di `DECISIONS.md` dan laporan, dengan persetujuan tim.
4. Jika Stage 2 gagal total: backend memakai model Direct/terbaik yang ada; **jangan pernah menyerahkan mock sebagai model asli**.
Fallback integrasi: bila artefak asli belum siap saat D5, demo memakai mode mock **dengan transparan** (`health.mode`) dan metrik hanya dari hasil nyata.

## 6. Titik Integrasi
| Kode | Saat | Syarat |
|---|---|---|
| I-1 | akhir D1 | Mock API sesuai fixtures, Flutter bisa memanggil dari emulator |
| I-2 | akhir D4 | `export_to_backend.py` lulus verifikasi urutan kelas + tes paritas |
| I-3 | akhir D5 | Aplikasi di HP fisik <-> server asli end-to-end |

## 7. Pembagian Sesi Agent
Satu sesi Antigravity = satu prompt = 1-3 tiket kecil. Gunakan **Prompt 0** di awal sesi baru. Jangan menjalankan dua agent pada folder yang sama secara bersamaan.
