# Data Validation Report (T1.4)

**Overall Status:** PASS

## 1. Checklist Validasi (DATA_SPEC.md Bagian 8)
| Check | Status | Detail |
|---|---|---|
| 1. HAM10000 metadata, jumlah baris, file gambar, 7 kelas dx | PASS | rows=10015 (expected 10015), missing_images=0, dx_classes=['akiec', 'bcc', 'bkl', 'df', 'mel', 'nv', 'vasc'] |
| 2. PAD-UFES-20 metadata, 2298 baris, 26 kolom, file gambar, 6 kelas | PASS | rows=2298 (expected 2298), cols=26 (expected 26), missing_images=0, diagnostic_classes=['ACK', 'BCC', 'MEL', 'NEV', 'SCC', 'SEK'] |
| 3. Kolom 9 fitur model & daftar kolom terlarang ada di CSV | PASS | missing_model_features=[], missing_forbidden_columns=[] |
| 4. Distribusi kelas & persentase missing terhitung | PASS | PAD overall cell missing=17.55% |
| 5. Duplikat img_id/image_id & nilai unik fitur kategorikal | PASS | HAM dup image_id=0, PAD dup img_id=0 |
| 6. Cek kelas < 10 gambar | PASS | warnings=0 (small_ham={}, small_pad={}) |

## 2. Distribusi Kelas HAM10000 (n = 10.015)
| dx | Jumlah |
|---|---|
| akiec | 327 |
| bcc | 514 |
| bkl | 1099 |
| df | 115 |
| mel | 1113 |
| nv | 6705 |
| vasc | 142 |

## 3. Distribusi Kelas PAD-UFES-20 (n = 2.298)
| diagnostic | Jumlah |
|---|---|
| ACK | 730 |
| BCC | 845 |
| MEL | 52 |
| NEV | 244 |
| SCC | 192 |
| SEK | 235 |

## 4. Persentase Missing per Kolom PAD-UFES-20 (Rata-rata seluruh sel: 17.55%)
| Kolom | Missing (%) |
|---|---|
| patient_id | 0.00% |
| lesion_id | 0.00% |
| smoke | 34.99% |
| drink | 34.99% |
| background_father | 35.60% |
| background_mother | 35.77% |
| age | 0.00% |
| pesticide | 34.99% |
| gender | 34.99% |
| skin_cancer_history | 34.99% |
| cancer_history | 34.99% |
| has_piped_water | 34.99% |
| has_sewage_system | 34.99% |
| fitspatrick | 34.99% |
| region | 0.00% |
| diameter_1 | 34.99% |
| diameter_2 | 34.99% |
| diagnostic | 0.00% |
| itch | 0.00% |
| grew | 0.00% |
| hurt | 0.00% |
| changed | 0.00% |
| bleed | 0.00% |
| elevation | 0.00% |
| img_id | 0.00% |
| biopsed | 0.00% |

## 5. Nilai Unik Fitur Kategorikal PAD-UFES-20 (Non-NaN)
- `gender`: `['FEMALE', 'MALE']`
- `region`: `['ABDOMEN', 'ARM', 'BACK', 'CHEST', 'EAR', 'FACE', 'FOOT', 'FOREARM', 'HAND', 'LIP', 'NECK', 'NOSE', 'SCALP', 'THIGH']`
- `itch`: `['FALSE', 'TRUE', 'UNK']`
- `hurt`: `['FALSE', 'TRUE', 'UNK']`
- `grew`: `['FALSE', 'TRUE', 'UNK']`
- `bleed`: `['FALSE', 'TRUE', 'UNK']`
- `changed`: `['FALSE', 'TRUE', 'UNK']`
- `elevation`: `['FALSE', 'TRUE', 'UNK']`

## 6. Perbandingan terhadap `fixtures/feature_schema_example.json`
- PERBEDAAN: `itch` actual=['FALSE', 'TRUE', 'UNK'] vs fixture=['False', 'True']
- PERBEDAAN: `hurt` actual=['FALSE', 'TRUE', 'UNK'] vs fixture=['False', 'True']
- PERBEDAAN: `grew` actual=['FALSE', 'TRUE', 'UNK'] vs fixture=['False', 'True']
- PERBEDAAN: `bleed` actual=['FALSE', 'TRUE', 'UNK'] vs fixture=['False', 'True']
- PERBEDAAN: `changed` actual=['FALSE', 'TRUE', 'UNK'] vs fixture=['False', 'True']
- PERBEDAAN: `elevation` actual=['FALSE', 'TRUE', 'UNK'] vs fixture=['False', 'True']
