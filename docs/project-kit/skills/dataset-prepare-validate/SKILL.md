# Skill: dataset-prepare-validate

Validasi dataset dan pembuatan split anti-leakage. Rujuk `DATA_SPEC.md`.

## Langkah
1. Temukan file gambar: bangun dict `id -> path` dengan menelusuri semua subfolder (HAM10000 punya dua part; PAD punya tiga). Jangan menganggap satu folder.
2. `validate_datasets.py`: lakukan 6 cek di `DATA_SPEC.md` bagian 8; cetak PASS/FAIL; exit != 0 bila FAIL; tulis `outputs/data_validation_report.md`.
3. Split PAD (kerangka):
```python
from sklearn.model_selection import StratifiedGroupKFold
def pick_fold(df, n_splits, label, group, seed=42):
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    for i, (tr, te) in enumerate(sgkf.split(df, df[label], df[group])):
        if set(df.iloc[te][label]) == set(df[label]):           # semua kelas ada
            return i, df.index[tr], df.index[te]
    raise RuntimeError("Tidak ada fold yang memuat semua kelas; coba seed lain dan catat")
# tahap 1: test dari seluruh data (n_splits=7); tahap 2: val dari sisa (n_splits=6)
```
Catatan: syarat "semua kelas ada" tidak dijamin untuk MEL; bila gagal, ganti `seed` (catat di log) atau longgarkan ke "MEL >= 3 gambar di val dan test" dan **laporkan** keputusan tersebut.
4. Assertion akhir:
```python
assert set(train.patient_id).isdisjoint(val.patient_id) and set(train.patient_id).isdisjoint(test.patient_id) and set(val.patient_id).isdisjoint(test.patient_id)
assert len(train)+len(val)+len(test) == len(df)
```
5. Cetak tabel jumlah gambar & pasien per kelas per split; simpan CSV.
6. Verifikasi: `python ai_pipeline/scripts/prepare_splits.py` mencetak "OVERLAP = 0" untuk semua pasangan split.
