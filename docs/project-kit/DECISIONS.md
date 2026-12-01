# DECISIONS - Architecture Decision Records

Agent **dilarang** mengubah keputusan **Terkunci** tanpa instruksi eksplisit user. Keputusan bertanda **Baru v2** diusulkan untuk sprint 1 minggu dan perlu disetujui tim (lalu ubah status menjadi Terkunci).

| ID | Keputusan | Alasan & Konsekuensi | Status |
|---|---|---|---|
| ADR-01 | Two-Stage Transfer Learning (HAM10000 -> PAD-UFES-20), bukan penggabungan mentah | HAM10000 tanpa gejala klinis; PAD-UFES-20 punya gejala lengkap dan foto smartphone. Fusion valid pada pasien yang sama tanpa membuang kelas SCC | Terkunci |
| ADR-02 | Tidak memakai dataset Kaggle "HAM10000 Preprocessed" | Hindari duplikasi/leakage `lesion_id`; syarat praktikum EDA dari data mentah. (Mirror mentah PAD-UFES-20 diperbolehkan, sitasi sumber asli) | Terkunci |
| ADR-03 | Drop wajib kolom `biopsed` pada LightGBM | 100% kasus kanker biopsed=True -> target leakage; pengguna belum biopsi | Terkunci |
| ADR-04 | Python 100% lokal non-Colab (VS Code/Antigravity) | Reproducible, modular (.py + .yaml) | Terkunci |
| ADR-05 | FastAPI stateless (in-memory) | Privasi data medis; foto tak pernah ditulis ke disk | Terkunci |
| ADR-06 | SQLite 5 tabel 3NF (sqflite) | Bebas redundansi, multi-profil, lesion tracking, Top-3 | Terkunci |
| ADR-07 | BLoC untuk Screening, Cubit untuk History & Profile | Alur multi-event + retry vs CRUD sederhana | Terkunci |
| ADR-08 | Mock service paralel selama model dilatih | Flutter dan backend jalan paralel sesuai `API.md` | Terkunci |
| ADR-09 | **Sprint 7 hari: prioritas P0/P1/P2 dan cut-line** | Waktu terbatas; fitur P2 boleh dipangkas tanpa melanggar ADR lain. Detail di `SPRINT_PLAN.md` | Baru v2 |
| ADR-10 | **Contract-first dengan `fixtures/` sebagai sumber mock & tes** | Mengurangi integrasi tertunda; mock mengikuti `API.md` byte-per-byte | Baru v2 |
| ADR-11 | **Pelaporan statistik data kecil** (jumlah sampel per kelas, keterbatasan MEL; P2 grouped CV/bootstrap CI) | PAD-UFES-20 MEL sekitar 52 gambar; klaim Recall tanpa konteks menyesatkan (NFR-05) | Baru v2 |
| ADR-12 | **Urutan kelas alfabetis tunggal + paritas preprocessing train/serve** | Mencegah kesalahan label diam-diam (probabilitas tertukar) | Baru v2 |
| ADR-13 | **Profil training berbasis benchmark (GPU / CPU-Fast / CPU-Minimal)** dengan cap per kelas di Stage 1 bila CPU | Training MobileNetV2 di CPU berisiko melewati tenggat; tetap non-Colab (ADR-04) | Baru v2 |
