# API - Kontrak REST FastAPI <-> Flutter (Contract-First)

Base URL dev: emulator `http://10.0.2.2:8000`, HP fisik `http://<IP_LAPTOP>:8000`. Prefix `/api/v1`. Skor **persen 0-100, 2 desimal**. Contoh respons ada di `fixtures/` (sumber mock & test).

## 1. GET /api/v1/health
```json
{ "status": "ok", "mode": "real", "models_loaded": { "cnn": true, "lgbm": true },
  "classes": ["ACK","BCC","MEL","NEV","SCC","SEK"], "fusion_weights": { "cnn": 0.65, "lgbm": 0.35 }, "version": "1.0.0" }
```
`mode` = `real` atau `mock` (tambahan v2; Flutter boleh mengabaikan). Jika model belum siap dan bukan mock -> status `degraded`/503 pada analyze.

## 2. GET /api/v1/diseases
`{ "status":"success", "diseases":[ {disease_code, disease_name, severity_level, description, initial_recommendation, medical_disclaimer} x6 ] }` (dari `diseases_catalog.json`).

## 3. POST /api/v1/screenings/analyze (multipart/form-data)
| Field | Tipe | Wajib | Aturan |
|---|---|---|---|
| image | file | Ya | JPEG/PNG, maks 5 MB (5*1024*1024 byte), validasi magic bytes (bukan hanya header MIME) |
| age | int | Ya | 0-120 |
| gender | str | Ya | `L` atau `P` |
| body_location | str | Ya | FACE, ARM, FOREARM, CHEST, BACK, ABDOMEN, NECK, SCALP, EAR, NOSE, LIP, HAND, THIGH, FOOT |
| is_itching, is_painful, is_growing, is_bleeding | int | Ya | 0/1 |
| is_changed, is_elevated | int | Tidak | default 0 (Flutter **selalu mengirim** keenamnya) |
| duration_days | int | Tidak | >= 0; diterima tetapi **tidak dipakai model** |

Mapping ke model: `L->MALE, P->FEMALE`; `body_location->region`; `is_itching->itch, is_painful->hurt, is_growing->grew, is_bleeding->bleed, is_changed->changed, is_elevated->elevation`; `0->False, 1->True` (lihat `fixtures/feature_schema_example.json`).

### Respons 200
Lihat `fixtures/analyze_success_BCC.json` (tipikal). Aturan:
- `primary_prediction` = `top_predictions[0]` + `description` + `initial_recommendation`; `cnn_confidence/lgbm_confidence` = probabilitas CNN/LGBM **untuk kelas utama hasil fusion** (bukan kelas argmax masing-masing).
- `fusion_prob[c] = w_cnn*cnn_prob[c] + w_lgbm*lgbm_prob[c]` (dalam persen), 6 kelas dijumlahkan ~100; `top_predictions` 3 teratas, `rank_order` 1..3, urut menurun.
- `inference_time_ms` = waktu pemrosesan server (int). `medical_disclaimer` wajib selalu ada.

### Error (format konsisten; `details` opsional)
```json
{ "status": "error", "error_code": "INVALID_IMAGE_FORMAT", "message": "..." }
```
| HTTP | error_code | Pemicu |
|---|---|---|
| 400 | INVALID_IMAGE_FORMAT | bukan JPEG/PNG sah / gambar rusak |
| 413 | IMAGE_TOO_LARGE | > 5 MB |
| 422 | VALIDATION_ERROR | field wajib hilang / nilai di luar rentang / enum salah |
| 503 | MODEL_NOT_READY | artefak belum termuat dan mode mock off |
| 500 | INFERENCE_ERROR | kegagalan inferensi tak terduga |
**Penting:** FastAPI secara default mengembalikan `{"detail": ...}` untuk 422; wajib dipasang `exception_handler` untuk `RequestValidationError` dan `HTTPException` agar mengikuti format di atas. Contoh semua error: `fixtures/error_responses.json`.

## 4. Perilaku Mode Mock (`USE_MOCK_MODELS=true`)
- Validasi input **sama persis** dengan mode real (agar Flutter menguji error yang sama).
- Respons dipilih deterministik: `int(sha256(image_bytes).hexdigest(),16) % 3` -> 0: BCC, 1: ACK, 2: NEV (`fixtures/analyze_success_*.json`), sehingga ketiga badge risiko dapat didemokan.
- `inference_time_ms` disimulasikan 300-500; `health.mode = "mock"`.
- Tambahan (opsional) header request `X-Mock-Delay-Ms` untuk menguji loading dan timeout.

## 5. Contoh curl
```
curl -s http://localhost:8000/api/v1/health
curl -s -X POST http://localhost:8000/api/v1/screenings/analyze \
  -F image=@sample.jpg -F age=45 -F gender=L -F body_location=FACE \
  -F is_itching=1 -F is_painful=0 -F is_growing=1 -F is_bleeding=0 -F is_changed=1 -F is_elevated=1
```

## 6. Aturan Perubahan Kontrak
Ubah hanya dengan persetujuan user (G-08); perbarui `API.md`, `fixtures/`, schemas Pydantic, model Dart (`fromJson`), dan test dalam **satu** perubahan.
