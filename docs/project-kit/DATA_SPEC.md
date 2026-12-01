# DATA_SPEC - Dataset, Kamus Kolom, Mapping Kelas, Validasi

## 1. Sumber
| Dataset | Link | Catatan |
|---|---|---|
| HAM10000 | https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000 | Unduh **semua** file: `HAM10000_images_part_1`, `HAM10000_images_part_2`, `HAM10000_metadata.csv`. Bukan versi "Preprocessed" (ADR-02). |
| PAD-UFES-20 | https://www.kaggle.com/datasets/mahdavi1202/skin-cancer | Mirror data mentah PAD-UFES-20 (CC BY 4.0): `imgs_part_1..3` + `metadata.csv`. Sitasi: Pacheco et al. (2020). Sumber asli: Mendeley Data (makalah Data in Brief). |

Sitasi wajib: Tschandl et al. (2018) untuk HAM10000; Pacheco et al. (2020) untuk PAD-UFES-20. Lisensi HAM10000 non-komersial (penggunaan akademik OK).

## 2. Struktur Disk (tidak di-commit)
```
ai_pipeline/data/raw/ham10000/
    HAM10000_metadata.csv
    images/            # gabungan part_1 + part_2 (atau pakai dua folder; loader harus mencari di keduanya)
ai_pipeline/data/raw/pad_ufes_20/
    metadata.csv
    images/            # gabungan imgs_part_1..3 (nama file = img_id, mis. PAT_1516_3059_220.png)
ai_pipeline/data/processed/
    ham10000_splits.csv, pad_ufes_splits.csv, cache_224/
```

## 3. Kamus Kolom
**HAM10000 metadata:** `lesion_id`, `image_id`, `dx` (akiec, bcc, bkl, df, mel, nv, vasc), `dx_type`, `age`, `sex`, `localization`. Satu `lesion_id` bisa punya >1 gambar -> wajib group split.

**PAD-UFES-20 metadata (26 atribut):** `patient_id, lesion_id, smoke, drink, background_father, background_mother, age, pesticide, gender, skin_cancer_history, cancer_history, has_piped_water, has_sewage_system, fitspatrick, region, diameter_1, diameter_2, diagnostic, itch, grew, hurt, changed, bleed, elevation, img_id, biopsed`.
Target = `diagnostic` (ACK, BCC, MEL, NEV, SCC, SEK). Nama/kapitalisasi kolom dan nilai (`True/False`, `MALE/FEMALE`, `UNK`) **wajib diverifikasi pada T1.4/T2.1** dengan data aktual; bila beda, perbarui `fixtures/feature_schema_example.json` dan dokumen ini.

## 4. Fitur Model Tabular
**Dipakai (9, sama dengan yang dikumpulkan aplikasi):** `age`, `gender`, `region`, `itch`, `hurt`, `grew`, `bleed`, `changed`, `elevation`.

**TERLARANG (drop):** `biopsed` (target leakage; 100% kasus kanker True), `patient_id`, `lesion_id`, `img_id`, `diagnostic` (target, hanya sebagai label), `diameter_1`, `diameter_2`, serta semua kolom yang tidak dikumpulkan aplikasi: `smoke, drink, background_father, background_mother, pesticide, skin_cancer_history, cancer_history, has_piped_water, has_sewage_system, fitspatrick`.

Alasan: model hanya boleh memakai fitur yang tersedia saat inferensi di aplikasi (menghindari train-serve skew) dan bebas leakage.

## 5. Mapping Kelas HAM10000 -> PAD-UFES-20 (untuk narasi laporan)
| HAM10000 | PAD-UFES-20 | Kesetaraan |
|---|---|---|
| akiec | ACK | Mendekati (akiec juga memuat Bowen/SCC in situ) |
| bcc | BCC | Setara |
| mel | MEL | Setara |
| nv | NEV | Setara |
| bkl | SEK | Mendekati (bkl lebih luas: SEK, solar lentigo, lichenoid) |
| df, vasc | - | Tidak ada padanan |
| - | SCC | Tidak ada padanan (SCC invasif) |
Stage 1 dilatih 7 kelas HAM10000 sebagai **pretraining fitur visual**; head dibuang dan diganti 6 kelas di Stage 2, jadi ketidaksejajaran kelas tidak menjadi masalah teknis.

## 6. Distribusi Kelas Perkiraan (verifikasi di EDA, jangan dipakai di laporan sebelum dihitung)
- **HAM10000 (10.015):** nv ~6705, mel ~1113, bkl ~1099, bcc ~514, akiec ~327, vasc ~142, df ~115.
- **PAD-UFES-20 (2.298):** BCC ~845, ACK ~730, NEV ~244, SEK ~235, SCC ~192, MEL ~52.

**Konsekuensi:** pada test 15%, MEL hanya sekitar 8 gambar. Satu salah prediksi = perubahan Recall MEL ~12%. Maka:
1. Split harus memastikan **setiap kelas muncul di val dan test** (lihat skill `dataset-prepare-validate`).
2. Laporkan **jumlah sampel per kelas** di tabel metrik dan beri catatan keterbatasan.
3. (P1/P2) Tambahkan evaluasi **grouped stratified 5-fold** pada PAD atau bootstrap CI (1000 resample) untuk Recall kelas kanker.
4. Jangan klaim "akurasi tinggi" tanpa melihat Macro F1 dan Balanced Accuracy.

## 7. Normalisasi Nilai (satu fungsi, dipakai ulang di training & backend)
- `gender`: `MALE`/`FEMALE`; nilai lain/NaN -> `UNK`. API: `L->MALE`, `P->FEMALE`.
- Gejala biner: representasi string `True`/`False`/`UNK`. API: `1->True`, `0->False`.
- `region`: 14 nilai enum; NaN/nilai tak dikenal -> `UNK` (OneHot `handle_unknown='ignore'`).
- `age`: numerik; di luar 0..120 -> NaN lalu imputasi median **dihitung dari train saja**.
- Perhatikan: nilai pada CSV bisa berupa boolean Python/`True` string/`UNK`; ubah ke string seragam **sebelum** masuk `ColumnTransformer`.

## 8. Cek Validasi Wajib (`scripts/validate_datasets.py`, tiket T1.4)
Skrip harus mencetak PASS/FAIL untuk tiap butir dan exit code != 0 bila ada FAIL:
1. HAM10000: metadata ada, 10.015 baris, semua `image_id` punya file gambar, 7 nilai `dx`.
2. PAD: metadata ada, 2.298 baris, 26 kolom, semua `img_id` punya file, 6 nilai `diagnostic`.
3. Daftar kolom terlarang ada di CSV (sebagai pengingat untuk di-drop) dan kolom 9 fitur ada semua.
4. Cetak distribusi kelas dan persentase missing per kolom (target sekitar 35% pada metadata PAD; verifikasi).
5. Cetak jumlah duplikat `img_id`, nilai unik tiap fitur kategorikal.
6. Cetak peringatan jika ada kelas < 10 gambar.
Hasil disimpan ke `ai_pipeline/outputs/data_validation_report.md`.
