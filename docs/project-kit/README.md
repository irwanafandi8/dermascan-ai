# DermaScan AI - Project Kit v2 (Sprint 1 Minggu)

Kit ini adalah **sumber kebenaran tunggal** untuk mengarahkan agent AI (Antigravity) membangun DermaScan AI. Versi 2 dirancang untuk **waktu pengerjaan 7 hari**: semua tiket punya prioritas (P0/P1/P2), pemilik, hari target, dan perintah verifikasi.

## Cara Pakai (3 Langkah)
1. Ekstrak ke root repo sehingga terbentuk `dermascan-ai/docs/project-kit/`.
2. Di Antigravity, jalankan **Prompt 0** dari `prompts/DERMASCAN_prompt_per_fitur.md`, lalu ikuti urutan prompt sesuai hari di `SPRINT_PLAN.md`.
3. Setiap sesi kerja: satu blok prompt, satu (atau beberapa) tiket, selesai bila **Definition of Done** di `AGENTS.md` terpenuhi dan tiket dicentang di `TASKS.md`.

## Isi Kit
| File | Fungsi | Kapan dibaca agent |
|---|---|---|
| `AGENTS.md` | Aturan keras, SOP, Definition of Done, git, kepemilikan | **Selalu, pertama** |
| `TASKS.md` | Tiket T0-T5 + prioritas + verifikasi + log blocker | Setiap sesi |
| `SPRINT_PLAN.md` | Rencana 7 hari, jalur kritis, cut-line, fallback | Perencanaan harian |
| `PRD.md` | Kebutuhan produk, FR/NFR, MVP, batasan | Fitur baru |
| `DESIGN.md` | Arsitektur, BLoC/Cubit, UI 7 layar, Android config | Kerja Flutter |
| `DATABASE.md` | DDL SQLite 3NF, query, transaksi | Kerja DB/History |
| `API.md` | Kontrak REST, validasi, error, perilaku mock | Backend & Flutter |
| `DATA_SPEC.md` | Dataset, kamus kolom, mapping kelas, cek validasi | Kerja data/ML |
| `ML_SPEC.md` | Pipeline CNN/LightGBM/Fusion, hyperparameter, artefak | Kerja ML |
| `DECISIONS.md` | ADR terkunci (01-08) dan usulan v2 (09-13) | Sebelum mengubah apa pun |
| `TESTING.md` | Strategi uji, kasus uji, tabel Black-Box | Verifikasi |
| `SETUP.md` | Versi tool, perintah setup, config Android/jaringan | Hari 1 |
| `RISKS.md` | Register risiko + mitigasi | Harian |
| `DEMO_CHECKLIST.md` | Checklist demo/sidang/video | Hari 6-7 |
| `fixtures/` | JSON kontrak: seed penyakit, contoh respons, skema fitur | Mock & test |
| `prompts/` | Prompt siap pakai per hari/fitur + prompt darurat | Antigravity |
| `skills/` | 7 SOP + potongan kode kritis | Sesuai tiket |

## Perubahan v1 -> v2
- **Ditambah:** `SPRINT_PLAN`, `DATA_SPEC`, `TESTING`, `SETUP`, `RISKS`, `fixtures/`, skill `dataset-prepare-validate` dan `qa-sync-audit`, ADR-09..13, tiket T0/T1.4/T2.0/T4.6/T5.0, prompt darurat.
- **Diperbaiki:** handler error 422 FastAPI harus berformat standar (default FastAPI berbeda); `usesCleartextTraffic` untuk HTTP lokal Android; paritas preprocessing train vs serve; `duration_days` hanya disimpan lokal (bukan fitur model); kompresi foto; strategi data kecil (MEL sangat sedikit di PAD-UFES-20); benchmark kecepatan training sebelum memilih profil.
- **Diubah (perlu review tim):** T3.2/T3.3 (backend inferensi) dialihkan ke Nurmala agar Irwan fokus Flutter. Lihat `AGENTS.md` bagian 6.

## Status Keputusan Terbuka (isi sebelum Hari 1)
- [ ] GPU tersedia? (menentukan profil training, lihat `ML_SPEC.md` bagian 7)
- [ ] Tim menyetujui ADR-09..13 di `DECISIONS.md`
- [ ] Dataset sudah terunduh dan lolos `T1.4`
