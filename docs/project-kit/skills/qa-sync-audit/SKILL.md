# Skill: qa-sync-audit

Audit sinkronisasi lintas modul (T5.0) sebelum demo. Hasil: daftar `[OK]/[MISMATCH]` + perbaikan.

## Checklist Audit
1. **Kelas:** `ACK,BCC,MEL,NEV,SCC,SEK` identik di `fixtures/diseases_seed.json`, `diseases_catalog.json`, `feature_schema.json`, `fusion_config.json`, DB seed Flutter, kode backend, mapping Dart.
2. **Field multipart:** nama field di Dio (`image, age, gender, body_location, is_itching, is_painful, is_growing, is_bleeding, is_changed, is_elevated, duration_days`) = Pydantic/Form backend = `API.md`.
3. **Field JSON respons:** model Dart `fromJson` cocok dengan fixtures (nama + tipe `num`).
4. **Error format:** semua error backend berbentuk `{status,error_code,message}`; Flutter memetakan kelima kode.
5. **Enum lokasi (14)** sama di Flutter chip, API, `feature_schema.json`.
6. **Skala skor:** persen 0-100 di API, DB, UI (tidak ada 0-1 tersisa).
7. **Disclaimer:** ada di API, Hasil, Detail.
8. **Layer lint:**
```
grep -RIn "package:dio\|package:sqflite" mobile_app/lib/features/*/domain mobile_app/lib/features/*/presentation
```
harus kosong.
9. **Stateless:** tidak ada `open(..., 'wb')`, `.save(`, `shutil.copy`, `tempfile` untuk gambar di `backend_api/app/`.
10. **Terlarang:** `grep -RIn "biopsed" ai_pipeline/src backend_api/app` hanya muncul pada kode yang men-*drop* kolom, bukan sebagai fitur.
11. **Paritas:** tes paritas CNN & LGBM lulus.
12. **Perintah:** `pytest -v`, `flutter analyze`, `flutter test`, `prepare_splits.py` (irisan 0).
Keluaran: tabel temuan (file:baris, tingkat keparahan, saran) dan ringkasan siap/tidak siap demo.
