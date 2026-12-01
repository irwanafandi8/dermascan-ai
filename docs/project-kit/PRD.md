# PRD - DermaScan AI

## 1. Visi
Aplikasi mobile Flutter untuk **skrining awal** penyakit kulit: foto (CNN MobileNetV2) + gejala klinis (LightGBM) digabung (Late Fusion) di FastAPI stateless, riwayat tersimpan lokal offline-first (SQLite 3NF). **Bukan alat diagnosis.**

## 2. Masalah & Pengguna
- **Masalah:** keterlambatan pemeriksaan kulit karena akses/biaya dokter; aplikasi berbasis foto saja rentan keliru oleh pencahayaan dan kemiripan visual.
- **Pengguna:** (1) masyarakat umum (skrining cepat & jelas sebelum ke dokter), (2) pasien pemantauan mandiri (lesion tracking).

## 3. Ruang Lingkup
- Platform: Android (.apk). 6 kelas: ACK, BCC, MEL, NEV, SCC, SEK.
- **Non-goals:** diagnosis resmi, resep, akun cloud, penyimpanan foto di server, chat dokter, iOS, multi-bahasa.

## 4. Prioritas MVP (sprint 7 hari)
| Prioritas | Arti | Isi |
|---|---|---|
| **P0** | Wajib ada saat demo | FR-01..FR-05, FR-06 (daftar+detail+hapus), FR-07, NFR-01/02/03/05, disclaimer, model asli terintegrasi, APK |
| **P1** | Sangat diharapkan | Linimasa lesi (lesion_group_id), edit catatan, 4 model pembanding, CNN Direct baseline, grafik 300 DPI lengkap, flash kamera |
| **P2** | Jika ada waktu | ROC-AUC, CI/bootstrap, animasi scan, k-fold grouped, dark mode |

## 5. Functional Requirements
| ID | Fitur | Acceptance Criteria | Prio |
|---|---|---|---|
| FR-01 | Profil lokal & onboarding (users: nama, gender L/P, tgl lahir) + seeding 6 diseases | Profil persisten setelah restart; usia & gender terisi otomatis di form; 6 penyakit tersedia sejak instalasi | P0 |
| FR-02 | Pindai foto (kamera + bingkai fokus + flash, galeri) + pratinjau | Bisa ambil ulang/konfirmasi; foto dikompres hingga < 5 MB (sisi terpanjang <= 1280 px, JPEG q85) | P0 |
| FR-03 | Formulir gejala: mode baru/pantau lesi lama, 14 lokasi tubuh, 6 gejala biner, durasi opsional | Validasi client-side memblokir kirim jika foto/lokasi/gejala wajib kosong, dengan pesan jelas | P0 |
| FR-04 | Analisis gabungan via dio multipart | Indikator loading; respons berisi utama, skor CNN/LGBM/final, Top-3 | P0 |
| FR-05 | Halaman hasil: badge risiko, skor CNN vs LGBM, Top-3, saran, catatan, disclaimer | Disclaimer selalu tampil; catatan tersimpan | P0 |
| FR-06 | Riwayat, detail, linimasa lesi, edit catatan, hapus (offline) | Berjalan di mode pesawat; hapus membersihkan 3 tabel + file foto | P0 (daftar/detail/hapus), P1 (linimasa/edit) |
| FR-07 | Pemulihan error jaringan + "Coba Lagi" | Foto & isian tidak hilang; retry sukses saat koneksi pulih | P0 |

## 6. Non-Functional Requirements
| ID | Kategori | Target |
|---|---|---|
| NFR-01 | Performa | Respons end-to-end analyze <= 5 s pada CPU standar, jaringan lokal (ukur 10 percobaan, laporkan median & p95) |
| NFR-02 | Offline-first | 100% profil/riwayat/detail/linimasa berjalan di mode pesawat |
| NFR-03 | Privasi | 0 foto ditulis ke disk server; foto lokal hanya di direktori privat app |
| NFR-04 | Maintainability | `flutter analyze` 0 error; `pytest` 100% lulus; 0 pelanggaran layer |
| NFR-05 | Validitas AI | Split anti-leakage, drop `biopsed`, laporan Confusion Matrix & Recall MEL/BCC/SCC, keterbatasan data dinyatakan |
| NFR-06 | Usability | <= 4 langkah layar dan < 60 s dari Beranda ke Hasil |

## 7. Triase Risiko (severity_level)
TINGGI (MEL, BCC, SCC) = konsultasi segera; SEDANG (ACK) = evaluasi + proteksi UV; RENDAH (SEK, NEV) = pantau berkala (ABCDE). Badge ditentukan oleh **penyakit utama** hasil fusion.

## 8. Asumsi & Batasan yang WAJIB Ditulis di Laporan
- Domain gap: HAM10000 (dermatoskopi) vs PAD-UFES-20 (foto smartphone).
- PAD-UFES-20 kecil dan tidak seimbang (MEL sekitar 52 gambar) sehingga metrik kelas MEL tidak stabil secara statistik.
- Data berasal dari pasien Brasil; performa pada kulit lebih gelap (pengguna Indonesia) belum divalidasi.
- Gejala PAD-UFES-20 berasal dari populasi klinik (kasus kanker terbukti biopsi), berpotensi bias.
- Hasil bukan diagnosis; tidak divalidasi klinis.
- `duration_days` disimpan lokal untuk catatan, **bukan** fitur model.

## 9. Alur Sistem
Lihat sequence diagram di `DESIGN.md` bagian 7.
