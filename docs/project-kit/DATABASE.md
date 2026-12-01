# DATABASE - SQLite Lokal 5 Tabel 3NF (sqflite)

## 1. Prinsip
Offline-first; 3NF; `PRAGMA foreign_keys = ON` di `onConfigure`; foto di `ApplicationDocumentsDirectory/screening_images/`; versi DB = 1 (`onCreate` membuat tabel + indeks, lalu `DiseaseSeeder.seedIfEmpty`). Skor disimpan **persen 0-100**.

## 2. ERD
```mermaid
erDiagram
    USERS ||--o{ SCREENINGS : melakukan
    DISEASES ||--o{ SCREENINGS : prediksi_utama
    SCREENINGS ||--|| CLINICAL_SYMPTOMS : memiliki
    SCREENINGS ||--|{ SCREENING_PREDICTIONS : menghasilkan
    DISEASES ||--o{ SCREENING_PREDICTIONS : dirujuk_oleh
```

## 3. DDL (jalankan per statement di sqflite; `PRAGMA` lewat `onConfigure`)
```sql
CREATE TABLE users (
  user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  gender TEXT NOT NULL CHECK (gender IN ('L','P')),
  birth_date TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
  updated_at TEXT
);
CREATE TABLE diseases (
  disease_id INTEGER PRIMARY KEY AUTOINCREMENT,
  disease_code TEXT NOT NULL UNIQUE,
  disease_name TEXT NOT NULL,
  severity_level TEXT NOT NULL CHECK (severity_level IN ('RENDAH','SEDANG','TINGGI')),
  description TEXT NOT NULL,
  initial_recommendation TEXT NOT NULL,
  medical_disclaimer TEXT NOT NULL
);
CREATE TABLE screenings (
  screening_id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  primary_disease_id INTEGER NOT NULL,
  lesion_group_id TEXT,
  image_path TEXT NOT NULL,
  cnn_confidence REAL NOT NULL CHECK (cnn_confidence BETWEEN 0.0 AND 100.0),
  lgbm_confidence REAL NOT NULL CHECK (lgbm_confidence BETWEEN 0.0 AND 100.0),
  final_confidence REAL NOT NULL CHECK (final_confidence BETWEEN 0.0 AND 100.0),
  user_notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
  FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
  FOREIGN KEY (primary_disease_id) REFERENCES diseases (disease_id) ON DELETE RESTRICT
);
CREATE TABLE clinical_symptoms (
  symptom_id INTEGER PRIMARY KEY AUTOINCREMENT,
  screening_id INTEGER NOT NULL UNIQUE,
  age_at_screening INTEGER NOT NULL CHECK (age_at_screening >= 0),
  gender TEXT NOT NULL CHECK (gender IN ('L','P')),
  body_location TEXT NOT NULL,
  is_itching INTEGER NOT NULL CHECK (is_itching IN (0,1)),
  is_painful INTEGER NOT NULL CHECK (is_painful IN (0,1)),
  is_growing INTEGER NOT NULL CHECK (is_growing IN (0,1)),
  is_bleeding INTEGER NOT NULL CHECK (is_bleeding IN (0,1)),
  is_changed INTEGER NOT NULL DEFAULT 0 CHECK (is_changed IN (0,1)),
  is_elevated INTEGER NOT NULL DEFAULT 0 CHECK (is_elevated IN (0,1)),
  duration_days INTEGER CHECK (duration_days >= 0),
  FOREIGN KEY (screening_id) REFERENCES screenings (screening_id) ON DELETE CASCADE
);
CREATE TABLE screening_predictions (
  prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
  screening_id INTEGER NOT NULL,
  disease_id INTEGER NOT NULL,
  cnn_prob REAL NOT NULL CHECK (cnn_prob BETWEEN 0.0 AND 100.0),
  lgbm_prob REAL NOT NULL CHECK (lgbm_prob BETWEEN 0.0 AND 100.0),
  fusion_prob REAL NOT NULL CHECK (fusion_prob BETWEEN 0.0 AND 100.0),
  rank_order INTEGER NOT NULL CHECK (rank_order >= 1),
  FOREIGN KEY (screening_id) REFERENCES screenings (screening_id) ON DELETE CASCADE,
  FOREIGN KEY (disease_id) REFERENCES diseases (disease_id) ON DELETE RESTRICT
);
CREATE INDEX idx_screenings_user_date ON screenings (user_id, created_at DESC);
CREATE INDEX idx_screenings_lesion_group ON screenings (lesion_group_id);
CREATE INDEX idx_predictions_screening_rank ON screening_predictions (screening_id, rank_order);
```
Catatan: tabel tidak menyimpan nama penyakit di screenings (3NF); selalu `JOIN diseases`. `duration_days` bukan fitur model.

## 4. Seeding
`assets/seed/diseases_seed.json` = salinan `fixtures/diseases_seed.json` (6 penyakit; field `disease_code, disease_name, severity_level, description, initial_recommendation, medical_disclaimer`). `seedIfEmpty` idempoten (cek `COUNT(*)`), dijalankan di `onCreate` dan saat app start sebagai pengaman.

## 5. Query Baku
```sql
-- Riwayat (terbaru dulu), per profil aktif
SELECT s.screening_id, s.image_path, s.final_confidence, s.created_at, s.lesion_group_id,
       d.disease_code, d.disease_name, d.severity_level
FROM screenings s JOIN diseases d ON d.disease_id = s.primary_disease_id
WHERE s.user_id = ? ORDER BY s.created_at DESC;
-- Linimasa lesi (kronologis naik)
... WHERE s.user_id = ? AND s.lesion_group_id = ? ORDER BY s.created_at ASC;
-- Daftar kelompok lesi
SELECT lesion_group_id, COUNT(*) AS n, MIN(created_at) AS first_at, MAX(created_at) AS last_at
FROM screenings WHERE user_id = ? AND lesion_group_id IS NOT NULL GROUP BY lesion_group_id;
-- Detail: screenings JOIN diseases + clinical_symptoms (by screening_id)
--         + screening_predictions JOIN diseases ORDER BY rank_order ASC
```

## 6. Transaksi Simpan Skrining (atomik)
1. Salin foto ke direktori privat (nama `scr_<epochMs>.jpg`).
2. `db.transaction`: ambil `disease_id` dari `disease_code` (primary + tiap Top-3) -> INSERT `screenings` -> INSERT `clinical_symptoms` (age_at_screening dihitung dari `birth_date` saat itu) -> INSERT 3 baris `screening_predictions`.
3. Bila gagal: rollback otomatis **dan hapus file foto salinan**.
4. Hapus riwayat: baca `image_path` -> `DELETE FROM screenings WHERE screening_id=?` (cascade) -> hapus file (abaikan jika file sudah tidak ada). Hapus profil: ambil semua `image_path` user -> hapus user (cascade) -> hapus semua file.
5. Edit catatan: `UPDATE screenings SET user_notes=? WHERE screening_id=?`.

## 7. Uji Wajib
Seed 6 kelas; FK aktif (insert dengan user_id tak ada -> gagal); cascade hapus; `RESTRICT` pada disease; rollback membersihkan file; query linimasa urut ASC. Gunakan `sqflite_common_ffi` untuk unit test di mesin dev.
