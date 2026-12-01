# Skill: write-report-section

Menyusun bagian laporan akademik dari satu proyek DermaScan AI ke rubrik 3 mata kuliah. Bahasa Indonesia formal.

## Aturan Umum
- **Angka hanya dari `ai_pipeline/outputs/`** (G-09); jika belum ada tulis `TBD`.
- Setiap klaim dataset/algoritma/metrik disertai sitasi (APA via Mendeley). Wajib: Tschandl et al. (2018); Pacheco et al. (2020).
- Sertakan **keterbatasan** (PRD bagian 8): domain gap, MEL sedikit (n per kelas), bias populasi, bukan diagnosis.

## 1. Pemrograman Mobile 2 (Ahmad Rifa'i, S.Kom., M.Kom.)
Fokus: Clean Architecture 3 layer, flutter_bloc (ScreeningBloc, HistoryCubit, ProfileCubit), camera/image_picker, dio multipart, sqflite 5 tabel 3NF offline-first, error recovery, Black-Box Testing HP Android (isi dari `TESTING.md` bagian 5), build APK.

## 2. Kecerdasan Buatan (Tugas Besar AI Data Tabular)
Alur: akuisisi `metadata.csv` PAD-UFES-20 -> kualitas data & cleaning (~35% missing, outlier age, duplikat) -> prapemrosesan & anti-leakage (9 fitur, drop `biopsed`, group split `patient_id`, ColumnTransformer) -> pemodelan LightGBM vs Naive Bayes, RF, SVM, KNN (.joblib + encoder) -> evaluasi medis (Confusion Matrix, Precision, **Recall MEL/BCC/SCC**, Macro F1, Balanced Accuracy, ROC-AUC bila ada) -> integrasi aplikasi -> catatan progres mingguan (link Drive).

## 3. Visi Komputer (Rosena Shintabella, S.T., M.Kom.)
Format: A4, margin kiri 4 cm / kanan-atas-bawah 3 cm, Times New Roman (Bab 16 pt Bold, subjudul 12 pt Bold, isi 12 pt), spasi 1,5.
- **BAB I:** latar belakang >= 5 paragraf; rumusan, batasan (dermatoskopi vs kamera HP; bukan diagnosis), tujuan, manfaat masing-masing >= 4 poin.
- **BAB II (>= 3 lembar):** citra digital, OpenCV, CNN vs fitur manual (HOG), MobileNetV2, two-stage transfer learning, Softmax, Confusion Matrix, HAM10000 & PAD-UFES-20.
- **BAB III:** flowchart, dataset, preprocessing & EDA.
- **BAB IV:** screenshot Confusion Matrix, tabel Accuracy/Precision/Recall/F1 (+ n per kelas), kurva training, perbandingan CNN Direct vs Two-Stage vs Fusion.
- **BAB V:** kesimpulan & saran.
- **Daftar Pustaka:** >= 10 jurnal (5 internasional + 5 nasional), APA via Mendeley.

## Cara Menulis
Mulai dari file hasil (`outputs/tables`, `figures`) -> tulis interpretasi jujur (termasuk hasil buruk) -> kaitkan dengan teori -> sitasi. Jangan menyatakan "akurasi tinggi" tanpa Macro F1/Recall kelas kanker dan jumlah sampel.
