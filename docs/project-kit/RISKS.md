# RISKS - Register Risiko

| ID | Risiko | Prob. | Dampak | Mitigasi | Pemicu pantau | Owner |
|---|---|---|---|---|---|---|
| R1 | Training CNN di CPU terlalu lama | Tinggi | Tinggi | Benchmark dulu, profil CPU-Fast/Minimal, cache gambar, jalan semalam, fallback ladder | estimasi epoch > 10 menit | TS |
| R2 | MEL sangat sedikit -> metrik tidak stabil | Pasti | Sedang | Group split memastikan kelas ada di val/test; laporkan n per kelas; (P2) CI | n MEL test < 10 | NR |
| R3 | Domain gap HAM vs PAD | Sedang | Sedang | Bandingkan Direct vs Two-Stage; tulis jujur di laporan | gain Two-Stage <= 0 | TS |
| R4 | Mismatch nilai kolom/urutan kelas -> prediksi tertukar | Sedang | Tinggi | assert `class_order` di semua artefak, tes paritas, `feature_schema.json` | tes paritas gagal | NR |
| R5 | HP tak bisa mengakses server (firewall/IP/cleartext) | Tinggi | Tinggi | `usesCleartextTraffic`, `--dart-define`, buka port 8000, satu Wi-Fi, uji D2 dengan mock | timeout di HP | IA |
| R6 | Versi TensorFlow/Keras tak kompatibel (`.keras`) | Sedang | Tinggi | Satu versi TF untuk training & backend (`VERSIONS.txt`); `pip freeze` | gagal `load_model` | NR |
| R7 | Backend lambat (>5 s) | Sedang | Sedang | Muat model sekali, warm-up, resize kecil, `to_thread` paralel | median > 5 s | NR |
| R8 | Drift kontrak antar anggota | Sedang | Tinggi | Contract-first, fixtures, `qa-sync-audit` | field beda nama | IA |
| R9 | Agent mengarang angka/lompat lingkup | Sedang | Sedang | G-09, G-12, tinjau diff sebelum merge | metrik tanpa file sumber | semua |
| R10 | Overfit PAD kecil | Tinggi | Sedang | EarlyStopping, dropout, augmentasi, class weight, laporkan val vs test | gap train-val besar | NR |
| R11 | Izin kamera/perangkat bervariasi | Sedang | Rendah | Fallback galeri, pesan izin jelas, uji di 1-2 HP | crash kamera | TS |
| R12 | Anggota sakit/terblokir | Rendah | Tinggi | Dokumentasi di kit memungkinkan pengganti; cut-line | tiket terlambat 1 hari | semua |
